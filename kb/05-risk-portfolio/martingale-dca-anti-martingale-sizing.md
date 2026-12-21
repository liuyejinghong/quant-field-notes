---
id: risk-martingale-dca-anti-martingale-sizing
title: "马丁格尔、定投 DCA 与反马丁加仓：有限资金破产数学与生产去毒化"
domain: 05-risk-portfolio
subdomain: position-sizing
kind: concept
markets: [multi-asset, crypto-perp, crypto-spot, equities, futures]
tags: [martingale, dca, dollar-cost-averaging, anti-martingale, pyramiding, gambler-ruin, position-sizing, negative-skew]
evidence: practitioner
sources:
  - "Kelly, J. L. (1956). A New Interpretation of Information Rate. Bell System Technical Journal."
  - "Edward O. Thorp (2006), The Kelly Criterion in Blackjack, Sports Betting, and the Stock Market"
  - "enarjord/passivbot (Unlicense), passivbot-rust/src/{entries.rs, closes.rs, dynamic.rs} 源码审计"
  - "hummingbot/hummingbot (Apache-2.0), hummingbot/strategy_v2/executors/dca_executor/dca_executor.py 源码审计"
  - "suoha888/Trader-Archives (MIT) — 17zxhold (@17zxhold) profit-pyramiding (“滚仓”) practice; ztzzbtc (@ZTZZBTC) exhaustion-tactics postmortem (heuristic)"
updated: 2026-12-11
summary: "马丁格尔是“越亏越加倍”的反凯利仓位规则：有限资金下每周期期望为零或负，破产概率随可承受加倍次数指数下降却永不为零；定投 DCA 只降方差不造 Alpha，反马丁/金字塔才是与凯利同向的加仓方式。"
---

# 马丁格尔、定投 DCA 与反马丁加仓：有限资金破产数学与生产去毒化

> **核心判断**：三种“加仓”规则的分水岭在于**仓位随盈亏的变化方向**——马丁格尔越亏越加（负偏度、高胜率、一次归零），时间维定投 DCA 按日历等额加（只降方差、不造 Alpha），反马丁 / 金字塔只加浮盈仓（正偏度、低胜率、与凯利同向）。有限资金下马丁格尔的每周期期望恒为 $s\left(1-(2q)^n\right)$，公平赌局下恰为零、含费用后为负；生产系统能做的只是**去毒化**（敞口硬上限 + 次几何倍数 + 显式认亏），而不是把它变成正期望。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 进阶 | 单周期到数月 | 加密现货 / 永续、外汇、任何带“摊平”冲动的账户 |

## 1. 三种加仓规则一张表

| 维度 | 马丁格尔 Martingale | 时间维定投 DCA | 反马丁 / 金字塔 Anti-Martingale |
|---|---|---|---|
| 触发维度 | 价格维：按亏损幅度加仓 | 时间维：按日历等额买入 | 价格维：按浮盈幅度加仓 |
| 仓位函数 | 亏损后按 $m^k$ 放大（典型 $m=2$） | 每期常数 $s$ | 盈利后按 $m^k$ 放大，亏损即停 |
| 偏度 / 胜率 | 负偏、极高胜率 | 近似标的本身 | 正偏、低胜率 |
| 盈利来源 | 无（公平赌局下 EV = 0） | 标的漂移 $\mu$ | 趋势持续性（$H>0.5$ 类体制） |
| 典型死法 | 单边趋势耗尽资金后一次强平 | 漂移为负时“纪律性亏损” | 震荡市反复止损 |
| 与凯利关系 | 反凯利：回撤越大下注越大 | 与凯利无关 | 凯利的离散化：余额越大下注越大 |

术语提醒：概率论的“鞅”（martingale process，条件期望等于当前值）与交易语境的“马丁格尔策略”（亏损后加倍）是两回事；做市、短期反转文献里的“价格是鞅”指前者，见[术语表](../01-foundations/glossary.md)。

