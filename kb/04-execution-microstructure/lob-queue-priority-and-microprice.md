---
id: exec-lob-queue-priority-and-microprice
title: "限价订单簿 LOB 机制、队列优先规则与微价格 Microprice"
domain: 04-execution-microstructure
subdomain: lob
kind: concept
markets: [crypto-perp, crypto-spot, equities, futures]
tags: [lob, orderbook, fifo, pro-rata, microprice, obi, microstructure]
evidence: peer-reviewed
sources:
  - "Sasha Stoikov (2018), The Micro-Price: A High-Frequency Estimator of Future Prices, Quantitative Finance"
  - "Martin D. Gould et al. (2013), Limit Order Books, Quantitative Finance"
  - "nkaz001/hftbacktest (MIT)"
updated: 2026-12-10
summary: "限价订单簿通过价格-时间（FIFO）或按比例（Pro-Rata）撮合排队订单；相比简单中间价，按盘口不平衡度加权的 Microprice 能更准确预测短期真实公允价格移动。"
---

# 限价订单簿 LOB 机制、队列优先规则与微价格 Microprice

> **核心判断**：在高频与做市尺度上，中间价（Mid-Price）是个充满噪声的离散跳变值。理解交易所撮合队列的**优先级规则**与基于盘口不平衡度的 **Microprice**，是判断被动限价单能否先于逆向选择成交的底层前提。

---

## 1. 限价订单簿（LOB）撮合队列的两大规则

| 撮合规则 | 优先级排序逻辑 | 代表市场 | 对做市与挂单的实战含义 |
| :--- | :--- | :--- | :--- |
| **Price-Time (FIFO)** | 价格最优者优先；同价位按**挂单时间戳**先后排队 | 绝大多数股票、加密 CEX、股指期货 | **速度决定一切**：改小订单数量通常保住队列位置，加量或改价则立刻丧失队头位置，被踢到队尾 |
| **Pro-Rata（按比例分配）** | 价格最优者优先；同价位按**挂单量占比**同时分配成交额 | 短期利率期货（SOFR/Euribor）、部分期权交易所 | **诱发“虚增挂单量”（Over-Sizing）**：做市商故意挂出远超目标仓位的巨单抢占更高成交比例，一旦成交超额再立刻撤单 |

- **混合机制（FIFO + Top Order / LMM）**：部分期货市场把第一笔单或指定做市商（Lead Market Maker）置顶，剩余部分再按 Pro-Rata 分配。

---

## 2. 从 Mid-Price 到 Microprice

- **简单中间价（Mid-Price）的缺陷**：$P_{\text{mid}} = \frac{P_a + P_b}{2}$ 完全忽略了买一量 $Q_b$ 与卖一量 $Q_a$ 的严重不对称。当买一挂了 500 手而卖一只有 1 手时，下一跳极可能向上吃掉卖一。
- **加权中间价（Weighted Mid / OBI 近似）**：
  $$P_{\text{wmid}} = \frac{Q_a P_b + Q_b P_a}{Q_a + Q_b} = P_{\text{mid}} + \frac{S}{2} \cdot \underbrace{\frac{Q_b - Q_a}{Q_b + Q_a}}_{\text{OBI}}$$
  其中 $S = P_a - P_b$ 为买卖价差，当 $Q_b \gg Q_a$ 时价格向卖一 $P_a$ 靠拢。
- **Stoikov Microprice（2018）的改进**：简单加权中间价在最小变动价位（Tick Size）较大或存在高撤单噪声时仍不是鞅（Martingale）。Stoikov 将 **价差 $S$** 与 **盘口不平衡度 $I = \frac{Q_b}{Q_b + Q_a}$** 联合建模为离散状态马尔可夫链，定义 Microprice 为未来中间价的条件期望极限：
  $$P_{\text{micro}} = P_{\text{mid}} + g(I, S)$$
  其中调整项 $g(I, S)$ 由历史数据标定状态转移矩阵求得，天然具备**无偏鞅性质**且在 Tick 跳变前提前给出连续方向信号。

---

## 3. 实战落地要点

1. **避免无谓重置队列**：在 FIFO 市场做市时，若仅需微调挂单数量，使用 `Amend/Modify` 减量接口而非 `Cancel + New`，以保留宝贵的队头优先权。
2. **用 Microprice 替代 Mid-Price 作基准**：计算盘口公允价、库存估值与逆向选择保护（Skew / Cancel 阈值）时，优先采用校准后的 Microprice。
3. **警惕盘口欺诈（Spoofing）干扰**：大单虚挂会短暂扭曲瞬时 OBI，实战需结合过去数秒的挂单存活率或成交流（Trade Imbalance）对原始 $Q_b, Q_a$ 做衰减加权。
4. **Tick Size 与相对价差分层**：在 Tick Size 较大（Large-Tick，买卖价差长期锁定 1 Tick）的品种上，队列位置价值极高且 OBI 预测力强；在 Small-Tick 品种上，价格跳变频繁，重挂逻辑应更侧重快速跟随而非死守队头。

---

## 失效方式与常见陷阱

- **在 Pro-Rata 市场沿用 FIFO 挂单逻辑**：只挂自己想成交的小单，结果在巨量虚单挤压下几乎永远拿不到成交额（完整 CME Algorithm K 7 步分配、超额挂单博弈与 FIFO Exception 穿透冰山单规则见 [Pro-Rata 撮合与超额挂单博弈](pro-rata-matching-overquoting-and-queue-games.md)）。
- **在极薄盘口直接用原始 $Q_b/Q_a$ 算 Microprice**：山寨币或盘前时段一档只有零星散单，一笔普通撤单就会让加权价剧烈抖动，引发做市商自我踩踏。
- **忽视隐藏单（Iceberg Orders）对可见深度的干扰**：盘口一档只显示 10 手，实际背后藏着 500 手冰山买单，导致纯靠可见深度算出的 OBI 严重失真。
- **跨交易所混用队列位置直觉**：部分场外或混合撮合场所支持内部撮合优先（Internalization），盘口可见深度并不代表真实成交先后顺序。

---

## 关联卡片

- [高频回测中的概率队列位置与双边延迟建模](queue-position-and-latency-modeling.md)
- [Maker-First 被动执行与逆向选择控制](maker-first-and-adverse-selection.md)
- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜](avellaneda-stoikov-and-glft-mm.md)
- [交易成本分析 TCA 四项拆解](slippage-decomposition-tca.md)
- [美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计](us-equity-order-routing-pfof-and-internalization.md)
- [整数关口止损簇与真假突破盘口辨别：补单率、OFI 衰减与 OI 分解](round-number-clustering-and-breakout-orderflow-discrimination.md)
- [Pro-Rata 撮合、超额挂单博弈与一跳市场队列控制](pro-rata-matching-overquoting-and-queue-games.md)
- [隐含订单与多腿订单簿微结构：CME 隐含引擎、美股期权 COB 与加密组合簿](implied-orders-and-multi-leg-orderbook-microstructure.md)
- [高频市场操纵的微观足迹与防御：Spoofing、Layering、Quote Stuffing、Momentum Ignition 及加密跨市场红线](spoofing-layering-quote-stuffing-and-defense.md)
- [做市引擎在线校准、队列价值与内部化带：强度拟合、改单迟滞与跨所对冲](mm-online-calibration-queue-value-and-internalization.md)
- [L3/MBO 原生冰山单检测、合成冰山删失与价位被动吸收统计量](l3-mbo-iceberg-detection-and-passive-absorption.md)
