---
id: sys-live-oms-reconciliation-races-stale-state
title: "实盘 OMS 异步对账竞态与状态漂移：LEAN 期权误指派、NautilusTrader 卡死 ACCEPTED、Hummingbot 端口脑裂"
domain: 06-research-systems
subdomain: oms-reconciliation
kind: pitfall
markets: [equities, options, crypto-perp]
tags: [oms, reconciliation, race-condition, lean, nautilus-trader, hummingbot, passivbot, stale-state, live-trading]
evidence: practitioner
sources:
  - "QuantConnect/Lean Issue #10372 (opened 2026-12-17): Live: an expired option is settled on the next morning's pre-market price at the 07:45 ET holdings sync, so a contract that expired OTM is booked as assigned, https://github.com/QuantConnect/Lean/issues/10372（2026-12-22 读 issue 核验）"
  - "QuantConnect/Lean Issue #10298 (opened 2026-12-07): A stale option notification after a partly filled and canceled order creates an early assignment, https://github.com/QuantConnect/Lean/issues/10298（2026-12-22 读 issue 核验）"
  - "nautechsystems/nautilus_trader Issue #5512 (opened 2026-10-30, closed 2026-11-04): [Interactive Brokers] With reconciliation_lookback_mins set, the session's filled orders come back as ACCEPTED orders that never close, https://github.com/nautechsystems/nautilus_trader/issues/5512（2026-12-22 读 issue 核验）"
  - "hummingbot/hummingbot Issue #8524 (opened 2026-11-02, closed 2026-11-19): fix(okx): switch WebSocket endpoints from port 8443 to 443, https://github.com/hummingbot/hummingbot/issues/8524（2026-12-22 读 issue 核验；修复提交 15f359f4 经 PR #8550 于 2026-11-13 合入）"
  - "enarjord/passivbot PR #2413 (merged 2026-12-03): Fix Hyperliquid position replay after flips and partial closes, https://github.com/enarjord/passivbot/pull/2413（2026-12-22 读 PR 核验）"
  - "nkaz001/hftbacktest Issues #345 (2026-11-27) & #333 (2026-09-28): L3 crossing add hides opposite side permanently / ROIVectorMarketDepth.best_bid_qty returns price, https://github.com/nkaz001/hftbacktest/issues/345（2026-12-22 读 issue 核验）"
  - "polakowo/vectorbt Issues #947 (2026-12-13) & #934 (2026-12-01): required_return annual vs per-period; drawdown ignores first-period loss, https://github.com/polakowo/vectorbt/issues/947（2026-12-22 读 issue 核验）"
  - "freqtrade/freqtrade Issue #13814 (2026-12-11): remove orjson as dependency, https://github.com/freqtrade/freqtrade/issues/13814（2026-12-22 读 issue 核验）"
updated: 2026-12-22
summary: "2026 H2 开源引擎实盘对账事故：LEAN 用次日盘前价误判期权到期指派、NautilusTrader 回溯窗口不一致把已成交单卡死 ACCEPTED、Hummingbot 硬编码端口致私有流断链但 REST 下单成功、Passivbot 翻转/部分平仓基数错账。"
---

# 实盘 OMS 异步对账竞态与状态漂移：LEAN 期权误指派、NautilusTrader 卡死 ACCEPTED、Hummingbot 端口脑裂

> **核心判断**：实盘事故很少来自信号错误，而来自**异步对账的状态竞态**——过期数据、非对称回溯窗口、协议断链与跨腿成本基数。2026 年下半年四个开源引擎的一手 issue 给出了四类可复用的失效模式：用错时刻的价格做行权判断、对成交与订单采用不一致的过滤条件、只断私有流却不断 REST 下单、以及仓位翻转时成本基数对不上。

## 1. 模式一：用错时刻的价格做行权判断（LEAN #10372）

