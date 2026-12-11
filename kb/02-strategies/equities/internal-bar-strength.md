---
id: strat-internal-bar-strength
title: "IBS 日内相对收盘位置均值回归策略"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities, multi-asset]
tags: [ibs, mean-reversion, microstructure, equities, etf]
evidence: empirical
sources:
  - "Pagonidis, A. (2013). *The IBS Effect: Mean Reversion in Equity ETFs.* SSRN / QuantifiedStrategies."
  - "Clare, A., Seaton, J., Smith, P. N. & Thomas, S. (2016). *The Trend is Our Friend: Risk Parity, Momentum and Trend Following in Global Asset Allocation.* (相关 ETF 微结构均值回归研究)"
updated: 2026-12-11
summary: "用单根 K 线收盘价在日内高低点中的相对位置 IBS=(C-L)/(H-L) 度量尾盘失衡，低位买入、高位平仓捕捉隔日反弹。"
---

# IBS 日内相对收盘位置均值回归策略

> **核心判断**：IBS 是仅靠单根日线即可提取的无参数“日内订单流不平衡代理指标”——尾盘收在最低点附近的指数 ETF，次日往往因流动性回补出现显著正收益。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 1–3 个交易日 | 宽基股指 ETF（SPY, QQQ, EEM）、高流动性大盘股 |

## 核心机制与经济逻辑

Internal Bar Strength（IBS）定义当日收盘价在日内波幅中的相对分位：

$$\text{IBS}_t = \frac{C_t - L_t}{H_t - L_t} \in [0, 1]$$

当 $H_t = L_t$ 时令 $\text{IBS}_t = 0.5$。其背后的市场微结构驱动力在于：

- **尾盘流动性挤压（End-of-Day Inventory Imbalance）**：当指数 ETF 在临近收盘时持续单边抛售并收在全天最低点附近（$\text{IBS} < 0.2$），说明尾盘杠杆 ETF 调仓、共同基金赎回或日内交易员集中平仓造成了暂时性卖压拥挤，迫使做市商在收盘时被动积累多头库存。
- **次日均值回归与隔夜溢价共振**：做市商在收盘后及次日早盘通过提升报价逐步消化库存，使超跌收盘价向均衡区间回归；该效应与美股天然的隔夜正溢价形成叠加。
- **星期几的条件交互（Turnaround Tuesday）**：Pagonidis (2013) 指出，低 IBS 的均值回归预测力在美国股指上以**周一最强**——周一尾盘收在低 IBS 后，周二反弹最显著（对应市场俗称的“Turnaround Tuesday”）；而随一周推进，至**周五逐步递减**。常见微结构假说认为周一易集中消化周末信息与风险厌恶抛压、周五则受持仓过周末调仓主导，但实操中应先在自有样本上复核，不宜把同一阈值机械套用于全周或对每天单独拟合参数。

## 精确规则与数据需求

### 1. 标准低阈值策略（股票指数 ETF）

- **入场信号**：在收盘前最后数分钟（以估算或实盘 MOC 执行）检查 $\text{IBS}_t < 0.2$（部分保守版本叠加过滤条件：$C_t < H_{t-1}$ 或过去 10 日跌幅过滤）。
- **平仓信号**：当随后任意交易日收盘时 $\text{IBS}_{t+k} > 0.8$，或收盘价高于前一日最高价（$C_{t+k} > H_{t+k-1}$）时于收盘平仓。
- **多空对称扩展**：在股指期货或高流动性标的（部分商品/外汇除外）中，可测试 $\text{IBS} > 0.8$ 做空至 $\text{IBS} < 0.2$ 平仓，但股票指数空头端胜率与赔率显著低于多头端。

### 2. 过滤增强组合（趋势 + IBS）

为避开持续熊市中的连跌损耗，可叠加中期波动率或均线过滤（如仅在 $C_t > \text{SMA}_{200}$ 或波动率分位未极端飙升时开仓），或与 [2 周期 RSI 均值回归](connors-rsi2-mean-reversion.md) 信号等权合并降低单指标噪声。

### 3. 跨资产与参数敏感性经验

星期几是一个**低自由度**的条件维度：在相同的 $\text{IBS} < 0.2$ 阈值下，若仅按事前假说偏向周一信号、弱化周五信号，相比按星期几分别网格搜索 5 套阈值更能控制多重检验风险——见 [6 层反过拟合统计审计框架](../../03-backtesting-validation/overfitting-six-layer-audit.md)。

| 资产类别 | IBS 典型表现 | 实证建议 |
|---|---|---|
| 美股宽基 ETF（SPY / QQQ / IWM） | 强均值回归（$\text{IBS} < 0.2$ 次日正期望显著） | 优先做多端，配合 $\text{SMA}_{200}$ 或波动率过滤 |
| 行业 ETF / 债券 ETF（TLT） | 中等均值回归 | 可用 $\text{IBS} < 0.15$ 提高信号纯度 |
| 商品期货 / 加密货币 | 常呈动量或无稳定边缘 | 切勿直接套用美股均值回归参数 |

### 4. 数据需求

- 经分红复权的日线 OHLC；由于策略依赖精确的 $C_t$ 处成交，实盘与高保真回测需评估收盘前 `15:55–16:00` 价格与正式收盘价（MOC）之间的执行滑点。

## 失效方式与反面证据

- **收盘执行前视偏差（Look-ahead Bias）**：回测若使用当日官方收盘价 $C_t$ 计算 $\text{IBS}_t$ 并假设以同一价格 $C_t$ 成交，在实盘中需在 `15:58–15:59` 提前估算，剧烈尾盘波动会导致实际入场 $\text{IBS}$ 与回测不一致。
- **单边趋势行情钝化**：在强趋势牛市或单边暴跌市中，$\text{IBS}$ 可能连续数日处于极端区间（连续 $\text{IBS} < 0.1$ 阴跌或 $\text{IBS} > 0.9$ 逼空），此时均值回归逻辑失效。
- **非股指资产适用性差**：在大宗商品期货、加密资产及个股小盘股上，$\text{IBS}$ 往往表现为动量效应（收在最高点次日继续涨）而非均值回归，直接套用股指参数会严重亏损。
- **高换手摩擦成本**：平均持有周期仅 1–2 天，年化换手率极高；在交易佣金、点差较高的市场（如 A 股印花税或低流动性 ETF）中，毛利极易被交易成本完全抹平。
- **星期几效应会被样本期长度放大或抹平**：周一最强的结论来自美国股指 ETF 样本，单个指数在特定几年内可能正好没有这个季节性；在样本不足以覆盖多个完整年度时，不要把它当成硬规则使用，也不要把 ETF 结论直推到单只个股或非美股指。

## 关联卡片

[2 周期 RSI 与趋势过滤超短线均值回归](connors-rsi2-mean-reversion.md) · [短期反转](short-term-reversal.md) · [隔夜收益 vs 日内收益](overnight-vs-intraday.md) · [6 层反过拟合统计审计框架](../../03-backtesting-validation/overfitting-six-layer-audit.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。高换手短线策略必须用包含滑点与双边手续费的模型重新验证。
