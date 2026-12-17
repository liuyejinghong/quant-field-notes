---
id: strat-commodity-seasonality-calendar-butterfly-and-equity-transmission
title: "硬商品物理季节性检验、Full Carry 跨期/蝶式价差与美股商品传导边界"
domain: 02-strategies
subdomain: commodities
kind: strategy
markets: [commodities, futures, multi-asset]
tags: [commodities, seasonality, calendar-spread, butterfly-spread, full-carry, convenience-yield, tas, commodity-etf, cross-asset-transmission]
evidence: empirical
sources:
  - "Fama, E. F. & French, K. R. (1987), Commodity Futures Prices: Some Evidence on Forecast Power, Premiums, and the Theory of Storage, Journal of Business, 60, 55-73; (1988), Business Cycles and the Behavior of Metals Prices, Journal of Finance, 43, 1075-1093"
  - "Gorton, G. B., Hayashi, F. & Rouwenhorst, K. G. (2013), The Fundamentals of Commodity Futures Returns, Review of Finance, 17(1), 35-105, DOI: 10.1093/rof/rfs019"
  - "Keloharju, M., Linnainmaa, J. T. & Nyberg, P. (2016), Return Seasonalities, Journal of Finance, 71(4), 1557-1590; (2021), Are return seasonalities due to risk or mispricing?, Journal of Financial Economics, 139(1), 138-161"
  - "U.S. Energy Information Administration, Time Critical Data Releases & Release Schedules (WPSR Wed 10:30 ET, WNGSR Thu 10:30 ET), https://www.eia.gov/reports/upcoming.php"
  - "USDA World Agricultural Outlook Board, WASDE Report Release Schedule (monthly 12:00 ET), https://www.usda.gov/about-usda/general-information/staff-offices/office-chief-economist/commodity-markets/wasde-report"
  - "CME Group, Rule 524.A Trading at Settlement (TAS) Contract Specifications & Clearing Advisories"
  - "Bessembinder, H., Carrion, A., Tuttle, L. & Venkataraman, K. (2016), Liquidity, resiliency and market quality around predictable trades: Theory and evidence, Journal of Financial Economics, 121(1), 142-166"
  - "Gorton, G. & Rouwenhorst, K. G. (2006), Facts and Fantasies about Commodity Futures, Financial Analysts Journal, 62(2), 47-68, DOI: 10.2469/faj.v62.n2.4083"
  - "United States Oil Fund (USO), Prospectus Amendment (2020-04)"
updated: 2026-12-17
summary: "硬商品季节性早已被远期曲线提前定价，裸做日历月胜率低；跨期价差的核心是 Full Carry 有界亏损与低库存 Backwardation 无上限尾部的不对称，商品 ETF 与上游股票不能等价替代底层期货。"
---

# 硬商品物理季节性检验、Full Carry 跨期/蝶式价差与美股商品传导边界

> **核心判断**：硬商品（天然气、玉米/大豆、成品油）的物理季节性真实存在，但**可预测的正常季节性早已折进远月期货价格**，裸按“冬季冷、夏季热”做单腿或日历月几乎不产生稳定超额；真正的风险与机会在期限曲线的曲率与非对称边界——Contango 下远月升水受 Full Carry 硬上限约束（除非交割地库容耗尽），而 Backwardation 由低库存便利收益凸性驱动、没有数学上限。向美股商品 ETF 与上游生产商股票传导时，滚仓摩擦、股权风险溢价与公司套保会系统性稀释商品基本面暴露，不能把“看对库存/季节”直接等价为“买入 USO 或油股”。

