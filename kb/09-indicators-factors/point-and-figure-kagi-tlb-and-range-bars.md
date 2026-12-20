---
id: ind-point-and-figure-kagi-tlb-and-range-bars
title: "非时间价格图表族：P&F、Kagi、三线反转、Range Bars 与 Equivolume"
domain: 09-indicators-factors
subdomain: bars
kind: indicator
markets: [equities, futures, crypto-perp, fx]
tags: [point-and-figure, kagi, three-line-break, range-bars, equivolume, emv, synthetic-bars, box-scaling, source-code-audit, backtest-realism]
evidence: practitioner
sources:
  - "Anderson, J. A., & Faff, R. W. (2008), Point and Figure charting: A computational methodology and trading rule performance in the S&P 500 futures market, International Review of Financial Analysis 17(1), 198–217, DOI 10.1016/j.irfa.2004.08.002"
  - "Pastukhov, S. V. (2005), On Some Probabilistic-Statistical Methods in Technical Analysis, Theory of Probability and Its Applications 49(2), 245–260, DOI 10.1137/S0040585X97981020"
  - "Nison, S. (1994), Beyond Candlesticks, Wiley（Kagi 与 Three Line Break 规则）"
  - "StockCharts ChartSchool, Introduction to Point & Figure Charts (2024-03-16), https://chartschool.stockcharts.com/table-of-contents/chart-analysis/point-and-figure-charts/point-and-figure-basics/introduction-to-point-and-figure-charts"
  - "StockCharts ChartSchool, Ease of Movement (EMV) (2026-05-06), https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-indicators/ease-of-movement-emv"
  - "TradingView Help Center, Understanding range charts (solution 43000474007), https://www.tradingview.com/support/solutions/43000474007-understanding-range-charts/"
  - "matplotlib/mplfinance v0.12.10b0 源码审计：_utils.py L428-445、L1330-1334、L1352、L1371-1413、L1473-1482"
  - "ChillarAnand/stocktrends（GPL-3.0）源码审计：stocktrends/indicators.py L124-143、L198-199、L201-232"
  - "kncsolutions/dhelm-pnf-chart-generator（Apache-2.0，最后推送 2019-09-04）源码审计：DhelmPnfDataCalculator.py L85、L186-229、L241-283"
updated: 2026-12-20
summary: "形式化 P&F、Kagi、三线反转、Range Bars 与 Equivolume/EMV 的构造规则与同 Bar 路径歧义，审计开源实现差异，并标注扣除成本后的同行评审实证边界。"
---

# 非时间价格图表族：P&F、Kagi、三线反转、Range Bars 与 Equivolume

> **核心判断**：五类非时间图表都把“何时画下一格/下一柱”交给价格或成交量阈值，其共同工程红线是：合成 box/line/bar 只能用于视觉结构与信号状态，**回测成交价与时间戳必须回映射到真实触发的 Bar 与真实价位**；固定箱体之外，百分比与 ATR 动态阈值都会回改历史网格，Range Bars 的 Phantom bars 会填入从未成交的虚拟柱，而未检索到/未核实到 TLB 与 Equivolume/EMV 的顶刊扣费正向实证。

> **证据口径**：全卡仅 Anderson & Faff (2008) 一篇为同行评审实证，其余 P&F、Kagi、TLB、Range Bars、Equivolume/EMV 构造规则主要来自官方文档、教材与实务口径，故整体证据等级标为 `practitioner`。

---

## 1. Point & Figure（P&F）

### 1.1 箱体、取整与动态箱体重绘

P&F 忽略物理时间，只在新价达到一格箱体或反转阈值时扩展列。常用箱体有三类：

- **固定箱体**：$B$ 为固定点数或最小变动单位的整数倍，网格稳定。
- **百分比箱体**：$B_t = p \times P_t$。若用最新收盘价计算百分比箱体，新 Bar 会改变旧箱体尺寸并重绘全历史网格，回测必须锁定历史箱体序列。
- **ATR 动态箱体**：StockCharts 文档给出默认 20 日 ATR 等动态口径，并明确警告 ATR 变化会让旧信号消失。任何滚动 ATR 箱体若在每根 Bar 重算，都等价于历史信号重绘；严谨实现必须在网格初始化时冻结 ATR，或把箱体变更建模为显式重启事件。

