---
id: ind-kernel-regression-and-knn-indicators
title: "核回归（Nadaraya-Watson）与在线 k-NN（Lorentzian）指标的原理与重绘/过拟合陷阱"
domain: 09-indicators-factors
subdomain: nonparametric-ml
kind: indicator
markets: [crypto-perp, equities, futures, fx]
tags: [nadaraya-watson, kernel-regression, lorentzian, knn, repainting, overfitting]
evidence: empirical
sources:
  - "Nadaraya, E. A. (1964) & Watson, G. S. (1964), On Estimating Regression"
  - "LuxAlgo Nadaraya-Watson Envelope & jdehorty Machine Learning: Lorentzian Classification v2 (artificial-intelligence-edge/lorentzian-classification pinned Pine v6 source)"
  - "Quant community out-of-sample replication & repainting audits (2023–2026)"
updated: 2026-12-25
summary: "拆解图表社区最热门的两类统计/ML 指标：居中核回归本质是未来函数重绘（改为因果即退化为加权均线）；洛伦兹距离 k-NN 对历史窗口与超参高度敏感，极易样本内过拟合。"
---

# 核回归（Nadaraya-Watson）与在线 k-NN（Lorentzian）指标的原理与重绘/过拟合陷阱

> **核心判断**：社区高赞“AI/统计神指标”之所以在历史图表上神乎其技，核心原因往往只有两个：**非因果双向平滑（重绘）** 或**高自由度超参在固定图表窗口上的隐性过拟合**；剔除这两层滤镜后，其真实样本外边际普遍退化至普通加权均线或轻量基线水平。

---

## 1. Nadaraya-Watson 核回归：居中窗口 vs 因果窗口

Nadaraya-Watson（NW）估计量用核函数 $K_h(\cdot)$（常用高斯核或有理二次核 Rational Quadratic）对邻域价格做非参数局部加权平均：

$$\hat{y}_t = \frac{\sum_{j} K_h(t - j) \, y_j}{\sum_{j} K_h(t - j)}, \quad K_h(u) = \exp\!\left(-\frac{u^2}{2h^2}\right)$$

| 计算口径 | 求和区间 $j$ | 因果性 | 真实表现 |
|---|---|---|---|
| **居中窗口（Centered / Repainting）** | $j \in [t - W, \, t + W]$（含未来 $W$ 根） | **严重未来函数** | 历史图上完美包络每一个拐点；实盘每来一根新 K 线都会回头改写过去曲线与突破箭头 |
| **单侧因果（Causal / Non-Repainting）** | $j \in [t - W, \, t]$（仅用历史） | 严格无重绘 | 数学上等价于一个**高斯权重 FIR 移动平均线（LWMA 变体）**，滞后性与普通平滑器无本质区别 |

> **关键区分（源码核验）**：社区常把 `LuxAlgo` 居中 NW 包络（含未来 $W$ 根，真重绘）与 `jdehorty` `ports/pinescript/libraries/KernelFunctions.pine`（`@fe3cb42`，Pine v5）混为一谈。实读后者源码（L14–41）可知，其有理二次核与高斯核采用单侧 `y = _src[i]`（`i = 0 .. 1 + startAtBar`，默认仅回看最近 `27` 根），收盘后**不重绘**——真正需要警惕的是把它当“AI 预测器”而非短窗因果 FIR 均线。

### 因果核回归的本质还原

```python
import numpy as np

def causal_nadaraya_watson(price: np.ndarray, bandwidth: float = 8.0, window: int = 50) -> np.ndarray:
    """严格因果（单侧）高斯核回归：仅使用 [t-window+1 .. t]，零重绘。"""
    lags = np.arange(window, dtype=float)
    weights = np.exp(-(lags ** 2) / (2.0 * bandwidth ** 2))
    weights /= weights.sum()
    out = np.full_like(price, np.nan, dtype=float)
    for t in range(window - 1, len(price)):
        # price[t] 对应 lag=0（最大权重），严格单侧卷积
        seg = price[t - window + 1 : t + 1][::-1]
        out[t] = np.dot(weights, seg)
    return out
```

