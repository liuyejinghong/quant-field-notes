---
id: exec-proportional-portfolio-adjustment-price-impact
title: "按持仓百分比调仓的价格冲击：为什么大小盘的价格乘数相近"
domain: 04-execution-microstructure
subdomain: market-impact
kind: concept
markets: [equities]
tags: [market-impact, price-impact, flows, portfolio-adjustment, institutional, capacity, transaction-cost]
evidence: empirical
sources:
  - "Davis, C., Kargar, M. & Li, J. (2026). *Proportional Portfolio Adjustment and the Price Impact of Flows.* Working Paper, SSRN 7721058 (ML-Quant 标注 Released 2026-11-18；2026-12-22 读作者页摘要核验，SSRN 全文返回 403 未打开)"
  - "Noax Capital (@iblanco_finance), 2026-12-02, X post 2128068206413726126（practitioner 转述论文数字：1% 流通股对应季度价格变动 2.7%–4.5% 等；未独立核验原文）"
updated: 2026-12-22
summary: "机构按持仓百分比而非固定美元调仓，经典均值方差模型预测的大小盘价格乘数差异在实证中不成立；调整成本取决于仓位百分比变化，更贴合资金流冲击与容量约束（具体冲击数字为从业者转述，原文未核）。"
---

# 按持仓百分比调仓的价格冲击：为什么大小盘的价格乘数相近

> **核心判断**：资金流的价格冲击不是“固定美元订单”的平方根游戏。Davis、Kargar 与 Li（2026）指出，机构在实际调仓时内化了交易成本，按**持仓的百分比变化**而不是固定美元金额调整仓位：大市值股票交易金额大得多，但“每 1% 流通股资金流带来的价格乘数”在大小盘之间相差不大。经典均值方差模型预测大市值股票的 price multiplier 应远高于小盘，这与实证不符；把调整成本写成“持仓百分比变化的边际成本”后，模型同时解释了资金流冲击与按百分比调仓的行为。

## 1. 问题：均值方差模型预测了什么

- **经典预测**：在均值方差组合模型中，组合对预期收益的调整近似线性，由此推出的 price multiplier（单位资金流占流通股比例对应的百分比价格冲击）在**大市值股票上远高于小盘股**。
- **实证事实**：机构在大市值股票上的交易金额远大于小盘股，但 price multiplier 在不同市值股票之间**相近**——即资金流占流通股的比例才是更稳定的冲击标度。
- **解释**：机构会把自身交易成本内化；大市值股票交易成本更小，因此机构在大盘股上交易更多，直到边际成本与预期收益匹配。论文发现，组合调整对股票市值的依赖程度随机构 AUM 与投资范围的流动性变差而上升，与该解释一致。

## 2. 模型：按持仓百分比变化的调整成本

论文在标准组合模型中引入一个额外项：投资者的边际调整成本取决于**持仓的百分比变化** $\Delta w_i / w_i$（而不是美元成交额），即

$$\text{调整成本}_i = c_i \cdot \left(\frac{\Delta \text{持股}_i}{\text{持股}_i}\right) \quad \text{（概念形式，非论文原式）}$$

- 该设定下，买入流通股 1% 的冲击在不同市值股票上量级相近，因为冲击取决于“占流通股的比例”而非美元金额；
- 论文结论（从业者转述，原文未核）指出，持仓反推的需求与价格反推的需求并不一致，提示用 13F 持仓变化估计需求弹性时要区分两种口径。

> **证据状态**：上述模型为论文摘要口径的机制说明；具体函数形式、参数估计与数据样本以 SSRN 原文为准（全文被 403 拦截，本卡未打开原文）。

## 3. 实证数字（practitioner 转述，待原文核验）

以下数字来自 Noax Capital（@iblanco_finance）对论文的转述，**未在 SSRN 原文中核对**：

