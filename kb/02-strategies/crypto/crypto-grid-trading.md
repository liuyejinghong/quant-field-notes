---
id: strat-crypto-grid-trading
title: "网格交易与马丁格尔的数学本质：短伽马收益结构与单边破产条件"
domain: 02-strategies
subdomain: crypto
kind: strategy
markets: [crypto, fx]
tags: [grid-trading, martingale, short-gamma, mean-reversion, tail-risk, crypto, dca, funding]
evidence: practitioner
sources:
  - "Avellaneda, M. & Stoikov, S. (2008). *High-frequency trading in a limit order book.* Quantitative Finance (库存做市理论与网格同构性)."
  - "Taleb, N. N. (2012). *Antifragile.* (关于负偏度、短伽马与黑天鹅破产风险的数学分析)"
  - "hummingbot/hummingbot (Apache-2.0), hummingbot/strategy_v2/executors/grid_executor/grid_executor.py 源码审计（等差分层、逐层独立止盈、limit_price 全局止损）"
  - "enarjord/passivbot (Unlicense), passivbot-rust/src/{entries.rs, closes.rs, limit_fills.rs} 源码审计"
  - "FMZ Digest 11014, 网格不该决定仓位：用分数凯利给只做多网格加一道资金预算, 发明者量化-小小梦, https://www.fmz.com/digest-topic/11014（作者研究原型自述，未经独立审计）"
updated: 2026-12-19
summary: "网格交易是预设区间内的离散化被动做市（Short Gamma）：区间内损益分段线性凹、每往返赚一格；破位后退化为满仓多头线性亏损，马丁格尔加仓则指数级放大；鞅价格下期望 PnL 等于负的手续费。"
---

# 网格交易与马丁格尔的数学本质：短伽马收益结构与单边破产条件

> **核心判断**：网格交易既不是“印钞机”，也不仅仅是“心理安慰”——它在数学上等价于在预设区间内持续卖出跨式期权（Short Strangle / Short Gamma）：只要价格反复穿过网格线就稳定赚取价差，一旦单边突破区间边界，库存亏损将以线性（等量网格）或指数级（马丁格尔加仓）吞噬此前全部利润。鞅价格下它的期望总 PnL 恰等于负的手续费；所谓正期望只能来自区间内均值回归强于费用，或多头网格的方向性 β。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 长期挂单运行（7×24 小时） | 加密现货与永续合约（BTC/ETH 及高流动性山寨币）、外汇震荡交叉盘 |

## 1. 核心机制与经济逻辑

网格交易（Grid Trading）将价格区间 $[P_{\min}, P_{\max}]$ 划分为 $N$ 格，每跌一格挂买单、每涨一格挂卖单（或对已成交买单上移一格挂卖单）：

- **做市价差收割（Grid Profit）**：每当价格完成一次“下跌穿过格线 $i$ $\to$ 回升穿过格线 $i+1$”的往返波动，策略锁定 $\Delta P$（等差网格）或 $r-1$（等比网格）的已实现利润，对应期权视角中的时间价值（Theta）正收益。
- **Short Gamma 负凸性敞口**：设初始价格在区间中点，随着价格单边下跌，持仓多头库存线性增加（若是马丁格尔加倍网格，仓位按 $2^k$ 指数膨胀），组合对价格的二阶导数 $\partial^2 V / \partial P^2 < 0$。单边走势越剧烈，浮亏加速度越快。
- **理论谱系**：固定价差、保留价不随库存偏斜的网格是 Avellaneda-Stoikov / GLFT 做市模型的退化形式；CEX 网格则是把 AMM 集中流动性“离散化搬到链下”，被动成交的即时逆向选择就是 LVR，见[做市核心模型](../../04-execution-microstructure/avellaneda-stoikov-and-glft-mm.md)与[LVR 卡](../../04-execution-microstructure/uniswap-v3-lvr-and-jit.md)；多头 Gamma 对冲的 Δ 对冲 PnL 是它的镜像，见[Gamma Scalping](../options-volatility/gamma-scalping.md)。

## 2. 逐格盈亏与库存公式

### 2.1 等差等量网格的损益形状

等基础量 $q$、步长 $\Delta$、初始空仓从上往下铺买单。价格连跌 $k$ 格后，累计买入 $kq$，未实现盈亏为

$$\text{UPnL}(k) = q\sum_{j=1}^{k}(P_j - P_k) = -q\Delta\cdot\frac{k(k-1)}{2}$$

