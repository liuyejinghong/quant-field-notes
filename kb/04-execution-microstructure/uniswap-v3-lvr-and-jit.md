---
id: exec-uniswap-v3-lvr-and-jit
title: "集中流动性 AMM、再平衡损失 LVR 与 JIT 流动性博弈"
domain: 04-execution-microstructure
subdomain: onchain
kind: concept
markets: [defi, crypto-spot]
tags: [amm, uniswap-v3, lvr, jit-liquidity, impermanent-loss, lp, defi]
evidence: peer-reviewed
sources:
  - "Jason Milionis, Ciamac C. Moallemi, Tim Roughgarden & Anthony Lee Zhang (2022), Automated Market Making and Loss-Versus-Rebalancing (LVR)"
  - "Empirical Uniswap v3 LP & JIT liquidity studies"
  - "suoha888/Trader-Archives (MIT) — cj (@gch_enbsbxbs) CLMM practitioner heuristics (heuristic): range-exit loss, 1-hour fee cover, rebalancing, private RPC"
  - "FMZ Web3 实战：踩过新池的坑，搭一套 V3/V4 自动 LP 策略 (2026-09-11), ianzeng123, https://www.fmz.com/digest-topic/11039（作者实测样本与工程自述，未经独立审计）"
updated: 2026-12-19
summary: "集中流动性（Uniswap v3）虽然成倍放大手续费资本效率，但也以同样倍数放大了 LP 被套利者收割的再平衡损失 LVR；被动 LP 必须与单区块精准插入的 JIT 流动性激烈竞争。"
---

# 集中流动性 AMM、再平衡损失 LVR 与 JIT 流动性博弈

> **核心判断**：衡量 AMM 做市（LP）是否赚钱，传统“无常损失（IL）”是个容易误导的静态指标。真正每天从 LP 口袋里流向 CEX 套利者的真金白银是 **LVR（Loss-Versus-Rebalancing，再平衡损失）**——集中流动性收窄区间虽然让手续费翻倍，但 LVR 往往以更快的速度吞噬本金。

---

## 1. 从恒定乘积（v2）到集中流动性（v3）

传统自动做市商（AMM，如 Uniswap v2）按恒定乘积公式 $x \cdot y = k$ 自动定价，边际价格 $P = y / x$。当价格相对入池时变化倍数为 $r = P_t / P_0$ 时，相对单纯持币（HODL）的**静态无常损失（Impermanent Loss, IL）** 为：

$$\text{IL}(r) = \frac{2\sqrt{r}}{1 + r} - 1 \le 0$$

例如价格翻倍（$r=2$）时静态 IL 约 `-5.7%`，涨 4 倍（$r=4$）时达 `-20.0%`。

在 Uniswap v3 集中流动性架构中，LP 将资金集中在自定义价格区间 $[P_a, P_b]$：
- **资本效率提升**：相同本金在窄区间内的有效深度可达全区间 v2 的数十倍，赚取的交易手续费占比大幅提高。
- **Gamma 与出界风险**：一旦市场价格跌破 $P_a$ 或涨破 $P_b$，LP 仓位 100% 转化为贬值/踏空一侧的单一资产，完全停止赚取手续费，并承受最大凹性亏损。

---

## 2. 再平衡损失 LVR（Loss-Versus-Rebalancing）核心公式

Milionis 等人（2022）证明：在无摩擦套利基准下，AMM 因为在区块链出块间隔 $\Delta t$ 内报价静态滞后于 CEX 公允价格，每次价格波动都会被套利者以过时报价“低买高卖”收割，这部分**不可逆流血成本**的瞬时速率为：

$$\text{LVR}_t = \frac{1}{2} \cdot \lvert x''(P_t) \rvert \cdot P_t^2 \cdot \sigma^2 \quad \text{（对于 v2 全区间恒定乘积：}\frac{\sigma^2}{8} \cdot \text{Pool Value}\text{）}$$

