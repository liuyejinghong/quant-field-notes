---
id: ind-trade-direction-classification-lee-ready-tick-bvc
title: "交易方向分类：Tick Rule、Lee-Ready 与 BVC 的口径、误差传播与审计"
domain: 09-indicators-factors
subdomain: order-flow
kind: concept
markets: [equities, futures, crypto-spot, crypto-perp]
tags: [trade-classification, lee-ready, tick-rule, bulk-volume-classification, aggressor, order-flow, cvd, vpin]
evidence: peer-reviewed
sources:
  - "Lee, C. M. C. & Ready, M. J. (1991), Inferring Trade Direction from Intraday Data, Journal of Finance 46(2):733–746, https://doi.org/10.1111/j.1540-6261.1991.tb02683.x"
  - "Easley, D., López de Prado, M. & O'Hara, M. (2012), Flow Toxicity and Liquidity in a High-frequency World, Review of Financial Studies 25(5):1457–1493, https://doi.org/10.1093/rfs/hhs053"
  - "Easley, D., López de Prado, M. & O'Hara, M. (2012), The Volume Clock: Insights into the High-Frequency Paradigm, The Journal of Portfolio Management 39(1):19–29, https://doi.org/10.3905/jpm.2012.39.1.019"
  - "Chakrabarty, B., Pascual, R. & Shkilko, A. (2015), Evaluating trade classification algorithms: Bulk volume classification versus the tick rule and the Lee-Ready algorithm, Journal of Financial Markets 25:52–79, https://doi.org/10.1016/j.finmar.2015.06.001"
  - "Binance Developer Docs（Aggregate Trades 与行情流，字段 m / isBuyerMaker）, https://developers.binance.com"
  - "Hyperliquid Docs（WebSocket subscriptions 的 WsTrade 字段 side/users，userFills 字段 crossed）, https://hyperliquid.gitbook.io/hyperliquid-docs"
updated: 2026-12-21
summary: "逐笔成交方向分类的三种口径（Tick Rule、Lee-Ready、BVC）与原生 taker 标志校验；非零均值分类误差会线性污染 CVD、Footprint 与 VPIN。"
---

# 交易方向分类：Tick Rule、Lee-Ready 与 BVC 的口径、误差传播与审计

> **核心判断**：CVD、Footprint 与 VPIN 的输入都是“主动买量 vs 主动卖量”，而公开逐笔里真正缺失的正是**发起方（aggressor）**。Tick Rule 与 Lee-Ready 逐笔猜测方向，BVC 只在成交量桶级别按价格变化分配体积；分类误差一旦均值不为零，就不会随样本增大而抵消，而是按成交量线性累积进 CVD、扭曲 Footprint 对角线并抬高 VPIN 分子。

## 1. Aggressor 定义与分类对象

- **Aggressor（主动方 / 发起方）**：在成交瞬间跨越买卖价差、吃掉对手方挂单的一方；主动买吃掉卖一，主动卖砸向买一。
- **真实方向 $d_t \in \{+1, -1\}$**：由逐笔成交的真实发起方决定；公开 tape 通常只给成交价、成交量与（部分市场的）maker 标志，并不天然带 $d_t$。
- **分类误差**：$\hat d_t = d_t + e_t$，其中 $e_t \in \{-2, 0, +2\}$（买误判为卖记 $-2$，反之记 $+2$）。逐笔 Delta 估计为 $\hat\Delta_t = \hat d_t V_t$，误差项 $e_t V_t$ 直接进入 CVD、Footprint 与 VPIN 的计算；偏差结构（零均值随机 vs 非零均值系统）决定下游指标只是多了噪声，还是整体发生漂移。

