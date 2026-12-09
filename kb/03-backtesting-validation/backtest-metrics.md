---
id: bt-backtest-metrics
title: "真正重要的指标"
domain: 03-backtesting-validation
kind: concept
markets: [multi-asset]
tags: [backtesting, validation, backtest-metrics]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "`code/` 中的脚本会打印这样一张表（数字仅为示例）："
---

# 真正重要的指标

| 指标 | 公式 / 含义 | 须知 | 学习 |
|---|---|---|
| **年化收益（CAGR）** | (期末 / 期初)^(1/年数) − 1 | 忽略了风险。永远不要单独使用 | [复利增长](https://hft.md/formulas/mental-math/compound-growth/) |
| **波动率** | 日收益标准差 × √252 | 默认的风险单位 | [波动率缩放](https://hft.md/formulas/time-series/volatility-scaling/) |
| **夏普比率** | 平均超额收益 / 波动率（年化） | 0.5 不错，1.0 很好，日频策略 > 2 值得怀疑 | [夏普](https://hft.md/formulas/risk/sharpe-ratio/) |
| **索提诺比率** | 类似夏普，但只用下行波动率 | 对偏态策略有用 | [索提诺](https://hft.md/formulas/risk/sortino-ratio/) |
| **t 统计量** | ≈ 夏普 × √年数 | < 2 = 很可能只是运气 | [t 统计量](https://hft.md/formulas/statistics/t-statistic/) |
| **最大回撤** | 从峰值到谷底的最大跌幅 | 问自己：我真的能拿得住吗？ | [最大回撤](https://hft.md/formulas/risk/max-drawdown/) |
| **水下时间** | 低于前高的最长时间 | 在情绪上往往比深度更重要 | — |
| **卡玛比率** | 年化收益 ÷ 最大回撤幅度 | 每单位痛苦的收益 | — |
| **换手率** | 每年权重变化绝对值之和 | 决定成本。10 倍换手 × 10 个基点 = 每年 1% | — |
| **胜率与盈亏比** | 盈利交易占比、平均盈利 / 平均亏损 | 单独看没有意义；合起来看期望 | [盈亏平衡胜率](https://hft.md/formulas/mental-math/breakeven-win-rate/) |
| **贝塔 / 阿尔法** | 对市场回归 | 是能力，还是只是市场暴露？ | [贝塔](https://hft.md/formulas/risk/beta/) · [CAPM](https://hft.md/formulas/risk/capm/) |
| **VaR / 预期损失** | 95/99% 尾部的损失；超出部分的平均损失 | 对厚尾来说 ES 更好 | [VaR](https://hft.md/formulas/risk/value-at-risk/) · [ES](https://hft.md/formulas/risk/expected-shortfall/) |
| **偏度** | 收益的不对称性 | 负偏 = 小赚多次，罕见大亏（卖波动率、套息） | — |

## 如何阅读结果表

`code/` 中的脚本会打印这样一张表（数字仅为示例）：

```
                                 years  CAGR %  Vol %  Sharpe  t-stat  MaxDD %  Hit rate %
strategy (net, full)              20.7    7.96  14.22    0.61    2.77   -37.40        51.0
strategy (net, last 30%)           6.2    9.48  14.23    0.71    1.76   -27.00        53.2
strategy (gross, full)            20.7    8.41  14.22    0.64    2.92   -36.90        51.0
benchmark (full)                  20.7    6.10  18.90    0.40    1.82   -55.20        52.4
```

要问的问题：
1. **净值（net）**是否比**毛收益（gross）**差很多？→ 对成本敏感。
2. **样本外（last 30%）**是否和全样本相似？→ 如果差很多，很可能过拟合。
3. **t 统计量**是否高于 2（最好 3）？→ 否则可能是运气。
4. **回撤**是你在情绪上和财务上都扛得住的吗？
5. 它是否在夏普上（而不只是年化收益）跑赢**基准**？