## 2. 有限资金下的马丁格尔数学

### 2.1 每周期期望与破产概率

设基注 $s$、每次输后把注翻倍、赢即停并重新从 $s$ 开始（一个“周期”）；账户总资金 $B$ 能承受的最多尝试次数 $n$ 满足：

$$s\left(2^n - 1\right) \le B < s\left(2^{n+1} - 1\right)$$

单次胜率 $p$、败率 $q = 1 - p$。一个周期要么连输 $n$ 次损失全部投入 $s(2^n - 1)$（概率 $q^n$），要么在此之前赢一次拿到 $+s$（概率 $1 - q^n$），因此：

$$\mathbb{E}[\text{周期 PnL}] = s\left(1 - q^n\right) - s\left(2^n - 1\right)q^n = s\left[1 - (2q)^n\right]$$

- 公平赌局 $q = \tfrac{1}{2}$ 时 $\mathbb{E} = 0$ **对任何 $n$ 都成立**——加倍只改变盈亏分布的形状，不改变期望；
- 任何真实赌局 $q > \tfrac{1}{2}$（费用、滑点、资金费、对手方抽水）时期望严格为负，且 $n$ 越大越负；
- 无限资金对应 $n \to \infty$：破产概率 $q^n \to 0$ 但所需资金 $2^n s \to \infty$，“有限期限内必胜”是用无限尾换来的幻觉。

### 2.2 可承受加倍次数表

| 基注占账户比例 $s/B$ | 最多尝试次数 $n$ | 满仓占用资金 $(2^n-1)s/B$ | 每周期破产概率 $q^n$（$q=1/2$） | 破产前平均赢取的周期数 |
|---|---|---|---|---|
| $1/1000$ | 9 | $51.1\%$ | $1/512 \approx 0.20\%$ | 约 511 |
| $1/100$ | 6 | $63.0\%$ | $1/64 \approx 1.56\%$ | 约 63 |
| $1/50$ | 5 | $62.0\%$ | $1/32 \approx 3.13\%$ | 约 31 |
| $1/20$ | 4 | $75.0\%$ | $1/16 = 6.25\%$ | 约 15 |
| $1/10$ | 3 | $70.0\%$ | $1/8 = 12.5\%$ | 约 7 |

破产前平均赢取的周期数 $= (1 - q^n)/q^n = 2^n - 1$（$q = 1/2$ 时），乘以 $s$ 恰等于一次破产的损失 $s(2^n - 1)$——这就是“期望为零”的直观形式：**胜率趋近 100% 的代价是一次性亏光此前全部盈利并搭上大部分本金**。

### 2.3 负偏度与圣彼得堡同构

- 收益分布是“大概率小赚、极小概率巨亏”的极端负偏；夏普、胜率、盈亏比全部失真，验收必须看**偏度、最大回撤、Ulcer 指数与单次最大亏损占比**，见[风险调整指标深挖](../03-backtesting-validation/risk-adjusted-metrics-deep-dive.md)。
- 与圣彼得堡悖论同构：不截断时期望“无限”（马丁格尔是“必胜”），截断后结论完全由尾部决定（马丁格尔是“一次归零”）。任何宣称“马丁格尔胜率 99%+”的回测，等价于在报告截断前的期望。
- 多币种同时运行不分散：加密暴跌日相关性趋向 1，各币种的 DCA 层级同时满仓，账户级破产概率不是单币的 $q^n$ 而是联合尾部的，见[相关性崩溃与分散化失效](correlation-breakdown-and-diversification.md)。

### 2.4 从赌桌到 K 线：价格维 DCA 的参数映射

