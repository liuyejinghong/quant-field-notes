---
id: exec-combinatorial-prediction-market-arbitrage
title: "组合预测市场套利：边际多面体、Bregman 投影与 Polymarket 链上实证纠偏"
domain: 04-execution-microstructure
subdomain: prediction-markets
kind: concept
markets: [prediction-markets, defi, crypto-spot]
tags: [prediction-markets, polymarket, combinatorial-arbitrage, marginal-polytope, integer-programming, bregman-projection, frank-wolfe, lmsr, clob]
evidence: peer-reviewed
sources:
  - "Kroer, C., Dudík, M., Lahaie, S., & Balakrishnan, S. (2016). Arbitrage-Free Combinatorial Market Making via Integer Programming. Proceedings of the 17th ACM Conference on Economics and Computation (EC '16), 161–178 (arXiv:1606.02825)."
  - "Saguillo, O., Ghafouri, V., Kiffer, L., & Suárez-Tangil, G. (2025). Unravelling the Probabilistic Forest: Arbitrage in Prediction Markets. AFT 2025 (arXiv:2508.03474)."
updated: 2026-12-13
summary: "组合预测市场的无套利价格须落在由整数规划刻画的边际多面体内；Bregman/KL 投影仅严格适用于 LMSR 等平滑成本函数 AMM，而 Polymarket 实为 CLOB 订单簿，且 AFT 2025 约 4,000 万美元套利估算含 1 小时滚动窗与零费率口径。"
---

# 组合预测市场套利：边际多面体、Bregman 投影与 Polymarket 链上实证纠偏

> **核心判断**：跨合约组合套利的数理基础是用**整数规划约束**刻画合法结果构成的**边际多面体**（避免 $2^n$ 暴力枚举），但必须严格区分两种撮合体制——**Bregman 投影（KL 散度）+ Frank–Wolfe** 是针对 **LMSR 成本函数做市商（AMM）** 的凸优化解法（Kroer et al., 2016），而 **Polymarket 运行的是混合去中心化 CLOB 订单簿**（线性逐档深度 + 非原子撮合），并不存在 LMSR 池。社媒热传的“Polymarket = LMSR + Bregman 投影赚 4,000 万美元”系将两篇论文硬行嫁接，且实证统计本身包含 950 区块（约 1 小时）归因窗口与 2024–2025 零手续费前提。

---

## 1. 边际多面体与整数规划无套利条件

设有 $n$ 个二元事件合约，每个合法联合结局对应一个支付向量 $\mathbf{z} \in \mathcal{Z} \subseteq \{0, 1\}^n$。当事件数量较大时（例如 2010 年 NCAA 篮球锦标赛 63 场比赛对应 $2^{63}$ 种可能对阵结果），暴力枚举所有联合状态在计算上不可行；Kroer, Dudík, Lahaie & Balakrishnan (2016) 指出，在保持做市商补贴有界的前提下维持组合市场无套利在最坏情况下为 `#P-hard`。

解决路径是用**整数线性约束**直接定义合法结果集合，而非显式枚举：

$$\mathcal{Z} = \left\{ \mathbf{z} \in \{0, 1\}^n : A\mathbf{z} \le \mathbf{b} \right\}, \qquad \mathcal{M} = \operatorname{conv}(\mathcal{Z})$$

其中 $\mathcal{M}$ 称为**边际多面体（Marginal Polytope）**，即所有合法概率分布在证券支付向量上的期望集合。无摩擦下，市场价格向量 $\boldsymbol{\mu} \in \mathbb{R}^n$ 不存在严格正收益组合套利，当且仅当 $\boldsymbol{\mu} \in \mathcal{M}$。

### 数值验核：子集蕴含约束（$A \subset B$）

设合约 $A$ 为“某候选人胜选且领先 $\ge 5\%$”，合约 $B$ 为“该候选人胜选”。逻辑蕴含要求 $z_A \le z_B$，合法支付集合仅有 3 个顶点：$\mathcal{Z} = \{(0, 0), (0, 1), (1, 1)\}$，故无套利区域为 $\mathcal{M} = \{(\mu_A, \mu_B) \in [0, 1]^2 : \mu_A \le \mu_B\}$。

