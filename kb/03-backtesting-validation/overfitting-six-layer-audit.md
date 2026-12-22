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
  - "Zwetzich, D. (2026). *An Axiomatic Characterization of the Effective Number of Tests under Gaussian Dependence.* Working Paper, SSRN 7730618; VertoxQuant blog (2026-12-14), https://www.vertoxquant.com/p/my-paper-on-backtest-overfitting（2026-12-22 读博文全文与 SSRN 元数据核验；SSRN PDF 全文未打开）"
  - "Galwey (2009), 经 Zwetzich (2026-12-14) 博文转引（原期刊卷期页码未独立核验）"
  - "Moskvina, V. & Schmidt, K. M. (2008). *On multiple-testing correction in genome-wide association studies.* Genetic Epidemiology, 32(6), 567–573, DOI: 10.1002/gepi.20331（经 Zwetzich 博文转引）"
updated: 2026-12-22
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

### L4 补充：有效试验次数 $N_{\text{eff}}$ 的单调性陷阱（Zwetzich 2026）

以下内容基于 SSRN 7730618（David Zwetzich, 2026）与作者 2026-12-14 公开博文全文（2026-12-22 核验）；SSRN PDF 全文未打开，模型假设为高斯相依，不覆盖厚尾或尾部相关。

- **三条要求**：Calibration（若 $F_\Sigma(t)\le G(t)^x$ 对所有 $t$ 成立，则 $N\ge x$；反向则 $N\le x$）、Detection（$N(\Sigma)=K \Rightarrow \Sigma=I_K$）、Monotonicity（若 $F_\Sigma\ge F_{\Sigma'}$ 对所有 $t$ 成立，则 $N(\Sigma)\le N(\Sigma')$）；加入检验不降计数、复制已有检验不改变计数。
- **Index Curve 区间校验**：定义 $r_\Sigma(t)=\ln F_\Sigma(t)/\ln G(t)$；完全独立时 $r(t)=K$，非零相关时一般随阈值 $t$ 变化。合法计数应落在 $[\inf_t r(t),\sup_t r(t)]$ 或 $r_{\min}\dots K$ 区间，而不是单一相关折减系数。
- **Galwey (2009) 复制策略反例**：$M_{\text{eff}}=(\sum_i\sqrt{\lambda_i})^2/\sum_i\lambda_i$；1 个独立策略 A 加 $n$ 个与 A 独立但彼此复制的 B 时，特征值为 $n,1,0,\dots$，于是 $M_{\text{eff}}=(1+\sqrt n)^2/(n+1)$：$n=1/2/10/100$ 得 2.00 / 1.94 / 1.57 / 1.20，$n\to\infty$ 趋近 1。加入重复变体反而把有效计数从 2 拖向 1，违背单调性，也可被用来操纵 DSR 门槛。
- **无信号模拟（作者报告）**：1 年日频、5,000 次模拟：单策略 Sharpe 超过 2 的比例 2.3%；50 个不相关策略最佳 Sharpe 均值 2.26、超过 2 的比例 69.2%；两两相关 0.8 时均值 1.01、比例 13.7%。不相关与相关矩阵下，固定 $\alpha$ 的有效计数唯一解都是 Moskvina–Schmidt (2008) 的读数；作者证明满足三条要求的计数只能来自 index curve。
- **作者自报示例**：50 个无信号策略、两两相关 0.8、1 年日频、置信水平 95%（单次临界值 1.96，双侧）时，作者报告计数 9.8、$r_{\min}=6.0$，对应所需夏普 1.96（单次）、2.79（计数 9.8）、2.63（$r_{\min}$）、3.28（忽略相关 $K=50$）。9.8/6.0 为博文基于估计相关矩阵的模拟结果（直接代入 $\rho=0.8$ 为约 10.3/6.2）。该数值为作者自报模拟，非独立复核结果。

实践上，$N_{\text{eff}}$ 应同时报告 Index Curve 区间上下界，或用极值分布 / 块自助法给出稳健性上下界；不要漏记已做试验或使用会被复制变体拖低的计数（如 Galwey 公式）来压低 DSR 门槛；也不要把高度相关或复制变体直接当成独立试验（那会高估 $N_{\text{eff}}$、抬高门槛并过度惩罚真实策略）。相关新卡见 [PEG-Bench 审计](peg-bench-forecast-to-action-ranking-audit.md) 与 [相关陪审团与打分撕裂](llm-ensemble-correlated-bias-and-scoring-mismatch.md)。

