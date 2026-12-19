---
id: exec-us-stock-loan-reg-sho-rebate-and-buy-in-mechanics
title: "美股融券做空微结构：Reg SHO（T+1 强平日历）、Short Rebate 负返息、Recall 强制买回与合成做空 / PIL 边界"
domain: 04-execution-microstructure
subdomain: settlement-lending
kind: concept
markets: [equities, options]
tags: [reg-sho, t-plus-1, short-rebate, borrow-fee, forced-buy-in, securities-lending, put-call-parity, payment-in-lieu]
evidence: peer-reviewed
sources:
  - "SEC Regulation SHO (17 CFR § 242.200–204) & SEC Release No. 34-96930 (Shortening the Settlement Cycle to T+1, compliance date 2024-05-28)"
  - "D'Avolio, G. (2002), The market for borrowing stock, Journal of Financial Economics 66(2–3), 271–306"
  - "Engelberg, J. E., Reed, A. V. & Ringgenberg, M. C. (2018), Short-Selling Risk, The Journal of Finance 73(2), 755–786"
  - "Schultz, P. (2024), Short Squeezes and Their Consequences, Journal of Financial and Quantitative Analysis 59(1), 68–96"
  - "IRS Form 1099-MISC Box 8 (Substitute Payments in Lieu of Dividends or Tax-Exempt Interest)"
  - "US Equity Securities Lending Market Conventions (102% daily mark-to-market cash collateral, Actual/360 money-market day count) & Ofek, Richardson & Whitelaw (2004, JFE) via found-options-math"
updated: 2026-12-13
summary: "做空成本不是单一年化费率，而是「借券费 × 盯市市值」与「法定强平日历 × Recall」两段非线性叠加；T+1 生效后所有 S+k 型 Rule 204 死线整体前移一个营业日。"
---

# 美股融券做空微结构：Reg SHO（T+1 强平日历）、Short Rebate 负返息、Recall 强制买回与合成做空 / PIL 边界

> **核心判断**：回测里“借券成本 = 固定年化常数”的假设，在实盘会同时错两次。第一次错在**乘法**：融券成本按 `股数 × 现价 × 费率` 逐日计提，股价翻倍意味着以美元计价的每日费用同步翻倍，而借券费率在逼空行情里还会独立跳升（D'Avolio 2002 记录的 GC 与 Special 两个市场，平均费率相差逾 25 倍）。第二次错在**日历**：Rule 204 的 `S+k` 型强平死线锚定的是法定交收日之后的连续交收日数，T+1 生效后整张 `S+k` 日历前移一个营业日，任何按旧 T+2 日历硬编码的“最晚可拖延天数”都会直接触发券商强平并拖入 Pre-Borrow 惩罚箱。

> **监管元信息**：适用辖区 `US (SEC / FINRA / IRS)`｜关键生效日 `T+1: 2024-05-28`（SEC Release No. 34-96930）｜建议复核期限 `2027-11-01`（细则以现行 17 CFR § 242.200–204 为准）。

---

## 1. Reg SHO 三件套：标记（Rule 200）、Locate（Rule 203）与强平（Rule 204）

做空在美股不是一种“负持仓”，而是一条受四个独立监管开关约束的操作流程，任何一环断掉都会把策略从“看空观点”变成“交收违约”：

1. **Rule 200(g) 标记义务**：每笔卖单必须被券商标记为 `Long`、`Short` 或 `Short Exempt`。标记错误本身就是违规，且决定了后续适用哪一条强平条款——把方向性自营卖空标成做市豁免并不成立。
2. **Rule 203(b)(1)–(2) Locate 义务**：卖空前必须有借入安排，或有合理依据相信交收日能借到可交付股份。善意做市商豁免（Rule 203(b)(2)(iii)）只覆盖**持续双边报价**的做市行为，不覆盖方向性自营空头。
3. **Rule 204 强平义务**：一旦在清算机构（NSCC）产生 fail-to-deliver（FTD），必须在法定死线前平掉，否则触发 Rule 204(b) 的 Pre-Borrow Penalty Box——在把该 FTD 交割完成之前，禁止任何未预借的卖空。
4. **Rule 144 受限证券**：受限于转售限制的股份另有独立的 `T+35` 自然日口径，不与普通卖空混用。

