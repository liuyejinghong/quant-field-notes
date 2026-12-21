---
id: strat-systematic-global-macro-macro-momentum
title: "系统宏观与宏观动量（Systematic Global Macro / Macro Momentum）"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [multi-asset, futures, fx, equities, bonds]
tags: [multi-asset, macro-momentum, global-macro, fundamental-trend, business-cycle, monetary-policy, risk-sentiment, regime]
evidence: empirical
sources:
  - "Brooks, J. (2017). *A Half Century of Macro Momentum.* AQR Capital Management White Paper, August 2017."
  - "Neville, H., Draaisma, T., Funnell, B., Harvey, C. R. & Van Hemert, O. (2021). *The Best Strategies for Inflationary Times.* Journal of Portfolio Management, 47(8), 8-37."
  - "Campbell, J. Y., Pflueger, C. & Viceira, L. M. (2020). *Macroeconomic Drivers of Bond and Equity Risks.* Journal of Political Economy, 128(8), 3148-3185."
  - "Brixton, A., Brooks, J., Hecht, P., Ilmanen, A., Maloney, T. & McQuinn, N. (2023). *A Changing Stock-Bond Correlation: Drivers and Implications.* Journal of Portfolio Management, 49(4), 64-80."
  - "Ilmanen, A. (2011). *Expected Returns: An Investor's Guide to Harvesting Market Rewards.* Wiley."
  - "Sueppel & Swandel (2026-12-12), Hierarchical machine learning for global macro trading strategies, Macrosynergy Research, https://macrosynergy.com/research/hierarchical-machine-learning-for-global-macro-trading-strategies/（primary 研究文章，非同行评审）"
updated: 2026-12-21
summary: "用商业周期（增长与通胀）、国际贸易、货币政策与风险情绪四个宏观主题替代价格趋势，在四类资产上同时建多空与方向性组合；与趋势跟踪相关性约 0.4、与分散风格溢价约 0.2，尾部互补，但全部业绩为假设性毛收益且事后偏差显著。"
---

# 系统宏观与宏观动量（Systematic Global Macro / Macro Momentum）

> **核心判断**：宏观动量交易的不是价格趋势，而是**基本面趋势**——围绕商业周期（增长与通胀预测）、国际贸易（出口加权汇率）、货币政策（前端收益率）与风险情绪（股票超额收益）四个主题追踪宏观状态变量的变化方向。它与趋势跟踪同源（都押注市场对新闻反应不足）但不同信号：一个读价格，一个读新闻本身，因此两者相关性只有约 0.4，50/50 组合的夏普高于任一单腿。它的真正价值在尾部——美股最差季度与实际收益率升幅最大的历史区间中**平均均为正收益**，能同时对冲股票与债券；代价是全部业绩为假设性毛收益、事后偏差显著，并在“基本面与价格背离”的泡沫期单独巨亏。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中高阶 | 月度调仓（主题信号按 1 年变化滚动更新） | 全球股指、G10 外汇、10 年期政府债、3 个月利率期货 |

## 核心机制与经济逻辑

趋势跟踪与宏观动量的共同前提是市场对新闻**反应不足**：新信息不是一步到位的，而是被锚定心理与机构配置流程拖成渐进过程。区别在于押注对象：

- **趋势跟踪**押注价格对新信息的消化过程，信号是过去 1–12 个月的价格变化；
- **宏观动量**直接押注基本面新闻的延续，信号是宏观状态变量本身的变化方向。

这一区别决定了三件事。第一，宏观动量的持仓可以领先价格拐点：在价格趋势还没形成时，宏观基本面已经在恶化，方向性腿可以先建仓。第二，它与趋势在拐点处互补、在趋势中段同向，因此相关性中等（约 0.4）而不是接近 1。第三，它依赖宏观数据与预测，数据修订、发布滞后与“共识预测”的可得性直接决定策略能回溯到哪一年。

