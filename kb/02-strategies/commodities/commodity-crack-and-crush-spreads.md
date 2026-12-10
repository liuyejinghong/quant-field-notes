---
id: strat-commodity-crack-and-crush-spreads
title: "商品裂解价差 Crack Spread 与压榨价差 Crush Spread 统计套利"
domain: 02-strategies
subdomain: commodities
kind: strategy
markets: [commodities, futures]
tags: [commodities, crack-spread, crush-spread, stat-arb, processing-margin, cointegration]
evidence: peer-reviewed
sources:
  - "CME Group (2012). *Crack Spread Handbook* & *Soybean Crush Reference Guide.*"
  - "Girardi, G. (2015). *Cointegration and the Profitability of Crack Spread Trading.* Energy Economics."
  - "je-suis-tm/quant-trading: Oil Money project (Apache-2.0)"
updated: 2026-12-10
summary: "利用炼油厂原油-成品油（Crack）与大豆压榨厂大豆-豆粕豆油（Crush）的物理投入产出关系，捕捉加工利润偏离均衡后的均值回归。"
---

# 商品裂解价差 Crack Spread 与压榨价差 Crush Spread 统计套利

> **核心判断**：工业加工价差不是纯统计相关性游戏，而是受实体产能利用率、停机检修与库存物理约束锚定的“真实加工利润”；当利润极度高估或亏损时，产业套保与产能增减会强制把价差拉回均衡带。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 进阶 | 数日至数月 | 能源期货（WTI/RBOB/HO）、农产品期货（大豆 ZS/豆粕 ZM/豆油 ZL） |

## 核心机制与经济逻辑

商品跨品种套利（Inter-commodity Spread）中最具经济基本面支撑的两类是能源**裂解价差（Crack Spread）** 与农产品**压榨价差（Crush Spread）**：

- **物理化学转化约束**：1 桶原油经炼油厂催化裂解产出固定比例的汽油与取暖油（经典 `3:2:1` 配比：3 份原油产出 2 份汽油 + 1 份柴油/取暖油）；1 蒲式耳（60 磅）大豆经压榨产出约 44 磅豆粕（48% 蛋白）与 11 磅豆油（经典 `1:1:1` Board Crush）。
- **产业边际调节与套保流**：
  - 当加工利润远高于行业平均加工成本（如炼油利润极高）时，炼厂开足马力增产成品油并在期货盘面集中**卖出成品油、买入原油**锁定高额利润（做空 Crack Spread），压低价差；
  - 当利润跌破现金成本（负利润）时，炼厂/油厂被迫降负荷停产检修，成品供给收缩推升价差向成本线均值回归。

## 精确规则与数据需求

### 1. 标准计量单位换算与价差公式

1. **3:2:1 能源裂解价差（美元/桶）**：
   由于原油报价为“美元/桶”，RBOB 汽油（RB）与超低硫柴油（HO）报价为“美元/加仑”（1 桶 = 42 加仑）：
   $$\text{Crack}_{3:2:1} = \frac{2 \times (P_{\text{RB}} \times 42) + 1 \times (P_{\text{HO}} \times 42) - 3 \times P_{\text{WTI}}}{3}$$
2. **CBOT 大豆压榨价差（美分/蒲式耳）**：
   豆粕（ZM）报价为“美元/短吨”，豆油（ZL）报价为“美分/磅”，大豆（ZS）报价为“美分/蒲式耳”：
   $$\text{Board Crush} = (P_{\text{ZM}} \times 2.2) + (P_{\text{ZL}} \times 11) - P_{\text{ZS}} \times 0.01 \quad \text{(或按美分计价统一换算)}$$

### 2. 均值回归交易规则

- **季节性与协整标准化**：加工价差存在强烈季节性（如夏季驾车季汽油裂解走强、冬季取暖油走强）；需使用过去 $N$ 日（或同历史季节性分位）计算 z-score，避免把正常季节性走阔误判为套利机会。
- **开平仓**：当剔除季节性均值后的价差 z-score 突破 $\pm 2.0$ 且通过短期协整/ADF 平稳性检验时反向建仓（多成品/空原料，或反之），回归至 $\pm 0.5$ 附近平仓。
- **合约月份对齐**：必须严格对齐交割月逻辑（如买入 $T$ 月原油、卖出 $T+1$ 月成品油以匹配实际炼化周期，或统一锚定同月主力合约）。

### 3. 展期与执行微结构要点

- **交易所官方组合指令（Exchange-Listed Spreads）**：CME 等交易所为 `3:2:1 Crack` 与 `Soybean Crush` 提供原生多腿组合订单簿（Implied Spread Book），优先使用组合单成交以彻底消除腿间滑点（Legging Risk）并获得最高 70%–80% 的跨品种保证金冲抵。
- **季节性去周期基准**：可计算当期价差减去过去 5 年同一自然周均值的“季节性超额价差”，再做均值回归标准化，能明显减少在夏季驾驶高峰或北美收割季逆势抗单。

### 4. 数据需求

- 各腿期货分合约日线价格（严禁直接用复权连续价格算价差！必须使用**未复权的同期真实合约价格**计算绝对价差）、交易所组合保证金折扣参数。

## 失效方式与反面证据

- **使用连续复权价格导致虚假价差**：不同品种换月时间与展期跳空幅度不同，若直接用前复权/后复权序列相减，会产生与真实盘面完全无关的伪信号。
- **极端突发事件打破物理均衡**：例如飓风摧毁墨西哥湾炼油产能、地缘制裁或生物柴油政策突变，导致原油暴跌而成品油因炼能瓶颈暴涨，裂解价差可持续数月突破历史 99% 分位且不回归，逆势做空极易爆仓。
- **多腿滑点与保证金非对称上升**：三腿组合下单若采用市价单依次成交，腿间滑点（Legging Risk）显著；剧烈波动期交易所可能临时取消套利保证金优惠，引发资金链压力。

## 关联卡片

[商品期限结构套利](commodity-term-structure.md) · [商品基差动量](commodity-basis-momentum.md) · [配对交易](../equities/pairs-trading.md) · [期货换月与连续合约复权](futures-roll-and-continuous-contracts.md)

> [!CAUTION]
> 仅供学习与研究参考，不构成投资建议。跨品种价差回测必须基于未复权的实际同期合约价格构建。
