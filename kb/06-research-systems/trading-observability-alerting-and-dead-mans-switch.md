---
id: sys-trading-observability-alerting-and-dms
title: "实盘可观测性、防疲劳告警与交易所死人开关（Dead-Man's Switch）工程"
domain: 06-research-systems
subdomain: reliability
kind: architecture
markets: [crypto-spot, crypto-perp, equities, futures, multi-asset]
tags: [observability, alerting, dead-mans-switch, cancel-on-disconnect, alertmanager, prometheus, kill-switch]
evidence: practitioner
sources:
  - "Binance USD-M/COIN-M Futures Docs: POST /fapi/v1/countdownCancelAll (per-symbol, countdownTime int64 ms, weight 10, ~10ms server expiry check)"
  - "OKX API v5 Docs: POST /api/v5/trade/cancel-all-after (timeOut in {'0','10','120'} s, tag up to 16 alnum, 1 req/s, sequential cancellation)"
  - "Deribit API Docs: public/set_heartbeat (interval 10-300 s, WS close code 4000) and private/enable_cancel_on_disconnect (scope='connection', no CoD on graceful logout)"
  - "CME Group Client Systems Wiki: Cancel on Disconnect (CoD) and Market States (Test Request 35=1, Day/Session only, 'Pre-Open - No Cancel' window)"
  - "Prometheus Alerting Rules Docs: for / keep_firing_for (v2.42+) and Alertmanager Docs: group_wait 30s, group_interval 5m, repeat_interval 4h, inhibit_rules"
  - "VictoriaMetrics (Apache-2.0), prometheus/alertmanager (Apache-2.0), healthchecks/healthchecks (BSD-3-Clause): minimal single-operator monitoring stack"
updated: 2026-12-12
summary: "交易系统的可观测性不是“多加几个 Grafana 面板”，而是要在交易所侧留下一个“我方还活着”的外部证明；告警则相反，必须靠分层、抖动抑制与抑制规则把噪声压到 P0 永远能被叫醒。"
---

# 实盘可观测性、防疲劳告警与交易所死人开关（Dead-Man's Switch）工程

> **核心判断**：实盘最危险的状态不是“系统报错”，而是“**系统死了但没人知道**”和“**系统活着但告警被淹掉**”。前者只能靠**交易所侧的外部死亡证明**（CoD / Dead-Man's Switch）来兜底，后者只能靠分层遥测 + 抖动抑制 + 抑制规则来控制；两者都不能由运行策略的同一个进程、同一台机器、同一个告警通道来保证。

---

## 1. 四层交易遥测矩阵

告警设计的第一步不是选工具，而是把所有可观测信号按“出问题时谁负责、多久必须知道”分层。个人/小团队同样要有这四层，只是采样密度可以放低。

| 层 | 关键指标 | 采样/口径 | P0 判定示例 | 归属 |
| :--- | :--- | :--- | :--- | :--- |
| L1 行情与时钟 | 每标的最后 `t_event`、`staleness_ms` P99、序列缺口计数、重同步耗时与次数、本机时钟偏移 | 每帧更新 gauge，告警用 1m 聚合 | 主标的 staleness > 5s；1 分钟内缺口 ≥ 3 次 | 行情接入 |
| L2 执行与 OMS | 下单→回执延迟 P99、拒单率、撤单被拒数、孤儿单数、未知回执数、部分成交占比 | 每笔一条，窗口聚合 | 孤儿单 > 0；未知回执 > 0；撤单被拒率 > 1% | 执行/OMS |
| L3 账户与风险 | 账户实际仓位 vs 策略目标仓位、逐标的敞口、保证金率、当日已实现/未实现盈亏、**账户内出现非白名单标的** | 每 1–5s 轮询私有接口 | **出现非白名单标的**；仓位偏差 > 容忍带；保证金率 < 阈值 | 风控 |
| L4 进程与基础设施 | 主循环心跳、GC 停顿、内存/句柄、磁盘写满、网络重传、外部心跳上报成功 | 10–30s | 心跳丢失 > 30s；磁盘 > 90% | 平台 |

