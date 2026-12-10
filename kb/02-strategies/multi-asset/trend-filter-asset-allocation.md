---
id: strat-trend-filter-asset-allocation
title: "趋势过滤资产配置（10 个月均线）"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, trend, filter, asset, allocation, moving-average, drawdown-control]
evidence: peer-reviewed
sources:
  - "Faber, M. T. (2007). *A Quantitative Approach to Tactical Asset Allocation.* Journal of Wealth Management, 9(4), 69–79."
  - "Faber, M. T. (2013). *A Quantitative Approach to Tactical Asset Allocation (Update).* SSRN Working Paper 962461."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "以月度 10 个月均线对五大类资产独立实施多头/现金二值择时，核心价值是利用波动率聚集截断漫长熊市回撤而非跑赢牛市；高频震荡与 V 型反转是其结构性成本。"
---

# 趋势过滤资产配置（10 个月均线）

> **核心判断**：Faber GTAA（10 个月均线过滤）不是超额收益加速器，而是面向纯多头配置的低成本“类看跌期权”回撤保护器；它通过放弃慢熊右侧抄底与牛市末尾摩擦，将五大类资产等权组合的最大回撤历史上压缩约一半，代价是持续的横盘锯齿损耗与高追踪误差。

| 维度 | 机构实务画像 |
|---|---|
| 难度与定位 | 🟢 规则透明 / 纯多头战术资产配置（GTAA-5 / GTAA-13） |
| 调仓频率 | 月末收盘单次判定（单资产历史持仓占比约 65%–75%，年化切换约 0.8–1.2 次/资产） |
| 核心标的池 | 美股（SPY）、海外股市（EFA）、美债（IEF）、房地产信托（VNQ）、商品（DBC/GSG），各占 20% 风险桶 |
| 典型容量 | 百亿美元级（全 ETF 现货多头，无融券与杠杆依赖） |

## 核心机制与经济逻辑

传统买入持有配置在危机中失效，源于危机期间多类风险资产相关性飙升且下跌呈现显著**时间持续性（慢熊特征）** 与**波动率聚集（Volatility Clustering）**。Faber (2007) 的实证揭示了一个稳健的跨百年统计事实：资产价格位于长期均线下方时的条件波动率显著高于均线上方（美股约高出 1.4–1.6 倍），而条件平均收益显著更低甚至为负。

因此，10 个月简单移动平均线（约对应 200 个交易日均线）本质上是一个**低频趋势状态分类器**：仅在资产处于“高均值、低波动”的顺风区制时承担 Beta 风险；一旦跌破均线即转入短期国库券（Cash / T-Bill），直接切断尾部左偏暴露，从而大幅提升复合年化增长率（CAGR）相对于算术均值的留存效率（降低波动率拖累 $\frac{1}{2}\sigma^2$）。

## 精确信号与数学定义

对投资池中 $N$ 个大类资产（标准 GTAA-5 取 $N=5$），记资产 $i$ 在月末 $t$ 的含息复权收盘价为 $P_i(t)$。10 个月简单移动平均线定义为：

$$\text{SMA}_{10,i}(t) = \frac{1}{10} \sum_{k=0}^{9} P_i(t-k)$$

月末 $t$ 生成各资产的二值状态指示函数 $I_i(t)$ 与下一月 $[t, t+1]$ 的目标权重 $w_i(t+1)$：

$$I_i(t) = \mathbb{I}\!\left(P_i(t) > \text{SMA}_{10,i}(t)\right), \qquad w_i(t+1) = \frac{1}{N} I_i(t), \qquad w_{\text{cash}}(t+1) = 1 - \sum_{i=1}^{N} w_i(t+1)$$

从线性滤波视角看，价格与均线之差可等价重写为过去 9 期月度收益的线性递减加权和：

$$P_i(t) - \text{SMA}_{10,i}(t) = \frac{1}{10} \sum_{k=1}^{9} (10 - k)\,\Delta P_i(t - k + 1)$$

这说明 10 个月均线本质上是一个**近重远轻的三角形权重趋势信号**——相比 12 个月点对点绝对动量，它对最近 1–3 个月的价格拐点更敏感，同时避免了 12 个月前单一历史极值退出窗口造成的“基数跳跃”。

### 组合构建、中性化与换手控制对照

| 设计维度 | 标准 GTAA-5 | 机构改进版（去锯齿 + 风险均衡） | 实务影响 |
|---|---|---|---|
| 信号阈值 | 零缓冲：$P_i(t) > \text{SMA}_{10,i}(t)$ | 滞回缓冲带（Hysteresis）：上穿 $+1\%$ 买入，下穿 $-1\%$ 卖出 | 换手下降 25%–35%，显著减少盘整假突破 |
| 资产配权 | 固定等权 $1/N$（股票/REIT 占主导风险） | 波动率倒数加权 $w_i \propto I_i(t) / \hat{\sigma}_i(t)$ | 防止 IEF（低波）与 DBC/VNQ（高波）风险严重失衡 |
| 窗口选择 | 固定 10 个月 | 6 / 8 / 10 / 12 个月均线投票比例配置 | 避免单一周期过拟合，平滑进出仓曲线 |
| 闲置现金 | 零息现金（严重拖累高利率期收益） | 货币市场基金或 1–3 月期国库券（SGOV/BIL） | 高利率环境下（4%–5%）空仓期收益提升显著 |

