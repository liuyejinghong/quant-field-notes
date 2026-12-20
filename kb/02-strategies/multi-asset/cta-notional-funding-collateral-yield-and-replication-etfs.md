---
id: strat-cta-notional-funding-collateral-yield-and-replication-etfs
title: "CTA 资金与产品机制：Notional Funding、Collateral Yield 与复制 ETF"
domain: 02-strategies
subdomain: multi-asset
kind: concept
markets: [futures, multi-asset]
tags: [cta, notional-funding, collateral-yield, replication-etf, dbmf, kmlm, nfa-rule-2-34]
evidence: practitioner
sources:
  - "NFA Interpretive Notice 9054, NFA Compliance Rule 2-34: Performance Reporting and Disclosures, https://www.nfa.futures.org/rulebook/rules.aspx?RuleID=9054&Section=9"
  - "CFTC, 17 CFR 4.35(a)(7) Partial Exemption from Rule 4.35(a)(1) (Final Rule, 68 FR 42964, 2003-07-21), https://www.govinfo.gov/content/pkg/FR-2003-07-21/html/03-18413.htm"
  - "CFTC, 17 CFR 4.35 (current eCFR), https://www.ecfr.gov/current/title-17/chapter-I/part-4/subpart-C/section-4.35"
  - "Bhardwaj, G., Gorton, G. B. & Rouwenhorst, K. G. (2014). Fooling Some of the People All of the Time: The Inefficient Performance and Persistence of Commodity Trading Advisors. Review of Financial Studies, 27(11), 3099-3132 (NBER WP 14424)."
  - "iM Global Partner, iMGP DBi Managed Futures Strategy ETF (DBMF) official fund page, https://www.imgp.com/us/dbmf"
  - "KraneShares, KMLM: KraneShares Mount Lucas Managed Futures Index Strategy ETF (official product page & FAQ), https://kraneshares.com/etf/kmlm"
updated: 2026-12-20
summary: "名义资金放大收益、回撤与按名义规模计提的费用，抵押品利息在高利率期会制造零 alpha 正收益幻觉；复制 ETF 的回归型与规则型路线各有滞后与模型风险。"
---

# CTA 资金与产品机制：Notional Funding、Collateral Yield 与复制 ETF

> **核心判断**：CTA 产品层有两个容易被账面数字掩盖的机制：**Notional Funding** 让少量实缴现金控制更大名义交易规模，收益、回撤与按名义规模计提的费用同步放大；**Collateral Yield** 则让未占用现金在高利率期贡献正的总收益，即使期货策略本身的超额 alpha 为零。比较 CTA 与复制 ETF 时，必须统一到“相对现金/T-bill 的超额收益”口径，并看清复制路线是回归驱动还是规则驱动。

| 难度 | 研究用途 | 适用对象 |
|---|---|---|
| 🟡 进阶 | 产品业绩口径、杠杆与费率拆解、复制工具选型 | CTA 研究、配置与产品设计 |

## 1. Notional Funding：名义账户规模与实缴现金

CTA 常使用 **名义账户规模（nominal account size / Trading Level，$V_{\text{nom}}$）** 与实际存入的 **实缴现金 $E_{\text{cash}}$** 分离的账户结构：

$$k = \frac{V_{\text{nom}}}{E_{\text{cash}}}$$

$k$ 是名义资金倍数（也称 notional funding 倍数）：部分出资时 $k \ge 1$，超额出资时 $k < 1$；$k=1$ 为完全实缴，$k=4$ 表示用 25% 的实缴现金支撑 4 倍名义交易规模。这里 $V_{\text{nom}}$ 是“名义账户规模（定仓基数）”，不等于期货名义市值敞口（Notional Exposure，后者还须再乘 CTA 自身杠杆），两者口径见 [期货与永续合约保证金仓位计算](../../05-risk-portfolio/futures-and-margin-sizing.md)。

监管分工与披露硬约束：

