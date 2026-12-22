---
id: sys-llm-informed-trader-kyle-response-rule
title: "LLM 知情交易者与 Kyle 响应规则：算得出价格冲击，不等于懂对手盘如何读单"
domain: 06-research-systems
subdomain: agent-llm
kind: concept
markets: [multi-asset]
tags: [llm, kyle-model, informed-trader, price-impact, market-microstructure, pre-registered, reasoning-models, response-rule]
evidence: empirical
sources:
  - "Li, V. R. (2026). *The Missing Response Rule: How AI Informed Traders Misjudge Their Own Price Impact.* arXiv:2612.19340v1 (2026-12-11), https://arxiv.org/abs/2612.19340（2026-12-22 读摘要与 HTML 全文核验）"
  - "@vintcessun (2026-12-18), X post 2133752871477019004（论文结论概述；仅其末句提醒「实验不是实盘收益证据、交易成本与容量仍需另测」出自该帖）"
  - "Kyle, A. S. (1985). *Continuous Auctions and Insider Trading.* Econometrica, 53(6), 1315–1335.（2026-12-22 对照 Econometric Society 与论文参考文献核验；本卡仅用标准 Kyle 线性均衡做量纲示意）"
updated: 2026-12-22
summary: "把推理 LLM 放进 Kyle (1985) 内幕交易者位置：给定价格影响系数能解出最优单，只告知贝叶斯做市商读订单流时却常预测自己不影响价格，1/5–1/3 的订单超过其优势 5 倍；补一句做市商响应规则即可修复。"
---

# LLM 知情交易者与 Kyle 响应规则：算得出价格冲击，不等于懂对手盘如何读单

> **核心判断**：推理模型可以背出价格冲击公式，却常漏掉「做市商会从我的订单里读信息」这一步，从而预测自己的订单不改变价格并严重过度交易。论文把均衡分析拆成三步并用五组预注册实验定位：失败发生在第一步（识别对手会推断），而不是计算或优化。给模型补一句「做市商如何随价值变化推断知情单」即可修复；强调定价规则固定则无效。

## 1. 研究设计：Kyle (1985) 内幕交易者的三步拆解

论文将推理语言模型放进 Kyle (1985) 的内幕交易者角色，把均衡分析中通常一起完成的三步拆开：

1. **识别推断**：意识到做市商会把订单流当作信号；
2. **计算冲击**：算出这一推断隐含的价格影响系数；
3. **选择订单**：给定影响系数，求出最优订单。

实验结论（arXiv 摘要与作者转述）：

- **给定影响系数时**：模型能精确求解四轮问题，或按精确的短视规则下单；
- **只告知「贝叶斯做市商会对订单流定价」时**：模型预测自己的订单不会改变价格；**1/5 到 1/3 的订单超过其优势的 5 倍**（严重过度交易；优势指信息优势 $g=v-\text{基准价}$，即订单 $x$ 超过 $5g$、$|x/g|>5$）；
- **五组预注册实验中**：补一句描述「做市商如何预期知情订单随价值变化」即可恢复预测的冲击并消除大部分极端订单；而仅声明「定价规则固定」没有任何效果；
- **给定做市商的信念数值时**：无论价格冲击中信息成分占多少，模型都能算出精确冲击并正确最优反应——**失败在第一步**。

## 2. 理论背景：为什么「以为不影响价格」会亏钱

在标准 Kyle (1985) 线性均衡中，设资产价值 $v\sim N(0,\sigma_v^2)$、噪声交易 $u\sim N(0,\sigma_u^2)$，知情交易者下单 $x=\beta v$，做市商定价 $p=\lambda(x+u)$，则：

$$\lambda=\frac{\sigma_v}{2\sigma_u},\qquad \beta=\frac{\sigma_u}{\sigma_v},\qquad \mathbb{E}[(v-p)x]=\tfrac{1}{2}\sigma_v\sigma_u$$

若知情交易者相信自己的订单**不影响价格**（$\lambda=0$），其目标函数 $x(v-0)$ 在 $v>0$ 时无上界，会无限放大订单；即使加入机械摩擦（如二次成本 $c x^2$），最优订单 $x=v/(2c)$ 也大于真实最优 $x^*=v/(2(\lambda+c))$，可能「拥有完美信息仍然亏钱」。论文进一步指出：在 Kyle 市场中，cursedness 与 information projection 会让内幕交易者的订单保持不变，而一个预期「无人推断」的交易者会无界过度交易；有机械摩擦时存在唯一均衡，并且可通过价格冲击的构成将其与过度自信交易者区分开。

数值示意（Check 0）：取 $\sigma_v=\sigma_u=1$（$\lambda=0.5$）、摩擦 $c=0.1$、$v=1$：

