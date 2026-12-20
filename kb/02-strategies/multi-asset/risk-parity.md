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
  - "Bridgewater Associates (2012). *The All Weather Story.* Institutional White Paper, January 2012."
  - "Campbell, J. Y., Pflueger, C. & Viceira, L. M. (2020). *Macroeconomic Drivers of Bond and Equity Risks.* Journal of Political Economy, 128(8), 3148-3185."
  - "Brixton, A., Brooks, J., Hecht, P., Ilmanen, A., Maloney, T. & McQuinn, N. (2023). *A Changing Stock-Bond Correlation: Drivers and Implications.* Journal of Portfolio Management, 49(4), 64-80."
  - "Neville, H., Draaisma, T., Funnell, B., Harvey, C. R. & Van Hemert, O. (2021). *The Best Strategies for Inflationary Times.* Journal of Portfolio Management, 47(8), 8-37."
  - "Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. & Vrugt, E. B. (2018). *Carry.* Journal of Financial Economics, 127(2), 197-225."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
  - "RobotWealth, Exponentially weighted covariance in an Equal Risk Contribution portfolio optimisation problem, https://robotwealth.com/exponentially-weighted-covariance-in-an-equal-risk-contribution-portfolio-optimisation-problem/"
updated: 2026-12-20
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

## 预期 vs 意外：风险预算的对象是宏观意外

资产价格已经折现了共识**预期**的经济条件，因此价格主要对相对预期的**意外**作出反应，而且只沿两个轴展开：经济增长（相对预期上行/下行）与通胀（相对预期上行/下行）。这是风险平价不去预测收益、而去做风险预算的根本理由——可预测的是意外的结构，不是意外的方向。

| 意外象限 | 结构性受益资产 |
|---|---|
| 增长↑ | 股票、公司债、商品 |
| 增长↓ | 名义政府债 |
| 通胀↑ | TIPS、商品、黄金 |
| 通胀↓ | 名义债券与金融资产 |

Bridgewater (2012) 的关键设计不是“买这四类资产”，而是把**风险**（而非资金）在四个意外象限间等分，每象限约 $25\%$ 风险预算。这样组合对不可预测的宏观 regime 切换结构性免疫：任何单一象限的意外只能伤害约四分之一的风险预算，另外三个象限的资产在同一时点提供对冲。反过来按传统资金配比（如 60/40）会让股票腿独占约九成方差，而股票腿同时暴露于“增长↑”与“通胀↓”两个象限；一旦通胀上行象限主导，股票与名义债同时受损，组合在两个象限上一起亏钱，没有任何一条腿在对冲。

## 股债相关性的宏观结构：符号不是常数

风险平价的分母是相关性矩阵，而股债相关性不是统计常数，是宏观冲击结构的函数。

Brixton et al. (2023) 把股票与名义债券的敏感度拆成两类新闻：对**增长消息**的敏感度符号相反（增长上行→股票上、债券下），对**通胀消息**的敏感度符号相同（通胀上行→股票与名义债券同跌）。因此相关性由两个结构驱动决定，二者合计解释约 $70\%$ 的美国长期股债相关性变动（国际样本同样成立）：一是通胀波动相对增长波动的比值（通胀波动占优则偏正，增长波动占优则偏负）；二是增长与通胀的相关性（需求冲击主导时二者同向→股债偏负；供给/滞胀冲击主导时二者反向→股债偏正）。关键推论是：**通胀的绝对水平本身不决定符号**。

Campbell et al. (2020) 用带习惯形成偏好与时变风险溢价的新凯恩斯模型给出同一结论的微观基础：供给冲击/滞胀主导时，通胀与产出缺口负相关——通胀上行伤债券、产出下行伤股票，名义债券因此变成有正股票 beta 的风险资产（股债正相关）；可信货币政策下的需求冲击主导时，通胀与产出缺口正相关——衰退伴随通胀回落与降息，名义债券变成负 beta 的避险资产（股债负相关）。这解释了 1970–1990 年代股债正相关、2001 年后转为负相关的结构性翻转。