- **CFTC 侧（仅核心原则）**：`17 CFR 4.35(a)(7)`（2003-07-21 最终规则 `68 FR 42964`）规定，部分出资账户业绩以平衡方式呈现且不违反反欺诈条款即视为合规；通用条款 `4.35(a)(6)(i)(F)` 仍以期初 NAV 为收益率分母。
- **NFA Compliance Rule 2-34 与 Interpretive Notice 9054**：按 **nominal account size** 计算收益率（ROR）；首笔交易前须书面确认名义账户规模（未确认则以 actual funds 计，actual funds 含符合条件的 committed funds），**不得对未实缴资金推算（impute）利息**；须向非 QEP 的部分出资客户披露部分出资对 ROR、回撤百分比与费率的影响及换算公式。
- **官方换算公式**：$\left(V_{\text{nom}} / E_{\text{cash}}\right) \times n = a$，即名义口径下的百分比 $n$ 换算为实缴现金口径的百分比 $a$；NFA 明确该公式同样适用于**管理费、佣金等占名义规模的百分比项**，以及回撤百分比。
- 这些规则要求区分 $V_{\text{nom}}$ 与 $E_{\text{cash}}$，并披露费用按名义规模计提导致的实缴现金有效费率放大与追保杠杆风险。

**教学示意算例**：设名义账户规模 $V_{\text{nom}}$ 为 \$1M，实缴现金 $E_{\text{cash}}$ 为 \$250K，则 $k = 4$。

- 名义口径 10% 的回撤对应实缴现金 $4 \times 10\% = 40\%$；
- 按名义规模 1%/年计提的管理费对应实缴现金有效费率 $4 \times 1\% = 4\%$；
- 若实缴现金仅 250K，名义 10% 亏损即 100K，等于亏掉 40% 现金，且可能触发追加保证金。

这说明名义资金不是免费杠杆：它把盈亏与费用一并按 $k$ 倍映射到实缴现金上。

## 2. Collateral Yield：抵押品现金收益拆解

设名义口径保证金占用比例为 $m_{\text{nom}} \in (0,1)$，实缴现金口径占用比例为 $m_{\text{cash}} = k \cdot m_{\text{nom}}$，可行域约束为 $k \cdot m_{\text{nom}} < 1$（$k$ 越高，未占用现金越少，抵押品利息越薄；$k \ge 1$ 为部分出资时 $m_{\text{cash}} \ge m_{\text{nom}}$，超额出资时 $k < 1$ 则相反）。以下先取完全实缴 $k=1$（即 $m=m_{\text{cash}}=m_{\text{nom}}$）的基准归一化口径：

$$R_{\text{total}} = R_{\text{futures\_excess}} + (1-m)r_f - f$$

其中未占用现金 $(1-m)$ 投资短期国债获得收益率 $r_f$。$(1-m)r_f$ 模型假设保证金部分零利息，因此 $-m r_f$ 是抵押品拖累的**上界**；实务中 FCM 账户可用国债充抵保证金或对全额计息，若全额计息则零 alpha 费前超额收益为 $0$。$f$ 为费用与成本拖累，$R_{\text{futures\_excess}}$ 是期货策略相对无风险利率的超额收益。评价真实 alpha 时不能看 $R_{\text{total}}$ 的绝对水平，而应看相对 T-bill 的超额收益与超额夏普：

$$\text{Excess Sharpe} = \frac{\mathbb{E}[R_{\text{total}} - r_f]}{\sigma_{\text{total}}} = \frac{\mathbb{E}[R_{\text{futures\_excess}} - m r_f - f]}{\sigma_{\text{total}}}$$

因为 $R_{\text{total}} - r_f = R_{\text{futures\_excess}} + (1-m)r_f - f - r_f = R_{\text{futures\_excess}} - m r_f - f$。当期货超额收益为零且 $f=0$ 时，组合仍有正的总收益 $(1-m)r_f$，但相对 T-bill 实际少了保证金部分放弃的利息 $m r_f$。

**零 alpha 幻觉示意**（以下 $m,r_f,\sigma$ 均为明确标注的示意假设，不是已核实历史序列）：设 $m=15\%$、$r_f=4\%$、$R_{\text{futures\_excess}}=0$、$f=0$，则 $R_{\text{total}} = 0.85 \times 4\% = 3.4\%$，账面为正；但超额收益 $= 3.4\% - 4\% = -0.6\%$，若 $\sigma_{\text{total}}=8\%$，超额夏普为 $-0.6\% / 8\% = -0.075$。高利率期把账面总收益当成策略 alpha，正是“零 alpha 也正收益”的遮羞布幻觉。