| 项目 | 转述数值 |
| :--- | :--- |
| 买入流通股 1% 的季度价格影响（五个市值组） | 2.7%–4.5% |
| 同一基金、同一季度：最小股票平均交易占组合比例 | 略低于 0.2% |
| 同一基金、同一季度：最大股票平均交易占组合比例 | 约 0.6% |
| 均值方差模型 | 无法同时解释按百分比调仓与资金流价格效应 |
| 持仓估计的需求 vs 价格估计的需求 | 不一致 |

**数据口径**：共同基金与 13F 持仓，样本与市场范围以原文为准；季度价格影响不等于日内冲击成本。

## 4. 对执行与容量的含义

1. **用“占流通股比例”而非美元金额估计冲击**：同样 \$100M 的订单，对 \$1B 市值股票是 10% 流通股，对 \$100B 市值股票只有 0.1%；按美元套用同一平方根冲击系数会低估小盘冲击、高估大盘冲击；而套用均值方差模型的大盘更高乘数则高估大盘、低估小盘。
2. **拆单与容量上限**：若冲击主要取决于持仓百分比变化，则策略容量应同时看“单笔占流通股比例”和“调仓幅度占持仓比例”，而不是只看 ADV 参与率。
3. **机构 AUM 与流动性范围**：AUM 越大、可投范围越不流动，组合调整越依赖股票市值——这对大资金策略的容量估计与调仓频率选择有直接影响。

## 5. 数值算例（Check 0）

```python
# 1) 同样 $100M 订单在不同市值股票上的流通股占比
order = 100e6
for mcap in [1e9, 10e9, 100e9]:
    print(mcap / 1e9, round(order / mcap * 100, 3), "% of shares outstanding")
# 2) 1% 流通股流对应 2.7%–4.5% 季度价格变动：线性外推仅作量级示意
lo, hi = 2.7, 4.5
print(round(lo / 1, 2), round(hi / 1, 2), "pp per 1% flow")
print(round(0.1 * lo, 3), round(0.1 * hi, 3), "pp per 0.1% flow (linear toy)")
# 3) 13F 占比核对：小盘 0.2% vs 大盘 0.6% 的组合交易占比
print(round(0.6 / 0.2, 1))   # 3x
```

同样 \$100M 订单对 \$1B / \$10B / \$100B 市值公司分别是 10% / 1% / 0.1% 的流通股——在“按流通股比例定价”的机制下，美元订单的冲击会随市值呈数量级差异；而按百分比调仓的机构会让不同市值组的 price multiplier 回到相近水平。

## 6. 失效边界与风险

1. **工作论文，全文未核实**：SSRN 7721058（ML-Quant 标注 Released 2026-11-18）为工作论文；本卡只核验了作者页摘要，具体回归表格与 2.7%–4.5% 等数字来自二手转述。
2. **季度价格影响 ≠ 交易成本**：2.7%–4.5% 是一个季度的价格移动，包含信息效应与流动性效应，不能直接当作单笔执行滑点。
3. **需求口径不一致**：持仓变化反推的需求与价格反推的需求不一致，意味着基于 13F 的冲击估计可能有偏。
4. **样本限制**：共同基金与 13F 持仓（美国机构），不覆盖高频做市、散户流或加密市场；跨市场外推需谨慎。
5. **模型简化**：按持仓百分比变化的线性/凸调整成本是抽象；真实冲击还受波动率、订单不平衡、市场状态影响（参见[平方根冲击律](market-impact-kyle-amihud-sqrt.md)）。

## 关联卡片

- [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律](market-impact-kyle-amihud-sqrt.md)
- [母单传播子与潜在流动性冲击衰减](metaorder-propagator-latent-liquidity-impact-decay.md)
- [中低频策略容量上限估算：平方根冲击律、净夏普衰减曲线与最薄腿瓶颈](../06-research-systems/strategy-capacity-ceiling-and-sqrt-impact-decay.md)
- [Obizhaeva–Wang 瞬时冲击弹性与 Gatheral 无动态套利条件](transient-impact-obizhaeva-wang-and-no-dynamic-arbitrage.md)
- [横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF](../02-strategies/equities/ml-empirical-asset-pricing-and-cross-sectional-models.md)
