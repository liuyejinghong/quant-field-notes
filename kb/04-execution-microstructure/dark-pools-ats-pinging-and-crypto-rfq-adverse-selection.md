---
id: exec-dark-pools-ats-pinging-and-crypto-rfq-adverse-selection
title: "暗池（ATS）与加密 Block RFQ 微结构：中点撮合、Ping 探测防御与逆向选择博弈"
domain: 04-execution-microstructure
subdomain: dark-pools
kind: concept
markets: [equities, crypto-spot, crypto-perp, crypto-options]
tags: [dark-pools, ats, midpoint, ping, adverse-selection, block-rfq, deribit, finra, otc]
evidence: empirical
sources:
  - "Zhu, H. (2014). Do Dark Pools Harm Price Discovery? The Review of Financial Studies, 27(3), 747-789."
  - "Buti, S., Rindi, B., & Werner, I. M. (2017). Dark Pool Trading Strategies, Market Quality and Welfare. Journal of Financial Economics, 124(2), 244-265."
  - "Menkveld, A. J., Yueshen, B. Z., & Zhu, H. (2017). Shades of Darkness: A Pecking Order of Trading Venues. Journal of Financial Economics, 124(3), 503-534."
  - "FINRA Rule 6110 (ATS volume disclosure; Tier 1 2-week delay, other 4-week delay), FINRA Rule 6380A (TRF reporting within 10 seconds), SEC Form ATS-N (order types, matching logic, fees, counterparty segmentation); Cboe 2025 U.S. Equities Review (off-exchange 50.6% of total volume, ATS 18.7% of off-exchange volume)."
  - "Deribit Official Docs, Deribit Block RFQ (updated 2026-11-16: 5-minute RFQ expiry, directionless quote request, AON and Multi-Maker aggregation, 25 BTC minimum-block example, hedge-leg price within 1% of Mark Price, 3-month notional-weighted taker_rating ratio=(unfilled_weight+filled_weight)/filled_weight, public feed print delay up to 8 hours per 2026-11-10 release notes)."
  - "Hendershott, T. & Madhavan, A. (2015), Click or Call? Auction versus Search in the Over-the-Counter Market, Journal of Finance, 70(1), 419-447"
updated: 2026-12-19
summary: "美股场外成交 50.6% 中仅 18.7% 在 ATS（约全市场 9.5%）；暗池路由净节省取决于暗池成交概率与未成交追价漂移的权衡，防 Ping 靠 MAQ 与对手方分层；加密 Deribit Block RFQ 用无方向询价与 taker_rating 反钓鱼。"
---

# 暗池（ATS）与加密 Block RFQ 微结构：中点撮合、Ping 探测防御与逆向选择博弈

> **核心判断**：暗池不是“免费省半个价差”的场所。每一张路由至暗池的订单都在用**成交概率 $p_d$** 交换半价差，并承担未成交残单回流明盘的追价成本；当 $p_d$ 不够高或信息泄漏推高追价漂移时，暗池反而比直接吃明盘更贵。美股 **ATS 暗池仅占全市场约 9.5%**，与“场外成交 50.6%”是两个完全不同的口径；防 Ping 的核心是 MAQ 与对手方分层，而加密 Block RFQ 用无方向询价与长期成交率评分重建报价方激励。

---

## 1. 美股暗池的统计边界、披露时滞与场所啄食顺序

### 1.1 场外 50.6% ≠ ATS 暗池 9.5%

美股成交分为公开交易所（lit exchange）与场外（off-exchange）。场外经 TRF 报送，包含三类完全不同的流量：**ATS 暗池**（非展示撮合场，含中点撮合与暗 CLOB）、**零售 Wholesaler**（单边内部化）、以及**单做市商平台（SDP）**。据 Cboe 2025 美股市场回顾，场外成交占美股总成交量的 **50.6%**，但其中仅 **18.7%** 在 ATS 暗池完成：

| 口径 | 占美股总成交量 | 计算与含义 |
| :--- | :---: | :--- |
| 场外成交（off-exchange） | 50.6% | TRF 报送的全部场外成交，含 ATS、Wholesaler、SDP |
| 其中 ATS 暗池 | 约 9.5% | $50.6\% \times 18.7\% = 9.46\%$，占全市场约 9.5% |
| 其余场外（Wholesaler / SDP） | 约 41% | $50.6\% - 9.5\% \approx 41.1\%$，与零售 PFOF 内部化相关 |

