---
id: strat-pairs-trading
title: "配对交易"
domain: 02-strategies
subdomain: equities
kind: strategy
markets: [equities]
tags: [equities, pairs, trading, cointegration, stat-arb, mean-reversion]
evidence: peer-reviewed
sources:
  - "Gatev, E., Goetzmann, W. N. & Rouwenhorst, K. G. (2006). *Pairs Trading: Performance of a Relative-Value Arbitrage Rule.* Review of Financial Studies, 19(3), 797–827."
  - "Do, B. & Faff, R. (2010). *Does Simple Pairs Trading Still Work?* Financial Analysts Journal, 66(4), 83–95."
  - "Vidyamurthy, G. (2004). *Pairs Trading: Quantitative Methods and Analysis.* Wiley."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
  - "QuantConnect Research, Regime Switching Pairs Trading in the S&P 500, https://www.quantconnect.com/research/21678/regime-switching-pairs-trading-in-the-s-amp-p-500/"
  - "Yang, J.-W., Tsai, S.-Y., Shyu, S.-D. & Chang, C.-C. (2016), Pairs trading: The performance of a stochastic spread model with regime switching-evidence from the S&P 500, International Review of Economics and Finance, 43, 139–150, https://www.sciencedirect.com/science/article/abs/pii/S1059056015001860"
  - "RobotWealth, Moneyball: Finding Undervalued Pairs Using Unconventional Metrics, https://robotwealth.com/moneyball-finding-undervalued-pairs-using-unconventional-metrics/"
  - "RobotWealth, The Winter of our Pairs Trading Discontent: Problems, limitations, frustrations, https://robotwealth.com/the-winter-of-our-pairs-trading-discontent-problems-limitations-frustrations/"
  - "@therobotjames (2026-12-02), X thread 2127969637786927580 (practitioner self-report; Substack 案例未读，无量化回测)"
updated: 2026-12-21
summary: "捕捉经济同源双资产相对价差均值回归的经典市场中性策略；静态距离法与普通协整在 2002 年后阿尔法已大幅衰减，实盘成败取决于基本面同源筛选、半衰期检验、融券可行性与发散止损纪律。"
---

# 配对交易

> **核心判断**：配对交易（Pairs Trading）是最具直觉的相对价值统计套利原型，但**朴素距离法与全市场暴力遍历协整已在 2002 年后基本失去独立净收益**；真实机构实盘必须遵循“经济同源约束优先于统计检验、协整/OU 半衰期门槛过滤、动态对冲比率跟踪、强制最大偏离止损”四道防线，否则一次永久基本面分化即可吞噬全年利润。

| 维度 | 机构实务画像 |
|---|---|
| 难度与定位 | 🟢 概念入门 / 🔴 实盘风控高阶（相对价值与统计套利核心基元） |
| 持有周期 | 数日至数周（有效半衰期 $T_{1/2}$ 通常限定在 5–30 个交易日） |
| 适用标的 | 同行业高相似度个股、同公司双地/AB 股、行业 ETF 与龙头篮子、跨品种商品/加密货币 |
| 核心风险形态 | 高胜率（60%–75%）+ 负偏度肥尾（小赚多次，一旦协整永久破裂则单笔巨亏） |

## 核心机制与经济逻辑

配对交易利用**一价定律的弱形式（Weak Law of One Price）**：两家受相同共同风险因子驱动（相同行业、客户、原材料成本或同一控制主体）的资产，其对数价格线性组合应围绕均衡水平平稳波动。

当某一只股票遭遇**非基本面临时资金流冲击**（如单只基金申赎、被动指数调仓、短线流动性缺口）时，两资产价差短暂拉开。套利者做空相对偏贵的一腿、做多相对便宜的一腿，对冲掉绝大部分市场与行业系统性 Beta 风险，通过向市场提供跨标的流动性并在价差收敛时平仓获利。

## 直接度量配对质量与单人资本约束（practitioner）

配对筛选的顺序应是**先经济同源、再直接度量**：先限定同行业或受共同风险因子驱动的标的，再直接度量两项与可交易收敛最相关的性质——① 标准化价格距离在历史上持续保持低位；② 窗口内模拟无摩擦均值回归收益较高，且两项指标在跨期上具有持续性。作者称配对选择本身约占整个配对交易效果的 80–90%。相比之下，滚动窗口上的协整系数与相关系数并不稳定，会剧烈摆动、变号甚至完全失效；其持续性须在数据中验证。下文滚动 252 日的 Engle-Granger/Johansen 属机构标准统计实现，但它的系数与筛选结果同样不能替代上述直接度量，只能作为验证与确认工具，其参数与筛选结果的持续性也必须在外样本中验证。

