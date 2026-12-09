---
id: exec-prediction-markets
title: "预测市场"
domain: 04-execution-microstructure
subdomain: onchain
kind: concept
markets: [crypto-spot, crypto-perp, defi]
tags: [onchain, microstructure, prediction-markets]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "我的概率估计是否比市场**校准得更好**，并且差距超过手续费 + 价差？"
---

# 预测市场

一份「事件发生就支付 1 美元」的合约，价格在 0 到 1 美元之间。它的价格就是群体隐含的概率。Polymarket（基于加密）和 Kalshi（受美国监管）是最大的两个平台。

## 唯一重要的问题

> 我的概率估计是否比市场**校准得更好**，并且差距超过手续费 + 价差？

当你认为概率为 p、以价格 q 买入一份 1 美元合约时，每份的期望值：**EV = p − q**（未计手续费）。

## 一套有纪律的流程

1. 在看价格**之前先写下你的概率**（避免锚定）。
2. 从**基准率**出发（这类事件通常多久发生一次？），再用证据更新。这就是[贝叶斯](../01-foundations/probability.md)。
3. 只有当 |p − q| 超过成本加安全边际时才交易。
4. 用**分数凯利**确定仓位：买入「是」时，二元合约的 f\* = (p − q) / (1 − q)。使用其中的四分之一到一半。见[凯利](../05-risk-portfolio/kelly-criterion.md)。
5. **跟踪校准度**：在你判断为 70% 的所有事件中，是否大约 70% 发生了？没有这个，你就不知道自己是否有能力。
6. 阅读**结算规则**；很多亏损源于误解了什么才算数。

## 已知规律

- **热门–冷门偏差：**在博彩式市场中，冷门往往被高估。
- 薄弱市场在新闻发布后**更新缓慢**。
- 同一事件的**跨平台价差**（如果结算规则完全一致，就是纯套利）。

## Claude Code 工具（quants.md）

Polymarket 工具 · Kalshi 工具 · kalshi-ai-trading-bot（先衡量优势是否真实）· prediction-market-mcp（多个平台的赔率）· DepthFeed MCP（订单簿深度）

策略页面：[预测市场错误定价](../02-strategies/market-microstructure/prediction-market-mispricing.md)

> [!CAUTION]
> 请确认预测市场在你所在地区是合法的。永远不要利用你无权使用的信息进行交易。
