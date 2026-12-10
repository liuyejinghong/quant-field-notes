---
id: wf-pre-trade-discipline-gate
title: "交易前纪律门禁与仓位检查表"
domain: 08-agent-workflows
subdomain: discipline
kind: checklist
markets: [multi-asset, equities, crypto-perp, futures]
tags: [checklist, pre-trade, discipline, position-sizing, risk-gate, execution]
evidence: practitioner
sources:
  - "tradermonty/claude-trading-skills (MIT): pre-trade discipline & position sizing check patterns"
  - "Carver, R. / pst-group/pysystemtrade (GPL-3.0): Systematic Trading Pre-Trade Risk & Volatility Targeting Rules"
updated: 2026-12-10
summary: "实盘发单前必须逐项通过的 7 步硬门禁：论据与失效条件核验、波动率目标定仓、单笔与组合风险预算校验、事件日历避险与盘口流动性检查，防止情绪化与错单入场。"
---

# 交易前纪律门禁与仓位检查表

> **核心判断**：绝大多数实盘严重亏损并非“当时没想到更好的指标”，而是**在没有明确失效边界、没有算清杠杆与流动性承受力之前就急着下了单**。把交易前检查表写成硬门禁，是把冲动交易挡在网关之外的最低成本防线。

---

## 1. 交易前 7 步硬门禁清单（Pre-Trade Gate）

在任何人工辅助决策或自动化信号即将转化为实盘订单前，必须逐项核对以下 7 项；**任意一项不通过，一律阻断发单（Fail-Closed）**：

- [ ] **1. 信号来源与结构清晰度**：是否明确对应已验证的策略规则（而非盘中临时起意）？是否能用一句话写清“为什么现在有正期望”？
- [ ] **2. 预先定义失效点（Invalidation / Stop-Loss）**：入场前是否已写好明确的止损价位或逻辑失效退出条件？严禁“先买进去看看，跌了再说”。
- [ ] **3. 波动率调整后的仓位计算**：是否按当前实现波动率（如 ATR / 20 日波动率）计算单笔风险敞口，确保单笔止损亏损不超过总账户净值的硬上限（如 $0.5\%\text{--}1.5\%$）？
- [ ] **4. 组合层面相关性与总敞口检查**：加上这笔新仓位后，同方向净暴露、单一行业/币种集中度、组合整体杠杆倍数是否仍在风险预算内？
- [ ] **5. 收益风险比与摩擦校验**：扣除预计双边手续费、资金费率与预期滑点后，目标盈亏比是否仍显著大于盈亏平衡阈值？
- [ ] **6. 重大事件与流动性窗口检查**：未来 24 小时内是否存在高冲击事件（央行决议、CPI/非农、财报、合约交割/下架）？当前盘口买卖价差（Spread）与深度是否处于正常区间？
- [ ] **7. 执行保护参数就绪**：订单是否带有明确的限价保护带（Price Collar）、`reduceOnly` 标记（平仓单）及超时撤单机制？严禁无保护裸市价大单。

---

## 2. 仓位定标快速核对公式

参考系统化交易（`pysystemtrade`）波动率目标框架，单标的建议名义仓位不应拍脑袋决定，而应由风险预算反推：

$$\text{Position Notional} = \min\left(\frac{\text{Equity} \times \text{RiskBudget}}{\text{StopDistance\%}},\; \text{ADV}_{\text{cap}},\; \text{MaxLeverageCap}\right)$$

- 若当前标的实现波动率 $\sigma_t$ 翻倍，名义仓位必须自动减半；
- 若账户处于近期回撤保护期（Drawdown Throttle），需按预置折扣系数同步下调 `RiskBudget`。

| 门禁检查维度 | 默认阻断阈值参考 | 触发后动作 |
|---|---|---|
| 单笔止损风险占比 | `> 1.5%` 账户净值 | 按比例缩减下单数量或拒绝发单 |
| 盘口买卖价差（Spread） | `> 3x` 20 日中位数点差 | 暂停市价/激进限价，转等待观察 |
| 20 日 ADV 占比 | 单笔 `> 2%` 日均成交量 | 强制拆单执行或降低目标仓位 |
| 账户日内累计亏损 | 触及日内 Kill Switch | 锁定新开仓权限至次日人工复核 |

---

## 3. 常见反面误区（Anti-Patterns）

1. “**这次确定性很高，破例加倍仓位**”：单次主观自信是凯利公式最致命的敌人，一次过度杠杆足以摧毁过去一年的复利。
2. “**用浮盈倒推止损空间**”：先定好想买多少金额，再倒推一个很窄的止损来凑风险比例——结果必然是被正常日内噪音反复打损。
3. “**在关键宏观数据发布前 5 分钟挂单赌方向**”：此时盘口流动性抽离、点差放大数倍，期望收益被执行摩擦直接吞噬。
4. “**亏损后不走检查表直接反手或补仓摊薄成本**”：在连亏期（Tilt 状态）跳过门禁是引发爆仓的最快路径。
5. “**只看单笔仓位百分比，忽略隐含高相关性叠仓**”：同时在 5 个高度相关的同板块标的上各开 1% 风险敞口，实际等价于单笔押注 5% 净值风险。

---

## 关联卡片

- [凯利准则：理论最优与工程半凯利](../05-risk-portfolio/kelly-criterion.md)
- [仓位管理与风险平价](../05-risk-portfolio/kelly-criterion.md)
- [AI 交易系统的平台无关安全护栏原则](agent-trading-safety-guardrails.md)
- [案例尸检：Amaranth 2006（天然气价差集中度灾难）](../07-postmortems-cases/case-amaranth-2006.md)
- [信号事后复盘与交易日志纪律](signal-postmortem-and-journal.md)