四个主题覆盖四类宏观冲击：商业周期（增长与通胀预测）、国际贸易（出口加权汇率贬值）、货币政策（前端收益率变化）、风险情绪（股票市场超额收益）。每个主题都是**变化量**而不是水平值——这是刻意的：水平值需要判断“高还是低”，变化量只需要判断方向，从而避开对宏观水平的点预测，也降低了参数拟合的自由度。

## 精确信号公式与规则

### 1. 四个主题的观测变量

| 主题 | 观测变量 | 数据口径要点 |
|---|---|---|
| 商业周期（Business Cycle） | 1 年期实际 GDP 增速预测变化与 1 年期 CPI 通胀预测变化各占 50% | 1990 年起用 Consensus Economics 预测；此前用滞后一季的 OECD 已实现同比，等价于假设随机游走 |
| 国际贸易（International Trade） | 相对出口加权篮子的 1 年期汇率贬值幅度 | 贬值即“竞争力上升”，与价格动量方向相近但变量不同 |
| 货币政策（Monetary Policy） | 1 年期前端收益率变化 | 1992 年起用 2 年期收益率，此前用 Libor 及其国际等价物 |
| 风险情绪（Risk Sentiment） | 1 年期股票市场超额收益 | 股票长期均值为正，方向性组合需与扩张均值比较 |

### 2. 符号矩阵：每个“主题 × 资产类别”单元的方向

Brooks (2017) Exhibit 1 的原始符号矩阵（$+$ 表示该主题上行利好该资产，$-$ 表示利空）：

| 资产类别 | 增长↑ | 通胀↑ | 竞争力↑（1 年汇率贬值） | 政策收紧（前端收益率↑） | 风险情绪↑（1 年股票超额收益） |
|---|---|---|---|---|---|
| 股指（Equity Indices） | + | − | + | − | + |
| 外汇（Currencies） | + | + | − | + | + |
| 10 年期政府债（Gov Bonds） | − | − | − | − | − |
| 3 个月利率期货（Interest Rates） | − | − | − | − | − |

三列容易读反，必须逐列确认：

- **国际贸易列**的变量是“相对出口加权篮子的 1 年汇率贬值”，贬值等于**竞争力上升**。所以股票为正（出口更有竞争力）、外汇为负（贬值近似价格动量，本币走弱）、债券与利率期货为负（贬值降低了央行降息的压力）。
- **政策收紧**对外汇为正：前端收益率上行吸引资本流入、本币走强；对股票、债券与利率期货为负。
- **政府债与利率期货两行全为负**：所有主题的上行都通过通胀压力、实际利率上行或风险偏好上升压低固定收益价格。

### 3. 组合构造：32 个子组合、两种形态

每个“主题 × 资产类别”单元同时建两种组合，共 $4 \times 4 \times 2 = 32$ 个：

**多空（Long-Short）**：按主题分数做秩标准化，得到正负权重相抵为零的零净敞口组合（不是零总敞口）：

$$w_{i,t}^{\text{LS}} = \frac{\text{rank}(x_{i,t}) - \bar{r}}{\text{sd}(\text{rank})}, \qquad \sum_i w_{i,t}^{\text{LS}} = 0$$

随后用 3 年滚动月度风险模型把该组合缩放到 $10\%$ 年化预测波动率。

**方向性（Directional）**：先按主题分数的符号相对阈值取多空并逐市场等波动定仓得到原始权重向量 $\mathbf{u}_t$，再按滚动协方差阵 $\hat{\mathbf{\Sigma}}_t$ 将整个主题组合缩放到 $10\%$ 年化预测波动率：

$$u_{i,t}^{\text{dir}} = \frac{\text{sign}\!\left(x_{i,t} - \mu_{i,t}\right)}{\hat{\sigma}_{i,t-1}}, \qquad \mathbf{w}_{t}^{\text{dir}} = \frac{\sigma_{\text{target}}}{\sqrt{(\mathbf{u}_t^{\text{dir}})^\top \hat{\mathbf{\Sigma}}_t \mathbf{u}_t^{\text{dir}}}}\,\mathbf{u}_t^{\text{dir}}, \qquad \mu_{i,t} = \begin{cases} 0, & \text{一般情形} \\ \text{扩张均值}, & \text{1 年期股票收益} \end{cases}$$

