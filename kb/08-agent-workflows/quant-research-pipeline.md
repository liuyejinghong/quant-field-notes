---
id: wf-quant-research-pipeline
title: "平台无关的量化策略 7 步研究流水线"
domain: 08-agent-workflows
subdomain: research-process
kind: checklist
markets: [multi-asset, crypto-perp, equities, futures]
tags: [workflow, pipeline, spec, backtest, walk-forward, paper-trading, graduation]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-12
summary: "从松散交易想法到小资金实盘的 7 步闭环流程：假设规格化 → 文献转规则 → 诚实回测 → 滚动前推 → 独立挑刺评审 → 模拟盘带护栏验证 → 实盘复盘日志。"
---

# 平台无关的量化策略 7 步研究流水线

> **核心判断**：决定策略能不能活过实盘的，不是想法有多惊艳，而是每一步都有书面契约、可证伪门槛和独立复核，绝不跳过模拟盘或靠感觉上线。

---

## 7 步标准闭环

```mermaid
flowchart LR
    A[1 · 想法→书面规格] --> C[3 · 诚实回测]
    B[2 · 论文/帖子→规则] --> C
    C --> D[4 · 滚动前推与稳健性]
    D --> E[5 · 独立挑刺评审]
    E -->|修补| C
    E -->|通过| F[6 · 模拟盘 + 护栏]
    F --> G[7 · 复盘与交易日志]
    G -->|达毕业门槛| H[小资金实盘]
```

### 第 0 步：选题含金量分级（立项前排雷标尺）

写规格书之前，先用“是否存在真实定价无效率或微结构摩擦”给研究方向分档，避免把几周算力耗在教科书玩具上：

| 含金量档位 | 典型方向 | 核心判据 |
| :--- | :--- | :--- |
| **高价值区（优先投入）** | **信息扩散 / 跨资产动量溢出**（供应链、共享分析师、期权→现货、股→债）、**结构化微结构错价**（预测市场跨所/FLB、收盘集合竞价失衡、零费率做市队列博弈）、**低拥挤事件摩擦**（10-K 文本变动 *Lazy Prices*、解锁/分拆强制抛售） | 存在清晰的**制度摩擦、注意力分割或非知情强制资金流**，且能写出谁在对手盘稳定亏钱 |
| **工程基建区（按需复用，不当策略）** | 行情采集与清洗管道（Crypto/Equities Data Pipeline）、回测封装器、看板工具 | 解决工程可靠性，本身不产生 Alpha；应优先复用开源轮子，绝不把造管道当成策略研发 |
| **低含金量陷阱（切忌当实战主线）** | **直接用 LSTM/Transformer 预测次日收盘价**（易退化为 $\hat{P}_t \approx P_{t-1}$ 的伪高 $R^2$ 复读机）、**纯无摩擦 BSM / 蒙特卡洛期权教科书脚本**、无样本外检验的网红多指标堆叠打分 | 缺失真实市场摩擦、无套利曲面校准与对手盘经济学，纸面指标极好看但实盘零边际 |

### 第 1 步：想法 → 一页纸书面规格（Spec First）
在写任何回测代码前，先落盘写清 9 项：交易标的池、信号精确数学公式、入场与出场规则、仓位与杠杆算法、调仓频率、交易成本假设（含滑点与资金费）、对照基准、**以及什么结果会直接否决这个想法**（Pre-Registered Kill Gate）。

### 第 2 步：论文 / 社区帖子 → 可复现规则
提取原文献的精确规则、数据范围与样本区间，**逐条标出复现时必须补做的隐含假设**（例如调仓时间点、退市处理、借券/资金费），先排查数据挖掘嫌疑，再列样本外复现计划。

### 第 3 步：诚实回测（Honest Backtest）
- 信号严格仅用当期可得信息，下一根 K 线成交（`lag >= 1`）；
- 先在纯随机噪声/合成数据上跑通（好策略在随机噪声上绝不应表现出色，若出色立刻查未来函数）；
- 同时输出毛收益与净收益、全样本与留出样本、$t$ 统计量、最大回撤、换手率与 2× 成本压测。

### 第 4 步：滚动前推与多维稳健性（Walk-Forward & Robustness）
只用历史窗口选参数、严格应用到下一段未见窗口并拼接样本外曲线；同步做参数邻域高原检验、分年度切片、离群剔除与未触碰跨标的盲测。

### 第 5 步：独立挑刺评审（Skeptic Review）
切换**全新干净上下文**（或由独立审查者）扮演挑剔的量化基金经理，按 [独立挑刺审查清单](hostile-quant-review-checklist.md) 逐项审计，输出明确裁定：`PASS` / `FIX` / `REJECT`。写代码的同一上下文严禁自我审批。

### 第 6 步：带护栏的模拟盘（Paper Trading）
接入真实行情但只走模拟账户，强制具备：幂等下单、日内最大亏损熔断开关、每笔下单与成交的只追加日志、以及每日收盘对账报告。先阅读 [AI 交易安全护栏原则](agent-trading-safety-guardrails.md)。

### 第 7 步：交易日志与实盘对账（Review & Journal）
每日/每周对比“计划入场 vs 实际成交”，量化滑点（bps）、规则遵守率、漏单原因与最昂贵的错误类型，持续回灌到知识库。

---

## 模拟盘准出参考门禁与失效边界（工程操作纪律，非统计毕业定理）

> 上线前需结合策略频率、持仓相关性与目标置信度事前写死准出契约；以下为低频/中频起步阶段常见的**工程底线参考**（不可误当统计显著性证明）：
> 1. **运维与执行稳定性底线**：至少跑满一个完整实盘运维周期（例如数周至两个月或数十笔闭环单，具体取决于策略频率与样本独立性），且最近 2 周零规则违背、零未解释状态异常；
> 2. **执行摩擦对齐**：模拟/影子盘实测平均滑点与成交率不劣于回测成本假设（若明显偏离，优先用 [交易亏损病因体检](../03-backtesting-validation/trade-loss-forensics.md) 查执行落差）；
> 3. **尾部资金隔离**：初始小资金仓位足够小，确保触发日内熔断时的最坏亏损严格控制在可承受净资产上限内（如 1%–2% 工程红线）。
>
> **失效边界**：
> - **小样本伪毕业**：30 笔交易或 2 个月在统计上远不足以验证夏普（夏普抽样标准误与 $1/\sqrt{T}$ 成反比），只能验证**工程通路与执行摩擦**，不可替代 [6 层反过拟合审计](../03-backtesting-validation/overfitting-six-layer-audit.md)；
> - **同一上下文自审**：跳过独立上下文第 5 步会让确认偏差穿透全流程。

---

## 关联卡片

- [独立挑刺审查清单](hostile-quant-review-checklist.md)
- [AI 交易安全护栏原则](agent-trading-safety-guardrails.md)
- [回测发车前检查清单](../03-backtesting-validation/preflight-checklist.md)
- [6 层反过拟合统计审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [RAG 与 LLM 在量化投研中的合规使用边界与反模式](rag-and-llm-in-quant-research.md)
- [信息扩散与动量溢出：供应链、复杂集团、地理与共享分析师传导](../02-strategies/equities/information-diffusion-and-lead-lag-spillovers.md)