单人交易的传统配对策略还受资本与摩擦约束：

- **资金占用与信号丢弃**：管道可筛出约 100 个好配对，但常规保证金账户在给定资金下实际只能同时持有约 10–20 对。例如 \$100k 买力做 10 对等权即每对 \$10k、每腿 \$5k，基本打满。其余信号只能闲置。
- **双腿占资但常仅一腿错价**：每对交易的预期收益通常只来自其中一腿的错价，另一腿只是定价上的对照；但两条腿都要占用资本。一次完整开平仓涉及双腿买卖，共 **4 次单边成交**，摩擦成本翻倍，而预期收益并未同步翻倍。
- **单腿化的取舍**：只交易错价腿可降低交易成本并提高资金效率，但组合不再市场中性，引入净市场暴露与显著更高的收益方差；折中路径是把配对信号展平为个股多空组合，在组合层汇总多对信息并管理净敞口（展平为个股组合的机制见关联卡片）。

> 以上为从业者经验与算术示例（非实证回测收益）；不同券商、账户规模与标的流动性会改变可交易对数与摩擦量级。

## 精确信号与统计检验流程

### 1. 协整建模与对冲比率估计（优于 Gatev 距离法）

Gatev et al. (2006) 原文使用 12 个月标准化累计价格平方距离（SSD）配对并强制 1:1 资金配比，但在波动率与 Beta 差异显著的股票间存在系统性残余敞口。机构标准做法采用 **Engle-Granger 两步协整检验**（或 Johansen 检验）：

在形成期窗口（如过去 $W = 252$ 个交易日）上，对两资产复权对数价格 $\ln P_{A,t}$ 与 $\ln P_{B,t}$ 做 OLS 回归（或对称的总最小二乘 TLS / 正交回归以消除自变量选择不对称性）：

$$\ln P_{A,t} = \alpha + \beta \ln P_{B,t} + s_t$$

价差残差 $s_t = \ln P_{A,t} - \hat{\alpha} - \hat{\beta} \ln P_{B,t}$ 必须通过两项统计准入门槛：
1. **平稳性检验**：对 $s_t$ 做增强迪基-福勒检验（ADF Test），要求检验统计量显著拒绝单位根假设（如 $p < 0.05$，注意协整残差须使用 MacKinnon 协整临界值而非标准 ADF 临界值）。
2. **均值回归半衰期（OU Half-Life）**：拟合离散 Ornstein-Uhlenbeck 回归 $\Delta s_t = \phi s_{t-1} + c + \epsilon_t$（要求 $\hat{\phi} < 0$），计算半衰期：
   $$T_{1/2} = -\frac{\ln 2}{\ln(1 + \hat{\phi})} \approx -\frac{\ln 2}{\hat{\phi}}$$
   半衰期过短（$< 2$ 日）易被微观价差噪声与滑点吞噬；过长（$> 40$ 日）则在交易期内难以收敛且资金占用极高。

### 2. 交易触发规则与方法演进对照

将实时价差标准化为滚动（或形成期固定）$z$-score：$z_t = (s_t - \mu_s) / \sigma_s$。

- **开仓**：$z_t > +2.0$ 时做空 $1$ 单位 $A$、做多 $\hat{\beta}$ 单位 $B$；$z_t < -2.0$ 时反向开仓（名义金额按 $1 : |\hat{\beta}|$ 匹配，若需美元中性且 Beta 中性需校验两腿资金比例）。
- **止盈平仓**：$|z_t| < 0.5$（或回归至 $0$ 均值）平仓。
- **硬止损与时间止损**：$|z_t| > 3.5$–$4.0$（协整断裂熔断）或持仓超过 $2 \times T_{1/2}$ 仍未收敛即强制离场。