| 模块 | 核心变量或结构 | 决策用途 | 最关键边界 |
| :--- | :--- | :--- | :--- |
| 物理季节性 | 注入/提取季、种植/授粉/收割窗、炼厂检修 | 识别真实供需周期与波动聚集窗 | 曲线提前定价，只有偏离预期才产生超额 |
| Full Carry | $S_t r_{t,T} + w_{t,T}$ 与便利收益 $c_{t,T}$ | 给出 Contango 升水硬上限与跨期亏损界 | 物理库容耗尽时边际仓储成本趋于无穷，上限失效 |
| Calendar / Butterfly | 两腿斜率与三腿曲率价差 | 表达库存松紧与期限曲率拐点 | 低库存逼仓与跨期保证金减免取消可致尾部爆仓 |
| 跨资产传导 | USO/UNG 滚仓、上游股票 Beta 与套保 | 判断商品观点能否用股票或 ETF 表达 | 滚仓拖累、股权 Beta 与公司套保使相关性脱钩 |

---

## 1. 仓储理论：Full Carry 硬上限与 Backwardation 无上限尾部

依据 Fama & French (1987, 1988) 与 Gorton, Hayashi & Rouwenhorst (2013)，设现货价为 $S_t$（货币/单位），到期日 $T$ 的期货价为 $F_{t,T}$（货币/单位），匹配持有期的无风险利率为 $r_{t,T}$（无量纲小数），单位仓储与保险成本为 $w_{t,T}$（货币/单位），边际一单位库存的便利收益为 $c_{t,T} \ge 0$（货币/单位），则无套利恒等式为：

$$F_{t,T} - S_t = S_t r_{t,T} + w_{t,T} - c_{t,T}$$

由此得到跨期价差最重要的两条不对称边界：

1. **Contango 存在 Full Carry 硬上限**：库存充裕时 $c_{t,T} \to 0$，只要存在可用库容，套利者可买入现货、卖空远月并租库储存，锁定无风险利润，因此正常库容下远月升水满足：

$$F_{t,T} - S_t \le S_t r_{t,T} + w_{t,T}$$

**关键失效例外**：当交割地物理库容彻底耗尽时，边际仓储成本 $w_{t,T} \to +\infty$，该上限失去约束力，Contango 可以无限拉宽，近月价格甚至跌入负值（2020 年 4 月库欣罐容趋紧时的 WTI 即为极端案例）。

2. **Backwardation 没有物理上限**：无法从未来“借入”尚未开采或收获的实物用于今日交割。当库存 $I_t$ 逼近临界下限 $I_{\min}$ 时，便利收益随库存单调递减且强凸，即 $c'(I_t) < 0$、$c''(I_t) > 0$，常用近似为：

$$c_{t,T}(I_t) \approx \frac{\kappa}{(I_t - I_{\min})^{\gamma}}, \qquad I_t > I_{\min},\; \kappa > 0,\; \gamma > 0$$

**算术示意与校验**：取 $S_t = 100$、$S_t r_{t,T} = 5$、$w_{t,T} = 2$。库存充裕时 $c = 0$，得 $F_{t,T} - S_t = 5 + 2 = 7$，期货价 107，恰好顶在 Full Carry 上限；若低库存使 $c = 10$，则期货价 97，形成 3 单位 Backwardation。再取 $\kappa = 10$、$\gamma = 1$、$I_{\min} = 0$：库存从 10 降到 9 时 $c$ 从 1.00 升至 1.11（边际 +0.11）；库存从 3 降到 2 时 $c$ 从 3.33 升至 5.00（边际 +1.67）。库存越紧，相同去库幅度对近月升水的推力越大，且理论上不封顶。

| 库存与库容状态 | 期限结构形态 | 亏损是否有界 | 策略含义 |
| :--- | :--- | :--- | :--- |
| 库存充裕、库容可用 | Contango，$c \to 0$ | 远月升水受 $S_t r + w$ 硬上限约束 | 逆势押注 Contango 收敛的亏损有限但收益也有限 |
| 库存紧张、接近临界低位 | Backwardation，$c(I)$ 非线性上升 | 没有物理上限 | 做空近月/做多远月的 Bear Spread 承担非对称无限爆仓尾部 |
| 交割地库容耗尽 | $w \to +\infty$，上限失效 | Contango 可无限拉宽 | 不可假设跨期价差必然向 Full Carry 回归 |

