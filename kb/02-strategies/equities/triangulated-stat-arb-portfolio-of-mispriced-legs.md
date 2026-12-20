---
id: strat-triangulated-stat-arb-portfolio-of-mispriced-legs
title: "三角化统计套利：配对网络展平与单人运营经济学"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [stat-arb, pairs-trading, triangulation, consistency, portfolio-construction, solo-trader]
evidence: practitioner
sources:
  - "RobotWealth, Resourcing a Triangulated Stat Arb Operation as a Solo Trader (2026-06-08), https://robotwealth.com/resourcing-a-triangulated-stat-arb-operation-as-a-solo-trader/"
  - "RobotWealth, When Is a Mispricing Not a Mispricing? (2026-06-01), https://robotwealth.com/when-is-a-mispricing-not-a-mispricing/"
  - "RobotWealth, The Winter of our Pairs Trading Discontent: Problems, limitations, frustrations (2026-03-02), https://robotwealth.com/the-winter-of-our-pairs-trading-discontent-problems-limitations-frustrations/"
  - "RobotWealth, Moneyball: Finding Undervalued Pairs Using Unconventional Metrics (2026-02), https://robotwealth.com/moneyball-finding-undervalued-pairs-using-unconventional-metrics/"
updated: 2026-12-20
summary: "把配对价差当作方向票，按质量、深度与一致性展平为个股多空组合；收益层级递减，80–90% 取决于配对池，单人最大障碍是配对池构建（含数据工程）。"
---

# 三角化统计套利：配对网络展平与单人运营经济学

> **核心判断**：Triangulated Stat Arb 把每个配对价差当成一张方向票，再按配对质量、深度与一致性展平成个股多空组合，使每笔持仓都在表达错价而不是充当对冲腿。收益层级：配对池决定 80–90%；配对→组合的展平带来显著跃升与更高资本效率；深度/一致性/财报过滤只贡献边际增量。单人落地最大的障碍是配对池构建（含数据工程）与运维，而不是公式。

## 三层框架与收益层级

作者把整套方法拆成三层，并明确其重要性依次递减：

1. **好配对（基础）**：配对池是承重墙；池子差，下游做什么都救不回来。作者称配对选择占整个流程的 80–90%，大部分 Alpha 在配对宇宙确定时已经决定。
2. **三角化与一致性**：把每个配对价差展平为单票观点，按质量加权聚合，并叠加深度（一只股票出现在多少个配对中）与一致性（这些配对是否同向）。这带来显著提升与更高资本效率。
3. **区分错价与重定价**：财报、成交量与新闻特征用于识别“看起来像错价、实际上是信息重定价”的价差。财报过滤带来小而真实的增量；成交量特征在配对层有效，但进入展平组合后增量很小，已搁置；新闻是下一前沿。

作者还强调信号在尾部最具信息量（signal is most informative in the tails）：只交易极端分位（extremes）能实质改善结果；这同样属于信号/配对侧的增量，而不是来自展平公式本身。

## 配对质量与三角化公式

配对质量采用直接度量而非滚动协整：一是看形成窗口内做无摩擦均值回归的收益是否够高，二是看价差是否反复“拉开后收敛”而不是在期末随机碰巧回归。操作上每月从过去 24 个月历史中输出排名前 10% 且具有经济同源性的配对。更完整的配对筛选与直接度量口径见 [配对交易](pairs-trading.md)，此处不重复展开。

**一致性**定义非常朴素：把每张票的方向转成 $+1$ 或 $-1$，取平均后取绝对值，即 $\mathrm{consistency} = |\mathrm{mean}(\mathrm{sign})|$。六票示例：全票一致为 $1$，五比一为 $0.67$，四比二为 $0.33$，三比三为 $0$。该指标对分歧惩罚较重；它也有明显缺陷：只出现在两个配对中的股票只能得到 $0$ 或 $1$，需要在工程上单独处理。作者在多个宇宙规模与时间段测试后称，一致性加权信号优于简单平均。

对价差 $z$-score 可写为单票错价 $\alpha$ 的差：

$$
z_{AB} = \alpha_A - \alpha_B, \qquad
z_{AC} = \alpha_A - \alpha_C, \qquad
z_{BC} = \alpha_B - \alpha_C
$$

