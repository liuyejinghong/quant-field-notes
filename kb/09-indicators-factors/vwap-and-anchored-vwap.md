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
  - "Berkowitz, S. A., Logue, D. E. & Noser, E. A. (1988), The Total Cost of Transactions on the NYSE, Journal of Finance, 43(1), 97–112"
  - "Madhavan, A. (2002), VWAP Strategies, Trading, 2002(1), 32–39"
  - "Białkowski, J., Darolles, S. & Le Fol, G. (2008), Improving VWAP Strategies: A Dynamic Volume Approach, Journal of Banking & Finance, 32(9), 1709–1722"
  - "Shannon, B. (2023), Maximum Trading Gains with Anchored VWAP"
  - "wukan1986/ta_cn (MIT) — 成交量加权均价工程实现"
  - "Practitioner intraday ES VWAP ±1σ regime observation (@TapeWise_pro, 2026-12-10)"
updated: 2026-12-11
summary: "VWAP 并非玄学均线，而是由机构按预期成交量拆单与基准考核（买方倾向低于 VWAP 成交、卖方倾向高于 VWAP 成交）共同塑造的真实筹码成本坐标；结合 ±1σ/±2σ 带宽与 Volume Profile 接受度，可区分均衡回归日与单边失衡日，并警惕大单自冲击循环。"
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

## 2. 为什么 VWAP 不是玄学线：机构基准激励与 $\pm 1\sigma$ 体制切换

VWAP 之所以在股指期货（如 ES）与大盘股日内盘口反复成为关键博弈边界，背后不是技术图形自我实现，而是清晰的**机构执行微结构激励**：

1. **拆单算法的目标是“贴近基准”，而非“把价格推向 VWAP”**：自 Berkowitz, Logue & Noser (1988) 将 VWAP 确立为全市场成交成本基准后，主流机构执行算法按预期日内 U 型成交量曲线切分母单（Madhavan, 2002；动态量能分解见 Białkowski, Darolles & Le Fol, 2008）。算法本身是被动跟随成交量节奏，并不试图拉升或砸盘到 VWAP。
2. **考核不对称塑造“便宜/昂贵”报价地图**：由于大量卖方执行台与买方交易台以当日 Session VWAP 作为绩效考核线，**买方倾向在 VWAP 下方挂单或加大参与率以“跑赢基准”，卖方则倾向在 VWAP 上方积极出货**。这种集体激励把 VWAP 及其 $\pm 1\sigma / \pm 2\sigma$ 标准差带转化成了市场参与者评估价格高低与集中防御流动性的坐标系。
3. **$\pm 1\sigma$ 处的两类日内体制（Balance vs. Initiative）**：结合拍卖市场理论（AMT）与分时段 Volume Profile，可区分两类截然相反的盘口行为：

| 日内体制 | 盘口特征（VWAP $\pm 1\sigma$ 与分时段 POC） | 机构行为与策略含义 |
| :--- | :--- | :--- |
| **均衡震荡日（Balance / Responsive）** | 价格偏离至 $\pm 1\sigma$ / $\pm 2\sigma$ 后缺乏持续放量接受，30 分钟 POC 保持在区间内重叠 | 逆势对手方在 VWAP 上下两侧积极赚取基准优价，均值回归占优 |
| **失衡趋势日（Imbalance / Initiative）** | 价格在 $+1\sigma$ 上方或 $-1\sigma$ 下方形成持续时间与成交量**接受（Acceptance）**，分时段 POC 沿单边阶梯迁移 | 主动方向资金占据主导，原在反向等待贴水成交的基准买/卖单被迫追价或撤退；此时**逆势摸顶/抄底 $\pm 1\sigma$ 极易被趋势碾压**，重测 VWAP 或 $\pm 1\sigma$ 失败反而构成顺势延续确认 |

> [!NOTE]
> **单日图例不是统计规律**：盘面复盘中常见“ES 3 分钟图在 $+1\sigma$ 受阻 → 反抽 VWAP 失败 → 反抽 $-1\sigma$ 再度失败并单边跌超百点”的教科书案例，但此类单日样本只能说明**机制存在**，绝不构成统计胜率证明——在均衡震荡日走势完全相反。量化落地必须叠加体制识别（如前序波动率、开盘量比 RVOL、分时段 POC 迁移方向），不可机械追涨或机械逆势。

---

## 3. 实战用法与参数边界

- **日内回归 vs 顺势回踩**：在无重大基本面催化、日内振幅受限的震荡市，价格触及 `VWAP ± 2σ` 时倾向向 VWAP 回归；但在强趋势日（如开盘即放量单边走高并被接受在 `VWAP + 1σ` 上方），在 `+1σ` / `+2σ` 逆势做空属于“与主动资金对赌”，应切换为顺势回踩确认。
- **AVWAP 心理成本博弈**：当价格从重大事件高点下跌后首次反弹至事件起点的 AVWAP 时，前期被套筹码集体解套，常形成强抛压阻力；反之若放量站稳该 AVWAP，意味着买方吸收了全部套牢盘。
- **多周期 AVWAP 共振区**：将“最近一次重大跌破起点”与“年线/季度起点”两条 AVWAP 同时投射在图表上，两者交汇区常构成机构流动性密集防御带。

---

## 4. 失效方式与反面证据

- **大单自冲击循环（VWAP Circularity & Gaming，Madhavan 2002）**：当单一机构订单占当日成交量比例过高（如 $>5\%\text{–}10\%$ ADV）时，自身持续推高成交价的同时也把市场当日 VWAP 一同拉高，账面看似“紧贴甚至跑赢 VWAP”，实则相对下单到达价（Arrival Price）已造成惨重的实施缺口（Implementation Shortfall）亏损。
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
