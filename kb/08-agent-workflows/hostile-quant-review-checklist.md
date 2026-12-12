---
id: wf-hostile-quant-review-checklist
title: "量化策略与回测的独立挑刺审查清单（Skeptic Review）"
domain: 08-agent-workflows
subdomain: review
kind: checklist
markets: [multi-asset, crypto-perp, equities, futures]
tags: [review, skeptic, audit, checklist, overfitting, lookahead, verification]
evidence: practitioner
sources:
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
  - "Synthesis of backtest-skeptic and verification-separation practices"
updated: 2026-12-11
summary: "以挑剔量化基金经理视角对策略规格、回测代码与实验结果进行冷酷审计的标准化核查清单，要求明确给出 PASS / FIX / REJECT 裁定与下一步必跑测试。"
---

# 量化策略与回测的独立挑刺审查清单（Skeptic Review）

> **核心判断**：AI 和人类研究者都天然倾向于帮自己的策略找理由。唯一有效的纠偏方式，是在全新上下文中运行一份无情、按严重度分级的证伪审查清单——**不客气、不编造数字、直接跑代码拿证据**。

---

## 审查角色与输出契约

1. **必须独立上下文**：负责审查的会话/人员不能是刚写完策略代码的那一个，防止确认偏差。
2. **必须输出明确三选一裁定**：
   - `PASS`：关键红线全过，可进入下一阶段（模拟盘或小资金灰度）；
   - `FIX`：发现具体可修复的工程/口径缺陷，列出必须修完再复审的清单；
   - `REJECT`：底层逻辑不成立、过拟合穿帮或摩擦后无边际，直接证伪封箱。
3. **每条问题必须带精确证据**：代码行号、具体交易样本或复现命令，拒绝泛泛而谈。

---

## 必查 10 项核心拷问与常见失效陷阱

1. **高收益第一秒必疑 Bug**：日频夏普 > 2.5 或异常平滑的资金曲线，先查 `shift(1)` 漏写、收盘价成交收盘信号、`ffill` 错位、止损跳空穿价或代理 PnL 算错。
2. **幸存者偏差与时点数据**：标的池是否是“今天仍存活的头部资产”？基本面/事件数据是否按公告发布日滞后而非报告期末？
3. **成本与费率极性**：是否计入双向佣金 + 半价差 + 滑点 + 融券/资金费？保护性止损是否按 Taker 扣费？**成本翻倍后策略还活着吗？**
4. **合成随机数据照妖镜**：把真实价格替换成带轻微漂移的随机游走后，策略是否依然表现亮眼？（若是，100% 有代码 Bug 或隐含多头偏置。）
5. **多重检验与隐形试验池**：一共试过多少组回看期、阈值和过滤条件？如果计入全部尝试数 $N_{\text{total}}$，通缩夏普（DSR）和过拟合概率（PBO）还过关吗？
6. **参数高原 vs 针尖悬崖**：把核心参数上下浮动 15%–25%，收益是平缓变化还是断崖暴跌？
7. **离群依赖与反作弊基准**：剔除最赚钱的前 3–5 笔交易后是否翻负？若策略靠降低平均杠杆降了回撤，与“等平均杠杆静态基线”相比还有超额吗？
8. **隐藏贝塔与市场体制**：把策略收益对大盘/主流币做回归，去掉 Beta 后 Alpha 显著吗？样本是否覆盖了至少一次大崩盘和一段长期横盘震荡？
9. **容量与微结构现实主义**：在目标资金体量下，单笔订单占盘口/日成交量的比例是多少？限价单有没有按严格穿透（Strict-Through）检验？
10. **经济逻辑与对手方**：到底是谁在持续稳定地亏钱给你？按 [Harris 交易者三分法与零和对手方框架](../04-execution-microstructure/trader-taxonomy-zero-sum-and-dealer-spread-economics.md) 明确对手方究竟是功利型刚需、徒劳型过度交易还是已拥挤的知情流；如果说不出对手方是谁、为什么他们不会明天离场，大概率是数据挖掘产物。

---

## 审查报告固定模板

```markdown
- **裁定 (Verdict)**：PASS / FIX / REJECT
- **阻断级问题（按严重度排序）**：
  1. [问题] — 证据（文件:行号 / 指标）— 最小修法
- **接下来必须立刻跑的 3 个证伪测试**：
  1. ...
  2. ...
  3. ...
- **Proves（本次已证实）** vs **DoesNotProve（未覆盖边界）**
```

---

## 关联卡片

- [12 个回测陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)
- [回测引擎真实度 6 大失真陷阱](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [6 层反过拟合统计审计框架](../03-backtesting-validation/overfitting-six-layer-audit.md)
- [案例拆解：clee12111/polymarket-autopsy](../07-postmortems-cases/case-polymarket-autopsy.md)
- [交易者三分法、零和对手方经济学与做市商价差分解（Harris 框架）](../04-execution-microstructure/trader-taxonomy-zero-sum-and-dealer-spread-economics.md)
