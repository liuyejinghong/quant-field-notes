---
id: sys-ai-agent-quant-boundaries
title: "AI Agent 加密量化技术栈与确定性边界"
domain: 06-research-systems
subdomain: architecture
kind: architecture
markets: [crypto-perp, crypto-spot, multi-asset, equities]
tags: [ai-agent, deterministic-core, architecture, guardrails, monitoring, crypto, broker-gateway, order-remark]
evidence: practitioner
sources:
  - "Practitioner architecture guide for AI-assisted crypto quant systems"
  - "vnpy/vnpy_xt (MIT, v1.4.7) — vnpy_xt/xt_gateway.py 源码审计（回报过滤、市价回报丢弃、撤单映射与 T+1 可卖量）"
updated: 2026-12-11
summary: "AI Agent 应该作为研究、诊断、监控与复盘的辅助侧车，而真正触碰资金的下单、风控与状态机必须由 100% 确定性代码作为主控制面。"
---

# AI Agent 加密量化技术栈与确定性边界

> **核心判断**：一句话架构原则——**AI 做辅助侧车（Sidecar），确定性代码（Deterministic Code）做主控制面**。让 AI 帮你大幅提速研究、代码审查与异常诊断，但绝不让非确定性 LLM 直接掌控实盘下单权。

---

## 1. 职责切分：AI 该做什么 vs 确定性代码该做什么

| 能力域 | 归属 | 原因 |
| :--- | :---: | :--- |
| 论文/帖子拆解、假设生成、回测脚本编写与消融归因 | **AI Agent** | 信息整合与代码迭代杠杆极高，容错成本低。 |
| 独立挑刺审查、实盘亏损尸检、日志异常总结与日报 | **AI Agent** | 只读消费结构化数据，辅助人类快速定位根因。 |
| 信号计算、下单状态机、保护止损、仓位限额与熔断 | **确定性代码** | 必须 100% 可复现、可单测、毫秒级响应、无幻觉风险。 |
| 实盘发版、参数切换、资金划转与异常恢复决策 | **人工授权 + 确定性事务** | 涉及真金白银与不可逆外部副作用，必须显式范围授权。 |

---

## 2. 个人 / 小团队“最少后悔”准生产栈

- **研究与探索**：Python + DuckDB + Parquet + 向量化扫描（如 vectorbt）+ 离线统计审计；
- **执行与模拟盘**：确定性交易引擎 / Freqtrade（或自研轻量严格状态机）+ 官方交易所 SDK / CCXT；
- **观测与审计**：结构化只追加成交/订单日志 + 轻量指标告警 + 每日对账；
- **部署**：单机 VPS + Docker Compose（克制过早引入微服务、Kafka、K8s）；
- **AI 接入层**：仅挂载只读数据/报告查询工具与离线研究脚本，严格遵守 [AI 交易系统的平台无关安全护栏原则](../08-agent-workflows/agent-trading-safety-guardrails.md)。

---

## 3. 编码代理 × 券商终端：先读网关的过滤规则

让编码代理把策略接到券商终端（如 miniQMT 的开源网关 `vnpy_xt`）之前，先让它复述网关会丢掉什么：

- **没有 `order_remark` 的委托与成交回报被直接过滤**：代理生成的下单代码若漏传备注字段，单子会成交，策略状态机却永远不知道。
- **市价单回报被静默丢弃**：网关的订单类型映射只有限价一项，市价单的回报状态码不在映射内，代理会在“没有回报”的循环里重复下单。
- **撤单依赖内存里的活动委托映射**：映射丢失时撤单必然失败，保护性撤单不能只靠代理进程的内存。
- **可卖量由柜台字段决定**：当日买入不计入 `can_use_volume`，代理写出的“买入后立即止损”在 T+1 下不可能执行。

规则是：网关的过滤与丢弃行为属于确定性主控制面，必须由经过测试的适配层处理；代理只能生成“意图”，不能绕过适配层直接拼下单调用。逐条审计见[QMT / miniQMT 券商终端卡](qmt-xtquant-broker-terminal-quant-platform.md)，事前拦截清单见[交易前纪律门禁与仓位检查表](../08-agent-workflows/pre-trade-discipline-gate.md)。

---

## 关联卡片

- [加密量化系统五层架构总图](crypto-quant-five-layer-architecture.md)
- [量化系统 10 维度技术选型指南](quant-tech-stack-selection.md)
- [AI 交易系统的平台无关安全护栏原则](../08-agent-workflows/agent-trading-safety-guardrails.md)
- [开源量化生态项目横向评析](open-source-quant-projects-landscape.md)
- [AI Agent 量化知识库渐进式披露架构](../08-agent-workflows/agent-knowledge-base-progressive-disclosure.md)
- [QMT / miniQMT（xtquant）券商终端量化平台：双模块架构、T+1 可卖量与网关过滤陷阱](qmt-xtquant-broker-terminal-quant-platform.md)
- [A 股程序化交易报告制度与高频交易认定](../04-execution-microstructure/china-program-trading-reporting-and-hft-rules.md)
