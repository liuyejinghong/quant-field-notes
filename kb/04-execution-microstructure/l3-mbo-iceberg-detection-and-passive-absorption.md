---
id: exec-l3-mbo-iceberg-detection-and-passive-absorption
title: "L3/MBO 原生冰山单检测、合成冰山删失与价位被动吸收统计量"
domain: 04-execution-microstructure
subdomain: order-flow
kind: concept
markets: [futures, equities, crypto-perp]
tags: [l3, mbo, iceberg, order-flow, passive-absorption, hidden-liquidity, microstructure]
evidence: peer-reviewed
sources:
  - "dxFeed Research (2019), CME Iceberg Order Detection and Prediction, arXiv:1909.09495, https://arxiv.org/abs/1909.09495"
  - "Bessembinder, H., Panayides, M. & Venkataraman, K. (2009), Hidden liquidity: An analysis of order exposure strategies in electronic stock markets, Journal of Financial Economics, 94(3), 361-383, https://cpb-us-w2.wpmucdn.com/people.smu.edu/dist/6/414/files/2015/09/BPV.JFE2009.pdf"
  - "De Winne, R. & D'Hondt, C. (2007), Hide-and-Seek in the Market: Placing and Detecting Hidden Orders, Review of Finance, 11(4), 663-692, https://academic.oup.com/rof/article-abstract/11/4/663/1610393"
updated: 2026-12-19
summary: "基于 CME MDP 3.0 持久 OrderID 可确定性检测原生冰山单并反推峰值规模；合成冰山逾半在完全成交前撤单造成删失；价位被动吸收统计量刻画主动吃单被隐藏/补单原地消化，但冰山不等于知情毒流。"
---

# L3/MBO 原生冰山单检测、合成冰山删失与价位被动吸收统计量

> **核心判断**：冰山单研究必须区分**对手盘检测视角**与己方下单视角：只有带持久 `OrderID` 的 L3/MBO 行情才能确定性检测原生冰山单并反推峰值规模；合成冰山单有超过半数在完全成交前撤单，导致总量预测被右删失；而“看到冰山”并不等于“主力知情方向 Alpha”，交易所冰山多数是机构耐心拆单工具。

## 1. 原生冰山单的确定性触发与峰值反推

在 CME MDP 3.0 等逐笔 MBO 行情中，交易所托管的原生冰山单在每次隐藏分片刷新时保留**完全相同**的 `OrderID`。设某活跃 `OrderID` 当前可见余量为 $V_{\text{rest}}$，已知峰值规模为 $V_{\text{peak}}$，单笔主动吃单与其成交量为 $V_T$：

- **触发判据**：若 $V_T > V_{\text{rest}}$（单笔成交击穿当前可见量），或该 `OrderID` 在可见量归零后于同一价位立刻以相同 `OrderID` 重新出现，即可确定性标记为原生冰山单；
- **可见残余量（带 $V_{\text{rest}}$ 的完整分段式）**：
  - 当 $V_T < V_{\text{rest}}$ 时，尚未击穿当前可见余量，$V_L = V_{\text{rest}} - V_T$；
  - 当 $V_T \ge V_{\text{rest}}$ 时，击穿并触发一次刷新，$V_L = V_{\text{peak}} - \big((V_T - V_{\text{rest}}) \bmod V_{\text{peak}}\big)$（模为 0 时取 $V_{\text{peak}}$）；
  - 简化式 $V_{\text{peak}} - (V_T \bmod V_{\text{peak}})$ 仅在 $V_{\text{rest}} = V_{\text{peak}}$ 时成立，非满储备时不能直接套用。
- **峰值规模反推（限单次刷新且储备充足）**：若盘中击穿刷新后新挂可见量为 $V_{\text{new}}$，且刷新前可见余量 $V_{\text{rest}}$ 被成交量 $V_T$ 消耗，则单次刷新对应的峰值规模为

$$V_{\text{peak}} = V_{\text{new}} + \left(V_T - V_{\text{rest}}\right)$$

该反推严格限定为**单次刷新且储备充足**，即 $0 \le V_T - V_{\text{rest}} < V_{\text{peak}}$；若区间内发生多次刷新或 $V_T - V_{\text{rest}} \ge V_{\text{peak}}$，线性反推不再成立。

数值算例：

| 场景 | 参数 | 结果 |
| :--- | :--- | :--- |
| 部分消耗（未击穿） | $V_{\text{peak}} = 100$，$V_{\text{rest}} = 100$，$V_T = 30$ | $V_T < V_{\text{rest}}$，$V_L = V_{\text{rest}} - V_T = 70$ |
| 跨周期消耗（击穿刷新） | $V_{\text{peak}} = 100$，$V_{\text{rest}} = 100$，$V_T = 130$ | $(V_T - V_{\text{rest}}) \bmod 100 = 30$，$V_L = 100 - 30 = 70$ |
| 非满储备刷新 | $V_{\text{peak}} = 100$，$V_{\text{rest}} = 20$，$V_T = 50$ | $(50 - 20) \bmod 100 = 30$，$V_L = 100 - 30 = 70$（简化式会误得 50） |
| 整除边界 | $V_{\text{peak}} = 100$，$V_{\text{rest}} = 100$，$V_T = 200$ | $(200 - 100) \bmod 100 = 0$，按模为 0 取 $V_L = V_{\text{peak}} = 100$ |
| 刷新反推 | $V_{\text{rest}} = 20$，$V_T = 50$，$V_{\text{new}} = 70$ | $V_{\text{peak}} = 70 + (50 - 20) = 100$（$0 \le 30 < 100$ 满足单次刷新前提） |

