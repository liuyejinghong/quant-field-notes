---
id: case-polymarket-autopsy
title: "案例拆解：clee12111/polymarket-autopsy（135 倍模拟盘幻觉与测量 Bug 尸检）"
domain: 07-postmortems-cases
subdomain: postmortem
kind: case-study
markets: [prediction-markets, crypto-spot]
tags: [postmortem, measurement-bug, paper-trading, polymarket, anti-predictive, agent-workflow]
evidence: empirical
sources:
  - "clee12111/polymarket-autopsy — A 45-Day Autopsy of a Systematic Polymarket Trading Bot (https://github.com/clee12111/polymarket-autopsy)"
updated: 2026-12-10
summary: "45 天预测市场量化机器人尸检：三类测量 Bug 将模拟盘收益虚增 135 倍，且模拟盘期望与实盘期望呈显著负相关（ρ = -0.43）——“高收益第一秒必疑 Bug”。"
---

# 案例拆解：clee12111/polymarket-autopsy（135 倍模拟盘幻觉与测量 Bug 尸检）

> **核心判断**：当一个回测或模拟盘结果好得惊人时，第一反应不是庆祝，而是默认存在测量或状态 Bug。被污染的模拟盘不仅“偏乐观”，甚至可能与实盘表现**完全负相关**——模拟盘排名最高的机器人，实盘亏得最惨。

---

## 1. 震撼数据对照

- **投入规模**：250+ 小时、分类 2,409 个钱包、部署 180 个模拟盘机器人、模拟 417,008 笔交易。
- **纸面幻觉 vs 真实清洗**：模拟盘账面总盈利 `+$157,115`，但排查出三类测量 Bug 后，干净模拟盘盈利仅剩 `+$1,162`——**虚增高达 ~135 倍（99% 是幻觉）**。
- **小资金实盘检验**：投入 `$300` 真金、跑完 105 笔实盘成交，净亏 `-$96`。
- **反预测现象（Anti-Prediction）**：在 6 套上线架构中，模拟盘期望收益（Paper EV）与实盘期望收益（Live EV）的 Spearman 秩相关系数为 **`ρ = -0.43`**。原因在于：那些最擅长利用模拟盘测量缺陷（如前瞻/幻影成交/事件前向填充错位）的架构，在模拟盘得分最高，到了真金白银的盘口上反而最脆弱。

---

## 2. 留存下来的高价值工程原则

策略虽然以小亏收尾，但沉淀了四条跨市场通用的铁律：
1. **高收益第一秒必疑 Bug**：尤其要重点排查代理盈亏（proxy PnL）计算、前向填充（`ffill`）造成的时间错位、仓位数量（`qty`）累计误算、以及“零成本截断止损”制造的免费期权假象。
2. **模拟盘必须与实盘共用同一套结算与成交口径**：一旦模拟盘用简化假设替代真实订单簿成交，排名选优就会反向筛选出“最会钻模拟盘漏洞”的策略。
3. **小资金尽早真金验证**：`$300` 真金 105 笔成交快速戳破了 41 万笔模拟交易的假象，远比继续在脏模拟环境里迭代数月划算。
4. **分层模型成本与角色分离**：在 AI 辅助研究流水线中，按任务复杂度做模型分层（轻量模型初筛 → 强模型复核），并强制分离 **Planner / Critic / Executor** 角色，绝不让写代码的同一上下文自我审批。

---

## 关联卡片

- [预测市场量化基础](../04-execution-microstructure/prediction-markets.md)
- [预测市场定价偏差](../02-strategies/market-microstructure/prediction-market-mispricing.md)
- [回测引擎真实度 6 大失真陷阱](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [独立挑刺审查清单](../08-agent-workflows/hostile-quant-review-checklist.md)
