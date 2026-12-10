---
id: strat-betting-against-beta
title: "押注低贝塔（BAB）"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, betting, against, beta, bab, leverage, capm, funding-liquidity]
evidence: peer-reviewed
sources:
  - "Frazzini, A. & Pedersen, L. H. (2014). *Betting Against Beta.* Journal of Financial Economics, 111(1)."
  - "Novy-Marx, R. & Velikov, M. (2022). *Betting Against Betting Against Beta.* Journal of Financial Economics, 143(1)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "通过杠杆放大低贝塔多头并缩减高贝塔空头构建零贝塔组合，收割市场杠杆约束导致的证券市场线平坦化溢价，但实盘高度依赖估值估计、融券成本与融资流动性。"
---

# 押注低贝塔（BAB）

> **核心判断**：BAB 的理论内核极其优雅——它是“替受杠杆约束的投资者加杠杆”的流动性供给策略；但在实盘复制中，原论文的秩加权（Rank-Weighting）严重偏向微盘股，且多头杠杆融资与空头融券成本叠加融资流动性收缩时的强制去杠杆风险，导致可投资大盘 BAB 的真实费后夏普远低于学术回测。

| 难度 | 持有周期 | 市场 | 典型换手与容量 |
|---|---|---|---|
| 🔴 高级（需杠杆融资、融券与 Beta 估计） | 月度再平衡 | 股票（亦可跨资产延展至国债、信用债、期货） | 中等换手（单边年化 50%–100%）、受杠杆与微盘约束 |

## 核心机制与经济逻辑

在标准 CAPM 中，投资者可通过无风险利率借贷放大低贝塔资产以到达有效前沿；但现实中养老金、共同基金与散户普遍面临杠杆上限或借贷利差约束。

- **证券市场线（SML）平坦化机制**：Frazzini & Pedersen（2014）证明，当大量投资者无法加杠杆却想提高组合风险回报时，只能超配高 $\beta$ 资产作为“内置杠杆”，从而抬高高 $\beta$ 资产价格、压低其预期回报；对应地，低 $\beta$ 资产被冷落而产生显著正 CAPM Alpha，使实际证券市场线斜率远平于理论值。
- **杠杆套利与融资流动性风险溢价**：能够以接近无风险利率融资的机构可做多加杠杆的低 $\beta$ 组合、做空缩杠杆的高 $\beta$ 组合，构建零市场贝塔自融资组合。该组合本质上在做空“融资流动性风险”（Funding Liquidity Risk）——市场流动性宽裕时平稳收割溢价，融资利差（如 TED 利差 / SOFR-OIS）飙升时集中承压。

## 精确财务定义与公式

Frazzini & Pedersen（2014）为消除异步交易噪声与估计误差，采用**分离波动率与相关性窗口 + 3 日重叠收益 + Vasicek 贝叶斯收缩**估计个股事前 $\beta$：

$$\hat{\beta}_i^{\text{TS}} = \hat{\rho}_{i,m}^{(5\text{Y}, 3\text{d})} \cdot \frac{\hat{\sigma}_i^{(1\text{Y}, 1\text{d})}}{\hat{\sigma}_m^{(1\text{Y}, 1\text{d})}}, \qquad \hat{\beta}_i = w \cdot \hat{\beta}_i^{\text{TS}} + (1 - w) \cdot \beta^{\text{XS}}$$

其中波动率 $\hat{\sigma}$ 用过去 1 年日度对数收益计算，相关系数 $\hat{\rho}_{i,m}$ 用过去 5 年 3 日滚动对数收益计算（要求至少 750 个交易日）；横截面先验 $\beta^{\text{XS}} = 1$，收缩权重取 $w = 0.6$（亦可按估计方差动态设定 Vasicek 权重）。

令 $z_i = \operatorname{rank}(\hat{\beta}_i)$ 为横截面贝塔排名，$\bar{z}$ 为均值，高/低贝塔权重向量 $\mathbf{w}_H, \mathbf{w}_L$ 按距中位数排名距离线性赋权并归一化，BAB 零贝塔组合超额收益定义为：

$$w_{H,i} = k\,(z_i - \bar{z})^+, \quad w_{L,i} = k\,(\bar{z} - z_i)^+, \qquad k = \frac{2}{\sum_i |z_i - \bar{z}|}$$

$$r_{t+1}^{\text{BAB}} = \frac{1}{\beta_t^L}\bigl(r_{t+1}^L - r_f\bigr) - \frac{1}{\beta_t^H}\bigl(r_{t+1}^H - r_f\bigr)$$

典型实盘中 $\beta_t^L \approx 0.6\text{–}0.7$（多头名义杠杆 $1.4\times\text{–}1.7\times$），$\beta_t^H \approx 1.4\text{–}1.6$（空头名义杠杆 $0.6\times\text{–}0.7\times$），从而保证事前组合净市场贝塔 $\beta_t^{\text{BAB}} = 0$，但净多头名义敞口显著大于零（典型净多头约 $+70\%\text{–}+100\%$）。