**T+1 如何改写整张日历（事件顺序必须显式写出）**：设成交日为 $T$，法定交收日为 $S$（T+1 时代 $S = T+1$，T+2 时代 $S = T+2$）。Rule 204 的死线不是按成交日倒数的，而是**按 $S$ 之后的连续交收日数**定义的。因此当 $S$ 从 $T+2$ 缩到 $T+1$ 时，所有以「$S + k$」写成的死线在成交日坐标系里整体前移一个营业日：

| 头寸类型与条款 | 法定锚点（以交收日 `S` 计） | T+1 时代死线（2024-05-28 起） | T+2 时代旧死线 | T+3 时代旧死线 |
| :--- | :--- | :--- | :--- | :--- |
| 普通卖空 FTD（Rule 204(a)） | `S+1` 常规交易开盘前 | `T+2` 常规交易开盘前 | `T+3` 常规交易开盘前 | `T+4` 常规交易开盘前 |
| 多头卖出 FTD（Rule 204(a)(1)） | `S+3` 常规交易开盘前 | `T+4` 常规交易开盘前 | `T+5` 常规交易开盘前 | `T+6` 常规交易开盘前 |
| 善意做市 FTD（Rule 204(a)(3)） | `S+3` 常规交易开盘前 | `T+4` 常规交易开盘前 | `T+5` 常规交易开盘前 | `T+6` 常规交易开盘前 |
| Rule 144 受限证券（Rule 204(a)(2)） | 自然日口径（不随 T+1 平移） | `T+35` 自然日 | `T+35` 自然日 | `T+35` 自然日 |

这张表最容易被忽略的一点：**从成交到强平的前置窗口被压缩了一整天**。在 T+1 下，$T$ 日成交、$T+1$ 日交收失败、$T+2$ 常规交易开盘前（beginning of regular trading hours）就必须平掉——成交至强平总耗时由旧 T+2 时代的 3 个营业日缩至 2 个营业日，而失败后仅剩 1 个隔夜补券窗口，任何依赖人工隔日协商的借券排查流程都会系统性超时。

---

## 2. Threshold Securities List 与 13 天强制买回

Rule 203(c)(6) 定义了“难以交割”的公示黑名单，Rule 203(b)(3) 规定其 13 日终局强制买回义务：在注册清算机构（NSCC）连续 **5 个交收日每日均满足** CNS 总净 FTD 达到 **≥ 10,000 股** 且 **≥ 总流通股本 0.5%**，该标的即被列入 Threshold List。上榜后的实质约束是：

- 上榜后，券商通常不能再仅凭静态 ETB 清单作为 Rule 203(b)(1) 的合理 Locate 依据，须按日逐笔落实真实借券或 Locate；
- 若同一清算参与者的 FTD 在门槛清单上持续满 **13 个连续交收日**，Rule 203(b)(3) 要求必须通过**二级市场真实买入**强制平仓（借券不能满足该 13 日强平要求），且交割完成前全面禁止无预借（Pre-Borrow）卖空。

对量化系统的含义：Threshold List 不是“新闻事件”，而是一个**可编程的状态机**。它同时决定了三件事——能否继续开空、持仓的补券成本、以及该标的从“可融券标的池”中被剔除的时点。把 Threshold 状态当作风控输入（而不仅仅是数据列）是融券类策略能活过逼空的前提。

---

## 3. 借券市场的真实定价：GC、Special 与两种完全不同的风险

D'Avolio（2002）基于大型机构托管行 18 个月的借券台账给出了这个市场最干净的结构性事实：**已借出股票中 91% 属于 General Collateral（GC），平均年化借券费仅 17 bps；其余 9% 属于 Special，平均年化借券费 4.30%，且在供需极端紧张时急剧飙升。**

这不是可以用单一固定常数替代的均匀成本，而是**两个截然不同的分布**：

| 分层 | 占比（已借出股份） | 平均年化借券费 | 主导风险 | 实盘含义 |
| :--- | :--- | :--- | :--- | :--- |
| GC（一般抵押品） | 91% | 17 bps | 流动性/利率 | 成本可忽略，真正约束是券源可得性 |
| Special（特需券） | 9% | 4.30% | Recall 与费率跳升 | 费率可随时重定价，且是逼空的信号源 |

Engelberg, Reed & Ringgenberg（2018）进一步指出，在隔夜开放式借券体制下，真正构成套利限制的不是静态当期费率，而是**未来借券费率的方差与 Recall 风险**——空头持有的不是一份固定价格的租约，而是一份**每日可被对方单方面重定价或收回的短期期权空头**。

---

## 4. 空头 carry：Rebate、102% 现金抵押与每日现金流