| 配对方法 | 选对与对冲比率 | 优势 | 核心缺陷 |
|---|---|---|---|
| **距离法（Gatev 2006）** | 最小化标准化价格平方和，固定 $1:1$ 金额 | 无分布假设、不易过拟合 | 不保证平稳性，对冲比率错配，2002 年后净收益近零 |
| **静态协整（EG / TLS）** | 滚动 252 日回归 + ADF + 半衰期过滤 | 有严格统计平稳与收敛速度依据 | 滚动窗口突变与长期 $\beta$ 漂移滞后 |
| **动态卡尔曼滤波** | 状态空间在线递推 $\beta_t$ 与一步预测方差 | 自动追踪缓变基本面，无需硬选窗口 | 过程噪声 $Q$ 过大时易把套利利润吸收进 $\beta_t$ |
| **Copula 尾部配对** | 拟合边缘分布 + 条件概率 $P(U \le u \mid V=v)$ | 捕捉非对称与非线性尾部依赖 | 参数多、边缘分布误设风险高 |

#### 2.1 双体制 Markov-switching Vasicek（Yang et al. 2016）与 QC 复现

- **模型**：价差 $s_t=\ln P^A_t-\ln P^B_t$；离散 Vasicek 均值回归带 2 个体制 $S_t$（Markov 链转移概率 $p_{ij}$）：$\Delta s_t=\kappa_{S_t}(\theta_{S_t}-s_{t-1})+\varepsilon_t$，$\varepsilon_t\sim N(0,\sigma^2_{S_t})$；每日用过去一年价差、BFGS 最大似然估计 8 个参数；由转移概率与昨日体制概率预测今日体制 $P(S_t=i\mid\mathcal F_{t-1})=\sum_j p_{ij}P(S_{t-1}=j\mid\mathcal F_{t-1})$。
- **信号**：用更可能体制的参数预测 $F_t=s_{t-1}+\kappa(\theta-s_{t-1})$；当 $s_t-F_t\ge 2\sigma$ 做空 A/做多 B，当 $\le -2\sigma$ 反向；入场用收盘信号、次日开盘成交；半衰期 $h=\ln 0.5/\ln|1-\kappa|$，若 $|1-\kappa|\ge1$（不回归）忽略；价差回到预测值或持仓达到一个半衰期平仓。
- **QC 实现**：SPY 成分（ETF Constituents + Fundamental）按公司去重保留 SPY 权重更大的股类；每月初以过去 252 日标准化价格 $SSD=\sum(\tilde P^A_t-\tilde P^B_t)^2$ 选最小 5 对；每日 8:00 ET 再平衡；每对单腿权重 0.15（每对合计 0.30；最多 5 对时每边共 0.75、总敞口 1.5），未用现金进 BIL（权重 $(5-n)/5$，1–3 月国债 ETF）。
- **结果**：2021-11 至 2026-11 年化复利 **5.56%**、beta **0.01**；参数扫描（2$\sigma$ 阈值 1.8–2.2、回看 8–16 个月，共 25 组；原文写阈值步长 0.2 与 25 组不自洽，25 组对应 5×5，阈值步长应为 0.1）均在**去除杠杆**下回测（收益略低于默认回测），全部正收益、beta ≤0.01；回看窗口影响远大于带宽：12 月均值 **4.0%**、10 月 **3.1%**、8 月 **2.3%**、14/16 月 **1.1%/1.0%**；2024-09 至 2025-02 的 10 月回看 5 组中 4 组因 Entergy 受数据中心电力需求推动上涨（空头腿亏损）而亏损，而 12 月回看同期全部盈利；2024 年早些时候的 14 个月回看因 CenterPoint（飓风 Beryl 后下跌）亏损。

## 摩擦与容量现实

- **四次单边交易的复合成本**：每一笔完整的配对开平仓涉及两只股票的买与卖共 **4 次单边执行**。若单边全口径成本（价差 + 冲击 + 佣金）为 10 bps，一次完整回合即消耗 **40 bps**；再加上 Do & Faff (2010) 指出的空头融券费率（常规 GC 约 40–60 bps/年，热门硬借股可达 3%–10%/年）与借券召回风险（Short Recall，往往恰好发生在价差极端扩大的最差时刻被迫平空），会直接击穿低波动大盘股对的微薄价差。
- **非同步触发与跳空滑点**：回测常假设在 $z_t$ 突破 $2.0$ 的当日收盘价瞬间按原价成交，但实盘若等待次日开盘成交（延迟 1 天），Gatev et al. (2006) 与 Do & Faff (2010) 均证实原始毛收益将**立即折损 30%–50%**（因为很大一部分短期反转发生在触发当日收盘到次日开盘的隔夜窗口）。
- **单对容量极窄**：单只配对受限于流动性较差一腿的日均成交额（ADV），机构必须将数十至上百对低相关配对组合成篮子（或升级为多因子 PCA 统计套利）才能获得可交易容量。

## 失效方式与反面证据

