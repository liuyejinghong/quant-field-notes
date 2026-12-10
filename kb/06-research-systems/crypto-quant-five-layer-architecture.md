---
id: sys-crypto-quant-five-layer-architecture
title: "加密量化系统五层架构总图"
domain: 06-research-systems
subdomain: architecture
kind: architecture
markets: [crypto-spot, crypto-perp]
tags: [architecture, crypto, five-layer, research, portfolio, execution, operations]
evidence: practitioner
sources:
  - "Practitioner system architecture synthesis for CEX crypto quant research & operations"
updated: 2026-12-10
summary: "从数据准备、研究验证、研究自动化、组合与风险、执行与运营五层划分加密量化系统边界，避免把研究探索、回测验证和实盘资金控制揉成一团。"
---

# 加密量化系统五层架构总图

> **核心判断**：一套能长期演进的加密量化系统，必须在架构上把“**发现和验证 Alpha**”与“**确定性管钱执行**”彻底解耦。任何把研究脚本、组合风控和实盘发单写在一起的单体架构，都会在二次迭代时陷入难以归因的泥潭。

---

## 五层职责与边界

| 层级 | 核心职责 | 关键产物 | 严禁越界 |
| :---: | :--- | :--- | :--- |
| **L1 数据与特征层** | 原始行情、8h 资金费、持仓量、交易对元数据清洗对齐，Point-in-time Parquet 落盘 | 干净时序数据集 + 因子特征表 | 不含任何未来函数或临时手工修补 |
| **L2 研究与验证层** | 因子 IC/Rank IC 诊断、策略回测、滚动前推、6 层反过拟合与跨币种零重调审计 | 标准化实验报告 + 证伪封箱记录 | 不直接碰实盘 API 密钥 |
| **L3 研究自动化层（可选）** | AI Agent 辅助提假设、写实验、汇总消融与排查归因（如 RD-Agent 范式） | 候选假设、对比报告与缺陷线索 | **绝不直接绕过人工与门禁改线上参数** |
| **L4 组合与风险层** | 多策略权重分配、波动率目标动态杠杆、相关性/尾部回撤约束与资金容量控制 | 目标仓位与风控预算 | 不依赖单一策略局部视角决定账户总风险 |
| **L5 执行与运营层** | 确定性下单引擎、Maker-First 拆单、保护止损、交易所实态对账、告警与灰度发版 | 订单状态机与只追加审计日志 | 不由非确定性 LLM 直接决定下单动作 |

---

## 演进顺序建议

1. **先打通 L1 + L2 + L5 最小闭环**：保证数据干净、回测诚实、实盘确定性可控；
2. **再补强 L4 组合与风控层**：用波动率目标与低相关多策略压降尾部回撤、扩大容量；
3. **最后引入 L3 研究自动化层**：只有在 L2 验证门禁已经机械化（如 `overfit-guard` / `trade-autopsy`）之后，AI 自动研究才不会沦为“高速制造过拟合噪声的工厂”。

---

## 关联卡片

- [程序化交易栈 vs 真正的量化研究栈](quant-research-stack-overview.md)
- [量化系统 10 维度技术选型指南](quant-tech-stack-selection.md)
- [AI Agent 加密量化技术栈与确定性边界](ai-agent-quant-boundaries.md)
- [RD-Agent 与量化研究自动化层定位](rd-agent-and-research-automation.md)
- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
- [实盘 OMS 对账与恢复：未知回执分类、启动与周期对账、保护单绑定与硬重启损失矩阵](live-oms-reconciliation-and-recovery.md)
