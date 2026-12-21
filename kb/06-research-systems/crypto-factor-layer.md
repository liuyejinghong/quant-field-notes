---
id: sys-crypto-factor-layer
title: "面向 CEX 中低频研究的加密因子层设计"
domain: 06-research-systems
subdomain: factors
kind: architecture
markets: [crypto-spot, crypto-perp]
tags: [crypto, factor, funding, open-interest, liquidity, cross-sectional, data-requirements]
evidence: practitioner
sources:
  - "Liu & Tsyvinski (2021), Risks and Returns of Cryptocurrency, Review of Financial Studies 34(6):2689–2727, https://doi.org/10.1093/rfs/hhaa113"
  - "Liu, Tsyvinski & Wu (2022), Common Risk Factors in Cryptocurrency, Journal of Finance 77(2):1133–1177, https://doi.org/10.1111/jofi.13119"
  - "Schmeling, Schrimpf & Todorov (2026), Crypto Carry, Management Science 72(12):11042–11059, https://doi.org/10.1287/mnsc.2024.05069"
  - "Practitioner data-contract specification for CEX crypto-native factor families"
  - "Cross-referenced with kb/04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md (variable funding cadence)"
updated: 2026-12-21
summary: "加密量化不应机械照搬股票因子库，而应以动量、波动、流动性为主干，叠加 funding、basis、open interest 等加密原生状态变量，并严格区分方向性 Alpha 与拥挤度风控叠层。"
---

# 面向 CEX 中低频研究的加密因子层设计

> **核心判断**：对 CEX 中低频加密研究，真正的问题不是“怎么把股票几百个因子照搬过来”，而是**哪些加密原生状态变量能在扣除真实费率与流动性约束后，稳定解释时间序列或横截面收益**。

---

## 1. 学术证据：加密专属因子结构（摘要级）

以下三篇文献仅按**摘要级结论**转述：未核验正文的具体周均收益、币种数量与样本年份不写入本卡；样本结论不代表 ETF 机构化后或永续合约主导期。

| 文献 | 摘要级结论 | 工程使用边界 |
| :--- | :--- | :--- |
| **Liu & Tsyvinski (2021)**，*RFS* | 加密资产回报由加密市场专属因子驱动并可被预测；存在显著的时间序列动量效应，投资者注意力代理变量可预测加密回报 | 加密专属动量/注意力因子可作为时序主干候选，但不得引用未核验的具体收益幅度或外推为固定参数 |
| **Liu, Tsyvinski & Wu (2022)**，*JF* | 市场（market）、规模（size）、动量（momentum）三因子结构可解释横截面预期加密收益与大量异象 | 三因子是横截面定价基准骨架，不是扣费可交易净收益；具体收益数字以 [加密因子（规模、动量）](../02-strategies/crypto/crypto-cross-sectional-factors.md) 为准且原文细节未复核；不得把股票因子口径直接平移为永续多空净收益或编造周均收益数字 |
| **Schmeling, Schrimpf & Todorov (2026)**，*Management Science* | **Crypto Carry**（期货-现货价差/carry）年化可超过 40% 且随时间显著变化，反映持有高波动现货加密资产的 *inconvenience yield*；两大驱动为小型趋势追逐投资者寻求杠杆敞口的需求，以及监管与保证金摩擦导致套利资本部署受限 | **严禁**把 >40% 年化 carry 当无风险收益或可直接全额捕获；它未含执行、强平、对手方与资金费动态成本，**不等同永续单一资金费率**，也不是单一币种常态 |

---

## 2. 五大核心因子家族

1. **收益 / 动量 / 趋势（最稳健的跨市场迁移主干）**：
   - 多周期收益、均线差、突破距离、趋势持续性、残差动量（剥离 BTC 大盘 Beta 后的相对强弱）。
