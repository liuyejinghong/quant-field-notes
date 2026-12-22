---
id: strat-option-to-stock-information-diffusion
title: "期权到现货的信息扩散：平价偏离（IV Spread）、波动率偏斜（Smirk）与 O/S 成交量比"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities]
tags: [option-to-stock, information-diffusion, put-call-parity, volatility-spread, volatility-smirk, os-ratio, informed-trading]
evidence: peer-reviewed
sources:
  - "Kelly, B., Kuznetsov, B., Malamud, S. & Xu, T. A. (2026). *Deep Learning from Implied Volatility Surfaces.* Journal of Investment Management, 24(4), AQR Research, https://www.aqr.com/Insights/Research/Journal-Article/Deep-Learning-from-Implied-Volatility-Surfaces（2026-12-22 读 AQR 摘要核验；付费墙内净夏普/alpha 表未核）"
  - "David Easley, Maureen O'Hara & P. S. Srinivas (1998), Option Volume and Stock Prices: Evidence on Where Informed Traders Trade, Journal of Finance, 53(2), 431-465"
  - "Martijn Cremers & David Weinbaum (2010), Deviations from Put-Call Parity and Stock Return Predictability, Journal of Financial and Quantitative Analysis, 45(2), 335-367"
  - "Yuhang Xing, Xiaoyan Zhang & Rui Zhao (2010), What Does the Individual Option Volatility Smirk Tell Us About Future Equity Returns?, Journal of Financial and Quantitative Analysis, 45(3), 641-662"
  - "Travis L. Johnson & Eric C. So (2012), The Option to Stock Volume Ratio and Future Returns, Journal of Financial Economics, 106(2), 262-286"
updated: 2026-12-22
summary: "由于期权提供高隐含杠杆并可规避股票现货的高额融券限制，掌握私有信息的交易者常率先在期权市场建仓；看涨-看跌平价 IV 偏离、个股波动率偏斜陡峭度与期权/现货成交量比（O/S）是三大经顶刊验证的跨市场领先信号。"
---

# 期权到现货的信息扩散：平价偏离（IV Spread）、波动率偏斜（Smirk）与 O/S 成交量比

> **核心判断**：如果把股票现货与同标的期权链看作同一信息流的双通道，**期权市场往往是知情交易者（尤其是掌握利空信息者）的第一落脚点**。因为股票做空面临融券难、借券费高与无限亏损约束，而买 Put 或合成空头自带杠杆与亏损封顶——这种非对称市场摩擦导致期权定价失真与成交放量系统性**领先现货股票价格调整**。

| 难度 | 持有周期 | 市场 | 数据要求 |
| :--- | :--- | :--- | :--- |
| 🔴 高级（美式期权股息与报价清洗极难） | 1 周至 1 个月（部分平价偏离信号集中在 1–5 交易日） | 美股个股期权（OPRA / OptionMetrics）及高流动性加密期权 | 同日同步快照的期权链 Bid/Ask、IV、成交量、未平仓量与精确预期股息 |

---

## 1. 理论机制：为什么知情资金先去期权，信息再流回现货

Easley, O'Hara & Srinivas (1998) 建立的多市场知情交易模型给出两大条件：当期权具备**足够高的隐含杠杆**且**股票现货存在做空摩擦（Short-Sale Constraints）** 时，知情交易者会主动选择在期权市场（特别是虚值合约）下单。

期权做市商在承接单边买单后，会立刻抬高对应方向的隐含波动率（IV）并去现货市场做 Delta 对冲；但由于股票市场存在做空限制与流动性分割，**期权端的供需失衡往往在现货完全重估之前就已经清晰刻在波动率曲面上**。

---

## 2. 三大顶级期刊验证的期权→现货领先信号

| 信号名称 | 权威出处 | 核心数学定义 | 预测方向与经济学直觉 |
| :--- | :--- | :--- | :--- |
| **看涨–看跌平价偏离（IV Spread / Volatility Spread）** | Cremers & Weinbaum (2010, *JFQA*) | $\text{VS}_{i,t} = \sum_{j} w_{i,j,t}\bigl(\text{IV}_{i,j,t}^{\text{Call}} - \text{IV}_{i,j,t}^{\text{Put}}\bigr)$（同到期 $T$、同行权价 $K$ 配对，按未平仓量加权） | **正相关**：Call 相对 Put 越贵（$\text{VS} > 0$），未来股票越跑赢；Put 相对 Call 越贵（$\text{VS} < 0$），未来股票越跑输（反映隐含借券成本飙升与知情看空买盘） |
| **波动率偏斜陡峭度（Volatility Smirk / Skew）** | Xing, Zhang & Zhao (2010, *JFQA*) | $\text{SKEW}_{i,t} = \text{IV}_{i,t}^{\text{OTM Put}} - \text{IV}_{i,t}^{\text{ATM Call}}$（常见取 30–60 天到期、Delta 约 $-0.25$ 虚值 Put 减平值 Call） | **负相关**：Smirk 越陡峭（虚值 Put 极度昂贵）的股票，未来数周至数月显著跑输偏斜最平坦的股票；反映知情空头集中扫货 OTM Put |
| **期权/现货成交量比（O/S Ratio）** | Johnson & So (2012, *JFE*) | $\text{O/S}_{i,t} = \frac{\text{OptionVol}_{i,t}}{\text{StockVol}_{i,t}}$（通常按合约份额归一化，取过去 5 日或滚动均值） | **负相关**：即便完全不知道期权成交是买还是卖，**高 O/S 股票也显著跑输低 O/S 股票**——因为现货做空受阻，负面消息比正面消息更不成比例地涌向期权市场 |

