---
id: ind-streaming-indicators-numerical-stability-and-structure
title: "流式指标 O(1) 数值稳定性与无重绘市场结构原语"
domain: 09-indicators-factors
subdomain: streaming-computation
kind: indicator
markets: [equities, futures, crypto-perp, fx]
tags: [streaming-indicators, welford, catastrophic-cancellation, vwap, supertrend, market-structure, bos-choch, fvg, prefix-parity, repainting]
evidence: peer-reviewed
sources:
  - "Welford, B. P. (1962), Note on a Method for Calculating Corrected Sums of Squares and Products, Technometrics 4(3), 419–420, DOI 10.1080/00401706.1962.10490022"
  - "Chan, T. F., Golub, G. H., & LeVeque, R. J. (1983), Algorithms for Computing the Sample Variance: Analysis and Recommendations, The American Statistician 37(3), 242–247, DOI 10.1080/00031305.1983.10483115"
  - "nardew/talipp v2.7.0（MIT）源码审计：indicators/StdDev.py L40-41、BB.py L56-71、EMA.py L38-42、Indicator.py L144-152、SuperTrend.py L92-129"
  - "greyblake/ta-rs（MIT）源码审计：src/indicators/standard_deviation.rs L92-107、L109"
  - "TA-Lib/ta-lib main 分支（commit `3e2c16cc`，BSD-3-Clause）源码审计：src/ta_func/ta_VAR.c L125-132、L147、L178-181、L205-219、L228-231；ta_STDDEV.c L105-136 与 TA_STDDEV_Stream 系列 API；遗留 master 分支仍为朴素 mean2 - mean1^2；仅该 commit 已读，未断言 v0.8.4 含同批补丁"
  - "TulipCharts/tulipindicators v0.9.1（LGPL-3.0）源码审计：indicators/bbands.c L47-73、var.c L43-61"
  - "Menooker/KunQuant（Apache-2.0）源码审计：doc/Stream.md 的 output_layout=\"STREAM\" 与 kr.StreamContext 流式模式"
updated: 2026-12-20
summary: "固化 EMA/Wilder、VWAP/SuperTrend 与 Welford 滑窗方差 O(1) 递推的数值边界，对比 5 个开源库方差与流式源码，并给出 Swing/BOS/CHoCH/FVG 双时间戳与 Prefix-Parity 契约。"
---

# 流式指标 O(1) 数值稳定性与无重绘市场结构原语

> **核心判断**：流式指标的误差不是抽象精度问题，而是三条硬边界：滑窗方差必须用稳定递推并加周期重锚与 `max(·, 0)` 钳制，否则 `float32` 在 10 万级价位上可把真方差 67.74 算成 0 甚至负数；均线、VWAP、SuperTrend 的增量状态必须定义未初始化、零成交量与零分母契约；一切 Swing/BOS/CHoCH/FVG 结构原语必须显式分离极值时间 `(pivot_bar, pivot_time)` 与确认时间 `(confirmed_bar, confirmed_time)`，并以“全量截断 ≡ 逐 Bar 流式推进”的 Prefix-Parity 作为唯一验收标准。

---

## 1. 经典指标 O(1) 流式递推与边界契约

### 1.1 EMA / Wilder RMA 增量差形式

指数平滑统一写成“上一状态 + 系数 × 残差”的增量差形式，避免每次重算长窗口：

$$
\text{EMA}_t = \text{EMA}_{t-1} + \alpha\,(x_t - \text{EMA}_{t-1}), \qquad \alpha = \frac{2}{p+1}
$$

Wilder RMA（用于 RSI、ATR、ADX）取 $\alpha = 1/p$，与 EMA 的 $2/(p+1)$ 是两套不同常数。两者都必须明确预热期种子：前 $p$ 根用 SMA 起种，或首根直接起种，跨库迁移前需逐 bar 对齐。**平价市场零分母**：RSI 的分母为平均涨幅与平均跌幅之和，当两者同时为 0（连续平价）时，按契约输出 50 或 `NaN`，绝不能直接相除产生 `NaN` 污染状态；零成交量窗口的 VWAP 同样返回 `None`/`NaN` 而不是 0。

### 1.2 Rolling / Anchored VWAP：环形队列与周期重锚防漂移