两个容易被忽略但必须进矩阵的指标：

1. **账户内非白名单标的（L3）**：配置错误、签名器被诱导、或密钥被盗用都可能出现“我方策略从不交易这个标的，但账户里持有它”。这不是“仓位偏差”，而是**权限边界被突破**，应按 P0 立即平掉并吊销签名权限，而不是等到下一次对账。
2. “**没有数据**”与“**没有成交**”必须可区分：低流动性时段，“零推送”可能是正常静默，也可能是断流。用**独立于行情流**的心跳（交易所 REST 时间接口或 ticker 推送）来证明链路仍然活着；否则夜间告警会全是误报，然后被静音，然后真正的断流没人看。

---

## 2. 交易所侧 Dead-Man's Switch / Cancel-on-Disconnect 对比

这是唯一能在“我方进程、主机、甚至机房全挂”时**由交易所主动清场撤单**的保护（已挂在交易所的保护性止损单同样存活，但若未做隔离，极易被 CoD 一并撤掉），因此必须逐场所核对语义，而不是假设“开了就都撤”。

| 场所 | 接口与参数 | 生效范围 | 关键语义与陷阱 |
| :--- | :--- | :--- | :--- |
| Binance USD-M/COIN-M Futures | `POST /fapi/v1/countdownCancelAll`（USD-M）/ `POST /dapi/v1/countdownCancelAll`（COIN-M），`countdownTime` 为 int64 毫秒（`0` 关闭），权重 10/次；服务端约每 10ms 检查一次到期 | **按 symbol**，撤该 symbol 的全部挂单 | 官方示例是每 30s 刷新一次、`countdownTime = 120000`（可容忍连续 3 次刷新失败，第 4 次已贴着 120s 到期点）。**Spot 无此接口** |
| OKX v5 | `POST /api/v5/trade/cancel-all-after`，`timeOut` 只接受秒字符串 `'0'`（关闭）或 `['10','120']` 区间；可选 `tag`（≤16 位字母数字）隔离到指定策略；限频 1 req/s（User ID + tag） | **账户级（跨 symbol）**；用 `tag` 才可收窄到某策略 | 到期后**逐笔顺序撤单**，挂单多时可能耗时数秒；不影响 Spread Trading（另有 `/api/v5/sprd/cancel-all-after`） |
| Deribit | `public/set_heartbeat`（`interval` 必须为 10–300 秒整数）+ `private/enable_cancel_on_disconnect` | 默认 `scope='connection'`：只撤**该 WS 连接**下创建的订单（不含 REST、不含其他连接） | 服务端在静默 `interval + 500ms` 后发 `test_request`，若无客户端 JSON 响应，则在 `2*interval + 500ms` 后以 WS code `4000` 关闭；**底层 WS Ping/Pong 帧不重置计时器**；未启用 `set_heartbeat` 时默认不活跃超时约 10 分钟；`private/logout` 优雅退出**不会**触发 CoD；零售券商账户被禁用（error 14021） |
| CME iLink | 会话级 CoD，新会话默认强制开启 | 撤**当日/会话级订单**（Day/Session） | 静默 1 个心跳间隔后发 Test Request（`35=1`），再一个间隔后断连并触发 CoD；**CoD 永不撤 GTC / GTD 单**；若断连落在 `Pre-Open - No Cancel`（开盘前最后约 30s 锁定窗口），CoD 会触发但撤单被市场状态规则拒绝，且**开盘后不会自动重试** |

**必须自行在 testnet/仿真核验的两项（官方文档未明确）**：① Binance Futures 拆分出的 `/fapi/v1/algoOrder` 条件单（含止损）是否被 `countdownCancelAll` 覆盖；② `countdownTime` 的服务端上限。任一项假设错误，都会在“刚好需要保护”的那一分钟表现为保护单被撤或定时器静默失效。