把“场外 50.6%”写成“暗池占美股一半成交”是常见量级错误：那会把 Wholesaler 的单边零售流与 ATS 的非展示撮合混为一谈，直接导致对暗池流动性、逆向选择与监管披露的全面误判。Wholesaler 内部化机制见[美股订单路由与 PFOF 卡](us-equity-order-routing-pfof-and-internalization.md)。

### 1.2 ATS 的披露与上报时滞

美股 ATS 并非完全透明，公开可得信息的颗粒度受三条规则约束：

- **Form ATS-N**：NMS 股票 ATS 须公开披露订单类型、撮合逻辑、费率、订单优先级与**对手方分层**（counterparty segmentation / tiering）设置，但披露的是规则文件而非实时订单簿；
- **FINRA Rule 6110**：按周披露各 ATS 成交量，**Tier 1 股票延迟 2 周、其他股票延迟 4 周**；
- **FINRA Rule 6380A**：场外成交须在 **10 秒内**上报 TRF。

因此研究者和执行台看到的 ATS 份额天然带 2–4 周时滞，不能用滞后周报推断当日暗池流动性或实时 Ping 风险；Form ATS-N 也意味着同一个 ATS 对不同交易对手可能适用不同优先级与撮合逻辑，不能按“一个 ATS 一个统一规则”建模。

### 1.3 啄食顺序与三篇核心文献

1. **Zhu (2014, *RFS* 27(3), 747–789)**：纯中点暗池中，知情交易者往往同方向拥挤，彼此难以成交，$p_d$ 偏低，于是自选择流向明盘；结果是明盘订单流信息含量上升、价格发现改善，但明盘流动性下降。论文同时指出，**非展示 CLOB 型暗池**（允许挂明确价位）比纯中点暗池更吸引知情交易者；Trade-At 规则则会把知情单进一步推向明盘。
2. **Buti, Rindi & Werner (2017, *JFE* 124(2), 244–265)**：建立限价订单簿与连续暗池共存的**理论模型**，给出核心预测（Prediction 1）——**明盘越厚、价差越窄的股票，暗池成交占比越高**（文中援引早期未发表实证与 Ready 2013 作为佐证），大额机构更倾向在高流动性股票中用暗池节约半价差并降低冲击；低流动性小盘股则因 $p_d$ 过低而不适合盲目挂暗池。
3. **Menkveld, Yueshen & Zhu (2017, *JFE* 124(3), 503–534)**：提出并实证场所的**啄食顺序（pecking order）**：投资者按紧迫度与执行成本在“成本最低但成交最不确定 → 成本最高但即时成交”之间动态选择场所，依次为 **Midpoint 暗池 → 非中点暗池 → 明盘交易所**；当波动率或紧迫度飙升时，订单流系统性从暗池迁移向明盘。该顺序描述机构跨场所路由均衡，不适用于被零售券商直接打包卖给单一 Wholesaler 的散户市价流。

---

## 2. 暗池路由的期望净节省与未成交追价成本

### 2.1 统一公式与盈亏平衡

设 NBBO 报价价差为 $Q$（USD/股，半价差 $Q/2$），机构先把订单路由至中点暗池（下式按**全成或全不成**的单阶段二值简化建模，部分成交可按成交比例加权扩展），成交概率为 $p_d \in [0, 1]$，暗池成交的单股逆向选择损失为 $\text{AS}_{\text{dark}}$（USD/股，正值表示成交后价格朝不利方向移动）；未成交残单（概率 $1 - p_d$）等待后回流明盘吃单，期间的**不利价格漂移**为 $\Delta_{\text{drift}} > 0$（USD/股，包含自然漂移与 Ping 探测后的抢跑冲击）。则路由暗池相较直接吃明盘的期望净节省为：

$$
\mathbb{E}[\Delta \text{Cost}_{\text{save}}] = p_d \cdot \left(\frac{Q}{2} - \text{AS}_{\text{dark}}\right) - (1 - p_d) \cdot \Delta_{\text{drift}}
$$