假设盘口报价 $\mu_A = 0.42 > \mu_B = 0.35$，明显落于 $\mathcal{M}$ 外。构造组合交易：买入 1 份 `No_A`（成本 $1 - 0.42 = 0.58$）并买入 1 份 `Yes_B`（成本 $0.35$），总投入 \$0.93（等价净头寸 $\boldsymbol{\delta} = (-1, +1)$）：

| 合法结局 $(z_A, z_B)$ | `No_A` 兑付 | `Yes_B` 兑付 | 净盈亏（扣 \$0.93 成本） |
| :--- | :---: | :---: | :---: |
| $(0, 0)$：未胜选 | \$1.00 | \$0.00 | +\$0.07 |
| $(0, 1)$：小胜（$< 5\%$） | \$1.00 | \$1.00 | +\$1.07 |
| $(1, 1)$：大胜（$\ge 5\%$） | \$0.00 | \$1.00 | +\$0.07 |

在任意合法结局下最低锁定利润为 $\mu_A - \mu_B = 0.07$ 美元，并在中间态 $(0, 1)$ 额外获得 +\$1.00 正凸性兑付。

---

## 2. AMM（LMSR + Bregman 投影）与 CLOB 的机制分界

### 2.1 成本函数做市商下的 Bregman 投影与 Frank–Wolfe（Kroer et al., 2016）

在基于凸成本函数 $C(\boldsymbol{\theta})$ 的组合自动做市商（如 LMSR，$C(\boldsymbol{\theta}) = b \ln \sum_{\mathbf{z} \in \mathcal{Z}} e^{\boldsymbol{\theta}^\top \mathbf{z} / b}$）中，设 $R(\boldsymbol{\mu}) = C^*(\boldsymbol{\mu})$ 为其凸共轭函数，对应 **Bregman 散度**为：

$$D_R(\boldsymbol{\mu} \,\|\, \boldsymbol{\mu}_0) = R(\boldsymbol{\mu}) - R(\boldsymbol{\mu}_0) - \nabla R(\boldsymbol{\mu}_0)^\top (\boldsymbol{\mu} - \boldsymbol{\mu}_0)$$

对于单单纯形上的 LMSR，$R$ 为负熵标量倍，Bregman 散度退化为 **KL 散度**，天然在极端价格（接近 `0` 或 `1`）附近赋予比欧氏距离更高的曲率权重。Kroer et al. (2016) 的核心算法架构（**FWMM**，对照线性约束做市商 **LCMM**）是：

1. 将“把存在套利的组合价格投影回 $\mathcal{M}$”表述为 $\min_{\boldsymbol{\mu} \in \mathcal{M}} D_R(\boldsymbol{\mu} \,\|\, \boldsymbol{\mu}_0)$；
2. 采用 **Frank–Wolfe（条件梯度）** 变体迭代维护少量活跃顶点集合，每轮只调用一次**整数规划（IP）求解器**作为线性最小化 Oracle（$\arg\min_{\mathbf{z} \in \mathcal{Z}} \mathbf{g}_t^\top \mathbf{z}$），从而在 $2^{63}$ 规模的 2010 年 NCAA 锦标赛数据上避免显式枚举全部状态；
3. 当坐标趋近边界 `0` 或 `1` 时，负熵梯度趋向发散，工程上须借助边界收缩或障碍正则化的条件梯度（Frank–Wolfe）变体保证步长稳定。

### 2.2 为什么不能把 LMSR Bregman 投影直接套在 Polymarket 上

| 维度 | 成本函数 AMM（LMSR / Kroer et al., 2016） | 混合 CLOB 订单簿（Polymarket / Saguillo et al., 2025） |
| :--- | :--- | :--- |
| **价格冲击函数** | 连续、严格凸、可微的成本势函数 $C(\boldsymbol{\theta})$ | 离散逐档限价单 $(p_{i,k}, q_{i,k})$ 构成的**分段线性**成本 |
| **最优套利求解器** | Bregman / KL 投影（Frank–Wolfe + IP Oracle） | 受逐档挂单量约束的**线性规划 / 混合整数线性规划（LP/MILP）** |
| **成交原子性** | 协议池内单笔状态转移可原子化完成 | 多腿限价/吃单按序撮合，**非原子执行**，存在单腿滞留风险 |
| **核心瓶颈** | 组合状态空间维数与 IP Oracle 求解时延 | 最薄腿深度、跨腿抢跑、费用函数与预言机/措辞基差 |

