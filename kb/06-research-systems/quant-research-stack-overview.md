---
id: sys-quant-research-stack-overview
title: "程序化交易栈 vs 真正的量化研究栈"
domain: 06-research-systems
subdomain: architecture
kind: architecture
markets: [multi-asset, crypto-perp, equities]
tags: [architecture, research-stack, factor, portfolio, backtesting, workflow]
evidence: practitioner
sources:
  - "Synthesis of Qlib, Alphalens, QuantConnect LEAN, and PyPortfolioOpt architectural patterns"
updated: 2026-12-10
summary: "接行情、写规则、跑回测、连交易所只是程序化交易栈；真正的量化研究栈必须一等公民地支持特征工程、因子评分诊断、横截面排序、组合优化与实验管理。"
---

# 程序化交易栈 vs 真正的量化研究栈

> **核心判断**：**程序化交易栈**解决的是“怎么把规则自动跑起来”，而**量化研究栈**解决的是“这个信号到底有没有稳定可迁移的预测结构”。把两者混为一谈，是绝大多数个人/小团队量化项目长期在调参里打转的根因。

---

## 1. 两类系统栈的核心分野

| 维度 | 程序化交易栈（Execution Stack） | 量化研究栈（Quant Research Stack） |
| :--- | :--- | :--- |
| **核心问题** | 怎么接行情、发订单、管仓位、做风控？ | 怎么发现、检验、组合有预测力的信号？ |
| **典型模块** | Feed Adapter、事件驱动回测、OMS/EMS、滑点/费用模型、监控对账 | DataHandler、特征/因子工厂、IC/Rank IC 诊断、横截面排序、组合优化、滚动实验管理 |
| **代表范式** | 各类交易机器人、纯事件回测框架 | Qlib、Alphalens、Quantopian Pipeline、LEAN 的 Alpha/Portfolio/Risk/Execution 四层分离 |
| **主要盲区** | 容易把偶然过拟合的规则直接推上实盘 | 若无诚实执行层验证，高 IC 因子在真实摩擦下可能无法变现 |

---

## 2. 完整量化研究系统的核心分层

1. **数据与特征准备层**：Point-in-time 清洗、复权与缺失值处理、严格零前视标签构造、横截面标准化（rank / z-score）。数据对齐一旦出错，下游全部研究作废。
2. **因子挖掘与 Alpha 生成层**：从价格、波动、流动性、衍生品结构或基本面中提炼候选特征，统一输出可比较的预测分值。
3. **因子诊断与验证层**：用 IC / Rank IC、分层单调性（quantile spread）、换手率、衰减曲线与多重检验（DSR/PBO/SPA）淘汰伪因子。
4. **组合构建与风险控制层**：将预期收益与风险模型（协方差、波动率目标、相关性、敞口上限）转化为受约束的目标权重，而不是孤立看单策略。
5. **诚实执行与实盘闭环层**：将目标权重交给确定性执行引擎，记录实盘与回测的执行缺口（Implementation Shortfall）并回灌研究。

---

## 关联卡片

- [加密量化系统五层架构总图](crypto-quant-five-layer-architecture.md)
- [量化系统 10 维度技术选型指南](quant-tech-stack-selection.md)
- [面向 CEX 中低频研究的加密因子层](crypto-factor-layer.md)
- [Qlib 方法论深度评析与加密市场迁移](qlib-methodology-and-crypto-migration.md)
- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
