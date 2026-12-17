---
id: case-commodity-delivery-extremes-wti-negative-2020-and-lme-nickel-2022
title: "案例尸检：大宗商品交割与逼空双极值（2020 WTI 负油价与 2022 LME 镍逼空撤单）"
domain: 07-postmortems-cases
subdomain: delivery-and-venue-risk
kind: case-study
markets: [commodities, futures]
tags: [postmortem, negative-prices, bachelier, lme-nickel, short-squeeze, trade-cancellation, clearing-margin, venue-risk]
evidence: empirical
sources:
  - "CFTC Interim Staff Report (2020-11-23), Trading in NYMEX WTI Crude Oil Futures Leading Up To, On, and Around April 20, 2020"
  - "CME Clearing Advisories 20-152 (2020-04-08), 20-160 (2020-04-15), 20-171 (2020-04-21)"
  - "Bachelier, L. (1900), Théorie de la spéculation, Annales Scientifiques de l'École Normale Supérieure 17, 21–86"
  - "原中国银保监会 2020-12-05 行政处罚通报（原油宝产品与风控违法违规）"
  - "LME Nickel Contract Specifications (Class I refined nickel >= 99.80% purity deliverable standard)"
  - "UK High Court [2023] EWHC 2969 (Admin), R (Elliott Associates) v London Metal Exchange; OFR Working Paper OFRwp-24-09"
  - "UK FCA Final Notice to the London Metal Exchange (2025-03-19)"
  - "lballabio/QuantLib (Modified BSD 3-Clause): ql/pricingengines/blackformula.hpp (L325–L418)"
updated: 2026-12-13
summary: "两次极值分别击穿两个假设：原油证明价格可以为负、对数正态定价会整体崩溃；LME 镍证明交易所可以追溯撤单，使跨场所套利的对冲腿变成裸敞口。"
---

# 案例尸检：大宗商品交割与逼空双极值（2020 WTI 负油价与 2022 LME 镍逼空撤单）

> **核心判断**：这两个事件不是“商品价格波动大”的极端样本，而是**两份被暴力证伪的建模假设**。2020-04-20 的 WTI 证明：当交割端（库欣储罐）触到物理极限时，商品的现货价格可以合法地变成负数，而任何以 $\ln(S/K)$ 为自变量的定价模型会在这一刻同时失去价格与隐含波动率——CME 因此在 2020-04-22 把能源期权估值切换到 Bachelier 正态模型。2022-03-08 的 LME 镍证明：交易所对已成交交易的追溯撤销权是**真实存在且司法确认的**，它让“跨场所对冲”从价差风险变成单腿裸敞口风险——对冲腿还在，被对冲的那条腿已被退回原价。

> **案例元信息**：事件窗口 `2020-04-20（NYMEX CLK20）` / `2022-03-08（LME 3M Nickel）`｜口径来源 `CFTC / CME / CBIRC / UK High Court / FCA / OFR`。

---

## 1. 两个事件的关键事实对照

| 维度 | 2020-04-20 WTI 负油价 | 2022-03-08 LME 镍逼空 |
| :--- | :--- | :--- |
| 合约/标的 | NYMEX WTI `CLK20`（到期前一日） | LME 3 个月期镍 |
| 极端读数 | 盘中低点 `-$40.32/桶`；官方结算 `-$37.63/桶` | 峰值 `$101,365/吨` |
| 关键传导 | 库欣（Cushing）实物储罐库容逼近物理极限 + TAS 结算价集中交易 | Class II 与 Class I 可交割品级错配 + OTC 市场不透明 |
| 系统级风险 | 负价格使对数正态定价与保证金引擎失效 | LME Clear 测算约 `$19.75B` 日内追保，可能引发清算会员连环违约 |
| 交易所动作 | 发布 20-152 / 20-160 / 20-171 系列通告，切换估值模型 | 暂停交易并追溯取消当日早盘约 `$12B` 名义成交 |
| 后续处置 | 原银保监会 2020-12-05 就“原油宝”罚款 `5,050 万元` | 高院 `[2023] EWHC 2969 (Admin)` 驳回索赔；FCA 2025-03-19 罚款 `£9,245,900` |

同期 6 月合约 `CLM20` 结算于 `+$20.43/桶`，近次月价差（`CLK20 - CLM20`）为 **`-$58.06/桶`**（$-37.63 - 20.43 = -58.06$）。这个价差本身就是事件的核心读数：**不是原油本身失去价值，而是到期交出实物的强制义务在库容枯竭时产生了负价值**。

---