| 方法 | 输入 | 输出粒度 | 核心假设 |
| :--- | :--- | :--- | :--- |
| Tick Rule | 成交价序列 | 逐笔 | 价格上行=买、下行=卖，零价变沿用上一方向 |
| Lee-Ready (1991) | 成交价 + 当时买卖报价中点 | 逐笔 | 偏离中点用报价规则，正中点退回 Tick Rule |
| BVC (Easley et al., 2012) | 成交量桶内子 bar 的价格变化 | 桶级体积分配 | 标准化价格变化的 CDF 值 = 该子 bar 的买方占比 |
| 原生 taker 标志 | 交易所逐笔消息 | 逐笔 | 交易所标记的 maker/taker 角色真实，且字段语义已核对 |

## 2. Tick Rule 与 Lee-Ready（1991）

### 2.1 Tick Rule

1. 第 $t$ 笔成交价 $P_t > P_{t-1}$ → 主动买（$+1$）；
2. $P_t < P_{t-1}$ → 主动卖（$-1$）；
3. $P_t = P_{t-1}$（零价变）→ 沿用上一笔非零方向；首笔无历史时必须约定初始值（如固定 $+1$ 或按报价规则），并写入文档。

Tick Rule 的弱点：它在趋势段把报价下移后的卖一成交（真实主动买）判成主动卖；在正中点成交上，零价变更会沿用错误方向。

### 2.2 Lee-Ready 算法

Lee & Ready（1991）在同一批日内成交与报价数据上评估把逐笔成交分为市场买/卖单的替代方法，核心两步：

1. **报价规则（quote rule）**：成交价高于当时买卖价差中点 $M_t = (B_t + A_t)/2$ → 主动买；低于中点 → 主动卖。
2. **正中点退回 Tick Rule**：当 $P_t = M_t$（价格恰在正中点，报价规则无信息）时，使用 Tick Rule（第 2.1 节）。

Lee & Ready (1991) 摘要即指出 `trades inside the spread are not readily classifiable`，正中点成交必须退回 Tick Rule 的原因也在于此。

关于原始实现“用 5 秒滞后报价避免报价先于成交更新”的做法，仅见于二次文献转述；该文原始样本上的具体准确率、分股票/分市场数值不在本卡引用范围，落地时必须在自己的市场与数据源上自测。

## 3. BVC：桶内按价格变化 CDF 分配体积

Easley、López de Prado 与 O'Hara（2012）提出 Bulk Volume Classification（BVC），把分类粒度从逐笔换成成交量桶 $\tau$（Volume Clock 与 VPIN 聚合见 [VPIN 卡](../04-execution-microstructure/vpin-and-order-flow-toxicity.md)）：

$$V_\tau^B = \sum_{j=1}^{J} \frac{V_\tau}{J}\, F\!\left(\frac{P_{\tau,j} - P_{\tau,j-1}}{\sigma_{\Delta P}}\right), \qquad V_\tau^S = V_\tau - V_\tau^B$$

- $J$ 为桶内子 bar 数，$P_{\tau,j}$ 为子 bar 末价，$\sigma_{\Delta P}$ 为价格变化的标准化尺度（通常取滚动桶样本标准差）。
- $F$ 的实现存在两种口径：Easley, López de Prado & O'Hara (2012a) 原文采用**标准正态 $\Phi$**，后续工作论文 / 2016 JFE / 作者 slide 改用 **Student-t CDF**。两者不可混搭：同一 $\sigma_{\Delta P}$ 下厚尾 t 分布与正态给出不同的 $F$ 值；研究与实盘必须写明所用分布、自由度或窗口，跨实现对比前先统一口径。
- BVC 输出的是桶级连续体积分配，不是逐笔真实 aggressor；不能用它重构单笔方向或逐笔 Footprint 对角格。

## 4. 实证排序与原生标志校验

### 4.1 Tick Rule / Lee-Ready vs BVC

Chakrabarty、Pascual 与 Shkilko（2015）在大样本股票上比较三者：Tick Rule（TR）与 Lee-Ready（LR）的分类准确率显著优于 BVC。该文具体准确率与样本年份未在本卡展开，且股票样本不能直接外推加密永续、期权或跨所聚合成交；可用的部分是排序方向与警示——BVC 的桶内价格分配在波动与活动放大时更易偏离真实方向，逐笔规则的误差则常与报价滞后及正中点/零价变的处理相关（具体结构须在本地样本自测）。

