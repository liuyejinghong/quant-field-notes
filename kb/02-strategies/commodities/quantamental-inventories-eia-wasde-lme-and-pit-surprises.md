---
id: strat-quantamental-inventories-eia-wasde-lme-and-pit-surprises
title: "商品基本面量化：仓储理论、显性库存与 LME 仓单、EIA/WASDE 官方报告 PIT 预期差"
domain: 02-strategies
subdomain: commodities
kind: strategy
markets: [commodities, futures]
tags: [quantamental, inventory, convenience-yield, lme-warrants, eia, wasde, point-in-time, event-study, storage-theory]
evidence: empirical
sources:
  - "Gorton, G. B., Hayashi, F. & Rouwenhorst, K. G. (2013), The Fundamentals of Commodity Futures Returns, Review of Finance, 17(1), 35-105, DOI: 10.1093/rof/rfs019"
  - "Fama, E. F. & French, K. R. (1987), Commodity Futures Prices: Some Evidence on Forecast Power, Premiums, and the Theory of Storage, Journal of Business, 60, 55-73; (1988), Business Cycles and the Behavior of Metals Prices, Journal of Finance, 43, 1075-1093"
  - "U.S. Energy Information Administration, Time Critical Data Releases & Release Schedules (WPSR Wed 10:30 ET, WNGSR Thu 10:30 ET), https://www.eia.gov/reports/upcoming.php"
  - "USDA World Agricultural Outlook Board, WASDE Report Release Schedule (monthly 12:00 ET) & FAS World Agricultural Production, https://www.usda.gov/about-usda/general-information/staff-offices/office-chief-economist/commodity-markets/wasde-report"
  - "Halova, M. W., Kurov, A. & Kucher, O. (2014), Noisy Inventory Announcements and Energy Prices, Journal of Futures Markets, 34(10), 911-933"
  - "Adjemian, M. K. (2012), Quantifying the WASDE Announcement Effect, American Journal of Agricultural Economics, 94(1), 238-256, DOI: 10.1093/ajae/aar131"
  - "London Metal Exchange, Notice 14/311 (2014 LILO rule) & 2019 Consultation on Warehouse Reform (19/237, QBRC extension to 80 days & off-warrant disclosure), https://www.lme.com/-/media/Files/Physical-services/Warehousing/Warehouse-reform-2019-2020/19-237-2019-LME-CONSULTATION-ON-WAREHOUSE-REFORM.pdf"
updated: 2026-12-17
summary: "商品基本面量化的硬核不是猜库存方向，而是把仓储无套利恒等式、显性仓单制度与官方供需报告的首次发布时点变成可复现状态变量：低库存抬升便利收益凸性，EIA/WASDE 须拆解首次预期差与后续修订，LME 仓单必须叠加排队规则与库外库存盲区解读。"
---

# 商品基本面量化：仓储理论、显性库存与 LME 仓单、EIA/WASDE 官方报告 PIT 预期差

> **核心判断**：商品基本面量化最容易犯两类错误：把最终修订后的官方库存当成当时可得信息，以及把显性库存或单一仓单变动当成真实供需。可复现的框架必须同时做三件事：用仓储理论把库存水平映射为期限结构与非对称风险边界；用严格的双时态 Point-in-Time 数据拆解 EIA/WASDE 的首次预期差与后续修订；对 LME 等显性仓单叠加排队改革、仓租激励与库外库存盲区后再解读。

| 模块 | 核心变量 | 主要用途 | 最大陷阱 |
| :--- | :--- | :--- | :--- |
| 仓储理论 | 现货价 $S_t$、利率 $r_{t,T}$、仓储成本 $w_{t,T}$、便利收益 $c_{t,T}$ | 判断 Contango 上限与 Backwardation 非对称尾部 | 物理库容耗尽时 Full Carry 上限失效 |
| 显性仓单 | On-Warrant、Cancelled Warrants、注销占比 | 监测近月可交割流动性紧张 | 注销仓单可被移仓与仓租协议扭曲 |
| EIA / WASDE | 首次发布值、一致预期、前值修订 | 构造事件驱动信号与波动率交易 | 用修订后终值回测造成前视偏差 |
| PIT 数据治理 | 发布时刻、Vintage、预期快照 | 保证信号在实盘时可获得 | 假日顺延与报告日程漂移 |

---

