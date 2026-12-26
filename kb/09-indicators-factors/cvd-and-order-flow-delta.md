---
id: ind-cvd-and-order-flow-delta
title: "主动买卖差 Delta、累积成交量差 CVD 与背离陷阱"
domain: 09-indicators-factors
subdomain: order-flow
kind: indicator
markets: [crypto-perp, futures, equities]
tags: [cvd, delta, order-flow, absorption, taker-volume, microstructure]
evidence: empirical
sources:
  - "Easley, D., López de Prado, M., & O'Hara, M. (2012), Flow Toxicity and Liquidity in a High-Frequency World (VPIN)"
  - "Donier, J. & Bouchaud, J.-P. (2015), Why Do Markets Crash? Bitcoin Data Offers Unprecedented Insights, PLOS ONE 10(10):e0139356, https://doi.org/10.1371/journal.pone.0139356"
  - "Practitioner order-flow & perp-vs-spot CVD divergence studies"
  - "Silantyev, E. (2019). *Order flow analysis of cryptocurrency markets.* Digital Finance 1, 191–218, DOI: 10.1007/s42521-019-00007-w (abstract-level verification)"
  - "Doan, B. H. & Vo, D. H. (2025). *The interconnection between net buying pressures in derivatives and spot markets.* The British Accounting Review, 101702, DOI: 10.1016/j.bar.2025.101702 (2025-07-01, Binance spot/futures + Deribit options 2019-01 to 2022-12)"
  - "Anastasopoulos, A., Gradojevic, N., Liu, F., Maynard, A. & Tsiakas, I. (2024). *Order Flow and Cryptocurrency Returns.* SSRN 5020002 (2024-11-12, abstract-level verification)"
  - "Lim, B. C. (2026). *Binance Leads, but Some Wallets Anticipate: Wallet-Level Cross-Venue Informed Flow in BTC Perpetual Futures.* SSRN 6993378 (2026-06-25, abstract-level verification)"
updated: 2026-12-25
summary: "Delta 与 CVD 追踪主动市价买单与卖单的净失衡；用于识别被动限价吸收（Absorption）与真假突破，但永续合约单市场 CVD 极易被跨市场对冲与合成口径误导。"
---

# 主动买卖差 Delta、累积成交量差 CVD 与背离陷阱

> **核心判断**：价格由边际成交决定，而 CVD 记录的是“谁在更急迫地付手续费吃单”；当 CVD 创新高而价格滞涨时，往往不是简单的“空头即将胜利”，而是存在隐蔽的被动限价吸收（Absorption）。

---

## 1. 精确定义与计算口径

每笔逐笔成交（Trade Tick）按发起方（Aggressor Side）划分为主动买（Buyer-initiated, $V_{\text{buy}}$）或主动卖（Seller-initiated, $V_{\text{sell}}$）：

$$\text{Delta}_t = V_{\text{buy}, t} - V_{\text{sell}, t}, \quad \text{CVD}_t = \sum_{i=t_0}^{t} \text{Delta}_i$$

| 数据粒度 | 划分精度 | 工程警告 |
|---|---|---|
| **真实逐笔方向（CEX Trades / Futures Tape）** | 精确（交易所 `isBuyerMaker` 标志） | 需区分现货 CVD 与永续合约 CVD |
| **Tick Rule / BVC（Bulk Volume Classification）** | 近似估计 | 高频震荡盘整期分类误差显著增大 |
| **仅 OHLCV 估算（如 `(C-L)-(H-C)` 拆分）** | **粗糙代理** | 上下影线剧烈时与真实 Taker Delta 严重背离，不可当作真订单流 |

逐笔方向口径、误差非零均值如何系统污染 CVD，以及 Tick Rule / Lee-Ready / BVC 的三方验算见 [交易方向分类：Tick Rule、Lee-Ready 与 BVC 的口径、误差传播与审计](trade-direction-classification-lee-ready-tick-bvc.md)。

