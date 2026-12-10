---
id: ind-ehlers-dsp-filters-and-cycles
title: "John Ehlers 数字信号处理滤波：SuperSmoother、Roofing Filter 与 MAMA/FAMA"
domain: 09-indicators-factors
subdomain: dsp-filters
kind: indicator
markets: [crypto-perp, futures, equities, fx]
tags: [ehlers, dsp, supersmoother, roofing-filter, mama-fama, hilbert-transform, cycle]
evidence: practitioner
sources:
  - "Ehlers, J. F. (2013), Cycle Analytics for Traders (Wiley) & Technical Analysis of Stocks & Commodities (TASC)"
  - "everget/tradingview-pinescript-indicators (MIT) — John Ehlers DSP 开源实现集"
  - "TradingView Official TASC Open-Source Scripts"
updated: 2026-12-10
summary: "将数字信号处理（巴特沃斯低通、高通去趋势与希尔伯特相位自适应）引入金融序列降噪；核心优势是极低群延迟与抗混叠，核心失效点在于金融周期非平稳漂移。"
---

# John Ehlers 数字信号处理滤波：SuperSmoother、Roofing Filter 与 MAMA/FAMA

> **核心判断**：传统 SMA/EMA 在“平滑度”与“滞后性”上的权衡效率远低于数字信号处理（DSP）滤波器；Ehlers 系列的真正量化价值在于**替换高滞后低通平滑器与剥离趋势/周期分量**，而非幻想用希尔伯特变换精准预测固定周期顶底。

---

## 1. 核心滤波器家族与数学定义

金融 K 线采样间隔固定为 1 Bar，奈奎斯特（Nyquist）截止周期为 2 Bars；Ehlers 将经典 IIR（无限脉冲响应）滤波器离散化，用极少递归阶数大幅压低高频噪声：

| 滤波器 | 核心结构 | 物理作用 | 典型参数 |
|---|---|---|---|
| **SuperSmoother（二阶巴特沃斯低通）** | $S_t = c_1 \frac{P_t + P_{t-1}}{2} + c_2 S_{t-1} + c_3 S_{t-2}$ | 在同等滞后下，高频衰减远陡峭于 EMA/SMA，且消除采样混叠噪声 | 截止周期 $N \in [8, 20]$ |
| **Roofing Filter（屋顶滤波器）** | 先过二阶高通滤波器（去长周期趋势漂移），再过 SuperSmoother（去短周期毛刺） | 形成带通窗口 $[N_{\text{low}}, N_{\text{high}}]$，为震荡指标（RSI/Stoch）提供去趋势平稳输入 | 低截 `10`、高截 `48` |
| **MAMA / FAMA** | 经希尔伯特变换估算瞬时相位变化率 $\Delta\phi_t$，动态调整 $\alpha_t = \text{clip}(\text{FastLimit} / \Delta\phi_t, \text{SlowLimit}, \text{FastLimit})$ | 趋势加速时快跟、震荡盘整时急刹车，形成极简双线自适应交叉 | `Fast=0.5`, `Slow=0.05` |
| **Decycler / Instantaneous Trendline** | 价格减去高通分量：$D_t = P_t - \text{HP}_t$ | 保留低频趋势主干，相位滞后远低于同周期传统均线 | 截止周期 `40–125` |

### SuperSmoother 严格因果实现（零未来函数）

```python
import math
import numpy as np

def ehlers_supersmoother(price: np.ndarray, period: int = 10) -> np.ndarray:
    """二阶巴特沃斯 SuperSmoother 低通滤波器（严格因果递归）。"""
    a1 = math.exp(-math.sqrt(2.0) * math.pi / period)
    b1 = 2.0 * a1 * math.cos(math.sqrt(2.0) * math.pi / period)
    c2 = b1
    c3 = -(a1 * a1)
    c1 = 1.0 - c2 - c3
    out = np.copy(price).astype(float)
    for t in range(2, len(price)):
        out[t] = c1 * 0.5 * (price[t] + price[t - 1]) + c2 * out[t - 1] + c3 * out[t - 2]
    return out
```

---

## 2. 实战用法与正确定位

1. **作为基础特征预处理层（最稳健用法）**：在构建动量、均值回归或跨资产趋势核时，用 `SuperSmoother(10–20)` 替代普通 EMA 对价格或收益率平滑，可在同等信号频率下降低噪声误触发。
2. **Roofing Filter 改造震荡器**：先对价格施加 Roofing Filter 剥离单边漂移，再输入随机指标或 RSI，能显著缓解强单边趋势中传统震荡器长期钝化贴边的问题。
3. **趋势与周期体制（Regime）分离**：利用高通/带通能量占比区分当前处于“强趋势漂移”还是“窄幅周期震荡”，作为子策略仓位开关而非单点择时箭头。
4. **严格因果边界**：所有实盘可用的 DSP 滤波器**必须为单侧因果 IIR/FIR**（仅依赖 $t, t-1, \dots$）；绝不可使用 `scipy.signal.filtfilt`（双向零相位滤波）回测，否则等价于全段未来函数。

---

## 3. 失效方式与反面证据

1. **金融市场不存在稳定的主导正弦周期**：通信工程假设信号围绕稳定载波频率振荡，而金融价格更接近带跳跃的非平稳扩散过程；实证中依赖希尔伯特变换（Hilbert Transform）或自相关周期图（Autocorrelation Periodogram）实时估测“当前主导周期”往往高度不稳定，导致 MAMA/FAMA 在急转 V 型反转中出现滞后甩尾。
2. **极点振铃效应（Ringing / Overshoot）**：高阶或低阻尼 IIR 滤波器遇到突发财报跳空、插针瀑布等阶跃/脉冲冲击时，会产生持续多根 K 线的伪振荡“余波”，在急跌后制造虚假抄底信号。
3. **递归预热期漂移**：二阶高通与 SuperSmoother 属于强递归 IIR 滤波器，若实盘流式拉取的预热长度不足（尤其 `HighPass(48+)`），初值误差衰减缓慢，需保证至少 `5 × 最大截止周期` 的稳定预热窗口。
4. **参数过拟合幻觉**：在单品种上精细扫描带通区间 $[N_{\text{low}}, N_{\text{high}}]$ 极易拟合历史特定波段长度，跨品种/样本外往往迅速退化为普通双均线表现。

---

## 关联卡片

- [EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线](adaptive-moving-averages.md)
- [ADX/DMI、考夫曼效率比 ER 与趋势强度度量](adx-dmi-and-trend-efficiency.md)
- [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](technical-indicator-computation-pitfalls.md)
- [六层反过拟合审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