**综合算例（Notional Funding + Collateral Yield）**：设 $V_{\text{nom}}$ 为 \$1M、$E_{\text{cash}}$ 为 \$250K、$k=4$；$r_f=4\%$，名义口径期货超额收益 $R_{\text{futures\_excess,nom}}=2.5\%$，名义管理费 $f_{\text{nom}}=1\%$。

**口径 A（沿用实缴现金口径 $m_{\text{cash}}=15\%$）**：由 $m_{\text{cash}} = k \cdot m_{\text{nom}}$，$k=4$ 时隐含极低的 $m_{\text{nom}}=3.75\%$；未占用现金比例 $(1-m_{\text{cash}})=85\%$ 投短期国债。则实缴现金口径：

$$R_{\text{total,cash}} = k R_{\text{futures\_excess,nom}} + (1-m_{\text{cash}})r_f - k f_{\text{nom}} = 4(2.5\%) + 0.85(4\%) - 4(1\%) = 9.4\%$$

拆成美元金额：期货超额收益为 $4 \times 2.5\% \times 250{,}000 = 25{,}000$ 美元，未占用现金国债利息为 $0.85 \times 4\% \times 250{,}000 = 8{,}500$ 美元，名义管理费为 $4 \times 1\% \times 250{,}000 = 10{,}000$ 美元，净收益 \$23,500，即 250K 现金的 9.4%。相对现金 T-bill 基准（10,000 美元，即 4%），超额收益为 5.4%；若名义波动率为 5%，实缴现金波动率约为 $k \times 5\% = 20\%$，超额夏普约 $5.4\% / 20\% = 0.27$。名义等价总收益为 $9.4\% / 4 = 2.35\%$。

**口径 B（对照：名义口径 $m_{\text{nom}}=15\%$）**：由 $k m_{\text{nom}} = 4 \times 15\% = 60\% < 1$，保证金占用 \$150,000（占实缴现金 60%），未占用现金仅 \$100,000；利息降为 $4\% \times 100{,}000 = 4{,}000$ 美元。总现金收益为 $10\% + 1.6\% - 4\% = 7.6\%$（即 \$19,000），相对 T-bill 基准 4% 的超额收益仅为 $3.6\%$（而非口径 A 的 $5.4\%$）。

## 3. CTA 复制 ETF：两条技术路线

| 路线 | 代表产品 | 复制机制 | 优势 | 主要风险 |
| :--- | :--- | :--- | :--- | :--- |
| **Return-Based Replication（回归型）** | iMGP DBi Managed Futures Strategy ETF（DBMF） | 采用系统性复制模型（systematic replication model）分析基准日收益以估计领先管理期货基金敞口，通过流动性期货**每周再平衡**；覆盖商品、利率、外汇、股票 | 直接拟合领先管理期货基金的收益暴露，覆盖四类资产 | 估计窗口滞后于管理人真实调仓；周频再平衡在急反转时产生追踪误差；不是承诺跟踪某一指数 |
| **Bottom-Up Rules-Based（规则型）** | KraneShares Mount Lucas Managed Futures Index Strategy ETF（KMLM） | 跟踪 KFA MLM Index，覆盖 **22 个**流动性期货合约（11 商品 / 6 外汇 / 5 全球债券，**不含股指期货**），三篮子按历史波动率加权、篮内等美元权；官方费率 `0.90%` | 规则驱动、无需估计领先基金持仓，透明可复现 | 单一规则与品种池可能偏离行业平均；产品池与行业实际交易结构不同时会体现相对收益差 |

**DBMF 官方页列示**：采用系统性复制模型分析基准日收益以估计领先管理期货基金敞口，通过流动性期货复制并每周再平衡（rebalancing every week），覆盖商品、利率、外汇、股票；页面列示费率 **85 bps**，页面快照 AUM 为 \$5.73bn（2026-10-12），2022 日历年回报 +23.07%。该单年回报与页面快照不能外推为长期复制能力或对某指数的承诺跟踪。

