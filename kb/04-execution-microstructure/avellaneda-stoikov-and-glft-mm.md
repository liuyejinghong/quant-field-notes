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
  - "Álvaro Cartea, Sebastian Jaimungal & José Penalva (2015), Algorithmic and High-Frequency Trading, Cambridge University Press, Ch. 10 (Short-Term Alpha & Running Inventory Penalty)"
  - "Olivier Guéant (2017), Optimal market making, Applied Mathematical Finance, 24(2), 112-154, DOI 10.1080/1350486X.2017.1342552"
  - "Luciano Campi & Diego Zabaljauregui (2020), Optimal market making under partial information with general intensities, Applied Mathematical Finance, 27(1-2), 1-45"
  - "nkaz001/hftbacktest (MIT)"
updated: 2026-12-19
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
3. **一般强度与部分信息扩展**：Guéant (2017) 把最优做市推广到一般单调递减成交强度函数与显式库存约束，不再依赖 $\lambda(\delta)=Ae^{-k\delta}$ 的指数特例；Campi & Zabaljauregui (2020) 进一步处理强度不可直接观测、存在隐状态/体制切换时的部分信息随机滤波与最优控制。两者偏理论证明与降维假设，实盘引擎须做离散近似并考虑参数估计方差；$(A,k)$ 在线校准与队列价值改单迟滞带见[做市引擎在线校准、队列价值与内部化带](mm-online-calibration-queue-value-and-internalization.md)。

---

## 3. Cartea–Jaimungal–Penalva (2015)：短时 alpha 与运行库存惩罚

前两节都隐含「中间价无漂移」。Cartea, Jaimungal & Penalva 的 *Algorithmic and High-Frequency Trading*（Cambridge University Press）第 10 章把**方向性预测显式写进做市目标**，从而把「库存偏斜」与「alpha 偏斜」拆成两个独立可调的项。为避免与 alpha 符号 $\alpha_t$ 冲突，终端清算惩罚系数记作 $a_{\text{term}}$。

**状态方程与成交强度**：短期 alpha $\alpha_t$ 服从均值回复过程（$\zeta > 0$，而非永久漂移），中间价漂移等于常数 $\nu$ 加上当前 alpha：

$$dS_t = (\nu + \alpha_t)\,dt + \sigma\,dW_t, \qquad d\alpha_t = -\zeta\,\alpha_t\,dt + \eta\,dB_t$$

成交强度沿用指数形式 $\lambda^{a,b}(\delta) = A e^{-k\delta}$（深度越远越难成交），有限时域目标函数为（积分哑变量记作 $u$ 以区别于中间价状态 $s$）：

$$H(t, x, q, s, \alpha) = \sup_{\delta^b, \delta^a} \mathbb{E}_{t,x,q,s,\alpha}\!\left[X_T + Q_T S_T - a_{\text{term}} Q_T^2 - \int_t^T \phi Q_u^2\,du\right]$$

- $\phi \ge 0$ 是**运行库存惩罚**（running inventory penalty）：只要持仓非零，每一秒都在扣分，迫使策略把库存持续往零推，而不是拖到 $T$ 才清算；
- $a_{\text{term}} \ge 0$ 是**终端清算惩罚**：到期未平库存按二次成本结算；
- 两者都能替代硬性风险限额，同时保持 HJB 方程可解、报价仍为深度的解析或半解析解。

**最优报价的三部分分解**：按标准报价深度定义 $\delta^b = S_t - P^b$（买价低于中间价的距离）与 $\delta^a = P^a - S_t$（卖价高于中间价的距离），最优买/卖深度 $\delta^{b,a}_*$ 可读成三项之和（上符号对应买单 $b$，下符号对应卖单 $a$）：

