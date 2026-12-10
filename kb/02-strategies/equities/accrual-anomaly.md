---
id: strat-accrual-anomaly
title: "应计异象"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, accrual, anomaly, earnings-quality, cash-flow, accounting, noa]
evidence: peer-reviewed
sources:
  - "Sloan, R. G. (1996). *Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?* The Accounting Review, 71(3)."
  - "Richardson, S. A., Sloan, R. G., Soliman, M. T. & Tuna, I. (2005). *Accrual Reliability, Earnings Persistence and Stock Prices.* Journal of Accounting and Economics, 39(3)."
  - "Green, J., Hand, J. R. M. & Soliman, M. T. (2011). *Going, Going, Gone? The Apparent Demise of the Accruals Anomaly.* Management Science, 57(5)."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "高应计利润因持续性低于现金流且常隐含过度扩张或激进会计确认而长期跑输，但美股经典营运资本应计异象在 2000 年代中期后显著衰减，实盘须升级为现金营业利润或广义净经营资产口径。"
---

# 应计异象

> **核心判断**：Sloan（1996）的经典营运资本应计异象是“学术发现导致套利消亡”的教科书样本——美股纯应计多空收益在 2004 年后几近消失；但在现代多因子体系中，应计并未过时，而是以**现金营业利润（CbOP）** 与**净经营资产（NOA）** 的形式融入质量与投资因子，继续充当识别财报粉饰与过度扩张的关键防线。

| 难度 | 持有周期 | 市场 | 典型换手与容量 |
|---|---|---|---|
| 🟡 中级（会计口径与并购畸变处理精细） | 年度再平衡（或季度 TTM 滚动） | 全球股票（新兴市场衰减慢于美股） | 中低换手（单边年化 50%–80%）、中等容量 |

## 核心机制与经济逻辑

权责发生制下，会计净利润由两部分构成：$\text{Earnings} = \text{Cash Flow} + \text{Accruals}$。Sloan（1996）证明，未来盈利对当期现金流的持续性系数（约 $0.85$）显著高于对应计项的持续性系数（约 $0.76$），其经济逻辑有双重根源：

- **盈利固着假说（Earnings Fixation）**：普通投资者过度聚焦 EPS 标题数字，未能区分现金兑现利润与应收账款暴增、存货积压、激进收入确认形成的“纸面利润”，导致高应计股在财报后被高估，随后在未来 1–3 年盈利不及预期时持续回落。
- **增长与投资过度外推（Growth / Overinvestment）**：Fairfield, Whisenant & Yohn（2003）与 Wu, Zhang & Zhang（2010）指出，营运资本应计本质上是净经营资产增长的子集——高应计公司往往正处于激进扩张与资本开支过热阶段，当边际资本回报率下降时业绩与股价双双均值回归，因此应计与[资产增长效应](asset-growth.md)共享同一底层的投资折现率机制。

## 精确财务定义与公式

学术与机构实盘中存在三代应计计算口径，精度与抗并购失真能力依次递进：

**1. 经典资产负债表营运资本应计（Sloan, 1996）**：

$$\text{BS\_ACC}_{i,t} = \frac{(\Delta\text{CA}_{i,t} - \Delta\text{Cash}_{i,t}) - (\Delta\text{CL}_{i,t} - \Delta\text{STD}_{i,t} - \Delta\text{TP}_{i,t}) - \text{Dep}_{i,t}}{\frac{1}{2}(\text{AT}_{i,t} + \text{AT}_{i,t-1})}$$

其中 $\text{CA}$ 为流动资产，$\text{CL}$ 为流动负债，$\text{STD}$ 为流动负债中的短期债务，$\text{TP}$ 为应交税费，$\text{Dep}$ 为折旧摊销。

**2. 现金流量表应计（Hribar & Collins, 2002，抗并购与剥离扭曲）**：

$$\text{CF\_ACC}_{i,t} = \frac{\text{IB}_{i,t} - \text{OANCF}_{i,t}}{\frac{1}{2}(\text{AT}_{i,t} + \text{AT}_{i,t-1})}$$

其中 $\text{IB}$ 为持续经营净利润，$\text{OANCF}$ 为经营活动现金流净额。Hribar & Collins 证明，企业发生并购、剥离或外币折算变动时，资产负债表前后期差值包含大量非经营跳变，用现金流量表直接计算可消除该系统误差。

**3. 广义总应计与百分比应计（Richardson et al., 2005；Hafzalla et al., 2011）**：

$$\text{TACC}_{i,t} = \frac{\Delta\text{NOA}_{i,t}}{\overline{\text{AT}}_{i,t}} = \frac{\Delta\text{WC}_{i,t} + \Delta\text{NCO}_{i,t} + \Delta\text{FIN}_{i,t}}{\overline{\text{AT}}_{i,t}}, \qquad \text{PCT\_ACC}_{i,t} = \frac{\text{IB}_{i,t} - \text{OANCF}_{i,t}}{|\text{IB}_{i,t}|}$$

