---
id: sys-pine-script-v6-computation-and-drawing-spec
title: "Pine Script v6 计算语义与无重绘绘图上限规范"
domain: 06-research-systems
subdomain: visualization
kind: architecture
markets: [equities, futures, crypto-spot, crypto-perp, fx]
tags: [pine-script-v6, tradingview, lazy-evaluation, drawing-limits, repaint, barstate-confirmed, fifo-queue]
evidence: practitioner
sources:
  - "TradingView Pine Script v6 Docs, Writing scripts / Limitations (©2019–2026), https://www.tradingview.com/pine-script-docs/writing/limitations/"
  - "TradingView Pine Script Docs, Migration guides / To Pine Script version 6 (©2019–2026), https://www.tradingview.com/pine-script-docs/migration-guides/to-pine-version-6/"
  - "TradingView Pine Script Docs, Concepts / Lines and boxes (©2019–2026), https://www.tradingview.com/pine-script-docs/concepts/lines-and-boxes/"
  - "TradingView Pine Script Docs, Visuals / Overview (©2019–2026), https://www.tradingview.com/pine-script-docs/visuals/overview/"
updated: 2026-12-17
summary: "汇总 Pine Script v6 布尔/短路惰性求值/动态请求语义破坏性变更与 64 plot counts、500 对象、100 polyline、10000/500 bar 偏移硬上限（xloc.bar_index 按保守 9,999 建模），并给出顶层预计算与 FIFO 定长绘图模板。"
---

# Pine Script v6 计算语义与无重绘绘图上限规范

> **核心判断**：Pine Script v6 把布尔类型收紧为不可为 `na`、把 `and`/`or` 改为短路惰性求值，并让 `request.*()` 默认动态、`for` 上界逐次重算；这些变化会让依赖旧版 eager 求值的状态型 `ta.*` 指标悄悄停滞。绘图侧同时存在硬配额：**64 plot counts**（单次复杂调用最多占 7 个计数）、默认约 50 个对象、上限 500 line/box/label、100 polyline，`xloc.bar_index` 只能回看 10,000 bar（官方文档同时存在 10,000 与 9,999 口径差异，工程按保守值 9,999）、向未来 500 bar。无重绘的基本工程纪律是顶层先算状态、`barstate.isconfirmed` 门控落图、显式 `delete(shift())` 维护定长队列，以及表格只在 `barstate.islast` 刷新。

---

## 1. Pine Script v6 语言语义破坏性变更

以下 7 项均为 v6 迁移时必须逐条处理的语义变化，直接决定指标数值是否会在历史与实时之间分叉：

| 变更 | v6 行为 | 工程后果与改法 |
| :--- | :--- | :--- |
| `int`/`float` 不再隐式转 `bool` | 数值表达式不能直接作为 `if`、三元条件或逻辑操作数 | 显式写比较，如 `if x != 0` 或 `x > 0 ? ... : ...`，不要依赖旧版真值转换 |
| `bool` 不可为 `na` | 布尔值必须是确定的 `true`/`false`；`na()`、`nz()`、`fixnan()` 不接受 `bool` 参数 | 不能再用 `na(boolVar)` 表示未知状态；改用独立 `bool ready` 配合数值型哨兵或显式状态枚举 |
| `and`/`or` 短路惰性求值 | 左操作数已决定结果时，右操作数不执行 | 把有状态 `ta.*` 放进右操作数会跳过更新，导致状态悄悄停滞；所有 `ta.*` 必须先全局顶层无条件计算 |
| `request.*()` 默认动态 | v6 中请求默认动态化，不能再假定请求上下文静态不变 | 迁移条件分支或循环内的请求时逐处确认行为；高周期请求重绘矩阵见 [TradingView 回测卡](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md)，本卡不复述 |
| `const int` 相除 | 两个 `const int` 相除可返回小数值，不再天然按整数截断 | 周期、下标或数组长度表达式若需整数，显式取整并检查方向，不能依赖旧版整除 |
| `for` 上界动态求值 | `for` 循环上界每次迭代都重新求值 | 不在循环体内修改上界变量；进入循环前把上界快照到局部变量，避免循环次数漂移 |
| `plot` 的 `offset` 拒收 `series` | `offset` 只接受 `simple` 及更弱限定符偏移，不再接受 `series` 表达式 | 动态时间平移改用数据对齐、独立绘图或 `xloc.bar_time` 绘图对象，不把 series 塞给 `offset` |

**短路陷阱的最小反例**：写成 `cond and ta.ema(close, 20) > 0` 时，只要 `cond` 在若干根 bar 上为 `false`，右侧 `ta.ema` 就不会在这些 bar 上执行，内部状态与顶层无条件调用 `ta.ema(close, 20)` 的序列不再一致。由于 `or` 在左操作数为 `true` 时同样跳过右侧，任何把 `ta.*`、累计和或绘图状态放进逻辑右操作数的写法都不可接受。