| 构造维度 | Frazzini–Pedersen (2014) 原版 | 机构可投资修正版（Value-Weighted / Beta-Neutral） |
|---|---|---|
| **权重方案** | 秩加权（近似等权，微盘股权重极高） | 市值加权或 $\sqrt{ME}$ 加权 + 剔除微盘股（NYSE 后 20%） |
| **Beta 缩减与匹配** | 固定 $w=0.6$，全市场单排序 | 行业内去极值 + 动态滚动协方差，控制事前与事后 $\beta$ 漂移 |
| **净资金占用与融资** | 假设无风险利率 $r_f$ 无摩擦加杠杆 | 显式计入 Prime Broker 融资利差（SOFR + 40–80 bps）与空头借券费 |
| **实证 Alpha（Novy-Marx & Velikov, 2022）** | 美股月均约 $0.70\%$（$t > 5$） | 剔除微盘并市值加权后，CAPM Alpha 衰减逾半，FF5 调整后显著性大幅下降 |

## PIT 滞后处理、中性化与组合构造

1. **严格 PIT 滚动估计与停牌处理**：
   - 5 年相关性窗口与 1 年波动率窗口必须严格使用截至调仓前一日 $t-1$ 的 PIT 复权收益序列，绝不跨过调仓日采样；对上市不足 3 年或频繁停牌标的设置最小有效观测数门槛（如波动率至少 120 日、相关性至少 500 日），避免非同步交易造成伪低贝塔（Dimson 偏差）。
2. **微盘剔除与市值加权修正**：
   - Novy-Marx & Velikov（2022）发现，原版 BAB 秩加权将海量权重压在市值后 1% 的微盘股上，低流动性导致的滞后价格反应使微盘股呈现虚假的低 $\beta$；机构实现必须先剔除微盘与低流动性标的（ADV 后 20%），并使用市值加权或流动性上限约束。
3. **行业中性与事后 Beta 漂移校准**：
   - 裸 BAB 同样会系统性做多公用事业/必需消费、做空科技/半导体/生物医药。建议在 GICS 行业内部做 Beta 排序，并定期检验**事后实现贝塔（Ex-Post Realized Beta）**——由于高/低 Beta 组在市场暴跌期相关性趋向 1，事前零贝塔组合在危机中往往暴露为正贝塔，需辅以指数期货动态对冲。
4. **净多头融资与保证金管理**：
   - 因 $1/\beta_t^L > 1/\beta_t^H$，BAB 是净多头杠杆策略而非美元中性策略；必须在主经纪商（PB）账户保留充足现金缓冲，防止高波动期保证金率上调触发被动强平。

## 衰减、拥挤度与交易摩擦现实

- **非等权市值修正后的大幅衰减**：Novy-Marx & Velikov（2022）系统复现表明，一旦采用标准 Fama–French 市值加权与 NYSE 断点替代秩加权，且控制盈利（RMW）和投资（CMA）因子，美股股票 BAB 的独立超额收益衰减 60% 以上。
- **双边融资与借券利差侵蚀**：多头端加 $1.5\times$ 杠杆须支付融资利差，空头端做空高 Beta 投机股承受高额 Special 融券费；在 2022–2024 年高基准利率环境下，净多头融资成本飙升直接吞噬了 BAB 的大片毛利。
- **跨资产分散的补救路径**：相比单一股票市场，将 BAB 逻辑拓展至国债久期（加杠杆买短债、做空长债）、信用债与跨国股指期货，不仅可用衍生品低成本获取杠杆，也能大幅规避股票微盘与融券摩擦。

## 失效方式与反面证据

1. **原版秩加权的微盘股幻觉（Novy-Marx & Velikov, 2022）**：原论文的惊人夏普比率主要源于非同步交易导致的微盘股低估 $\beta$ 以及极端等权放大；一旦按实际可交易容量市值加权并扣除单边成本，大部分股票 BAB Alpha 消失。
2. **融资流动性枯竭时的去杠杆踩踏**：Frazzini & Pedersen（2014）自身模型即揭示，当 TED 利差或信贷利差飙升（如 2008 年金融危机、2020 年 3 月美元流动性冲击）时，杠杆投资者被迫同时抛售低 $\beta$ 多头、回补高 $\beta$ 空头，触发 BAB 剧烈回撤。
3. **Beta 估计噪声与事后贝塔失真**：个股贝塔具有高度时变性；当企业发生并购、杠杆激增或行业危机时，历史 5 年相关性窗口反应迟钝，导致策略在崩盘瞬间持有正净 Beta 而非承诺的零 Beta。
4. **通胀/加息周期下的防御股重估**：与[低波动异象](low-volatility.md)类似，未做行业中性的 BAB 在长端利率快速上行阶段会因多头端集中于高久期防御板块、空头端集中于高弹性顺周期/科技龙头而两头挨打。

## 原始研究与文献

- Frazzini, A. & Pedersen, L. H. (2014). *Betting Against Beta.* Journal of Financial Economics, 111(1), 1–25.
- Novy-Marx, R. & Velikov, M. (2022). *Betting Against Betting Against Beta.* Journal of Financial Economics, 143(1), 80–106.
- Asness, C., Frazzini, A., Gormsen, N. J. & Pedersen, L. H. (2020). *Betting Against Correlation: Testing Theories of the Low-Risk Effect.* Journal of Financial Economics, 135(3), 629–652.

## 关联卡片

[低波动异象](low-volatility.md) · [质量 / 毛利率](quality-profitability.md) · [波动率拖累与杠杆衰减](../../05-risk-portfolio/volatility-drag-and-leverage-decay.md) · [期货与保证金仓位管理](../../05-risk-portfolio/futures-and-margin-sizing.md) · [市场冲击：Kyle、Amihud 与平方根法则](../../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md) · [PIT 数据与公司行动](../../03-backtesting-validation/point-in-time-and-corporate-actions.md)
