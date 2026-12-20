---
id: sys-polymarket-orderbook-archive-data-layer-and-nine-traps
title: "Polymarket 历史订单簿归档数据层：V1–V3.1 语料分级、9 大统计陷阱与回放边界"
domain: 06-research-systems
subdomain: data-sources
kind: architecture
markets: [prediction-markets, crypto-spot, defi]
tags: [polymarket, orderbook, data-quality, backtesting, prediction-markets, archive, timestamp, replay]
evidence: practitioner
sources:
  - "PendulumFlow, Polymarket Orderbook Archive — llms.txt（data spec、corpora quality、9 traps）, https://archive.pendulumflow.com/llms.txt（仅读归档规范文本，未下载 Parquet 独立复核审计数字）"
updated: 2026-12-20
summary: "PendulumFlow 四套 Polymarket 历史订单簿语料（PMXT v1/v2、AG6、原生 v3/v3.1）覆盖率与时间戳语义不可互换；回放须避开从均值价差、成交推深度到 touch-is-not-fill 的 9 大统计陷阱。"
---

# Polymarket 历史订单簿归档数据层：V1–V3.1 语料分级、9 大统计陷阱与回放边界

> **核心判断**：历史订单簿归档不是“下载下来就能回放”的同质数据。PendulumFlow 的四套 Polymarket 语料在覆盖率、幽灵成交、时间戳语义与去重规则上彼此不兼容：V1 约三分之一市场缺失且近半成交为 phantom fills，V2 覆盖率 0.8707 且无 sequence，AG6 仅单源 136/333 小时，原生 V3 审计小时 1.0000 但 sequence 仅 collector-local；回放前还必须绕开 9 个“算得出但意义全错”的统计陷阱。

> **口径**：本卡仅依据 PendulumFlow 公开归档规范文本整理，未下载 Parquet 独立复核覆盖率、phantom fills 与 incident 统计；四套语料不可直接拼接成单一连续序列。

## 1. 四套语料分级与不可互换性

| 语料 | 时间跨度 | 结构与关键事实 | 质量分级 | 覆盖率与审计结论 |
| :--- | :--- | :--- | :--- | :--- |
| `pmxt/v1` | 2026-02-21T18 – 2026-04-16T05 | 无 trade/tx hash；23 小时为零行（其中尾部 21 小时为占位），实际最后有数据 2026-04-15T08 | severe | 对链上成交市场覆盖 65.00%（小时范围 32.24%–99.94%）；约 46%–48% 为 venue 报告后被合约拒绝的 phantom fills；1,224/1,283 小时无 v2 对照 |
| `pmxt/v2` | 2026-04-13T19 – 2026-08-09T23 | 16 列；price_change 约 99.7%；无 sequence；59 个同名文件字节不同 | moderate | 覆盖 0.8707（六小时范围 0.4524–0.9939）；六个预选审计小时合计 2,703 个已交易市场无书（非全语料固定名单）；2,834 小时均有文件；每小时市场数 19,431→117,945（约 6.07×） |
| `third-party/ag6` | 2026-08-01T13 – 2026-08-15T09（单源 136/333 小时） | 第三方单一来源；抽样未见 phantom；AG6 稀疏不是覆盖缺口 | mild | 覆盖 0.9977；小时占比 136/333 = 40.84%（规范记为 41%） |
| 原生 `v3` / `v3.1` | v3：2026-08-18T06 – 2026-10-30T18；v3.1：现行格式 | v3 用 us 接收时间；sequence 仅 collector-local，仅在 2026-08-24T05 测得唯一 84,148,495 行；1,321 小时含 25–28 字段。v3.1 为 lean+provenance，row_ordinal 唯一，timestamp+recv_lag_ms，manifest 索引，mirror_dropped 与 twin check 差异；10 月预览样例含 `mirror_dropped` 但无 twin check，不要假定 v3.1 单行即完整事件；`v3/` 下载于 `2026-12-24T00:00Z` 停止 | v3 native 审计六小时覆盖 1.0000 | 不同格式版本间不可混用；v3 审计结论不可外推到 v3.1 |