---

## 2. 官方绘图对象硬上限与 ID 配额

| 资源 | 默认量级 | 硬上限 | 关键规则 |
| :--- | :--- | :--- | :--- |
| `plot` 数量 | — | 每脚本 64 plot counts | 硬性 plot count 上限，单次复杂调用最多占 7 个计数，不能靠隐藏或置 `na` 绕过 |
| `line` 对象 | 约 50 | `max_lines_count=500` | 超过上限时须显式管理或面对最旧对象被回收 |
| `box` 对象 | 约 50 | `max_boxes_count=500` | 同上；把属性设为 `na` 仍占用对象 ID 配额 |
| `label` 对象 | 约 50 | `max_labels_count=500` | 文本注释同样受 ID 配额约束 |
| `polyline` 对象 | 约 50 | `max_polylines_count=100` | 单条 `polyline` 最多 **10,000 个 `chart.point`**（未闭合时 9,999 条线段） |
| `xloc.bar_index` 坐标 | — | 回看 10,000 bar、向未来 500 bar | 官方文档同时存在 `10,000` 与 `9,999` 口径差异，工程按保守值 `9,999` 建模（最小坐标 `bar_index - 9999`）；超出回看或未来 500 bar 的范围改用 `xloc.bar_time` |

其他必须同时建模的限制：

- **历史引用缓冲**：多数序列的历史引用缓冲为 5,000 bar，OHLC 与时间序列为 10,000 bar；长回看指标不能引用超出缓冲深度的 `[n]`。
- **`na` 不等于释放对象**：把 line/box/label 的属性设为 `na` 仍占用已分配的 ID 配额；不需要的对象必须省略创建，或显式调用 `*.delete()` 释放。
- **超限回收行为**：对象数触顶时平台会垃圾回收最旧对象；把回收当常态会让最早的历史标注无声消失，因此生产脚本应配置显式定长 FIFO 队列并主动 `delete(shift())`。
- **未确认 bar 的回滚/提交**：所有绘图对象（无论 `xloc.bar_index` 还是 `xloc.bar_time`）在未确认 bar 上都会受 rollback/commit 控制，但这只解决绘图状态回滚，不等于策略信号无重绘；信号仍须 `barstate.isconfirmed` 门控。
- **`force_overlay` 元素级开关**：该参数在 v5 文档中已存在，并非 v6 迁移新增的破坏性语义变更；它可把 `plot*`、`bgcolor` 与 drawing `*.new()` 强制画到主图（即使脚本在独立副图也生效），只改变视觉定位，不改变计算时序或数据可用性。

---

## 3. 可复制的 Pine Script v6 无重绘工程模板

下面模板把四条纪律写在一起：全局顶层提前计算有状态 `ta.*` 防止短路跳过；`barstate.isconfirmed` 门控才创建对象；用 `array<line>`/`array<box>` 显式维护定长 FIFO 队列并 `delete(shift())`；`table` 对象只创建一次、单元格只在 `barstate.islast` 刷新。

```pine
//@version=6
indicator("Pine v6 无重绘绘图模板", overlay = true, max_lines_count = 500, max_boxes_count = 500)

int MAX_KEEP = 50

// 1) 全局顶层无条件预计算所有有状态 ta.*，避免 and/or 短路跳过
float atr14 = ta.atr(14)
float ema20 = ta.ema(close, 20)
bool ready = not na(atr14) and not na(ema20)

// 2) 显式定长 FIFO 队列；超限时 delete(shift()) 立即释放对象 ID
var array<line> lines = array.new<line>()
var array<box> boxes = array.new<box>()

if barstate.isconfirmed and ready
    line ln = line.new(bar_index - 1, close[1], bar_index, close, xloc = xloc.bar_index, color = color.new(color.blue, 30))
    array.push(lines, ln)
    if array.size(lines) > MAX_KEEP
        line.delete(array.shift(lines))

    box bx = box.new(bar_index - 1, high[1], bar_index, low[1], xloc = xloc.bar_index, border_color = color.new(color.gray, 60), bgcolor = color.new(color.gray, 90))
    array.push(boxes, bx)
    if array.size(boxes) > MAX_KEEP
        box.delete(array.shift(boxes))

// 3) table 对象只创建一次，单元格仅在 barstate.islast 刷新
var table dash = table.new(position.top_right, 2, 2, border_width = 1)
if barstate.islast
    table.cell(dash, 0, 0, "ATR14", bgcolor = color.new(color.gray, 85))
    table.cell(dash, 1, 0, str.tostring(atr14), bgcolor = color.new(color.gray, 85))
    table.cell(dash, 0, 1, "EMA20", bgcolor = color.new(color.gray, 85))
    table.cell(dash, 1, 1, str.tostring(ema20), bgcolor = color.new(color.gray, 85))

plot(ema20, "EMA20", color = color.blue)
```