- **机制**：实盘中持有到期的期权仓位在**次日 07:45 ET** 的每日持仓同步（或模拟盘 08:00 ET 的 `Delisted` 事件）才入账，此时用**当时**的标的价格判断是否价内。盘外实时行情仍会把盘前成交推入标的价格，于是用**次日盘前价**而非到期日收盘价做判断。
- **后果**：虚值到期的短 call 在标的隔夜跳空高开时被记为**被指派**（按行权价交割股票）；实值到期的多头合约在反向跳空时被记为**作废**。
- **性质**：issue 标注影响 1 个用户、自 2026-11-10 起 2 个部署；paper trading 连续两日复现。修复方向：行权判断必须使用到期日的官方收盘/结算价，而不是同步时刻的盘前价。

## 2. 模式二：非对称回溯窗口导致已成交单卡死 ACCEPTED（NautilusTrader #5512）

- **机制**：Interactive Brokers 启动对账设置 `reconciliation_lookback_mins` 时，对**成交记录**按 `cmd.start` 截断，但对**已完成订单**忽略 `cmd.start`。返回的已完成订单若没有可推导价格，引擎路径会把已成交报告留在 `ACCEPTED`，永远不会关闭。
- **表现**：`reconciliation_lookback_mins=1` 返回已完成订单与 **0 笔成交**，`market_exit` 挂死；对照 `None` 时返回 10/8、19/12 正常对账。该 issue 是 Binance futures #4440 的 IB 对应问题（#4441 已在适配器修复），共享同一引擎路径。
- **状态**：2026-10-30 报告、2026-11-04 关闭。
- **修复方向**：对成交与订单使用同一时间窗口；对「已完成但无成交价」的订单显式补价或走人工对账，而不是静默留 `ACCEPTED`。

## 3. 模式三：端口变更造成私有流断链 + REST 仍可下单的脑裂（Hummingbot #8524）

- **机制**：OKX 于 2026-10-31（公网）/ 2026-11-16（Colo）退役 WebSocket 端口 `8443`，私有流必须改用 `wss://ws.okx.com/ws/v5/private`（443）。Hummingbot 的 OKX 现货与永续连接器仍硬编码 `:8443`，导致 `WSLogin` 持续限频刷屏、私有流断开。
- **为什么危险**：**REST 下单仍然成功**，但私有用户流（订单/成交回报）已断——OMS 以为订单没回执或状态不同步，形成「能下单、看不到状态」的单边脑裂。
- **状态**：2026-11-02 报告、2026-11-19 关闭（修复为提交 `15f359f4` `fix(okx): remove deprecated websocket port`，2026-11-12，随 PR #8550 于 2026-11-13 合入；社区 PR #8547 于 2026-11-19 关闭未合并）。
- **修复方向**：交易所端点变更要有能力探测与配置化 URL；启动时做私有流心跳/登录校验，失败即熔断下单。

## 4. 模式四：翻转/部分平仓的成本基数对账（Passivbot PR #2413）

- **机制**：Hyperliquid 上跨越零仓位的成交会先平掉旧方向再开新方向；两腿在重叠抓取与缓存重载之间必须保留稳定 ID，已实现 PnL 归平仓腿，两腿按规模分摊普通执行费（开仓腿拿余数）。
- **对账**：在覆盖的历史后缀内，用精确原生数量与已实现 PnL 隐含的入场价区间核对部分平仓；保留一致的结转基数，或在原生 PnL 证据完整一致时推导基数；原生 PnL 与 CCXT `pnl` 相互矛盾时基数证明失效、不改用推导基数；原生 `closedPnl` 为空时才回退使用 CCXT 报告的 `pnl`。
- **状态**：2026-12-03 合并；同版 v9.0.0（2026-12-05）为破坏性重构（波动率距离斜率、1h/1m 偏置修正 EMA 预热、已实现亏损门控记忆），仅 v8 亏损门控激活时强制 `--acknowledge-realized-loss-gate-memory-change`；v8 的 fitness 与检查点绑定旧评估契约，需重跑优化器。

## 5. 同批次相邻缺陷（回测/指标层）