网格对齐遵循：X 列（上涨）向下取整到箱体下界，O 列（下跌）向上取整到箱体上界，即

$$
\text{box}_X(P) = \left\lfloor \frac{P}{B} \right\rfloor B, \qquad \text{box}_O(P) = \left\lceil \frac{P}{B} \right\rceil B
$$

例：$B=0.5$ 时 $P=107.4$ 得 X 盒 107.0、O 盒 107.5；$P=101.1$ 得 X 盒 101.0、O 盒 101.5。StockCharts 的整数箱示例为：X 盒 12 覆盖 $[12,12.99]$，O 盒 12 覆盖 $[11.01,12]$。Anderson 与 Faff (2008) 在超高频期货数据上用模对齐 $\operatorname{MOD}(P_t, \text{PPB}) = 0$ 定义箱体边界，避免任意价格落在格点之间造成的实现漂移。

### 1.2 Close-only vs High-Low 续行优先与同 Bar 路径歧义

P&F 有两种价格驱动口径：

- **Close-only**：仅用收盘价决定续行与反转，信号对齐收盘，单根 Bar 只有一个触发价，减少盘中路径歧义，但完全丢失影线。
- **High-Low**：先检查当前列方向的可续行极值（X 列先看 High，O 列先看 Low）；若能续画一箱以上，则忽略另一侧极值；不能续画时才检查反转阈值。

同 Bar 路径歧义算例：设 $B=1, R=3$，当前 X 列顶为 100，来一根 `(H=106, L=95, C=96)`。High-Low 口径先看 $H=106$ 续画 X 列到 106，并忽略 $L=95$；Close-only 口径看到 $C=96 \le 100-3=97$ 触发放空反转，O 列从 99 画到 $\lceil 96 \rceil = 96$。同一根 Bar 给出完全相反的列方向。若一根 Bar 同时满足续行与反转、或极值先后顺序未知，仅凭 OHLC 无法还原盘中路径，必须用逐笔或更细粒度数据，或明确采用续行优先规则并接受其路径假设。

### 1.3 Double/Triple Top 与 Vertical Count：规则定义不等于概率优势

- **Double Top**：X 列突破前一 X 列顶部至少 1 箱（$P_{\text{col}} \ge H_{\text{prev}} + B$）视为突破买入信号；**Triple Top** 是第三次在相近阻力区形成 X 列后再次上破。它们是几何触发规则，没有经概率校准的胜率或期望收益保证。
- **Vertical Count**：标准口径为多头从**最低 O 列低点**起算、看跌从**最高 X 列高点**起算，再按计数列箱数 $N_{\text{col}}$、箱体 $B$ 与反转箱数 $R$ 作目标投影：

$$
T_V^{\text{bull}} = P_{\text{low}(O)} + B \times N_{\text{col}} \times R, \qquad T_V^{\text{bear}} = P_{\text{high}(X)} - B \times N_{\text{col}} \times R
$$

该公式只给出机械投影，未校准触发概率、回撤分布或交易成本，不可当作价格必达目标。

### 1.4 Anderson & Faff (2008) 的扣费实证边界

Anderson 与 Faff (2008, *International Review of Financial Analysis* 17(1): 198–217) 以超高频数据构造 S&P 500 期货 1990–1998 的 P&F 图，据引述口径预先定义约 8 对买卖规则（B1–B8 与 S1–S8），计入 `$100`/round-turn 往返成本并做 Bootstrap 检验（具体规则条数与成本口径以原文逐表为准）。结果是**混合显著性**：部分规则统计显著，许多规则不显著。该证据只覆盖该合约与区间，且交易成本与微结构已发生变化；不能写成“P&F 普适有效”或“P&F 完全无效”，也不应引用未逐表核实的显著规则条数或年化收益。

---

## 2. Kagi 与 Three Line Break（TLB）

### 2.1 Kagi：Shoulder/Waist 与 Yang/Yin 独立切换

Kagi 只记录方向反转达到阈值 $H$ 的走势，竖线线宽表示 Yang（粗）或 Yin（细）。记上涨段最高价为 $P_{\text{high}}$、下跌段最低价为 $P_{\text{low}}$：

- 上涨段记录 **Shoulder**（肩）；当 $C_t \le P_{\text{high}} - H$ 时转为下跌段。
- 下跌段记录 **Waist**（腰）；当 $C_t \ge P_{\text{low}} + H$ 时转为上涨段。
- 线宽是**独立状态**：只有突破 Shoulder 才转为粗线 Yang，只有跌破 Waist 才转为细线 Yin；方向反转本身不自动改变线宽。

