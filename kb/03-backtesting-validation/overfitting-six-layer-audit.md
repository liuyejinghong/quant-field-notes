---
id: bt-overfitting-six-layer-audit
title: "6 层反过拟合与跨标的零重调审计框架"
domain: 03-backtesting-validation
subdomain: overfitting
kind: checklist
markets: [multi-asset, crypto-perp, equities, futures]
tags: [overfitting, dsr, psr, pbo, cscv, spa, plateau, cross-asset, validation]
evidence: peer-reviewed
sources:
  - "Bailey & López de Prado (2014), The Deflated Sharpe Ratio, Journal of Portfolio Management"
  - "Bailey et al. (2017), The Probability of Backtest Overfitting (CSCV/PBO), Journal of Computational Finance"
  - "Hansen (2005), A Test for Superior Predictive Ability (SPA), JBES"
  - "Companion open-source CLI & skill: https://github.com/liuyejinghong/overfit-guard"
updated: 2026-12-20
summary: "单看全样本复利收益和夏普极易自欺；任何策略改动或新参数上线前，必须依次通过复利去偏、样本外分期、离群刀切、多重检验(DSR/PBO/SPA)、参数高原与未触碰跨标的零重调 6 层守门。"
---

# 6 层反过拟合与跨标的零重调审计框架

> **核心判断**：策略研发中最大的隐性成本不是写代码，而是把噪声当成 Alpha 推上实盘。只有当一项改动同时过掉**统计显著性、多重检验惩罚、参数平坦高原、双倍摩擦存活、未触碰跨标的零重调泛化**，才具备上线资格。

---

## 为什么传统“样本内 + 样本外”仍然不够

1. **复利放大幻觉**：在 5–6 年复利曲线上，后期大本金阶段偶然吃到 1–2 笔好单，就能在总收益率上制造几百个百分点的领先，但对数收益率（additive log-return）几乎没有统计学改善。
2. **隐性多重检验**：若独立跑过 30 组零期望标准正态试验却只展示最好的一组，单侧 $t > 2$ 至少命中一次的概率已达 $1 - \Phi(2)^{30} \approx 49.9\%$（双侧 $|t|>2$ 约 $75.0\%$），传统单次显著性门槛会被噪声大幅抬高假阳性率。
3. **单一市场体制偶发**：某个过滤规则在单一标的的某一年牛市恰好躲过 3 笔亏单，换到同机制的其他标的立刻失效。

---

## 6 层防御架构（自下而上逐层过滤）

| 层级 | 核心检查 | 要抓的假象 | 典型红旗 |
| :---: | :--- | :--- | :--- |
| **L1 复利 vs 加性边际** | 对比复利总收益与加性对数收益 $\Delta \log$、非参数配对检验（Wilcoxon）与 HAC $t$ 统计量 | 后期大资金体量放大了几笔偶然盈利 | 复利暴涨但 $\Delta \log \approx 0$ 或 Wilcoxon $p > 0.1$ |
| **L2 发现/留出与子周期** | 严格区分 Discovery / Holdout 与按年/半年切分的子周期胜率 | 90% 收益来自旧年份，近期留出期停滞或转负 | Holdout 收益衰减过半或跨年份胜率 $< 60\%$ |
| **L3 离群与周期刀切** | 剔除贡献最大的前 $K$ 笔交易（`exTop1`/`exTop3`/`exTop5`）及逐年留一法（LOPO） | 整个优化的增量全靠 2–3 笔“彩票单” | 剔除前 3 笔差异后相对收益翻负 |
| **L4 多重检验校正** | 对完整试验池 $N_{\text{total}}$ 计算 **PSR / DSR**（Bailey & López de Prado）、**CSCV-PBO** 与 **Hansen SPA** | 从几十上百个变体中挑出来的噪声赢家 | 工程参考红线：`DSR < 0.80`（警示）/ `0.95`（放行）、`PBO > 50%` 或 `SPA p > 0.20`（注：方法源自论文，具体数值门槛为工程策略配置，非论文普适常数） |
| **L5 1D/2D 参数高原** | 检查最优参数邻域的通过率（NPR）与收益保持比（PRR） | 孤立“针尖”参数，稍微偏移就断崖下跌 | 邻域出现剧烈悬崖（`cliff = True`） |
| **L6 摩擦压测与跨标的测谎** | 施加 `1.5×/2×` 成本摩擦；把同一套规则**零重调**放到从未参与寻优的同家族标的 | 脆弱的微结构过拟合或单标的巧合 | `2×` 摩擦下优势归零，或未触碰标的迁移比 $TR \le 0$ |