**KMLM 边界**：它按固定规则跟踪 KFA MLM Index，覆盖 22 个期货合约（11 商品 / 6 外汇 / 5 全球债券，不含股指期货），三篮子按历史波动率加权、篮内等美元权，官方费率 `0.90%`；作为规则驱动产品，它无需估计领先基金持仓，但单一规则与品种池承担**模型风险**——当行业 CTA 大量交易股指期货或动态调整品种池时，KMLM 的产品池偏离会直接体现为相对收益差。

```mermaid
flowchart LR
    A["管理期货 CTA 实盘敞口"] --> B{"复制路线选择"}
    B -->|"Return-Based"| C["用基准日收益估计领先基金敞口"]
    C --> D["流动性期货复制：商品/利率/外汇/股指"]
    D --> E["每周再平衡"]
    E --> F["风险：估计窗口滞后 + 急反转周频追踪误差"]
    B -->|"Bottom-Up Rules-Based"| G["固定规则：KFA MLM Index"]
    G --> H["22 个期货：11 商品 / 6 外汇 / 5 全球债券，无股指期货"]
    H --> I["无需估计领先基金持仓，但承担单一规则与品种池偏离的模型风险"]
```

## 4. 失效方式、风险与边界

- **名义资金放大回撤与追保**：$k>1$ 时，名义 10% 回撤在 $k=4$ 下是实缴现金 40% 亏损；极端跳空与涨跌停可能让实际亏损超过名义回撤测算，并触发追加保证金或强制减仓。
- **未实缴名义资金不得推算利息**：NFA Rule 2-34 只允许计入实际资金所赚利息，禁止对未实缴名义资金 impute 利息；把名义资金解释为“全部都在赚 T-bill”会违反披露口径并高估收益。
- **费用按名义规模放大的隐性成本**：管理费/佣金按名义规模计提时，实缴现金有效费率为 $k f_{\text{nom}}$；长期复利下高 $k$ 产品的净收益被显著侵蚀。
- **高利率期的 Collateral Yield 幻觉**：零期货 alpha 下，$(1-m)r_f$ 仍可让账面总收益为正；正确口径必须减去 $r_f$ 并计算超额夏普，否则会把现金利息误当策略能力。且 $-m r_f$ 是保证金零息假设下的拖累上界，全额计息时零 alpha 费前超额收益为 0。
- **复制 ETF 的追踪误差**：回归型路线依赖基准日收益窗口估计管理人敞口，在管理人快速调仓或市场急反转时滞后；规则型路线无需估计持仓但承担单规则、品种池与行业平均的偏离风险。
- **基金页数据的外推边界**：基金官网列示的费率、AUM 与单年回报只属于特定日期快照；不可把 DBMF 的 2022 回报用于证明长期超额。
- **费用与数据库偏差的宏观边界**：学术样本显示费用可吞掉大部分 CTA 超额收益（见 [CTA 行业图谱与数据库偏差](cta-industry-landscape-benchmarks-cot-and-database-biases.md)），低费率复制工具并不自动等于正 alpha。

## 关联卡片

- [CTA 机构图谱、权威基准指数与 COT 拥挤度](cta-industry-landscape-benchmarks-cot-and-database-biases.md)
- [管理期货 CTA 基金层架构](managed-futures-cta-architecture.md)
- [CTA 流派分岔：纯价格趋势 vs 多策略另类市场](cta-schools-pure-trend-vs-diversified-and-alternative-markets.md)
- [短周期 CTA、STTI 与反趋势策略谱系](short-term-cta-stti-and-counter-trend.md)
- [海龟交易法则：唐奇安通道突破与 ATR 风险单位](turtle-donchian-breakout.md)
- [时间序列动量（TSMOM / 跨资产趋势跟踪）](time-series-momentum.md)
- [CFTC COT 持仓报告与拥挤度指标](../../09-indicators-factors/cot-and-sentiment-positioning.md)
- [期货与永续合约保证金仓位计算：名义杠杆、维持保证金缓冲与跨币种联合保证金](../../05-risk-portfolio/futures-and-margin-sizing.md)
- [CTA 拥挤调仓足迹、换月冲击与执行跨度](../../04-execution-microstructure/cta-crowding-rebalancing-footprint-and-roll-congestion.md)
- [PySystemTrade 架构评析](../../06-research-systems/pysystemtrade-architecture.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。文中算例参数均为教学示意，不代表任何真实产品历史业绩。