左侧是可观测的价差 $z$-score，右侧是待估的单票 $\alpha$。可用回归同时拟合 $\alpha$，但作者明确指出 OLS、Ridge、Lasso 没有哪种被证明更优：普通最小二乘倾向把信号摊到所有票上，Lasso 会把系数压到零，Ridge 会收缩系数；差异主要体现在换手、衰减速度与持仓集中度，而非确定的收益高低。文中的回归因子与展平对比图明确标注不是回测、不含成本与摩擦，不能据此外推收益数字。

## 单人经济学与资源约束

- **资本浪费**：示例中 100 个好配对常常只能交易 10–20 对；传统配对两条腿都占资金，但通常只有一腿真正在表达错价。作者用 \$100k 买力、10 对、每对 \$10k、每腿 \$5k 的算术说明资金占用（仅为说明性示例，不是业绩）。
- **交易摩擦**：每对开平往返涉及 4 次单边交易；展平为个股组合能减少“为对冲而持有”的腿，但会引入新的组合构建与换手问题。
- **算力与数据工程**：月频从数千只候选股票生成数十万候选配对，需要数据清洗、排名计算与历史数据维护；作者强调这部分成本往往超过订阅服务本身，单人应把它视为主要工程投入。
- **可调旋钮**：没有放之四海皆准的“标准信号”。宇宙规模、加权方案、no-trade buffer、信号阈值与杠杆都需按账户大小、成本结构与风险承受力配置；同一框架下实现细节决定取舍。

## 实盘证据与口径

作者团队称已在生产环境运行数月。对前 10% 配对（过去 24 个月形成、月度刷新）等权分 5 档，成本前 Sharpe 分别为：T1 `1.6`、T2 `1.3`、T3 `1.4`、T4 `1.1`、T5 `0.42`，头尾约 4 倍差距，中间档较噪。该序列是成本前、等权、示意性的配对策略表现，不能当作实盘净收益，也不含总收益或容量数字。作者还称，在无成本对比图中，把 top 50 配对展平为错价腿组合后表现大幅优于直接交易配对，叠加深度与一致性后再略有提升，且资本效率更高。

## 第三层：财报与成交量证据

- **财报意外**：若价差形成期出现财报意外，价差会沿意外方向被拉长；此时股票是对真实信息重定价，不应盲目 fade。以负 $z$-score 符号调整的 3 日前瞻收益衡量，沿意外方向拉长的价差后续回归显著变弱；大意外平均甚至表现为延续，符合财报后漂移的方向。加入财报过滤后，实盘策略获得小幅但有意义的提升。
- **成交量**：作者团队追逐过“低价腿被迫卖出 vs 高价腿知情买入”的成交量不对称信号，效果在配对层真实存在，但接入生产组合后增量很小，大部分信息已被上游配对质量捕获，因此目前未进入实盘。
- **新闻**：任何真正带来新信息并推动单腿重定价的意外事件，理论上都会破坏均值回归论点；新闻特征被列为下一前沿。

## 失效边界与风险

1. **配对池一旦变脏，下游全部失效**：配对选择是基础，任何加权、一致性或回归都无法补救坏配对池；但“经济同源”本身需要主观判断，不能只靠统计显著性。
2. **一致性指标的图结构伪影**：只出现在 2 个价差中的股票只能得 $0$ 或 $1$，度数为 2 的节点会产生极端值；直接套用会扭曲权重。
3. **错价与重定价混淆**：财报或新闻导致的基本面重定价不能按均值回归盲目 fade；财报过滤只能部分缓解，且不能外推为对所有新闻有效。
4. **回归因子未独立样本外验证**：作者明确表示 OLS/Ridge/Lasso 无法从展示中判断谁更优，图也非回测；不能把回归因子当作已验证的净收益来源。
5. **无成本图不能证明可交易**：交易成本、融券、冲击、换手与数据工程都会侵蚀毛收益；原文未给净收益或容量数字。
6. **单人运维与多重检验**：从数十万候选配对中筛选存在数据挖掘风险；月度重估、退市与并购处理、平台维护对单人都是持续负担。

## 关联卡片

- [配对交易](pairs-trading.md)
- [零空间矩阵统计套利：子空间稳定性、Q/F 双统计量与整数保真度](zero-space-matrix-statistical-arbitrage.md)
- [PCA 统计套利](pca-statistical-arbitrage.md)
- [卡尔曼滤波动态对冲比率配对交易 vs 静态 OLS 协整](kalman-filter-pairs-trading.md)
- [基于 Copula 尾部相依的非线性统计套利](copula-pairs-trading.md)
- [股票市场中性（EMN）：因子中性化与特质波动率定仓](market-neutral-factor-neutralization-and-idiosyncratic-sizing.md)
