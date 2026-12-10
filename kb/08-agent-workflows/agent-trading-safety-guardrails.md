---
id: wf-agent-trading-safety-guardrails
title: "AI 交易系统的平台无关安全护栏原则"
domain: 08-agent-workflows
subdomain: safety
kind: checklist
markets: [multi-asset, crypto-perp, crypto-spot, equities]
tags: [guardrails, safety, risk, kill-switch, api-security, paper-trading, audit-log]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
  - "AI4Finance-Foundation/FinRL-Trading (Apache-2.0; `src/trading/alpaca_manager.py`、`src/trading/trade_executor.py` 源码审计，仅作反面案例)"
updated: 2026-12-10
summary: "把 AI Agent 接入任何行情或交易接口之前必须先建好的 7 条硬护栏：只读先行、默认模拟盘、硬限制写进确定性代码而非提示词、子账户隔离与只追加审计日志。"
---

# AI 交易系统的平台无关安全护栏原则

> **核心判断**：把权限交给 AI Agent 之前，永远假设提示词可能被误解或忽略。凡是涉及真实资金的边界——单笔限额、日内熔断、实盘开关、密钥防泄露——**必须由确定性代码在工具/网关层硬拦截，绝不能只靠 Prompt 口头约束**。

---

## 7 条不可妥协的安全原则

1. **只读先行（Read-Only First）**：研究阶段只给行情、账本查询、只读分析工具；在策略未通过完整离线与模拟盘验收前，不挂载任何可下单工具。
2. **默认模拟盘（Paper by Default）**：实盘下单必须同时满足“显式环境变量开关 + 人工明确范围授权”双条件，默认状态永远 fail-closed 拒绝真实下单。
3. **硬限制写进代码，不写进提示词**：
   - 单笔名义金额上限（Max Order Notional）；
   - 日内累计亏损熔断（Daily Loss Kill Switch）；
   - 交易时段/白名单标的检查；
   - 未知回执（timeout / 5xx）严禁换 ID 盲目重试，必须先查交易所原订单状态再按实时事实恢复。
   - **开源反面案例**（`FinRL-Trading`，现名 FinRL-X）：`alpaca_manager.py::execute_portfolio_rebalance` 在最新价与持仓均价都取不到时回退占位价 `price = 100.0`，再按 `shares = value / price` 下市价单——占位价直接决定股数，500 美元的标的会被买成 5 倍目标额；同时主 rebalance 路径直接调用该函数，只有 `execute_strategy` 路径经过 `_apply_risk_checks`，README 宣称的 pre-trade 风控在主路径被绕过，且低于 100 美元的买单被静默丢弃。教训：护栏必须在订单网关层拦截“非法 / 占位价格”与“未过风控的下单调用”，而不是靠调用方自觉。
4. **每次外部写操作先确认**：在系统未经过长期稳定验证前，任何发单、改单、撤单、改权限或发版操作必须有明确授权边界。
5. **全量只追加审计日志（Append-Only Audit Log）**：记录每一笔发出的订单意图、参数、交易所原始回执与异常堆栈，不可篡改、不可静默吞错。
6. **零密钥入代码或对话**：API Key/Secret 严格从环境变量或受控密钥管理读取，并在提交门禁中运行静态密钥扫描。
7. **子账户与最小权限隔离**：实盘必须使用独立子账户、小额初始资金，API Key **严禁开启提现权限**并绑定出口 IP 白名单。

---

## 工具风险分级标签规范

在为 Agent 配置任何外部交易插件、MCP 或脚本时，先按资金风险贴清三级标签：
- **🟢 Read-Only（只读）**：仅获取行情、财报、链上数据或只读持仓快照。
- **🟡 Paper-First（仅模拟）**：支持模拟盘发单与组合仿真，无法触达真实资金。
- **🔴 Can Trade Live（可实盘）**：具备真实下单/改仓能力——挂载前必须先通过上述全部 7 条硬护栏测试。

---

## 关联卡片

- [平台无关的量化策略 7 步研究流水线](quant-research-pipeline.md)
- [AI Agent 加密量化技术栈与确定性边界](../06-research-systems/ai-agent-quant-boundaries.md)
- [回撤与崩盘数学](../05-risk-portfolio/drawdown-circuit-breakers-and-exit.md)