## 1. 仓储理论：Full Carry 硬边界与低库存便利收益凸性

依据 Fama & French (1987, 1988) 与 Gorton, Hayashi & Rouwenhorst (2013)，设现货价为 $S_t$、到期日为 $T$ 的期货价格为 $F_{t,T}$，持有期匹配的无风险利率为 $r_{t,T}$（小数），单位仓储与保险成本为 $w_{t,T}$（货币/单位），边际库存带来的便利收益为 $c_{t,T}$（货币/单位），则无套利期限结构恒等式为：

$$F_{t,T} - S_t = S_t r_{t,T} + w_{t,T} - c_{t,T}$$

其中 $r_{t,T}$ 与持有期长度匹配；若使用年化利率，则第一项写为 $S_t r_{t,T}(T-t)$。该恒等式把库存的物理稀缺性压缩进 $c_{t,T}$：

- **库存充裕时**：$c_{t,T} \to 0$，期货升水存在物理套利硬上限。只要还有可用库容，套利者可以买入现货、卖空期货并租库储存，把 Contango 锁定在 $F_{t,T} - S_t \le S_t r_{t,T} + w_{t,T}$ 以内。
- **库存逼近临界低位时**：便利收益随库存 $I_t$ 单调递减且强凸，即 $c'(I_t) < 0$ 且 $c''(I_t) > 0$，常用形式为

$$c_{t,T}(I_t) \approx \frac{\kappa}{(I_t - I_{\min})^{\gamma}}, \qquad I_t > I_{\min},\; \kappa > 0,\; \gamma > 0$$

由于无法从未来借入尚未开采或收获的实物交割，低库存驱动的 Backwardation 没有类似 Full Carry 的上限，近月挤仓风险呈非线性。

**算术示意**：设 $S_t = 100$ 货币单位，持有期匹配的 $S_t r_{t,T} = 5$，$w_{t,T} = 2$。若库存充裕、$c = 0$，则 $F - S = 5 + 2 = 7$，期货价 107，恰好触及 Full Carry 上限；若低库存使 $c = 10$，则 $F - S = 5 + 2 - 10 = -3$，期货价 97，形成 3 单位 Backwardation。对凸函数取 $\kappa = 10$、$\gamma = 1$、$I_{\min} = 0$：库存从 10 降到 9 时 $c$ 仅从 1.00 升到 1.11（边际 +0.11），而从 3 降到 2 时 $c$ 从 3.33 升到 5.00（边际 +1.67），库存越紧，相同去库幅度对便利收益和近月价格的推力越大。

| 库存状态 | 便利收益与期限结构 | 风险边界 | 策略含义 |
| :--- | :--- | :--- | :--- |
| 库存充裕 | $c \to 0$，Contango 受 $S_t r + w$ 硬上限约束 | 上限仅在物理库容可用时成立 | 逆势押注 Contango 收敛风险有限但收益也有限 |
| 库存紧张 | $c(I)$ 非线性上升，Backwardation 可无上限 | 近月挤仓与波动率飙升 | 做空近月 Bear Spread 尾部风险极大 |
| 库容耗尽 | 边际仓储成本 $w \to +\infty$，Full Carry 上限失效 | 近月可跌入负价 | 不可假设跨期价差必然回归 |

Gorton, Hayashi & Rouwenhorst (2013) 用大截面商品期货与对应实物库存实证发现，商品期货的风险溢价在时间序列与截面上由实物库存水平驱动：低库存时便利收益非线性上升、基差走强，期货多头风险溢价更高。Fama & French (1987, 1988) 则在金属市场确认了仓储理论恒等式，并指出低库存期现货价格波动率高于远月期货（Samuelson 效应的仓储理论解释）。需要记住，库存统计存在发布滞后与口径不全，实际研究常以利率调整后基差作为低库存代理，但在库外隐性库存激增期两者会背离。

---

## 2. 显性库存与 LME 仓单：On-Warrant、Cancelled Warrants 与制度扭曲

有色金属的交易所总库存并不等于可交割流动性。设 LME 总库存为 $I_{\mathrm{total}}$，则

$$I_{\mathrm{total}} = I_{\mathrm{on}} + I_{\mathrm{cancel}}, \qquad R_{\mathrm{cancel}}(t) = \frac{I_{\mathrm{cancel}}(t)}{I_{\mathrm{total}}(t)}$$