（若仅按单市场 $1/\sqrt{N}$ 缩放而不做第二步组合协方差重缩放，在 $N$ 个正相关市场上组合波动会被放大 $\sqrt{1+(N-1)\bar{\rho}}$ 倍。）方向性组合不要求市场中性，但设计上要求**平均**中性；1 年期股票收益因长期均值为正，必须与扩张均值比较，否则方向性腿会长期单边做多股票。

最后做三层等权合成：每个资产类别内 8 个主题组合等权得到 4 个“资产类别”组合；每个主题内 8 个资产类别组合等权得到 4 个“主题”组合；32 个子组合等权得到 1 个总组合。每个子组合与三个合成组合都缩放到 $10\%$ 预测波动率，因此合成组合的波动率与目标接近（原文实现波动 $10.7\%$）。

## 组合构建、权重与执行规则

| 环节 | 做法 | 关键约束 |
|---|---|---|
| 主题度量 | 每个主题只用最朴素、最长历史的单一指标 | 复杂度换取的是拟合能力，不是预测能力；作者明确把策略定位为 proof of concept |
| 权重 | 多空腿秩标准化零净敞口；方向性腿按符号逐市场等波动 | 两种形态必须同时保留，只做一种会丢掉一半的分散化 |
| 风险缩放 | 子组合与合成组合都缩放到 $10\%$ 年化预测波动率 | 用 3 年滚动月度风险模型，避免用全样本波动率引入前视 |
| 再平衡 | 月度；主题信号按 1 年变化滚动更新 | 数据发布滞后必须按可得日对齐，不能用修订后的最终值 |
| 组合角色 | 与趋势跟踪、分散风格溢价按风险预算合成，而非替代 | 与趋势相关性约 0.4，与分散风格溢价约 0.2，分散化收益来自这两条低相关线 |

```python
import numpy as np
import pandas as pd

# 符号矩阵：行=资产类别，列=5 个细分观测变量（其中 growth 与 inflation 在商业周期主题内等权合成为单腿，见 Brooks 2017 fn. 12）
SIGN = pd.DataFrame(
    {
        "growth": {"equity": +1, "fx": +1, "bond": -1, "rate": -1},
        "inflation": {"equity": -1, "fx": +1, "bond": -1, "rate": -1},
        "competitiveness": {"equity": +1, "fx": -1, "bond": -1, "rate": -1},
        "tightening": {"equity": -1, "fx": +1, "bond": -1, "rate": -1},
        "risk_sentiment": {"equity": +1, "fx": +1, "bond": -1, "rate": -1},
    }
)

def directional_weights(score, signal_key, asset_class, vol, cov_ann, target_vol=0.10, mean_offset=0.0):
    """方向性腿：先逐市场等波动定仓，再按滚动协方差阵 cov_ann 缩放至目标波动率 target_vol。"""
    s = score.dropna()
    idx = s.index
    raw = np.sign(s - mean_offset) * SIGN.loc[asset_class, signal_key] / vol.loc[idx]
    cov_sub = cov_ann.loc[idx, idx].values
    port_vol = float(np.sqrt(raw.values @ cov_sub @ raw.values))
    return raw * (target_vol / max(port_vol, 1e-8))

def long_short_weights(score, signal_key, asset_class, cov_ann, target_vol=0.10):
    """多空腿：按信号方向秩标准化保持 sum(w) = 0（零净敞口），再按滚动协方差阵缩放至 target_vol。"""
    s = (score.dropna() * SIGN.loc[asset_class, signal_key])
    idx = s.index
    r = s.rank()
    z = (r - r.mean()) / r.std(ddof=0)
    cov_sub = cov_ann.loc[idx, idx].values
    port_vol = float(np.sqrt(z.values @ cov_sub @ z.values))
    return z * (target_vol / max(port_vol, 1e-8))
```

## 宏观 regime 骨架：通胀与股债相关性

宏观动量的收益不是均匀分布的，它集中在“基本面主导价格”的 regime 里。两个结构性事实决定它何时最有用：