Nison (1994) 给出上述经典规则。Pastukhov (2005, *Theory of Probability and Its Applications* 49(2): 245–260) 引入 H-volatility 框架为 Renko/Kagi 类模型提供概率论讨论，但其理想扩散与无摩擦假设不等同于实盘统计验证；具体定理公式与收益数字未核实，故不引用。

### 2.2 Three Line Break：严格 Close-based 前 $N$ 根实体边界反转

TLB 以 Nison 规则生成连续黑白线（常用 $N=3$），只用收盘价推进：设最近 $N$ 根已生成线的实体边界为 $[L_j, U_j]$（每根线由前一线收盘到当前收盘形成），则

$$
\text{新白线（上涨）}\iff C_t > \max_{j=k-N+1}^{k} U_j, \qquad \text{新黑线（下跌）}\iff C_t < \min_{j=k-N+1}^{k} L_j
$$

初始 $N$ 根线只是种子，不能把后续反转逻辑建立在未经确认的盘中高低点上。**实证边界**：TLB 与 Kagi 均未检索到/未核实到顶刊扣除交易成本后的独立正向实证，不应把图表上的趋势平滑效果当作可交易 Alpha。

---

## 3. Range Bars 与 Equivolume / EMV

### 3.1 Range Bars：等幅重采样与虚拟柱开关

Range Bars 不按时间或固定成交量切柱，而是要求每根 Bar 满足 $H-L = \Delta R$，且新 Bar 的开盘价位于前一根 Bar 的价格区间之外（向上突破则从前高外开多、向下突破则从前低外开空）。TradingView 将 1 range 定义为 1 tick。两个平台开关会制造严重回测幻觉：

- **Phantom bars**：在未成交的价格缺口自动填入虚拟 Bar；回测必须关闭 Phantom bars，否则策略会在从未成交的价位产生信号与成交。
- **Projection bars**：基于当前尚未走完的 Bar 进行投影，未完成 Bar 随价格变化而改写，不可作为已确认信号输入。

### 3.2 Equivolume 与 Arms EMV

Equivolume 用柱体高度表示高低价、宽度表示成交量，是信息驱动 Bars 的历史前身之一；现代 Volume/Dollar Bars 则直接按成交量或成交额阈值切柱。Ease of Movement（EMV，Arms 由 Equivolume 发展而来）定义为：

$$
D_t = \frac{H_t+L_t}{2} - \frac{H_{t-1}+L_{t-1}}{2}
$$

$$
\text{BoxRatio}_t = \frac{V_t / 10^{8}}{H_t - L_t}, \qquad \text{EMV}_t = \frac{D_t}{\text{BoxRatio}_t}
$$

当 $H_t = L_t$（零幅）或 $V_t = 0$ 时输出 `NULL`/`NaN`，不得除零。$10^8$ 缩放常数只服务于美股经验量纲（StockCharts 该页原文举例处有 $10^7$/$10^8$ 笔误，应以公式为准），跨资产必须改用滚动平均成交量等自适应缩放。StockCharts 将 EMV 定位为确认振荡器而非独立指标；未检索到/未核实到 Equivolume 与 EMV 的顶刊扣费正向实证；未核实的原始文献链接未列入引用。

---

## 4. 开源实现源码审计对照表