对组合的直接含义：正股债相关性会给静态 60/40 与名义债重仓的风险平价造成“分散化赤字”——相关性矩阵里最大的那个负号消失了，杠杆化的债券腿从减震器变成同向放大器。补丁不是调参数，而是引入商品或动态流动的另类资产，去补上“通胀上行”这个缺失象限（见下文“失效方式与反面证据”第 1 条）。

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

**杠杆融资价差拖累的精确形式**（以下为本卡推导，非论文原式）。设基础权重 $w_i^*$（$\sum_i w_i^* = 1$）、总名义杠杆 $L \ge 1$、无风险利率 $r_f$、资产超额收益 $r_i^e = r_i - r_f$。若通过券商保证金买入现货/ETF（自有资金 1 份、借入 $L-1$ 份、借款利率 $r_f + s_{\text{fin}}$），组合超额收益为：

$$r^{\text{RP,excess}}_{\text{ETF}} = L\sum_i w_i^* r_i^e - (L-1)\,s_{\text{fin}}$$

若通过期货/掉期实现全额名义敞口 $L$（自有现金赚取 $r_f$，期货隐含融资相对 $r_f$ 存在价差 $s_{\text{fut}}$），组合超额收益为：

$$r^{\text{RP,excess}}_{\text{fut}} = L\sum_i w_i^* r_i^e - L\,s_{\text{fut}}$$

两者不能混用：前者只为借入的 $L-1$ 份付价差，后者为全部 $L$ 份名义付价差。数值算例（纯债券腿，假设当期滚降项 $\Delta y_{\text{roll}}^{\text{ann}} = 0$，以纯斜率演示；若曲线在长端局部向上倾斜带来正滚降，净 carry 见 [跨资产套息与全球套息因子](cross-asset-carry-and-global-carry-factor.md) 第 3 小节算例）：$y_t = 4\%$、$r_f = 5.25\%$、$L = 2$、$s_{\text{fin}} = 1.0\%$、$s_{\text{fut}} = 0.3\%$。单倍超额套息 $r^e = 4\% - 5.25\% = -1.25\%$，期货口径为 $2 \times (-1.25\%) - 2 \times 0.3\% = -3.1\%$，保证金 ETF 口径为 $2 \times (-1.25\%) - 1.0\% = -3.5\%$。倒挂曲线下放大杠杆等于放大负套息，这就是 2022–2024 年杠杆化债券腿的算术。

按 Koijen et al. (2018) 的债券套息分解，单倍持有国债腿的超额套息可进一步展开为斜率加滚降：

$$C_t^{\text{bond}} \approx (y_t - r_f) - D_{\text{mod}}\,\Delta y_{\text{roll}}^{\text{ann}}, \qquad \Delta y_{\text{roll}}^{\text{ann}} \equiv \frac{y_{T-\delta}(t) - y_T(t)}{\delta}$$

其中 $\Delta y_{\text{roll}}^{\text{ann}}$ 为持有 $\delta$ 年后债券沿当期曲线滚到更短期限的年化收益率变化。全线向上倾斜时斜率项与滚降项同为正，全线深度倒挂时两项同为负；负套息叠加融资加价后，放大 $L$ 倍的债券腿就从“低波动分散器”变成“持续负现金流”。

- **协方差窗口选择与相关性突变**：使用过长窗口（如 3 年）估计协方差会在股债相关性由负转正时反应迟钝；实务常采用 **波动率快估（60 日 EWMA）+ 相关性慢估（252 日收缩矩阵）** 拼接协方差矩阵，防止相关性噪声引发剧烈换手。
- **数据需求**：含股息与票息再投资的期货超额收益指数（或 Total Return ETF）日度序列，及对应无风险利率（SOFR/T-Bill）用于精确扣除杠杆融资成本。

## 学术与实证表现边界