1. **通胀 regime 是传统配置的坟场**：Neville et al. (2021) 用 1926 年以来 95 年、覆盖美国/英国/日本的数据，把 CPI 同比上行并突破 $5\%$ 的区间识别为通胀 regime（美国 8 段）。8 段美国通胀 regime 的平均年化实际收益为：被动股票约 $-7\%$、长期名义政府债约 $-8\%$、宽基商品约 $+14\%$（8 段全部为正）、主动跨资产趋势跟踪约 $+25\%$（8 段全部为正）。黄金在通胀冲击期实际收益强、regime 外平淡；TIPS 能保住购买力但取决于起始实际收益率；股票因子中 Quality 相对抗跌。含义很直接：通胀 regime 里名义债腿与股票腿同时失去实际购买力，只有商品与趋势/基本面型策略提供结构性正收益。
2. **股债相关性是冲击结构的函数，不是常数**：Brixton et al. (2023) 指出，股票与名义债券对增长消息的敏感度符号相反，对通胀消息的敏感度符号相同；股债相关性由两个结构驱动决定（合计解释约 $70\%$ 的美国长期变动，国际样本同样成立），即通胀波动相对增长波动的比值，以及增长与通胀的相关性。供给/滞胀冲击主导时通胀与产出缺口负相关，名义债变成有正股票 beta 的风险资产（股债正相关）；可信货币政策下的需求冲击主导时二者正相关，名义债变成负 beta 的避险资产（股债负相关，Campbell et al. 2020）。正相关时 60/40 与名义债重仓的风险平价出现“分散化赤字”——这正是宏观动量在政策收紧主题下做空债券与利率期货、做多受益货币的方向性腿价值最高的环境，完整机制与实证展开见 [风险平价](risk-parity.md)。

## 市场摩擦与数据需求

- **预测数据的 vintage 问题**：1990 年后的主题依赖 Consensus Economics 的**当时**预测，而不是修订后的终值；用终值回测等于给策略提前看答案。1990 年前用滞后一季的已实现同比替代，等价于假设预测服从随机游走，这是一次显式的口径降级，不是等价替换。
- **多国数据的可得性与起始年份**：股票数据 1970 年覆盖 10 国，瑞士 1975 年、丹麦/香港/瑞典 1980 年、新西兰 1988 年才进入；政府债 1970 年仅 4 国；利率期货最早只有美国 1987 年。因此“半个世纪”的样本在各条腿上长度不同，早期年份的组合结构也与后期不同。
- **交易成本与容量**：32 个子组合跨多国月度调仓，而原文全部收益为毛收益，未扣交易成本与费用；部分小市场（如新西兰、瑞典利率期货与股指）在大规模资金下流动性有限，实盘需按流动性约束筛选或调降换手。
- **数据需求**：多国月度 GDP 与 CPI 预测面板（含发布日）、2 年期与 3 个月利率序列、出口加权汇率篮子（权重需随贸易结构更新）、股票市场总收益指数，以及全部数据的实时可得日历。

## 学术与实证表现边界

Brooks (2017) 的样本为 1970-01 至 2016-12，全部为**假设性、未扣费与交易成本的毛收益**：

| 组合 | 年化超额收益 | 年化波动 | 夏普 | 最大回撤 |
|---|---|---|---|---|
| 宏观动量（32 子组合等权） | 13.0% | 10.7% | 1.2 | -21.6% |
| 趋势跟踪（同市场 1/3/12 月 TSMOM 等权） | 12.1% | 11.2% | 1.1 | -23.5% |
| 50/50 宏观动量 + 趋势跟踪 | 12.6% | 9.3% | 1.4 | -12.8% |
| 分散风格溢价（价值/动量/套息，纯多空） | 10.8% | 11.0% | 1.0 | -21.3% |
| 50/50 宏观动量 + 分散风格溢价 | 11.9% | 8.3% | 1.4 | -10.8% |

全样本与 S&P 500 相关性 $-0.22$、与美国 10 年期国债 $+0.03$。分十年的收益/夏普为 10.2%/0.9、16.7%/1.7、14.1%/1.4、15.4%/1.3、6.5%/0.7。资产类别与主题两条切片都贡献为正：