配套的工程纪律：

- **刷新线程必须与策略主循环隔离**（独立进程或独立线程 + 看门狗）。若刷新逻辑跑在策略循环里，一次 GC 停顿或一次阻塞式 REST 调用就可能让刷新间隔超过 `countdownTime`，造成自己把自己的保护单撤光。
- **刷新失效应告警，而不是静默重试**：连续 2 次刷新失败即 P0，因为按 30s/120s 配置此时已进入无保护倒计时（剩余 ≤ 60s），下一次抖动就会触发全撤。
- **CoD 是最后一道闸，不是唯一一道闸**：本地熔断（回撤、敞口、限频）必须在秒级先动作，CoD 的职责是“我方失联后清场”。

---

## 3. 告警分级、抖动抑制与告警风暴

### 3.1 三级分级

| 级别 | 语义 | 通道 | 响应要求 |
| :--- | :--- | :--- | :--- |
| P0 | 资金或权限安全受威胁：非白名单标的、孤儿单、保证金率破线、心跳全失、CoD 刷新失败 | 电话/短信 + 即时通讯 + 声光 | 立即（分钟级），无人值守也必须能叫醒 |
| P1 | 策略功能退化但仍受控：staleness 超阈、拒单率升高、滑点均值上移、对账差异待查 | 即时通讯 + 邮件 | 当日处理，可批量聚合 |
| P2 | 趋势与容量类：重同步次数、成本占比、容量曲线偏离 | 面板 + 日报 | 周级复盘 |

分级纪律：**P0 集合必须小到可以枚举**（建议 ≤ 10 条规则）。任何“可能很重要”的规则默认进 P1，靠复盘升级，而不是先塞进 P0 制造噪声。

### 3.2 抖动抑制与抑制规则

Prometheus 告警规则支持 `for`（持续满足才触发，压掉瞬时尖峰）与 `keep_firing_for`（v2.42 引入，阈值附近抖动时保持告警已触发状态，避免反复 resolved/firing 刷屏）：

```yaml
- alert: FeedStalenessP0
  expr: max by (symbol) (time() - last_event_ts_seconds) > 5
  for: 30s
  keep_firing_for: 2m
  labels: {severity: p0}
```

Alertmanager 默认 `group_wait: 30s`、`group_interval: 5m`、`repeat_interval: 4h`；`inhibit_rules` 用于“根因告警已触发时抑制衍生告警”，例如机器失联时抑制该机器上所有策略的次级告警。

一个真实的竞态：**`group_wait` 设得过短时，衍生告警可能先于根因告警发出**，`inhibit_rules` 只看“当前是否已有匹配的 source 告警处于 firing”，因此先到的衍生告警仍会被发出去。P0 路由要么把 `group_wait` 保持在 30s 量级，要么接受“首批可能多几条”，但**绝不能用 `group_wait: 0s` 去换速度**——那等于关掉了抑制窗口。

### 3.3 单人/小团队最小栈

| 组件 | 角色 | 选型理由（许可） |
| :--- | :--- | :--- |
| VictoriaMetrics | 时序库 + 抓取 | 单二进制、低内存、PromQL 兼容（Apache-2.0） |
| vmalert | 规则求值 | 与 VM 同源，省一套 Prometheus（Apache-2.0） |
| Alertmanager | 分组、抑制、静默、路由 | 语义成熟，`inhibit_rules` 是刚需（Apache-2.0） |
| Grafana | 面板与取证 | 排障时按 symbol/时间窗切片（AGPL-3.0） |
| healthchecks（外部） | **带外心跳** | 部署在**另一家云 / 另一网络**，我方每 30–60s 打一次“活着”信号；漏打即由外部服务反向告警（BSD-3-Clause） |

