---
id: exec-slippage-decomposition-tca
title: "交易成本分析 TCA：价差、延迟、市场冲击与逆向选择四项拆解"
domain: 04-execution-microstructure
subdomain: tca
kind: checklist
markets: [equities, futures, crypto-perp, crypto-spot]
tags: [tca, slippage, implementation-shortfall, adverse-selection, execution, fees]
evidence: empirical
sources:
  - "André F. Perold (1988), The Implementation Shortfall, Journal of Portfolio Management"
  - "Empirical execution TCA decomposition practices"
updated: 2026-12-10
summary: "把实盘滑点笼统归结为“滑点太大”无法指导优化；标准 TCA 将实施缺口拆解为显性费用、延迟漂移、市场冲击与逆向选择四项，精准定位执行损耗的真正源头。"
---

# 交易成本分析 TCA：价差、延迟、市场冲击与逆向选择四项拆解

> **核心判断**：如果不知道滑点到底亏在**等太久错过价格（延迟/机会成本）**，还是亏在**一笔吃穿盘口（冲击）**，抑或是亏在**限价单专在不利时刻成交（逆向选择）**，任何执行优化都是盲人摸象。TCA（Transaction Cost Analysis）就是执行层的法医验尸报告。

---

## 1. 实施缺口（Implementation Shortfall, IS）四项拆解

以策略产生信号的瞬间中间价 $P_{\text{decision}}$（到达价 Arrival Price）为基准，假设买入方向（卖出方向符号取反），总执行成本拆解为：

$$\text{IS}_{\text{total}} = \underbrace{\text{Fees}}_{\text{显性费率}} + \underbrace{(P_{\text{submit}} - P_{\text{decision}})}_{\text{1. 信号与路由延迟}} + \underbrace{(P_{\text{fill}} - P_{\text{submit}})}_{\text{2. 盘口价差与即时冲击}} + \underbrace{\text{Opportunity Cost}}_{\text{3. 漏单/撤单机会成本}}$$

对已成交的被动 Maker 单，还需额外监控 **4. 成交后标价漂移（Post-Fill Markout / 逆向选择）**：

$$\text{Markout}(\Delta t) = \text{Side} \cdot \frac{P_{\text{mid}}(t_{\text{fill}} + \Delta t) - P_{\text{fill}}}{P_{\text{fill}}}, \qquad \Delta t \in \{1\text{s}, 5\text{s}, 30\text{s}, 5\text{m}\}$$

- 若 Maker 单成交后 5 秒/30 秒平均 Markout 显著为负（比如 `-4 bps`），说明省下了 `2 bps` 手续费却被毒流反向扫了 `4 bps`，净执行反而亏 `2 bps`。

---

## 2. 实盘 TCA 例行检查清单

- [ ] **基准价记录（Decision Price Capture）**：策略发出意图时必须把当前盘口 BBO/Mid-Price 写入订单日志，严禁事后用成交价反推。
- [ ] **按订单类型分桶统计**：严禁把**常规开平仓**、**止盈**与**保护性止损（`STOP_MARKET`）** 混在一起算平均滑点；必须分桶输出各自的平均 IS（bps）与 P95 尾部滑点。
- [ ] **Maker 实现率与追价惩罚审计**：统计被动挂单在超时未成交后被迫市价追单的比例；若超时追单占比过高且追单滑点巨大，说明超时阈值或挂单档位设置失当。
- [ ] **分时段与分币种热力图**：检查异常滑点是否集中于特定整点（如美股开盘、整点资金费率切换）或深度最薄的尾部小币种。

---

## 3. 诊断结果对应的调优动作

| TCA 异常表现 | 根因定位 | 对应优化动作 |
| :--- | :--- | :--- |
| $P_{\text{submit}} - P_{\text{decision}}$ 偏大 | 行情/算力/网络延迟过高 | 精简信号前置计算、缩短通信链路或改用同机房部署 |
| $P_{\text{fill}} - P_{\text{submit}}$ 偏大 | 单笔吃穿多档盘口 | 拆小单量、接入 TWAP/POV 或改用受控 Maker-First |
| Maker Markout 长期显著为负 | 挂单被知情毒流反复收割 | 缩短重挂间隔、叠加 Microprice/VPIN 保护或主动撤单 |
| 机会成本（未成交踏空）极大 | 限价单挂得太深或追价上限过窄 | 放宽 `max_chase_bps`、缩短超时时间或改贴盘口一档挂单 |

---

## 4. 失效方式与常见陷阱

- **用当日 VWAP 作唯一基准却忽视信号衰减**：对于短周期动量策略，信号发出后价格本来就会朝目标方向移动；若等半天再按低价成交，看似跑赢 VWAP，实则只抓住了最弱的反转失败单。
- **只看平均滑点不看 P95/P99 极端滑点**：策略 99% 的交易滑点只有 1 bp，但 1% 的极端止损滑点高达 150 bps，足以抹平全年微利。
- **未区分资金规模变化对滑点的非线性影响**：把小资金时期的 TCA 均值线性外推到大资金阶段，忽略了市场冲击随体量平方根扩大的事实。
- **漏记撤单未成交的机会成本**：只统计已成交订单的费用与价差，把没成交导致踏空大行情的那部分损失完全排除在 TCA 之外，导致被动挂单看似永远优于市价单。

---

## 关联卡片

- [Maker-First 被动执行与逆向选择控制](maker-first-and-adverse-selection.md)
- [实盘与回测偏差的系统排查手册](../03-backtesting-validation/live-backtest-discrepancy-debugging.md)
- [交易亏钱法医级诊断手册](../03-backtesting-validation/trade-loss-forensics.md)
- [知情交易概率 PIN/VPIN 与订单流毒性预警](vpin-and-order-flow-toxicity.md)