- 真实最优 $x^*=1/(2(0.5+0.1))=0.833$，真实利润 $x v-(\lambda+c)x^2=0.417$；
- 误以为 $\lambda=0$ 的最优 $x_{\text{belief}}=1/(2\times0.1)=5$，是真实最优的 6 倍；按真实冲击计算利润 $=5-0.6\times25=-10$，完美信息下仍巨亏。

```python
# Kyle (1985) 线性均衡 + 误判冲击导致的过度交易（Check 0 示意）
sv, su = 1.0, 1.0
lam = sv / (2 * su)          # 0.5
beta = su / sv               # 1.0
print(lam, beta, 0.5 * sv * su)   # 0.5 1.0 0.5

c, v = 0.1, 1.0
x_star = v / (2 * (lam + c))      # 真实最优 0.8333
profit_star = x_star * v - (lam + c) * x_star**2   # 0.4167
x_belief = v / (2 * c)            # 误以为 lam=0：5.0
profit_true = x_belief * v - (lam + c) * x_belief**2  # -10.0
print(round(x_star, 4), round(profit_star, 4), round(x_belief, 4), round(profit_true, 4))
print("over-trade ratio:", round(x_belief / x_star, 2))  # 6.0
```

## 3. 对 AI 交易系统的含义

1. **「让 AI 先学一套理论」不等于模型理解对手盘**：模型能复述 Kyle 公式、算出给定系数下的最优单，却可能在自由文本推理中默认「我的订单不影响价格」。把理论写进提示词不足以修复。
2. **提示词要写「响应规则」而非「定价规则」**：告诉模型「做市商会如何随价值变化推断知情单」有效；告诉它「做市商按固定规则定价」无效。
3. **对波浪/事件合约类框架的约束**：类似「AI 数浪 + 纠偏」的框架若只是反复询问模型或事后改标，没有补上「对手方（如平台风控与赔付）会按交易行为调整权限与报价」的响应规则，仍可能犯同类错误；参见 [币安事件合约：对手方结构、AI 波浪纠偏框架与 0.8 赔率盈亏平衡](../02-strategies/crypto/binance-event-contracts-ai-elliott-wave-framework.md)。
4. **与多代理框架的接口**：多代理系统可以把「响应规则」显式写进确定性算子或提示词，而不是让 LLM 自由心算对手行为。

## 4. 失效边界与风险

1. **预注册实验 ≠ 实盘业绩证据**：@vintcessun 转述提醒实验不是实盘收益证据、交易成本与容量仍需另测。论文明列四条局限：做市商按固定均衡规则定价，因此结果不是含 LLM 交易者的市场均衡；全部证据来自 20–30B 开源权重模型（gpt-oss:20b、qwen3:30b、gemma3:27b）；Study 7 仅单轮且误差分类属探索性；理论为静态、机械斜率外生。
2. **单一作者预印本**：arXiv:2612.19340v1（2026-12-11）尚未经同行评审；具体模型名称、样本量与效应量以论文全文为准，本卡引用的数字均来自论文摘要与 HTML 正文（1/5–1/3 订单超过 5 倍优势、五组预注册实验）。
3. **理论设定高度简化**：Kyle 模型只有一个内幕交易者、一个风险中性做市商与噪声交易者，没有多期学习、订单簿队列、资金约束与竞争性知情交易者；现实市场的对手行为更复杂。
4. **修复的泛化性未知**：一句「响应规则」提示能修复该实验中的第一步失败，不代表模型在其它市场博弈（如多代理协商、连续竞价）中不会犯同类错误。
5. **不要把「算得出冲击」当作风控**：模型能计算 $\lambda$ 与最优订单，但仍可能在自然语言推理中忽略对手推断；系统应显式校验订单是否超过理论最优的合理倍数。

## 关联卡片

- [AI Agent 加密量化技术栈与确定性边界](ai-agent-quant-boundaries.md)
- [Multi-Agent LLM 交易框架：TradingAgents 与 FinRobot 的架构边界与回测口径](multi-agent-llm-trading-frameworks-tradingagents-finrobot.md)
- [Self-Driving Portfolio：受投资政策声明（IPS）约束的机构资产配置多代理流水线](self-driving-portfolio-agentic-asset-management.md)
- [市场冲击理论：Kyle's Lambda、Amihud 非流动性与平方根冲击定律](../04-execution-microstructure/market-impact-kyle-amihud-sqrt.md)
- [订单流 / 订单簿失衡（OFI 与 OBI）](../02-strategies/market-microstructure/order-book-imbalance.md)
- [币安事件合约：对手方结构、AI 波浪纠偏框架与 0.8 赔率盈亏平衡](../02-strategies/crypto/binance-event-contracts-ai-elliott-wave-framework.md)