需要强调：Gorton, Hayashi & Rouwenhorst (2013) 证实低库存对应更高便利收益与期货风险溢价，但“低库存”不等于“价格必涨”；它首先抬高的是近月波动、挤仓概率与非对称尾部风险。库存统计本身存在发布滞后与口径不全，实务常以利率调整后基差作为低库存代理，但在库外隐性库存激增期两者会背离，PIT 数据处理见关联的[商品基本面量化卡](quantamental-inventories-eia-wasde-lme-and-pit-surprises.md)。

---

## 2. 硬商品物理季节性：真实周期 vs 远期曲线提前定价

### 2.1 由物理约束产生的真实季节性窗口

| 品种板块 | 物理季节窗口 | 价格与价差表现 | 不可误判之处 |
| :--- | :--- | :--- | :--- |
| 北美天然气 | 4–10 月注入季，11–3 月提取季；3 月/4 月跨期合约跨越冬末库存见底与春季注入起点 | 3–4 月 “Widowmaker” 价差呈现极端非对称波动 | 冬季溢价通常早已体现在远月曲线，寒潮强度偏离预期才驱动重定价 |
| 北美玉米/大豆 | 4–5 月播种窗，7–8 月授粉与灌浆关键天气窗，9–11 月收割供给峰值 | 生长期天气溢价与 USDA 月度报告窗口波动放大 | 单产天气是随机意外，不是可裸做多的日历律 |
| 成品油（RBOB/ULSD） | 夏季驾驶季与低 RVP 夏季汽油规格切换；3–4 月与 9–10 月炼厂春秋季检修 | 汽油裂解与月差随规格切换与检修收窄波动 | 炼厂检修节奏与库存提前量可能被曲线提前消化 |

官方周度/月度数据为这些窗口提供可验证的时间锚：EIA 原油库存周报（WPSR）常规周三 10:30 ET，天然气库存周报（WNGSR）常规周四 10:30 ET，USDA WASDE 每月 12:00 ET；假日顺延与 PIT 预期差处理应专门按[商品基本面量化卡](quantamental-inventories-eia-wasde-lme-and-pit-surprises.md)执行，不在本卡重复展开。

### 2.2 为什么裸做日历月季节性容易失效

第一层原因是 **Forward Curve Pre-Pricing**。期货曲线上的远月合约在数月前就已把“正常冬季更冷/夏季更热”的确定性季节差折入价格。**算术示意**：若当前 1 月天然气合约已比 4 月合约贵 0.30，那么仅“冬天确实比春天冷”并不构成做多 1 月/做空 4 月的理由；只有当实际实现的价格差相对这 0.30 出现正向偏离（例如实际超预期寒冷或库存更低），该价差多头才获利。换言之，可交易的不是“季节”，而是“**相对曲线已定价季节的意外**”。

第二层原因是统计多重检验与伪季节性。Keloharju, Linnainmaa & Nyberg (2016, 2021) 跨资产（含商品）记录了同月横截面收益季节性，并在 2021 年基于季节性反转指出其更符合暂时性定价偏差而非纯粹风险溢价；但这并不意味着对单个商品穷举日历月有效——对 30 个商品 × 12 个月穷举“某月必涨”依然极易挖出高 $t$ 值的假规律。严谨筛选至少应满足：

- **样本外与年份块置换检验（Block Permutation）**：打乱年份块而非单日收益，检验季节性系数是否显著超越块随机化分布；
- **跨品种样本外验证**：同一物理机制（如天然气注入/提取）在相关品种上方向一致，而非单品种孤立形态；
- **剥离展期收益后的净超额**：先扣除同期期限结构 Carry 与换月成本，再看季节性是否仍有增量解释力；
- **对齐官方报告发布窗口**：USDA WASDE 与 EIA 库存报告发布瞬间可能引发跳跃与波动率跃升，报告窗收益应单独归因，不能混入“日历月效应”。