每完成一次“跌一格再涨一格”的往返已实现 $+q\Delta$。于是：

- **区间内**：损益关于价格是分段线性的**凹**函数——每多跌一格，边际亏损增加 $q\Delta\cdot(k-1)$，涨回一格的边际盈利恒为 $q\Delta$；
- **跌破下界后**：无新买单，网格退化为满仓多头 $Nq$ 的**线性**亏损 $-Nq\,(P_{\min} - P)$，负凸性消失、斜率恒定；
- **涨破上界后**：无库存、无挂单，策略空仓踏空，损益封顶在 $N\cdot q\Delta$ 加上区间内已实现利润。

| 位置 | 库存 | 边际损益 | 损益形状 |
|---|---|---|---|
| 区间内震荡 | 随价格反向增减 | 每往返 $+q\Delta$ | 分段线性、凹 |
| 跌破 $P_{\min}$ | 满仓 $Nq$ | 每跌 1 元 $-Nq$ | 线性 |
| 涨破 $P_{\max}$ | 空仓 | 0 | 常数 |

算例：$q = 1$、$\Delta = 100$ 美元、连跌 10 格，未实现亏损 $= -1 \times 100 \times 10 \times 9 / 2 = -4{,}500$ 美元；若期间完成过 10 次往返，已实现仅 $+1{,}000$ 美元，净值 $-3{,}500$ 美元。价格再跌 1 格，边际亏损从 $-900$ 跳到 $-1{,}000$；跌破下界后每跌 1 美元固定亏 $N$ 美元——这就是“区间内凹、破位后线性”的直观形状。

### 2.2 单格利润约束

等比步长 $r$、每格报价量 $Q$：往返毛利 $Q(r-1)$，双边费用约 $2fQ$，必须满足

$$r - 1 > 2 f_{\text{fee}} + \text{滑点}$$

若网格过密导致单格利润接近手续费，策略退化为替交易所打工的纯负期望模型。Hummingbot `GridExecutor` 默认 `take_profit = 0.001`（0.1%）且 `coerce_tp_to_step` 默认关闭，即止盈不强制对齐步长，单格利润可能小于往返费用，需用户自行开启。

### 2.3 三类网格几何对照

| 维度 | 等差网格 Arithmetic | 等比网格 Geometric | 追踪 / 无限网格 Trailing / Infinite |
|---|---|---|---|
| 步长 | $\Delta P$ 恒定 | $r$ 恒定 | 随价格重锚 |
| 单格毛利率 | 低位高、高位低（$\Delta/P$） | 恒定 $r-1$ | 名义恒定，实际随锚点漂移 |
| 等基础量时资金占用 | 低位少、高位多 | 低位少、高位多 | 无固定下界，下跌中库存无上限增长 |
| 等报价量时基础量 | 恒定 | 低位 $\propto 1/P$，越跌买越多 | 同左 |
| 适用 | 波动绝对值稳定的区间 / 稳定币对 | 对数正态波动的加密资产 | 只适合带硬敞口上限的实现 |
| 开源实现 | Hummingbot `GridExecutor`（`Distributions.linear`，仅等差） | 交易所原生网格、`passivbot` 再入场（按均价比例） | `passivbot` trailing 系列、交易所“无限网格” |

等差与等比在区间上下端的单格收益率差异，正是 Hummingbot GridExecutor 只支持等差分层的主要局限；而“追踪 / 无限”网格没有固定下界，等价于放弃了对最大库存的事先承诺，必须靠钱包敞口上限兜底，见[马丁格尔与 DCA 仓位卡](../../05-risk-portfolio/martingale-dca-anti-martingale-sizing.md)。

## 3. 杠杆网格、马丁格尔与强平价

### 3.1 有限资金下的加倍边界

- **普通等量现货网格**：最大浮亏发生在价格跌破 $P_{\min}$ 并趋近于零时，只要不加杠杆且标的不归零，不会触发强平，但资金利用率极低。
- **合约杠杆网格 / 马丁格尔加倍网格（DCA Martingale）**：若第 $k$ 格下单量为 $q_0 m^k$（$m > 1$，典型马丁格尔 $m = 2$），总持仓成本呈几何级数膨胀。有限账户 $B$ 能承受的尝试次数 $n$ 由 $q_0(2^n - 1) \le B$ 决定，每周期期望 $q_0[1 - (2q)^n]$ 在公平赌局下恰为零、含费用后为负——完整推导与加倍次数表见[马丁格尔与 DCA 仓位卡](../../05-risk-portfolio/martingale-dca-anti-martingale-sizing.md)。无硬上限的加倍网格在无限期限内破产概率为 1。