2. **波动率 / 路径特征（更适合做仓位缩放与体制过滤）**：
   - 已实现波动率、ATR%、上下行波动不对称、波动率的波动率（vol-of-vol）、趋势效率比。这类特征多数时候不适合单独做方向信号，但非常适合作为**波动率目标杠杆**和**风险体制开关**。
3. **流动性 / 可交易性（既是过滤器也是风控输入）**：
   - 成交额（quote/dollar volume）、成交笔数、换手持续性、成交量冲击、Amihud 非流动性。很多纸面高夏普山寨币因子一旦剔除低流动性尾部币种会瞬间消失。
4. **Funding / Basis / Open Interest（最加密原生的变量）**：
   - 资金费率水平/变化/z-score、永续相对指数/标记价基差、持仓量（OI）水平与价量/价仓背离。
   - **关键区分**：这类指标既是潜在 Alpha，但更常扮演**拥挤度（crowding）与清算崩盘风险预警**角色；其经济来源可参考 [资金费率套息 / 期现基差](../02-strategies/crypto/funding-rate-basis.md)。
5. **横截面变换原语（多币种选币必需）**：
   - 按同一时间戳做截面百分位排名（percentile rank）、截面对齐 z-score、剥离大盘后的残差排序、市场广度（breadth）与离散度（dispersion）。

---

## 3. 可执行工程规格：因子公式、动态周期与 UTC PIT 契约

### 3.1 因子公式口径

- **动量 / 残差动量**：$\text{MOM}_i^{(h)} = \ln(P_{i,t} / P_{i,t-h})$；残差动量先滚动回归 $r_{i,s} = \alpha_i + \beta_i r_{\text{mkt},s} + \varepsilon_{i,s}$，再对残差 $\varepsilon_{i,s}$ 累加或取过去 $h$ 段残差收益和 $\sum_{s=t-h+1}^{t}\varepsilon_{i,s}$。
- **资金费率 z-score**：先把每条费率按真实结算周期折成每小时费率 $f^{\text{ph}}_{i,k} = f_{i,k} / I_{i,k}$（$I_{i,k}$ 为 `funding_interval_hours`），再算 $z_{i,t} = (f^{\text{ph}}_{i,t} - \mu_{i,[t-W,t)}) / \sigma_{i,[t-W,t)}$；窗口只取 $t$ 之前已发布记录（PIT），不可用全样本均值/方差。
- **基差（Basis）**：$B_{i,t} = (F_{i,t} - S_{i,t}) / S_{i,t}$（或永续标记价相对指数价），正号表示期货升水（买现货/空期货的正 carry 方向），必须与标的计价单位对齐。
- **OI 变化**：$\Delta \text{OI}_{i,t}^{(h)} = (\text{OI}_{i,t} - \text{OI}_{i,t-h}) / \text{OI}_{i,t-h}$；OI 须明确按币本位张数还是美元名义额计量，跨币种比较前统一单位。
- **Amihud 非流动性**：$\text{ILLIQ}_{i,t} = \operatorname{mean}_{W}\left( |r_{i,s}| / \text{DV}_{i,s} \right)$，其中 $\text{DV}$ 为美元成交额；数值越高越不流动，作为过滤与容量风控输入，避免混入方向信号。
- **分母与缺失守卫**：$\sigma=0$、基期 $\text{OI}=0$、成交额为 0 或字段缺失时返回 `null/unavailable`，不得补 0 或前向填充；退市后收益按真实退市/清算价记录并保留 `delisting_time_utc`。

### 3.2 动态 `funding_interval_hours` 契约

- **严禁硬编码 8h**：交易所可在高波动期切换 `8h / 4h / 1h`（甚至其他真实结算周期），每条费率必须绑定真实结算时间戳与 `funding_interval_hours`。
- **年化口径显式标注**：若 $I$ 为小时/周期，则单条简单年化为 $r \cdot (24/I) \cdot 365$；按日累计为 $r \cdot (24/I)$。复利年化与简单年化不可混用，跨币种/跨周期 z-score 前先归一为每小时或每日等价费率。
- **历史拼接**：同一合约不同周期切换时保留逐事件记录（rate + interval），聚合时按事件实际贡献，绝不用常数周期替代历史真实资金费。

