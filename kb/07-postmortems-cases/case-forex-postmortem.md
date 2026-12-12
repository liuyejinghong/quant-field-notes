---
id: case-forex-postmortem
title: "案例拆解：djctwo/forex-postmortem（7 个月外汇 ECN 模拟盘系统尸检）"
domain: 07-postmortems-cases
subdomain: postmortem
kind: case-study
markets: [fx]
tags: [postmortem, pre-registered-gate, entry-edge, counterfactual, analytics, forex]
evidence: empirical
sources:
  - "djctwo/forex-postmortem — Anatomy of a Failed Trading System (https://github.com/djctwo/forex-postmortem)"
updated: 2026-12-12
summary: "公开 7 个月外汇 ECN 模拟盘亏损账本尸检：事前写死量化退出门禁，并用“同入场 + 事后上帝视角最优出场”反事实上限，证伪该样本下达成目标期望的可行性并果断关停。"
---

# 案例拆解：djctwo/forex-postmortem（7 个月外汇 ECN 模拟盘系统尸检）

> **核心判断**：绝大多数亏损交易项目之所以无止境空转，是因为从未在数据到来之前写死“什么结果算失败”。本案例最有价值的遗产不是策略本身，而是**事前锁定退出门禁 + 反事实上限检验**两把手术刀。

---

## 1. 案例事实速览

- **周期与系统**：约 7 个月运行 5 个 M15 流动性扫荡（liquidity-sweep）外汇自动化策略（ECN 真实行情模拟盘），配套 13 模块分析引擎与 24/7 自动监控流水线。
- **真实结果**：`$5,000 → $3,807.61`，**0 个盈利月**，最终验证期单笔期望 `-$23.18`（胜率 `32%` vs 盈亏平衡所需 `58.7%`）。
- **事前锁定门禁（Pre-Registered Gate）**：固定出场规则下，100 笔以上交易期望必须 `≥ +$5.00/笔`。
- **结局**：数据未过门禁，项目按原定契约直接关停，不继续编故事调参。

---

## 2. 最值得吸收的 3 条方法论

### 2.1 用“事后上帝视角最优出场”测入场边际上限
很多交易者亏损后会陷入无限优化止盈/止损的循环。作者做了一个极其锋利的反事实测试：
- 保持原有全部入场点不变，假设你能用**事后上帝视角（hindsight-optimal）** 在每笔交易的最佳点位出场；
- 结果即使在这种现实中不可能达到的理想上限下，单笔期望也只有 `+$0.65`（仅为门禁 `+$5.00` 的 13%）。
- **结论**：即便在不可实现的后验最优出场下仍远低于 `+$5.00` 门禁，直接证伪了该套入场信号在当前样本与成本下达到目标期望的可行性（注意：该上限仅否决“靠调止盈止损跨过门禁”，本身并不等价于证明零摩擦毛期望严格非正），从而果断关停，省去数月无效参数优化。

### 2.2 版本化修订纪律（Revision Discipline）
禁止在服务器上随手改参数。每次策略修改必须走闭环记录：
1. 读取累计修订日志与最新分析快照；
2. 给出带明确参数值和预期影响的改动假设；
3. **在上线前写明验收失败的撤回标准**，上线后严格对照数据复核。

### 2.3 先排静默配置与实现 Bug，再归因市场
项目早期曾出现周期配置与代码行为不一致导致“Bug 伪装成策略表现”的阶段。核心教训：**逐项核查每个配置字段是否真实生效**，避免把实现缺陷误判为市场规律。

---

## 关联卡片

- [改策略前的交易亏损病因体检框架](../03-backtesting-validation/trade-loss-forensics.md)
- [案例拆解：raphaelbgr/falsification-log](case-falsification-log.md)
- [案例拆解：clee12111/polymarket-autopsy](case-polymarket-autopsy.md)
- [平台无关量化研究流水线](../08-agent-workflows/quant-research-pipeline.md)