| 切片 | 年化超额收益 | 夏普 |
|---|---|---|
| 股指 | 8.2% | 0.7 |
| 外汇 | 6.8% | 0.6 |
| 政府债 | 5.6% | 0.5 |
| 利率期货 | 8.8% | 0.8 |
| 商业周期 | 6.2% | 0.5 |
| 国际贸易 | 6.5% | 0.6 |
| 货币政策 | 9.8% | 0.9 |
| 风险情绪 | 8.8% | 0.7 |

主题之间与资产类别之间的平均两两相关性各为 $0.1$，这是合成组合优于任一子切片的直接原因。2010–2016 十年是最弱的一段：政府债腿仅 $0.9\%$、风险情绪腿 $-1.5\%$，被外汇 $4.4\%$ 与股票 $5.1\%$ 抵消。

尾部特征比全样本更值得看。相对美股呈“微笑”：下跌市负 beta、上涨市正 beta；1970 年以来美股最差 10 个季度（美股平均 $-19.9\%$）中宏观动量平均 $+13.7\%$ 超额收益。10 次实际收益率升幅最大的上行期（实际收益率平均上行 $2.8\%$）中，宏观动量年化超额 $+12.0\%$（10 次中 8 次为正，1975 与 1998–2000 两段为负），同期美国 10 年期国债 $-14.2\%$、美股 $+11.3\%$、60/40 仅 $+1.1\%$。

与现有策略的关系：趋势跟踪与宏观动量相关性 $0.4$，50/50 把最大回撤从 $-23.5\%$ / $-21.6\%$ 压到 $-12.8\%$；两者最大的 5 段回撤互不重叠（例：1999-04 至 2000-12 宏观动量 $-22\%$ 而趋势 $+17\%$），1987-08 至 1987-11 崩盘中趋势大幅亏损而宏观动量获利。与分散风格溢价相关性 $0.2$，50/50 最大回撤 $-10.8\%$。对 DJCS 全球宏观指数（1994–2016）与 15 家最大机构（1991–2016）的六因子回归中，两者均显著暴露 S&P 500（beta $0.17$ / $0.09$）与 Barclays Global Aggregate（$0.30$ / $0.36$）；四个主题中仅货币政策在两组回归中均显著为正（$0.14$，$t = 2.6$ / $0.22$，$t = 3.8$），其余主题载荷方向不一（Top 15 回归中国际贸易显著为正 $0.11$，$t = 2.2$，而商业周期显著为负 $-0.12$，$t = -2.2$），总 $R^2$ 仅 $15.3\%$ 与 $14.1\%$。

### 与跨国分层 ML 宏观的区别

Brooks (2017) 的宏观动量是**主题策略**：4 个宏观主题 × 4 类资产 × 2 种形态（多空/方向性）= 32 个子组合，靠手工符号矩阵与等权合成，业绩为 1970–2016 的假设性毛收益。Macrosynergy 的 Sueppel 与 Swandel (2026-12-12) 则是**跨国面板 ML 方法**：18 个本币股指期货、12 个宏观概念因子、月频、数据自 2000 年起（PnL 2004–2026-11），用国家/国家组/全球三层收缩（分层 Ridge、RF、LightGBM）直接学习因子到收益的映射，不依赖手工符号矩阵。其长期 naive Sharpe 为 0.7–0.8、较单国/面板平均高约 0.6%/年，但未扣交易成本、依赖 JPMaQS 商业订阅。两者都属系统宏观，但一个是主题动量规则，一个是面板收缩 ML，不能把两者的夏普直接并列。详见 [分层机器学习全球宏观](../../06-research-systems/hierarchical-ml-global-macro.md)。

## 失效方式与反面证据