三项量纲一致，均为 USD/股：第一项是暗池成交节省的半价差扣除逆向选择后的期望值，第二项是残单回流明盘的期望追价损失。令上式大于零，可得暗池值得路由的成交概率门槛（要求 $Q/2 > \text{AS}_{\text{dark}}$）：

$$
p_d^* = \frac{\Delta_{\text{drift}}}{\frac{Q}{2} - \text{AS}_{\text{dark}} + \Delta_{\text{drift}}}
$$

若 $Q/2 \le \text{AS}_{\text{dark}}$，即使暗池 100% 成交，扣掉逆向选择后也没有净节省，中点暗池不再具有经济意义。

### 2.2 数值算例

取示意参数 $Q = 0.02\text{ USD}$（半价差 $0.010$）、$\text{AS}_{\text{dark}} = 0.002\text{ USD}$、基准 $\Delta_{\text{drift}} = 0.004\text{ USD}$，量纲均为 USD/股：

| 场景 | $p_d$ | 暗池成交项（USD） | 残单追价项（USD） | 期望净节省（USD/股） |
| :--- | :---: | :---: | :---: | :---: |
| 基准 | 0.60 | $0.60 \times (0.010 - 0.002) = 0.0048$ | $0.40 \times 0.004 = 0.0016$ | $0.0032$ |
| 遭 Ping 后追价加速 | 0.60 | $0.0048$ | $0.40 \times 0.015 = 0.0060$ | $-0.0012$ |
| 低成交概率小盘股 | 0.20 | $0.20 \times 0.008 = 0.0016$ | $0.80 \times 0.004 = 0.0032$ | $-0.0016$ |

基准场景的盈亏平衡成交概率为 $p_d^* = 0.004 / (0.008 + 0.004) = 0.333$，实际 $p_d = 0.60$ 大于门槛，暗池路由净省 0.0032 USD/股；若 Ping 把 $\Delta_{\text{drift}}$ 推高到 0.015，则门槛升至 $0.015 / (0.008 + 0.015) = 0.652$，同样 $p_d = 0.60$ 跌破门槛，净节省转为 $-0.0012$ USD/股。低流动性股票 $p_d = 0.20$ 时同样为负。这说明**暗池路由是否划算不是场所属性，而是 $p_d$、$\text{AS}_{\text{dark}}$ 与 $\Delta_{\text{drift}}$ 的联合函数**。

### 2.3 未成交残单追价（Unfilled-Remainder Chase Risk）

残单回流明盘的成本常被低估：机构在暗池等待期间，明盘 NBBO 可能已因市场漂移或信息泄漏向不利方向移动；当机构最终放弃等待、改用明盘市价单补齐剩余量时，不仅要付明盘点差，还可能一次性扫穿多档。该成本以 $\Delta_{\text{drift}}$ 进入公式，且与 $1 - p_d$ 成比例——**$p_d$ 越低，追价损失被放大得越厉害**。多阶段路由（暗池 → 另一暗池 → 明盘）可提高总成交概率，但每一阶段等待都可能让 $\Delta_{\text{drift}}$ 累积，必须用马尔可夫/回放方式逐阶段对齐，不能用单阶段公式机械外推。

### 2.4 路由决策的最小代码自检

```python
def dark_net_saving(spread, p_fill, as_dark, drift):
    """All price terms in USD/share; spread = Q, drift > 0 is adverse."""
    half = spread / 2.0
    return p_fill * (half - as_dark) - (1.0 - p_fill) * drift

def dark_breakeven_fill(spread, as_dark, drift):
    half = spread / 2.0
    if half <= as_dark:
        return None
    return drift / (half - as_dark + drift)

# base: 0.60 * (0.010 - 0.002) - 0.40 * 0.004 = +0.0032 USD/share
# ping: 0.60 * 0.008 - 0.40 * 0.015 = -0.0012 USD/share
```

代码中的 `drift` 必须是“从路由决策时刻到残单被迫明盘成交时刻”的条件期望不利漂移，不能与无条件日波动率混用；`as_dark` 也必须是暗池成交条件下的后验逆向选择，而非全市场平均 Markout。

---

## 3. Ping 探测、信息泄漏与反制工具箱

### 3.1 Ping 探测的事件顺序

Ping 探测（pinging / fishing）利用暗池对“小单是否可成交”的反馈来反推大额隐藏单的存在与方向，典型事件顺序如下：

