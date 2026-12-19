---
id: strat-volatility-targeting
title: "波动率管理组合（Volatility Targeting / Managed Portfolios）"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset]
tags: [multi-asset, volatility, targeting, volatility-managed, leverage-cap, ewma]
evidence: peer-reviewed
sources:
  - "Moreira, A. & Muir, T. (2017). *Volatility-Managed Portfolios.* Journal of Finance, 72(4), 1611-1644."
  - "Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. & van Hemert, O. (2018). *The Impact of Volatility Targeting.* Journal of Portfolio Management, 45(1), 14-33 (Man Institute)."
  - "Harvey, C. R., Hoyle, E., Rattray, S., Sargaison, M., Taylor, D. & van Hemert, O. (2019). *The Best of Strategies for the Worst of Times: Can Portfolios Be Crisis Proofed?* Journal of Portfolio Management / SSRN 3383173 (Man Institute)."
  - "Cederburg, S., O'Doherty, M. S., Wang, F. & Yan, X. S. (2020). *On the Performance of Volatility-Managed Portfolios.* Journal of Financial Economics, 138(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
  - "Salt Financial (2025-06). *Intraday Volatility Control in Tumultuous Markets.* (saltfinancial.com)"
  - "Carver, R. (2025-11), Is predicting vol better worth the effort and does the VIX help?, qoppac, https://qoppac.blogspot.com/2025/11/is-predicting-vol-better-worth-effort.html"
updated: "2026-12-19"
summary: "利用波动率高度聚集而短期预期收益不随波动同步上升的特征，按目标波动率与近期已实现波动率之比动态缩放风险敞口；能显著削减危机厚尾与最大回撤，但高杠杆假设、融资成本与低波期突袭闪崩会明显压缩实盘夏普增益。"
---

# 波动率管理组合（Volatility Targeting / Managed Portfolios）

> **核心判断**：波动率目标化（Volatility Targeting）是现代多资产 CTA、风险平价与因子组合的底层风险引擎——它通过在高波恐慌期机械降仓、在低波平稳期适度加仓，大幅压平组合净值波动并截断持续性熊市左尾；但学术界（Cederburg et al., 2020）已证实，**原始论文的高额 Alpha 高度依赖无限制杠杆与忽略真实融资成本**，施加 $1.5\times$ 杠杆上限与交易摩擦后，它对美股大盘的核心价值在于**改善尾部风险与净值平滑度**，而非凭空变出暴利。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟢 入门 | 每日监测、带缓冲调仓（或周度/月度调仓） | 股票指数、债券、外汇、商品、加密及各类因子组合 |

## 核心机制与经济逻辑

传统金融模型假设预期风险溢价与方差成正比（$\mathbb{E}[r_t] / \sigma_t^2 = \text{const}$），这意味着高波动时期应获得成倍增加的预期收益。但 Moreira & Muir (2017) 与 Harvey et al. (2018) 在近百年股票、信用债与因子数据中发现了截然相反的实证规律：

- **波动率高度可预测（Volatility Clustering）**：受 GARCH 聚集效应影响，过去 10–20 个交易日的已实现波动率能非常准确地预测下周至下月的波动率（自相关系数常 $> 0.7$）。
- **风险收益权衡在短期内解体**：在危机恐慌期，市场波动率飙升 $2\times\text{–}4\times$，但未来一个月的预期回报并未同比例上升，反而常因去杠杆抛压而为负或接近零——换言之，**高波动期是单位风险回报（夏普比率）最差的时期**。
- **杠杆效应与负收益-波动相关性**：在股票、高收益债等风险资产中，大跌直接推升波动率（Leverage Effect），因此按波动率倒数减仓天然起到了“右侧危机减震器”的作用；但在国债、黄金等避险资产上，波动率飙升常伴随避险大涨，波动率目标化反而可能提前砍掉上涨仓位。

## 精确信号公式与数学定义

1. **Moreira-Muir 方差倒数缩放 vs 实务波动率倒数缩放**：
   - Moreira & Muir (2017) 原始论文按**方差倒数**缩放（等价于固定期望收益假设下的均值-方差最优权重）：$w_t^{\text{MM}} = \frac{c}{\hat{\sigma}_{t-1}^2}$。该形式在低波期杠杆波动过于剧烈。
   - 机构实盘（Harvey et al., 2018）普遍采用**恒定目标波动率缩放**（按标准差倒数缩放），使组合事前年化波动率锚定在常数 $\sigma_{\text{target}}$（例如 $10\%$）：

$$w_t = \min\!\left(\frac{\sigma_{\text{target}}}{\hat{\sigma}_{t-1}},\ w_{\max}\right)$$