### 4.2 交易所原生字段：Binance 与 Hyperliquid

- **Binance**：Aggregate Trades 的 `m` 字段（`isBuyerMaker`）表示“买方是否为 maker”。`m = true` 时买方是 maker，主动方是卖方（taker sell）；`m = false` 时买方是 taker（taker buy）。现货与衍生品文档同时出现 `m` 与 `isBuyerMaker` 命名，接入时必须按具体端点逐字段核对。
- **Hyperliquid**：`WsTrade` 含 `side` 与 `users: [buyer, seller]`；`userFills` 含 `crossed` 布尔字段（是否为 taker）。官方已读 schema **未定义** `side` 的 `B`/`A` 语义是买还是卖——不得凭首字母猜测，须用 `users` 数组或 `crossed` 字段交叉校验后再使用。原生 taker 标志也非无损：聚合成交、自成交、隐藏单/冰山、跨所对冲与时间戳对齐，都会让“交易所标记的 taker”偏离经济意义上的主动方向。

## 5. 分类误差如何系统污染 CVD、Footprint 与 VPIN

记真实主动买/卖量为 $V^B$、$V^S$，把「误判入买量」「误判出买量」「误判入卖量」「误判出卖量」分别记为 $e_{\mathrm{in}}^B$、$e_{\mathrm{out}}^B$、$e_{\mathrm{in}}^S$、$e_{\mathrm{out}}^S$，则 $\hat V^B = V^B + e_{\mathrm{in}}^B - e_{\mathrm{out}}^B$、$\hat V^S = V^S + e_{\mathrm{in}}^S - e_{\mathrm{out}}^S$，于是 $\hat\Delta = \Delta + \text{bias} + \text{noise}$。

- **零均值随机误差**：当 $\mathbb{E}[e_t V_t]=0$ 且与成交量独立时，聚合均值/净占比的标准差按 $1/\sqrt{N}$ 收缩（方差按 $1/N$），累积 CVD 无偏但噪声标准差随 $\sqrt{N}$ 增长，通常可接受。**非零均值系统误差**则不同：当误差与价格趋势、报价更新方向或活动水平相关时，$\mathbb{E}[e_t V_t] \ne 0$，CVD 获得随成交量线性增长的漂移项，图表上表现为持续单边背离。
- **对 CVD 的污染**：非零均值误差累积成假的单边净主动流；报价整体下移时，Tick Rule 会把卖一成交的主动买判成卖（第 6 节算例），使 CVD 系统性偏空。
- **对 Footprint 的污染**：把桶级 BVC 输出直接填入价位级对角格，会制造并不存在的价位失衡，伪装成被动吸收或假突破；逐笔规则在正中点成交上的零价变沿用，则会在趋势段放大同向偏误。
- **对 VPIN 的污染**：VPIN 分子是 $|V^B - V^S|$ 的滚动和；分类偏差会把 $|V^B - V^S|$ 与波动率、活动水平绑定，使毒性读数由价格变化本身机械推高，而非知情交易增加。上线前用同一份逐笔数据分别以原生标志与推断方法计算 VPIN 并比较差异，是必要的口径检查。

## 6. 可执行验算：Tick Rule vs Lee-Ready vs BVC

下面用 12 笔合成成交（2 个桶、每桶 6 笔）对比三者，覆盖偏离中点、正中点、报价下移中的卖一成交三类边界；真值由 `true_side` 给出。