| 项目/版本 | 许可 | 核心实现事实 | 工程后果 |
| :--- | :--- | :--- | :--- |
| `matplotlib/mplfinance` v0.12.10b0 | GitHub API `NOASSERTION`，`LICENSE` 为 MDT 协议，`setup.py` 标 `BSD-style` | `_utils.py` L428-445 默认 `box_size='atr'`、`atr_length='total'`、`reversal=3`、`method='hilo'`；L1473-1482 ATR 使用全样本 `len(closes)-1` 或最新收盘价乘百分比；`_pnf_calculator` L1352 用第 3 日收盘减第 1 日开盘决定首列方向；L1371-1413 实现 High-Low 续行优先；L1330-1334 X 截断向下、O 向上取整 | 默认 ATR/百分比箱体随新 Bar 改动全历史网格；首列方向有微前视；High-Low 优先规则本身与 StockCharts 一致，但合成 box 不可作成交价 |
| `ChillarAnand/stocktrends` | GPL-3.0 | `indicators.py` L201-232 `PnF`：`source='close'` 为 Close-only；`source='hl'` 在上涨只看 high、下跌只看 low（L225-231）；L226 用 `int((close-close_p1)/box_size)` 向 0 截断；L198-199 `roundit` 用 Python `round()` 银行家舍入；`LineBreak` L124-132 以近 N 根已生成柱 high/low 判反转，L140-143 直接复制前 N 根原始 OHLC 作种子 | `hl` 不符 StockCharts 续行优先双极值规则；负向 delta 被向 0 截断少算箱（98.6→100, B=0.5 得 -2 而非 -3）；2.5 银行家舍入为 2；`LineBreak` 前 N 根并非纯合成；PnF 多砖共享同一输入 `date`，且 `mplfinance` 与 `stocktrends` 两库输出均无真实触发顺序 |
| `kncsolutions/dhelm-pnf-chart-generator` | Apache-2.0 | 最后推送 2019-09-04，低活跃对照。`DhelmPnfDataCalculator.py` L85 百分比箱体取最新收盘价计算；L186-229 highlow 逻辑续行优先；L241-283 `init_column_highlow` L244-246 首列时间戳 `tm=time[self.idx]` 在 `idx=0` 时固定为首 Bar 时间而非突破 Bar；L269-270/L278-279 反转列高差不足 3 箱时强行再加 3 箱 | 百分比箱体随新价回改全历史；首列时间错位；强行加箱可凭空扩展列 |

---

## 5. 可运行 Python 参考实现

以下 P&F 状态机同时实现 Close-only 与 High-Low 续行优先，每个合成箱记录真实 `(trigger_ts, trigger_price)`，并验证取整边界与同 Bar 路径歧义。参考实现显式暴露 `direction`（默认 `"X"`）作为**首列方向假设参数**，不对首根 Bar 之前的真实方向作因果推断；同一根 Bar 触发的多个合成箱共享同一个 `(trigger_ts, trigger_price)`（真实触发 Bar 的时间与极值），属于多箱同 Bar 的显示层语义，回测撮合不得把每个合成箱当作独立成交：