2. **快慢融合波动率估计量（防止单一窗口滞后或过敏）**：单一 20 日窗口在刚经历暴跌后退仓偏慢，而单一 5 日窗口换手过高；实务常取短窗与长窗指数加权波动率（EWMA）的较大值或加权平均，并至少滞后 1 个交易日以防前视偏差：

$$\hat{\sigma}_{t-1}^2 = \max\!\left(\hat{\sigma}_{\text{fast},t-1}^2,\ \hat{\sigma}_{\text{slow},t-1}^2\right), \quad \text{其中 } \hat{\sigma}_{\text{ewma},t}^2 = \lambda \hat{\sigma}_{\text{ewma},t-1}^2 + (1 - \lambda) r_t^2$$

常用衰减系数对应半衰期约 10–15 日（快窗）与 40–60 日（慢窗），确保波动飙升时**快速减仓**、波动回落时**审慎加仓**。
   - **实时缩放优先低参数 EWMA**：在**实时波动率目标化缩放**这种一步前瞻用途上，仅需固定衰减系数的 EWMA / 已实现波动率缩放（Harvey et al., 2018 实务基线）无需滚动拟合 GARCH(1,1) 的 $\omega, \alpha, \beta$，从而避开参数估计风险（窗口长度、参数漂移、非平稳），通常与 GARCH(1,1) 持平或略优；长期多步波动率预测场景另当别论，见 [GARCH 与 HAR-RV 波动率预测](../../01-foundations/garch-and-har-rv-volatility.md)。

3. **实际杠杆收益核算（必须计入现金收益与杠杆融资利差）**：设无风险利率 $r_{f,t}$，杠杆融资加点 $s_{\text{borrow}}$（如 $50\text{–}150\text{ bps}$）：

$$r_{p,t} = w_{t-1} r_t + \max(1 - w_{t-1}, 0)\, r_{f,t} - \max(w_{t-1} - 1, 0)\,(r_{f,t} + s_{\text{borrow}}) - c_{\text{tc}} |w_{t-1} - w_{t-2}|$$

## 组合构建、权重与执行规则

| 配置参数 | 股票/多资产机构基准 | 关键调优逻辑 |
|---|---|---|
| 目标年化波动率 $\sigma_{\text{target}}$ | 股票 $10\%\text{–}15\%$；加密 $25\%\text{–}40\%$ | 与底层资产长期中位数波动率对齐，避免长期卡死在杠杆上限 |
| 杠杆硬上限 $w_{\max}$ | $1.5\times$（仅现货账户为 $1.0\times$） | 防止极低波平静期（如 2017 年标普年化波动 $7\%$）过度加杠杆至 $2.5\times$ 踩雷 |
| 调仓死区缓冲（No-Trade Band） | 当 $\lvert w_t^{\text{raw}} - w_{t-1}\rvert < 0.10 \cdot w_{t-1}$（或绝对值 $< 5\%$）时不调仓 | 在几乎不损失夏普的前提下削减 $50\%\text{–}70\%$ 无效日度换手 |
| 执行工具 | 股指期货（ES/NQ/MES）或低费率 ETF | 期货自带隐含近无风险融资成本且保证金效率远优于券商股票融资 |

```python
# 快慢融合 EWMA 波动率目标化 + 杠杆封顶 + 10% 相对调仓缓冲
def vol_target_exposure(rets, prev_w, target_vol=0.12, max_lev=1.5, buffer_rel=0.10, ann=252):
    # 严禁使用当日收益计算当日开盘/盘前权重，调用方应传入截至 t-1 的收益序列
    vol_fast = rets.ewm(halflife=10).std().iloc[-1] * (ann ** 0.5)
    vol_slow = rets.ewm(halflife=40).std().iloc[-1] * (ann ** 0.5)
    est_vol = max(vol_fast, vol_slow, 0.04)  # 设 4% 波动率下限防除零与极端杠杆
    raw_w = min(target_vol / est_vol, max_lev)
    if prev_w > 0 and abs(raw_w - prev_w) / prev_w < buffer_rel:
        return prev_w
    return raw_w
```

## 市场摩擦与数据需求

- **波动率飙升与滑点共振**：波动率管理策略最核心的减仓动作必然发生在市场剧烈下跌、盘口流动性枯竭与点差扩宽的时刻，若按日频收盘无缓冲满额调仓，回测会严重低估危机日的真实冲击成本。
- **融资利差吃掉低波加仓红利**：若使用普通证券账户融资实现 $w_t > 1$（常见融资利率为基准利率 $+ 1.5\%\text{–}3\%$），在低波年份额外杠杆的融资利息会几乎抵消全部超额回报；必须通过期货合约或机构低息 Prime Brokerage 实现超配敞口。
- **数据需求**：含股息再投资的全收益日线（Total Return）、历史无风险利率（SOFR / 3M T-Bill）与真实融资利差，进阶可使用日内 5 分钟已实现波动率或 VIX 隐含波动率缩短突变响应滞后。