```python
# 严禁直接用绝对 CVD 做因子；应使用滚动净主动买卖占比（Order Flow Ratio）
net_delta_ratio = delta.rolling(n).sum() / (volume.rolling(n).sum() + 1e-12)
# 或相对自身历史分布做 Z-Score，剥离非平稳累积漂移
delta_z = (delta - delta.rolling(m).mean()) / (delta.rolling(m).std() + 1e-12)
```

---

## 2. 实战用法与两类核心形态

1. **被动吸收（Absorption）识别**：价格在关键阻力位徘徊不前，但永续 CVD 持续大幅拉升（大量散户市价追多吃单），说明上方有巨额限价卖单（Iceberg / Passive Maker）在全盘接货；一旦买方弹药耗尽，极易引发多头踩踏急跌。
2. **现货 vs 永续 CVD 拆分验证（Spot-Perp Lead）**：健康的上涨通常由**现货 CVD 同步走高**驱动；若仅有永续合约 CVD 飙升（伴随资金费率与持仓量 OI 暴涨）而现货 CVD 走平或流出，说明上涨纯属高杠杆合约投机推动，脆弱性极高。
3. **空头回补与真买盘区分**：价格急涨伴随 CVD 飙升但持仓量（OI）大幅下降，说明主要是空头市价止损回补（Short Covering）而非新多头建仓，往往缺乏持续性。

---

## 3. 待验证替代机制：OTC 大单永续对冲、基差传导与平方根律下的“假吸收”

> **口径声明**：本节的“OTC 大单永续对冲 → 基差传导现货 → 平方根律制造假吸收”是**待验证的替代生成过程假设**，用于解释 CVD 假吸收图形的一种可能来源，**不是** Donier & Bouchaud (2015) 的实证结论。

**文献可核验部分**：Donier & Bouchaud (2015) 使用 MtGox 比特币逐笔成交与完整订单簿（2011-12 至 2014-01）研究 2013-04-10 数小时内跌超 50% 的闪崩，结论是买方流动性枯竭/买方缺失驱动，而非单看卖压本身；其 Eq.(4) 平方根冲击律为

$$I(Q) \approx Y \cdot \sigma_d \cdot \sqrt{\frac{Q}{V_d}}$$

其中 $Y$ 为量级 1 的无量纲常数，$\sigma_d$ 为日波动率，$V_d$ 为日成交量；边际冲击随母单量 $Q$ 递减。该文只能预测潜在崩盘幅度、不能预测发生时点；且这只是 MtGox 现货 BTC 样本的经验规律，不能当作永续、OTC 或所有极端行情的普适定理。

**待验证的替代生成过程（假设）**：

1. 机构需要大额卖出，直接在单一现货盘口砸出全部数量会留下明显冲击与 K 线痕迹；
2. 先在永续建立空头对冲，对冲盘与基差变化沿套利链条传导到现货报价，由现货/永续挂单共同吸收第一波卖压；
3. OTC 大单分批执行时，平方根律下每批的边际冲击递减——同样规模的后一批只再打低 $(\sqrt{n+1}-\sqrt{n})$ 比例的基准冲击，价格显得“砸不动了”；
4. 图表上于是出现“主动卖 CVD 持续走低、价格却跌不动”的图案，与“巨额被动买盘在做 Absorption”几乎同形；若据此抄底，可能正好接走 OTC 剩单。

**证伪与风控**：必须联合永续/现货基差、资金费率、跨所 CVD 与可见 OTC/链上流量核对；缺少基差与跨市场流向证据时，不能把“砸不动”归因于 OTC 对冲（同样不能排除真实被动买盘）。平方根律下的边际递减本身只是假设算例，不代表任何真实机构执行曲线。