1. **多重检验灾难（全市场暴力筛对 = 数据挖掘）**：在 500 只股票中两两组合共有 $\binom{500}{2} = 124{,}750$ 对。即使所有价格均为独立随机游走，在 $p < 0.01$ 阈值下也会凭纯运气筛出超过 1,200 对“显著协整”的伪配对——样本内走势极度完美，样本外立刻按随机游走发散。**铁律：必须先按 GICS 四级细分行业或经济同源逻辑缩窄候选池，再用 FDR/多重检验校正筛对。**
2. **基本面永久分化与“单边发散死循环”（Structural Break）**：配对交易历史上最致命的亏损来自结构性破坏——如并购要约、财务造假、专利获批/失败、监管重罚或技术颠覆（例如传统车企 vs 新能源龙头、爆雷区域银行 vs 稳健银行）。价差从 $2\sigma$ 扩大到 $6\sigma$、$10\sigma$ 且永不回头，若盲目在 $z=3, 4$ 处“逢高加仓摊平”，单笔交易即可击穿整个账户净值。
3. **2002 年后美股简单配对交易的系统性衰减（Do & Faff, 2010）**：Do & Faff 将 Gatev 等人的样本延伸至 2009 年并计入真实佣金与融券成本后发现，美股简单距离配对交易的年化超额收益自 1990 年代的约 11% 断崖式跌落至 2002–2009 年的不足 1%（扣费后为负），核心原因包括高频统计套利基金普及、十进制化压缩价差，以及市场效率提升使发散后不收敛比例大幅上升。
4. **“协整止损悖论”与滑点侵蚀**：对均值回归策略加紧止损（如 $z=3.0$）会在正常波动尾端被反复洗出、显著拉低夏普；不加止损又面临协整破裂的无限风险。因此机构必须在**组合层面严格限制单对权重上限**（如单对风险预算 $\le 1\%$–$2\%$），并用基本面新闻/财报暂停机制配合宽止损（$z=4.0$–$4.5$）及时间止损，而非寄望于完美单对止损点。
5. **双体制复现的配对池集中风险**：QC 复现结果主要取决于当月选出的配对池（多为公用事业与公寓 REITs），换回看窗口等于换一组股票；8 个月回看仅 2.3%，且未做协整筛选/行业中性/盘中成交；不要把它当作稳定全市场 alpha。
6. **篮子配对与价差发散三因归类（practitioner 自述）**：作者把配对推广为篮子交易——选一组相关标的，每日找出相对强弱并押注收敛；价差发散主要来自三类原因：(1) 大额、愚蠢、被迫或不耐烦的交易把价格推离，较可能反转、值得交易；(2) 标的本身发生真实信息变化，较可能不会反转；(3) 比较对象选错，两者本非同质，较可能不会反转。策略只应交易第一类并规避后两类；作者称文章给出 3 个篮子案例：杠杆 ETF 与两笔商品期货篮子案例，但未披露量化回测或具体规则，文章未读，不能据此声称可盈利。

## 原始研究与文献

- Gatev, E., Goetzmann, W. N. & Rouwenhorst, K. G. (2006). *Pairs Trading: Performance of a Relative-Value Arbitrage Rule.* Review of Financial Studies, 19(3), 797–827.
- Do, B. & Faff, R. (2010). *Does Simple Pairs Trading Still Work?* Financial Analysts Journal, 66(4), 83–95.
- Krauss, C. (2017). *Statistical Arbitrage Pairs Trading Strategies: Review and Literature.* Journal of Economic Surveys, 31(2), 513–545.

## 关联卡片

[卡尔曼滤波动态对冲比率配对交易 vs 静态 OLS 协整](kalman-filter-pairs-trading.md) · [Copula 非线性统计套利](copula-pairs-trading.md) · [PCA 统计套利](pca-statistical-arbitrage.md) · [协整检验：Engle-Granger 与 Johansen](../../01-foundations/cointegration-engle-granger-johansen.md) · [Ornstein-Uhlenbeck 过程与均值回归半衰期](../../01-foundations/ornstein-uhlenbeck-half-life.md) · [Hurst 指数与方差比检验](../../01-foundations/hurst-exponent-and-variance-ratio.md) · [止损几何学与尾部成本](../../05-risk-portfolio/stop-loss-geometry-and-tail-cost.md) · [三角化统计套利：配对网络展平与单人运营经济学](triangulated-stat-arb-portfolio-of-mispriced-legs.md)
