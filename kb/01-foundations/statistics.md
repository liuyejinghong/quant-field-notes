---
id: found-statistics
title: "交易者的统计学"
domain: 01-foundations
subdomain: statistics
kind: concept
markets: [multi-asset]
tags: [foundations, math, statistics, hypothesis-testing, multiple-testing, sharpe-ratio]
evidence: peer-reviewed
sources:
  - "Lo, A. W. (2002). The Statistics of Sharpe Ratios. Financial Analysts Journal."
  - "Harvey, C. R., Liu, Y., & Zhu, H. (2016). ... and the Cross-Section of Expected Returns. Review of Financial Studies."
  - "Bailey, D. H., & López de Prado, M. (2014). The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality. Journal of Portfolio Management 40(5), 94-107."
updated: 2026-12-20
summary: "量化统计学的核心不是算均值，而是回答策略超额收益能否穿透采样噪声、序列自相关与多重检验通胀；单因子 t>2 已不够，多轮搜索后门槛须抬升至 t>3 乃至 DSR 检验。"
---

# 交易者的统计学

> **核心判断**：在低信噪比金融市场中，统计学决定你发现的是可复现的结构性溢价，还是参数搜索制造的假阳性；未经自相关修正与多重检验惩罚的夏普比率与 $t$ 统计量，几乎必然高估实盘表现。

## 核心公式与统计直觉

### 1. 大数定律、中心极限定理与有效样本量

在独立同分布（i.i.d.）假设下，样本均值 $\bar{r}$ 的标准误按 $\text{SE} = \sigma / \sqrt{n}$ 收敛。但策略收益（尤其持仓跨期或低频平滑估值）常存在阶为 $k$ 的自相关 $\rho_k$，真实方差放大、有效样本量坍缩：

$$n_{\text{eff}} \approx \frac{n}{1 + 2\sum_{k=1}^{L}\left(1 - \frac{k}{L+1}\right)\rho_k}$$

当策略日收益一阶自相关 $\rho_1 = 0.25$ 时，有效样本量仅剩名义样本的约 $67\%$；忽略自相关会把 $t$ 值虚增约 $22\%$。实务中估算均值或回归系数显著性时，必须使用 **Newey-West (HAC) 异方差自相关稳健标准误**。

### 2. 夏普比率的渐近分布与检验年限

对年化夏普比率 $\widehat{\text{SR}}$，在 i.i.d. 正态假设下 $t \approx \widehat{\text{SR}}\cdot\sqrt{Y}$（$Y$ 为样本年数）。但真实收益普遍存在负偏度 $\gamma_3 < 0$ 与超额峰度 $\gamma_4 > 0$（厚尾）。按 Lo (2002) 与 Bailey–López de Prado (2014)，夏普比率估计值的标准误为：

$$\sigma_{\widehat{\text{SR}}} = \sqrt{\frac{1 - \gamma_3\,\widehat{\text{SR}} + \frac{\gamma_4}{4}\,\widehat{\text{SR}}^2}{n - 1}}$$

其中 $n$ 为观测期数（非年化 $\widehat{\text{SR}}$）。负偏度（如卖权、套息策略）与厚尾会显著拉大 $\sigma_{\widehat{\text{SR}}}$，使同等样本长度下达到统计显著所需时间更长。

| 年化夏普 $\text{SR}$ | 单次检验 $t \ge 2$ 所需年数 | 多重检验 $t \ge 3$ 所需年数 | 常见策略对应的现实分布 |
|---|---|---|---|
| **2.5** | 0.64 年 | 1.44 年 | 极少数高频/微结构套利（容量受限） |
| **1.5** | 1.78 年 | 4.00 年 | 顶级多策略组合或强结构性加密套息 |
| **1.0** | 4.00 年 | 9.00 年 | 优质中低频趋势/横截面因子实盘上限 |
| **0.5** | 16.00 年 | 36.00 年 | 绝大多数公开学术单因子扣费后水平 |
| **0.3** | 44.44 年 | 100.00 年 | 统计上在人类职业生涯内几乎不可证伪 |

### 3. 多重检验与通胀夏普校正

若你在零真实优势的策略池中尝试 $N$ 个近似独立的变体，纯凭运气出现的最大夏普比率期望值约为：

$$\mathbb{E}[\max_{1\le i\le N} \widehat{\text{SR}}_i] \approx \sigma_{\text{SR}}\left[(1 - \gamma)\Phi^{-1}\!\left(1 - \frac{1}{N}\right) + \gamma\,\Phi^{-1}\!\left(1 - \frac{1}{Ne}\right)\right]$$

其中 $\gamma \approx 0.5772$ 为欧拉常数。仅尝试 $N=100$ 组参数，纯噪声的最大 $t$ 值期望即可超过 $2.5$。因此 Harvey–Liu–Zhu (2016) 提出横截面新因子门槛应从 $t > 2.0$ 提高至 **$t > 3.0$**，或直接采用 **Deflated Sharpe Ratio (DSR)** 与 **Benjamini-Hochberg (FDR)** 控制假发现率。