| 赌桌 | 价格维 DCA / 加倍网格 | 已审计实现 |
|---|---|---|
| 基注 $s$ | 首单量 × 首单价 | `initial_qty_fraction`（passivbot）、首层报价量（Hummingbot） |
| 翻倍 $m = 2$ | 加仓倍数 | `reentry_qty_multiplier`（passivbot 默认 1.1436）、等报价量（Hummingbot） |
| 可承受次数 $n$ | 层数上限，由 $s(2^n-1) \le B$ 反推 | `max_entry_position_adjustment`（Freqtrade）、层级列表长度（Hummingbot） |
| 单次胜率 $p$ | 触及止盈前不触及再入场的概率 | 由间距与波动率决定，策略者只能选间距 |
| 赌场抽水 | 手续费 + 滑点 + 资金费 | 让 $q > 1/2$ 的全部来源 |

价格维 DCA 与赌桌的唯一区别是止盈作用于**整个持仓的均价**而非最后一注：赢一次要同时回收之前所有层的亏损，等价于赌桌的“赢回全部”版本，总投入按 $s(m^n - 1)/(m - 1)$ 增长。把 $m$ 从 2 降到 1.14 只是把 $2^n$ 换成 $(m^n - 1)/(m - 1)$，降低的是单次爆仓深度，不改变“资金有限 ⇒ 尾部决定一切”的结构；因此第 2 节的破产概率表在 DCA 上读作“层数–满仓占比–单次最大亏损”表。

## 3. 时间维 DCA vs 一次性投入

把 $S_0$ 在 $n$ 期等额投入（每期 $S_0/n$），对比一次性投入，设标的对数漂移 $\mu$、暂不计摩擦：

$$\mathbb{E}[V_{\text{DCA}}] = \frac{S_0}{n}\sum_{i=1}^{n} e^{\mu (T - t_i)} \;\le\; S_0 e^{\mu T} = \mathbb{E}[V_{\text{Lump}}] \quad(\mu > 0)$$

- 每一期资金在场时间更短，漂移为正时定投的期望终值严格更低；$\mu = 0$ 时两者期望相等（鞅），漂移为负时定投“亏得更少”只是因为暴露更少。
- 定投真正降低的是**买入成本的离散度**与择时风险，属于资金流管理工具，不是 Alpha 来源；它与价格维的“摊平 DCA”是两回事——后者本质是次几何马丁格尔，适用第 2 节全部结论。
- 若要靠波动赚钱，必须叠加**再平衡**（买入弱势、卖出强势），即再平衡溢价 / 波动率收割，见[波动率拖累卡第 4 节](volatility-drag-and-leverage-decay.md)。

## 4. 反马丁 / 金字塔加仓 vs 凯利

- 规则：只在浮盈达到预设 $k \cdot \text{ATR}$ 时加仓，并把整体止损上移到新一层的盈亏平衡点，单笔风险保持常数（海龟 N 单位即此实现，见[海龟唐奇安突破](../02-strategies/multi-asset/turtle-donchian-breakout.md)）。
- 收益分布：正偏、低胜率、依赖趋势持续（Hurst $H > 0.5$ 类体制，见[Hurst 指数与方差比](../01-foundations/hurst-exponent-and-variance-ratio.md)）；震荡市会连续被止损，必须与趋势过滤器或波动率目标同用。
- 与凯利同向：凯利仓位 $f^* = \mu/\sigma^2$ 是**按当前余额比例下注**，余额增长则注额增长、回撤则注额收缩；反马丁正是这一规则的离散化。马丁格尔恰好相反——回撤越深注额越大，等价于让有效凯利系数随回撤递增，必然穿过 $2f^*$ 的零增长边界，见[凯利公式](kelly-criterion.md)。一句话：**马丁格尔 = 反凯利**。

### 4.1 实战变体：浮盈滚仓的硬性前提（`heuristic`）

小资金实战者口中的“滚仓”是反马丁的离散化版本，但只有满足以下全部条件时才与亏损倍投本质相反，缺一条就退化为另一种形式的加杠杆：