## 2. 负价格：交割边界如何让对数正态模型整体失效

### 2.1 机制顺序（必须显式写出，否则会误判为“市场失灵”）

1. 需求崩塌 + 库欣储罐容量趋近物理上限 → 接货方无处存放；
2. 合约到期前一日，若未在最后交易日（2020-04-21）收盘前平仓或展期，仍持有 `CLK20` 多头的交易者必须接受实物交割；
3. 谁接下实物，谁就要承担“无库容可用”的成本 → 平仓需求单向集中；
4. TAS（Trade at Settlement）指令把交易进一步压缩到结算价附近，形成流动性的单点拥堵；
5. 空头只要能把货交出去就有正收益，多头则愿意**付钱求人接货** → 价格穿越 0，结算于 `-$37.63/桶`。

关键推论：**负价格不是报价机制故障，而是交割义务的价格化**。任何以“商品价格为严格为正的几何布朗运动”为前提的定价、保证金与风控，在第 4 步之后全部同时失效。

### 2.2 为什么必须换 Bachelier：对数域的奇点

Black-76 以 $\ln(F/K)$ 为核心自变量。当 $F$ 或 $K$ 穿过 0 时：$\ln(F/K)$ 无定义（或发散），隐含波动率不存在，Delta 与 Vega 无法计算，保证金引擎拿不到数。CME 的三份通告恰好对应三段处置：20-152（2020-04-08）预警测试、20-160（2020-04-15）负价与负行权价测试、20-171（2020-04-21，2020-04-22 生效）正式把能源期权估值与保证金引擎切换到 **Bachelier 正态模型**。

Bachelier（1900）以**绝对价格标准差**为波动参数，因此对负值天然免疫：

$$
C_t = e^{-r_f \tau}\left[(F_t - K)\,\Phi(d) + \sigma_N\sqrt{\tau}\,\phi(d)\right], \qquad d = \frac{F_t - K}{\sigma_N\sqrt{\tau}}
$$

$$
\Delta_t = e^{-r_f \tau}\,\Phi(d), \qquad \mathcal{V}_t = \frac{\partial C_t}{\partial \sigma_N} = e^{-r_f \tau}\sqrt{\tau}\,\phi(d)
$$

**量纲**：$\sigma_N$ 的单位是 `USD / 桶 · 年^{-1/2}`（绝对价格波动率），$\sigma_N\sqrt{\tau}$ 与 $F_t - K$ 同为“美元/桶”，故 $d$ 无量纲。$\mathcal{V}_t$ 的量纲是“美元/桶 每单位 $\sigma_N$”——即 $\sigma_N$ 从 20 升到 21 时，期权价值上升约 $\mathcal{V}_t$ 美元/桶。

**数值核对**（$\Phi$、$\phi$ 为标准正态分布函数与密度）：

| 输入 | 值 | 输出 | 值 |
| :--- | ---: | :--- | ---: |
| $F_t$（远期，美元/桶） | -10 | $d$ | -0.5 |
| $K$（行权价） | -5 | $C_t$ | **1.9730** |
| $\tau$（年） | 0.25 | $\Delta_t$ | **0.3078** |
| $\sigma_N$ | 20 | $\mathcal{V}_t$ | **0.1756** |
| $r_f$ | 0.01 | — | — |

手算校验：$\sigma_N\sqrt{\tau} = 20 \times 0.5 = 10$，$d = (-10 + 5)/10 = -0.5$，$\Phi(-0.5) \approx 0.30854$、$\phi(-0.5) \approx 0.35207$。则括号内为 $(-5)(0.30854) + 10(0.35207) = 1.9780$，再乘贴现因子 $e^{-0.0025} \approx 0.99750$ 得 $1.9730$。**关键自检**：远期价格为负、行权价为负、$F < K$（对看涨为虚值），但期权价值仍为正且 Delta 为正（0.3078）——这正是 Bachelier 想要的性质：模型在负值域保持单调与可微，不会因为“价格小于零”而崩溃。

### 2.3 开源实现对照

`lballabio/QuantLib`（Modified BSD 3-Clause）在 `ql/pricingengines/blackformula.hpp`（L325–L418）提供了直接可用的实现：`bachelierBlackFormula`（价格）、`bachelierBlackFormulaImpliedVol`（隐含波动率反解）、`bachelierBlackFormulaForwardDerivative`（对远期的导数，用于 Delta/对冲）以及 `bachelierBlackFormulaStdDevDerivative`（对总标准差 $\sigma_N\sqrt{\tau}$ 的导数，换算为年化 $\sigma_N$ 口径 Vega $\mathcal{V}_t$ 须再乘以 $\sqrt{\tau}$）。**工程上的要点是这四个函数的自变量都是绝对价格差与绝对标准差**，移植到自有定价库时若仍传入对数口径波动率，会在正常行情下“看起来能用”、在价格穿越 0 的当天整体失效。