- **不可互换性**：覆盖率、phantom 率、时间戳语义（venue timestamp、us 接收时间、collector-local sequence）与去重规则各不相同；把四套语料直接拼成一条“长历史”会同时引入缺失、重复与幽灵成交。
- **市场膨胀**：V2 每小时市场数从 19,431 增至 117,945（约 6.07×），覆盖率分母随时间剧烈变化；跨月比较必须按小时与市场重算分母，不能直接比较原始成交笔数。
- **覆盖率不是单一数字**：V1 的 65.00% 是整体覆盖，小时范围可低至 32.24%；V2 的 0.8707 同样伴随 0.4524–0.9939 的六小时波动；任何回测都必须按实际回放窗口核验覆盖率。

## 2. v3.1 重发、镜像去重与许可边界

- **565 小时重发**：2026-10-29T12 至 2026-11-21T23（含首尾 564 小时）加 2026-11-22T01 单小时，共 565 小时于 2026-11-24~27 重发。原因是许多市场两个互补 token 都有行，保留单 token 后 checksum 改变；旧下载必须重取。
- **mirror twin 去重**：互补 token 行多为 mirror twin；按资产或按市场聚合并声明规则，`token_events` 仅用于 v3.1 预览样例读回 mirror twin，不能把两 token 行直接相加。
- **source_witness 语义**：`source_witness` 只是 merge 选中的机器，不代表收到比例或速度；比较到达时间必须限定单一 witness，事件时间用 venue timestamp，接收延迟看 `recv_lag_ms`。
- **事件与限流**：27 条 incident 有机器可读 `INCIDENTS.json`；接口限流 40 req/10s，遇到 429 等待 30–60s，不应绕过。
- **许可边界**：PendulumFlow 归档为 CC BY-NC 4.0（商用需另获授权），PMXT 语料为 CC BY 4.0；二者许可不同，不可把非商用归档直接用于商业数据服务。

## 3. 9 大“算得出但意义全错”统计陷阱对照表

| 陷阱 | 常见错误算法 | 为什么意义全错 | 正确口径或边界 |
| :--- | :--- | :--- | :--- |
| `spread-from-means` | 用日均/小时均报价价差或成交均价差代替成交时点盘口价差 | 均值不是可成交最优报价，受成交方向、稀疏度与分布影响 | 读同一时点盘口 best bid/ask；v2/AG6 的 `best_bid/best_ask` 常为空，需自行计算；否则只能标注为估算口径 |
| `depth-from-fills` | 用成交量或成交笔数推算订单簿深度 | 成交是已消耗流动性，不能反推挂单深度 | 用 book snapshot 的档位挂单量（book snapshot 是周期性的，v1 约每 2–3 分钟）；无快照时不得声称深度 |
| `intertrade-gaps` | 用相邻成交时间差推断订单簿更新间隔、流动性节奏或精确成交间隔 | 历史文件中相邻成交的精确时间间隔不可得：毫秒时间戳可能并列且导出顺序不保证；`pmxt` 时代间隔仅为近似；`v3` `sequence` 仅在一小时审计内测得唯一且属 collector-local；微秒 `timestamp_received` 更细但不等于精确 | 成交间隔只能描述近似成交节奏，不能当 book 更新频率或精确间隔；更新频率用同一 book 序列时间戳 |
| `complement-volume` | 把 Yes 与 No 两 token 的成交都加总为市场成交量 | 同一笔交易的双腿互补镜像被重复计 | 按资产或按市场聚合并声明规则；`token_events` 仅用于 v3.1 预览样例读回 mirror twin 并去重 |
| `wash-from-equality` | 看到同价、等量、双边对称成交就判为洗量/对倒 | 相等可能来自互补镜像、普通做市、单参与者同时持有两端或制造对手腿 | 需账户或订单级证据；价格相等不构成洗量证据 |
| `people-from-addresses` | 把唯一地址数当独立参与者人数 | 一人多地址、合约/代理地址与一地址多策略都会扭曲 | 只能称地址数，不能称人数 |
| `turnover-without-oi` | 用成交量/成交额算换手率却无未平仓量（OI）分母 | 预测市场份额没有统一 OI 口径，“换手率”无定义 | 明确口径或不做换手率结论，避免伪指标 |
| `latency-from-mixed-witnesses` | 混合不同 `source_witness` 机器计算到达差或延迟 | witness 是 merge 选中的机器而非收到比例/速度；跨机器时钟与接收差会污染 | 单 witness 内比较；事件时间用 venue timestamp，接收延迟看 `recv_lag_ms` |
| `touch-is-not-fill` | 价格触碰挂单价就记成交 | 队列位置、擦边与部分成交使触碰不等于成交；把触碰当成交会高估成交数且低估成交成本（逆向选择） | touch 只能当成交概率与收益上界，需保守穿透或队列模型 |

