---
id: strat-risk-parity
title: "风险平价（Risk Parity / Equal Risk Contribution）"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, risk, parity, equal-risk-contribution, leverage-aversion, asset-allocation]
evidence: peer-reviewed
sources:
  - "Asness, C. S., Frazzini, A. & Pedersen, L. H. (2012). *Leverage Aversion and Risk Parity.* Financial Analysts Journal, 68(1), 47-59."
  - "Maillard, S., Roncalli, T. & Teïletche, J. (2010). *The Properties of Equally Weighted Risk Contribution Portfolios.* Journal of Portfolio Management, 36(4), 60-70."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-11
summary: "令股票、名义债券、通胀挂钩债与商品等大类资产对组合总方差的边际风险贡献相等，并辅以适度杠杆锚定目标波动率；本质是对杠杆厌恶溢价与全天候宏观分散化的系统收割，但极度脆弱于高通胀加息引发的股债同跌。"
---

# 风险平价（Risk Parity / Equal Risk Contribution）

> **核心判断**：传统 60/40 股债组合看似资金分散，实则约 $85\%\text{–}90\%$ 的波动方差全部押注在股票单一风险源上；风险平价通过超配低波动资产并施加适度杠杆，换取更高的单位风险回报，但它的辉煌史（1982–2021）叠加了长达 40 年的债券牛市顺风——一旦进入**高通胀紧缩、股债相关性转正**的宏观环境（如 2022 年），加杠杆的债券腿反而会成为最大亏损源。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每月调仓（风险预算季度/年度复核） | 全球股指、中长期国债、通胀保值债（TIPS）、黄金与一篮子商品期货/ETF |

## 核心机制与经济逻辑

风险平价（亦称等风险贡献组合，ERC）拒绝预测各类资产的精确预期收益（因均值估计误差极大导致传统均值-方差优化 MVO 极不稳定），转而围绕**宏观增长与通胀四象限**（桥水“全天候”逻辑）均衡分配风险预算：

- **杠杆厌恶理论（Leverage Aversion，Asness, Frazzini & Pedersen, 2012）**：大多数养老金与散户面临杠杆禁令或高昂融资成本，为了追求高绝对回报只能被迫拥挤买入高波动、高 Beta 的股票，从而压低了股票的单位风险超额收益（夏普比率）；而低波动资产（国债、高等级信用债）相对被低估，具备更高的无杠杆夏普比率。能够以接近无风险利率通过期货加杠杆的投资者，超配低波动资产并缩放至目标波动率，可在同等风险下系统性击败传统 60/40 组合。
- **真实宏观分散**：确保增长超预期（股票/商品受益）、衰退通缩（国债受益）、滞胀飙升（商品/黄金/TIPS 受益）四种环境下都有同等风险权重的资产对冲亏损。

## 精确信号公式与数学定义

设 $N$ 类资产的权重向量为 $\mathbf{w} = (w_1, \dots, w_N)^\top$（满足 $w_i > 0, \sum_i w_i = 1$），协方差矩阵为 $\mathbf{\Sigma}$，组合波动率为 $\sigma_p(\mathbf{w}) = \sqrt{\mathbf{w}^\top \mathbf{\Sigma} \mathbf{w}}$。

1. **边际风险贡献（MRC）与风险贡献（RC）**：由欧拉齐次函数定理，组合总波动率可精确分解为各资产风险贡献之和：

$$\text{MRC}_i = \frac{\partial \sigma_p}{\partial w_i} = \frac{(\mathbf{\Sigma}\mathbf{w})_i}{\sigma_p(\mathbf{w})}, \qquad \text{RC}_i = w_i \cdot \text{MRC}_i = \frac{w_i (\mathbf{\Sigma}\mathbf{w})_i}{\sigma_p(\mathbf{w})}, \qquad \sum_{i=1}^{N} \text{RC}_i = \sigma_p(\mathbf{w})$$

2. **等风险贡献（ERC）精确求解目标**（Maillard, Roncalli & Teïletche, 2010）：要求每类资产的风险贡献严格等于 $1/N$（或预设风险预算 $b_i$），等价于求解凸优化问题：

$$\min_{\mathbf{w} > 0} \sum_{i=1}^{N}\sum_{j=1}^{N}\left(w_i (\mathbf{\Sigma}\mathbf{w})_i - w_j (\mathbf{\Sigma}\mathbf{w})_j\right)^2 \quad \text{s.t.} \quad \sum_{i=1}^{N} w_i = 1$$

（当所有资产两两相关性相等时，ERC 退化为简洁的**朴素波动率倒数加权 Naive Risk Parity**：$w_i^{\text{naive}} = \frac{1/\sigma_i}{\sum_j 1/\sigma_j}$）。

3. **目标波动率杠杆缩放**：先求得和为 $1$ 的基础权重 $\mathbf{w}^*$，再按目标年化波动率 $\sigma_{\text{target}}$（机构常用 $10\%\text{–}12\%$）缩放总敞口，得到实际名义仓位 $\tilde{\mathbf{w}} = \min\!\left(\frac{\sigma_{\text{target}}}{\sigma_p(\mathbf{w}^*)},\ L_{\max}\right) \cdot \mathbf{w}^*$（典型机构总名义杠杆约 $1.5\times\text{–}2.5\times$）。

## 组合构建、权重与执行规则

| 资产支柱（四象限平衡） | 典型期货 / ETF 标的 | 建议风险预算 $b_i$ | 未加杠杆典型名义权重参考 |
|---|---|---|---|
| 全球股票（增长正冲击） | ES / MSCI World / SPY | $25\%$ | $12\%\text{–}18\%$ |
| 中长期名义国债（衰退通缩） | TY / US 10Y / IEF+TLT | $25\%$ | $45\%\text{–}55\%$ |
| 通胀保值债（温和通胀） | US TIPS / SCHP / TIP | $25\%$ | $18\%\text{–}25\%$ |
| 商品与黄金（滞胀供给冲击） | 黄金 GC + 一篮子商品 / GLD+DBC | $25\%$ | $10\%\text{–}15\%$ |