美股机构主经纪商（PB）保证金账户里，空头卖出所得通常以 102% 现金抵押（collateral）形式留在出借方 / 券商处，机构客户获得的是 **rebate**——它等于货币市场收益率减去借券费与券商分成（普通零售账户往往不享有正向 rebate）：

$$
r_{\text{rebate}, t} = r_{\text{mm}, t} - f_{\text{borrow}, t} - \delta_{\text{PB}}
$$

当借券费叠加券商分成 $f_{\text{borrow}, t} + \delta_{\text{PB}}$ 高于货币市场利率 $r_{\text{mm}, t}$ 时，$r_{\text{rebate}, t}$ 转负，空头**不但收不到利息，还要向券商支付净费用**（negative rebate）。更关键的是，经济含义上完成的是这笔日结算（Actual/360，$D_t$ 为每股分红）：

$$
\text{CF}_t^{\text{short}} = \frac{1.02\, S_t Q \left( r_{\text{mm}, t} - f_{\text{borrow}, t} - \delta_{\text{PB}} \right)}{360} - \mathbb{I}_{(t = t_{\text{ex}})}\, D_t Q
$$

右边第二项常被漏掉：**空头在除息日必须向出借方支付股息等价金额**（manufactured dividend），这是现金流出，且与借券费完全独立。一个“借券费 3%、股价 40 美元、股息率 6%”的组合，真实持空年化成本远高于表面费率。

---

## 5. 双重非线性：股数与费率同时在分子上

考虑 102% 抵押下**每日借券毛费用**（只含借券费一项，不含 $r_{\text{mm}}$ 与股息，便于单独观察乘法效应）：

$$
\text{Fee}_t^{\text{gross}} = \frac{1.02\, S_t Q f_{\text{borrow}, t}}{360}
$$

设初始每股价格为 `100 USD`、$Q = 10{,}000$ 股、$f_{\text{borrow}} = 10\%$。随后股价涨到 `300 USD`（3 倍）且该券在逼空中变成 Special、费率跳到 $90\%$（9 倍）：

| 状态 | 现价 $S_t$ | 年化费率 $f_{\text{borrow}}$ | 每日借券毛费用 | 相对初始 |
| :--- | ---: | ---: | ---: | ---: |
| 初始（中度 Special 情形） | \$100 | 10% | \$283.33 / 日 | 1× |
| 逼空后（Special） | \$300 | 90% | \$7,650.00 / 日 | **27×** |

算式为 `1.02 × 300 × 10,000 × 0.90 / 360 = 7,650.00 USD`，正好是初始 `1.02 × 100 × 10,000 × 0.10 / 360 = 283.33 USD` 的 **27 倍**（$3 \times 9$）。

这就是做空与做多最本质的工程差异：**多头的最大损失封顶在 100%（股价归零），空头的成本与亏损都在分子上做乘法**。股价上涨既放大未实现亏损，又放大每日现金流出，同时压低 rebate——三个机制共振，而全部发生在保证金追缴的同时。任何把借券费写成常数的回测，都在系统性地低估这条凸性。

---

## 6. 合成做空：Put-Call Parity 里的借券费就是“隐含股息”

借券费在期权定价里不是外部摩擦，它直接改写远期。把无风险利率 $r_f$、股息率 $d$ 与连续化借券费 $q_{\text{borrow}}$ 一起放进平价关系：

$$
C_t(K, \tau) - P_t(K, \tau) = S_t e^{-(d + q_{\text{borrow}})\tau} - K e^{-r_f \tau}, \qquad F_{t,T}^{\text{implied}} = S_t e^{(r_f - d - q_{\text{borrow}})\tau}
$$

方向核对：$q_{\text{borrow}} > 0$ 时远期价格**下降**，符合“持有现货的空头要付借券费、因此现货相对远期更贵”的经济直觉。取 $q_{\text{borrow}} \to \infty$，则 $C - P \to -K e^{-r_f \tau}$，即看涨被看跌完全压制——当某只股票变得无法借出时，欧式看涨期权在这一极限下趋近无价值，而看跌期权承载全部下行价值。这正是硬借券股上“买入看跌 + 卖出看涨”的合成空头**无法免费绕开借券费**的原因：做市商对冲合成空头时须在现货融券卖出，因此已将预期 $q_{\text{borrow}}$ 100% 计入隐含远期折价（期权定价里直接买单），只是在形式上暂不逐日按借券账单扣款。