- **HftBacktest #345**：L3 队列模型下，穿价加单撤单后不恢复对侧最优档，永久隐藏卖盘；CME MBO 数据下 17/120 交易日报 `wait_next_feed` 错误 12。
- **HftBacktest #333**：`ROIVectorMarketDepth.best_bid_qty` / `best_ask_qty` 误调价格函数，返回价格而非数量（如 1.0419 而非 23266.0）。
- **VectorBT #947**：`required_return` 被 `omega_ratio` 当作年化率、被 `sortino_ratio` 当作单期率，同一 `stats()` 设置给出矛盾结果（例：`required_return=0.08` 下 Omega 1.301 而 Sortino −18.636）。
- **VectorBT #934**：`drawdown()` / `max_drawdown()` 从首个累计值（已含首期收益）开始记峰，首期亏损被静默忽略（`[-0.5, 0.1, 0.1]` 报最大回撤 0.0）。
- **Freqtrade #13814**：`requirements.txt:37` 钉死存在未修补漏洞的 `orjson==3.13.0`（上游已删除 issue/PR 区），维护者拒绝移除。

## 6. 数值自检（Check 0，示意）

```python
# 非对称回溯窗口：成交按 cmd.start 截断、已完成订单不截断
cmd_start = 100
fills = [("fill_old", 90), ("fill_new", 105)]
orders = [("order_old_done", 90), ("order_new_done", 105)]
kept_fills = [f for f in fills if f[1] >= cmd_start]
kept_orders = [o for o in orders]              # 忽略 cmd.start
print(kept_fills, kept_orders)
# 结果：有已完成订单但无对应成交 → 已成交报告可能滞留在 ACCEPTED

# 10 秒陈旧通知守卫：豁免 open，以及 10 秒内有活动的 Filled / PartiallyFilled；不豁免 Canceled
def guarded(status, age_sec):
    return status == "open" or (status in ("Filled", "PartiallyFilled") and age_sec <= 10)
print(guarded("Canceled", 3))                  # False -> 陈旧通知触发误指派
print(guarded("PartiallyFilled", 3))           # True

# VectorBT required_return 量纲混用（日频、年化 8%）
ann = (1 + 0.08) ** (1 / 365) - 1
print(round(ann, 6), 0.08)                     # 0.000211 vs 0.08，相差约 380 倍
```

## 7. 失效边界与风险

1. **单用户 issue，非审计报告**：上述问题来自 GitHub issue/PR 描述与复现片段，样本量小；是否影响其他交易所/版本需按 release 核对。
2. **修复状态不一**：LEAN #10372/#10298、HftBacktest #345/#333、VectorBT #947/#934 与 Freqtrade #13814 仍为 open；NautilusTrader #5512 已关闭（2026-11-04）、Hummingbot #8524 已关闭（2026-11-19，修复随 PR #8550 合入）、Passivbot PR #2413 已合并（2026-12-03）。上线前需检查所用版本是否包含修复。
3. **不构成通用缺陷声明**：这些是特定版本与配置下的失效模式，不代表引擎在所有场景不可用；但可作为对账回归用例的模板。
4. **模拟盘与实盘差异**：部分问题仅在 live/paper 环境出现（如 #10372 的盘前价同步），回测无法覆盖。
5. **供应链与安全**：Freqtrade #13814 涉及未修补漏洞的依赖；本卡只记录 issue 事实，不提供漏洞利用细节。

## 关联卡片

- [实盘 OMS 对账、恢复与状态机设计](live-oms-reconciliation-and-recovery.md)
- [LEAN 引擎架构评析：五阶段 Algorithm Framework、撮合模型分层与自托管摩擦](lean-engine-architecture.md)
- [NautilusTrader 架构评析：Rust 核心 + Python 绑定与回测实盘同构设计](nautilus-trader-architecture.md)
- [Hummingbot 与 Freqtrade 对比](hummingbot-and-freqtrade-comparison.md)
- [HftBacktest 架构](hftbacktest-architecture.md)
- [Passivbot 架构审计](passivbot-architecture.md)
- [VectorBT 模拟假设与陷阱](../03-backtesting-validation/vectorbt-simulation-assumptions.md)
- [交易基础设施安全：OpSec、机密隔离与供应链](trading-infrastructure-opsec-secrets-and-supply-chain.md)