---

## 2. 在线 k-NN 与洛伦兹距离（Lorentzian Classification）

以高赞开源脚本 `Lorentzian Classification` 为代表，其核心思路是将多维标准化指标向量 $\mathbf{x}_t = (\text{RSI}, \text{WT}, \text{CCI}, \text{ADX}, \dots)$ 与历史样本做近似 $k$-近邻匹配，以历史未来 $H$ 根（默认 $H=4$）涨跌标签的投票和作为方向预测，并改用**洛伦兹距离（Lorentzian Distance）** 替代欧氏距离：

$$d_L(\mathbf{x}_t, \mathbf{x}_i) = \sum_{m=1}^{d} \ln\!\left(1 + \left|x_{t,m} - x_{i,m}\right|\right)$$

- **真正有价值的数学直觉**：对数压缩 $\ln(1 + |\Delta|)$ 对金融数据中的厚尾插针和黑天鹅离群值具有天然鲁棒性（类似 Huber / 鲁棒损失），避免单一极端特征主导近邻排序。
- **工程与建模硬伤**：
  1. **样本窗口路径依赖**：图表中仅保留最近 $M$ 根（如 `maxBarsBack=2000`）作为训练集，改变图表加载起点或周期会直接改变历史近邻集合与买卖信号，缺乏平稳性。
  2. **固定短视标签（Fixed 4-Bar Horizon）脱离盈亏比与成本**：用 `close[t+4] > close[t]` 二分类完全忽略路径回撤、波动率量级与手续费滑点；许多社区复测显示，真正贡献纸面收益的是外挂的 ATR 止损/追踪过滤层，而非 k-NN 分类器本身。
  3. **时间序列标签泄露风险**：若在 $t$ 时刻允许检索距离过近的历史样本 $i \in [t-H+1, t-1]$，其对应的未来 $H$-bar 标签在 $t$ 时刻尚未兑现，必须施加严格 Purge 间隔（$i \le t - H$）。

---

## 3. 失效方式与反面证据

1. **视觉营销与重绘错觉**：开启居中 NW 包络线在历史图上做肉眼复盘会产生极强的“高抛低吸必胜”幻觉；一旦接入 Webhook 实盘或执行 Prefix Invariance 测试，通道上下轨实时漂移，假突破信号在盘后被悄然擦除。
2. **维度灾难与特征共线性**：在线 k-NN 在低维空间若塞入 4–5 个高度相关的动量振荡器（RSI、CCI、WaveTrend），距离度量实质上只是重复计算同一维动量，样本外信息比率接近噪声。
3. **非平稳体制切换失效**：k-NN 隐含假设“历史最相似的局部形态会重复相同结果”；当市场从低波震荡切换至宏观单边趋势（如通胀冲击或流动性枯竭）时，旧记忆库会持续给出逆势抄底/摸顶信号。

### 正确借鉴方式
- **保留洛伦兹/对数鲁棒距离**作为离线特征工程或状态检索工具，但必须放在严格的 Purged Walk-Forward 与 `overfit-guard` 六层校验下与极简基线对比；
- **弃用一切非因果核平滑作为交易信号**；若确需核平滑，只使用严格单侧因果卷积并与同延迟的 EMA/SuperSmoother 做消融对照。

---

## 关联卡片

- [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](technical-indicator-computation-pitfalls.md)
- [ML4T 机器学习交易全链路架构](../06-research-systems/ml4t-end-to-end-pipeline.md)
- [为什么 Transformer 在股票/低信噪比金融预测中常不敌树模型](../06-research-systems/transformer-vs-tabular-in-quant.md)
- [六层反过拟合审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [TradingView 头部开源指标源码级审计：Lorentzian / SMC / Squeeze / UT Bot / WaveTrend 与 PineCoders 原语](tradingview-top-scripts-source-audit.md)
