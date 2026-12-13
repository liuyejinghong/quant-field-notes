---
id: case-amaranth-2006
title: "案例尸检：Amaranth 2006（天然气跨期价差过度集中、误判波动率与平仓陷阱）"
domain: 07-postmortems-cases
subdomain: concentration
kind: case-study
markets: [commodities, futures]
tags: [postmortem, concentration, calendar-spread, liquidity-trap, risk-management, commodities]
evidence: empirical
sources:
  - "Chincarini, L. B. (2007): The Amaranth Debacle: Failure of Risk Management or Failure of Regulation? (Journal of Alternative Investments)"
  - "U.S. Senate Permanent Subcommittee on Investigations (2007): Excessive Speculation in the Natural Gas Market"
updated: 2026-12-10
summary: "2006 年 9 月 Amaranth Advisors 因单名交易员在冬季/非冬季天然气跨期价差上押注过高且占市场未平仓量逾半，遭遇价差逆向走阔与清仓无人接盘，两周亏损 66 亿美元清盘。"
---

# 案例尸检：Amaranth 2006（天然气跨期价差过度集中、误判波动率与平仓陷阱）

> **核心判断**：跨期价差（Calendar Spread）绝非低风险“无方向套利”；当你的持仓规模占到远期合约未平仓量（OI）的相当比例时，**你已经不再是流动性接受者，而是被所有对手盘围猎的唯一大象**。

---

## 1. 事故经过与关键数据

- **背景与规模**：Amaranth Advisors 是一家管理约 **90 亿美元**的多策略对冲基金。旗下首席能源交易员 Brian Hunter 在 2005 年飓风卡特里娜期间做多天然气大赚，随后将巨额资金集中押注于 **NYMEX 与 ICE 天然气跨期价差**（主要是做多冬季合约如 3 月份、做空非冬季合约如 4 月份，赌冬季供暖需求推高近远月价差）。
- **持仓集中度**：到 2006 年夏，Amaranth 在部分冬季-非冬季天然气价差上的持仓高达 **数万至十万余手期货等价头寸**，占 NYMEX 部分月度合约总未平仓量（Open Interest）的 **40%–70%**，甚至需要通过场外 ICE 平台规避交易所持仓限额。
- **崩盘过程（2006 年 9 月）**：
  - 9 月初由于当年北美气候温和且天然气库存创历史新高，冬夏价差并未如期走阔反而急剧收窄。
  - 9 月 14 日起单周亏损超 **20 亿美元**，引发 NYMEX/摩根大通巨额追保。
  - 9 月 18 日被迫向投行折价转让头寸时遭遇对手方趁火打劫，最终两周累计亏损 **66 亿美元**（基金净值暴跌超 65%），随即宣布清盘。

| 致命错误 | 表象假象 | 真实风险实质 |
|---|---|---|
| 押注冬夏跨期价差 | 平时日波动率远低于单边期货 | 季节性与库存反转时价差波动放大 5–10 倍 |
| 持仓占 OI 40%–70% | 账面 Mark-to-Market 浮盈巨大 | 远月浅池无人接盘，平仓滑点吞噬全部本金 |
| 借道场外 ICE 绕开限额 | 单一交易所报表看起来合规 | 全市场合并敞口严重超标，追保同步引爆 |

---

## 2. 根因解剖

### 2.1 把“历史季节性价差”当作低波动低风险敞口
传统 VaR 模型看到的是天然气冬/夏价差在平常年份的日波动率远低于单边期货，从而允许交易员把名义杠杆放大到惊人的地步。但商品跨期价差的尾部波动具有极强的**状态切换（Regime Shift）** 特征，一旦库存周期与天气预期反转，价差波动率可在几天内放大 5–10 倍。

### 2.2 持仓超过市场可承受容量（流动性陷阱）
Amaranth 犯的最大错误是**在远月、流动性极差的合约上持有绝对主导仓位**。平时账面浮盈看起来很美（Mark-to-Market 虚胖），但一旦需要砍仓，市场上没有任何自然多头能接下占 OI 50% 以上的巨单；知情的对手盘甚至反手打压价差，逼迫 Amaranth 在更差的价格上被迫割肉。

### 2.3 治理失灵：明星交易员凌驾于独立风控之上
Brian Hunter 在 2005 年为基金贡献了超半数利润，导致公司风控部门对其仓位集中度、跨交易所总敞口（NYMEX + ICE 合并计算）的预警形同虚设。资金分配严重向单一策略、单一品种、单一交易员倾斜，彻底丧失了“多策略分散”的初衷。

### 2.4 对手方趁火打劫的“捕食性流动性”（Predatory Liquidity）
当全市场猜出 Amaranth 面临巨额追保且无法按期交割时，潜在接盘方刻意压低远期冬夏价差报价，逼迫其以远低于公允理论值的极端折价割肉平仓。

---

## 3. 可迁移的工程与风控铁律

1. **仓位上限必须锚定品种未平仓量（OI）与日均成交量（ADV）**：任何策略在单一合约或价差上的名义敞口不得超过其 **20 日 ADV 的 5%–10%** 或 **OI 的 5%**；跨交易所头寸必须合并口径监控。
2. **用“平仓周期（Days to Liquidate）”修正净值与风险预算**：如果按最大安全市场占比需要 10 天以上才能平完的仓位，必须对其施加渐进式流动性惩罚因子，绝不能按 1 天 VaR 计提保证金。
3. **风控权限与盈利贡献物理隔离**：任何交易员或子策略哪怕过去三年夏普比率再高，只要触及单一因子/单一品种集中度硬红线，系统必须强制削减风险预算。
4. **识别“Mark-to-Market 纸面幻觉”**：在浅池子市场里自己不断加仓推高价差所产生的账面浮盈，本质上是不可变现的虚假利润。
5. **独立审计跨平台隐蔽集中度**：严禁通过切换场外平台（OTC / 替代交易所）规避主交易所持仓限额，全公司风控账本必须按底层商品与到期结构穿透合并。

---

## 关联卡片

- [仓位管理与风险平价](../05-risk-portfolio/kelly-criterion.md)
- [回撤与崩盘数学](../05-risk-portfolio/drawdown-circuit-breakers-and-exit.md)
- [案例尸检：LTCM 1998（高杠杆收敛套利与流动性枯竭）](case-ltcm-1998.md)
- [交易前纪律门禁与仓位检查表](../08-agent-workflows/pre-trade-discipline-gate.md)
- [案例尸检：大宗商品交割与逼空双极值（2020 WTI 负油价与 2022 LME 镍逼空撤单）](case-commodity-delivery-extremes-wti-negative-2020-and-lme-nickel-2022.md)
- [案例尸检：Archegos 2021（TRS 隐匿杠杆、多 PB 信息盲区与投行大宗火售囚徒困境）](case-archegos-2021-trs-hidden-leverage-and-pb-fire-sale.md)