```python
# 带滞回缓冲带与波动率倒数加权的月度趋势过滤骨架
def gtaa_monthly_weights(monthly_tr, prev_active, vol_daily, ma_win=10, band=0.01):
    sma = monthly_tr.rolling(ma_win).mean().iloc[-1]
    px = monthly_tr.iloc[-1]
    active = {}
    for col in monthly_tr.columns:
        if prev_active.get(col, False):
            active[col] = px[col] >= sma[col] * (1.0 - band)
        else:
            active[col] = px[col] > sma[col] * (1.0 + band)
    inv_vol = 1.0 / (vol_daily.iloc[-63:].std() * (252 ** 0.5))
    raw_w = {c: (inv_vol[c] if active[c] else 0.0) for c in monthly_tr.columns}
    tot = sum(inv_vol.values)  # 保持未激活桶退回现金，不把空仓风险转移给剩余多头
    weights = {c: raw_w[c] / tot for c in monthly_tr.columns}
    weights["CASH"] = 1.0 - sum(weights.values())
    return weights, active
```

## 摩擦与容量现实

- **换手与执行成本**：月度判定使单资产年均双边换手仅 1.0–1.5 次，远低于日频 200 日均线（日频因收盘价在均线附近反复摩擦，换手率高 4–6 倍且收益并未提升）。使用高流动性 ETF 在月末收市前 30 分钟执行，单边冲击加价差约 2–6 bps，年化交易成本仅约 5–15 bps。
- **分红与现金利率口径**：回测中**必须**对现金仓位计入历史真实国库券利率（3M T-Bill）并用总回报指数计算均线；若在 1970–1990 年代或 2022–2024 年高利率期忽略现金利息，或使用不含息价格序列，均会导致信号与夏普严重失真。
- **税负与借券**：纯多头不涉及融券成本与借券召回风险；但在应税账户中，卖出长期浮盈头寸会触发资本利得税，实际税后优势低于免税账户回测。

## 失效方式与反面证据

1. **长期慢牛后的样本外跑输与“非预期低 Beta”（2010–2021 实证）**：在 2009–2021 年由央行流动性驱动的美股超级慢牛中，传统 60/40 组合与 SPY 几乎未出现持续 12 个月以上的深熊，GTAA-5 因配置 20% 商品（DBC 长期负展期收益）与 20% 海外股市（EFA 跑输美股），叠加 2011、2015、2018 年末多次假跌破止损，十余年间年化收益大幅落后 60/40 组合（达 300–500 bps/年），凸显“资产池选择与均线过滤”在业绩归因中极易混淆。
2. **跳空式外生崩盘无法提前避险（Gap & V-Bottom Risk）**：月频观察只在月末触发，对单月内急跌 20%–35% 的外生冲击（如 1987 年 10 月黑色星期一、2020 年 3 月流动性危机）完全来不及离场，反而在月末低点被动清仓，随后又在 2020 年 Q2 急速反弹中踏空，形成“跌幅吃满、反弹踏空”的负凸性凹坑。
3. **均值回归型资产与震荡市锯齿磨损**：对于缺乏强趋势持续性、波动率高但长期横盘的资产（如 2012–2020 年宽幅震荡的大宗商品或新兴市场），10 个月均线频繁发出滞后信号，持续出现“跌破卖在谷底、突破买在高点”的负向择时 Alpha（Negative Timing Alpha）。
4. **参数平稳性错觉**：虽然 Faber (2007) 展示了 6–12 个月均线的稳健平台，但当策略从 5 类宽基资产扩展到窄行业或高波动单一品种时，固定 10 个月窗口不再适配资产固有半衰期，极易出现延迟过大或噪声过大。

## 原始研究与文献

- Faber, M. T. (2007). *A Quantitative Approach to Tactical Asset Allocation.* Journal of Wealth Management, 9(4), 69–79.
- Faber, M. T. (2013). *A Quantitative Approach to Tactical Asset Allocation (Update).* SSRN Working Paper 962461.
- Clare, A., Seaton, J., Smith, P. N. & Thomas, S. (2016). *The Trend Is Our Friend: Risk Parity, Momentum and Trend Following in Global Asset Allocation.* Journal of Behavioral and Experimental Finance, 9, 116–130.

## 关联卡片

[时间序列动量（趋势跟踪）](time-series-momentum.md) · [双动量](dual-momentum.md) · [波动率管理组合](volatility-targeting.md) · [风险平价](risk-parity.md) · [EWMAC 趋势预测](ewmac-trend-forecast.md) · [回撤熔断与退出规则](../../05-risk-portfolio/drawdown-circuit-breakers-and-exit.md) · [区制切换与结构断点](../../03-backtesting-validation/regime-detection-and-structural-breaks.md)