Asness, Frazzini & Pedersen (2012) 在 1926–2010 年美国及 1986–2010 年全球 11 国跨资产数据中验证，无杠杆与匹配波动率杠杆的风险平价组合夏普比率均显著高于传统 60/40 组合（美国长样本中风险平价夏普约 $0.60\text{–}0.75$，显著高于 60/40 的约 $0.45\text{–}0.50$），且在 2000 科网泡沫与 2008 金融危机中回撤仅为 60/40 的一半左右。然而必须清醒认识到：1981–2020 年美债收益率从 $15\%$ 单边跌至 $0.5\%$ 为债券超配提供了史诗级结构顺风；剥离债券长期降息红利后，风险平价在中性利率周期的合理长期夏普预期为 $0.45\text{–}0.65$。

**通胀 regime 下的生存检验**：Neville et al. (2021) 用 1926 年以来 95 年、覆盖美国/英国/日本的数据，把 CPI 同比上行并突破 $5\%$ 的区间识别为通胀 regime（美国 8 段）。8 段美国通胀 regime 的平均年化实际收益为：被动股票约 $-7\%$、长期名义政府债（如 30 年期美国国债）约 $-8\%$、宽基商品约 $+14\%$（8 段全部为正，能源最强）、主动跨资产趋势跟踪约 $+25\%$（8 段全部为正）。黄金在通胀冲击期实际收益强、regime 外平淡；TIPS 能保住购买力但取决于起始实际收益率；股票因子中 Quality（QMJ，质量减垃圾）相对抗跌。对风险平价的含义是结构性的：四支柱里商品/黄金腿提供显著正实际收益、TIPS 视起始实际收益率可保值，而股票与名义债腿呈结构性负实际收益——“风险平价等于债券加杠杆”的简化版本在通胀期不是运气差，而是设计里缺了实物与通胀对冲腿。

## ERC 的协方差估计：EWMA vs 滚动窗口（practitioner 实例）

一个 5-ETF 日频 ERC 实例（TLT、SPY、GLD、VWO、EMB）对比两种协方差估计口径与等权基准（均未计交易成本）；表中“年化收益”为 `252 ×` 日均算术收益（非 CAGR）：

| 口径 | 年化收益 | 年化波动 | Sharpe |
| :--- | ---: | ---: | ---: |
| EWMA 两两协方差（恢复协方差矩阵，非 PSD 时做最近 PSD 修复（`Matrix::nearPD`））→ 每日 ERC 权重 | 7.10% | 8.52% | 0.8333 |
| 200 日滚动窗口协方差 → 每日 ERC 权重 | 6.78% | 8.62% | 0.7858 |
| 等权对照（原文代码 `weight=100/3`） | 10.06% | 18.44% | 0.5456 |

**等权对照口径**：原文代码对 5 资产组合使用 `weight=100/3`，即每资产 33.3%，5 资产合计权重 166.7%（5/3 杠杆）。将其去杠杆至总权重 1（即每资产 20%）后，年化收益约 6.04%、年化波动约 11.06%；Sharpe（`0.5456`）是尺度不变量，与杠杆倍数无关，因此“ERC 相对等权在 Sharpe 上占优”的比较结论仍成立，但表中 10.06%/18.44% 为 5/3 杠杆口径，不能直接与未加杠杆的 ERC 收益/波动逐项对比。

结论：主要增益来自 ERC 相对等权的风险均衡，而非 EWMA 协方差估计本身；EWMA 相比滚动窗口只是小幅改进。原文代码设置 `lambda = 0.99`、`wdw = 200`（$2/(1-0.99) = 200$，样本 2008-01-01 至 2023-11-16）；$\lambda$ 越小权重越灵敏，换手与成本也越高（原文未计成本）。

## 失效方式与反面证据