---

## 3. Calendar Spread、Butterfly 与 CME Rule 524.A TAS

### 3.1 两腿斜率与三腿曲率定义

设三个到期日满足 $T_1 < T_2 < T_3$，对应期货价格为 $F_{t,T_1}, F_{t,T_2}, F_{t,T_3}$。Calendar Spread（两腿跨期）与 Butterfly Spread（三腿蝶式）定义为：

$$S_{\mathrm{cal}}(t) = F_{t,T_1} - F_{t,T_2}, \qquad S_{\mathrm{fly}}(t) = F_{t,T_1} - 2F_{t,T_2} + F_{t,T_3} = S_{\mathrm{cal}}(t) - \big(F_{t,T_2} - F_{t,T_3}\big)$$

**算术示意与校验**：取 $F_{t,T_1} = 105$、$F_{t,T_2} = 100$、$F_{t,T_3} = 98$，则 $S_{\mathrm{cal}} = 5$，近中段价差为 $5$，中远段价差为 $2$，故 $S_{\mathrm{fly}} = 105 - 2\times100 + 98 = 3 = 5 - 2$。若三合约同幅平行上移 $\Delta$，则 $S_{\mathrm{fly}}$ 变为 $(F_1+\Delta)-2(F_2+\Delta)+(F_3+\Delta)=S_{\mathrm{fly}}$ 不变；若等间距到期日叠加线性斜率冲击 $k(T - T_1)$，即三个合约分别加 $0, k h, 2 k h$，则组合变为 $0 - 2kh + 2kh = 0$，同样中性。注意：**斜率中性要求三腿到期近似等距且权重为 $(+1, -2, +1)$**，不等距时需按期限长度重新配权，否则会残留方向与斜率暴露。

把仓储恒等式代入两腿价差，可把 Full Carry 边界与跨期损益直接对应。记 $C_i = S_t r_{t,T_i} + w_{t,T_i}$ 为持有到 $T_i$ 的资金与仓储总成本（货币/单位），$c_i$ 为该期限上的便利收益（货币/单位），则

$$S_{\mathrm{cal}} = F_{t,T_1} - F_{t,T_2} = (C_1 - C_2) + (c_2 - c_1)$$

正常库存下 $c_1 \approx c_2 \approx 0$，且 $T_2 > T_1$ 使 $C_2 > C_1$，因此 $S_{\mathrm{cal}}$ 的下界由 $C_1 - C_2$ 给出，做多近月/做空远月的最大亏损近似受限于这一持有成本差；低库存时便利收益率抬升，$(c_2 - c_1)$ 随稀缺程度扩大，$S_{\mathrm{cal}}$ 向上没有上限，做空近月/做多远月的 Bear Spread 亏损无界。**算术校验**：取 $S_t = 100$，$r = 5\%/\text{年}$，$T_1 = 0.25$ 年、$T_2 = 0.50$ 年，$w_1 = 1$、$w_2 = 2$，则 $C_1 = 100\times0.05\times0.25 + 1 = 2.25$，$C_2 = 100\times0.05\times0.50 + 2 = 4.50$；若 $c_1 = c_2 = 0$，得 $F_1 = 102.25$、$F_2 = 104.50$、$S_{\mathrm{cal}} = -2.25$；若便利收益率升至年化 $0.20$（即 $c_1 = 5$、$c_2 = 10$），则 $F_1 = 97.25$、$F_2 = 94.50$、$S_{\mathrm{cal}} = +2.75$；继续升至年化 $0.80$ 时 $S_{\mathrm{cal}} = +17.75$，随稀缺加剧继续大幅上行（注：此处按平坦年化便利收益率 $c_2 = 2c_1$ 的线性持有成本公式作局部教学示意；真实逼仓时便利收益集中于近月且驱动现货与近月暴涨，乘性指数形式 $F_{t,T} = S_t e^{(r+u-y)(T-t)} > 0$ 可保证远月价格不为负）。