```python
import numpy as np
from math import erf, sqrt

def Phi(z):
    return 0.5 * (1.0 + erf(z / sqrt(2.0)))  # 正态 CDF；改用 t 分布 CDF 时须全流程统一

# (bid, ask, price, size, true_side): true_side +1 = 主动买, -1 = 主动卖
trades = [
    (99.9, 100.1, 100.1, 4, +1),   # 1 卖一价 -> 报价规则为买
    (99.9, 100.1, 100.0, 3, +1),   # 2 正中点、100.0 < 100.1 下跌 tick -> Tick Rule 给 -1（真值 +1，误判）
    (99.9, 100.1, 100.0, 2, -1),   # 3 正中点、零价变沿用 -1（真值 -1，恰好判对）
    (100.0, 100.2, 100.2, 5, +1),  # 4 卖一价、上涨 -> 买
    (100.0, 100.2, 100.0, 3, -1),  # 5 买一价 -> 卖
    (100.1, 100.3, 100.3, 4, +1),  # 6 卖一价 -> 买
    (100.0, 100.2, 100.2, 6, +1),  # 7 卖一价但低于前价 -> 报价规则买 / Tick Rule 卖
    (99.9, 100.1, 100.0, 2, -1),   # 8 正中点、下跌 -> Tick Rule 卖
    (99.9, 100.1, 99.9, 3, -1),    # 9 买一价 -> 卖
    (99.8, 100.0, 99.8, 4, -1),    # 10 买一价 -> 卖
    (99.8, 100.0, 100.0, 2, -1),   # 11 卖一价（100.0 > 中点 99.9）-> 报价规则给 +1（真值 -1，LR 误判）
    (99.7, 99.9, 99.9, 5, +1),     # 12 卖一价、低于前价 -> 报价规则买 / Tick Rule 卖
]
prices = np.array([t[2] for t in trades])
true_side = np.array([t[4] for t in trades])

def tick_rule(p, first=+1):
    out, prev = [], first
    for i in range(len(p)):
        prev = prev if i == 0 or p[i] == p[i - 1] else (+1 if p[i] > p[i - 1] else -1)
        out.append(prev)
    return np.array(out)

def lee_ready(rows, first=+1):
    tick = tick_rule(np.array([r[2] for r in rows]), first)
    return np.array([+1 if r[2] > (r[0] + r[1]) / 2 else (-1 if r[2] < (r[0] + r[1]) / 2 else tick[i])
                     for i, r in enumerate(rows)])

def bvc_buckets(rows, bucket_trades=6, sub_bars=3):
    blocks = [rows[i:i + bucket_trades] for i in range(0, len(rows), bucket_trades)]
    lasts = []
    for blk in blocks:
        p = np.array([r[2] for r in blk])
        lasts.append(np.array([p[e[-1]] for e in np.array_split(np.arange(len(blk)), sub_bars)]))
    per_bucket_diffs = []
    prev_last = None
    for bi, (blk, last) in enumerate(zip(blocks, lasts)):
        # 每桶显式前置 P_{tau,0}：首桶约定取桶内首笔成交价，次桶取上一桶末价
        p0 = blk[0][2] if bi == 0 else prev_last
        diffs = np.diff(np.concatenate([[p0], last]))
        assert len(diffs) == sub_bars
        per_bucket_diffs.append(diffs)
        prev_last = last[-1]
    sigma = np.std(np.concatenate(per_bucket_diffs), ddof=1)
    out = []
    for blk, diffs in zip(blocks, per_bucket_diffs):
        V = sum(r[3] for r in blk)
        V_B = sum((V / sub_bars) * Phi(x / sigma) for x in diffs)
        out.append((V, V_B, V - V_B))
    return sigma, out

tick, lr = tick_rule(prices), lee_ready(trades)
sigma, buckets = bvc_buckets(trades)
print("tick_rule_acc=%.4f lee_ready_acc=%.4f" % ((tick == true_side).mean(), (lr == true_side).mean()))
print("sigma_dP=%.6f" % sigma)
for i, (V, VB, VS) in enumerate(buckets):
    sl = trades[i * 6:(i + 1) * 6]
    tB, tS = sum(r[3] for r in sl if r[4] == +1), sum(r[3] for r in sl if r[4] == -1)
    print("bucket%d V=%d true_B/S=%d/%d bvc_B/S=%.2f/%.2f" % (i + 1, V, tB, tS, VB, VS))
```