**深实值美式看涨的提前行权**：即便股息率 $d = 0$，只要 $S_t q_{\text{borrow}} > K r_f$，看涨期权持有者提前行权拿到股票出借赚取的瞬时借券收益就超过保留行权价资金所赚利息。该不等式是提前行权的必要筛选条件（在 $\sigma > 0$ 时由于看跌时间价值为正，实际最优提前行权边界严格高于 $K$）；当 $q_{\text{borrow}} > r_f$ 时，所有深度实值看涨均进入提前行权候选区。对卖出这些看涨的一方，后果是：一夜之间被指派、变成**实物空头股票**，从“仅承担上行价格风险的期权空头”切换为“上行价格风险 + 借券费 / 负返息与 Recall 逐日计提的实物空头”。

---

## 7. 出借股份的税务代价：PIL 与 17 个百分点

把股票借出去收借券费，并不是纯增益。跨除息日时，出借方收到的是**替代股息支付（Payment in Lieu of Dividends, PIL）**，按 IRS Form 1099-MISC Box 8 申报，**丧失合格股息（Qualified Dividend）资格，改按普通所得税率征税**：

| 口径 | 构成 | 联邦最高边际税率 |
| :--- | :--- | ---: |
| 合格股息 | 20% 资本利得档 + 3.8% NIIT | 23.8% |
| PIL（按普通所得） | 37% 最高档 + 3.8% NIIT | 40.8% |

差额为 **17.0 个百分点**。这意味着对高股息标的，年化 17 bps 的 GC 借券收入很可能被税负完全吞掉——**出借决策必须按税后净额而不是按费率报价做**，这也是许多机构对高股息持仓设置“除息周不借出”硬开关的原因。

---

## 失效边界与量化风控启示

1. **日历硬编码是头号事故源**：任何按旧 T+2 时代“T+3 内补券即可”写死的重试逻辑，在 T+1 时代会在券商与清算侧触发强制买回与惩罚箱限制。正确做法是把 Rule 204 死线实现为「法定交收日 $S$ + 条款对应交收日数」的参数化函数，而不是把历史营业日天数写死为常量。
2. **借券费必须作为时变随机过程建模**：把借券费写成常数会在 GC 标的上轻微低估成本，在 Special 标的上低估一个数量级。回测至少应使用「费率路径 + 费率上限触发降杠杆」的双层结构，并显式模拟 Recall 导致的非自愿平仓。
3. **Recall 不是尾部事件而是常态机制**：Engelberg, Reed & Ringgenberg（2018）的证据表明召回风险独立于当期费率；Schultz（2024）记录了股份召回与借券成本上升如何触发强制买回并迫使空头在最高点离场。空头头寸的真实久期由出借方决定，而非由策略决定。
4. **合成空头的无借券风险是会计幻觉**：卖看涨被指派后变实物空头，卖看跌被指派后变实物多头——两条腿的保证金与借券属性完全不同。实盘必须在指派概率高的实值区主动管理，而不是等清算所通知。
5. **本卡的定量部分只覆盖美股制度口径**：GC/Special 的 91%/9% 与 17 bps/4.30% 是 D'Avolio（2002）特定托管行样本的历史均值，不能外推到今天的市场结构或其他辖区；PIL 的 40.8%/23.8% 为联邦最高边际档，州税与个体情形须由持牌税务专业人士逐案确认。

---

## 关联卡片

- [美股账户、结算、保证金与熔断制度实务](us-equities-account-margin-settlement-and-luld-rules.md)
- [期权数学基础：Black-Scholes、平价与借券费墙](../01-foundations/options-math.md)
- [期权实盘清算与爆仓防坑：OCC 自动行权、除息提前指派、Pin Risk 与 AM/PM 结算](options-exercise-assignment-pin-risk-and-settlement.md)
- [空头头寸信号](../02-strategies/equities/short-interest.md)
- [主经纪商融资与组合保证金架构：Reg T / TIMS / SPAN 2、140% 再抵押与 Equity TRS](../05-risk-portfolio/prime-brokerage-portfolio-margin-tims-span-rehypothecation-and-trs.md)
- [案例尸检：Archegos 2021（TRS 隐匿杠杆与多 PB 火售）](../07-postmortems-cases/case-archegos-2021-trs-hidden-leverage-and-pb-fire-sale.md)
- [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根定律](market-impact-kyle-amihud-sqrt.md)
- [期权无套利平价深水区：Conversion/Reversal、Jelly Roll、Dividend Play 与 Box 融资](../02-strategies/options-volatility/options-parity-conversion-jelly-roll-dividend-play-and-box-financing.md)
