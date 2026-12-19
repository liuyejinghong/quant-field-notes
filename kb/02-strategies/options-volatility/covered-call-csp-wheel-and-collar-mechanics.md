---
id: strat-covered-call-csp-wheel-and-collar-mechanics
title: "备兑看涨（Covered Call）、现金担保看跌（CSP）、车轮策略与领口保护：平价等价性与收益归因"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities, crypto-spot]
tags: [covered-call, cash-secured-put, wheel-strategy, collar, pmcc, 0dte, put-call-parity, vrp]
evidence: peer-reviewed
sources:
  - "Roni Israelov & Lars N. Nielsen (2015), Covered Calls Uncovered, Financial Analysts Journal, 71(6), 44-57 (AQR)"
  - "Roni Israelov (2019), PutWrite Versus BuyWrite: Yes, Put-Call Parity Holds Here Too (Cboe / AQR)"
  - "Cboe S&P 500 BuyWrite (BXM) & PutWrite (PUT) Index Methodologies"
updated: 2026-12-10
summary: "由看涨-看跌平价可知，同到期同行权价的备兑看涨（Covered Call）与现金担保看跌（CSP）风险收益完全等价，车轮策略并非无风险收租机器；AQR 实证将其拆解为权益风险溢价、波动率风险溢价及占总风险约 25% 却几乎零补偿的朴素反转赌注。"
---

# 备兑看涨（Covered Call）、现金担保看跌（CSP）、车轮策略与领口保护：平价等价性与收益归因

> **核心判断**：90% 刚接触期权的交易者都会被“Covered Call 稳健收租”或“Wheel 车轮策略低买高卖永远赚钱”吸引。但用看涨-看跌平价一拆就原形毕露：**备兑看涨与现金担保看跌在数学上完全等价**，本质都是**保留几乎全部暴跌左尾、却把暴涨右尾廉价卖给市场**；AQR 实证更揭示其隐藏着占总风险约 25% 的无补偿择时噪声。

| 难度 | 持有周期 | 市场 | 真实收益结构 |
| :--- | :--- | :--- | :--- |
| 🟢 入门（认知易误入歧途） | 月度 / 周度滚动（或 0DTE 日内） | 美股 ETF / 个股期权、加密 Deribit 期权 | 低波动、高胜率、**强负偏度（慢赚快亏）** |

---

## 1. 平价铁律：为什么 Covered Call $\equiv$ Cash-Secured Put

对同一标的、同一行权价 $K$ 与同一到期日 $T$ 的欧式期权，由无套利看涨-看跌平价（Put-Call Parity）：

$$C - P = S - K e^{-rT} \quad \Longrightarrow \quad \underbrace{S - C}_{\text{Covered Call（现货 + 卖 Call）}} = \underbrace{K e^{-rT} - P}_{\text{Cash-Secured Put（国债现金 + 卖 Put）}}$$

- **直接推论**：在相同行权价与到期日下，持有股票并卖出 Call（BuyWrite / BXM），与持有对应面额无风险现金并卖出 Put（PutWrite / PUT），**在任意到期价格下的盈亏曲线完全一致**（仅受美式提前行权、股息与买卖价差微小影响，见 Israelov, 2019）。
- **“车轮策略（The Wheel）”真相**：所谓“先卖 Put 接盘 → 跌破被指派拿到股票 → 再卖 Call 收租直到涨破被叫走 → 回到第一步”，并不是什么神奇永动机，只是在**同一个短波动率 + 做多权益的复合头寸**里来回切换记账名目——标的进入长期单边熊市时，卖 Put 接满飞刀后，高于成本价的 Call 权利金几乎归零，若强行下移 Call 行权价则会在反弹时永久锁死本金亏损。

---

## 2. AQR *Covered Calls Uncovered*：三因子精确归因

Israelov & Nielsen (2015, *Financial Analysts Journal*) 拆解了 CBOE S&P 500 BuyWrite（BXM）等备兑指数的真实收益来源，彻底打破“备兑看涨既能增强收益又能保护下行”的营销话术：

| 拆解出的隐含风险敞口 | 经济含义 | 风险占比与补偿效率 |
| :--- | :--- | :--- |
| **1. 被动权益风险溢价（Passive Equity ERP）** | 平均约 `0.5`–`0.7` 的长期股票多头 Beta | 正期望收益主力，但**并不提供真正的崩盘保护**（大跌 30% 时权利金只缓冲 2%–3%） |
| **2. 做空波动率风险溢价（Short VRP）** | 卖期权系统性赚取 $\text{IV} > \text{RV}$ 的方差溢价 | 真正的高夏普超额来源（见[波动率风险溢价卡](volatility-risk-premium.md)） |
| **3. 无补偿的朴素短期反转赌注（Naïve Reversal）** | 固定行权价的 Short Call 在市场大涨时 Delta 变小（被迫减仓错失主升浪）、大跌时 Delta 逼近 1（被迫满仓硬扛下跌） | 占策略总方差的 **约 25%**，却提供**几乎为零甚至为负**的长期期望回报 |