| 要素 | 滚仓规则 | 与马丁格尔的对照 |
|---|---|---|
| 加仓触发 | 仅当浮盈 ≥ $k \cdot \text{ATR}$ 或 ≥ 预设涨幅时加仓 | 马丁格尔在浮亏时加仓 |
| 资金来源 | 加仓保证金来自浮盈，不注入新本金 | 马丁格尔依赖外部本金续命 |
| 止损迁移 | 每次加仓后把整体止损抬到**新成本位 + 费用**的保本点 | 马丁格尔没有止损，只有“再等一档” |
| 单笔上限 | 单笔保证金不超过预设上限，总名义有硬顶 | 马丁格尔仓位按 $m^k$ 无顶增长 |
| 退出 | 止损被抬后即为“免费期权”，最差保本离场 | 最差情形是全部层级同时套牢 |

反杀警示：浮盈滚仓的正偏度是用**回撤放大**换来的——仓位越滚越大，止损距离 × 放大后的仓位意味着一次正常回吐就会抹掉大部分浮盈；若价格跳空穿过保本止损，“免费期权”会以远低于保本价的成交变成实亏。公开叙事里“滚仓成功”的样本几乎全部来自单边行情中的幸存者，同一批人在其他阶段的滚仓爆仓记录不会被晒出来；有实战者自述其滚仓多单在疲劳战术下被耗死后，才重建为带硬止损的系统。结论：滚仓可以当作反马丁的执行细节，但不能被当作独立 Alpha。

## 5. 生产去毒化：把马丁类骨架做成能活的系统

开源实现里没有“真马丁格尔”，只有被护栏阉割后的次几何 DCA：

| 护栏 | 作用 | 已审计实现事实 |
|---|---|---|
| **钱包敞口硬上限** | 把“最大库存”从价格路径问题变成常数 | `passivbot` `entries.rs::calc_cropped_reentry_qty`：成交后钱包敞口超过上限 × 1.01 时按线性插值把本次量裁到上限；默认 `total_wallet_exposure_limit_ratio = 1.5` |
| **次几何倍数** | 把 $2^k$ 改成 $m^k$ 且 $m < 2$ | `passivbot` 默认 `reentry_qty_multiplier = 1.1436`，优化边界 `[0.1, 1.7]`；初始量 `initial_qty_fraction = 0.00658` |
| **动态间距** | 越深越难触发、波动越大间距越宽 | `dynamic.rs::checked_dynamic_distance`：间距 = base + max(0, 敞口比 × exposure_slope + 1h 对数振幅 EMA × slope_1h + 1m 对数振幅 EMA × slope_1m) |
| **显式认亏** | 用小亏预算替代“扛到爆仓” | `passivbot` unstuck 模块：`loss_allowance_fraction = 0.445%`，触发敞口比 0.4555，允许以负阈值平仓认亏；`close.threshold_base` 优化边界 `[−0.03, 0.03]` 允许负阈值 |
| **总敞口止损先于满仓** | 摊低阶段就有保护 | Hummingbot `DCAExecutor`：`DCAMode.MAKER` 下 `control_stop_loss` 要求 `all_open_orders_executed and net_pnl_pct <= -stop_loss`——**全部层级成交前止损不生效**；TAKER 模式用 `net_pnl_quote <= -max_loss_quote`，其中 `max_loss_quote = max_amount_quote × stop_loss` |

两个必须自己补的坑：

1. **均价口径**：Hummingbot `target_position_average_price = Σ(价 × 报价量) / Σ报价量` 是报价量加权的算术平均，不是真实 VWAP $\sum q / \sum (q/p)$。等报价量在 100 / 85 / 75 买入时，真实 VWAP 为 85.48，代码给 86.67，**高估盈亏平衡价** 1.40%；间距越宽偏差越大，止盈与止损都会提前误判。
2. **层数与资金费预算**：`passivbot` 默认 `max_positions = 10`、`leverage = 10`，但真正决定生死的是“全部层级成交后的名义 / 余额”而非杠杆设置；永续多头 DCA 还要预留 $3 \times 365 \times \bar{F} \times$ 名义 的年化资金费预算（$\bar{F}$ 为平均 8 小时费率），见[资金费率基差](../02-strategies/crypto/funding-rate-basis.md)。