1. 机构把大额中点买单无条件挂在包含高频自营流的暗池，未设最小成交量门槛；
2. 高频交易者发送极小（例如 100 股）IOC 试探单，方向与探测目标相反（用卖单试隐藏买单）；
3. 若 100 股在暗池中点成交，HFT 立即获得**存在性与方向**信号：暗池里有一张愿意在当前中点接货的大买单；
4. HFT 在微秒至毫秒级扫光明盘卖一档并抬高 NBBO，暗池中点参考价随之上移；
5. 机构后续暗池成交价变差，未成交残单回流明盘时再承受一层追价成本，$\Delta_{\text{drift}}$ 同时包含自然漂移与抢跑冲击。

注意两个容易忽略的点：即使试探单没有成交，也会泄露“当前门槛/深度”信息；因此单靠“延迟所有 IOC 响应”并不能消除泄漏——对称延迟同样延迟合法流，且成交反馈本身仍会暴露存在性。真正有效的是让试探单**无法成交**或**无法据此推断大单**。

### 3.2 防御工具与代价

| 工具 | 作用机制 | 主要收益 | 代价与边界 |
| :--- | :--- | :--- | :--- |
| **MAQ / Minimum Quantity** | 要求单笔成交数量不低于门槛，拒绝对 100 股探测单成交 | 直接阻断小额 Ping 试探 | 门槛过高会降低 $p_d$、放大残单追价；需按标的流动性与母单规模动态设置 |
| **Form ATS-N 对手方分层 / Tiering** | 按对手方类别限制或隔离高毒自营流 | 减少与 HFT 探测流直接相遇 | 分层规则静态披露、非实时；被允许的对手方仍可能泄漏；需定期审计 ATS 规则变更 |
| **成交后 Markout 监控** | 按 ATS 分桶跟踪暗池成交后 100ms/1s 等窗口的中间价漂移 | 发现异常负 Markout 时快速降权或拉黑该池 | 依赖可靠的时间同步与成交后行情；历史 Markout 不保证未来 |
| **残单追价熔断** | 暗池等待超时/出现异常负 Markout 时暂停补齐，改走替代场所或推迟 | 限制 $\Delta_{\text{drift}}$ 累积 | 可能踏空或增加执行不确定性；需与母单进度约束联合设计 |

监控设计上，至少应按“订单规模 × ATS × 时段”分桶记录 $p_d$、暗池成交后 Markout、残单回流成本与试探后明盘价格变化。若某 ATS 上小额成交占比异常高而大额成交后 Markout 持续为负，通常说明该池存在探测流或对手方分层失效。具体 Markout 定义与诊断见 [Markout 与逆向选择审计卡](markout-and-adverse-selection-audit.md)。

### 3.3 暗池 TCA 最小分桶字段

| 分桶维度 | 必填指标 | 用途 |
| :--- | :--- | :--- |
| 订单规模（小/中/大） | $p_d$、平均成交等待时间、残单比例 | 识别大单是否被 100 股级线索针对 |
| ATS / 场所代码 | 成交后 100ms/1s Markout、负 Markout 占比 | 识别高毒池与分层失效 |
| 时段与波动率 | NBBO 价差 $Q$、暗池期间 $\Delta_{\text{drift}}$ | 区分正常波动与 Ping 后抢跑 |
| 回流明盘腿 | 实际滑点 vs 决策时报价、分档扫单深度 | 量化未成交残单追价成本 |

---

## 4. 加密 Block RFQ：Deribit 机制与 OTC 广播泄漏边界

### 4.1 Deribit Block RFQ 的已核实规则

加密大宗流（尤其是 BTC/ETH 期权组合腿）若直接走 CLOB，盘口冲击大且暴露方向；Deribit Block RFQ 用一套与美股 ATS 不同的一手规则来组织大宗撮合：