```python
import math

def floor_box(p, box):
    return round(math.floor(p / box + 1e-12) * box, 10)

def ceil_box(p, box):
    return round(math.ceil(p / box - 1e-12) * box, 10)

class PointAndFigure:
    """direction 为首列方向假设参数；同 Bar 触发多箱共享同一 trigger_ts/trigger_price。"""
    EPS = 1e-9
    def __init__(self, box_size, reversal=3, mode="hl", direction="X", start_price=100.0, start_ts=0):
        if mode not in ("hl", "close") or direction not in ("X", "O") or box_size <= 0 or reversal < 1:
            raise ValueError("invalid P&F config")
        self.box, self.reversal, self.mode = box_size, reversal, mode
        seeded = round(floor_box(start_price, box_size), 10) if direction == "X" \
            else round(ceil_box(start_price, box_size), 10)
        self.columns = [{"direction": direction, "boxes": [
            {"box": seeded, "trigger_ts": start_ts,
             "trigger_price": start_price, "action": "seed"}]}]
    @property
    def direction(self):
        return self.columns[-1]["direction"]
    @property
    def extreme(self):
        return self.columns[-1]["boxes"][-1]["box"]
    def _record(self, action, level, ts, price):
        rec = {"box": level, "trigger_ts": ts, "trigger_price": price, "action": action}
        self.columns[-1]["boxes"].append(rec)
        return rec
    def _reverse(self, direction, start, target, step, ts, price):
        level, out = start, []
        while (direction == "O" and level >= target - self.EPS) or \
              (direction == "X" and level <= target + self.EPS):
            rec = {"box": level, "trigger_ts": ts, "trigger_price": price, "action": "reversal"}
            out.append(rec)
            level = round(level + step, 10)
        if not out:
            return []  # reversal=1 等 EPS 边界下不追加空列，避免后续 IndexError
        self.columns.append({"direction": direction, "boxes": out})
        return out
    def add_bar(self, bar):
        ts, high, low, close = bar["ts"], bar["high"], bar["low"], bar["close"]
        b, rev = self.box, self.reversal
        if self.direction == "X":
            if self.mode == "hl":
                target = floor_box(high, b)
                if target >= self.extreme + b - self.EPS:
                    out, level = [], round(self.extreme + b, 10)
                    while level <= target + self.EPS:
                        out.append(self._record("extend", level, ts, high))
                        level = round(level + b, 10)
                    return out  # continuation wins; low ignored
                if low <= self.extreme - rev * b + self.EPS:
                    return self._reverse("O", round(self.extreme - b, 10),
                                         ceil_box(low, b), -b, ts, low)
            else:
                target = floor_box(close, b)
                if target >= self.extreme + b - self.EPS:
                    out, level = [], round(self.extreme + b, 10)
                    while level <= target + self.EPS:
                        out.append(self._record("extend", level, ts, close))
                        level = round(level + b, 10)
                    return out
                if close <= self.extreme - rev * b + self.EPS:
                    return self._reverse("O", round(self.extreme - b, 10),
                                         ceil_box(close, b), -b, ts, close)
        else:
            if self.mode == "hl":
                target = ceil_box(low, b)
                if target <= self.extreme - b + self.EPS:
                    out, level = [], round(self.extreme - b, 10)
                    while level >= target - self.EPS:
                        out.append(self._record("extend", level, ts, low))
                        level = round(level - b, 10)
                    return out  # continuation wins; high ignored
                if high >= self.extreme + rev * b - self.EPS:
                    return self._reverse("X", round(self.extreme + b, 10),
                                         floor_box(high, b), b, ts, high)
            else:
                target = ceil_box(close, b)
                if target <= self.extreme - b + self.EPS:
                    out, level = [], round(self.extreme - b, 10)
                    while level >= target - self.EPS:
                        out.append(self._record("extend", level, ts, close))
                        level = round(level - b, 10)
                    return out
                if close >= self.extreme + rev * b - self.EPS:
                    return self._reverse("X", round(self.extreme + b, 10),
                                         floor_box(close, b), b, ts, close)
        return []

assert floor_box(107.4, 0.5) == 107.0 and ceil_box(107.4, 0.5) == 107.5
assert floor_box(101.1, 0.5) == 101.0 and ceil_box(101.1, 0.5) == 101.5
assert floor_box(12.99, 1.0) == 12.0 and floor_box(13.0, 1.0) == 13.0
assert ceil_box(11.01, 1.0) == 12.0 and ceil_box(11.0, 1.0) == 11.0
assert PointAndFigure(box_size=1.0, direction="X", start_price=100.6).extreme == 100.0
assert PointAndFigure(box_size=1.0, direction="O", start_price=100.6).extreme == 101.0
edge = PointAndFigure(box_size=1.0, reversal=1, mode="hl", direction="X", start_price=100.0)
ev_edge = edge.add_bar({"ts": 1, "high": 100.0, "low": 99.0000000005, "close": 100.0})
assert ev_edge == [] and edge.direction == "X" and edge.extreme == 100.0 and len(edge.columns) == 1
bar = {"ts": 1, "high": 106.0, "low": 95.0, "close": 96.0}
hl = PointAndFigure(box_size=1.0, reversal=3, mode="hl", direction="X", start_price=100.0)
ev_hl = hl.add_bar(bar)
assert hl.direction == "X" and hl.extreme == 106.0
assert [e["box"] for e in ev_hl] == [101.0, 102.0, 103.0, 104.0, 105.0, 106.0]
assert all(e["trigger_ts"] == 1 and e["trigger_price"] == 106.0 for e in ev_hl)
co = PointAndFigure(box_size=1.0, reversal=3, mode="close", direction="X", start_price=100.0)
ev_co = co.add_bar(bar)
assert co.direction == "O" and co.extreme == 96.0
assert [e["box"] for e in ev_co] == [99.0, 98.0, 97.0, 96.0]
assert all(e["trigger_ts"] == 1 and e["trigger_price"] == 96.0 for e in ev_co)
ev_next = hl.add_bar({"ts": 2, "high": 104.0, "low": 100.0, "close": 101.0})
assert hl.direction == "O" and hl.extreme == 100.0
assert [e["box"] for e in ev_next] == [105.0, 104.0, 103.0, 102.0, 101.0, 100.0]
assert all(e["trigger_ts"] == 2 and e["trigger_price"] == 100.0 for e in ev_next)
print("rounding:", floor_box(107.4, 0.5), ceil_box(107.4, 0.5),
      floor_box(101.1, 0.5), ceil_box(101.1, 0.5))
print("hl:", hl.columns[0]["direction"], [e["box"] for e in ev_hl],
      "trigger=", ev_hl[0]["trigger_ts"], ev_hl[0]["trigger_price"])
print("close:", co.direction, [e["box"] for e in ev_co],
      "trigger=", ev_co[0]["trigger_ts"], ev_co[0]["trigger_price"])
print("hl_next_O:", [e["box"] for e in ev_next],
      "trigger=", ev_next[0]["trigger_ts"], ev_next[0]["trigger_price"])
print("P&F ASSERTIONS PASSED")
```