### 2.4 零售端的后果：原油宝与 5,050 万元罚单

负价格穿透的不只是交易所的清算引擎，还有零售结构化产品的风控假设。原中国银保监会 2020-12-05 就“原油宝”产品与风控违法违规，对中国银行及其分支机构合计罚款 `5,050 万元` 人民币。产品设计的核心缺陷在机制层面很清楚：**当合约结算价可以为负时，亏损以本金为限的风控前提不再成立**，而任何按“跌到 0 为止”设计强平线的产品都会在负价格区间完全失去保护。

---

## 3. LME 镍：可交割品级错配与 CCP 追保外溢

2022-03-08，LME 3 个月期镍在逼空中冲至 `$101,365/吨`。这里的机制不是单纯的资金逼空，而是**可交割品级的结构性错配**：

- LME 合约的交割标的限定为符合其挂牌标准的 **Class I** 镍；
- 而产业链中大量用于不锈钢与新能源的供给属于 **Class II**（如镍铁等），**不能用于交割**；
- 叠加 OTC 市场的不透明，空头即使掌握实物，也未必能把它变成“可交割的 Class I 镍”。

于是“价格上涨会吸引实物交割套利、从而自动抑制逼空”这条教科书机制**在物理上被切断**：能交付的存量有限，不能交付的存量再多也不进入交割池。

**为什么必须停市**：LME Clear 内部测算显示，若继续交易将触发约 `$19.75B` 的日内追保，可能引发清算会员（clearing member）的连环违约。这是一个**跨层级的传染路径**：价格 → 会员追保 → 会员违约 → CCP 损失分摊 → 非违约会员被波及。停市并追溯取消当日早盘约 `$12B` 名义成交，是在“让市场出清”与“让 CCP 存活”之间选择了后者。

**事后裁判**：Elliott Associates（索赔 `$456M`）与 Jane Street（索赔约 `$15M`）在英国高等法院起诉 LME 撤单越权，案号 `[2023] EWHC 2969 (Admin)` 败诉。法院的立场实际确立了一条对量化交易者比任何模型都重要的先例：**在极端失序与 CCP 系统性危机情形下，交易所规则赋予的裁量权（含 Trade-Bust）受司法尊重**。美国财政部 OFR 的工作论文 `OFRwp-24-09` 亦以该事件为样本讨论了清算与保证金机制。随后，FCA 于 2025-03-19 因危机期间系统与风控失灵对 LME 处以 `£9,245,900` 罚款（较初始约 `£13.2M` 享有 30% 和解折扣），为 FCA **首次**对英国认可投资交易所（RIE）开出执法罚单。

注意这两个方向的并存：**交易所因风控失灵被罚，但它撤销交易的行为被法院支持**。这说明监管与司法在“程序合规”与“结果救济”上给出了不同答案——对交易者而言，**不存在因处置失当而自动恢复成交的救济路径**。

---

## 4. 场所规则风险：撤单与非对称单腿解挂

这是本卡最可迁移的一条机制。跨场所套利（如 LME 与 SHFE、LME 与 OTC 之间）的常规头寸是**一条腿在 A 场所、对冲腿在 B 场所**。撤单前的账面总损益为 $Q_A\left(P^{\text{mark}}_A - P^0_A\right) + Q_{\text{signed}}\left(P^{\text{mark}}_{\text{hedge}} - P^0_{\text{hedge}}\right)$；当 A 场所追溯撤单、而 B 场所的对冲腿照旧存续时，撤单后的组合损益与撤单瞬时的净值冲击分别为：

$$
\Pi_{\text{post}} = \underbrace{0}_{\text{被撤单腿：成交作废（PnL 归零）}} \;+\; \underbrace{Q_{\text{signed}}\left(P^{\text{mark}}_{\text{hedge}} - P^{0}_{\text{hedge}}\right)}_{\text{存续对冲腿：承担完整单边市价损益}}, \qquad
\Delta\Pi_{\text{bust}} = -Q_A\left(P^{\text{mark}}_A - P^0_A\right)
$$

（其中 $Q_A$ 为 A 场所被撤单腿带符号头寸，$Q_{\text{signed}} > 0$ 表示 B 场所留存多头对冲腿、$Q_{\text{signed}} < 0$ 表示留存空头对冲腿。）三个必须看清的后果：