## 4. 回放与拼接边界

- **先固定语料版本与时间窗**：不混用 v1、v2、ag6、v3、v3.1 的覆盖率与字段；跨版本拼接前必须显式声明缺口与语义差异。
- **V1 只做粗粒度研究**：可用于市场覆盖与市场层面存在性研究，不能用于盘口价差、深度或延迟结论；phantom fills 约 46%–48%，23 小时零行（其中尾部 21 小时为占位）。
- **V2 重放前做字节校验**：无 sequence 且 59 个同名文件字节不同（v1/v2 同名文件字节不同，勿按 basename 作键）；须用哈希/checksum 校验，并对账链上成交以识别缺书市场（六个预选审计小时合计 2,703 个已交易市场无书，非全语料固定名单）。
- **V3 的 sequence 不是全局撮合序列**：仅 collector-local，只在 2026-08-24T05 测得唯一 84,148,495 行；接收时间不能当事件时间。
- **V3.1 校验重发后 checksum**：565 小时已重发；10 月预览样例含 `mirror_dropped` 但无 twin check，不要假定 v3.1 单行即完整事件；`v3/` 下载于 `2026-12-24T00:00Z` 停止；对互补 token 按 `token_events` 读回并去重。
- **延迟结论必须单 witness**：混合 witness 会把机器到达差误报成市场延迟；touch 仅作上界。

## 5. Python 验算与合成小表演示

```python
from datetime import datetime, timezone

# 1) v3.1 重发窗口：2026-10-29T12 至 2026-11-21T23（含首尾）+ 2026-11-22T01 单小时
def inclusive_hours(a, b):
    ta = datetime.fromisoformat(a).replace(tzinfo=timezone.utc)
    tb = datetime.fromisoformat(b).replace(tzinfo=timezone.utc)
    return int((tb - ta).total_seconds() // 3600) + 1

main_window = inclusive_hours("2026-10-29T12:00", "2026-11-21T23:00")
reissue_hours = main_window + 1
assert main_window == 564 and reissue_hours == 565

# 2) AG6 小时占比与 v2 市场膨胀倍数
ag6_share = 136 / 333
growth = 117945 / 19431
assert abs(ag6_share - 0.4084) < 1e-3
assert abs(growth - 6.07) < 0.01

# 3) 合成小表：complement-volume 双腿重复计
fills = [
    {"market": "M1", "token": "YES", "size": 100, "witness": "w_a", "venue_ts": 1000, "recv_ts": 1250},
    {"market": "M1", "token": "NO",  "size": 100, "witness": "w_a", "venue_ts": 1000, "recv_ts": 1260},
]
naive_volume = sum(f["size"] for f in fills)
dedup_volume = sum(f["size"] for f in fills if f["token"] == "YES")
assert naive_volume == 200 and dedup_volume == 100  # 双腿镜像导致 2x 重复计

# 4) 合成小表：touch-is-not-fill 把触碰当整单成交
order_qty = 100
printed_at_touch = 5  # 该价位实际仅成交 5 份
touch_fill = order_qty
observable_cap = printed_at_touch
assert touch_fill / observable_cap == 20.0  # 触碰口径高估 20 倍

# 5) 合成小表：source_witness 跨时钟污染
events = [
    {"witness": "w_a", "venue_ts": 1000, "recv_ts": 1200},
    {"witness": "w_b", "venue_ts": 1000, "recv_ts": 1800},
]
single_witness_lag = [e["recv_ts"] - e["venue_ts"] for e in events if e["witness"] == "w_a"]
mixed_clock_gap = max(e["recv_ts"] for e in events) - min(e["recv_ts"] for e in events)
assert single_witness_lag == [200]
assert mixed_clock_gap == 600  # 混用 witness 把两台机器的到达差误报成延迟

print(f"reissue_hours={reissue_hours}, ag6_share={ag6_share:.2%}, market_growth={growth:.2f}x")
print(f"volume naive={naive_volume} dedup={dedup_volume}; touch_overestimate={touch_fill/observable_cap:.0f}x")
print(f"single_witness_lag={single_witness_lag[0]}ms mixed_clock_gap={mixed_clock_gap}ms")
```