- **关键洞见**：
  1. **LVR 与波动率平方 $\sigma^2$ 成正比**：波动率翻倍，LP 被套利收割的流血速度直接变成 **4 倍**；
  2. **窄区间放大系数**：在 v3 中将流动性集中在宽度 $\pm \delta$ 的窄区间，有效虚拟流动性放大 $M$ 倍的同时，套利收割速率 $\text{LVR}$ 也同步放大 $M$ 倍；
  3. **真实净收益判据**：LP 唯一盈利条件是 $\text{手续费收入} > \text{LVR} + \text{Gas 调仓成本}$。实证显示主流蓝筹池（如 ETH/USDC 0.05%）的被动 LP 长期扣除 LVR 后大多呈净亏损。

---

## 3. JIT（Just-In-Time）流动性狙击博弈

在支持单区块原子交易的链上，出现了专门收割被动 LP 的 **JIT 做市商**：
1. 监控内存池（Mempool）中即将上链的大额 Swap 交易；
2. 在同一个区块内，紧贴该 Swap 交易**之前**铸造一个极窄区间的巨额 v3 仓位；
3. 吃掉该笔大额 Swap 90%+ 的手续费，并在该 Swap 交易**之后**立刻撤出流动性；
4. **后果**：JIT 几乎不承担跨区块隔夜波动与 LVR 风险，却把最肥的散户大单手续费截胡，把高毒性的套利单留给全天候挂池的被动 LP。

---

## 4. 实战 LP 对冲与选池准则

1. **高费率/低毒流池优先**：优先选择长尾交易对或高手续费档位（如 0.30% / 1.00% 池），或相关性极高的同锚定资产池（如稳定币对、LST/ETH），把 $\sigma^2$ 压到极低。
2. **Delta-Neutral 动态对冲评估**：机构级 v3 LP 常在永续合约端做 Delta 对冲以剥离方向性风险；但即便完美对冲，若池子手续费仍低于 $\text{LVR} + \text{对冲摩擦}$ 依然净亏，因此选池核心是对比“手续费率 vs 隐含波动率”。
3. **从业者 CLMM 经验阈值**（`heuristic`，来自集中流动性实盘者的经验规则，未经严格样本外检验）：
   - **出界损耗 ≈ 区间宽度的一半**：价格从区间一沿穿到另一沿时，LP 相对“拿到另一沿才换手”的基准少赚/多付约半个区间宽度（宽度 10% 约 5%）——本质是整段 traverse 的 LVR 一次性实现；按 HODL 口径的 v2 式无常损失公式算出的数字明显更小，差额就是出界后停止赚手续费并被动单边持仓的机会成本。
   - **1 小时手续费覆盖出界损耗**：要求年化手续费率满足 $\text{APR}_{\text{fee}} / 8760 \gtrsim W / 2$（$W$ 为区间宽度），即 $\text{APR} \gtrsim 4{,}400 \times W$；宽度 0.5% 需要约 2,200% 以上。从业者的可操作阈值：瞬时手续费 APR ≥ 约 3,000% 才值得放窄区间，< 约 1,000% 不碰。
   - **频繁手动再平衡 = 追涨杀跌**：每次撤池—换区间—重建都把上一段的 LVR 锁定为已实现亏损，并在新区间重复一遍；再平衡频率 × 单次出界损耗必须小于同期手续费，否则再平衡本身是净亏损源。
   - **私有 RPC + 最小接收量防夹**：调仓交易（撤流动性 + 兑换 + 建仓）若经公共内存池广播，会被 MEV 机器人夹在撤池与建仓之间；改走私有 RPC/私有中继，并为每一跳设置 `minAmountOut` 与滑点上限。

---

## 5. CEX 网格 = 离散化的链下集中流动性

把一条 CEX 网格（固定步长、每格等量、区间 $[P_a, P_b]$）与 Uniswap v3 区间 LP 并排看：两者都在区间内“跌买涨卖”、都在出界后退化为单边资产、都对价格持负凸性。恒定乘积是全区间连续几何网格的极限形式，v3 区间就是网格区间；网格每笔被动成交后的即时逆向选择（约 $\tfrac{1}{2}\lvert\Gamma\rvert\cdot(\Delta P)^2$ 量级）就是 LVR 在离散时间下的逐笔体现，必须由价差 / 手续费覆盖。网格策略的逐格盈亏公式与破网死法见[网格交易卡](../02-strategies/crypto/crypto-grid-trading.md)。