---

## 3. 严谨构造流程与关键清洗步骤

```python
import numpy as np
import pandas as pd

def compute_iv_spread_and_smirk(chain_df: pd.DataFrame) -> dict[str, float]:
    """
    chain_df 须先剔除：零买价、价差过宽 (ask-bid)/mid > 0.5、到期 < 10d 或 > 90d、
    以及未正确扣除离散预期股息的异常 IV 样本。
    """
    calls = chain_df[chain_df["cp"] == "C"]
    puts = chain_df[chain_df["cp"] == "P"]

    # 1. Cremers-Weinbaum IV Spread（同行权价 + 同到期配对，按双边 OI 平均加权）
    paired = calls.merge(puts, on=["expiry", "strike"], suffixes=("_c", "_p"))
    if paired.empty:
        iv_spread = np.nan
    else:
        w = 0.5 * (paired["open_interest_c"] + paired["open_interest_p"])
        iv_spread = float(np.average(paired["iv_c"] - paired["iv_p"], weights=w)) if w.sum() > 0 else np.nan

    # 2. Xing-Zhang-Zhao Volatility Smirk（OTM Put - ATM Call）
    otm_p = puts[(puts["delta"] <= -0.15) & (puts["delta"] >= -0.35)]
    atm_c = calls[(calls["delta"] >= 0.45) & (calls["delta"] <= 0.55)]
    smirk = float(otm_p["iv"].mean() - atm_c["iv"].mean()) if (not otm_p.empty and not atm_c.empty) else np.nan
    return {"iv_spread": iv_spread, "vol_smirk": smirk}
```

### 决定策略生死的 3 道数据卫门

1. **美式期权提前行权与股息剥离**：美股个股期权均为美式期权。若数据商反推 IV 时未准确扣减到期前的预期现金股息，除息前夕看跌平价会出现巨大“假偏离”（Put IV 虚高），直接污染 `IV Spread` 信号。必须使用严格按美式二叉树/有限差分模型与 PIT 股息计算的 IV（如 QuantLib 美式引擎或机构级 OptionMetrics 口径）。
2. **同步时间戳（Synchronized Snapshot）**：股票收盘为 16:00 ET，但部分期权链历史记录的收盘快照时间存在微秒至数分钟错位（早期甚至取 16:02 报价）；若期权报价晚于股票收盘 1 分钟，会把盘后新闻伪装成“期权领先股票”的前视泄露！须使用盘中同步快照（如 15:45 ET 同步抓取现货与期权双边中价）验证。
3. **做空约束的双面性**：`IV Spread` 极负的股票往往同时处于高借券费（Hard-to-Borrow）状态——平价偏离的一部分本来就是**合成空头内嵌的借券利率**！实盘若直接去现货做空这些股票，支付的融券费用可能吃掉一半以上甚至全部纸面超额收益。

---

## 失效方式与反面证据

1. **2020 年后的散户末日期权（0DTE / 周度 Call）狂潮扭曲 O/S 信号**：Johnson & So (2012) 的经典负向 O/S 规律建立在“机构知情空头主导期权放量”的假设上。2020 年后散户涌入短期限深度虚值 Call 赌博（Meme Stocks、0DTE 期权），导致高 O/S 往往混杂大量非知情看涨散户流，若不剔除 `< 7 天` 到期与小额散户单（或区分 Call/Put 比例），传统 O/S 因子极性会剧烈漂移甚至失效。
2. **盘口陈旧报价（Stale Quotes）制造虚假偏斜**：低流动性个股的虚值 Put 往往数小时无成交，做市商挂着极宽的点差（例如 Bid `0.05` / Ask `0.40`）；用中价反推 IV 会制造出极度畸形的假 Smirk，必须严格过滤 `Bid > 0`、`OI > 0` 与相对点差上限。
3. **高频执行与换手成本**：`IV Spread` 预测力衰减很快（最强在 1–5 个交易日内），按日或周频高换手交易中小盘现货，扣除冲击成本与高额借券费后，纯线性多空极易变为净负；更适合作为现有股票多因子组合的**风险过滤或调仓择时叠加层**（避开 `IV Spread` 极负与 Smirk 极陡的雷区）。

---

## 2026 增量：IV 曲面图像的 CNN 特征（Kelly et al. 2026）

Kelly, Kuznetsov, Malamud & Xu（*Journal of Investment Management* 24(4), 2026-11-01；AQR 摘要）把个股 IV 曲面视作二维图像，用 CNN 集成提取波动率水平、斜率、偏度等传统度量无法捕捉的非线性局部模式：需要 **>100 个主线性特征**才能复现模型预测力；信号与现有期权隐含特征重叠很小，相对标准股票与期权因子有潜在显著 alpha（AQR 摘要措辞）。AQR 自述小盘股对业绩贡献显著，计入估算交易成本与卖空约束后部分模型仍显著；具体净夏普/alpha 表格在付费墙内，本卡未核对。

## 关联卡片

- [信息扩散与动量溢出：供应链、复杂集团、地理与共享分析师传导](../equities/information-diffusion-and-lead-lag-spillovers.md)
- [跨资产信息扩散：股债动量溢出与 CDS 领先股票](../multi-asset/credit-to-equity-and-cross-asset-spillovers.md)
- [期权偏度交易与尾部对冲](options-skew-and-tail-hedging.md)
- [交易者的期权数学](../../01-foundations/options-math.md)
- [随机波动率模型（Heston / SABR）数值陷阱与 QuantLib 核心定价架构](../../01-foundations/stochastic-volatility-heston-sabr-and-quantlib.md)
- [空头头寸信号（Short Interest）](../equities/short-interest.md)