**事件顺序约束**：只有先观测到“可见量清空 → 主动吃单成交 → 同一 `OrderID` 同价位重新挂出”才能标记原生冰山刷新；先补单后成交或 `OrderID` 改变不构成原生冰山证据。

## 2. 合成冰山单、撤单删失与检测边界

客户端算法拆单生成的合成冰山单每次刷新都会分配**新 `OrderID`**，必须在微小时间窗内对同价位“吃单清空 → 同量级新挂单补充”构建概率链；dxFeed Research (2019) 实证指出（样本为 `ESU19` 单周，2019-06-14 至 06-21），**超过 50% 的合成冰山单在完全成交前被撤销**，因此总量预测天然存在删失/未完成样本偏误，模型必须纳入撤销分支而非只拟合完成成交的冰山。仅提供聚合增量的 L2 行情（如多数加密 CEX 的标准深度流）没有持久 `OrderID`，无法直接套用原生检测公式。

## 3. 价位级被动吸收统计量

在时间窗 $[t-W, t]$ 内，记关键价位 $p^*$ 处主动买卖净成交量为 $\text{NetAgg}(p^*, W)$（手），价格穿越该档位的位移为 $\Delta P$（价格变动量，公式中再除以 $\text{tick}$ 换算为 tick 数），盘口补单总量为 $V_{\text{refill}}(p^*, W)$，初始挂单量为 $Q_{\text{init}}(p^*)$。以下 $\text{Absorb}$ 为**本卡构造的工程启发式指标**（author-derived），并非文献标准估计量：

$$\text{Absorb}(p^*, W) = \frac{\left\lvert \text{NetAgg}(p^*, W) \right\rvert}{1 + \left\lvert \Delta P / \text{tick} \right\rvert} \cdot \frac{V_{\text{refill}}(p^*, W)}{\max\!\left(1,\, Q_{\text{init}}(p^*)\right)}$$

算例：$\text{NetAgg} = 600$，$V_{\text{refill}} = 300$，$Q_{\text{init}} = 50$：

- 价格未推进（$\Delta P = 0$）：$\text{Absorb} = 600/1 \times 300/50 = 3600$；
- 价格推进 2 ticks（$\Delta P / \text{tick} = 2$）：$\text{Absorb} = 600/3 \times 6 = 1200$；
- $Q_{\text{init}} = 0$ 时由 $\max(1, \cdot)$ 护住，不除零。

方向与含义：吸收强度衡量主动吃单被原位补单/隐藏单消化而价格未推进的程度；价格推进越多分母越大，读数越弱。该指标带“手”量纲，跨品种比较前须除以窗口成交量归一化。

## 4. 隐藏单的事前可预测性与方向含义

Bessembinder, Panayides & Venkataraman (2009) 基于 Euronext-Paris 100 只股票（2003 年 4 月；初始上市池 $N=1{,}109$）的完整订单簿发现：

- 冰山/隐藏订单占总挂单量约 44%；
- 隐藏订单成交概率更低、耗时更长，但降低执行成本；
- 其 H-Score 说明隐藏深度可基于可观测盘口属性做事前预测，但只是**不完美**预测；
- 关键方向：**点差宽（逆向选择高）时交易者更倾向隐藏，而临近收盘时更倾向暴露**。

De Winne & D'Hondt (2007) 的 Euronext-Paris 实证进一步表明：当盘口暴露隐藏冰山深度时，对手方反应显示市场**并不必然把冰山单视为知情毒流**；深度改善带来的流动性红利可能超过逆向选择风险。因此冰山检测更适合作为执行/流动性状态特征，而非独立的单边方向信号。

## 5. 失效方式与反面证据

1. **L2 聚合增量无法套用原生检测**：没有持久 `OrderID` 就无法确认同一订单刷新，只能做概率启发式，混淆普通做市商补单与冰山。
2. **合成冰山撤单删失**：超过 50% 的合成冰山在完全成交前撤销；只统计成交完成样本会系统性高估冰山持续供给与吸收能力。
3. **通道时序错位与刷单伪 `refills`**：WebSocket 多通道（深度增量 vs 逐笔成交）到达乱序或做市商高频撤挂同价位，会产生虚假补单计数，把普通报价抖动误判为冰山。
4. **把冰山误判为知情毒流**：De Winne & D'Hondt (2007) 直接反驳“见冰山必有主力拉盘/砸盘”的单一归因；冰山背后大概率是机构耐心执行母单，方向信息不稳定。
5. **吸收统计量跨品种直接比较**：未除以窗口成交量归一化时，不同价格与合约乘数下的读数不可比；$Q_{\text{init}}$ 极小或为 0 会放大比率，需保留 $\max(1,\cdot)$ 并设最小挂单阈值。

## 关联卡片

- [EMS 父子单状态机、冰山与崩溃恢复](ems-parent-child-fsm-iceberg-and-crash-resumption.md)
- [成交量分布 Volume Profile（POC/VA）与 Footprint 足迹图微结构](../09-indicators-factors/volume-profile-and-footprint-microstructure.md)
- [主动买卖差 Delta、累积成交量差 CVD 与背离陷阱](../09-indicators-factors/cvd-and-order-flow-delta.md)
- [LOB 队列优先级与 Microprice](lob-queue-priority-and-microprice.md)
- [Maker-First 被动限价执行与逆向选择](maker-first-and-adverse-selection.md)
- [幌骗、分层挂单与报价填充防御](spoofing-layering-quote-stuffing-and-defense.md)
- [Markout 与逆向选择审计](markout-and-adverse-selection-audit.md)
- [高频回测中的概率队列位置与双边延迟建模](queue-position-and-latency-modeling.md)
- [行情数据过滤链 L0–L3 与 SIP/直连经济学](../06-research-systems/hft-market-data-hierarchy-sip-direct-feeds-and-source-economics.md)
