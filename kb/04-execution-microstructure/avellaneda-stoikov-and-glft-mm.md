---
id: exec-avellaneda-stoikov-and-glft-mm
title: "做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价"
domain: 04-execution-microstructure
subdomain: market-making
kind: concept
markets: [crypto-perp, crypto-spot, futures, equities]
tags: [market-making, avellaneda-stoikov, glft, inventory-risk, reservation-price, spread]
evidence: peer-reviewed
sources:
  - "Marco Avellaneda & Sasha Stoikov (2008), High-frequency trading in a limit order book, Quantitative Finance"
  - "Olivier Guéant, Charles-Albert Lehalle & Joaquin Fernandez-Tapia (2013), Dealing with the Inventory Risk, SIAM J. Finan. Math."
  - "nkaz001/hftbacktest (MIT)"
updated: 2026-12-10
summary: "做市商的核心矛盾是赚取买卖价差与承担单边库存暴露之间的权衡；Avellaneda-Stoikov 与 GLFT 通过保留价格（Reservation Price）动态偏斜双边报价，在最优价差下主动消化库存风险。"
---

# 做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价

> **核心判断**：做市绝不是在中间价上下固定加减 1 个 Tick 挂单——在单边趋势行情下，固定对称报价会让你不断接到下跌时的多单，最终满仓逆势爆仓。**Avellaneda-Stoikov（AS）** 与 **GLFT** 的核心贡献，就是用解析解告诉你**如何根据当前库存 $q$ 与波动率 $\sigma$ 同步移动报价中心并调整价差**。

---

## 1. Avellaneda-Stoikov (2008) 经典双步框架

在有限时间窗口 $[0, T]$ 内，假设中间价服从布朗运动 $dS_t = \sigma dW_t$，市价单到达强度随挂单深度 $\delta$ 呈指数衰减 $\lambda(\delta) = A e^{-k\delta}$，做市商最大化期望指数效用 $-\mathbb{E}[e^{-\gamma W_T}]$：

1. **保留价格（Reservation Price, $r$）**：做市商对当前持仓 $q$（多头为正，空头为负）的心理无差异估值：
   $$r(s, q, t) = s - q \cdot \gamma \sigma^2 (T - t)$$
   - 当持有净多头 $q > 0$ 时，$r < s$，**整体报价下移**：买单挂得更远（不想再买），卖单挂得更近甚至贴近盘口（急于卖出降库存）。
2. **最优双边价差（Optimal Spread, $\delta^a + \delta^b$）**：
   $$\delta^a + \delta^b = \gamma \sigma^2 (T - t) + \frac{2}{\gamma} \ln\left(1 + \frac{\gamma}{k}\right)$$
   - $\gamma$（风险厌恶系数）越大或波动率 $\sigma$ 越高，价差自动拉宽以补偿库存风险；$k$（订单簿弹性/深度）越大，价差收窄以抢夺成交。

---

## 2. GLFT 模型（2013）的工程化突破

AS 模型假设存在固定的收尾时刻 $T$（适合美股日内收盘清仓），在 **24/7 永续合约**等无限期市场中 $T - t$ 无法定义。**GLFT（Guéant-Lehalle-Fernandez-Tapia）** 做了两项关键改进：

1. **稳态渐近解（消除 $T-t$ 依赖）**：在无穷时间域加上最大库存约束 $|q| \le Q_{\max}$，给出不依赖剩余时间的稳态报价偏移与半价差解析公式：
   $$c_1 = \frac{1}{\xi \Delta} \ln\left(1 + \frac{\xi \Delta}{k}\right), \qquad c_2 = \sqrt{\frac{\gamma}{2 A k \Delta} \left(1 + \frac{\xi \Delta}{k}\right)^{\frac{k}{\xi \Delta} + 1}}$$
   从而买/卖报价深度直接随库存线性偏斜（再叠加 $Q_{\max}$ 边界保护）。
2. **硬库存截断（Inventory Caps）**：当 $q \to Q_{\max}$ 时，单边停止挂买单（`bid_qty = 0`），只保留卖单减仓，从数学上杜绝无限接飞刀。

---

## 3. 实战落地与价格保护增强

- **用短期公允价替代原始 $s$**：将公式中的 $s$ 替换为 Microprice 或融入短期 Alpha 预测值 $\hat{\mu}$，避免在明显的单边毒流下傻傻挂在反向一侧。
- **波动率与到达率在线标定**：$\sigma$ 用最近数分钟已实现波动率（或 Parkinson/Garman-Klass 估计）；$A, k$ 需按近期逐笔成交深度统计定期重标定。
- **极值保护（Price Protection）**：报价必须受限于盘口 Tick 精度与最小盈利价差（必须覆盖手续费率与预期逆向选择成本），遇波动率剧烈跳升或单边剧烈失衡时触发暂停报价（Quoting Halt）。
- **多档阶梯挂单（Multi-Level Layering）**：大资金做市时不可把全部额度压在最前档，可按 GLFT 中心向外延展 2–4 档分层挂单，兼顾被动成交率与深层尾部防插针。
- **网格是 AS / GLFT 的退化形式**：固定价差、保留价 $r$ 不随库存 $q$ 偏斜（即 $\gamma \to 0$ 且无 $Q_{\max}$ 截断）的多层挂单就是一张网格；它放弃了 AS/GLFT 最核心的库存偏斜与硬库存上限，所以在单边行情里必然满仓逆势。把网格当独立“圣杯”之前先问：为什么不做偏斜？见[网格交易卡](../02-strategies/crypto/crypto-grid-trading.md)。

---

## 失效方式与常见陷阱

- **照搬文献公式却忽略手续费与返佣**：若交易所 Maker 费率为正（而非负返佣），当 $2/k$ 算出的最优半价差小于双边手续费时，做市每成交一笔都在稳定亏损。
- **毒流冲击下未做逆向选择惩罚**：AS/GLFT 假设价格变化与市价单到达独立；实盘中大单扫盘往往伴随后续价格永久移动（Alpha 毒流），此时仅靠线性库存偏斜来不及逃跑，必须叠加 VPIN/毒性熔断。
- **固定 $\gamma$ 跨品种硬套**：高波动山寨币与低波动稳定币对的波动率相差十倍以上，未按波动率量纲自适应缩放 $\gamma$ 会导致要么价差宽到完全不成交、要么库存失控。
- **把无界算术布朗运动硬套到 $[0, 1]$ 有界二元合约**：预测市场或二元期权存在硬边界与到期 $0/1$ 跳跃，算术扩散会在边界报出非法价格且低估临近结算的跳跃风险，须改用 logit 空间与三资产库存框架（见 [预测市场 CLOB 做市](../02-strategies/market-microstructure/prediction-market-clob-market-making.md)）。

---

## 关联卡片

- [限价订单簿 LOB 机制、队列优先规则与微价格 Microprice](lob-queue-priority-and-microprice.md)
- [高频回测中的概率队列位置与双边延迟建模](queue-position-and-latency-modeling.md)
- [预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计](../02-strategies/market-microstructure/prediction-market-clob-market-making.md)
- [知情交易概率 PIN/VPIN 与订单流毒性预警](vpin-and-order-flow-toxicity.md)
- [网格交易与马丁格尔的数学本质](../02-strategies/crypto/crypto-grid-trading.md)
- [交易者三分法、零和对手方经济学与做市商价差分解（Harris 框架）](trader-taxonomy-zero-sum-and-dealer-spread-economics.md)