## 学术与实证表现边界

Moreira & Muir (2017) 在 1926–2015 年美股大盘及主要因子（动量、盈利、投资等）上测得，按月度已实现方差倒数缩放可将市场组合夏普从约 $0.45$ 提升至 $0.60+$，对动量因子（规避动量崩盘）改善尤为惊人。Man Institute 的 Harvey et al. (2018) 进一步在 1926–2017 年跨资产样本中确认：波动率目标化在**股票与信用债等风险资产**上显著提高夏普并降低最大回撤与负偏度，但在**政府债券、外汇与商品**上几乎不提升夏普比率（仅起到稳定波动与削减极端左尾的作用）；其续作 *The Best of Strategies for the Worst of Times*（Harvey et al., 2019）将波动率目标化置于完整的危机对冲工具箱（看跌期权、信用做空、长期国债、动态趋势跟踪）中横向对比，结论是：单纯波动率缩放成本极低且无持续期权权利金失血，但对**持续性熊市**最有效，对突袭式闪崩仍需搭配动态趋势或尾部保护。Cederburg et al. (2020) 的严肃反驳指出，计入实时参数估计、$1.5\times$ 杠杆上限与交易成本后，波动率管理在大量样本外股票因子上相对**同波动率的静态混合基准**并无显著增益（若改用未缩放的 100% 指数作对照，会把静态降杠杆误记成动态择时的功劳），其真正稳健的优势是**显著压缩极端左尾与避免复利深度回撤**。

**同波动率静态混合基准**：风险匹配的反事实权重取

$$w_{\text{static}} = \min\!\left(\frac{\sigma_{\text{target}}}{\hat{\sigma}_{\text{index}}},\ w_{\max}\right)$$

其中 $\hat{\sigma}_{\text{index}}$ 为全样本一次性估计（口径与 $\hat{\sigma}_{t-1}$ 对齐、不随 $t$ 更新），$1 - w_{\text{static}}$ 的余量在 $w_{\text{static}} \le 1$ 时赚取 $r_f$、在 $w_{\text{static}} > 1$ 时按 $r_f + s_{\text{borrow}}$ 融资，与上文杠杆收益公式的符号约定一致（若触及上限 $w_{\max}$，静态基线与动态策略的已实现波动率将不再严格相等）。取 $\sigma_{\text{target}} = 10\%$、$\hat{\sigma}_{\text{index}} = 20\%$ 得 $w_{\text{static}} = 0.5$：当 $0 < w_{\text{static}} \le 1$（或 $w_{\text{static}} > 1$ 且 $s_{\text{borrow}} = 0$）、并按超额收益 $r_t - r_{f,t}$ 口径计算夏普时，$r_{\text{static},t} - r_{f,t} = w_{\text{static}}\,(r_t - r_{f,t})$，静态组合的夏普比率与指数完全相同；若改用“总收益减平均无风险利率”的口径，则还须 $r_{f,t}$ 在持有期内近似为常数，否则现金腿自身的方差不随 $w_{\text{static}}$ 缩放，夏普不再不变。超额收益与单期波动率随 $w_{\text{static}}$ 线性缩放；最大回撤只在单期或不复利口径下严格线性，复利口径下为 $DD(w_{\text{static}}) \ge w_{\text{static}} \cdot DD(1)$ 的一阶近似（例如连续两期各跌 $10\%$，$w_{\text{static}} = 0.5$ 时回撤 $9.75\%$ 而非 $9.5\%$）。于是拿波动率目标化的**最大回撤 / 尾部损失**直接对标未缩放的 100% 指数，会把**静态降杠杆**记成**动态择时**的功劳；必须拆成“VT − 同波动率静态混合”（纯动态择时增量）与“同波动率静态混合 − 100% 指数”（纯静态降杠杆效应）两段分别报告。

## 波动率预测输入基准：更准的波动率预测值多少（practitioner）

Carver 在 100 个流动性期货、4 条信号（40% Carry，EWMAC16/32/64 各 20%）上测试不同波动率预测输入的组合 SR（作者自述模拟，非实盘、非同行评审）：

| 波动率输入 | 组合 SR（作者自述） |
| :--- | :--- |
| 无限窗口历史波动率 | 0.76 |
| 25 日 SMA | 1.03 |
| 36 日 EWM span（同等半衰期） | 1.06 |
| 完美先见（不可实现） | 1.24 |