## 6. 上线前验收清单

- [ ] 最大层数与每层数量由“全部成交后名义 / 余额 ≤ 上限”反推，而不是先定层数再算资金；
- [ ] 加仓倍数 $m < 2$，并在回测里对 $m$ 做单调性检查（$m$ 越大回撤越深而非收益越高，才说明护栏生效）；
- [ ] 摊低阶段就有总敞口止损，不以“全部层级成交”为前提；
- [ ] 盈亏平衡价用真实 VWAP $\sum q / \sum (q/p)$ 而非报价量加权算术平均；
- [ ] 报告偏度、最大回撤、Ulcer 与单次最大亏损占比，不报告胜率与夏普；
- [ ] 永续版预算年化资金费 $3 \times 365 \times \bar{F} \times$ 名义，并用队列感知引擎复核成交率。

## 失效方式与反面证据

1. **脱锚接刀（信用型归零）**：2022 年 5 月 UST 脱锚期间，大量资金在 Curve 池失衡、脱锚超出正常做市价差后仍按网格 / DCA 持续抄底，标的不是“跌多了会回来”的均值回归过程而是信用破产，加仓规则把仓位精准加在归零路径上；见[LUNA / UST 脱锚尸检](../07-postmortems-cases/case-defi-luna-ust-depeg-2022.md)。
2. **二元期权与信号倍投**：以“固定赔付 + 倍投”招揽的二元期权 / 信号群机器人，单笔期望为负（赔付率不足 100% 且平台是对手方），叠加马丁格尔后只是把负期望的方差推到极限，赢的周期全部属于平台抽水之前的零和再分配。
3. **“公平赌局 EV = 0”在现实中不存在**：Taker 费、滑点、资金费与点差让每次“翻倍”的真实败率高于名义败率，$q > 1/2$ 使 $s[1-(2q)^n]$ 在任何 $n$ 下都为负；回测里看似正期望的马丁格尔，几乎都来自 K 线内乐观撮合与同根先止盈后入场的顺序假设，见[回测引擎真实度陷阱](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)。
4. **护栏不是免费的**：敞口上限把“理论上的必胜”截断成“上限处停止加仓然后随价格继续下跌”，次几何倍数降低单次爆仓概率但也把单格收益压到接近费用，unstuck 认亏把负偏度换成一系列小亏——三者合起来是另一张普通的、带止损的均值回归损益表，而不是圣杯，见[Passivbot 架构审计](../06-research-systems/passivbot-architecture.md)。
5. **多币种联合尾部**：10 个币种各自 60% 满仓上限在崩盘日同时触发，账户级回撤是各自底仓之和再乘以同日跌幅，单币回测的 Ulcer 与最大回撤都不可外推。

## 关联卡片

- [网格交易与马丁格尔的数学本质](../02-strategies/crypto/crypto-grid-trading.md)
- [凯利公式与机构仓位管理](kelly-criterion.md)
- [波动率拖累与再平衡溢价](volatility-drag-and-leverage-decay.md)
- [回撤熔断与退出纪律](drawdown-circuit-breakers-and-exit.md)
- [期货与永续合约保证金仓位计算](futures-and-margin-sizing.md)
- [Passivbot 架构审计](../06-research-systems/passivbot-architecture.md)
- [Hummingbot 与 Freqtrade 框架对比](../06-research-systems/hummingbot-and-freqtrade-comparison.md)
- [海龟唐奇安突破（反马丁实践例）](../02-strategies/multi-asset/turtle-donchian-breakout.md)
- [资金体量分层进化：杠杆递减阶梯、市场容量迁移与跟单逆向选择](capital-tier-leverage-ladder-and-venue-migration.md)