窗口成交量加权均价维护两个累加器与一个定长环形队列：

$$
\text{VWAP}_t = \frac{\sum_{i=t-W+1}^{t} P_i V_i}{\sum_{i=t-W+1}^{t} V_i}, \qquad \text{sum\_v}_t > 0
$$

每来一根新 bar，加入新 `P*V` 与 `V`，弹出队首旧值并从累加器减去。浮点减法会随窗口滑动累积舍入误差（流式上报与批量回算出现尾数漂移），因此必须每 $K$ 根用缓冲内的原始值做一次 `math.fsum` 两遍重算（周期重锚）。Anchored VWAP 在锚定事件（财报、缺口、时段开盘）重置队列并清空累加器；长锚定区间同样需要周期重锚，防止减出大数吃小数。

### 1.3 Welford 1962 与 Chan-Golub-LeVeque 1983：抗灾难性消减方差

朴素单趟公式 $\hat\sigma^2 = \frac{1}{n}\sum x_i^2 - \bar x^2$ 在均值远大于标准差时会发生灾难性消减。Welford (1962) 的在线递推改为维护均值与二阶中心矩：

$$
\mu_n = \mu_{n-1} + \frac{x_n-\mu_{n-1}}{n}
$$

$$
M_{2,n} = M_{2,n-1} + (x_n-\mu_{n-1})(x_n-\mu_n), \qquad \hat\sigma_n^2 = \frac{M_{2,n}}{n}
$$

Chan、Golub 与 LeVeque (1983) 系统分析了单趟、平移、两遍与成对算法的误差选型。固定滑窗需要移除旧值，双端 Welford 的更新式（与 `greyblake/ta-rs` 实现同构）为：

