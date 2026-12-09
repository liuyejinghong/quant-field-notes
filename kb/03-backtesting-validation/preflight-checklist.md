---
id: bt-preflight-checklist
title: "回测上线前检查清单"
domain: 03-backtesting-validation
kind: checklist
markets: [multi-asset]
tags: [backtesting, validation, preflight-checklist]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-10
summary: "把它复制到你的项目里，在相信结果之前诚实地逐项打勾。"
---

# 回测上线前检查清单

把它复制到你的项目里，在相信结果之前诚实地逐项打勾。

### 假设
- [ ] 在运行任何测试**之前**，我就写下了想法及其经济逻辑
- [ ] 我能说出交易对手是谁，以及他们为什么接受亏损
- [ ] 参数是整数/默认值，或者只在训练数据上选择

### 数据
- [ ] 价格已针对拆股和分红复权
- [ ] 选股范围是历史时点的（包含已退市/消亡的资产），或者已注明偏差
- [ ] 基本面/事件数据从**发布**日期起使用
- [ ] 我把原始数据画了出来，检查了错误跳价和缺口
- [ ] 所有资产的时间戳已对齐（时区、收盘时间）

### 模拟
- [ ] 信号只使用过去的数据（滚动/扩展窗口）
- [ ] 交易在信号之后的**下一根**K线执行
- [ ] 每笔交易都支付佣金 + 价差 + 滑点
- [ ] 空头支付融券费；杠杆/永续合约支付资金成本
- [ ] 仓位规模相对日成交量是现实的
- [ ] 只有价格穿过限价时限价单才成交

### 评估
- [ ] 我同时报告了净收益**和**毛收益
- [ ] 我有一段从未碰过的样本外数据，并且只看了一次
- [ ] t 统计量 ≥ 2（如果试过很多变体则 ≥ 3），并且我记录了变体数量
- [ ] 结果在各子时段和相邻参数上都成立（平台，而不是尖峰）
- [ ] 我检查了贝塔/因子暴露，所以「阿尔法」不只是市场暴露
- [ ] 最大回撤和水下时间是我真的能熬过去的
- [ ] 成本翻倍不会让优势消失
- [ ] 策略在随机数据（`--synthetic`）上**不会**看起来很棒

### 模拟交易之前
- [ ] 写好熔断规则（最大回撤、每日最大亏损、什么能证明我错了）
- [ ] 确定了仓位规则（[仓位指南](../05-risk-portfolio/position-sizing.md)）
- [ ] 如果 Claude 能接触券商，已安装护栏（[安全护栏](../08-agent-workflows/agent-trading-safety-guardrails.md)）