- **方向与风险结构**：做多 $S_{\mathrm{cal}}$（多近月、空远月，Bull Spread）在低库存 Backwardation 加深时获益，而在高库存 Contango 加深时亏损受 Full Carry（含正常仓储与资金成本差）限制；做空 $S_{\mathrm{cal}}$（空近月、多远月，Bear Spread）押注 Contango 加深，却在低库存逼仓时面临无上限的 Backwardation 爆发风险，方向不对称，不能按对称正态分布估算仓位。
- **蝶式价差** 对一阶平行与二阶线性斜率近似中性，主要押注中段合约 $T_2$ 相对两翼的局部曲率拐点，例如天然气注入季末/提取季初、或库存临界低位时曲线曲率急剧扭曲；但三腿组合在极端近月逼仓时同样会因中段与两翼相关性断裂而出现非线性亏损，且按 $(+1, -2, +1)$ 合计 4 张合约对两腿跨期 2 张合约计，拆腿执行的手续费与滑点约为两腿跨期的 2 倍（按腿数虽为 3 对 2，但中段 2 倍权重腿盘口更薄、交易成本按合约张数累加）。

### 3.2 CME Rule 524.A TAS、跨期保证金减免与尾部追保

CME Rule 524.A（Trading at Settlement，TAS）允许在符合条件的合约及跨期价差上，以当日官方结算价为基准加减交易所规定的微幅 tick 成交，并在最后交易日等特定窗口禁止 TAS 交易。它降低了机构与商品指数基金展期相对结算价的跟踪误差，因此成为跨期与展期执行的核心工具之一。但必须同时看清三条边界：

1. **TAS 不等于保底价**：TAS 只锁定相对最终结算价的微幅贴水/升水，机制边界上无法隔离结算价本身走向极端的风险；在结算价跌入极端负值的假设情景（如 2020 年 4 月 WTI 极端走势）中，锚定结算价的委托同样承受绝对价格风险。
2. **最后交易日与窗口限制**：临近最后交易日 TAS 被限制或禁止，展期必须提前完成，不能把 TAS 当作到期日的退出通道。
3. **跨期保证金减免是动态参数而非承诺**：交易所通常对 Calendar 与 Butterfly 给予跨期保证金减免，但具体比例随每日 SPAN / SPAN 2 清算参数动态调整，应以当日清算通告为准；在低库存逼仓或库容耗尽情景下，近远月相关性可从接近 $+1$ 瞬间断裂甚至转负，交易所会紧急提高保证金或取消减免，按减免后保证金估算仓位的 Bear Spread 可能被连环追保击穿。

---

## 4. 跨资产传导：商品 ETF、上游股票与防伪关联

### 4.1 商品 ETF 的滚仓拖累与可预测换月冲击

以期货展期复制现货的商品 ETF（如 USO、UNG）在长期 Contango 中承受负展期收益（Roll Drag）。Bessembinder, Carrion, Tuttle & Venkataraman (2016) 以 USO 在样本期内（2008-03 至 2009-02）单日完成的原油换月为自然实验（USO 改为分 4 日展期发生在 2009 年 2 月之后），发现公开可预测的大额展期交易会吸引竞争性流动性供给，降低长期永久冲击，并未发现系统性掠夺性抢跑策略获得稳定超额；但展期窗口仍存在显著的暂时价格压力与隐性摩擦成本。这意味着：**看多原油库存紧张并不等于买入 USO 长期持有**——损耗既来自 Contango 滚仓，也来自换月窗口的隐性执行摩擦。此外，2020 年 4 月后 USO 修改招募书、不再机械集中于单一近月合约，历史上“单月固定展期窗口”的结构特征已显著弱化，不能把旧样本的换月形态直接外推。

### 4.2 商品期货 vs 上游生产商股票

