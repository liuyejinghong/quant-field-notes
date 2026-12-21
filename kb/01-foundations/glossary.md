---
id: found-glossary
title: "术语表"
domain: 01-foundations
subdomain: glossary
kind: glossary
markets: [multi-asset]
tags: [foundations, math, glossary]
evidence: peer-reviewed
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "用平实的语言下定义。词条保留英文原名，方便你在英文资料中查找。"
---

# 术语表

用平实的语言下定义。词条保留英文原名，方便你在英文资料中查找。

**跳转**：[A–C](#ac) · [D–G](#dg) · [H–L](#hl) · [M–O](#mo) · [P–R](#pr) · [S–T](#st) · [U–Z](#uz)

## A–C

- **Adverse selection（逆向选择）**：与比你知道得更多的人交易；做市的主要成本。
- **Alpha（阿尔法）**：无法用市场或已知因子暴露解释的收益，即「技能」部分。
- **AMM（自动做市商）**：根据公式（例如 x·y = k）报价的智能合约。见 [DeFi 与 AMM](../04-execution-microstructure/uniswap-v3-lvr-and-jit.md)。
- **Annualise（年化）**：换算成年度数字：收益 × 252（天），波动率 × √252。加密用 365。
- **Anti-Martingale / Pyramiding（反马丁 / 金字塔加仓）**：只在浮盈时加仓、亏损即停，单笔风险恒定；正偏、低胜率，是凯利“按余额比例下注”的离散化。见[马丁格尔 / DCA / 反马丁](../05-risk-portfolio/martingale-dca-anti-martingale-sizing.md)。
- **Arbitrage（套利）**：（理想情况下）无风险地从价差中获利。真正的套利很少见，而且转瞬即逝。
- **ATR（平均真实波幅）**：包含跳空的典型日波幅；用于止损和仓位计算。
- **Backtest（回测）**：在历史数据上模拟一个策略。见回测。
- **Backwardation（现货升水 / 逆价差）**：期货比现货便宜 / 远月合约比近月便宜。见[商品展期收益](../02-strategies/commodities/commodity-term-structure.md)。
- **Basis（基差）**：期货/永续合约与现货之间的价差。
- **Basis point（基点，bp）**：0.01%。10 个基点 = 0.1%。
- **Bayes' theorem（贝叶斯定理）**：如何根据证据更新信念。
- **Beta（贝塔）**：资产随市场变动的程度。
- **Bid / ask（买价 / 卖价）**：买方愿付的最高价 / 卖方愿接受的最低价。
- **Black–Scholes**：经典的期权定价模型。
- **Calmar ratio（卡玛比率）**：年化收益 ÷ 最大回撤幅度。
- **Carry（持有收益）**：价格不变时你能赚到的收益（利差、展期收益、资金费率）。见[外汇套息](../02-strategies/currencies/fx-carry.md)。
- **Cointegration（协整）**：两个价格可以各自漂移，但长期绑在一起；[配对交易](../02-strategies/equities/pairs-trading.md)的基础。
- **Contango（期货升水 / 正价差）**：期货高于现货 / 远月高于近月；对展期的多头不利。
- **Correlation（相关性）**：−1 到 +1 的同向变动度量。
- **Cross-sectional（横截面）**：在同一时刻比较许多资产（排序并挑选）。与时间序列相对。
- **CTA**：商品交易顾问，通常是趋势跟踪的期货基金。

## D–G

- **Data snooping（数据窥探）**：在同一份数据上测试太多想法而「找到」规律。见[陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)。
- **DCA（Dollar-Cost Averaging，定投 / 分批建仓）**：按日历等额买入（时间维）或按亏损幅度加仓（价格维“摊平”）；前者只降方差不造 Alpha，后者本质是次几何马丁格尔。见[马丁格尔 / DCA / 反马丁](../05-risk-portfolio/martingale-dca-anti-martingale-sizing.md)。
- **Delta**：标的每变动 1 美元时期权价格的变化。
- **Diversification（分散化）**：组合不完全相关的押注以降低风险。
- **Drawdown（回撤）**：从前一高点下跌的幅度。
- **Edge（优势）**：扣除成本后可重复的正期望值。
- **Effective Spread（有效价差）**：成交价与成交瞬间中间价之差的两倍（带主动买卖方向符号）；为负说明价格改善越过了中价。见[美股订单路由与 PFOF](../04-execution-microstructure/us-equity-order-routing-pfof-and-internalization.md)与[TCA 拆解](../04-execution-microstructure/slippage-decomposition-tca.md)。
- **Expectancy（期望收益）**：每笔交易的平均盈利 = 胜率 × 平均盈利 − 败率 × 平均亏损。
- **Expected shortfall（期望损失，CVaR）**：最差 x% 情形下的平均损失。
- **Expected value（期望值）**：长期平均结果。
- **EWMA（指数加权移动平均）**：近期数据权重更大。
- **Factor（因子）**：驱动许多资产收益的共同因素（市场、价值、动量、规模……）。
- **Fat tails（肥尾）**：极端波动比正态分布预测的更常发生。
- **Funding rate（资金费率）**：永续合约多空之间的定期支付。见[资金费率基差](../02-strategies/crypto/funding-rate-basis.md)。
- **Gambler's ruin（赌徒破产）**：有限资金下连续下注最终亏光的概率；加倍下注不改变期望，只把破产概率压到“很小但非零”。见[马丁格尔 / DCA / 反马丁](../05-risk-portfolio/martingale-dca-anti-martingale-sizing.md)。
- **Gamma**：delta 变化的速度。
- **GARCH**：波动率取决于近期冲击和过去波动率的模型。
- **Grid trading（网格交易）**：在价格区间内按格挂买单 / 卖单、每往返赚一格的被动做市；等于区间内卖出跨式期权，破位后逆势库存线性或指数累积。见[网格交易](../02-strategies/crypto/crypto-grid-trading.md)。
- **Gross / net（毛 / 净）**：扣除成本之前 / 之后。

## H–L

- **Half-life（半衰期）**：均值回归的偏离收敛一半所需的时间。
- **Hedge ratio（对冲比率）**：每单位 A 需要做空多少单位 B 才能中和风险。
- **HFT（高频交易）**：持仓从毫秒到分钟的策略。
- **Hit rate（胜率）**：盈利交易的占比。不看盈亏比就没有意义。
- **Hold-out（样本外）**：留出来、不用于设计策略的数据。
- **Impermanent loss（无常损失）**：价格变动时 AMM 流动性提供者相对于单纯持有的损失。
- **Implementation shortfall（执行缺口）**：决策价格与实际成交价之差。
- **Implied volatility（隐含波动率）**：使期权模型与市场价格一致的波动率。
- **Kelly criterion（凯利公式）**：使增长最优的下注比例。见[凯利](../05-risk-portfolio/kelly-criterion.md)。
- **Leverage（杠杆）**：敞口大于你的资本。
- **Limit order / market order（限价单 / 市价单）**：只以你的价格或更优价格成交 / 立即以最优可得价格成交。
- **Liquidation（强平）**：保证金耗尽时被强制平掉杠杆仓位；在加密永续合约上自动发生。
- **Liquidity（流动性）**：大额交易而不推动价格的难易程度。
- **Log return（对数收益）**：ln(Pₜ/Pₜ₋₁)。可以跨时间相加。
- **Look-ahead bias（前视偏差）**：使用了当时无法获得的信息。见[陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)。

## M–O

- **Market impact（市场冲击）**：你自己的交易对价格的推动。
- **Market making（做市）**：同时报买价和卖价以赚取价差。见[做市](../04-execution-microstructure/avellaneda-stoikov-and-glft-mm.md)。
- **Martingale（马丁格尔策略 vs 鞅过程）**：交易语境指“输了就加倍”的加仓规则（负偏、高胜率、有限资金下期望为零或负）；概率论语境指条件期望等于当前值的随机过程（做市、反转文献里“价格是鞅”指后者）。两者无关。见[马丁格尔 / DCA / 反马丁](../05-risk-portfolio/martingale-dca-anti-martingale-sizing.md)。
- **Mean reversion（均值回归）**：某个量回到平均值附近的倾向。
- **MEV（最大可提取价值）**：通过排序区块链交易获得的利润。见 [DeFi 与 AMM](../04-execution-microstructure/uniswap-v3-lvr-and-jit.md)。
- **Microprice（微观价格）**：按订单簿不平衡调整后的中间价。
- **Momentum（动量）**：近期赢家继续赢的倾向。见[动量](../02-strategies/equities/cross-sectional-momentum.md)。
- **Order book（订单簿）**：所有挂着的买卖限价单列表。
- **Overfitting（过拟合）**：拟合了噪声的模型。

## P–R

- **Paper trading（模拟交易）**：在实时数据上用模拟资金交易。
- **PCA（主成分分析）**：找出解释大部分同向变动的少数因子。
- **Perpetual swap（永续合约）**：没有到期日的期货合约，通过资金费率维持在现货附近。
- **PFOF（订单流付费，Payment for Order Flow）**：券商把客户订单路由给批发商并收取费用的安排；零佣金不等于零成本，关键看价格改善档位。见[美股订单路由与 PFOF](../04-execution-microstructure/us-equity-order-routing-pfof-and-internalization.md)。
- **Point-in-time data（时点数据）**：每个历史日期当时实际已知的数据。
- **Position sizing（仓位管理）**：决定交易多少。见[仓位](../05-risk-portfolio/kelly-criterion.md)。
- **p-value（p 值）**：如果没有真实效应，出现至少如此极端结果的概率。
- **R-multiple（R 倍数）**：交易盈亏除以承担的风险金额（1R = 初始风险）。
- **Realized Spread（已实现价差）**：有效价差扣除成交后价格冲击后的剩余部分，即流动性提供方的净毛利；金额上等于做市方 Markout 的两倍。见[TCA 拆解](../04-execution-microstructure/slippage-decomposition-tca.md)。
- **Rebalance（再平衡）**：把权重重新调回目标。
- **Rebalancing premium（再平衡溢价 / 波动率收割）**：常数权重组合的几何增长比成分几何增长的加权平均多出 ½·Σ w_i w_j·var(r_i − r_j)；是波动率拖累恒等式的对偶面，对照基准不是最佳资产。见[波动率拖累与再平衡溢价](../05-risk-portfolio/volatility-drag-and-leverage-decay.md)。
- **Regime（市场状态）**：行为稳定的市场环境（例如低利率、高通胀）。
- **Risk of ruin（破产风险）**：亏到无法继续的概率。
- **Risk parity（风险平价）**：让每个资产贡献相等风险的加权方式。见[风险平价](../02-strategies/multi-asset/risk-parity.md)。
- **Risk premium（风险溢价）**：承担别人想回避的风险所获得的额外预期收益。

## S–T

- **Sharpe ratio（夏普比率）**：每单位波动率的收益。
- **Skewness（偏度）**：收益的不对称性；负偏 = 罕见的大额亏损。
- **Slippage（滑点）**：预期成交价与实际成交价之差。
- **Sortino ratio（索提诺比率）**：类似夏普，但只惩罚下行波动。
- **Spread（价差）**：卖价减买价；或两个相关资产之间的价格差。
- **Stationarity（平稳性）**：统计性质不随时间改变。
- **Stat arb（统计套利）**：许多对冲掉共同因子的小额均值回归押注。
- **Survivorship bias（幸存者偏差）**：只在存活下来的资产上测试。见[陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)。
- **t-statistic（t 统计量）**：估计值 ÷ 其标准误；对策略而言 ≈ 夏普 × √年数。
- **Theta**：期权每过一天损失的价值。
- **Time-series momentum（时间序列动量）**：资产自身过去的收益预测其未来收益。见 [TSMOM](../02-strategies/multi-asset/time-series-momentum.md)。
- **Turnover（换手率）**：每期交易掉的组合比例；决定成本。

## U–Z

- **Universe（标的池）**：策略可以交易的资产集合。
- **VaR（风险价值）**：在 x% 置信度下不会超过的损失。
- **Vega**：期权价格对隐含波动率的敏感度。
- **Volatility（波动率）**：收益的标准差，默认的风险度量。
- **Volatility targeting（波动率目标）**：调整敞口以保持风险恒定。见[波动率目标](../02-strategies/multi-asset/volatility-targeting.md)。
- **VWAP（成交量加权平均价）**：既是基准，也是一种执行算法。
- **Walk-forward（滚动前推）**：反复用过去的数据优化，并在下一个未见过的时段测试。
- **Wholesaler / Internalization（批发商 / 内部化）**：场外做市商用自有账户接下券商路由的零售单，并在 NBBO 内侧以次美分成交。见[美股订单路由与 PFOF](../04-execution-microstructure/us-equity-order-routing-pfof-and-internalization.md)。
- **Z-score（Z 分数）**：一个值偏离均值多少个标准差。
