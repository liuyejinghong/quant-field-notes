---
id: ind-vwap-and-anchored-vwap
title: "VWAP、Anchored VWAP 与机构成交基准偏离"
domain: 09-indicators-factors
subdomain: volume-price
kind: indicator
markets: [equities, futures, crypto-perp]
tags: [vwap, anchored-vwap, benchmark, institutional, mean-reversion, volume-profile]
evidence: practitioner
sources:
  - "Berkowitz, S. A. et al. (1988), The Total Cost of Transactions on the NYSE, Journal of Finance"
  - "Shannon, B. (2023), Maximum Trading Gains with Anchored VWAP"
  - "wukan1986/ta_cn (MIT) — 成交量加权均价工程实现"
updated: 2026-12-10
summary: "VWAP 衡量给定锚定区间内市场真实平均持仓成本；作为机构执行基准与动态支撑阻力，其偏离度标准差常用于日内均值回归与趋势回踩确认。"
---

# VWAP、Anchored VWAP 与机构成交基准偏离

> **核心判断**：普通均线平等对待每一根 K 线的时间，而 VWAP 按成交量加权，直接刻画了“自锚定点以来全市场筹码的真实平均成本”；偏离 VWAP 越远，反向均值回归或成本区博弈的张力越强。

---

## 1. 数学定义与三类锚定口径

给定锚定起点 $t_0$ 到当前时刻 $t$，以典型价格 $P_i = (H_i + L_i + C_i)/3$（或逐笔成交价）与成交量 $V_i$ 计算：

$$\text{VWAP}_{t_0 \to t} = \frac{\sum_{i=t_0}^{t} P_i \cdot V_i}{\sum_{i=t_0}^{t} V_i}, \quad \sigma_{\text{vwap}, t} = \sqrt{\frac{\sum_{i=t_0}^{t} V_i (P_i - \text{VWAP}_t)^2}{\sum_{i=t_0}^{t} V_i}}$$

| 口径类型 | 锚定起点 $t_0$ | 核心用途 |
|---|---|---|
| **Session VWAP** | 当日开盘（股票）或 UTC 00:00（加密） | 日内均值回归（$\pm 2\sigma$ 通道）、机构执行滑点考核基准 |
| **Rolling VWAP** | 过去固定 $N$ 根 K 线（如 24h/7d） | 消除 UTC 00:00 重置跳变，适合 24/7 连续策略因子 |
| **Anchored VWAP (AVWAP)** | 重大事件点（财报跳空、美联储决议、波段高低点、爆仓插针） | 追踪特定事件后入场资金的集体盈亏平衡线 |

```python
# Rolling VWAP 与 Z-Score 偏离度（无未来函数标准写法）
tp = (high + low + close) / 3.0
pv = tp * volume
r_vwap = pv.rolling(n).sum() / volume.rolling(n).sum()
r_var = ((tp - r_vwap) ** 2 * volume).rolling(n).sum() / volume.rolling(n).sum()
vwap_z = (close - r_vwap) / np.sqrt(r_var + 1e-12)
```

---

## 2. 实战用法与参数边界

- **日内回归 vs 顺势回踩**：在无重大基本面催化、日内振幅受限的震荡市，价格触及 `VWAP ± 2σ` 时倾向向 VWAP 回归；但在强趋势日（如开盘即放量单边走高），价格会沿着 `VWAP + 1σ` 上方运行，此时在 `+2σ` 逆势做空属于“接飞刀”，应改用回踩 VWAP 顺势接多。
- **AVWAP 心理成本博弈**：当价格从重大事件高点下跌后首次反弹至事件起点的 AVWAP 时，前期被套筹码集体解套，常形成强抛压阻力；反之若放量站稳该 AVWAP，意味着买方吸收了全部套牢盘。
- **多周期 AVWAP 共振区**：将“最近一次重大跌破起点”与“年线/季度起点”两条 AVWAP 同时投射在图表上，两者交汇区常构成机构流动性密集防御带。

---

## 3. 失效方式与反面证据

- **尾盘/重置前惯性钝化**：Session VWAP 随着累积分母 $\sum V_i$ 不断变大，到交易时段后半段对新成交价格的敏感度急剧下降（“尾巴摇不动狗”），失去短线参考灵敏度；开盘前几分钟则因分母极小而剧烈抖动。
- **24/7 市场的任意重置点**：加密货币不存在物理开盘，强行按 UTC 00:00 重置 VWAP 会在换日瞬间产生无经济学意义的基准跳变；实盘因子化建议改用 Rolling VWAP 或重大波动锚定。
- **刷量与异常大单扭曲**：在存在做市商自成交（Wash Trading）或大宗暗盘补录（Block Trade）的时段，单根畸高成交量会瞬间把 VWAP 永久性拉偏。
- **强单边趋势日逆势致命**：在宏观重磅数据日（如非农/CPI）形成趋势单边日时，价格全天单向偏离 Session VWAP 超过 `+2σ` 且不回归，机械均值回归策略会遭遇连续止损。

### 工程接入清单
- 回测中计算实时 VWAP 只能累加截至当前 Bar 的成交量，严禁用全天总成交量归一化分母；
- 24/7 连续市场优先采用固定时间长度的 Rolling VWAP 或重大波动锚定 AVWAP。

---

## 关联卡片

- [主动买卖差 Delta、累积成交量差 CVD 与背离陷阱](cvd-and-order-flow-delta.md)
- [EMA/HMA/KAMA/VWMA/SuperTrend 等自适应均线](adaptive-moving-averages.md)
- [最优执行与 VWAP/TWAP 拆单](../04-execution-microstructure/algorithms-twap-vwap-almgren-chriss.md)
- [WorldQuant 101 公式化 Alpha 体系与衰减规律](worldquant-101-alphas.md)
- [成交量分布（Volume Profile）与足迹图（Footprint）微结构](volume-profile-and-footprint-microstructure.md)