Gorton & Rouwenhorst (2006) 基于 1959–2004 年商品期货指数样本与 1962–2003 年 SIC 匹配的商品生产商股票子样本（能源/矿业股，原文 Figure 7）对比发现，后者的收益与风险特征**更接近普通股票大盘，而非底层商品期货**。原因是上游股票同时混入：

- 全球股票 Beta 与风险偏好（大盘下跌时油气/矿业股常与市场同步下挫）；
- 公司财务杠杆、开采成本、储量折耗与资本开支周期；
- 生产商自身的远期套期保值盘（高油价时公司可能已锁价，削弱现货上涨弹性）。

因此，上游股票不能作为商品期货风险溢价的等价代理；若确实要用股票表达商品观点，必须剥离大盘 Beta（如对冲股指期货或做行业中性）并核查公司财报套保比例与成本通胀敞口。

| 表达工具 | 主要暴露来源 | 与商品基本面的偏离 | 适用边界 |
| :--- | :--- | :--- | :--- |
| 底层商品期货 / 跨期价差 | 现货价格、期限结构与便利收益 | 直接，无股权 Beta 稀释 | 需管理保证金、换月与库容尾部 |
| 商品 ETF（USO/UNG） | 期货展期复制 | Contango 滚仓损耗与换月摩擦 | 不适合长期持有表达库存拐点 |
| 上游生产商股票（油气/矿业） | 商品价格 + 股票大盘 Beta + 套保 | 更接近普通股票，背离频繁 | 必须剥离大盘 Beta 并核查套保 |
| 加密矿企 / BTC 关联叙事 | 局部电价、风险偏好与流动性 | 与油气库存无稳定套利闭合 | 不纳入商品基本面策略池 |

### 4.3 严格剔除“加密算力/电价 = 油气库存”伪关联

部分二手叙事试图用原油/天然气库存周期直接推演比特币或矿企股（如“气价上涨 → 矿机关机 → BTC 上涨”）。除极少数与北美电网签订可中断负荷售电协议（Demand Response）的上市矿企个股会受局部边际电价影响外，**全球比特币价格的主导因子是美元流动性、风险偏好与 ETF 资金流，与 EIA 原油/天然气周度库存之间不存在稳健的跨周期套利闭合机制**。这类关联既无稳定领先滞后，也无可检验的实物套利边界，应严格排除在商品基本面策略池之外。

---

## 5. 失效方式与反面边界

1. **物理库容耗尽使 Full Carry 上限失效**：正常库容下 Contango 被 $S_t r + w$ 封顶，但交割地罐容饱和时边际仓储成本 $w \to +\infty$，套利者即使看到“升水超过全持有成本”也无法租到库容，价差可继续无限拉宽甚至出现负近月；依赖价差回归 Full Carry 的跨期均值回归策略必须在库容利用率高位时强制降杠杆并提前移仓（极端案例见[大宗商品交割与逼空双极值](../../07-postmortems-cases/case-commodity-delivery-extremes-wti-negative-2020-and-lme-nickel-2022.md)）。
2. **低库存 Backwardation 无上限的 Bear Spread 爆仓**：寒潮叠加低库存时，3 月/4 月天然气价差或金属近月升水可非线性飙升，交易所同步上调保证金并取消跨期减免；按减免保证金配仓的做空近月 Bear Spread 会被瞬间追保甚至强平（参见 [Amaranth 2006 复盘](../../07-postmortems-cases/case-amaranth-2006.md)）。
3. **把已知季节性当 Alpha（Pre-Pricing）**：远月曲线早已包含正常季节差，裸做多冬季合约/做空夏季合约赚不赚钱取决于实际天气与库存相对已定价路径的偏离，而非“冬天冷”本身；按历史月均收益挖出的“某月必涨”极易是多重检验产物，必须用块置换、跨品种样本外与剥离展期后净收益复核。
4. **蝶式价差的等距与流动性陷阱**：三腿权重 $(+1, -2, +1)$ 只在近似等距到期日下对线性斜率中性；用非等距月份生搬硬套会残留斜率暴露。同时三腿组合包含两腿最薄的中段合约，极端行情的冲击成本与追加保证金远高于回测按盘口中间价估算的水平。
5. **TAS 与结算价风险**：TAS 锁定了相对结算价的微幅偏差，但在最后交易日窗口受限；当结算价因极端供需走向负值或涨停时，TAS 无法保护绝对价格风险，也不能替代提前展期的制度安排。
6. **用商品 ETF 或上游股票替代底层期货**：USO/UNG 受 Contango 滚仓与展期摩擦侵蚀；油气/矿业股混入股票 Beta 与公司套保，商品基本面判断正确而股票仍可能因大盘暴跌或套保锁价而亏损。
7. **伪跨资产关联**：把原油/天然气库存与 BTC 算力、矿企股价强行绑定缺乏稳定套利闭合与跨周期实证，容易在流动性危机中误判风险来源。
8. **官方报告窗流动性真空**：EIA 周三 10:30 ET / 周四 10:30 ET 与 WASDE 每月 12:00 ET 发布瞬间盘口稀薄，重大意外可能直接触发涨跌停板，事件窗限价单与期权结构应单独压力测试（方法论见[事件研究方法论与回测陷阱](../../03-backtesting-validation/event-study-methodology-and-pitfalls.md)）。