Bailey & López de Prado (2014) 在 *Journal of Portfolio Management* 40(5):94–107 给出 DSR 的系统处理：上述 $\mathbb{E}[\max\text{SR}]$ 与 DSR 门槛都直接依赖有效试验次数 $N_{\text{eff}}$ 的估计。把高度相关或复制的变体当成独立试验会高估 $N_{\text{eff}}$，抬高 $\mathbb{E}[\max \text{SR}]$ 与 DSR 门槛、过度惩罚真实策略；反之低估 $N_{\text{eff}}$（例如漏记已做试验，或使用被复制变体拖低的 Galwey 计数）会压低门槛并提高假阳性率。$N_{\text{eff}}$ 的选型与单调性陷阱见[6 层反过拟合审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)。

### 4. 线性回归与 Alpha/Beta 分解

$$r_{p,t} - r_{f,t} = \alpha + \sum_{j=1}^{K}\beta_j F_{j,t} + \varepsilon_t$$

- **信息比率（IR）**：$\text{IR} = \alpha / \sigma(\varepsilon)$，衡量扣除已知因子（市场、规模、动量、波动率）后的纯选标/择时能力；
- **样本外判定标准**：不仅要看 $\hat{\alpha} > 0$ 且 Newey-West $t(\hat{\alpha}) > 2.5$，还要检查残差是否稳定、$\beta$ 是否随体制剧烈漂移。
- **因子检验的口径**：逐期 IC 序列的 $t > 2$ 只是单次检验；在因子库里搜出来的候选，沿用本卡 $t > 3$ 与 DSR 的门槛。IC / ICIR 的定义、预处理顺序与“口头 IC 门槛无文献依据”的说明见[因子预处理、再标准化与中性化流水线卡](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)。

## 可落地 Python 检验片段

```python
import math
from scipy.stats import norm

def psr_and_se(returns, sr_benchmark=0.0):
    """计算考虑偏度与超额峰度的夏普标准误及概率夏普比率 (PSR)。"""
    n = len(returns)
    mu = sum(returns) / n
    var = sum((r - mu) ** 2 for r in returns) / (n - 1)
    sd = math.sqrt(var)
    sr = mu / sd
    skew = sum(((r - mu) / sd) ** 3 for r in returns) / n
    ex_kurt = sum(((r - mu) / sd) ** 4 for r in returns) / n - 3.0
    se = math.sqrt((1.0 - skew * sr + 0.25 * (ex_kurt + 3.0 - 1.0) * sr * sr) / (n - 1))
    psr = norm.cdf((sr - sr_benchmark) / se)
    return sr, se, psr
```

## 失效方式与反面证据

1. **忽略试错次数 $N$ 的事后选择偏差**：团队跑了 500 组参数网格，只把最优曲线拿去做单次 $t$ 检验，报告 $p < 0.01$；实际 Family-Wise Error Rate 接近 $1 - 0.99^{500} = 99.3\%$，上线后净值迅速回归零均值。
2. **用高频率切分虚增样本量**：把 2 年的日频策略改成 5 分钟取样，看似 $n$ 扩大 288 倍，但由于持仓周期未变、收益高度重叠，有效独立观测数并未增加，按 $n$ 算出的 $t$ 值严重失真。
3. **非平稳体制下的全样本回归**：把 2017–2025 年横跨零利率与高利率的样本混在一起做静态 OLS，得到的 $\hat{\beta}$ 与 $R^2$ 只是不同体制的均值伪影，在体制切换节点（如 2022 加息周期）残差方差暴增，Alpha 瞬间翻负。
4. **极端异常值主导线性回归**：单个黑天鹅日（如 $-20\%$）可以凭借高杠杆点（High Leverage）把整段 OLS 回归斜率与 $t$ 值完全拉偏，未做 Winsorize、Rank 回归或剔除 Top-K 交易的显著性检验不可轻信。

## 关联卡片

- [交易者的概率论](probability.md)
- [交易者的时间序列](time-series.md)
- [6 层反过拟合统计审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [蒙特卡洛与置换检验](../03-backtesting-validation/monte-carlo-and-permutation-tests.md)
- [风险调整指标深度解析](../03-backtesting-validation/risk-adjusted-metrics-deep-dive.md)
- [因子预处理、再标准化与中性化流水线：Qlib / AlphaLens 实现对照与顺序陷阱](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)
- [因果因子投资与去偏机器学习：DAG、DML 与不变预测](causal-factor-investing-and-debiased-ml.md)
- [重叠标签 IC 序列自相关、VIF 推导与 HAC 检验](overlapping-horizon-ic-hac-and-hansen-hodrick.md)
- [横截面因子检验：分层组合排序、Fama-MacBeth 两步回归与 Shanken 修正](cross-sectional-factor-testing-quantile-sort-and-fama-macbeth.md)
- [面板标准误：Petersen 误差结构、双向聚类与 Driscoll-Kraay 时空 HAC](panel-standard-errors-clustering-and-driscoll-kraay.md)