### 3.2 阶梯仓位的逐仓强平价

逐仓多头（数量 $Q$、均价成本 $C$、钱包余额 $WB$、维持保证金率 $\text{MMR}$）：权益 $WB + QP - C$ 跌至 $\text{MMR}\cdot QP$ 时强平，解得

$$P_{\text{liq}} = \frac{C - WB}{Q\,(1 - \text{MMR})}, \qquad \frac{C - P_{\text{liq}}}{C} = \frac{1/L_{\text{full}} - \text{MMR}}{1 - \text{MMR}} \approx \frac{1}{L_{\text{full}}} - \text{MMR}$$

其中 $L_{\text{full}} = C / WB$ 是**全部层级成交后**的名义杠杆。决定生死的是满仓后的名义 / 余额，不是账户杠杆设置（`passivbot` 默认 `leverage = 10`，但钱包敞口总上限 1.5 才是真正的约束）；阶梯 MMR 与标记价格机制见[永续合约引擎黑盒](../../04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md)与[保证金仓位计算](../../05-risk-portfolio/futures-and-margin-sizing.md)。

### 3.3 永续多头网格的资金费拖累

每 8 小时费率 $F_t > 0$ 时多头支付“名义 × $F_t$”，年化成本约为

$$3 \times 365 \times \bar{F} \times \text{名义}$$

算术示例：$\bar{F} = 0.01\%$ 对应约 11% / 年，$\bar{F} = 0.05\%$ 对应约 55% / 年。实际费率档位须按交易所与时段核对；多头网格在正资金费环境的净期望必须先扣掉这一项，机制见[资金费率基差](funding-rate-basis.md)。

## 4. 高胜率错觉：鞅价格上网格的期望 PnL

设价格是（局部）鞅、策略自融资、停时有界。由可选停时定理，任意时刻“已实现 + 未实现”总财富的期望等于初始财富，于是

$$\mathbb{E}[\text{总 PnL}] = 0 \quad\Longrightarrow\quad \mathbb{E}[\text{总 PnL}_{\text{净}}] = -\text{累计费用}$$

漂移为零时每格“下一步先上还是先下”各约 $\tfrac{1}{2}$，胜率高只是因为每格利润小、亏损格少而大。因此网格的正期望只有两个来源：**区间内均值回归强于费用**（可用 Hurst 指数与方差比做体制前置检验，见[Hurst 卡](../../01-foundations/hurst-exponent-and-variance-ratio.md)），或**多头网格承担的方向性 β**。把回测里 95% 胜率的网格当成稳定 Alpha，等于把负偏度当成了夏普，见[风险调整指标深挖](../../03-backtesting-validation/risk-adjusted-metrics-deep-dive.md)。

## 5. 有限生命网格与动态再平衡规范

- **动态波动率区间锚定**：依据过去 14–30 日 ATR 或布林带分位设定 $[P_{\min}, P_{\max}]$，一旦突破边界不再无限加仓，而是按预设规则转为观望或降杠杆对冲；区间宽度与时间止损可用 OU 半衰期量化，见[OU 与半衰期](../../01-foundations/ornstein-uhlenbeck-half-life.md)。
- **单向趋势网格 vs 中性网格**：在明确宏观牛市仅运行现货/低杠杆多头网格；在震荡筑底/无方向市运行中性网格，但必须把单策略总资金控制在可承受完全回撤的闲置仓位内。
- **盈利自动提取（Profit Skimming）**：定期将已实现的网格套利利润划转出保证金账户，避免浮亏扩大时连同历史已实现利润一起被强平吞噬。
- **敞口硬上限优先于层数**：先定“全部层级成交后的名义 / 余额”，再反推层数与每格数量；`passivbot` 的 `calc_cropped_reentry_qty` 就是把超限的那一层线性裁到上限，见[Passivbot 架构审计](../../06-research-systems/passivbot-architecture.md)。
- **网格是价格维度的 No-Trade Band**：缓冲区与拉回边界决定“何时必须动”，网格决定“动多少”，两者都只在费用之上才有意义，见[缓冲与换手限速](../../05-risk-portfolio/buffering-and-turnover-speed-limit.md)。

## 6. 数据与回测需求