其中 $I_{\mathrm{on}}$ 为注册仓单（On-Warrant / Live Warrants），即当前可用于期货交割的自由库存；$I_{\mathrm{cancel}}$ 为注销仓单（Cancelled Warrants），即已被买方注销、等待从仓库提货出库、已退出可交割池的金属。另可定义近月覆盖率 $I_{\mathrm{on}} / \mathrm{OI}_{\mathrm{near}}$（注册仓单吨数对按合约乘数折算为吨口径后的近月持仓量的覆盖比例）。**算术示意**：若总库存 200,000 吨，其中注册仓单 90,000 吨、注销仓单 110,000 吨，则注销占比为 $110000/200000 = 55\%$；若折算后的近月持仓量为 300,000 吨，则覆盖率仅 30%。这两个指标同步走紧时，近月合约的挤仓与 Backwardation 风险显著上升；它们只是监测阈值，不是交易所发布的机械交易信号。

| 指标或规则 | 定义与口径 | 监测用途 | 主要失真来源 |
| :--- | :--- | :--- | :--- |
| On-Warrant | 当前可交割注册仓单 | 衡量近月可交割流动性 | 可能被突击交仓或注销扰动 |
| Cancelled Warrants | 已注销但尚未完成出库的仓单 | 退出可交割池的待提货量 | 注销不等于终端消费，可能跨库移仓 |
| 注销占比 $R_{\mathrm{cancel}}$ | $I_{\mathrm{cancel}} / I_{\mathrm{total}}$ | 紧缺预警辅助指标 | 同样受移仓与仓租协议影响 |
| LILO 规则 | 2014 年 Notice 14/311 引入：3 个月统计期内排队超 50 天，则下一 3 个月出库量须大于入库量 | 压制故意拉长出库排队套仓租 | 仅适用于规则覆盖的仓库 |
| QBRC 规则 | 旧规 0–30 天全租/31–50 天半租/超 50 天免租；2019–2020 改革（19/237）取消 30 天半租并分阶段将免租门槛延至 80 天 | 约束结构性长队仓租收益并平衡仓储竞争 | 门槛放宽后仍存在库外库存与移仓盲区 |

解读 LME 仓单必须叠加仓库制度演进。LME 针对出库排队与仓租扭曲先后实施并修订了两项核心规则：

- **LILO（Load-In to Load-Out，2014 年 Notice 14/311 引入）**：若某仓库在 3 个月统计期内出现超过 50 天的出库排队，则下一 3 个月其出库量必须大于入库量，以压制“故意拖长出库排队赚取仓租”的激励。
- **QBRC（Queue-Based Rent Capping，2019–2020 年 19/237 改革修订）**：旧规按排队天数分级封顶仓租（0–30 天收全租、31–50 天收 50%、超过 50 天免租）；2019 年仓储改革咨询（19/237）及后续决议取消了 30 天半租档，并在 9 个月过渡期内把免租门槛从 50 天分阶段延长至 60、70 及 **80 个自然日**，同时配套加强库外库存披露等要求。

在行业实践背景中，仓库运营商曾通过入库返佣与延长排队形成复杂仓租分成激励，导致注销仓单变动未必对应真实终端提货。因此，**仅凭每日 On-Warrant 与 Cancelled Warrants 变动无法区分真实终端消费提货与跨库移仓或仓租激励驱动的注销**。此外，LME 显性仓单只覆盖全球可流通金属的一部分，大量隐性库存与库外库存（Off-Warrant Stocks）并不在仓单日报中；必须用地区现货升贴水、近月期限结构与跨市比价交叉验证，不能把单一仓单骤降直接当成做多近月的充分理由。国内交易所的仓单日报同样存在有效预报、注销与品种口径差异，需与现货升贴水及其他库存序列交叉验证。

---

## 3. EIA 与 USDA WASDE：官方发布日历与双时态 PIT 预期差

官方供需报告的事件信号必须建立在“当时可得信息”上。三类核心报告的发布口径可先固化为表：

| 报告 | 频率与常规时点 | 核心内容 | 必须防范的陷阱 |
| :--- | :--- | :--- | :--- |
| EIA WPSR | 每周三 10:30 AM ET | 原油、汽油、馏分油等周度库存与供需 | 联邦假日周顺延，不能写死周三 |
| EIA WNGSR | 每周四 10:30 AM ET | 天然气周度库存变化 | 假日顺延与工作日日历依赖 |
| USDA WASDE | 每月 12:00 PM ET，发布日预先公告 | 全球农产品产量、单产、库存 | 发布时 CBOT 在交易，可能直接涨跌停 |