在 CLOB 上强行套用 LMSR 公式会把阶梯状盘口深度错当成光滑指数曲线，既算错最优下单量，也忽略了最薄一档扫穿后的真实 VWAP 跳变。

---

## 3. Polymarket 链上实证审计（Saguillo et al., 2025）

Saguillo, Ghafouri, Kiffer & Suárez-Tangil (2025, *AFT 2025*, `arXiv:2508.03474`) 对 Polymarket 在 **2024 年 4 月 1 日至 2025 年 4 月 1 日** 期间结算的市场进行了大规模链上审计，全文均基于 Polymarket 的 **混合去中心化 CLOB** 架构（未涉及 LMSR）：

- **样本规模**：共涵盖 **17.2K 个条件**（`8.56K` 个多结局 NegRisk 条件 + `8.66K` 个单一市场条件）与 **8,600 万笔**链上成交委托；追踪实际套利提取时过滤了低于 \$2.00 的小额委托。
- **机会检出密度**：在单区块成交量加权价偏离条件 $|1 - \text{VWAP Sum}| > 0.02$ 下，共有 **7,051 个条件**（`2,628` 个 NegRisk + `4,423` 个 Single）至少出现过一次套利机会；考虑到 CLOB 多单非原子执行风险，高收益机会分析聚焦于每美元至少 \$0.05 的价差。
- **已提取金额结构分解**（论文第 7.2–7.3 节按子类口径统计的算术合计为 **\$39,692,372.19**；第 7.4 节在单笔利润阈值 $\varepsilon = 1$ 美元下按账户汇总的综合总额为 **\$39,587,585.02**，摘要四舍五入为约 **\$40M**）：

| 套利类别 | 细分子策略 | 论文实测提取额 | 占三类之和比重 |
| :--- | :--- | ---: | :--- |
| **单一条件再平衡** | 低于 \$1 买双边 \$5,899,287.43 + 高于 \$1 卖双边 \$4,682,074.77 | \$10,581,362.20 | 约 `26.66%` |
| **单市场多结局再平衡（NegRisk）** | 买全 `YES` \$11,092,286.31 + 买全 `NO` \$17,307,113.81 + 卖全 `YES` \$612,188.83 + 卖全 `NO` \$4,264.33 | \$29,015,853.28 | 约 `73.10%`（绝对主力，政治类主导） |
| **跨市场组合套利** | 2024 美国大选 13 对人工确认依赖市场中检出 5 例提取（文中列出的 4 对明细合计） | \$95,156.71 | **约 `0.24%`** |

> **口径注记**：上表三行直接取自 Saguillo et al. (2025) §7.2–§7.3 各子类原始统计（算术和 \$39,692,372.19），与 §7.4 账户级汇总口径（\$39,587,585.02，含 $\varepsilon = 1$ 美元门槛与跨策略重叠归并）相差 \$104,787.17；占比列以三类原始之和为分母（`26.66% + 73.10% + 0.24% = 100.00%`）。

- **头部集中度**：排名第 1 的地址（`0xd218e4...`）通过 `4,049` 笔交易提取了 **\$2,009,631.76**，呈现明显自动化机器人特征。
- **LLM 依赖筛查的真实精度**：作者采用 `DeepSeek-R1-Distill-Qwen-32B` 筛查 2024 美国大选 `305` 个市场构成的 `46,360` 个市场对：单 NegRisk 市场共测 `128` 个，其中 `4` 个未返回有效 JSON，其余 `124` 个有效输出中有 `101` 个通过一致性校验（有效输出通过率 **81.45%**，占全部 `128` 个市场的 `78.91%`）；跨市场配对中 `40,057` 对独立、`1,576` 对被 LLM 标为依赖（另 `353` 对无 JSON、`4,374` 对未通过合法性校验）→ 经条件过滤缩至 `374` 对 → 经人工逐字核验仅剩 **13 对**真正满足组合套利定义（`11` 对 NegRisk–NegRisk、`2` 对 NegRisk–Single；注：原论文 §5.2 在 `374` 对分项中将 NegRisk–NegRisk 印作 `4` 对，与后文人工核验出 `11` 对存在原文计数笔误），**粗筛精确率低于 1%**。