```python
import math

base = 1.0  # 标定：1000 BTC 基准冲击 = 1.00% = 100 bp

def impact_bp(q_btc):
    return base * 100.0 * math.sqrt(q_btc / 1000.0)

for a, b in [(1000, 2000), (4000, 5000)]:
    inc = impact_bp(b) - impact_bp(a)
    rel = inc / impact_bp(a) * 100.0
    print(f"{a}->{b} BTC: I({a})={impact_bp(a):.2f}bp I({b})={impact_bp(b):.2f}bp 增量={inc:.2f}bp 相对前{a}BTC累计冲击={rel:.2f}%")
print("sqrt(2)-1 =", round((math.sqrt(2) - 1) * 100, 2), "% ; sqrt(5)-sqrt(4) =", round((math.sqrt(5) - 2) * 100, 2), "%")
```

算例输出：1000→2000 BTC 的增量约 41.42 bp（占基准冲击 $(\sqrt{2}-1)\approx 41.42\%$）；4000→5000 BTC 的增量约 23.61 bp（$(\sqrt{5}-\sqrt{4})\approx 23.61\%$），仅相当于前 4000 BTC 累计冲击（200 bp）的 11.80%；若与前一批 3000→4000 BTC 的增量 26.79 bp 相比则约 88.1%（分母不可混用）。同一份“砸不动”的图形在两种机制下无需区分即可被误读，这是假吸收陷阱的算术根源。

---

## 4. 失效方式与反面证据

- **跨交易所对冲污染单市场 CVD**：做市商与套利者常在 A 交易所市价吃单平仓或对冲，同时在 B 交易所或期权端挂被动单，导致单一交易所的 CVD 出现持续“单边背离”，实则毫无方向性预测能力。
- **累积误差漂移（Non-Stationarity）**：CVD 是非平稳累积序列，随时间推移绝对值受早期累积影响；做量化因子时严禁直接用绝对 CVD 水平，必须使用**滚动窗口净 Delta 占比**（如 $\sum_{d} \text{Delta} / \sum_{d} V$）或对 CVD 做滚动 Z-Score 标准化。
- **冰山单与隐藏单盲区**：在传统美股/期货或支持隐藏单的平台，真正主导支撑阻力的流动性隐藏在暗池或 Iceberg 中，表面可见的 Taker Delta 只是对手方诱导的结果。
- **强平瀑布中的合成失真**：极端行情下交易所强平引擎（Liquidation Engine）集中市价甩卖会制造巨额单边 Delta，若此时接入“CVD 见底背离”做多往往直接接在连环清算半山腰。
- **OI-价格四象限在跨所套保与 Cash-and-Carry 开仓下的污染失效**：单市场常用的 `价↑ + OI↑ → 新多建仓` 四象限分类，在跨所套保（同一机构在一所持现货/永续多头、另一所反向对冲）与现货多 + 永续空 Cash-and-Carry 开仓下会被系统性污染：永续侧新增空头是套保或吃基差 carry，而非方向性看空；若只看单所 OI 与价格同升，会把对冲盘误判为“新多狂热追涨”，从而逆向做空或追多双双失灵。必须联合现货 CVD、永续 CVD、资金费率与跨所基差/持仓交叉验证；对手盘 L3/MBO 冰山与吸收检测口径见 [L3/MBO 原生冰山单检测](../04-execution-microstructure/l3-mbo-iceberg-detection-and-passive-absorption.md)，日内会话与 Prop 风控门控见 [Prop 日内风控](../05-risk-portfolio/intraday-prop-risk-dll-flat-overnight-and-session-gating.md)。

### 工程接入清单
- 逐笔源必须校验 `isBuyerMaker` 方向语义（主动买 vs 主动卖在不同交易所定义可能相反）；
- 回测与实盘统一采用相同窗口的滚动净 Delta 占比，严禁直接对比跨品种绝对 CVD 数值。
- 极端行情下必须与持仓量（OI）变化联动判别，区分主动建仓与被动强平踩踏。

---

## 5. 跨市场订单流实证：永续 vs 现货 vs 期权预测力衰减与 ΔOI 联合归因缺口

