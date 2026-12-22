---
id: strat-truncated-kurtosis-swaps-tail-risk
title: "截断峰度互换与尾部风险因子：把严重亏损从方差和偏度里拆出来"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities]
tags: [options, volatility, tail-risk, kurtosis-swap, risk-premium, drawdown, spx]
evidence: empirical
sources:
  - "Zhang, M. & Olmo, J. (2026). *The Tail Risk Premium in Index Options.* Working Paper, SSRN 7771784（2026-12-11 发布；2026-12-22 通过 SSRN 元数据与 ML-Quant 摘要核验，SSRN 全文返回 403 未打开）"
  - "ML-Quant (2026-12-12), Quant Letter No. 143 / paper summary: https://www.ml-quant.com/papers/ssrn/7771784（CC BY 4.0 摘要；仅作二手摘要核验）"
  - "Zhang, M. & Olmo, J. (2026). *The Term Structure of Implied Moments Premia.* FoFI 2026 Working Paper（相关但未读全文）"
updated: 2026-12-22
summary: "截断峰度互换把期权收益限制在严重亏损区间，从方差与偏度之外单独复制尾部风险；由其合成的 Tail Risk Factor 与严重市场亏损关系更强，日频调节股票敞口可降最大回撤并提高相对 SPX 的收益（SSRN 7771784，细节未核实）。"
---

# 截断峰度互换与尾部风险因子：把严重亏损从方差和偏度里拆出来

> **核心判断**：方差互换复制的是收益的二阶矩，偏度互换复制三阶矩，两者都会把“普通波动”和“极端亏损”混在一起。Meng Zhang 与 Jose Olmo（2026）构造的截断峰度互换（truncated kurtosis swaps）把 payoff 限制在严重亏损区间，只对尾部定价；由这类合约合成的 Tail Risk Factor（TRF）与严重市场亏损的关系强于与普通收益的关系，用日频 TRF 调节股票敞口的策略相对买入并持有 SPX 降低了最大回撤并提高了年化收益。**注意**：SSRN 全文被 403 拦截，以下机制描述来自摘要级二手来源，合约条款、样本期与收益数字均未核实。

## 1. 机制：为什么需要“截断”的峰度

- **方差与 VIX**：无模型隐含方差由全行权价虚值期权按 $1/K^2$ 加权复制，对应 30 天方差互换；它把上行与下行的波动都计入（参见[无模型 VIX 与方差互换](vix-model-free-calculation.md)）。
- **偏度**：偏度互换 / 风险逆转更多反映左右尾的不对称，但仍混合了“温和下行”与“崩盘”。
- **截断峰度互换**：把 payoff 限制在“严重亏损”区间（尾部阈值以下），使合约主要对深度尾部事件敏感；由这些合约构造的 TRF 因此更接近“纯尾部风险溢价”，而不是普通波动率风险溢价。
- **可交易含义**：如果 TRF 能预测严重亏损后的补偿，或能在普通时期作为股票敞口的择时开关，就可以把尾部风险单独剥离出来定价与对冲，而不是用买看跌、卖波动率等混合工具。
- **相关论文**：同作者 FoFI 2026 工作论文《The Term Structure of Implied Moments Premia》讨论隐含矩溢价的期限结构（本卡未读全文，仅登记线索）。

## 2. 论文报告的核心发现（摘要级，未读全文）

| 项目 | 摘要级信息 | 核实状态 |
| :--- | :--- | :--- |
| 工具 | truncated kurtosis swaps，payoff 限制在 severe losses | 二手摘要 |
| 因子 | Tail Risk Factor（TRF），由截断峰度互换合成 | 二手摘要 |
| 预测关系 | TRF 与严重市场亏损的关系强于与普通收益的关系 | 二手摘要 |
| 策略 | 日频 TRF 调节股票敞口 vs SPX buy-and-hold：最大回撤下降、年化收益上升 | 二手摘要，未给具体数值 |
| 发表 | SSRN 7771784，2026-12-11 发布 | SSRN 元数据 |

