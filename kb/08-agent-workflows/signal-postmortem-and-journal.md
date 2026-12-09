---
id: wf-signal-postmortem-and-journal
title: "实盘信号复盘与交易日志归因模板"
domain: 08-agent-workflows
subdomain: review
kind: checklist
markets: [multi-asset, equities, crypto-perp, fx]
tags: [postmortem, trading-journal, attribution, implementation-shortfall, review, checklist]
evidence: practitioner
sources:
  - "tradermonty/claude-trading-skills (MIT): trading journal & post-trade review workflow"
  - "djctwo/forex-postmortem & Kissell, R. (2013): Implementation Shortfall & Post-Trade Attribution"
updated: 2026-12-10
summary: "每次实盘亏损或周度复盘必须把总盈亏拆解为信号方向 Alpha、执行滑点与手续费损耗、意外延迟与违规操作四部分，严禁用事后看图说话替代定量归因。"
---

# 实盘信号复盘与交易日志归因模板

> **核心判断**：只记录“赚了还是亏了多少钱”的交易日志毫无进化价值。复盘的唯一目的是**把每一笔损益精确归因到“模型信号、执行摩擦、仓位缩放、或人为/系统故障”四个桶里**，否则你永远不知道该改策略还是该修执行。

---

## 1. 标准交易日志必填字段（不可缺失）

每笔实盘开平仓在日志中必须结构化落盘以下 4 组字段：
1. **决策快照（At Decision Time）**：信号时间戳、模型/策略版本号、参数集 ID、信号置信度/得分、触发时基准价（Arrival Price）、预期止损与目标价。
2. **风险定标（Sizing Context）**：当时账户净值、标的实现波动率、目标风险预算、最终下单名义金额。
3. **执行回执（Execution Facts）**：实际成交均价、订单类型（Maker/Taker）、成交耗时、手续费、资金费率（Funding）、实际滑点（相对 Arrival Price 的基点差）。
4. **过程极值（Excursion Metrics）**：持仓期间最大不利偏移（MAE，Maximum Adverse Excursion）与最大有利偏移（MFE，Maximum Favorable Excursion）。

| 归因维度 | 核心诊断问题 | 典型改善方向 |
|---|---|---|
| 信号方向 Alpha | 排除执行与止损噪音后，入场是否真有正期望？ | 优化特征、过滤低胜率市场体制或直接淘汰信号 |
| 执行摩擦损耗 | 实际成交相对 Arrival Price 滑点是否吞噬边际？ | 改用 Maker 挂单、拆单或剔除浅流动性标的 |
| 止盈止损效率 | MFE 很高但最终打损，还是从未浮盈直接止损？ | 调整波动率自适应止损宽窄或退出节奏 |
| 纪律合规性 | 是否存在人工干预、超配仓位或跳过门禁？ | 将人工易错环节固化进确定性网关硬限制 |

---

## 2. 复盘归因四象限检查清单

复盘单笔大亏或连续亏损周期时，按以下顺序逐层排查，**先排实现与执行，最后才怀疑市场逻辑**：

- [ ] **1. 实现一致性审计（Replay Parity）**：拿实盘完全相同的历史 K 线与参数回放该信号，实盘是否与离线理论信号 100% 一致？若不一致，优先修代码/配置/时钟 Bug。
- [ ] **2. 执行落差（Implementation Shortfall）**：理论信号价格与实际成交均价之间的滑点+手续费占比是多少？是否因市场深度不足、API 延迟或追高买单吃掉了全部策略边际？
- [ ] **3. 出场效率诊断（MAE/MFE 分析）**：
  - 若大量亏损单在触发止损后迅速朝原方向运行（MFE 高但实际亏损），说明**止损过窄或入场时机噪音过大**；
  - 若单子从未出现过浮盈（MFE 极低），说明**入场信号本身缺乏预测能力**。
- [ ] **4. 纪律合规核对（Rule Adherence）**：本次交易是否严格遵守了预设入场门禁、仓位上限与止损执行？**区分“按规则做但碰巧亏钱（好过程坏结果）”与“违背规则却侥幸赚钱（坏过程好结果）”**。

---

## 3. 常见反面误区（Anti-Patterns）

1. **事后偏见看图说话（Hindsight Storytelling）**：看着事后走出来的 K 线图说“早知道这里有阻力位就不该进”——这种没有事前可量化规则的复盘只会增加未来犹豫。
2. **只复盘亏损单、不复盘暴利单**：靠扛单或侥幸超配赚来的暴利，往往是下一次爆仓的种子，必须同样打上“过程违规”标签。
3. **把样本量不足 30 笔的短期波动当成策略失效**：没有达到最低统计检验样本量之前就频繁拍脑袋改参数，等于把策略变成永久过拟合机器。
4. **忽略“反事实基准”对比**：不统计“若当时不改任何规则、严格按原定系统执行”的净值曲线，就无法量化人工干预到底是增厚了收益还是制造了损耗。
5. **周度/月度归因脱离风险暴露**：仅看绝对盈亏金额而不看单位风险收益（PnL / Volatility），容易把高杠杆赌对方向误判为高胜率策略。
6. **复盘结论不落入结构化修订账本**：只写在聊天记录或个人笔记里，下次遇到同类亏损依然会重蹈覆辙。
7. **把一次偶发外部故障混入长期策略胜率统计**：交易所宕机或错单事故应单独归类为运维故障，避免污染策略边际评估。

---

## 关联卡片

- [改策略前的交易亏损病因体检框架](../03-backtesting-validation/trade-loss-forensics.md)
- [案例拆解：djctwo/forex-postmortem（7 个月外汇系统尸检）](../07-postmortems-cases/case-forex-postmortem.md)
- [交易前纪律门禁与仓位检查表](pre-trade-discipline-gate.md)
- [量化研究流水线](quant-research-pipeline.md)