1. **成交失衡 vs 聚合 OFI（Silantyev, 2019, *Digital Finance* 1:191–218，摘要级）**：基于 BitMEX `XBTUSD` 逐笔与报价数据，加密市场中**成交失衡（Trade Flow Imbalance）对当期价格变动的解释力优于聚合订单簿失衡（OFI）**；在足够长的时间间隔上价格变动与失衡呈强线性关系。低深度与低更新到达率是加密市场区别于传统资产的核心微结构特征。
2. **小时级跨市场预测力快速衰减（Doan & Vo, 2025, *The British Accounting Review* 101702）**：基于 2019-01 至 2022-12 Binance 现货/期货（futures，BTCUSDT/ETHUSDT）与 Deribit 期权小时级数据（BTC/ETH），现货与期货主动买卖失衡（`SImb` / `FImb`）对 **`t+1` 小时收益显著为正、对未来 IV/RV 变化显著为负**（BTC 期货失衡对 RV 回归除外）；**但前推至 `t+2` 与 `t+5` 小时即普遍衰减为统计不显著，调整后 $R^2$ 逼近 0**。极端失衡交互项下：BTC 现货极端正失衡强化 ATM 期权正向收益预测力，而期货极端负失衡下方向反转；ETH 期权失衡的方向预测力则基本被现货与期货失衡吸收。
3. **全球法币订单流与钱包异质性（摘要级）**：Anastasopoulos 等（2024, SSRN 5020002）用 11 种法币计价全球订单流发现其对加密横截面收益的样本外预测力强于宏观基本面（非线性模型尤甚）；Lim（2026, SSRN 6993378，2026-05-25 至 06-22）在 Binance 与 Hyperliquid BTC 永续对照中发现，场所级 Binance 全面领先，但“场所平均为跟随者”掩盖了少数具有样本外持续领先性（`2/5/10s`）的先知钱包。
4. **文献公开缺口声明（币本位 ΔOI 联合归因）**：截至目前，公开同行评审文献仍**缺乏“币本位/张数 ΔOI（剔除美元计价漂移）× 现货/永续 CVD × 真实强平流”三元联合在 Binance/Bybit `1m–4H` 尺度上的大样本扣费样本外归因表**。上述 `Doan & Vo (2025)` 仅覆盖小时级现货/期货/期权失衡，实盘使用“币本位 ΔOI × CVD × 强平流”四象限时须自行在历史归档上做严格因果样本外检验，并防跨所套保与 Carry 建仓污染。

---

## 关联卡片

- [交易方向分类：Tick Rule、Lee-Ready 与 BVC 的口径、误差传播与审计](trade-direction-classification-lee-ready-tick-bvc.md)
- [VWAP、Anchored VWAP 与机构成交基准偏离](vwap-and-anchored-vwap.md)
- [订单簿失衡（OBI）策略](../02-strategies/market-microstructure/order-book-imbalance.md)
- [Maker-First 被动限价执行与逆向选择](../04-execution-microstructure/maker-first-and-adverse-selection.md)
- [交易所费率优化与交易对选择](../04-execution-microstructure/cex-fees-and-symbol-selection.md)
- [成交量分布（Volume Profile）与足迹图（Footprint）微结构](volume-profile-and-footprint-microstructure.md)
- [L3/MBO 原生冰山单检测、合成冰山删失与价位被动吸收统计量](../04-execution-microstructure/l3-mbo-iceberg-detection-and-passive-absorption.md)
- [Prop 交易台日内风控：DLL、追踪回撤规则陷阱与 Flat Overnight 会话门控](../05-risk-portfolio/intraday-prop-risk-dll-flat-overnight-and-session-gating.md)
- [加密永续合约强平瀑布与去杠杆后流动性反弹](../02-strategies/crypto/crypto-liquidation-cascade-reversal.md)
- [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律](../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md)
- [加密合约持仓多空比与主动买盘因子：API 口径、30 天保留窗与空头右尾陷阱](crypto-positioning-and-taker-flow-factors.md)