USDA 每年预先公布全年 WASDE 发布日历（如 2026 与 2027 年全部发布日均已提前公告）；但发布时点正值 CBOT 农产品交易时段，重大单产或库存意外可能直接触发涨跌停板，因此事件前后必须单独处理封板与流动性真空。

设公告日 $t$ 为事件日，$\Delta I_t^{\mathrm{first\_release}}$ 为公告首次发布的库存变动，$\mathbb{E}_{t^-}[\Delta I_t]$ 为公告前市场一致预期（如调查中位数），$\hat{\sigma}_{\mathrm{surp},t^-}$ 为公告前可得的历史预期差标准差；$I_{t-1}^{(t)}$ 为第 $t$ 期报告对上一期存量数据的修订后值，$I_{t-1}^{(t-1)}$ 为上一期报告首次发布值，$\hat{\sigma}_{\mathrm{rev},t^-}$ 为公告前可得的修订项历史标准差。严格 PIT 信号须拆成两项独立拆解分量：

$$Z_t^{\mathrm{surprise}} = \frac{\Delta I_t^{\mathrm{first\_release}} - \mathbb{E}_{t^-}[\Delta I_t]}{\hat{\sigma}_{\mathrm{surp},t^-}}, \qquad Z_t^{\mathrm{rev}} = \frac{I_{t-1}^{(t)} - I_{t-1}^{(t-1)}}{\hat{\sigma}_{\mathrm{rev},t^-}}$$

$Z_t^{\mathrm{surprise}}$ 度量当期新增信息对一致预期的意外程度，$Z_t^{\mathrm{rev}}$ 度量前值基数被修正的冲击，二者必须使用公告当日之前可得的数据快照。**算术示意**：若原油库存首次发布较前值增加 2.0（百万桶），公告前一致预期增加 0.5，$\hat{\sigma}_{\mathrm{surp},t^-} = 1.0$，则 $Z_t^{\mathrm{surprise}} = (2.0 - 0.5)/1.0 = +1.5$；若同一报告把上一周库存存量从首次发布的 420.0 百万桶修订到 420.3 百万桶（修订 +0.3 百万桶），且 $\hat{\sigma}_{\mathrm{rev},t^-} = 0.5$，则 $Z_t^{\mathrm{rev}} = (420.3 - 420.0)/0.5 = +0.6$。若图省事使用最终修订后的历史序列回测，就会把事后才知道的修订值提前喂给模型，产生前视偏差。

实证边界来自两篇核心研究。Halova, Kurov & Kucher (2014) 发现 EIA 能源库存公告包含显著测量噪声与后续修订，直接用带噪声的自变量做回归会因变量误差（Errors-in-Variables）系统性低估真实库存意外对能源期货价格的弹性；需要识别噪声方差，并按库存绝对分位校准价格响应，低库存状态下的响应通常强于高库存状态。Adjemian (2012) 量化 USDA WASDE 对棉花、大豆与硬冬小麦期货的公告效应，确认报告携带市场未能提前完全消化的新信息，发布窗口出现显著价格跳跃与波动率跃升，且在大豆与小麦低结转库存期响应进一步放大。

### 3.1 PIT 数据管道的最小字段

| 字段 | 作用 | 典型错误 |
| :--- | :--- | :--- |
| `release_timestamp_utc` | 统一公告时刻与交易时段 | 用日期而非精确时刻对齐 |
| `first_release_value` | 公告首次发布值 | 用后续修订终值替代 |
| `consensus_snapshot` | 公告前一致预期快照 | 用事后更新后的预期 |
| `revision_history` | 历次修订记录与生效报告日 | 丢弃修订或混入未来信息 |
| `holiday_calendar` | EIA/USDA 假日与顺延日历 | 写死星期与月度日期 |
| `inventory_regime` | 发布时刻可得的历史库存分位 | 用全样本分位造成前视 |

---

## 4. 可复现的 PIT 因子与研究设计

把上述机制落成信号时，建议把“库存状态”与“公告意外”分层，而不是把两者混为一个方向性指标：