| 应计口径 | 核心定义 | 抗并购干扰 | 实证预测力与现代实盘定位 |
|---|---|---|---|
| **资产负债表应计（BS_ACC）** | $\Delta\text{非现金营运资本} - \text{折旧}$ | 差（并购/重组严重失真） | 历史经典，1988 年前（无现金流表时代）回测唯一选择 |
| **现金流应计（CF_ACC）** | $(\text{持续经营净利}-\text{OCF})/\overline{\text{AT}}$ | 优 | 现代标准起步口径，干净剔除非经营并购账面跳变 |
| **广义净经营资产变动（$\Delta\text{NOA}$）** | 含非流动经营资产（CapEx/无形） | 中（需扣并购） | 覆盖长期资本开支应计，预测力强于单纯营运资本应计 |
| **百分比应计（PCT_ACC）** | 应计 / $\lvert\text{净利润}\rvert$ | 优（需处理分母趋零） | Hafzalla et al. (2011) 证实对盈利质量极端失衡股区分度更高 |

## PIT 滞后处理、中性化与组合构造

1. **PIT 财报滞后与现金流量表口径对齐**：
   - 严禁在年报截止日（12 月 31 日）直接计算应计并买入。须采用 PIT 原始申报日期（10-K/10-Q `filing_date + 2` 交易日）；若采用季度滚动 TTM 应计，须将累计口径（YTD）现金流量表正确拆分为单季现金流再求和，并防范 Q4 审计调整集中爆发引发的季节性噪声。
2. **剔除金融股与极端并购样本**：
   - 银行、券商与保险公司没有“流动资产/流动负债”与传统营运资本划分，必须从应计策略池中剔除；对当年发生大规模并购（如商誉或总资产单季暴增 $>50\%$）的公司，必须采用 `CF_ACC` 口径而非 `BS_ACC`。
3. **行业与成长/市值中性化**：
   - 高成长科技与医疗行业因业务高速扩张天然呈现更高应收与资本化应计，而成熟公用事业与现金牛消费品应计偏低。必须在 GICS 2 级或 3 级行业内做去极值（Winsorize）与 $z$-score 标准化，并剔除微盘股（NYSE 后 20%）与低流动性标的。
4. **融入现金盈利因子而非孤立押注**：
   - Ball et al.（2016）证明，将应计与营业利润合并为**现金营业利润（CbOP）** 后，单做传统应计不再产生显著额外 Alpha；机构组合更倾向把负应计作为质量因子的构成维度或空头端排雷信号。

## 衰减、拥挤度与交易摩擦现实

- **美股显著衰减（Green, Hand & Soliman, 2011）**：Green et al. 在 *Management Science* 指出，随着对冲基金（特别是量化多空与基本面统计套利基金）在 1996–2003 年间大规模涌入应计套利，美股应计多空对冲组合的年化超额收益自 2004 年后跌近零甚至转负。
- **跨市场不对称性**：在散户主导、会计信息透明度较低、融券受限的新兴市场（含部分亚太市场），应计异象的衰减速度慢于美股，但对应也面临更高的做空限制与冲击成本。
- **空头端摩擦与高换手约束**：应计异象约 60%–70% 的历史收益源自做空最高应计十分位（往往是激进增长的小中盘股），该组标的波动大、换手高且常与[资产增长效应](asset-growth.md)空头高度重叠，实盘需扣除融券费并控制对成长风格的过度净空头暴露。

## 失效方式与反面证据

1. **学术发表后的拥挤套利消亡（2004 年后美股实证）**：Green, Hand & Soliman（2011）与 McLean & Pontiff（2016）均证实，美股经典营运资本应计异象是对冲基金套利最彻底的会计异象之一，独立交易该单因子已难覆盖实施成本。
2. **资产负债表法下的并购假信号**：未切换为现金流量表口径时，高成长并购公司会因并表存货与应收账款暴增被误判为极端高应计，产生大量非盈利质量驱动的误伤空头。
3. **被现代五因子与现金盈利吸收**：Fama–French（2016）与 Ball et al.（2016）实证显示，在控制现金营业利润（CbOP）与投资因子（CMA）后，传统应计的横截面定价能力基本被吸收。
4. **困境反转期的负应计陷阱**：部分濒临破产的公司在大幅计提资产减值、商誉减记或甩卖存货时，账面呈现极端“负应计”（利润大亏而现金流微正），机械买入最低应计十分位极易踩入基本面崩塌的困境陷阱。

## 原始研究与文献

- Sloan, R. G. (1996). *Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?* The Accounting Review, 71(3), 289–315.
- Hribar, P. & Collins, D. W. (2002). *Errors in Estimating Accruals: Implications for Empirical Research.* Journal of Accounting Research, 40(1), 105–134.
- Green, J., Hand, J. R. M. & Soliman, M. T. (2011). *Going, Going, Gone? The Apparent Demise of the Accruals Anomaly.* Management Science, 57(5), 797–816.

## 关联卡片

[质量 / 毛利率](quality-profitability.md) · [资产增长效应](asset-growth.md) · [Piotroski F 分数](piotroski-f-score.md) · [价值（账面市值比）](value-book-to-market.md) · [PIT 数据与公司行动](../../03-backtesting-validation/point-in-time-and-corporate-actions.md) · [六层过拟合审计](../../03-backtesting-validation/overfitting-six-layer-audit.md)