### 3.3 UTC PIT 数据契约 Schema（最低字段）

| 字段 | 类型/示例 | 约束 |
| :--- | :--- | :--- |
| `event_time_utc` | ISO-8601 UTC | 事件生效/收盘统一 UTC，禁止本地时区混入 |
| `available_time_utc` | ISO-8601 UTC | 实际公布/采集可见时间；所有 join 满足 `available_time_utc <= decision_time` |
| `symbol` / `venue` | string | 保留更名、换所、下架历史映射，禁止代码复用未标记 |
| `funding_rate` | float | 每结算周期原始费率，保留原始精度 |
| `funding_interval_hours` | 1 / 4 / 8（实际值） | 必填，禁止默认 8 填充 |
| `mark_price` / `index_price` | float | 与交易所合约规格一致，用于基差与异常校验 |
| `open_interest` + `oi_unit` | float + enum | 明确币本位张数或美元名义额 |
| `quote_volume` / `trade_count` | float / int | 与截面对齐，低价山寨币需核对单位 |
| `listing_status` / `delisting_time_utc` | enum / UTC | 保留退市与长期零成交资产，供幸存者偏差审计 |

**截面冻结**：所有横截面 rank / z-score / 中性化必须先在**同一 UTC 截面**冻结再计算；不同步币种不得混入未来信息，退市资产不得静默删除。

---

## 4. CTA 时间序列 vs 横截面多空与失效边界

- **时间序列（TSMOM / 单币趋势）**：赚单边大趋势与波动扩张的钱，对 BTC/ETH 主流币容量大；
- **横截面（CS 排序多空）**：做多强币、做空弱币以对冲大盘 Beta，但对山寨币借币/资金费、换手摩擦与极端逼空尾部风险极度敏感。两者应分层评估，不可混用同一套止损逻辑。
- **典型失效边界**：
  1. **低流动性尾部幻觉**——剔除日均成交额排名靠后的尾部山寨币或施加真实冲击后，大量纸面高 IC 因子归零；
  2. **资金费反杀**——横截面空头腿在极端行情下承担负资金费率或被动态缩周期收割，毛收益为正但扣费后净亏；
  3. **无成本证伪**——仅列特征名录不做净成本与换手衰减验真，无法证明因子存在可交易 Alpha；
  4. **退市/停牌缺失污染 IC**——只保留存活币种（幸存者偏差）会把高因子值但随后暴跌退市的样本剔除，使 IC 虚高甚至符号反转（见第 5 节算例）；
  5. **周期混用污染 z-score**——把 1h/4h 费率与 8h 费率直接混合做原始值 z-score，会把结算频率差异误读为拥挤度信号。

---

## 5. 纯 Python / numpy 验算：截面变换、动态费率年化与退市缺失污染