- 高频 K 线或逐笔成交（Tick）数据验证“穿格成交次数”，以及精确的交易所阶梯手续费（Maker 返佣/费率）、永续合约资金费率历史。
- 若在回测中仅用 1 小时或日线 OHLC 模拟网格成交，极易遗漏盘内上下穿格路径或低估单根长下影线引发的维持保证金强平触发。挂单型策略的专属回测幻觉（K 线穿价即足额成交、同根先止盈后入场、净值下限强平）见[回测引擎真实度陷阱](../../03-backtesting-validation/backtest-engine-realism-pitfalls.md)；队列感知验真用 hftbacktest，见[HftBacktest 架构](../../06-research-systems/hftbacktest-architecture.md)。

## 7. 上线前验收清单

- [ ] 单格毛利 / 双边费用 ≥ 3 倍，且止盈强制对齐步长（Hummingbot 需手动开 `coerce_tp_to_step`）；
- [ ] 先定“全部层级成交后的名义 / 余额”与逐仓强平价，再反推层数与每格数量；
- [ ] 永续版预算年化资金费 $3 \times 365 \times \bar{F} \times$ 名义，并对比区间内往返收益；
- [ ] 报告偏度、最大回撤、Ulcer、单次最大亏损占比与历史破网次数，不报告胜率与夏普；
- [ ] 回测用队列感知引擎复核成交率，并对同根 K 线“先止盈 / 先入场”两种顺序都跑一遍取较差者；
- [ ] 体制前置检验：Hurst 指数与方差比确认区间内均值回归后再上线。

## 8. 资金预算与间距增量：分数凯利、反马丁层权与三类停机

网格层回答“价格到哪里做动作”，凯利预算层回答“整套网格最多能用多少钱”。以下为 FMZ 11014 作者研究原型口径，属于工程实现与风险预算建议，不是收益结论。

### 8.1 不要用“完成网格的胜率”算凯利

已完成的网格交易通常是小额盈利，而最大亏损往往停留在尚未止盈的持仓里。只统计已退出批次会得到类似“完成 93 次、盈利 90 次、胜率 96.8%”的样本，再用二项式凯利会系统性高估可行仓位。正确做法是定期采样**包含浮动盈亏的盯市权益**：

```text
EquityReturn_t = Equity_t / Equity_{t-1} - 1
AverageExposure_t = (ExposureFraction_t + ExposureFraction_{t-1}) / 2
UnitRiskReturn_t = EquityReturn_t / AverageExposure_t
f_raw = argmax_{f in [0,1]} mean( log(1 + f * UnitRiskReturn) )
```

计算 `UnitRiskReturn_t` 时剔除 `AverageExposure_t = 0` 的空仓样本。若任一候选 `f` 令样本的 `1 + f*r <= 0` 则直接无效；若所有正仓位候选的平均对数增长都不高于空仓，则 `f_raw = 0`。真实使用比例继续打折：

```text
Confidence = min(1, SampleCount / (2 * MinSamples))
f_used = min(MaxStrategyEquityPct, f_raw * KellyFraction * Confidence)
```

默认 `KellyFraction = 0.25`（四分之一凯利）；样本刚达到最低数量时置信折扣只有一半。作者算例：`f_raw = 40%`、`KellyFraction = 0.25`、`Confidence = 0.75` 时，`f_used = 40% × 0.25 × 0.75 = 7.5%`。样本不足时使用小比例预热预算，否则会陷入“没有仓位就没有收益样本、没有样本就永远不能开仓”的循环；凯利预算下降时按缓冲区从较深批次逐批缩仓，避免噪声估计每次微变都触发换手。

### 8.2 反马丁层权与成本下限间距

网格各层权重按 `0.85` 递减（`1.0000, 0.8500, 0.7225, 0.6141, 0.5220`），5 层归一化后约占总预算 `26.96% / 22.92% / 19.48% / 16.56% / 14.08%`：价格越不利，新增单层风险反而越小，明确拒绝传统马丁加倍。固定参考权益 100,000 USDT、预热比例 10% 时整套网格名义预算上限为 10,000 USDT，五层示例预算分别约 2,696 / 2,292 / 1,948 / 1,656 / 1,408 USDT。

已有批次的目标价固定为 `TargetPrice = ActualEntryPrice × (1 + EntrySpacing)`，ATR 只能改未来未成交网格，不能回头修改已承担风险的批次目标；锚点只在空仓、无活动订单且趋势健康时向上移动，持仓期间不向下追踪。

间距取三项约束并夹在 `[MinGridPct, MaxGridPct]` 之间：