带外心跳是整套栈里唯一“不依赖我方基础设施”的组件，因此它的失败模式必须单独演练：**当主机、监控、告警通道同时消失时，只有外部服务能发出通知**。同机部署的监控在主机宕机时与业务一起消失，这正是“监控看起来很全，事故时一片安静”的根因。

另外强烈建议配置一个**周期性合成测试告警**（每周自动触发一条 P1 演练告警并确认收到），否则“告警链路是否还通”本身就是盲区。

---

## 4. 失效模式与风险

1. **CoD 把保护性止损一起撤掉**：Binance 按 symbol 撤全部挂单、OKX 账户级无 `tag` 时撤全部挂单，都可能把止损单撤掉，让仓位在断线期间完全裸露。缓解：保护单与报价单放不同 `tag`/不同子账户，或改用不会被 CoD 覆盖的订单类型（如 CME 的 GTC/GTD）。
2. **`Pre-Open - No Cancel` 陷阱**：CME 断连恰好落在开盘前锁定窗口时，CoD 触发但撤单被拒且不自动重试——开盘后挂单还在。必须把“断连时刻是否落在锁定窗口”作为独立诊断维度。
3. **监控与业务同生共死**：监控、告警、策略在同一台机器/同一个可用区，主机故障时一起静默；只能靠带外心跳兜底。
4. **告警风暴淹没 P0**：一次断流会触发数十条衍生告警；没有 `inhibit_rules` 与合理 `group_wait` 时，操作员会在噪声里错过真正的资金告警。
5. **阈值在低流动性时段误报**：夜间零成交被当断流，长期静音后真断流也无人响应；用独立心跳区分“静默”与“断流”。
6. **DMS 刷新依赖策略循环**：GC 停顿、阻塞式调用、限频退避都会让刷新超时，系统自己撤掉保护单；刷新必须在隔离的执行体里并单独告警。
7. **“无告警”被误读为“无异常”**：规则本身写错（标签不匹配、指标名变更）会让告警永远不触发；用合成测试告警与规则单元测试（`promtool`/`vmalert -dryRun`）定期验证。
8. **静默期无限延长**：维护静默忘记到期，等于长期关掉 P0；静默必须带固定到期时间与审批记录。

边界：本节所有毫秒级/秒级阈值都是需要按目标场所的实测尾延迟与自身反应能力标定的工程参数，不是通用常数；CoD 的能力边界由交易所定义（能否撤 GTC、是否按连接隔离、是否覆盖条件单），任何跨场所的“统一撤单方案”都必须逐场所验证而非类推。

---

## 关联卡片

- [整机级故障、灾备演练（RTO/RPO）与单一执行实例防脑裂](./host-failover-dr-and-single-writer-guard.md)
- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](./live-oms-reconciliation-and-recovery.md)
- [分层回撤熔断机制 vs 净值曲线择时陷阱](../05-risk-portfolio/drawdown-circuit-breakers-and-exit.md)
- [交易基础设施安全（OpSec）：API 权限边界、机密隔离与供应链防盗](./trading-infrastructure-opsec-secrets-and-supply-chain.md)
- [内联前置风控网关：15c3-5 监管蓝本、五道确定性硬校验与四级 Kill Switch](./pre-trade-risk-gateway-15c3-5-and-kill-switches.md)
- [交易所限频治理：闭环校准限流器、P0 撤单保留预算与四级优雅降级](./exchange-rate-limit-governance-token-buckets-and-priority-queuing.md)
- [AI 交易系统的平台无关安全护栏原则](../08-agent-workflows/agent-trading-safety-guardrails.md)
- [盈利提现纪律与场外本金隔离：反复利归零与交易所余额红线](../05-risk-portfolio/profit-withdrawal-and-off-exchange-reserve.md)
- [案例尸检：网络维护暴露的六重缺陷——超时不取消、非原子资源与惊群重连](../07-postmortems-cases/case-network-partition-six-bugs-and-thundering-herd.md)