1. **通胀飙升与激进加息期的股债双杀（2022 年惨案）**：风险平价高度依赖股债负相关性作为减震器；2022 年通胀失控迫使美联储激进加息，股债相关性迅速翻正至 $+0.5$ 以上，标普 500 跌 $18\%$ 同时美债长端暴跌超 $25\%$，众多知名 $10\%\text{–}12\%$ 目标波动率的机构风险平价基金录得 $-20\%$ 至 $-28\%$ 的历史最大回撤（远超 60/40 预期保护）。
2. **流动性危机下的全资产同跌与被迫去杠杆（2020 年 3 月“Dash for Cash”）**：2020 年 3 月中旬市场出现极端美元流动性枯竭，连美国国债与黄金也随股市同步暴跌；高杠杆风险平价基金因组合波动率骤升与保证金追加，被迫同步抛售国债与股票，加剧了市场踩踏并锁定了底部亏损。
3. **资产定义不当导致的隐性集中（资产重复计数）**：朴素 ERC 算法按“标的个数”平分风险——若在资产池里同时放入标普 500、纳斯达克、欧洲股市、新兴市场 4 个股票资产而只放 1 个国债和 1 个商品，实质上又把超过 $60\%$ 的风险还给了股票；因此必须按宏观因子聚类分组（或改用 [层次风险平价 HRP](../../05-risk-portfolio/hierarchical-risk-parity-hrp.md)）。

## 原始研究与文献

- Asness, C. S., Frazzini, A. & Pedersen, L. H. (2012). *Leverage Aversion and Risk Parity.* Financial Analysts Journal, 68(1), 47-59.
- Maillard, S., Roncalli, T. & Teïletche, J. (2010). *The Properties of Equally Weighted Risk Contribution Portfolios.* Journal of Portfolio Management, 36(4), 60-70.
- Qian, E. (2005). *Risk Parity Portfolios: Efficient Portfolios Through True Diversification.* PanAgora Asset Management White Paper.
- Bridgewater Associates (2012). *The All Weather Story.* Institutional White Paper, January 2012.
- Campbell, J. Y., Pflueger, C. & Viceira, L. M. (2020). *Macroeconomic Drivers of Bond and Equity Risks.* Journal of Political Economy, 128(8), 3148-3185.
- Brixton, A., Brooks, J., Hecht, P., Ilmanen, A., Maloney, T. & McQuinn, N. (2023). *A Changing Stock-Bond Correlation: Drivers and Implications.* Journal of Portfolio Management, 49(4), 64-80.
- Neville, H., Draaisma, T., Funnell, B., Harvey, C. R. & Van Hemert, O. (2021). *The Best Strategies for Inflationary Times.* Journal of Portfolio Management, 47(8), 8-37.
- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. & Vrugt, E. B. (2018). *Carry.* Journal of Financial Economics, 127(2), 197-225.

## 关联卡片

[趋势跟踪的凸性引擎与风险平价下界](trend-following-convexity-variance-and-signal-saturation.md) · [CTA 流派分岔：纯价格趋势 vs 多策略另类市场](cta-schools-pure-trend-vs-diversified-and-alternative-markets.md) · [跨资产套息与全球套息因子](cross-asset-carry-and-global-carry-factor.md) · [国债现券-期货基差与资金套利](treasury-cash-futures-basis-and-fi-arbitrage.md) · [系统宏观与宏观动量](systematic-global-macro-and-macro-momentum.md) · [层次风险平价（HRP）](../../05-risk-portfolio/hierarchical-risk-parity-hrp.md) · [波动率管理组合](volatility-targeting.md) · [相关性崩塌与分散化失效](../../05-risk-portfolio/correlation-breakdown-and-diversification.md) · [时间序列动量（趋势跟踪）](time-series-momentum.md) · [利率互换多曲线、负互换利差、TIPS 通胀错价与 Swaption 波动率立方体](../fixed-income/irs-multicurve-ois-negative-swap-spreads-and-tips-inflation.md) · [Agency MBS 量化：负凸性、提前偿付 OAS、UMBS TBA 与 Dollar Roll 融资](../fixed-income/agency-mbs-negative-convexity-prepayment-oas-and-tba-rolls.md) · [资本效率叠加与再平衡择时运气（Return Stacking & RTL）](../../05-risk-portfolio/return-stacking-portable-alpha-and-rebalance-timing-luck.md)