实测输出：`rounding: 107.0 107.5 101.0 101.5`；High-Low 续行至 `[101.0..106.0]`、触发记录 `(1, 106.0)`；Close-only 反转列 `[99.0, 98.0, 97.0, 96.0]`、触发记录 `(1, 96.0)`；下一根 Bar 的 O 列反转 `[105.0..100.0]`、触发记录 `(2, 100.0)`；全部断言（含种子对齐网格与 `reversal=1` EPS 边界不追加空列）通过。

---

## 6. 失效方式、反面证据与边界

- **动态箱体重绘**：`mplfinance` 的 `atr_length='total'` 与全样本百分比、`dhelm` 的最新收盘价百分比箱体都会在新增 Bar 后改变旧网格，导致同一历史信号在不同数据截断长度下出现或消失。回测必须冻结箱体序列或显式模拟重启。
- **路径歧义与续行优先**：`stocktrends` 的 `source='hl'` 在上涨只看 high、下跌只看 low，不等价于 StockCharts 的先判续行再判反转；同一 Bar `(H=106,L=95,C=96)` 在 High-Low 与 Close-only 下方向完全相反，回测必须声明口径并用真实触发价映射。
- **取整与种子偏差**：`stocktrends` 的 `int()` 向 0 截断在负向少算箱（98.6→100, B=0.5 得 -2 而非 -3），Python `round()` 的银行家舍入让 2.5→2；`LineBreak` 直接复制前 N 根原始 OHLC 作种子；`dhelm` 首列时间戳固定到第 0 根且不足 3 箱强行补箱。
- **合成价撮合幻觉**：P&F 的 box 价、Kagi/TLB 的线上价位、Range Bar 的虚拟边界都不是真实可成交价。任何策略信号必须记录真实触发 Bar 的 `(trigger_ts, trigger_price)`，成交价落在下一真实 Bar 或盘口，而不是合成价位。
- **虚拟柱与前视**：Range Bars 的 Phantom bars 会在未成交缺口制造可交易假象；Projection bars 随未完成 Bar 重写。回测必须关闭 Phantom bars 并把未完成 Bar 视为不可用。
- **弱实证与未核实内容**：除 Anderson & Faff (2008) 的混合显著性结果外，未检索到/未核实到顶刊扣费正向实证；Vertical Count 与 Double/Triple Top 没有概率校准。Pastukhov (2005) 仅作 H-volatility 框架引用，未核实到 $2H$ 数值；原始 Range Bars 或 Equivolume 文献链接未核实，Bulkowski 式胜率统计亦未列入结论。

---

## 关联卡片

- [平均 K 线 Heikin-Ashi、砖形图 Renko 与回测成交价幻觉](heikin-ashi-and-renko-bars.md)
- [信息驱动 K 线：成交量柱、成交额柱、Tick 不平衡柱 TIB 对比时间柱](../01-foundations/information-driven-bars.md)
- [流式指标 O(1) 数值稳定性与无重绘市场结构原语](streaming-indicators-numerical-stability-and-structure-primitives.md)
- [经典几何图表形态：核回归算法、前视泄露与跨时代实证](classical-chart-patterns-algorithms-lookahead-and-empirical-evidence.md)
- [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](technical-indicator-computation-pitfalls.md)
- [K 线绘图渲染栈、OHLC-Safe 降采样与视觉防前视契约](../06-research-systems/kline-rendering-stack-downsampling-and-visual-anti-lookahead.md)
- [TradingView Pine Script 回测真实度陷阱：Broker Emulator 4 路径启发式、request.security 重绘矩阵与合成 K 线成交幻觉](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md)