### 工程落地清单

- [ ] 对每个商品维护物理季节窗口、交割地库容利用率、交易所仓单与现货升水，库容高位时禁止押注 Full Carry 回归；
- [ ] 季节性信号必须扣除远期曲线已定价的季节差，并做年份块置换、跨品种样本外与剥离展期收益后的净收益检验；
- [ ] Calendar / Butterfly 交易前核对三腿到期间距、权重与交易所最新 SPAN 参数及跨期保证金减免；
- [ ] 低库存或近月逼仓状态下，按单腿极端波动率而非减免后保证金做仓位与压力测试，Bear Spread 设硬上限；
- [ ] 展期优先提前安排并评估 TAS/跨期指令的最后交易日限制，避免临近交割日流动性真空；
- [ ] 若用商品 ETF 或上游股票表达观点，分别核算滚仓损耗、股票 Beta 与公司套保比例，禁止直接等价替代；
- [ ] 回测与取数按 PIT 口径对齐官方报告发布日期与时点，见[商品基本面量化卡](quantamental-inventories-eia-wasde-lme-and-pit-surprises.md)。

## 关联卡片

- [商品套息（期限结构 / Carry）](commodity-term-structure.md)
- [商品基差动量](commodity-basis-momentum.md)
- [商品裂解与压榨价差](commodity-crack-and-crush-spreads.md)
- [商品期货偏度风险](commodity-skewness.md)
- [商品基本面量化：仓储理论、显性仓单与 EIA/WASDE PIT 预期差](quantamental-inventories-eia-wasde-lme-and-pit-surprises.md)
- [期货主力合约换月规则、复权方法与展期成本陷阱](futures-roll-and-continuous-contracts.md)
- [CTA 组合层动态相关性、有效独立押注数与趋势速度配置](../../05-risk-portfolio/cta-dynamic-correlation-enb-and-speed-allocation.md)
- [CTA 拥挤调仓足迹、换月冲击与执行跨度](../../04-execution-microstructure/cta-crowding-rebalancing-footprint-and-roll-congestion.md)
- [案例复盘：Amaranth 2006 天然气价差巨亏](../../07-postmortems-cases/case-amaranth-2006.md)
- [案例尸检：大宗商品交割与逼空双极值（2020 WTI 负油价与 2022 LME 镍逼空撤单）](../../07-postmortems-cases/case-commodity-delivery-extremes-wti-negative-2020-and-lme-nickel-2022.md)
- [事件研究方法论与统计防坑](../../03-backtesting-validation/event-study-methodology-and-pitfalls.md)
- [回测引擎真实度 6 大通用失真陷阱](../../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