1. **对冲比率从 1 变成 0，但只在一侧改变**。撤单不是“两边都退回原点”，而是单向删除；残余敞口恰好等于对冲腿的名义 $|Q_{\text{signed}}|$。
2. **撤单既直接抹除被撤腿的账面浮盈，又迫使存续腿裸露**。相对撤单前市值，权益瞬间变动 $\Delta\Pi_{\text{bust}} = -Q_A(P^{\text{mark}}_A - P^0_A)$（这正是高价卖出或低价买入方索赔的核心标的），同时 B 场所存续对冲腿瞬间失去保护，转为方向性裸头寸。
3. **这类风险无法靠常规保险对冲**。它不来自价格波动，而来自**规则改写**；能缓解它的只有三件事：场所分散（不让单一场所有能力删除你的全部对冲）、抵押品缓冲（为最坏的单腿平仓留足保证金）、以及把撤单情景写进压力测试。

**事件顺序决定了损失归属**：先成交 → 价格继续单边暴走 → CCP 追保压力累积 → 交易所停市并回溯撤销当日部分成交 → 对冲腿在恢复交易后按已暴走的价格平仓。任何按“成交即确定”假设构建的套利账本，都会在这一步错配。

---

## 失效边界与量化风控启示

1. **负价格不是全市场性质，而是交割合约到期日的局部性质**：`CLK20` 的负结算价源于“必须交出实物”的义务，不能外推到远月或现金结算合约；同样，把 Bachelier 无差别套用到所有品种会低估对数正态在正常区间的适用性。**正确的做法是按合约是否实物交割、是否临近到期切换定价域**。
2. **Bachelier 的代价是失去百分比波动直觉**：$\sigma_N$ 为绝对价格标准差，当价格趋于 0 时同样的 $\sigma_N$ 对应对数域中爆炸的百分比波动。跨品种、跨价格水平的波动率比较必须换算，不能直接拿 $\sigma_N$ 横向排横截面。
3. **`$19.75B` 是模型测算的潜在追保，不是实际发生的追保额**；`~$12B` 是被取消的早盘名义成交，不是损失额。把这两个数字当作实际亏损引用是常见的口径污染。
4. **可交割品级错配是可提前核查的合约条款，不是意外**：交易任何商品期货前，必须核对“可交割品牌/品级清单”与自身或对手方可获得的实物是否一致；不一致时，“现货压制期货”的套利通道不存在，逼空可持续时间远超历史统计。
5. **交易所裁量权是不可分散风险，只能靠结构承受**：司法先例已确认极端情形下的撤单权。跨场所套利的风险预算必须包含“单腿被删除”情景，且该情景下的最大损失应以**对冲腿在最差分位的平仓价**计量，而不是以价差收敛的期望值计量。
6. **本卡只使用已公开的监管与司法文书口径**：CME 三份通告的编号与生效日、CBIRC 罚款金额、FCA 罚款金额与折扣、Elliott/Jane Street 索赔金额、高院案号均取自一手文书；未公开的 LME 内部测算细节与具体会员名称不在可核验范围内。

---

## 关联卡片

- [案例尸检：Amaranth 2006（天然气价差过度集中与平仓陷阱）](case-amaranth-2006.md)
- [案例尸检：LTCM 1998（高杠杆收敛套利与流动性枯竭）](case-ltcm-1998.md)
- [案例尸检：Archegos 2021（TRS 隐匿杠杆与多 PB 火售）](case-archegos-2021-trs-hidden-leverage-and-pb-fire-sale.md)
- [交易所 POR 取证与对手方追索：优先权、瀑布与 clawback](../04-execution-microstructure/exchange-por-forensics-and-counterparty-clawback.md)
- [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根定律](../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md)
- [期货与保证金仓位管理](../05-risk-portfolio/futures-and-margin-sizing.md)
- [VaR、CVaR 与压力测试](../05-risk-portfolio/var-cvar-and-stress-testing.md)
- [案例尸检：2024 日元套息交易平仓](case-carry-trade-unwind-yen-2024.md)
- [商品基本面量化：仓储理论、显性库存与 EIA/WASDE 预期差](../02-strategies/commodities/quantamental-inventories-eia-wasde-lme-and-pit-surprises.md)
- [硬商品物理季节性检验、Full Carry 跨期/蝶式价差与美股传导边界](../02-strategies/commodities/commodity-seasonality-calendar-butterfly-and-equity-transmission.md)