```python
# 精确等风险贡献（ERC）牛顿/SLSQP 求解 + 目标波动率杠杆缩放
import numpy as np
from scipy.optimize import minimize

def solve_erc_weights(cov_ann, target_vol=0.10, max_leverage=2.5):
    n = cov_ann.shape[0]
    def obj(w):
        port_var = float(w @ cov_ann @ w)
        rc = w * (cov_ann @ w) / max(port_var, 1e-12)
        return float(np.sum((rc - 1.0 / n) ** 2))
    res = minimize(
        obj, np.ones(n) / n, method="SLSQP",
        bounds=[(1e-4, 1.0)] * n,
        constraints={"type": "eq", "fun": lambda w: np.sum(w) - 1.0},
    )
    w_base = res.x / np.sum(res.x)
    base_vol = float(np.sqrt(w_base @ cov_ann @ w_base))
    leverage = min(target_vol / max(base_vol, 1e-6), max_leverage)
    return w_base * leverage
```

## 市场摩擦与数据需求

- **融资成本是加杠杆风险平价的隐形杀手**：风险平价依靠期货隐含融资（接近无风险利率 $r_f$）将低波动债券放大至目标风险。一旦收益率曲线倒挂（短端融资利率 $r_f$ 高于 10 年期国债收益率，如 2022–2024 年），加杠杆持有国债本身就承受持续的**负套息（Negative Carry）**；若散户使用高息券商融资买入债券 ETF，策略从数学上注定跑输。
- **协方差窗口选择与相关性突变**：使用过长窗口（如 3 年）估计协方差会在股债相关性由负转正时反应迟钝；实务常采用 **波动率快估（60 日 EWMA）+ 相关性慢估（252 日收缩矩阵）** 拼接协方差矩阵，防止相关性噪声引发剧烈换手。
- **数据需求**：含股息与票息再投资的期货超额收益指数（或 Total Return ETF）日度序列，及对应无风险利率（SOFR/T-Bill）用于精确扣除杠杆融资成本。

## 学术与实证表现边界

Asness, Frazzini & Pedersen (2012) 在 1926–2010 年美国及 1986–2010 年全球 11 国跨资产数据中验证，无杠杆与匹配波动率杠杆的风险平价组合夏普比率均显著高于传统 60/40 组合（美国长样本中风险平价夏普约 $0.60\text{–}0.75$，显著高于 60/40 的约 $0.45\text{–}0.50$），且在 2000 科网泡沫与 2008 金融危机中回撤仅为 60/40 的一半左右。然而必须清醒认识到：1981–2020 年美债收益率从 $15\%$ 单边跌至 $0.5\%$ 为债券超配提供了史诗级结构顺风；剥离债券长期降息红利后，风险平价在中性利率周期的合理长期夏普预期为 $0.45\text{–}0.65$。

## 失效方式与反面证据

1. **通胀飙升与激进加息期的股债双杀（2022 年惨案）**：风险平价高度依赖股债负相关性作为减震器；2022 年通胀失控迫使美联储激进加息，股债相关性迅速翻正至 $+0.5$ 以上，标普 500 跌 $18\%$ 同时美债长端暴跌超 $25\%$，众多知名 $10\%\text{–}12\%$ 目标波动率的机构风险平价基金录得 $-20\%$ 至 $-28\%$ 的历史最大回撤（远超 60/40 预期保护）。
2. **流动性危机下的全资产同跌与被迫去杠杆（2020 年 3 月“Dash for Cash”）**：2020 年 3 月中旬市场出现极端美元流动性枯竭，连美国国债与黄金也随股市同步暴跌；高杠杆风险平价基金因组合波动率骤升与保证金追加，被迫同步抛售国债与股票，加剧了市场踩踏并锁定了底部亏损。
3. **资产定义不当导致的隐性集中（资产重复计数）**：朴素 ERC 算法按“标的个数”平分风险——若在资产池里同时放入标普 500、纳斯达克、欧洲股市、新兴市场 4 个股票资产而只放 1 个国债和 1 个商品，实质上又把超过 $60\%$ 的风险还给了股票；因此必须按宏观因子聚类分组（或改用 [层次风险平价 HRP](../../05-risk-portfolio/hierarchical-risk-parity-hrp.md)）。

## 原始研究与文献

- Asness, C. S., Frazzini, A. & Pedersen, L. H. (2012). *Leverage Aversion and Risk Parity.* Financial Analysts Journal, 68(1), 47-59.
- Maillard, S., Roncalli, T. & Teïletche, J. (2010). *The Properties of Equally Weighted Risk Contribution Portfolios.* Journal of Portfolio Management, 36(4), 60-70.
- Qian, E. (2005). *Risk Parity Portfolios: Efficient Portfolios Through True Diversification.* PanAgora Asset Management White Paper.

## 关联卡片

[趋势跟踪的凸性引擎与风险平价下界](trend-following-convexity-variance-and-signal-saturation.md) · [CTA 流派分岔：纯价格趋势 vs 多策略另类市场](cta-schools-pure-trend-vs-diversified-and-alternative-markets.md) · [层次风险平价（HRP）](../../05-risk-portfolio/hierarchical-risk-parity-hrp.md) · [波动率管理组合](volatility-targeting.md) · [相关性崩塌与分散化失效](../../05-risk-portfolio/correlation-breakdown-and-diversification.md) · [时间序列动量（趋势跟踪）](time-series-momentum.md)
