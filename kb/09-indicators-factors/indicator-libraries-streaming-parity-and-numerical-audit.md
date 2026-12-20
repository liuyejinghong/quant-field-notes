---
id: ind-libraries-streaming-parity-and-numerical-audit
title: "指标库流式一致性与数值审计：五个开源库的种子、常数与重绘差异"
domain: 09-indicators-factors
subdomain: pitfalls
kind: architecture
markets: [multi-asset]
tags: [ta-lib, streaming, warmup-period, repainting, numerical-parity, source-audit, indicator-library]
evidence: empirical
sources:
  - "TA-Lib/ta-lib @ main（BSD-3-Clause, 2026-12-14）：src/ta_func/ta_EMA.c L63-69/L118-190/L296-572、ta_RSI.c L80/L149-224、ta_DEMA.c L70-73/L148-149/L203-262、include/ta_defs.h L172-176/L257-258"
  - "TA-Lib/ta-lib-python @ master（BSD-2-Clause, 2026-12-05）：talib/stream.py（60 行）、talib/_stream.pxi（约 38,422 行）"
  - "nardew/talipp @ main（MIT, 2025-09-09）：talipp/indicators/EMA.py L36-42、ZLEMA.py L31-48、Indicator.py L36/L222-248、ZigZag.py L28-40/L63-123"
  - "greyblake/ta-rs @ master（MIT, 2024-07-12）：src/indicators/exponential_moving_average.rs L72-138、relative_strength_index.rs L78-140"
  - "pola-rs/polars @ main（MIT, 2026-12-11）：crates/polars-compute/src/ewm/options.rs L18-28、ewm/mean.rs L6-90、crates/polars-ops/src/series/ops/ewm.rs L8-70"
  - "twopirllc/pandas-ta：GitHub API 返回 404 Not Found（当前不可达）"
updated: 2026-12-14
summary: "审计 TA-Lib C/Python、talipp、ta-rs、polars 五个开源库源码：同一 EMA(14)/RSI(14) 在不同库间存在首值种子、默认平滑语义与 1/p vs 2/(p+1) 常数硬分歧，跨库迁移须先逐 bar 数值对齐。"
---

# 指标库流式一致性与数值审计：五个开源库的种子、常数与重绘差异

> **核心判断**：同一条 `EMA(14)` 在不同生态里并不共享同一种子与默认语义（`TA-Lib` C 与 `ta-lib-python` 逐位一致、`talipp` 从第 14 根起共享 SMA 种子口径，而 `ta-rs` 首 bar 直接起种、`polars` 默认是 `adjust=true` 加权均值），同一条 `RSI(14)` 甚至不是同一个指标（$1/p$ 与 $2/(p+1)$ 的平滑常数差 1.87 倍）；换库不换阈值等于换策略，而 `talib.stream` 与 `talipp.ZigZag` 的差别是“真 O(1) 增量”与“就地改写历史”的差别。

---

## 1. 审计矩阵：五个库与一个 404

全部结论来自源码直读，落点即文件与行号；未读到的行为一律不写。

| 库 | 许可 / 最近推送 | 审计落点 | 一句话结论 |
| :--- | :--- | :--- | :--- |
| TA-Lib/ta-lib（C） | BSD-3-Clause / 2026-12-14 | `src/ta_func/ta_EMA.c`、`ta_RSI.c`、`ta_DEMA.c`、`include/ta_defs.h` | 定义了“标准”EMA/RSI 的 C 实现，自带真流式状态机 |
| TA-Lib/ta-lib-python | BSD-2-Clause / 2026-12-05 | `talib/stream.py`（60 行）、`talib/_stream.pxi`（约 38,422 行） | `talib.stream` 转发 C 状态机，是**真 O(1) 增量**，不是整段重算 |
| nardew/talipp | MIT / 2025-09-09 | `talipp/indicators/EMA.py`、`ZLEMA.py`、`Indicator.py`、`ZigZag.py` | 纯 Python 增量；`ZigZag` 就地改历史即重绘，且不可回滚 |
| greyblake/ta-rs | MIT / 2024-07-12 | `src/indicators/exponential_moving_average.rs`、`relative_strength_index.rs` | 首 bar 直接种子、无预热；RSI 用 EMA 常数而非 Wilder $1/p$ |
| pola-rs/polars | MIT / 2026-12-11 | `crates/polars-compute/src/ewm/options.rs`、`ewm/mean.rs`、`crates/polars-ops/src/series/ops/ewm.rs` | 默认 `EWMOptions` 是加权均值语义，不是指标库的递归 EMA |
| twopirllc/pandas-ta | 不可读（GitHub API 404） | — | 当前不可达，版本与许可都无法锁定，不可作为可复现依赖 |