运行输出：

```text
reissue_hours=565, ag6_share=40.84%, market_growth=6.07x
volume naive=200 dedup=100; touch_overestimate=20x
single_witness_lag=200ms mixed_clock_gap=600ms
```

- **565 小时**：2026-10-29T12 至 2026-11-21T23 按小时闭区间为 564 小时，加 2026-11-22T01 单小时为 565 小时，与重发窗口声明一致。
- **40.84% 与 6.07×**：136/333 = 40.84%（规范四舍五入为 41%）；117,945/19,431 = 6.07×，说明 V2 的市场数增长约 6 倍。
- **合成小表**：双腿镜像使成交量从 100 变 200；触碰即按整单 100 份成交而该价位实际仅 5 份，高估 20 倍；混用两台 witness 会把 200ms 单机延迟误报成 600ms 到达差。

## 6. 失效方式与回放陷阱

1. **仅读规范未独立复核**：覆盖率、phantom fills、incident 数量均来自归档规范文本，未下载 Parquet 复算；落地前应按实际窗口抽样复核。
2. **语料拼接幻觉**：四套语料覆盖率与时间戳语义不同，直接拼接会制造不存在的连续历史与虚假流动性。
3. **phantom fills 与零行占位**：V1 约 46%–48% 成交为 venue 报告后被合约拒绝的幽灵单，且 23 小时为零行（其中尾部 21 小时为占位）；不清洗直接回放会同时高估成交并错判市场活跃度。
4. **touch-is-not-fill 上界误用**：把触碰当成交会高估成交率与收益；touch 只能作为上界，真实回放需保守穿透或队列模型。
5. **source_witness 与时钟污染**：`source_witness` 不是速度或收到比例；跨 witness 比较会把机器到达差误读为市场延迟。
6. **许可与限流**：PendulumFlow 为 CC BY-NC 4.0，商用需另获授权；接口限流 40 req/10s，429 等待 30–60s，不得绕过。
7. **v3.1 旧下载过期**：565 小时重发后 checksum 已变，旧文件与缓存必须重取并按 manifest 校验。

## 关联卡片

- [Polymarket 实盘对账：6 位小数 Overfill、结算状态机与 Protocol V2 权限边界](prediction-market-live-reconciliation-overfills-and-settlement.md)
- [Polymarket 套利实战：NegRisk 多结局荷兰账本、py-clob-client 下单签名陷阱与跨平台 / UMA 预言机风险](../04-execution-microstructure/polymarket-arbitrage-negrisk-and-oracle-risk.md)
- [预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计](../02-strategies/market-microstructure/prediction-market-clob-market-making.md)
- [量化数据源、券商 API 与免费替代清单](data-sources-and-brokers.md)
- [链上数据：链上指标、资金流与地址标签](../04-execution-microstructure/onchain-data.md)