输出（`tick_rule_acc=0.6667`、`lee_ready_acc=0.8333`、`sigma_dP=0.196638`）：Tick Rule 的四次误判是第 2、7、11、12 笔——第 2 笔 `100.0 < 100.1` 为下跌 tick，Tick Rule 给 `-1`（真值 `+1`）；第 3 笔零价变沿用 `-1`（真值 `-1`，恰好判对）。Lee-Ready 在报价高于中点时纠正了第 7、12 笔（报价规则 `+1`），但自身仍错两笔：第 2 笔恰在正中点、退回 Tick Rule 得 `-1`（真值 `+1`），第 11 笔高于中点给 `+1`（真值 `-1`）。BVC 每桶显式前置 $P_{\tau,0}$（首桶约定取桶内首笔成交价，次桶取上一桶末价 `100.3`），对全部 `J=3` 个差分求和：桶 1 真实买卖量为 `16/5`，BVC 分出 `12.92/8.08`，仍低估买方失衡；桶 2 真实为平衡的 `11/11`，BVC 因价格下行分得 `6.69/15.31`，凭空造出净卖失衡。这正是价格变化驱动分类的机械偏误。注：玩具示例的 $\sigma_{\Delta P}$ 用全部 6 个差分在全样本内直接计算，仅作演示简化；实盘须用滚动历史窗口估计，避免前视。

## 7. 失效边界与审计清单

- **分布口径混搭**：t 分布 CDF 与正态 $\Phi$ 的 BVC 结果不可比；$F$、$\sigma_{\Delta P}$ 窗口、自由度与子 bar 切法必须版本化。
- **样本外推禁区**：Lee-Ready 与 Chakrabarty 等的准确率来自历史股票样本，不能当作加密永续、小 tick 永续或跨所加权聚合的固定准确率；5 秒滞后报价同样仅见于二次文献转述，不得当作跨市场默认值。
- **Schema 语义未定义**：Hyperliquid `WsTrade.side` 的 `B`/`A` 在已读官方 schema 未定义；Binance `m`/`isBuyerMaker` 命名随端点变化。硬编码首字母或照搬旧端点字段是高频线上事故源。
- **聚合与隐藏单**：即使使用原生 taker 标志，冰山单、聚合消息与跨所套保也会让单所 CVD 出现来源不明的单边漂移。

审计清单：

- [ ] 记录数据端点、字段名与语义核对日期；Hyperliquid 用 `users`/`crossed` 交叉验证 `side`；
- [ ] 声明分类方法、$F$ 分布（t 或 $\Phi$）、$\sigma_{\Delta P}$ 窗口、零价变与首笔约定；BVC 须声明子 bar 切法与每桶前置 $P_{\tau,0}$ 约定；
- [ ] 在有真值标注的样本上统计准确率、混淆矩阵与**平均带符号误差** $\mathbb{E}[e_t V_t]$，不能只看准确率；
- [ ] 用原生标志与推断方法各算一条 CVD/VPIN，差异超阈值时停止将推断结果用于信号；禁止把 BVC 桶级输出直接填入逐笔 Footprint 对角格；
- [ ] 只使用滚动净占比或 Z-Score，严禁把未经校正的绝对 CVD 当因子（见 [CVD 卡](cvd-and-order-flow-delta.md)）。

## 关联卡片

- [主动买卖差 Delta、累积成交量差 CVD 与背离陷阱](cvd-and-order-flow-delta.md)
- [知情交易概率 PIN/VPIN 与订单流毒性预警](../04-execution-microstructure/vpin-and-order-flow-toxicity.md)
- [Maker-First 被动限价执行与逆向选择控制](../04-execution-microstructure/maker-first-and-adverse-selection.md)
- [成交量分布 Volume Profile 与 Footprint 足迹图微结构](volume-profile-and-footprint-microstructure.md)
- [L3/MBO 原生冰山单检测与被动吸收统计量](../04-execution-microstructure/l3-mbo-iceberg-detection-and-passive-absorption.md)