这张表的用法：**任何跨库迁移都先确认“同一行”**。同一个 `EMA(14)`，你在第 1 行与第 4 行拿到的是两套不同的前 14 根，而第 5 行默认根本不对应 EMA(14)。

---

## 2. EMA：种子与 lookback 的四处硬分歧

| 库 | 首值种子 | lookback | 常数 | p=14 时的实际行为 |
| :--- | :--- | :--- | :--- | :--- |
| TA-Lib（C） | 前 `period` 根求和取均值（SMA 种子），再递推；`period==1` 直接复制输入 | `period-1+unstable`，默认 `unstable=0` → 13 | $k=2/(p+1)=0.1333$、$\beta=(p-1)/(p+1)$ | 前 13 根不定义，第 14 根起输出 |
| ta-lib-python | 委托同一 C 层状态机 | 同上 | 同上 | 与 Function API 逐位一致 |
| nardew/talipp | 恰有 `period` 个有效值时输出 SMA 种子，否则按上一输出递推 | 隐含 `period` | $2/(p+1)=0.1333$ | 第 14 个有效值起与 TA-Lib 同口径，头部不同 |
| greyblake/ta-rs | 首个 `next()` 直接把 `current` 设为输入（首 bar 种子） | 无 | $2/(p+1)=0.1333$ | 第 1 根就给值，前 13 根与 TA-Lib 完全不同 |
| pola-rs/polars | 首个非 null 观测直接置为初始状态（`weighted_mean = v, weight = 1`，与 `ta-rs` 同属首值种子）；`alpha` 默认 0.5 | `min_samples=1` | `adjust=false` 时 $k=\alpha$ | 默认 `adjust=true` 且 `alpha=0.5`，不是 EMA(14) |

两处最容易忽略的默认值：

- **TA-Lib 的种子枚举**：`SMA_SEED=0` 是默认（靠 `memset` 归零生效），`FIRST_BAR_SEED=1` 是另一分支（`prevMA=inReal[0]`、`today=1`）。两者首 bar 行为整体不同，切换等于换库。
- **TA-Lib 的 `lookback` 随 `unstable` 线性变长**：`TA_EMA_Lookback = period-1 + unstable`，而 AUTO 推荐档位在 C 整数除法下为 `(10 * optInTimePeriod + 1) / 2`（AUTO_PREC_4）与 `(19 * optInTimePeriod + 1) / 2`（AUTO_PREC_8）；$p=14$ 时整数除法结果分别为 **70** 与 **133**（对应总 `lookback` 为 **83** 与 **146** 根，不会出现小数根数）。也就是说“默认 `unstable=0`”意味着官方并不额外截断递归尾巴——数值完全由种子与递推次数决定。

**polars 的默认值是三种语义的混合**：`EWMOptions::default` 为 `{alpha: 0.5, adjust: true, bias: false, min_samples: 1, ignore_nulls: true}`。`adjust=true` 时新值权重为 1、权重和累积（加权均值），`adjust=false` 时才退化为 $k=\alpha$ 的递归。因此 `alpha=0.5` 只有在 `adjust=false` 时才等价于 EMA(3) 口径（$p = 2/\alpha - 1 = 3$）；默认参数下它与 TA-Lib 的 EMA 不是一个东西。