---

## 4. 失效方式、实证口径陷阱与反面证据

1. **950 区块（约 1 小时）窗口高估“无风险套利”**：Saguillo et al. (2025) §7.1 将同一 Polygon 地址在 `T = 950` 个区块（约 1 小时，覆盖 75% 委托）内成交的对手腿合并计为同一次套利。这意味着在 45 分钟内因行情变化先后买入 `YES` 与 `NO` 的做市商或方向性交易者，也会被事后记为“套利利润”——**真实承担的数十分钟方向库存风险在事后统计中被抹平了**。
2. **零费率历史样本不可外推至收费品类**：该论文明确声明分析未扣除交易费，因 2024–2025 年样本期内 Polymarket 不收逐笔交易费；但此后 Polymarket 已对部分品类引入按价格凹函数计费的 Taker 费率（`C × feeRate × p(1-p)`，见[全品类策略图谱](../02-strategies/market-microstructure/prediction-market-category-strategies-and-pricing.md)），大量 `2–5¢` 级薄边再平衡在扣费后直接转负。
3. **跨市场组合套利容量极小且 LLM 误报极高**：实证显示跨市场组合套利提取额不足总量的 `0.25%`，且 LLM 初筛从 `1,576` 对落到 `13` 对真依赖，绝大多数假阳性来自语义弱相关而非严格逻辑蕴含；无人工条款核验直接自动下单极易酿成双腿同输。
4. **社媒自造“改良凯利”公式的数学谬误**：部分二手文章流传 $f = \frac{bp - q}{b}\sqrt{p}$（$b$ 为套利收益率、$p$ 为双腿全成概率、$q = 1-p$）。该式存在两重错误：第一，它隐含假设一旦断腿就**亏损 100% 全部本金**（套用普通赔率赌局模型），而 CLOB 断腿的真实损失是平掉残腿的滑点与单腿暴露损失 $\ell$（而非满额本金）；例如取 $b = 0.05$、$p = 0.90$、$q = 0.10$ 时，其赔率项 $(0.045 - 0.10)/0.05 = -1.10 < 0$，乘以 $\sqrt{0.90}$ 后仍约 $-1.04 < 0$ 而错误否决策略，而真实的二态对数效用最大化 $\max_f [p \ln(1 + fb) + (1 - p)\ln(1 - f\ell)]$ 解为：
   $$f^* = \frac{p b - (1 - p)\ell}{b \ell}$$
   代入 $b = 0.05$、$\ell = 0.02$、$p = 0.90$ 时分子 $0.045 - 0.002 = 0.043 > 0$（解得 $f^* = 43$，无杠杆 CLOB 实际仓位上限由全额抵押资金与最薄腿深度而非凯利值封顶）；而若极端断腿损失 $\ell = 0.50$，分子 $0.045 - 0.050 = -0.005 < 0$（$f^* = -0.20 < 0$）则正确拒单。第二，额外乘以 $\sqrt{p}$ 缺乏效用推导依据，仅是无量纲启发式。
5. **非原子残腿与预言机冻结风险**：即便整数规划精确标出多市场套利组合，在 CLOB 上依次敲单仍面临最薄腿深度不足、竞争者抢跑抬价与 UMA 争议多周锁仓，具体执行签名、取整与预言机边界见[Polymarket 套利实战卡](polymarket-arbitrage-negrisk-and-oracle-risk.md)。

---

## 关联卡片

- [预测市场微结构与错价套利](prediction-markets.md)
- [Polymarket 套利实战：NegRisk 多结局荷兰账本、py-clob-client 下单签名陷阱与跨平台 / UMA 预言机风险](polymarket-arbitrage-negrisk-and-oracle-risk.md)
- [预测市场全品类策略图谱：跨市场定价公式、微观实证基准与证伪矩阵](../02-strategies/market-microstructure/prediction-market-category-strategies-and-pricing.md)
- [预测市场 CLOB 做市：三资产库存、A-S/Logit 改造与开源审计](../02-strategies/market-microstructure/prediction-market-clob-market-making.md)
- [Polymarket 实盘解剖：135 倍模拟盘幻觉](../07-postmortems-cases/case-polymarket-autopsy.md)
- [凯利公式与仓位管理](../05-risk-portfolio/kelly-criterion.md)