$$\delta^{b,a}_* \;\approx\; \underbrace{\frac{1}{k}}_{\text{base liquidity}} \;\pm\; \underbrace{\bigl(\text{skew driven by } \phi \text{ and } q\bigr)}_{\text{inventory}} \;\mp\; \underbrace{\bigl(\text{shift driven by } \alpha_t\bigr)}_{\text{directional}}$$

- **基础项 $1/k$**：$k$ 是订单簿弹性（成交强度对挂单深度的敏感度），$1/k$ 是「离开盘口多远仍可能被吃」的自然尺度，与库存无关；
- **库存项（$\pm$）**：与 §1 的保留价格同源——$q > 0$ 时整体下移，买单挂远（$\delta^b$ 增大、`+`）、卖单挂近（$\delta^a$ 缩小、`-`）；$\phi$ 越大偏移越强；
- **方向项（$\mp$）**：$\alpha_t > 0$（预期上行）时**双边报价同时上移**——买单贴得更近（$\delta^b$ 缩小、`-`），抢在漂移发生前建仓；卖单挂得更远（$\delta^a$ 增大、`+`），避免刚卖出就被上行打穿。$\alpha_t < 0$ 时镜像。这就是「alpha 平移保留价格」的准确含义：它不是只挪一边，而是整体位移加不对称收放。

**最实用的一条判据**：由于 $\alpha_t$ 是漂移速率（价格/时间），而逆向选择与手续费是单次成交的价格量纲，方向项只有在**信号衰减/预期持仓窗口内的累计预期漂移**（量级与 $|\alpha_t|/\zeta$ 成正比）超过该侧的**逆向选择补偿 + 手续费**时才值得贴盘。若累计预期漂移小于这项补偿，把报价朝 alpha 方向平移只是把钱从「价差口袋」挪进「逆向选择口袋」——账面成交更频繁，净损益不变甚至更差。

> 口径说明：$\alpha_t$ 项的系数依赖 $\phi$、$a_{\text{term}}$ 与成交强度参数的联立解，本卡只给符号方向与三部分结构，不给具体闭式系数。实盘实现应对自身参数数值求解 HJB 或做网格验证，不要照搬书中某个参数点的数值。

---

## 4. 实战落地与价格保护增强

- **用短期公允价替代原始 $s$**：将公式中的 $s$ 替换为 Microprice 或融入短期 Alpha 预测值 $\hat{\mu}$，避免在明显的单边毒流下傻傻挂在反向一侧。
- **波动率与到达率在线标定**：$\sigma$ 用最近数分钟已实现波动率（或 Parkinson/Garman-Klass 估计）；$A, k$ 需按近期逐笔成交深度统计定期重标定。在线校准时须分离自身队列位置成交概率与全市场主动单到达强度，避免样本饥饿自锁；具体工程闭环见[做市引擎在线校准、队列价值与内部化带](mm-online-calibration-queue-value-and-internalization.md)。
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
- [做市引擎在线校准、队列价值与内部化带：强度拟合、改单迟滞与跨所对冲](mm-online-calibration-queue-value-and-internalization.md)
- [高频回测中的概率队列位置与双边延迟建模](queue-position-and-latency-modeling.md)
- [预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计](../02-strategies/market-microstructure/prediction-market-clob-market-making.md)
- [知情交易概率 PIN/VPIN 与订单流毒性预警](vpin-and-order-flow-toxicity.md)
- [网格交易与马丁格尔的数学本质](../02-strategies/crypto/crypto-grid-trading.md)
- [交易者三分法、零和对手方经济学与做市商价差分解（Harris 框架）](trader-taxonomy-zero-sum-and-dealer-spread-economics.md)
- [延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与市场设计响应谱](latency-arbitrage-races-and-market-design.md)
- [HFT 公司经济学与速度层级：单户 P&L 解剖与赢家通吃的延迟排名](hft-firm-economics-and-speed-hierarchy.md)
- [深度学习限价订单簿预测（DeepLOB / TLOB）与实盘落地边界](../06-research-systems/deep-lob-and-transformer-microstructure.md)