**DEMA 的预热是 EMA 的两倍**：`ta_DEMA.c` 的 `lookback` 定义为 `2 * TA_EMA_Lookback(period)`，即 $2(p - 1) + 2 \cdot \text{unstable}$，输出 `2*EMA1 - EMA2`。$p=14$ 且 `unstable=0` 时 EMA 需 13 根、DEMA 需 26 根。用 DEMA 做信号时按 EMA 的预热长度取数，尾部一定在漂移。

---

## 3. RSI：$1/p$ 与 $2/(p+1)$ 是两个不同指标

| 维度 | TA-Lib（C 与 Python 绑定同源） | greyblake/ta-rs |
| :--- | :--- | :--- |
| 平滑系数 | $1/p = 0.0714$（Wilder：`prev*=(p-1)/p` → 加增量 → `*=1/p`） | $2/(p+1) = 0.1333$（复用 EMA 常数） |
| 状态量 | `prevGain` / `prevLoss` | `up_ema` / `down_ema` |
| 输出式 | $100 \times \dfrac{prevGain}{prevGain+prevLoss}$ | $100 \times \dfrac{E_{up}}{E_{up}+E_{down}}$ |
| lookback | `period+unstable`，默认 $p=14$ → 14 | 无 lookback |
| 首 bar | — | `is_new` 分支把 up/down 均置 0.1 以避免除零，该 bar 输出 50 |
| 零变动/除零 | 分母阈值 $2.2250738585072014\times10^{-308}$；零变动输出 50 | 靠 0.1 种子规避 |
| 输入过滤 | — | 普通 `f64`，无 NaN/Inf 过滤 |

量化差距（同一 $p=14$，几何权重半衰期 $h=\ln 0.5 / \ln(1-k)$）：

| 平滑口径 | 系数 $k$ | 半衰期（根） | 相对比值 |
| :--- | ---: | ---: | ---: |
| Wilder $1/p$ | 0.0714 | 9.35 | 1.00 |
| EMA $2/(p+1)$ | 0.1333 | 4.84 | 1.93 |

代入校验：$\ln 0.5 = -0.6931$；$\ln(1-0.0714) = \ln 0.9286 = -0.0741$ → $9.35$；$\ln(1-0.1333) = \ln 0.8667 = -0.1431$ → $4.84$。**ta-rs 的 RSI 记忆只有 TA-Lib 的一半左右**，因此它会更快贴近当期价格、穿越阈值更频繁、序列自相关更低。`RSI(14) > 70` 这个阈值在两个库之间不可复制。

一个容易骗过自己的巧合：ta-rs 的首 bar 输出 50，TA-Lib 的“零变动”也输出 50。**同值不同因**——前者是防除零的占位种子，后者是零分母时的约定输出；不要用某根 bar 数值相同当作两个库口径一致的证据。

---

## 4. 流式真伪：谁是真 O(1)，谁只是向量化

| 库 | 增量粒度 | 状态接口 | 与批量 API 的关系 | 附带约束 |
| :--- | :--- | :--- | :--- | :--- |
| TA-Lib（C） | 每 bar O(1) | `TA_*_Stream` / `TA_*_OpenImpl` / `Update` / `Peek` / `Close` | 与批量 `TA_EMA` 为独立代码路径，但共享算法契约（流式捕获实时批量状态） | 需显式 `Close` 释放 |
| ta-lib-python | 每 bar O(1) | `value` / `update` / `peek`（不提交）/ `copy`（同 bar 分叉）/ `advance`（跳 bar）/ `out_range` | 与 Function API 逐位一致，例外是 Apple Silicon macOS 上 SIN/EXP/LN 等超越函数的末位差异 | 句柄不可 pickle；历史不足抛 `InsufficientHistory` |
| nardew/talipp | 每 bar 增量（纯 Python） | `update` / `remove` / `purge_oldest` | 逐 bar 维护 `input_values` / `output_values` | `ZigZag` 的 `update` / `remove` / `purge_oldest` 全抛 `TalippException` |
| greyblake/ta-rs | 每 bar `next()` | — | 逐 bar 状态推进 | 无 NaN/Inf 过滤 |
| pola-rs/polars | 全列向量化 | — | 列级 `ewm_mean` | `alpha` 必须落在 $[0,1]$ |