---

## 失效边界与实操铁律

1. **全试验池登记（No Silent Trials）**：凡是跑过并看过结果的变体，无论多丑都必须计入 $N_{\text{total}}$；隐藏失败试验会让 DSR 与 SPA 彻底失效。
2. **反作弊基准对齐**：评估动态杠杆或过滤规则时，必须与**等平均杠杆**或**等最大回撤**的静态基线对比，不能用低杠杆降回撤假装产生了 Alpha。
3. **跨标的零重调是终极测谎仪**：若新规则有真实经济机制，迁移到未触碰标的（即使不调任何参数）通常应保持正向或至少不系统性反转；若全部未触碰窗口 100% 转负，应立即证伪封箱。
4. **统计审计不能替代回测引擎验真**：若上游导出的周期收益本身含前视泄露、错误收益单位、倒序时间戳或虚假 `untouched` 标记，L1–L6 仍可能输出伪 `clear`；工具前置校验见 `skills/ethan-audit/`。

---

## 可执行配套工具与关联卡片

- **可执行开源工具**：[ethan-audit（原 overfit-guard）](https://github.com/liuyejinghong/quant-field-notes/tree/main/skills/ethan-audit)（已内嵌本仓 `skills/ethan-audit/SKILL.md`，纯 Python 标准库实现上述 6 层检测与文献公式校验，支持 CLI 与 Agent Skill）。
- 关联卡片：[12 个回测陷阱](twelve-backtest-pitfalls.md) · [回测引擎真实度 6 大失真陷阱](backtest-engine-realism-pitfalls.md) · [改策略前的交易亏损病因体检](trade-loss-forensics.md) · [蒙特卡洛路径重排、块自助法与 White 现实检验](monte-carlo-and-permutation-tests.md) · [单仓位状态机的零路径偏移条件缩仓与最小名义占位单](../05-risk-portfolio/path-preserving-conditional-sizing.md) · [平台无关的量化策略 7 步研究流水线](../08-agent-workflows/quant-research-pipeline.md) · [Nefedov (2026) 消融与容量案例](../07-postmortems-cases/case-nefedov-2026-illusory-sharpe.md) · [“复杂性的美德”争议与过参数化边界](../07-postmortems-cases/case-virtue-of-complexity-debate.md) · [核回归、Nadaraya-Watson 与 KNN 指标重绘陷阱](../09-indicators-factors/kernel-regression-and-knn-indicators.md) · [合成金融数据、噪声照妖镜与极端压力情景](synthetic-data-and-stress-scenarios.md) · [经典几何图表形态：核回归算法、前视泄露与跨时代实证](../09-indicators-factors/classical-chart-patterns-algorithms-lookahead-and-empirical-evidence.md)（几何形态多参数搜索纳入同一 $N_{\text{eff}}$/FDR 账本）

- [True Backtesting 与组合估计：对称、只写、输入收缩、池化与成本](true-backtesting-and-portfolio-estimation.md)
- [LPPLS 泡沫奇点做空：混合参数拟合、物理约束与回撤风险](../02-strategies/equities/lppls-bubble-singularity-shorting.md)
- [单笔极值主导收益的统计审计：区分真实右尾结构与单笔运气过拟合](outlier-dominated-returns-and-right-tail-verification.md)

## 关联卡片

- [数理基础：概率统计](../01-foundations/statistics.md)
- [LLM Alpha 挖掘过程审计与单次 Holdout 纪律：QBX 与 Hard to Fool 协议](llm-alpha-mining-process-audit-and-single-holdout.md)
- [PEG-Bench 审计：预测排名、扣费后行动映射与代理分数边界](peg-bench-forecast-to-action-ranking-audit.md)
- [相关陪审团与打分撕裂：Unanimously Bullish 的 LLM 交易信号审计](llm-ensemble-correlated-bias-and-scoring-mismatch.md)