---

## 失效边界与实操铁律

1. **全试验池登记（No Silent Trials）**：凡是跑过并看过结果的变体，无论多丑都必须计入 $N_{\text{total}}$；隐藏失败试验会让 DSR 与 SPA 彻底失效。
2. **反作弊基准对齐**：评估动态杠杆或过滤规则时，必须与**等平均杠杆**或**等最大回撤**的静态基线对比，不能用低杠杆降回撤假装产生了 Alpha。
3. **跨标的零重调是终极测谎仪**：若新规则有真实经济机制，迁移到未触碰标的（即使不调任何参数）通常应保持正向或至少不系统性反转；若全部未触碰窗口 100% 转负，应立即证伪封箱。
4. **统计审计不能替代回测引擎验真**：若上游导出的周期收益本身含前视泄露、错误收益单位、倒序时间戳或虚假 `untouched` 标记，L1–L6 仍可能输出伪 `clear`；工具前置校验见 `skills/ethan-audit/`。

---

## 可执行配套工具与关联卡片

- **可执行开源工具**：[ethan-audit（原 overfit-guard）](https://github.com/liuyejinghong/quant-field-notes/tree/main/skills/ethan-audit)（已内嵌本仓 `skills/ethan-audit/SKILL.md`，纯 Python 标准库实现上述 6 层检测与文献公式校验，支持 CLI 与 Agent Skill）。
- 关联卡片：[12 个回测陷阱](twelve-backtest-pitfalls.md) · [回测引擎真实度 6 大失真陷阱](backtest-engine-realism-pitfalls.md) · [改策略前的交易亏损病因体检](trade-loss-forensics.md) · [蒙特卡洛路径重排、块自助法与 White 现实检验](monte-carlo-and-permutation-tests.md) · [单仓位状态机的零路径偏移条件缩仓与最小名义占位单](../05-risk-portfolio/path-preserving-conditional-sizing.md) · [平台无关的量化策略 7 步研究流水线](../08-agent-workflows/quant-research-pipeline.md) · [Nefedov (2026) 消融与容量案例](../07-postmortems-cases/case-nefedov-2026-illusory-sharpe.md) · [“复杂性的美德”争议与过参数化边界](../07-postmortems-cases/case-virtue-of-complexity-debate.md) · [核回归、Nadaraya-Watson 与 KNN 指标重绘陷阱](../09-indicators-factors/kernel-regression-and-knn-indicators.md) · [合成金融数据、噪声照妖镜与极端压力情景](synthetic-data-and-stress-scenarios.md)

- [True Backtesting 与组合估计：对称、只写、输入收缩、池化与成本](true-backtesting-and-portfolio-estimation.md)
- [LPPLS 泡沫奇点做空：混合参数拟合、物理约束与回撤风险](../02-strategies/equities/lppls-bubble-singularity-shorting.md)
- [单笔极值主导收益的统计审计：区分真实右尾结构与单笔运气过拟合](outlier-dominated-returns-and-right-tail-verification.md)

## 关联卡片

- [LLM Alpha 挖掘过程审计与单次 Holdout 纪律：QBX 与 Hard to Fool 协议](llm-alpha-mining-process-audit-and-single-holdout.md)