**无重绘双时间戳示例**：极值所在 bar 与确认 bar 分开存储，确认前不落图；回溯虚线从 `pivot_bar` 指向 `confirm_bar`，两个坐标都留在 `xloc.bar_index` 的 10,000 bar 回看范围内（官方文档另有 `9,999` 口径，工程按保守值 `9,999`）：

```pine
//@version=6
indicator("双时间戳无重绘示例", overlay = true)

// 双时间戳：pivot_bar 为极值 bar，confirm_bar 为确认 bar
var int pivot_bar = na
var float pivot_price = na
var int confirm_bar = na

if barstate.isconfirmed and high[1] > high[2] and high[1] >= high[0]
    pivot_bar := bar_index - 1
    pivot_price := high[1]
    confirm_bar := bar_index
    line.new(pivot_bar, pivot_price, confirm_bar, pivot_price, xloc = xloc.bar_index, style = line.style_dashed, color = color.new(color.orange, 0))
```

示例中 `pivot_bar` 是事后才能确认的极值位置，`confirm_bar` 是当前已收盘 bar；正式信号只允许使用 `confirm_bar` 及之后的信息，历史图上的回溯虚线只是视觉注释，不能把信号时间改回 `pivot_bar`。生产环境还应把该示例的 `line.new` 纳入上例的 FIFO 队列。

---

## 4. 失效边界、反面证据与互链边界

- **惰性求值导致状态停滞**：这是 v6 最隐蔽的数值陷阱。若把 `ta.sma`、`ta.rsi`、累计变量或 `var` 更新放在 `and`/`or` 右侧，只在某些 bar 被求值，历史回放与实时 bar 的分支路径一旦不同，指标状态就会永久分叉。验收方法是把状态型 `ta.*` 全部移到全局顶层后，对比每根 bar 的数值序列。
- **布尔不可 `na` 的迁移反例**：旧脚本中 `bool ok = na` 或 `na(cond)`、`nz(cond, false)`、`fixnan(cond)` 在 v6 均不可用；需要“未知/未就绪”语义时应使用独立 `bool ready` 加数值哨兵，而不是把未知塞进布尔值。
- **绘图配额耗尽**：64 plot counts 是硬上限，单次复杂调用最多占 7 个计数；把 line/box/label 的颜色或价格设为 `na` 不能释放 ID 配额，必须显式 `*.delete()`。不配置 `max_*_count` 时默认仅约 50 个对象，超过后平台回收最旧对象，历史标记会静默丢失。
- **坐标范围失效**：`xloc.bar_index` 官方文档同时存在 `10,000` 与 `9,999` 口径差异，工程按保守值 `9,999` 建模，不能用于超出 `bar_index - 9999` 或未来 500 bar 的绘图；长跨度历史投影、未来窗口标记必须改用 `xloc.bar_time`，否则视觉位置与真实时间轴不一致。
- **`force_overlay` 不是防重绘工具**：它只改变元素绘制所在的窗格，不改变计算时机、不提前数据可用性，也不能阻止未确认 bar 上的对象在 rollback/commit 中变化；信号仍须 `barstate.isconfirmed` 门控。
- **与交易时序陷阱的边界**：本卡只覆盖 v6 语言语义与绘图对象上限，不重复 [TradingView 回测卡](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md) 的 Broker Emulator 四 tick 路径、`request.security` 四象限矩阵与成交时序开关。FPS 与内存基准不在本卡范围。

---

## 关联卡片

- [K 线绘图渲染栈、OHLC-Safe 降采样与视觉防前视契约](kline-rendering-stack-downsampling-and-visual-anti-lookahead.md)
- [TradingView Pine Script 回测真实度陷阱：Broker Emulator 4 路径启发式、request.security 重绘矩阵与合成 K 线成交幻觉](../03-backtesting-validation/tradingview-pinescript-backtest-and-repaint-pitfalls.md)
- [江恩摆动图（Gann Swing Chart）、HiLo Activator 与波段突破陷阱](../09-indicators-factors/gann-swing-chart-and-pivot-breakout.md)
- [一目均衡表与唐奇安通道突破机制](../09-indicators-factors/ichimoku-and-donchian-channels.md)
- [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](../09-indicators-factors/technical-indicator-computation-pitfalls.md)
- [平均 K 线 Heikin-Ashi、砖形图 Renko 与回测成交价幻觉](../09-indicators-factors/heikin-ashi-and-renko-bars.md)