- 对 1 个月后波动率，最优简单回看窗约 25 个交易日，报告 $R^2>0.30$；预测 365 日后波动率时最优窗口约 40–100 日。
- 把 VIX 加入未来波动率回归：历史波动率系数约 0.71、VIX 系数约 0.14——VIX 更多是在跟随已发生的波动率尖峰，而不是独立预测未来波动；波动率风险溢价 2008 年后变大、近年收窄。
- 含义不是“完美先见可达”，而是 EWM/SMA 这类低参数估计已能拿到大部分可预测性；该表是作者自述的单因子模拟，不含组合层收缩与交易成本，不能直接当作实盘业绩预期。

## 失效方式与反面证据

1. **低波平静期的突袭式黑天鹅闪崩（1987 年黑色星期一、2018 年 2 月、2020 年 2 月下旬）**：崩盘前夜市场往往极度平静，波动率目标模型已将敞口推升至 $w_{\max}$（如 $1.5\times$）；突发单日 $-8\%$ 至 $-20\%$ 闪崩时，模型以最大杠杆硬接第一波重锤，随后才因波动率飙升被迫在低位砍仓。
2. **高波见底后的 V 型暴力反弹踏空（2020 年 4 月、2009 年 4 月）**：市场刚经历极端崩盘后，20 日滚动波动率仍停留在 $50\%\text{–}80\%$ 的历史高位，策略被迫将股票仓位压死在 $15\%\text{–}25\%$；若央行紧急救市触发迅速 V 型反弹，组合严重踏空修复行情，拉长回撤修复周期。
3. **系统性踩踏与顺周期放大效应**：随着数千亿美元养老金、风险平价基金与险资变额年金采用同质化波动率目标规则，市场单日下跌推高已实现波动率后，会触发机械式集中抛售进一步砸盘，形成内生负反馈并抬高实际平仓滑点。
4. **2025 年 4 月关税冲击与 V 型反弹反例（对称波动率踏空）**：Salt Financial (2025-06，策略指数/回测研究，不视为全行业真实成交统计) 记录 2025-04-02 关税抛售时 SPY 22 日历史波动率（HV）为 `20.3%`，随后 2025-04-09 宣布 90 天暂停关税后单日暴涨 **`+10.5%`**；因对称波动率不区分涨跌方向，巨量上涨同样把 HV 推升至 `30%–50%` 区间，迫使波动率控制策略维持低杠杆并大幅跑输反弹基准（跨族群联动机制见 [跨族群规则化资金流同步耦合](../../04-execution-microstructure/systematic-cohorts-coupled-flows-and-deleveraging.md)）。

## 原始研究与文献

- Moreira, A. & Muir, T. (2017). *Volatility-Managed Portfolios.* Journal of Finance, 72(4), 1611-1644.
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. & van Hemert, O. (2018). *The Impact of Volatility Targeting.* Journal of Portfolio Management, 45(1), 14-33.
- Harvey, C. R., Hoyle, E., Rattray, S., Sargaison, M., Taylor, D. & van Hemert, O. (2019). *The Best of Strategies for the Worst of Times: Can Portfolios Be Crisis Proofed?* SSRN 3383173.
- Cederburg, S., O'Doherty, M. S., Wang, F. & Yan, X. S. (2020). *On the Performance of Volatility-Managed Portfolios.* Journal of Financial Economics, 138(1), 95-117.
- Salt Financial (2025-06). *Intraday Volatility Control in Tumultuous Markets.* (saltfinancial.com).

## 关联卡片

[趋势跟踪的凸性引擎](trend-following-convexity-variance-and-signal-saturation.md) · [CTA 流派分岔](cta-schools-pure-trend-vs-diversified-and-alternative-markets.md) · [时间序列动量（趋势跟踪）](time-series-momentum.md) · [风险平价](risk-parity.md) · [波动率拖累与杠杆衰减](../../05-risk-portfolio/volatility-drag-and-leverage-decay.md) · [GARCH 与 HAR-RV 波动率预测](../../01-foundations/garch-and-har-rv-volatility.md) · [12 个回测陷阱](../../03-backtesting-validation/twelve-backtest-pitfalls.md) · [组合保险的 Gap Risk 与 Cash-Lock：CPPI、OBPI 与 TIPP 的路径依赖和跳空阈值](../../05-risk-portfolio/cppi-obpi-portfolio-insurance-gap-risk-and-cash-lock.md) · [量化核心术语表](../../01-foundations/glossary.md) · [跨族群规则化资金流同步耦合](../../04-execution-microstructure/systematic-cohorts-coupled-flows-and-deleveraging.md) · [固定权重机构月末/季末再平衡流](fixed-weight-rebalancing-tdf-and-pension-flows.md)

- [True Backtesting 与组合估计：对称、只写、输入收缩、池化与成本](../../03-backtesting-validation/true-backtesting-and-portfolio-estimation.md)
- [概率凯利、定期提款与偏度/左尾风险定价](../../05-risk-portfolio/probabilistic-kelly-withdrawals-and-skew-pricing.md)