```text
Spacing = clamp(
  max(MinGridPct, ATR / Price * AtrMultiplier,
      2 * (FeePerSide + SlippagePerSide) * CostFloorMultiple),
  MinGridPct, MaxGridPct)
```

作者算例：单边手续费 0.05%、单边滑点 0.05%、安全倍数 2，则成本下限 `2 × (0.05% + 0.05%) × 2 = 0.4%`，即使 ATR 很低，网格也不会收窄到 0.4% 以下。作者默认安全倍数 2 低于本卡第 7 节 `单格毛利 / 双边费用 >= 3 倍` 的上线验收线。这个下限只保证参数层面不主动设计“毛利低于成本”的格子，不保证每笔都有利润。

### 8.3 三类停机状态必须隔离

| 状态 | 触发条件 | 行为与恢复 |
| :--- | :--- | :--- |
| `DATA_FREEZE` | 连续行情错误、未知挂单、持仓与本地账本不一致 | 只冻结新增风险；已有仓位退出、活动订单查询与对账继续；连续健康周期后可自动恢复 |
| `RISK_HALT` | 价格触及相对锚点硬止损，或会话权益相对峰值回撤超上限 | 逐批退出并锁存；空仓后不自动恢复，须人工“预备解除”并在 60 秒内二次确认 |
| `SAFE_HALT` | 发单结果未知、持久化状态损坏、检测到空头/未知方向仓位 | 禁止自动猜测与自动重发；普通网络恢复不能清除，需人工核对 |

样本外的正确验证方式仍是多组基线对照（固定/ATR 间距 × 固定/四分之一凯利/半凯利仓位 + 同风险简单持有），并同时看最大回撤、平均对数增长、换手、费用占毛利比例与样本外滚动结果；作者明确该版本仅为研究原型，未给出收益承诺。

## 失效方式与反面证据

- **单边暴跌/暴涨“破网”后的流动性陷阱**：加密市场牛熊转换或黑天鹅（如 LUNA、FTX 暴雷）常伴随 30%–80% 的单边不回头走势，合约网格在跌破下界瞬间触发连锁强平，此前数月积累的 95% 胜率小额利润在一天内清零；UST 脱锚日“脱锚超出做市价差仍按网格抄底”是实盘死因，见[LUNA / UST 尸检](../../07-postmortems-cases/case-defi-luna-ust-depeg-2022.md)。
- **资金费率倒挂磨损（永续合约中性网格）**：做多网格在长期牛市横盘期若需持续支付高额正资金费率，资金费支出可能高于震荡网格利润（按第 3.3 节公式估算）。
- **“网格+止损”的期望悖论**：若给网格设置严格的破网硬止损，相当于高胜率赚小钱、触发止损亏大钱，净期望往往退化为对参数高度敏感的负收益曲线；而不设止损又面临单边深套甚至归零。
- **Hummingbot 式逐层独立止盈的库存风险**：`GridExecutor` 每层独立止盈、无聚合，库存风险是所有未止盈层之和，全局出口只有 `limit_price` / 整体止损，仍是负偏态；`grid_strike` 控制器默认 20 倍杠杆 + 0.1% 止盈，费率是否覆盖须按交易所实际档位核对，见[Hummingbot 与 Freqtrade 对比](../../06-research-systems/hummingbot-and-freqtrade-comparison.md)。
- **回测幻觉放大的高胜率**：K 线穿价即足额成交且无排队 / 部分成交时，每一格都“必然”完成往返，胜率与 CAGR 同时被高估；见[回测引擎真实度陷阱](../../03-backtesting-validation/backtest-engine-realism-pitfalls.md)。

## 关联卡片

[做市策略](../../04-execution-microstructure/avellaneda-stoikov-and-glft-mm.md) · [波动率风险溢价（VRP）](../options-volatility/volatility-risk-premium.md) · [加密趋势跟踪](crypto-trend-following.md) · [加密强平瀑布与去杠杆后流动性反弹](crypto-liquidation-cascade-reversal.md) · [马丁格尔、定投 DCA 与反马丁加仓](../../05-risk-portfolio/martingale-dca-anti-martingale-sizing.md) · [集中流动性 AMM 与 LVR](../../04-execution-microstructure/uniswap-v3-lvr-and-jit.md) · [Gamma Scalping](../options-volatility/gamma-scalping.md) · [Passivbot 架构审计](../../06-research-systems/passivbot-architecture.md) · [凯利公式](../../05-risk-portfolio/kelly-criterion.md)