- **无方向询价（directionless quote request）**：Taker 只提交组合结构与数量，**不透露买卖方向**；报价方在看到询价时就难以判断 taker 是买入还是卖出，从源头削弱方向泄漏。
- **AON 与 Multi-Maker 聚合**：支持全额成交（All-or-Nothing）与多报价方聚合撮合；官方示例把 40 BTC 询价拆成 25 + 15 BTC，最低大宗门槛示例为 25 BTC。组合内附带的对称/对冲腿价格须在 Mark Price **1%** 范围内。
- **3 个月滚动加权 `taker_rating`（反钓鱼评分）**：Deribit 官方公式为 $\text{ratio} = (\text{unfilled\_weight} + \text{filled\_weight}) / \text{filled\_weight}$（按名义额加权，仅当该笔 RFQ **双边均收到报价且首个报价在创建后 2 分钟内到达**时才纳入统计）。撤销或过期的 RFQ 权重计入**分子** `unfilled_weight`、分母仅含成交权重 `filled_weight`，因此频繁询价不成交（钓鱼/Ping）会推高该比值并拉低 Taker 评级，影响做市商后续报价意愿。
- **自动记录与延迟披露**：未成交 RFQ 在创建 **5 分钟后自动过期**；每笔成交由交易所自动记为 Block RFQ 成交，并按 2026-11 官方规范在公开数据流中**最长延迟 8 小时披露**（up to 8 hours）。

### 4.2 美股 ATS 与加密 Block RFQ 对照

| 维度 | 美股 ATS 暗池 | Deribit Block RFQ |
| :--- | :--- | :--- |
| 核心撮合方式 | 中点撮合或非展示 CLOB，匿名撮合 | 大宗 RFQ（5 分钟过期）；AON 或 Multi-Maker 聚合 |
| 反 Ping / 反钓鱼 | MAQ 最小成交量 + Form ATS-N 对手方分层 | 无方向询价 + 3 个月名义额加权 `taker_rating`（未成交权重计入分子） |
| 成交公开披露 | Form ATS-N；Rule 6110 周报（Tier 1 延迟 2 周、其他 4 周）；TRF 10 秒内上报 | 自动记为 Block RFQ 成交，公开数据流最长延迟 **8 小时**披露 |
| 主要信息泄漏边界 | 100 股 IOC 探测、允许对手方推断隐藏大单 | 向过多做市商广播询价形成 Footprint 泄漏；频繁撤单/过期推高分子拉低评级 |
| 适用资产与结构 | 美股现货、中大额机构单 | 加密期权/期货及组合腿大宗 |

### 4.3 电子 RFQ 与语音询价的实证对照

Hendershott & Madhavan (2015) 基于 2010-01 至 2011-04 的 MarketAxess RFQ 样本与 TRACE 语音询价对照发现，美国投资级公司债零股（odd-lot 口径 `$100K–$1M`）的电子多边 RFQ 平均交易成本为 **13.8 bps**，而语音询价高达 **46.7 bps**；电子拍卖在零股上显著压缩搜索与协商成本。但大额订单面临更高信息泄露与搜索成本，往往回归双边谈判；该样本存在电子/语音自选择内生性，且大单块交易的精确盈亏平衡规模未核实。做市商侧如何用五态删失似然估计 Hit-Ratio、叠加赢家诅咒与聚合器晋升门控，见[做市商侧 RFQ 定价引擎](rfq-dealer-pricing-engine-hit-ratio-and-winners-curse.md)。

### 4.4 OTC / RFQ 广播的 Footprint 泄漏边界

Block RFQ 并不能消灭信息泄漏，只是把泄漏从“盘口挂单存在性”转移到了“询价广播与成交率记录”：

- **广播对象越多，Footprint 越大**：把同一笔大宗 RFQ 同时发给过多做市商，等同于向市场广播“某结构有大额需求”，报价方可能联合同向偏移或提前在对冲腿布局；这与 OTC 外汇聚合器同时询价的赢家诅咒与信息泄漏同源，参见 [OTC 外汇微结构与聚合器泄漏卡](otc-fx-microstructure-last-look-and-internalization.md)。
- **保护 `taker_rating`**：把 RFQ 当免费期权反复询价而不成交，会在满足“双边均有报价且首报在 2 分钟内到达”的条件下把未成交名义权重计入**分子** `unfilled_weight`，持续推高未成交比并反噬后续报价质量；正常风控撤单同样可能计入分子，执行台须严格管控询价纪律并核对交易所最新口径。
- **双边信用与非中央清算边界**：现货 OTC（如做市商双边协议）不享有交易所中央清算对手方保障，存在信用、结算与对手方冻结风险；Deribit Block RFQ 属交易所规则框架内设施，但不能把它等同于所有加密 OTC 场所。具体平台门槛与费率未列入本文的数值不得默认套用，见[交易所真实度与对手方风险卡](exchange-por-forensics-and-counterparty-clawback.md)。