## 6. 新池 LP 实操边界：撤流动性陷阱、gas 实测与收益份额模型（FMZ 11039 作者样本）

以下为社区作者在 V3/V4 新池的工程样本与自述，**数值为作者实测样本，未经独立审计**：

- **新池撤流动性陷阱**：买入新池代币后，池子 LP 流动性可能被撤走，仓位变成无法卖出的“空池”风险；不是所有新币都是貔貅/蜜罐，但 V3/V4 新池建仓前必须核查 LP 锁定/可撤性、池子是否可正常卖出，不能只看价格曲线。
- **Gas 实测样本（Robinhood Chain）**：作者记录 V3 一轮操作约 0.326 U，另一轮因授权更多与 gas 单价上升达到约 2.33 U；V4 一轮约 0.226 U（单仓约 3U；样本实测于 Robinhood Chain，不可直接套用 Ethereum 主网）。Gas 不是固定常数，开仓、授权、撤池的成本要按实时 gas 与授权次数估算。作者最终放弃抢新池，转向池龄 ≥ 12 小时且 TVL ≥ 2 万美元的活跃池。
- **候选池目录与链上核验**：作者用 KyberSwap Earn API 分页拉取 V3/V4 池目录，再回链上核验池合约地址、币对与费率档，不直接把第三方接口的收益率当作可执行收益。
- **收益份额与保守折减模型**：

  ```text
  expectedFeeIncome = min(vol1h, vol6h/6) × feeRate × lpFeeShare × share × 0.5
  ```

  其中 `vol1h` 与 `vol6h/6` 取较小值作为保守的小时成交量，`feeRate` 为池费率，`lpFeeShare` 与 `share` 按作者口径表示 LP 分成与自身份额，最后乘 `0.5` 作安全折减。作者要求预期手续费收入至少覆盖 **1.5 倍成本**，并另留本金 **1%** 余量；该式只是筛选模型参数，不是收益承诺。
- **持仓后对账**：按实际手续费收入与预测值对比，若偏离过大则退出并卖出，确认残余仓位/授权/未领手续费归零；不能把页面显示的 APR 当真实回报，仍需扣除 LVR、无常损失与调仓成本。

---

## 失效方式与常见陷阱

- **只看页面显示的“APR 年化手续费率”盲目入池**：UI 面板显示的 APR 只算毛手续费，完全不扣除 LVR 与价格下跌引起的资产净值缩水。
- **在高波动单边行情里频繁手动窄区间追价再平衡（Rebalance）**：每次撤池再建池都在低位割肉买入上涨资产、或高位卖出下跌资产，把账面浮亏永久锁定为实际亏损（Realized LVR）。
- **忽略 L1/L2 出块时间对 LVR 的差异**：在出块慢（12s）的链上，套利者有充足时间积累价差；而在 L2 或高频链（0.25s–2s），LVR 结构与竞争门槛截然不同。

---

## 关联卡片

- [MEV、PBS 与 DEX-CEX 套利机制](mev-pbs-and-orderflow-protection.md)
- [链上数据与指标分析](onchain-data.md)
- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜](avellaneda-stoikov-and-glft-mm.md)
- [网格交易与马丁格尔的数学本质](../02-strategies/crypto/crypto-grid-trading.md)
- [多腿非原子套利断腿风险、三角闭环与 CFMM 凸优化路由](multi-leg-legging-risk-triangular-and-cfmm-routing-arbitrage.md)
- [链上 backrun 竞争与 1inch 限价单接流：从抢区块到做被成交方](./onchain-backrun-and-1inch-limit-order-arbitrage.md)：对照被动 LP 被套利者收割与转向 1inch 限价单接流的另一侧执行视角。
- [链上 MEV 供应链、订单流拍卖与扩容边界](mev-supply-chain-ofa-and-scaling-limits.md)
- [Uniswap TokenJar / Firepit 与 X Layer 衰减阈值：协议费公开账本的固定行权价套利](uniswap-tokenjar-firepit-and-decaying-threshold-auction.md)
