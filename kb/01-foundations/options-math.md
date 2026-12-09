---
id: found-options-math
title: "交易者的期权数学"
domain: 01-foundations
kind: concept
markets: [multi-asset]
tags: [foundations, math, options-math]
evidence: peer-reviewed
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "期权让你交易波动率，而不只是方向。你只需要几个关键概念，不需要完整的随机微积分。"
---

# 交易者的期权数学

期权让你交易波动率，而不只是方向。你只需要几个关键概念，不需要完整的随机微积分。

---

## 收益结构

- **看涨期权：**以行权价 K 买入的权利 → 收益 max(S − K, 0)
- **看跌期权：**以 K 卖出的权利 → 收益 max(K − S, 0)
- 买方亏损有限（权利金）；卖方收益有限，潜在亏损可能很大。

## 看涨–看跌平价

C − P = S − K·e^(−rT)（欧式期权，无分红）。如果它被打破，就存在套利。这也意味着看涨期权等于看跌期权加股票再减去一份债券。

## 一段话讲清 Black–Scholes

假设股票服从波动率恒定的几何布朗运动。那么可以通过连续交易股票来完美对冲期权，所以期权价格不依赖于预期收益，只依赖于 S、K、T、r 和 σ。唯一无法直接观察的输入是 **σ**。

## 隐含波动率

把市场价格代入 Black–Scholes 反解出 σ：这就是隐含波动率（IV），即市场对未来波动率的预测加上风险溢价。比较 IV 与实际波动率，就是[波动率风险溢价](../02-strategies/options-volatility/volatility-risk-premium.md)的基础。

## 希腊字母

| 希腊字母 | 敏感于 | 交易者的含义 |
|---|---|---|
| [Delta](https://hft.md/formulas/options/delta/) | 标的价格 | 等效持股数；对冲比率 |
| [Gamma](https://hft.md/formulas/options/gamma/) | Delta 的变化 | 你的对冲失效得有多快；多头 gamma 喜欢大波动 |
| [Vega](https://hft.md/formulas/options/vega/) | 隐含波动率 | 你对波动率的押注 |
| [Theta](https://hft.md/formulas/options/theta/) | 时间流逝 | 期权买方每天付给卖方的「租金」 |
| [Rho](https://hft.md/formulas/options/rho/) | 利率 | 对短期期权通常影响很小 |

**Gamma 与 Theta** 是核心权衡：做多期权 = 多头 gamma、支付 theta；做空期权 = 收取 theta、空头 gamma。[Gamma 剥头皮](https://hft.md/formulas/options/gamma-scalping/)展示了 delta 对冲如何把实际波动率转化为盈亏。

## 期权相关的 Claude 工具

- quants.md 上的 trading_skills：让 Claude 担任期权顾问（期权链、价差组合、希腊字母、风险）
- Alpha Vantage MCP：使用免费密钥获取带希腊字母的期权数据

---

返回 🧮 基础知识 · 前往 📈 策略