关键结论：**`talib.stream` 不是“整段重算的语法糖”**。`talib/stream.py` 只有 60 行，动态绑定 `_ta_lib.%s_Stream`，把每次调用委托给 C 层的 `TA_*_Open` / `Update` / `Peek` 状态机（`_stream.pxi` 声明 `TA_*_Open` 与 `TA_*_OpenAndFill`）。复杂度是每 bar O(1)，与数据长度无关。

`peek` 与 `copy` 的语义区分了“预览”与“分叉”：`peek` 拿到当前值但不提交，`copy` 用于在同一 bar 上开分支比较不同路径。由于 C 层的 `TA_EMA_Update` 会直接修改 `prevMA` 并把递推向前推进一格，如果在回放或盘中对同一根未闭合 bar 反复调用 `update`，就会过度推进递推步数、导致结果偏离 Function API——这正是逐 bar 差分与数值容差回归测试必须拦截的典型 Bug。

`polars` 在这一列是完全不同的物种：它是列式向量化 `ewm_mean`，没有逐 bar 句柄，也没有“当前 bar 状态”的概念。`bias` 与 `min_samples` 是它自带的边界参数，不与指标库的 lookback 对应。

---

## 5. 重绘：`ZigZag` 的就地改写

talipp 的 `ZigZag` 是“看似只有界内计算、实际会改历史”的典型：

- **就地改写**：它直接改写 `output_values[-1]`——末枢轴被后续更极端的值替换，即**已发出的历史枢轴会变**。这不是四舍五入误差，是重绘。
- **长度不一致**：输出长度 ≠ 输入长度；首枢轴固定为 LOW，且该 bar 返回 `None`。
- **不可回滚**：`update` / `remove` / `purge_oldest` 全部抛 `TalippException`，一旦该指标进入计算链，就无法删旧数据或回退状态，只能整体重建。
- **趋势长度口径**：`trend_length_met` 用 `len(input_values) - last_pivot.position`，依赖被压缩的内部长度，而不是外部 bar 索引。

对照之下，`Indicator.purge_oldest(size)` 会截断 `input_values` / `output_values` 并递归转发给子指标与监听者——这意味着**不调用它，长跑进程的内存就是无界的**，而且泄漏会沿指标依赖树放大。

---

## 6. 数值边界与未定义行为清单

- **TA-Lib**：`SMA_SEED=0` 为默认种子、`FIRST_BAR_SEED=1` 为替代分支；`TA_COMPATIBILITY_METASTOCK` 自 0.8.1 起只剩编译期兼容（`ta_defs.h` L172-176）——老代码里的 MetaStock 兼容指标不能靠该宏恢复数值。
- **TA-Lib RSI**：分母阈值 `2.2250738585072014e-308`，零变动输出 50；这两条是“约定”，不是“数学结果”。
- **ta-lib-python**：历史首部 NaN 会被跳过；其它位置的 NaN/Inf 进入 C 层属未定义行为；`update` 传入非有限值会抛错且句柄保持不变；历史不足抛 `InsufficientHistory`；句柄不可 pickle。
- **ta-rs**：`period==0` 报 `InvalidParameter`；`Default` 为 `EMA(9)`；输入是普通 `f64`，不筛 NaN/Inf。
- **polars**：`ewm_mean` 要求 `alpha` 在 $[0,1]$，越界走 `check_alpha` 拒绝；`ignore_nulls=true` 时 null 不进入状态分支，但权重仍按 `adjust` 语义累积——「跳过 null」与「零填充递推」是两种不同结果。
- **滑窗方差**：滑窗方差消减证据与 TA-Lib/Tulip/ta-rs/talipp 方差源码对照移至[流式指标 O(1) 数值稳定性与无重绘市场结构原语](streaming-indicators-numerical-stability-and-structure-primitives.md)。