---

## 5. 失效边界、陷阱与反面证据

1. **把场外 50.6% 误当暗池份额**：ATS 暗池仅约全市场 9.5%，其余约 41% 是 Wholesaler 与 SDP；用 50.6% 估计暗池深度或 Ping 概率会高估约 5 倍。做美股执行研究时必须先按 venue code 区分 TRF 中的 ATS、Wholesaler 与 SDP。
2. **低流动性小盘股盲目挂暗池**：由 $p_d^*$ 公式可见，$p_d$ 从 0.60 降到 0.20 即可让期望净节省转负；Buti et al. (2017) 的理论模型预测同样指出暗池成交占比在盘口厚、价差窄的股票中更高。小盘股暗池挂单应设置更严格的追价熔断或直接走明盘。
3. **把中点暗池当成无逆向选择**：暗池成交同样承担 $\text{AS}_{\text{dark}}$；Zhu (2014) 指出知情交易者会在暗池拥挤并自选择，非展示 CLOB 型暗池比纯中点暗池更吸引知情流；当流动性交易者失衡方向与知情者相反时，暗池还可能扭曲价格推断。$Q/2 \le \text{AS}_{\text{dark}}$ 时中点暗池即使满额成交也不划算。
4. **MAQ 一刀切**：门槛过低挡不住 100 股探测；门槛过高会把 $p_d$ 压到盈亏平衡以下并放大残单追价。MAQ 必须按母单规模、标的 ADR/盘口深度与波动率动态设置，而不是全市场统一常数。
5. **Form ATS-N 分层与周报时滞被忽略**：分层是静态规则且存在被允许对手方的残余泄漏；Rule 6110 周报 Tier 1 延迟 2 周、其他 4 周，无法用于当日实时风险判断。用滞后 ATS 份额做实时路由权重会系统性滞后。
6. **Deribit RFQ 规则外推与过宽广播**：25 BTC 是官方示例门槛而非所有结构通用；`taker_rating` 在满足双边报价且首报 2 分钟内到达时，会把撤销/过期名义权重计入**分子** `unfilled_weight`，频繁试探或无序撤单会反噬后续报价质量；把 RFQ 广播给过多做市商会制造 Footprint 泄漏。公开数据流最长 8 小时延迟披露也意味着公开成交数据存在信息时滞。
7. **把交易所 RFQ 与双边现货 OTC 混同**：双边现货 OTC 的信用、结算与冻结条款由双边协议决定，不享有交易所中央清算对手方保障；未核实平台的最低门槛、费率与撤销规则不能直接套用 Deribit 数值。

---

## 关联卡片

- [美股订单路由、Wholesaler 内部化与 PFOF](us-equity-order-routing-pfof-and-internalization.md)
- [Markout 曲线与逆向选择实证审计：做市商与限价执行的生死诊断](markout-and-adverse-selection-audit.md)
- [OTC 外汇微结构：Last Look 期权、聚合器泄漏与做市商内部化](otc-fx-microstructure-last-look-and-internalization.md)
- [做市商侧 RFQ 定价引擎：五态删失 Hit-Ratio、赢家诅咒与聚合器晋升门控](rfq-dealer-pricing-engine-hit-ratio-and-winners-curse.md)
- [倒挂费率场所（Inverted Venues）、复杂订单类型与队列经济学](inverted-venues-complex-order-types-and-queue-economics.md)
- [跨场所智能订单路由（SOR）：费率修正合并簿、延迟均衡化与抵押品影子成本路由](multi-venue-sor-latency-equalization-and-collateral-routing.md)
- [执行引擎（EMS）母子单状态机、原生与合成冰山单及崩溃断点续传](ems-parent-child-fsm-iceberg-and-crash-resumption.md)
- [自成交预防（STP/SMP）与洗售合规](self-trade-prevention-stp-smp-and-wash-trade-compliance.md)
- [交易所真实度审计（Vol/PoR 与 OI/PoR）与对手方冻结回滚风险](exchange-por-forensics-and-counterparty-clawback.md)
