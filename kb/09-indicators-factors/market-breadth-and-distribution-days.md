---
id: ind-market-breadth-and-distribution-days
title: "市场广度指标：腾落线 AD、新高新低比与派发日"
domain: 09-indicators-factors
subdomain: market-breadth
kind: indicator
markets: [equities, crypto-perp]
tags: [market-breadth, advance-decline, mcclellan, distribution-days, follow-through-day, regime]
evidence: empirical
sources:
  - "O'Neil, W. J. (1988), How to Make Money in Stocks (Distribution Days & FTD)"
  - "McClellan, S. & M. (1969), Patterns for Profit (McClellan Oscillator)"
  - "tradermonty/claude-trading-skills (MIT) — Market breadth & institutional distribution tracking patterns"
  - "aaajiao/RSI--Breadth-Multi-Factor-Indicator (MIT, Pine Script v6) source audit"
updated: 2026-12-10
summary: "市场广度通过全市场上涨家数、新高新低比与机构放量派发日计数，捕捉指数被少数权重股掩盖的内部恶化，用于大盘仓位风险开关而非单只标的择时。"
---

# 市场广度指标：腾落线 AD、新高新低比与派发日

> **核心判断**：市值加权指数（如标普 500、纳斯达克 100 或 BTC 主导的加密大盘）极易被少数巨头掩盖内部失血；市场广度指标的价值在于**提前识别“指数还在新高、大多数个股已步入熊市”的隐蔽见顶结构**。

---

## 1. 核心指标家族与计算口径

| 指标 | 公式 / 定义 | 信号阈值与含义 |
|---|---|---|
| **腾落线（AD Line）** | $\text{AD}_t = \text{AD}_{t-1} + (N_{\text{up}, t} - N_{\text{down}, t})$ | 指数创新高但 AD Line 连续低点走低（顶背离）→ 内部参与度萎缩 |
| **麦克莱伦摆荡（McClellan Osc）** | $\text{EMA}_{19}(\text{NetAdv}) - \text{EMA}_{39}(\text{NetAdv})$ | 极值（`<-100` 超卖、`>+100` 广度推力）与零轴穿越确认短期流动性拐点 |
| **均线占比（% Above 50/200 SMA）** | 成分股中收盘价高于 50 日/200 日均线的比例 | `<20%` 常对应恐慌极值区；`>80%` 后回落提示广度退潮 |
| **新高新低比（NH-NL）** | 创 52 周新高家数与新低家数之差 / 比值 | 净新低持续扩大说明空头扩散，多头仅靠少数抱团股维系 |
| **派发日（Distribution Day）** | 指数当日跌幅 $\ge 0.2\%$ **且**成交量高于前一日（25 个交易日滚动窗口） | 窗口内累计 $\ge 5\text{–}6$ 个派发日，触发大盘降仓警报 |
| **跟进日（Follow-Through Day, FTD）** | 下跌波段尝试反弹第 4 天及以后，指数放量上涨 $\ge 1.25\%\text{–}1.5\%$ | 确认机构资金重新入场，解除熊市空仓防守 |

```python
# 派发日与均线广度占比向量化计算（需剔除停牌与非普通股样本）
dist_day = (idx_ret <= -0.002) & (idx_vol > idx_vol.shift(1))
dist_count_25d = dist_day.rolling(25).sum()

# 成分股站上 50 日均线占比（横截面广度）
pct_above_sma50 = (close_panel > close_panel.rolling(50).mean()).mean(axis=1)
```

---

## 2. 实战用法与参数边界

- **仓位门控而非精确逃顶**：市场广度背离可以持续数周甚至数月，不应作为直接做空指数的触发器，而应作为**多头组合总敞口上限（Exposure Cap）** 与新开仓过滤开关。
- **加密市场等效构造**：由于币圈没有交易所统一发布的 AD Line，可在前 100 大流动性币种（剔除稳定币与包装资产）上按日统计 `上涨币种占比`、`站上 50 日均线币种比例` 与 `BTC vs 山寨币广度差`。
- **强弱切换时的广度推力（Breadth Thrust）**：当 `% Above 50 SMA` 在 10 个交易日内从 `< 20%` 急速跃升至 `> 70%` 时，往往标志着熊市结束与新牛市周期起点，适合作为解除防守仓位的强确认信号。

---

## 3. 失效方式与反面证据

- **成分股集中度结构性变化（Mega-Cap Concentration）**：2023–2024 年美股 AI 周期中，前 7 大科技权重股长期拉升指数而中小盘广度持续低迷，导致传统 AD Line 与 `% Above 200 SMA` 过早发出看空信号，踏空大盘主升浪。
- **派发日规则的量化脆弱性**：`跌幅 >= 0.2%` 与 `25 日滚动窗口` 属于经验阈值，在高频程序化做市与期权到期日（OPEX）主导的现代成交量结构下，单日放量往往源于衍生品对冲而非机构主动派发。
- **新股/退市股与指数样本偏差**：计算全市场 AD Line 若未清洗优先股、封闭式基金或权证，会被利率敏感型品种污染股票广度信号（建议限定为普通股或核心指数成分股）。
- **加密长尾山寨币流动性稀释**：若把数千个低流动性新币全部纳入广度等权统计，新币上线初期的普跌会系统性拉低整体广度读数，掩盖主流币真实强度。
- **社区多因子广度抄底评分脚本审计反例（`aaajiao/RSI--Breadth-Multi-Factor-Indicator`，MIT，Pine v6）**：该类工具将波动率自适应 RSI、市场广度（`MMFI/MMTH`）、涨跌成交量（`USI:UVOL/DVOL/ADD`）、指数回撤阶梯加分（`>5%/10%/20%`）与 `SPY/QQQ/IWM` 三指数共振合成为不对称打分表（`maxBuyScore=8 / maxSellScore=9`）。其工程层面的 `f_secDaily`（用 `close[1] + lookahead_on` 取上一确认日线）、`varip` 告警去重状态机及 Python 单测值得参考；但实读源码可见两处致命量化短板：① 全部权重、分级（A/B/C）与冷却倍率均为经验硬编码，缺乏公开样本外收益与过拟合检验；② 默认推荐开启的日内 `useLiveData` 分支经 `f_secDailyLive` 调用 `request.security(_sym, "D", [close[1], close], ..., barmerge.lookahead_on)`，会在历史日内 K 线上把**当日最终收盘广度回填到盘中每根 K 线**（典型未来函数泄漏），严禁直接以图表历史标记评估胜率。

### 工程构造清单
- 股票池需先按日均成交额（ADV）与普通股类型过滤，剔除停牌与退市僵尸标的；
- 加密广度统计应限定在前 50–100 大流动性现货/永续标的，并按季度动态更新成分池以防幸存者偏差。

---

## 关联卡片

- [CFTC COT 持仓报告、多空拥挤度与逆向极值指标](cot-and-sentiment-positioning.md)
- [趋势过滤资产配置](../02-strategies/multi-asset/trend-filter-asset-allocation.md)
- [回撤与崩盘管理](../05-risk-portfolio/drawdown-circuit-breakers-and-exit.md)
- [加密截面因子](../02-strategies/crypto/crypto-cross-sectional-factors.md)
- [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](technical-indicator-computation-pitfalls.md)