---

## 7. 失效边界与反例

1. **把 `talib.stream` 当 tick 级增量**：它是闭 bar 状态机，`update` 每次调用都会修改 `prevMA` 并把递推推进一格（过度推进而非覆盖当根 bar 输出），只有 `peek` 才只预览不提交；用 tick 频率驱动 `update` 等于直接篡改递推次数。
2. **用 `advance` 跳 bar 后假设状态等价于“补 NaN 重算”**：跳过的 bar 不推进状态，两条路径的历史依赖性不同。
3. **依赖“NaN 被吸收”**：只有历史首部 NaN 被跳过，中部 NaN/Inf 是未定义行为；ta-rs 更直接——一个 NaN 进入 close 会永久污染后续递归。
4. **把 `polars.ewm_mean(alpha=...)` 当 TA-Lib EMA**：默认 `adjust=true` 是权重和归一的加权均值，头部与递归完全不同；要递归必须显式 `adjust=false`。
5. **拿 ta-rs 的 RSI 与 TA-Lib 做回归“对齐”**：平滑常数差 1.87 倍、半衰期差 1.93 倍，残差是系统性口径差而非浮点误差；正确做法是按库重标定 $p$，或用 $k=1/p$ 的 EMA 手工重写 Wilder。
6. **把 `ZigZag` 枢轴当训练标签**：末枢轴会被后续极值替换，等于用未来信息标注历史；同时该指标不可回滚，样本污染后只能整体重建。
7. **忘记 `purge_oldest`**：talipp 的内存随输入单调增长，并递归传递给子指标与监听者；若忽略回收，长跑进程的内存会持续累积直至触发 OOM。
8. **供应链不可锁**：`twopirllc/pandas-ta` 的 GitHub API 返回 404，版本与许可均无法确认，任何以“其默认参数”为前提的复现实验都失效；同类信号是 `microsoft/LightGBM` 的 API 404（仓库已迁至 `lightgbm-org/LightGBM`）——仓库改名会直接击穿 requirements 里的 owner/repo 锁。`HypothesisWorks/hypothesis` 的 license 字段为 `NOASSERTION`（未确认为 MPL-2.0），许可未知时不做摘录入库。

**边界总结**：本卡能给出的是“同一参数下数值为何不同、流式是否真增量、历史是否被改写”；它不能替代一次针对你实际数据集的黄金样本回归——跨库迁移的验收仍应落在固定窗口的逐位比对，而不是“看起来形状相似”。

---

## 关联卡片

- [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](technical-indicator-computation-pitfalls.md)：本卡的工程预热与时间戳对齐总纲
- [缠论形式化与重绘审计](chan-theory-formalization-and-repainting-audit.md)：重绘类结构的判定与截断一致性测试
- [散户陷阱指标审计：ZigZag、TD 与谐波](retail-trap-indicators-audit-zigzag-td-harmonics.md)：`ZigZag` 重绘在市场结构类指标中的后果
- [指标信号工程与制度切换混合](indicator-signal-engineering-and-regime-blending.md)：换库/换阈值如何改变阈值穿越频率与信号自相关
- [流式指标 O(1) 数值稳定性与无重绘市场结构原语](streaming-indicators-numerical-stability-and-structure-primitives.md)：滑窗方差消减证据与 TA-Lib/Tulip/ta-rs/talipp 方差源码对照
- [时点数据与公司行动](../03-backtesting-validation/point-in-time-and-corporate-actions.md)：预热窗口与时点数据在同一条流水线上的对齐要求