- **机构级改进（Risk-Managed Covered Call）**：通过动态调整股指期货或标的头寸中和因价格变动引起的 Delta 漂移（保持恒定目标权益 Beta），即可剥离这 25% 的无补偿反转噪声，在保留 ERP + VRP 的同时显著提升夏普比率并压降下行波动。

---

## 3. 常见衍生变体的真实边界：Collar、PMCC 与 0DTE

1. **领口保护（Protective Collar = 持现货 + 买 OTM Put + 卖 OTM Call）**：
   - 本质是用卖掉上行涨幅（Call）的钱去补贴下行保险（Put）。由于美股存在显著的**负偏度（Put IV 远高于同距离 Call IV）**，要做到“零成本领口（Zero-Cost Collar）”，卖出的 Call 往往必须选得比买入的 Put 更贴近平值，等价于用廉价右尾换昂贵左尾保护。
2. **穷人备兑（PMCC / Poor Man's Covered Call = 买深实值远期 LEAPS Call + 卖近期虚值 Call）**：
   - 本质是**看涨对角价差（Bull Diagonal Spread）**，用远期深实值 Call（通常要求 $\Delta \ge 0.80$、外在价值极低）替代昂贵现货以提高资本效率。
   - **硬约束**：`远期多头行权价 + 净支付权利金 <= 近期空头行权价`，否则一旦标的暴力跳空飙升穿过空头行权价，组合反而会出现**上涨亏钱**的倒挂惨剧。
3. **0DTE（零日到期期权）卖方与日内策略**：
   - 极短剩余时间（数小时）令期权对标的微小波动具有**近乎垂直的极端 Gamma**；虽然名义 Theta 衰减最快，但单次宏观数据发布或尾盘失衡冲击即可令卖方在 5 分钟内亏损数十倍权利金，且盘口买卖价差在最后两小时急剧扩大，散户裸卖 0DTE 极易触发尾部破产。

---

## 失效方式与反面证据

1. **大牛市单边急涨严重跑输买入持有**：当标的出现连续强劲上涨（如高成长科技股或大熊市后的 V 型暴力反弹），备兑看涨与车轮策略在首个突破月就被 Call 封死收益，随后高价踏空，长期复利远落后于单纯持有标的（这正是高成长单股绝不适合做机械 Covered Call 的根本原因）。
2. **个股基本面暴雷与“接飞刀陷阱”**：卖 Cash-Secured Put 看似“打折买好公司”，但财报暴雷或行业逻辑崩塌的个股可以跌去 60%–80%；指数（SPY/QQQ）尚有永不退市的均值回归底气，而**在单一高波小盘股上跑 Wheel 策略本质是高胜率收集硬币、等待一次永久性资本毁灭**。
3. **把权利金误当“现金流红利”忽视税负与复利损耗**：美股股票期权权利金通常按短期资本利得征税；高频滚动卖 Call 若频繁触发高价被叫走（Assignment），不仅打断长期持仓税率，还可能触发额外资本利得税。
4. **忽略除息提前指派**：在分红股上卖实值 Covered Call，除息日前夕被提前指派会直接剥夺你的股息收入，详见[期权实盘清算防坑卡](../../04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md)。

---

## 关联卡片

- [波动率风险溢价（VRP）与期权卖方](volatility-risk-premium.md)
- [期权偏度交易与尾部对冲](options-skew-and-tail-hedging.md)
- [铁鹰与日历价差策略](options-iron-condor-and-calendar.md)
- [期权实盘清算与爆仓防坑：OCC 自动行权、除息提前指派、Pin Risk 与 AM/PM 结算](../../04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md)
- [交易者的期权数学](../../01-foundations/options-math.md)
- [波动率曲面、远期方差与做市商 Gamma 流向](vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)
- [期权无套利平价深水区：Conversion/Reversal、Jelly Roll、Dividend Play 与 Box 融资](options-parity-conversion-jelly-roll-dividend-play-and-box-financing.md)
- [系统化期权供给端：JHEQX 季度领口展期、Covered-Call 与 Buffer ETF 的机械流及抢跑边界](systematic-option-supply-jheqx-collar-and-covered-call-etfs.md)