| 因子层 | 输入 | 构造与用途 | 执行与数据注意 |
| :--- | :--- | :--- | :--- |
| 库存状态 | 官方周度/月度库存、历史滚动分位 | 低库存抬升便利收益凸性与风险溢价，用于状态调节与期限结构判断 | 库存绝对低分位不等于必然上涨，只提高近月波动与挤仓风险 |
| 首次预期差 | 首次发布变动、发布前一致预期 | $Z_t^{\mathrm{surprise}}$ 衡量新信息，可用于事件窗方向与波动率交易 | 预期快照与发布时刻必须严格对齐，不能用事后修订数据 |
| 前值修订 | 本期报告对上一期的修订 | $Z_t^{\mathrm{rev}}$ 单独建模，避免混入当期意外 | 修订项常为噪声，需检验其持续性 |
| 显性仓单 | On-Warrant、Cancelled、近月 OI、现货升水 | 监测近月可交割覆盖与挤仓压力 | 必须排除移仓、仓租协议与库外库存盲区 |

事件研究应对齐公告时间戳与首次发布 Vintage，使用公告后数分钟至数日的短窗，并结合库存分位做交互项。由于 EIA/WASDE 发布瞬间盘口深度骤降，策略表达应优先考虑限价单或期权价差来锁定最大亏损，而不是在公告后追发市价单。相关方法学与事件窗陷阱可参见回测真实度与事件研究方法卡。

### 4.1 事件研究执行流程

1. **日历入库**：每日抓取 EIA/USDA 官方发布日程与假日顺延，生成带时区的公告事件表；
2. **发布快照**：公告瞬间保存首次发布值、发布时刻与原始附件，而不是只保存修订后数据库；
3. **预期对齐**：存入公告前可得的一致预期，并记录其采集时间；
4. **双因子计算**：分别计算 $Z_t^{\mathrm{surprise}}$ 与 $Z_t^{\mathrm{rev}}$，避免混叠；
5. **状态分层**：用发布时刻可得的库存历史分位作为状态变量，检验不同库存状态下的价格弹性；
6. **事件窗与工具**：预先定义短窗与工具（期货限价单、跨期/期权结构），并设定封板与滑点压力参数；
7. **样本外评估**：按年份滚动样本外，分别报告方向、波动率修正与尾部损失，不使用终值数据调参。

### 4.2 库存状态与预期差的条件化组合

| 库存状态 | 正向库存意外（累库超预期） | 负向库存意外（去库超预期） |
| :--- | :--- | :--- |
| 低库存 | 挤仓担忧可能缓和，近月升水收窄 | 便利收益进一步飙升，Backwardation 风险加大 |
| 高库存 | Contango 更受 Full Carry 约束 | 去库超预期但需确认是否持续性 |

组合应把库存分位作为状态调节变量、把 $Z_t^{\mathrm{surprise}}$ 作为事件触发、把期限结构曲率与现货升水作为验证变量；三者同向时才提高仓位，且始终按单腿极端波动而非交易所跨期保证金减免做压力测试。这样可避免把“低库存”简单当成“做多”信号，也避免把一次发布意外误当成持续趋势。

---

## 5. 失效边界与反面证据