```python
import numpy as np

def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    ra -= ra.mean(); rb -= rb.mean()
    return float((ra @ rb) / (np.linalg.norm(ra) * np.linalg.norm(rb)))

def zscore(x):
    x = np.asarray(x, dtype=float)
    return (x - x.mean()) / x.std(ddof=1)

# 1) 截面 rank / z-score / 市场 beta 中性化
factor = np.array([1., 2., 3., 4., 5., 4., 3., 2., 1., 5.])
beta = np.array([0.8, 1.0, 1.2, 1.5, 1.1, 0.9, 1.3, 1.0, 0.7, 1.6])
fwd = np.array([0.01, 0.02, 0.03, 0.05, 0.04, 0.03, 0.01, -0.01, -0.02, 0.02])
X = np.column_stack([np.ones_like(beta), beta])
resid = factor - X @ np.linalg.lstsq(X, factor, rcond=None)[0]
print("rank_pct:", np.round((np.argsort(np.argsort(factor)) + 1) / len(factor), 3))
print("zscore:", np.round(zscore(factor), 3))
print("IC raw=%.4f IC beta-neutral=%.4f" % (spearman(factor, fwd), spearman(resid, fwd)))

# 2) 缺失退市标记污染 IC：高因子值 2 币随后暴跌，幸存者样本删掉它们
factors = np.arange(1., 11.)
fwd_full = np.array([0.01, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.045, -0.35, -0.40])
delisted = np.array([False]*8 + [True, True])
print("IC survivor=%.4f IC full=%.4f" % (
    spearman(factors[~delisted], fwd_full[~delisted]), spearman(factors, fwd_full)))

# 3) 动态 funding_interval_hours 年化（8h/4h/1h）
for h, r in [(8, 0.0001), (4, 0.0001), (1, 0.0001)]:
    print("interval=%dh rate=%.4f%%/period -> daily=%.4f%% ann=%.2f%%" % (
        h, r*100, r*(24/h)*100, r*(24/h)*365*100))
iv = np.array([4., 1., 8., 1.]); raw = np.array([0.0001, 0.0001, 0.0002, 0.0003])
ph = raw / iv
zr = (raw - raw.mean()) / raw.std(ddof=1)
zp = (ph - ph.mean()) / ph.std(ddof=1)
print("z(raw):", np.round(zr, 3), "z(per-hour):", np.round(zp, 3))
print("sum_raw=%.4f sum_perhour*interval=%.4f" % (raw.sum(), (ph*iv).sum()))
```

实测输出：

```text
rank_pct: [0.1 0.3 0.5 0.7 0.9 0.8 0.6 0.4 0.2 1. ]
zscore: [-1.342 -0.671  0.     0.671  1.342  0.671  0.    -0.671 -1.342  1.342]
IC raw=0.7212 IC beta-neutral=0.6727
IC survivor=1.0000 IC full=0.0182
interval=8h rate=0.0100%/period -> daily=0.0300% ann=10.95%
interval=4h rate=0.0100%/period -> daily=0.0600% ann=21.90%
interval=1h rate=0.0100%/period -> daily=0.2400% ann=87.60%
z(raw): [-0.783 -0.783  0.261  1.306] z(per-hour): [-0.674 -0.096 -0.674  1.443]
sum_raw=0.0007 sum_perhour*interval=0.0007
```

算例显示：幸存者样本 IC 从全样本的 **0.0182** 被抬高到 **1.0000**，证明退市标记缺失会直接伪造强因子；同样单周期 0.01% 费率在 1h 周期年化 **87.60%**、8h 周期仅 **10.95%**（相差 8 倍），硬编码 8h 会系统性低估短周期费率；归一前后 `sum_perhour*interval` 与 `sum_raw` 守恒（0.0007）。

---

## 关联卡片

- [加密因子（规模、动量）](../02-strategies/crypto/crypto-cross-sectional-factors.md)
- [资金费率套息 / 期现基差](../02-strategies/crypto/funding-rate-basis.md)
- [横截面因子检验：分层组合排序、Fama-MacBeth 两步回归与 Shanken 修正](../01-foundations/cross-sectional-factor-testing-quantile-sort-and-fama-macbeth.md)
- [因子预处理、再标准化与中性化流水线：Qlib / AlphaLens 实现对照与顺序陷阱](../09-indicators-factors/factor-preprocessing-neutralization-and-composite-pipeline.md)
- [Qlib 方法论深度评析与加密市场迁移](qlib-methodology-and-crypto-migration.md)
- [零到一交易系统装配蓝图：Reuse / Buy / Own 三分红线、四赛道最小栈与渐进交付门禁](zero-to-one-trading-system-blueprint.md)
- [永续合约引擎黑盒：资金费率、标记价算法、清算瀑布与 ADL 机制对比](../04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md)
- [加密永续 Stat Arb 特征、IC 衰减与合成](../02-strategies/crypto/crypto-stat-arb-features-ic-decay-and-combination.md)