**未核实项（不得当作已知）**：截断阈值的定义、合约复制公式与行权价加权、样本市场与样本期、对冲成本与交易成本、回撤与收益的具体数值、作者对尾部溢价的定价解释。

## 3. 与现有波动率策略的关系

- **不是 VRP 的替代**：卖出看跌期权 / 卖波动率（参见[波动率风险溢价](volatility-risk-premium.md)）赚的是隐含方差高于已实现方差的保险溢价，敞口在普通下跌与崩盘中都会亏；TRF 只针对严重亏损区间，两者的收益来源与尾部暴露不同。
- **不是偏度保护**：偏度交易与尾部保护（参见[波动率偏度与尾部保护](options-skew-and-tail-hedging.md)）通过价差结构在正常期降低成本、在危机中提供凸性赔付；TRF 更像把“深度尾部”从偏度里再切一层，作为择时信号或独立风险因子。
- **可作为股票仓位的条件变量**：若 TRF 与后续严重亏损相关，可用于降低危机期的股票 Beta，而不是长期持有尾部保险（后者有持续的负 carry）。

## 4. 数值算例（Check 0，合成示意，非论文公式）

用一个双峰/厚尾合成分布说明“截断”如何把普通波动与尾部贡献分开：

```python
import numpy as np
rng = np.random.default_rng(7)
# 合成日收益：95% 正态(-0.0002, 0.008) + 5% 崩盘(-0.05, 0.02)
normal = rng.normal(-0.0002, 0.008, 200_000)
crash = rng.normal(-0.05, 0.02, 10_000)
r = np.concatenate([normal, crash])
thr = -0.03
var_all = np.mean(r**2)
var_trunc = np.mean(np.where(r < thr, r**2, 0.0))
print(round(var_all, 6), round(var_trunc, 6), round(var_trunc / var_all, 3))
# 方差总量里尾部（r<-3%）的占比
print(round(np.mean(r < thr), 3))
```

合成结果中，低于阈值（$r<-3\%$）的样本仅占约 4%，却贡献了方差总量约 68%；截断后只保留 $r<-3\%$ 的平方项，从而把“普通波动”从尾部风险中剥离。该算例只演示截断思想，不代表论文的合约定价公式。

## 5. 失效边界与风险

1. **SSRN 全文未核实**：本卡只基于 SSRN 元数据与 ML-Quant 摘要；在拿到原文前，不能引用其回撤/收益数字，也不能把 TRF 当作已验证的可交易因子。
2. **尾部合约的流动性与成本**：深度虚值期权/尾部互换的买卖价差宽、容量小，复制与展期成本可能吞掉溢价；摘要未给成本口径。
3. **截断阈值敏感性**：阈值选得太浅会混入普通下跌，选得太深则样本稀少、估计噪声大；论文未在摘要中披露阈值选择与稳健性。
4. **样本外与体制依赖**：尾部风险溢价高度依赖危机样本；若样本期只覆盖少数几次崩盘，策略回撤改善可能来自事后拟合。
5. **择时信号的执行滞后**：日频 TRF 调节股票敞口需要收盘后计算与次日执行，跳空风险仍存在；摘要未说明执行时点与换手成本。

## 关联卡片

- [波动率风险溢价（卖出看跌期权 / VRP）](volatility-risk-premium.md)
- [波动率偏度 Skew 交易与尾部保护策略](options-skew-and-tail-hedging.md)
- [CBOE 无模型 VIX 指数计算与方差互换复制](vix-model-free-calculation.md)
- [极值理论 EVT、肥尾分布与 Copula 尾部相依](../../01-foundations/extreme-value-theory-and-copulas.md)
- [期权仓位、尾部对冲与对冲成本](option-sizing-tail-hedge-and-hedging-cost.md)