$$
\mu' = \mu + \frac{x_{\text{in}}-x_{\text{out}}}{W}, \qquad M_2' = M_2 + (x_{\text{in}}-x_{\text{out}})(x_{\text{in}}-\mu' + x_{\text{out}}-\mu)
$$

输出前必须钳制 $\sigma = \sqrt{\max(M_2'/W,\, 0)}$，并每隔 $K$ 步或当 $M_2$ 跌破峰值比例阈值时，用缓冲内原始值做两遍重算与平移重锚。下文参考代码使用等价的先 `_remove` 再 `_add` 两步分解完成滑窗更新，与 `ta-rs` 单步合并式代数等价，仅浮点路径略有差异；且只演示固定步长 `reanchor_every` 重锚，按方差峰值比例阈值触发重锚的实现见 TA-Lib `ta_VAR.c`。关键警示：Welford 只解决全样本递推的消减问题，**固定滑窗的减出旧值仍会漂移**，不能声称永不漂移。

另外，`variance()` / `std()` 在空窗或预热未满（`n < window`）时必须返回 `None`，不能用 `0.0` 假装有效值；`reanchor_every` 只允许 `None` 或正整数，传 `<= 0` 必须抛 `ValueError`。

### 1.4 SuperTrend 棘轮状态机

以 ATR 构造基础上下轨，再用“只收紧不放松”的棘轮生成最终轨道：

$$
\text{basicU}_t = \frac{H_t+L_t}{2} + m\,\text{ATR}_t, \qquad \text{basicL}_t = \frac{H_t+L_t}{2} - m\,\text{ATR}_t
$$

$$
\text{finalU}_t = \begin{cases}\min(\text{basicU}_t,\ \text{finalU}_{t-1}), & C_{t-1}\le \text{finalU}_{t-1}\\ \text{basicU}_t, & \text{otherwise}\end{cases}
$$

下轨对称取 $\max$。方向翻转由收盘价穿越最终轨道触发：$C_t > \text{finalU}_{t-1}$ 转多、$C_t < \text{finalL}_{t-1}$ 转空。ATR 预热完成前必须输出未初始化状态（如 `None`/枚举），不能以 0 或首根收盘假装有效轨道；`ATR = 0` 的平价段需冻结轨道并跳过翻转判定。

---

## 2. 4+1 个开源指标库方差与流式源码对照

| 项目/版本 | 许可 | 方差/流式实现事实（源码审计） | 数值与流式后果 |
| :--- | :--- | :--- | :--- |
| `nardew/talipp` v2.7.0 | MIT | `StdDev.py` L40-41 每 bar 在当前窗口上先算均值、再算偏差平方和（两遍稳定但 $O(\text{period})$）；`EMA.py` 前 `period` 用 SMA 种子后 $O(1)$ 递推；`Indicator.py` L144-152 的 `update(value)=remove()+add(value)` 支持覆盖未闭合末 Bar | 数值稳定来自两遍 $O(\text{period})$ 重算，不可称流式 $O(1)$；`SuperTrend.py` 预热期返回 `None`，首个有效 Bar 输出 `0` 且趋势判为 UP |
| `greyblake/ta-rs` | MIT | `standard_deviation.rs` L92-107：增长阶段用 Welford；满窗后双端 Welford 更新，随后 `if m2 < 0 { m2 = 0 }`；L109 输出 `sqrt(m2/count)` | 负方差已钳 0，但 `f64` 滑窗长期无周期重锚，极端浮点漂移风险仍存 |
| `TA-Lib/ta-lib` `main` 分支（commit `3e2c16cc`） | BSD-3-Clause | `ta_STDDEV.c` 委托 `TA_VAR`；该 commit 另有 `TA_STDDEV_Stream/Update/Peek/Close` 状态机。`ta_VAR.c` L125-132 先以窗口首值为 shift 中心化；L147/L178-181 在方差低于 `1e-6*peakMeanValue2` 或每 `32*period` 窗强制两遍重算并更换 shift；L205-219 仍过小时改用当前值重锚；L228-231 将低于 `1e-12*mean2` 的残差/负方差钳 0 | 工程上最完整的滑窗方差防漂移范式；仅 `main` 分支该 commit 已读，遗留 `master` 分支仍为朴素 `mean2 - mean1^2`，不能断言 v0.8.4 已含同批补丁 |
| `TulipCharts/tulipindicators` v0.9.1 | LGPL-3.0 | `bbands.c` L47-73 与 `var.c` L43-61 使用 `sum += x; sum2 += x*x` 后 `sqrt(sum2*scale - (sum*scale)^2)`，无 shift、无 `max(var,0)`、无重锚 | 高价低波数据可因微负方差开根号得到 `NaN`；闭源商业动态链接需评估 LGPL-3.0 可替换库义务 |
| `Menooker/KunQuant` | Apache-2.0 | `doc/Stream.md` 证实 `output_layout="STREAM"` 与 `kr.StreamContext`：按 tick 对 `num_stock`（8 的倍数）调用 `pushData → run() → getCurrentBuffer`，返回数组仅在下一次 push/run 前有效（须 `[:]` 拷贝），并提供 `serializeStates` 续跑 | 真正流式执行框架；本卡仅确认其流式模式存在，不重复 `alpha158` 卡里 `CompOp.py` 的 WindowedVar 细节 |

结论：只有明确区分“两遍精确但 $O(\text{period})$”“$O(1)$ 但需周期重锚”“有保护但无周期重锚”“无保护”四类实现，流式迁移与跨库对比才有意义。

---

## 3. 跨流派无重绘市场结构原语因果状态机

### 3.1 双时间戳与 Swing 定义

任何结构事件都显式保存两组时间字段：极值所在位置 `(pivot_bar, pivot_time)` 与最早确认位置 `(confirmed_bar, confirmed_time)`，强制 `confirmed_bar >= pivot_bar` 且 `confirmed_time >= pivot_time`。左右窗 $(L, R)$ 的摆动高/低定义为：在 $k$ 处形成 Swing High 并于 $t=k+R$ 确认，当且仅当

$$
H_k > \max_{i\in[k-L,k-1]} H_i \;\land\; H_k \ge \max_{j\in[k+1,k+R]} H_j
$$

Swing Low 对称：左侧严格小于、右侧非严格小于等于。左侧严格 `>` 保证平顶不重复计数，右侧非严格 `>=` 让最左峰能在右窗填满时立即确认：平顶序列 `[1,3,3,3,1]` 在 $L=R=1$ 下只产出 $k=1$、确认于 $t=2$ 的单个高点。

### 3.2 BOS / CHoCH：收盘突破并消费枢轴

维护当前趋势方向 $d\in\{0,+1,-1\}$ 与尚未被消费的已确认枢轴队列。收盘价严格上破最近一个已确认 Swing High（$C_t > S_H^{\text{conf}}$）时，`while` 一次性弹出并消费该收盘已穿越的全部同方向活跃枢轴（每 Bar 每方向最多产生 1 个事件，取最新有效枢轴发事件）：若 $d=-1$ 标记 **CHoCH**（逆势结构切换），否则标记 **BOS**（顺势延续）；下破 Swing Low 对称。突破事件只允许落在确认后的突破 Bar 上，触发价为该 Bar 收盘价，不得回填到枢轴 Bar 或极值价。

### 3.3 三根 K 线 FVG 生命周期

第 $t$ 根收盘确认看多 FVG 当且仅当 $L_t > H_{t-2}$，缺口区间 $[H_{t-2}, L_t]$ 在 $t$ 收盘才可用；看空 FVG 为 $H_t < L_{t-2}$，区间 $[H_t, L_{t-2}]$。生命周期严格按后续 Bar（$t'>t$）推进：看多缺口先被 `low` 进入上沿转为 `PARTIALLY_MITIGATED`，随后 `low <= H_{t-2}` 转为 `FULLY_MITIGATED`；单根 Bar 一次性穿越全幅时允许 `OPEN → FULLY_MITIGATED` 直接跳转。看空缺口按 `high` 对称处理。

```mermaid
stateDiagram-v2
    [*] --> OPEN: 第 t 根收盘确认缺口
    OPEN --> PARTIALLY_MITIGATED: 后续 Bar 进入缺口未完全回补
    OPEN --> FULLY_MITIGATED: 后续 Bar 一次性穿越全幅
    PARTIALLY_MITIGATED --> FULLY_MITIGATED: 后续 Bar 触及缺口远边界
    FULLY_MITIGATED --> [*]
```

### 3.4 Prefix-Parity 测试准则

对任意截断点 $T$，令 $\text{Stream}(0..T)$ 为逐 Bar 流式推进到 $T$ 产出的事件集合，$\text{Full}(0..N-1)$ 为全量运行结果，则必须满足

$$
\text{Stream}(0..T) \equiv \{\, e \in \text{Full}(0..N-1) : e.\text{confirmed\_bar} \le T \,\}
$$

逐字段比较事件类型、枢轴时间/价格、确认时间与触发价，并额外施加未来扰动测试：篡改 $T$ 之后的数据不得改变 $T$ 时刻任何输出。只验证最终图形形状不构成无重绘证明。

---

## 4. 可运行 Python 参考实现

以下代码同时包含 `RollingWelfordStd`（周期重锚 + 负方差钳 0 + `float32` 10 万价位消减验算）与 `CausalStructureEngine`（Swing/BOS/CHoCH/FVG + Prefix-Parity 测试）：

```python
import math
import struct
from collections import deque
def f32(x):
    return struct.unpack("f", struct.pack("f", x))[0]
class RollingWelfordStd:
    def __init__(self, window, reanchor_every=1024):
        if window < 2:
            raise ValueError("window must be >= 2")
        if reanchor_every is not None and reanchor_every <= 0:
            raise ValueError("reanchor_every must be None or > 0")
        self.window, self.reanchor_every = window, reanchor_every
        self.buf, self.n, self.mean, self.m2, self.updates = deque(), 0, 0.0, 0.0, 0
    def _remove(self, x):
        if self.n == 1:
            self.n, self.mean, self.m2 = 0, 0.0, 0.0
            return
        new_n = self.n - 1
        delta = x - self.mean
        new_mean = self.mean - delta / new_n
        self.m2 -= delta * (x - new_mean)
        self.n, self.mean = new_n, new_mean
    def _add(self, x):
        self.n += 1
        delta = x - self.mean
        self.mean += delta / self.n
        self.m2 += delta * (x - self.mean)
    def reanchor(self):
        vals = list(self.buf)
        if not vals:
            self.n, self.mean, self.m2 = 0, 0.0, 0.0
            return
        self.n = len(vals)
        self.mean = math.fsum(vals) / self.n
        self.m2 = math.fsum((v - self.mean) ** 2 for v in vals)
    def variance(self):
        if self.n == 0 or self.n < self.window:
            return None
        return max(self.m2 / self.n, 0.0)
    def std(self):
        v = self.variance()
        return None if v is None else math.sqrt(v)
    def update(self, x):
        if len(self.buf) == self.window:
            self._remove(self.buf.popleft())
        self.buf.append(x)
        self._add(x)
        self.updates += 1
        if self.reanchor_every is not None and self.updates % self.reanchor_every == 0:
            self.reanchor()
        return self.std()
def f32_sum(vals):
    s = f32(0.0)
    for v in vals:
        s = f32(s + v)
    return s
def naive_var_f32(xs):
    n = len(xs)
    mean = f32(f32_sum([f32(x) for x in xs]) / n)
    mean2 = f32(f32_sum([f32(f32(x) * f32(x)) for x in xs]) / n)
    return f32(mean2 - f32(mean * mean))
def shifted_var_f32(xs):
    y = [f32(f32(x) - f32(xs[0])) for x in xs]
    n = len(y)
    m = f32(f32_sum(y) / n)
    return f32(f32(f32_sum([f32(v * v) for v in y]) / n) - f32(m * m))
def welford_var_f32(xs):
    m, m2 = f32(0.0), f32(0.0)
    for i, x in enumerate(xs, 1):
        d = f32(f32(x) - m)
        m = f32(m + f32(d / i))
        m2 = f32(m2 + f32(d * f32(f32(x) - m)))
    return f32(m2 / len(xs))
class CausalStructureEngine:
    def __init__(self, L=2, R=2):
        self.L, self.R = L, R
        self.bars, self.pivots, self.breaks, self.fvgs, self.fvg_events = [], [], [], [], []
        self.active_sh, self.active_sl, self.trend = [], [], 0
    def _set_fvg(self, z, state, bar, idx):
        z["state"] = state
        self.fvg_events.append({"fvg_id": z["id"], "state": state, "confirmed_bar": idx, "pivot_bar": z["confirmed_bar"], "pivot_time": z["confirmed_time"], "confirmed_time": bar["ts"]})
    def on_bar(self, bar):
        idx = len(self.bars)
        self.bars.append(bar)
        for z in self.fvgs:
            if z["state"] == "FULLY_MITIGATED": continue
            if z["direction"] == "bull":
                if bar["low"] <= z["lo"]: self._set_fvg(z, "FULLY_MITIGATED", bar, idx)
                elif z["state"] == "OPEN" and bar["low"] <= z["hi"]: self._set_fvg(z, "PARTIALLY_MITIGATED", bar, idx)
            else:
                if bar["high"] >= z["hi"]: self._set_fvg(z, "FULLY_MITIGATED", bar, idx)
                elif z["state"] == "OPEN" and bar["high"] >= z["lo"]: self._set_fvg(z, "PARTIALLY_MITIGATED", bar, idx)
        for stack, op, direction, opp_trend, new_trend in (
            (self.active_sh, lambda c, lv: c > lv, "up", -1, 1),
            (self.active_sl, lambda c, lv: c < lv, "down", 1, -1),
        ):
            p = None
            while stack and op(bar["close"], stack[-1]["price"]):
                crossed = stack.pop()
                if p is None: p = crossed  # 取最新有效枢轴发 1 次事件，消费全部被穿越旧枢轴
            if p is not None:
                kind = "CHoCH" if self.trend == opp_trend else "BOS"
                self.trend = new_trend
                self.breaks.append({"kind": kind, "direction": direction, "pivot_bar": p["pivot_bar"], "pivot_time": p["pivot_time"], "confirmed_bar": idx, "confirmed_time": bar["ts"], "level": p["price"], "trigger_price": bar["close"]})
        if idx >= self.L + self.R:
            k = idx - self.R
            hs = [self.bars[j]["high"] for j in range(k - self.L, k)]; rs = [self.bars[j]["high"] for j in range(k + 1, idx + 1)]
            ls = [self.bars[j]["low"] for j in range(k - self.L, k)]; rl = [self.bars[j]["low"] for j in range(k + 1, idx + 1)]
            if self.bars[k]["high"] > max(hs) and self.bars[k]["high"] >= max(rs):
                ev = {"kind": "SH", "price": self.bars[k]["high"], "pivot_bar": k, "pivot_time": self.bars[k]["ts"], "confirmed_bar": idx, "confirmed_time": bar["ts"]}
                self.pivots.append(ev); self.active_sh.append(ev)
            if self.bars[k]["low"] < min(ls) and self.bars[k]["low"] <= min(rl):
                ev = {"kind": "SL", "price": self.bars[k]["low"], "pivot_bar": k, "pivot_time": self.bars[k]["ts"], "confirmed_bar": idx, "confirmed_time": bar["ts"]}
                self.pivots.append(ev); self.active_sl.append(ev)
        if idx >= 2:
            b0 = self.bars[idx - 2]
            for cond, direction, lo, hi in (
                (bar["low"] > b0["high"], "bull", b0["high"], bar["low"]),
                (bar["high"] < b0["low"], "bear", bar["high"], b0["low"]),
            ):
                if cond:
                    z = {"id": len(self.fvgs), "direction": direction, "lo": lo, "hi": hi, "confirmed_bar": idx, "confirmed_time": bar["ts"], "state": "OPEN"}
                    self.fvgs.append(z)
                    self.fvg_events.append({"fvg_id": z["id"], "state": "OPEN", "confirmed_bar": idx, "pivot_bar": idx, "pivot_time": bar["ts"], "confirmed_time": bar["ts"]})
    def snapshot(self):
        return {"pivots": self.pivots, "breaks": self.breaks, "fvg_events": self.fvg_events}
def run_engine(bars, L=2, R=2):
    eng = CausalStructureEngine(L=L, R=R)
    for b in bars:
        eng.on_bar(b)
    return eng
def assert_prefix_parity(bars, L=2, R=2):
    full = run_engine(bars, L, R).snapshot()
    for T in range(len(bars)):
        part = run_engine(bars[:T + 1], L, R).snapshot()
        for key in ("pivots", "breaks", "fvg_events"):
            expected = [e for e in full[key] if e["confirmed_bar"] <= T]
            assert part[key] == expected, f"prefix parity failed at T={T}, key={key}"
# 1) f32 cancellation: 20 prices, true population variance exactly 67.74
deltas_a = [-5.89, -6.31, 6.31, -11.22, -8.70, 9.46, 5.89, -11.00, -6.72, -9.46, 7.49, 11.00, 11.22, 8.70, -5.53, -7.68, 5.53, 7.68, -7.49, 6.72]
deltas_b = [-11.00, 5.53, 8.70, -11.22, -7.49, -6.72, -8.70, 6.31, -5.89, -7.68, 11.22, 7.68, 9.46, -6.31, 6.72, 7.49, 11.00, -9.46, 5.89, -5.53]
pa = [100000.0 + d for d in deltas_a]
pb = [100000.0 + d for d in deltas_b]
assert abs(sum((p - 100000.0) ** 2 for p in pa) / 20 - 67.74) < 1e-9
na, nb = naive_var_f32(pa), naive_var_f32(pb)
assert na == 0.0 and nb == -1024.0 and math.sqrt(max(nb, 0.0)) == 0.0
sv, wv = shifted_var_f32(pa), welford_var_f32(pa)
assert abs(sv - 67.74) < 0.02 and abs(wv - 67.74) < 0.02
# 2) RollingWelfordStd: warmup None, re-anchor, long stream, negative-variance clamp
rw_warm = RollingWelfordStd(window=3, reanchor_every=2)
assert rw_warm.variance() is None and rw_warm.std() is None
assert rw_warm.update(1.0) is None and rw_warm.update(2.0) is None
assert rw_warm.variance() is None
warm_out = rw_warm.update(3.0)
assert warm_out is not None and abs(warm_out - math.sqrt(2.0 / 3.0)) < 1e-12
for bad in (0, -5):
    try: RollingWelfordStd(window=3, reanchor_every=bad); raise AssertionError("bad reanchor")
    except ValueError: pass
rw = RollingWelfordStd(window=20, reanchor_every=50)
for p in pa: rw.update(p)
v20 = rw.variance()
assert v20 is not None and abs(v20 - 67.74) < 1e-6
for i in range(100_000):
    out = rw.update(100000.0 + (i % 97) - 48.0)
    assert out is not None and math.isfinite(out) and out >= 0.0
rw.m2 = -1e-12; assert rw.variance() == 0.0 and rw.std() == 0.0
# 3) CausalStructureEngine: pivot-stack consumption, CHoCH/down break, future shock, tie rule
eng_stack = CausalStructureEngine(L=2, R=2)
eng_stack.active_sh = [
    {"kind": "SH", "price": 12.0, "pivot_bar": 0, "pivot_time": 1, "confirmed_bar": 0, "confirmed_time": 1},
    {"kind": "SH", "price": 15.0, "pivot_bar": 1, "pivot_time": 2, "confirmed_bar": 1, "confirmed_time": 2},
]
eng_stack.on_bar({"ts": 10, "open": 15.0, "high": 15.5, "low": 14.8, "close": 15.5})
assert len(eng_stack.breaks) == 1 and eng_stack.breaks[0]["level"] == 15.0 and eng_stack.active_sh == []
eng_stack.on_bar({"ts": 20, "open": 15.0, "high": 15.2, "low": 14.0, "close": 14.0})
assert len([b for b in eng_stack.breaks if b["direction"] == "up"]) == 1 and all(b["level"] != 12.0 for b in eng_stack.breaks)
bars, ts0 = [], 1_700_000_000
for i in range(60):
    base = 100.0 + 0.25 * i + 4.0 * math.sin(i / 4.0)
    hi = base + 1.2 + 0.3 * math.cos(i / 3.0); lo = base - 1.1 - 0.25 * math.sin(i / 5.0)
    if i in (20, 21): hi += 2.0; lo += 2.0
    bars.append({"ts": ts0 + 60 * i, "open": base, "high": hi, "low": lo, "close": base + 0.3})
for i in range(60, 76):
    base = 118.0 - 2.5 * (i - 59)
    bars.append({"ts": ts0 + 60 * i, "open": base, "high": base + 1.0, "low": base - 1.5, "close": base - 0.5})
assert_prefix_parity(bars); eng = run_engine(bars)
assert any(b["kind"] == "CHoCH" for b in eng.breaks) and any(b["direction"] == "down" for b in eng.breaks)
base_snap = eng.snapshot()
shocked_snap = run_engine(bars + [{"ts": ts0 + 60 * len(bars), "open": 400.0, "high": 450.0, "low": 390.0, "close": 440.0}]).snapshot()
for key in ("pivots", "breaks", "fvg_events"): assert [e for e in shocked_snap[key] if e["confirmed_bar"] < len(bars)] == base_snap[key]
assert {"OPEN", "PARTIALLY_MITIGATED", "FULLY_MITIGATED"} <= {e["state"] for e in eng.fvg_events}
flat = [{"ts": i, "open": 1.0, "high": h, "low": l, "close": 1.0} for i, (h, l) in enumerate([(1, 1), (3, 1), (3, 1), (3, 1), (1, 1)])]
sh = [p for p in run_engine(flat, 1, 1).pivots if p["kind"] == "SH"]
assert len(sh) == 1 and sh[0]["pivot_bar"] == 1 and sh[0]["confirmed_bar"] == 2
print(f"true_var={sum((p - 100000.0) ** 2 for p in pa) / 20:.10f}")
print(f"naive_f32_A={na:.1f} naive_f32_B={nb:.1f} clamped_std={math.sqrt(max(nb, 0.0)):.1f}")
print(f"shifted_f32={sv:.6f} welford_f32={wv:.6f} rolling_var={v20:.6f}")
print(f"events: pivots={len(eng.pivots)} breaks={len(eng.breaks)} fvgs={len(eng.fvgs)} fvg_events={len(eng.fvg_events)}")
print(f"breaks_kinds={sorted({b['kind'] for b in eng.breaks})} down={sum(b['direction'] == 'down' for b in eng.breaks)}")
print(f"flat_top: peaks={len(sh)} pivot_bar={sh[0]['pivot_bar']} confirmed_bar={sh[0]['confirmed_bar']}")
print("PREFIX PARITY OK")
```

实测输出：`true_var=67.7400000000`、`naive_f32_A=0.0`、`naive_f32_B=-1024.0`、`clamped_std=0.0`、`shifted_f32=67.750793`、`welford_f32=67.733650`、`rolling_var=67.740000`；结构样例产出 7 个枢轴、6 次突破、29 个 FVG 与 44 条生命周期事件（含 `BOS` 与 `CHoCH`，向下突破 3 次），平顶样例仅 1 个高点且 `pivot_bar=1`、`confirmed_bar=2`，全部截断点通过 Prefix-Parity；枢轴栈 `[12, 15]` 在 `C=15.5` 一次穿越并消费两枢轴，后一根 `C=14` 不再触发 12，追加未来极端 bar 后历史前缀不变。

---

## 5. 失效方式、反面证据与边界

- **把 Welford 当永不漂移**：Welford (1962) 只针对全样本增量更新；固定滑窗减出旧值仍会累积误差。必须周期重锚，否则长跑后与批量重算分叉。
- **负方差开根号**：`tulipindicators` 的朴素公式在 10 万级价位、低波动窗口可直接得到微负方差并产生 `NaN`；任何实现输出前必须 `max(var, 0)`，并在检测到方差低于峰值比例阈值时更换中心值重算。
- **`float32` 灾难性消减与顺序依赖**：同一组 20 个价位（真方差 67.74）在 `float32` 朴素法下，顺序 A 得 0.0、顺序 B 得 -1024.0，说明误差还受求和顺序支配；必须用 `f64` 或平移/两遍/Welford 加保护。
- **两遍稳定不等于流式 $O(1)$**：`talipp` 的方差每 bar 在窗口上两遍计算，正确但复杂度是 $O(\text{period})$；在 tick 级高频场景会把 CPU 拖垮。
- **零分母与未初始化**：平价市场 RSI 分母为 0、零成交量 VWAP、ATR 预热不足的 SuperTrend 都必须显式返回 `None`/中性约定，不能用 0 伪装有效值；`TA-Lib` 与多数库的头部差异会沿递归永久分叉。
- **结构前视的常见伪装**：把 Swing 标签盖在枢轴 Bar、把 FVG 标签盖在中间 Bar $t-1$、或盘中使用尚未确认的右侧窗口，都会让 Prefix-Parity 失败；必须保留双时间戳并在确认 Bar 才可消费。
- **许可证与版本边界**：`tulipindicators` 为 LGPL-3.0，闭源商业动态链接须评估合规；`TA-Lib` 的 shift/重锚补丁只在 `main` 分支 commit `3e2c16cc` 核实，遗留 `master` 分支仍为朴素 `mean2 - mean1^2`，不能反推旧版本。

---

## 关联卡片

- [K 线绘图渲染栈、OHLC-Safe 降采样与视觉防前视契约](../06-research-systems/kline-rendering-stack-downsampling-and-visual-anti-lookahead.md)
- [Pine Script v6 计算语义与无重绘绘图上限规范](../06-research-systems/pine-script-v6-computation-and-drawing-specification.md)
- [指标库流式一致性与数值审计：五个开源库的种子、常数与重绘差异](indicator-libraries-streaming-parity-and-numerical-audit.md)
- [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](technical-indicator-computation-pitfalls.md)
- [缠论形式化审计：六级递归状态机、确认滞后重绘与开源实现对照](chan-theory-formalization-and-repainting-audit.md)
- [ICT/SMC 量化形式化：FVG 缺口、BOS/CHoCH 与订单块](smart-money-concepts-fvg-ob.md)
- [VWAP 与 Anchored VWAP：执行基准、日内均值回归与重锚陷阱](vwap-and-anchored-vwap.md)
- [EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线](adaptive-moving-averages.md)
- [非时间价格图表族：P&F、Kagi、三线反转、Range Bars 与 Equivolume](point-and-figure-kagi-tlb-and-range-bars.md)
- [经典几何图表形态：核回归算法、前视泄露与跨时代实证](classical-chart-patterns-algorithms-lookahead-and-empirical-evidence.md)
- [Qlib Alpha158/360 与 KunQuant 表达式因子体系](alpha158-and-expression-engines.md)