1. **公告瞬间的流动性与涨跌停锁死**：WPSR 周三 10:30 ET、WNGSR 周四 10:30 ET 与 WASDE 每月 12:00 ET 前，做市商撤单使近月盘口极薄；WASDE 在 CBOT 交易时段发布，重大意外可直接触及涨跌停板。挂在场内的止损单可能以极端滑点成交或无法成交，公告后追单并不等于能按回测价格成交。
2. **测量噪声与修订陷阱**：Halova, Kurov & Kucher (2014) 证明 EIA 库存公告含显著测量噪声。把首次发布值换成最终修订值回测属于前视泄漏；反过来，把带噪初值直接当作无误差真值会低估真实价格弹性并构造出虚假策略收益。任何 PIT 回测必须同时保存首次发布、修订历史与预期快照三套表。
3. **发布日程的假日与制度漂移**：EIA 报告在联邦假日周会顺延，WASDE 每月发布日也随日历调整；把“每周三 10:30”与“每月某日 12:00”写死会导致事件窗错位，把公告效应记到错误交易日。
4. **显性仓单的操纵与盲区**：LME 仓库曾出现通过入库返佣与拉长出库排队赚取仓租的激励扭曲，虽经 2014 年 Notice 14/311 的 LILO（50 天排队触发下期出库大于入库）与 QBRC 规则（旧规 0–30 天全租/31–50 天半租/超 50 天免租，2019–2020 年 19/237 改革取消半租档并分阶段将免租门槛延至 80 天）约束，但仓租分成激励、跨库移仓与库外隐性库存仍会使每日仓单变动失真。仅看 On-Warrant 骤降就做多近月的策略容易被次日集中交仓砸穿。
5. **Full Carry 上限在物理库容耗尽时崩溃**：当交割地尚有可用库容时，现金套利可维持 Contango 上限；但当 2020 年 4 月库欣地区罐容逼近极限时，边际仓储成本趋于无穷，传统“买近卖远赚 Full Carry 收敛”的套利假设失效，近月价格甚至可以跌入负值；任何依赖仓储成本上限的跨期策略必须在交割地库容利用率突破警戒时降杠杆并提前移仓。
6. **低库存 Backwardation 无上限**：天然气冬季价差（如 2006 年 Amaranth 天然气跨期巨亏）与 LME 金属逼仓（如 2022 年伦镍）表明，低库存下便利收益呈强凸爆发且交易所可能临时上调跨期保证金或取消减免，按减免后保证金估算的 Bear Spread 风险预算会被尾部行情击穿。
7. **把库存状态直接等同收益方向**：低库存只意味着便利收益更高、波动与挤仓风险更大，并不保证近月价格持续上涨；宏观需求塌陷或交易所干预可以令低库存品种同时出现价格下跌与 Backwardation 收窄。状态变量必须与预期差、期限结构及风险管理分层使用。

### 工程落地清单

- [ ] 每日同步 EIA/USDA 发布日历与假日顺延，事件表统一到 UTC 与交易所本地时间；
- [ ] 保存首次发布值、发布时刻、预期快照与修订历史，按 as-of 规则连接；
- [ ] $Z_t^{\mathrm{surprise}}$ 与 $Z_t^{\mathrm{rev}}$ 分开建模，禁止用终值序列回测；
- [ ] 库存分位与期限结构按公告时刻可得数据计算，并对低库存状态提高波动与保证金压力假设；
- [ ] LME 仓单指标与地区升贴水、现货溢价、跨市比价交叉验证，不单独使用；
- [ ] 公告事件使用限价单或期权价差控制最大亏损，并显式建模涨跌停不可成交；
- [ ] 对低库存与库容耗尽情景做压力测试，禁止用历史平稳期跨期保证金减免估算尾部风险；
- [ ] 策略报告中同时披露 PIT 数据版本、事件窗定义、扣费后收益与尾部回撤。

## 关联卡片

- [商品套息（期限结构 / Carry）](commodity-term-structure.md)
- [硬商品物理季节性、Full Carry 跨期/蝶式价差与美股商品传导边界](commodity-seasonality-calendar-butterfly-and-equity-transmission.md)
- [商品动量](commodity-momentum.md)
- [商品基差动量](commodity-basis-momentum.md)
- [商品裂解与压榨价差](commodity-crack-and-crush-spreads.md)
- [商品期货偏度风险](commodity-skewness.md)
- [期货主力合约换月规则、复权方法与展期成本陷阱](futures-roll-and-continuous-contracts.md)
- [PIT 宏观与 Quantamental 状态变量：双时态 Vintage 矩阵与 As-Of 连接](../../06-research-systems/pit-macro-quantamental-state-variables-jpmaqs.md)
- [案例尸检：大宗商品交割与逼空双极值（2020 WTI 负油价与 2022 LME 镍逼空撤单）](../../07-postmortems-cases/case-commodity-delivery-extremes-wti-negative-2020-and-lme-nickel-2022.md)
- [案例复盘：Amaranth 2006 天然气价差巨亏](../../07-postmortems-cases/case-amaranth-2006.md)
- [回测引擎真实度 6 大通用失真陷阱](../../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [事件研究方法与回测陷阱](../../03-backtesting-validation/event-study-methodology-and-pitfalls.md)
- [中国商品期货专属微结构与交易制度：平今锁仓、单边大保证金与三板强减](../../04-execution-microstructure/china-commodity-futures-microstructure-and-institutional-rules.md)