1. **假设性毛收益与事后偏差（Footnote 14）**：全文收益为 hypothetical 且 gross of fees and transaction costs，作者明确承认即使调整后回测夏普仍很可能被不可避免的事后偏差高估。任何把它当作可实现业绩的配置决策都高估了收益、低估了回撤。
2. **基本面与价格背离的泡沫期单独巨亏**：1999-04 至 2000-12，通胀预期上行与美联储收紧让宏观基本面转弱，但“非理性繁荣”把风险资产继续推高；宏观动量 $-22\%$，同期趋势跟踪 $+17\%$。这类环境里两个策略不但不互补，宏观动量还是单边亏损的那一条。
3. **口径不对等，夏普差不能当分散收益（Footnote 19）**：宏观动量同时含多空与方向性组合，而分散风格溢价是纯多空且不含个股选股风格溢价。$1.2$ 与 $1.0$ 的夏普差里混着“方向性暴露”与“资产池覆盖差异”，不能全部记作分散化红利。
4. **各腿起始年份不同（Appendix A）**：利率期货最早只有美国 1987 年，英国 1988 年、澳大利亚与欧洲 1989 年、加拿大/新西兰/瑞士 1991 年。所谓“半个世纪一致有效”，在利率期货这条腿上只覆盖约 30 年，且恰好避开了 1970 年代滞胀——而通胀 regime 正是这类策略最该被检验的环境。
5. **近年收益衰减**：2010–2016 十年收益 $6.5\%$、夏普 $0.7$，明显低于前四个十年；政府债腿与风险情绪腿同时失效时，靠外汇与股票腿才勉强维持正收益。这一衰减究竟属于低波动/零利率周期的阶段性压缩，还是策略被广泛认知后的结构性衰减，原白皮书并未下定论，配置时须按保守夏普折价预期。
6. **主题定义的主观性**：作者自己说明每个主题都用最朴素的度量，是 proof of concept；换成更复杂的度量会同时提高拟合度与挖掘风险。四个主题之外是否还有第五个主题，没有样本外答案。

## 原始研究与文献

- Brooks, J. (2017). *A Half Century of Macro Momentum.* AQR Capital Management White Paper, August 2017（白皮书，非期刊论文；收益为假设性毛收益）。
- Neville, H., Draaisma, T., Funnell, B., Harvey, C. R. & Van Hemert, O. (2021). *The Best Strategies for Inflationary Times.* Journal of Portfolio Management, 47(8), 8-37. DOI 10.3905/jpm.2021.1.274.
- Campbell, J. Y., Pflueger, C. & Viceira, L. M. (2020). *Macroeconomic Drivers of Bond and Equity Risks.* Journal of Political Economy, 128(8), 3148-3185.
- Brixton, A., Brooks, J., Hecht, P., Ilmanen, A., Maloney, T. & McQuinn, N. (2023). *A Changing Stock-Bond Correlation: Drivers and Implications.* Journal of Portfolio Management, 49(4), 64-80. DOI 10.3905/jpm.2023.1.459.
- Ilmanen, A. (2011). *Expected Returns: An Investor's Guide to Harvesting Market Rewards.* Wiley.

## 关联卡片

[时间序列动量（TSMOM）](time-series-momentum.md) · [管理期货 CTA 基金层架构](managed-futures-cta-architecture.md) · [CTA 流派分岔](cta-schools-pure-trend-vs-diversified-and-alternative-markets.md) · [跨资产套息与全球套息因子](cross-asset-carry-and-global-carry-factor.md) · [国债现券-期货基差与资金套利](treasury-cash-futures-basis-and-fi-arbitrage.md) · [外汇套息与美元套息](../currencies/fx-carry.md) · [价值 + 动量无处不在](value-and-momentum-everywhere.md) · [风险平价](risk-parity.md) · [宏观日历与期权结构事件](macro-calendar-fomc-cpi-opex.md) · [波动率管理组合](volatility-targeting.md) · [相关性崩塌与分散化失效](../../05-risk-portfolio/correlation-breakdown-and-diversification.md) · [宏观时点状态变量：双时态 Vintage 矩阵、顺序标准化与 JPMaQS 工程边界](../../06-research-systems/pit-macro-quantamental-state-variables-jpmaqs.md) · [分层机器学习全球宏观：国家/国家组/全球三层收缩](../../06-research-systems/hierarchical-ml-global-macro.md)
