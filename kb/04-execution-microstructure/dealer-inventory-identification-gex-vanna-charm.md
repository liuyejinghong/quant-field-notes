---
id: exec-dealer-inventory-identification-gex-vanna-charm
title: "期权做市商持仓识别：Total OI 启发式、Signed Open-Close 与 GEX / Vanna / Charm 实证边界"
domain: 04-execution-microstructure
subdomain: options-clearing
kind: concept
markets: [options, equities, futures, crypto-options]
tags: [gex, gamma-flip, dealer-inventory, vanna, charm, open-close, gamma-fragility, meme-squeeze]
evidence: empirical
sources:
  - "Gârleanu, N., Pedersen, L. H. & Poteshman, A. M. (2009), Demand-Based Option Pricing, Review of Financial Studies 22(10), pp. 4259-4299, DOI 10.1093/rfs/hhp005."
  - "Barbon, A. & Buraschi, A. (2021), Gamma Fragility, Working Paper, SSRN 3725454 (abarbon.com / unisg.ch)."
  - "SEC (2021-10), Staff Report on Equity and Options Market Structure Conditions in Early 2021 (sec.gov)."
  - "Glosten, L. R., Mitts, J., Battalio, R., Brogaard, J., Cain, M. & Kochuba, B. (2022-02), Academic Critique of the SEC's GameStop Report, CLS Blue Sky Blog (columbia.edu)."
  - "rs-monographs/0dte-options-gex-python (Dual License: Code MIT / Editorial ARR), audited scripts/zero-gamma-flip-level-calculation.py & scripts/dealer-gamma-exposure-gex-formula-units.py."
  - "itsfabtrading/Gex-Multi (Apache-2.0), audited gamma_exposure.py."
  - "SqueezeMetrics (2016-03, rev. 2017-12), Gamma Exposure (GEX): Quantifying hedge rebalancing in SPX options, white paper, https://squeezemetrics.com/download/white_paper.pdf (vendor white paper, non-peer-reviewed)."
  - "SpotGamma (2026-03-03, rev. 2026-12-01), Gamma Exposure (GEX), https://spotgamma.com/gamma-exposure-gex ; SpotGamma support, GEX (Gamma Exposure) Explained, https://support.spotgamma.com/hc/en-us/articles/15214161607827-GEX-Gamma-Exposure-Explained-What-It-Is-and-How-SpotGamma-Uses-It — proprietary TRACE commercial sell-side vendor, methodology statements only; formula cited from pillar page only; support page formula omits ×0.01 (100× discrepancy) and its sign section is self-contradictory, not adopted."
  - "X post @spotgamma (2026-12-03, https://x.com/spotgamma/status/2128293291263176988) — unverified social capture, levels not verified."
  - "QuantDaddy / I ♡ VOL (2026-10-24), Negative Gamma, Bigger Moves: 24 Years of SPX Dealer Gamma, https://ilovevol.app/blog/negative-gamma-bigger-moves (vendor self-study on own data, not peer-reviewed)."
  - "Buis, B., Pieterse-Bloem, M., Verschoor, W. F. C. & Zwinkels, R. C. J. (2024), Gamma positioning and market quality, Journal of Economic Dynamics and Control 164, Article 104880, DOI 10.1016/j.jedc.2024.104880 (simulation)."
updated: 2026-12-19
summary: "做市商正负 Gamma 方向取决于真实净库存而非 Total OI。公开 GEX 硬编码 Call=+1、Put=-1，在散户追涨买 Call 或 0DTE 卖波潮中会反转符号；开源脚本常冻结平坦 IV 求 Flip，Vanna/Charm 叙事仍缺顶刊独立证实。"
---

# 期权做市商持仓识别：Total OI 启发式、Signed Open-Close 与 GEX / Vanna / Charm 实证边界

> **核心判断**：同一根下跌 K 线，期权做市商**净负 Gamma** 时越跌越卖（放大趋势），**净正 Gamma** 时越跌越买（压制波动）——但决定买卖方向的不是期权链的“总未平仓量（Total OI）”，而是**带符号的做市商净库存 $N_k$**。公开免费的 GEX 图表把不可见的交易方向硬编码成经验假设，当市场流向反转时，它给出的“阻力墙 / 崩盘线”会直接指反。

---

## 1. 带符号库存下的精确 Delta 对冲流分解

设标的现价为 $S$（USD/股或指数点），第 $k$ 张期权合约（行权价 $K_k$、到期 $T_k$、隐含波动率 $\sigma_k$、合约乘数 $M_k$，美股标准为 $100$）的**做市商真实带符号净持仓张数**为 $N_k \in \mathbb{Z}$（净多头 $N_k > 0$，净空头 $N_k < 0$）。组合总 Delta（单位：股或指数单位）为 $\Delta_{\text{port}} = \sum_k N_k M_k \Delta_k(S, \sigma_k, t)$。

当市场在 $\Delta t$ 内发生现货变动 $\Delta S$ 与隐含波动率变动 $\Delta\sigma_k$ 时，做市商维持 Delta 中性所需执行的**现货/期货美元名义对冲流**（正值买入、负值卖出）为一阶展开取负号：

$$
\text{HedgeFlow}_{\text{USD}} = -S\,\Delta(\Delta_{\text{port}}) \approx -S\sum_k N_k M_k \Big[\underbrace{\Gamma_k\,\Delta S}_{\text{Gamma 流}} + \underbrace{\text{Vanna}_k\,\Delta\sigma_k}_{\text{Vanna 流}} + \underbrace{\text{Charm}_k\,\Delta t}_{\text{Charm 流}} + \underbrace{\text{Vanna}_k\frac{\partial\sigma_k}{\partial S}\,\Delta S}_{\text{曲面联动项}}\Big]
$$

其中 $\Delta\sigma_k$ 为固定 $S$ 下的外生冲击，避免与 $\text{Vanna}_k\frac{\partial\sigma_k}{\partial S}\Delta S$ 曲面联动项重复计入 Vanna。

**量纲与符号数值校验**（标准 BSM，无跳空）：
- $\Gamma_k = \partial\Delta_k/\partial S$（单位：$\text{USD}^{-1}$）；当做市商净多 Gamma 时，上涨 $\Delta S > 0$ 对应 $\text{HedgeFlow}_{\text{USD}} < 0$（涨卖跌买）。
- $\text{Vanna}_k = \partial\Delta_k/\partial\sigma_k = -e^{-qT}\phi(d_1)d_2/\sigma_k$（每单位年化波动率小数）；取 $S=5000$、下行虚值 Put 行权价 $K=4750$、$T=30/252$、$r=4\%$、$q=1.5\%$、$\sigma=20\%$，得 $d_1 \approx 0.8209$、$d_2 \approx 0.7519 > 0$，经公式前负号得解析与中心差分 $\text{Vanna} = -1.0689$（**下行虚值 Put 通常满足 $d_2 > 0$，故 Vanna 为负；若深实值 Put 或高行权价 Call 使 $d_2 < 0$，Vanna 才转为正**）。若做市商**净空 `1,000` 张**该 Put（$N_k = -1000, M_k = 100$），发生 IV Crush $\Delta\sigma = -0.05$（波动率跌 5 点）：
  - 线性近似对冲流：$-5000 \times (-1000)(100)(-1.0689)(-0.05) = +26.72\text{M USD}$（买回期货）；
  - 精确 Delta 重算校验：Put Delta 由 $-0.2055$ 升至 $-0.1411$（$\Delta\Delta_P = +0.0644$），故做市商精确买入 $-5000 \times (-1000)(100)(+0.0644) = +32.21\text{M USD}$ 期货；
  - 方向翻转警告：**若下跌伴随 IV 飙升（$\Delta\sigma > 0$）**，同一净空 OTM Put 账本的 Vanna 流变成**负值（卖期货）**，与负 Gamma 同向砸盘而非“托盘”。
- $\text{Charm}_k = \partial\Delta_k/\partial t = -\partial\Delta_k/\partial\tau$，其与 Speed 的无分红 PDE 精确抵消恒等式详见 [SPX 0DTE 微结构](../02-strategies/options-volatility/spx-0dte-microstructure-and-dealer-hedging-flows.md)。

**有效波动率反馈直觉**：如 Barbon & Buraschi (2021) 刻画的 Gamma 脆弱性渠道，做市商净负 Gamma 在底层流动性越差时通过顺势对冲放大日内动量、波动率与闪崩风险，而净正 Gamma 则促成日内反转——且该机制**独立于信息摩擦与融资流动性摩擦**。

---

## 2. GEX 与 Gamma Flip Point：单位约定与开源源码实读审计

### 2.1 真实带符号口径 vs 朴素 OI 启发式口径

每 1% 现货变动触发的美元对冲名义额（单位：USD / 1% move）为：

$$
\text{GEX}_{1\%}^{\text{true}}(S) = \sum_k N_k^{\text{dealer}}\,M_k\,\Gamma_k(S,K_k,T_k,\sigma_k)\,S^2\cdot 0.01
$$

算术锚点：取 $S = K = 5000$、$T = 1/252$、$r = 5\%$、$q = 1.5\%$、$\sigma = 16\%$、$M = 100$，做市商净多 `1,000` 张 1 日平值期权对应 $\text{GEX}_{1\%}^{\text{true}} = +197.86\text{M USD}$ / 1% 波动（即标的上涨 `+1%` 时需逆势**卖出**同等名义额，与前文对冲流符号一致），折合 E-mini S&P 500 期货（乘数 `50`）约 **`791.4` 手** ES。

由于公开行情只提供非负总持仓量 $\text{OI}_k \ge 0$，**Naïve OI 启发式**人为硬编码“客户卖 Call、买 Put”，强行写为：

$$
\text{GEX}_{1\%}^{\text{naive}}(S) = \sum_i \Gamma_i(S)\,M_i\,S^2\cdot 0.01\cdot(\text{OI}_{C,i}-\text{OI}_{P,i})
$$

Call 与 Put 多头自身的 $\Gamma$ **恒为正**，公式里的负号纯粹来自经验假设。**Zero-Gamma Flip** 即满足 $\text{GEX}_{1\%}(S_{\text{flip}}) = 0$ 的标的价位根。

**SqueezeMetrics 原始白皮书口径**（2016-03，rev. 2017-12；供应商白皮书，非同行评审）：将 Call 与 Put 的 Gamma 敞口分别写为

$$\text{Call GEX}=\Gamma\cdot \text{OI}\cdot100,\qquad \text{Put GEX}=\Gamma\cdot \text{OI}\cdot(-100)$$

并对所有行权价与到期日求和，SPX 以美元计价；折算成每 1% 变动的美元量纲为 $\Gamma\cdot \text{OI}\cdot100\cdot S^2\cdot 0.01$（此为卡片量纲折算，非白皮书原文公式）。白皮书明确列出四条核心假设：① 所有成交期权都由 Delta 对冲者承接；② Call 由投资者卖出、做市商买入（备兑开仓/领口等供给）；③ Put 由投资者买入、做市商卖出（保护性看跌与偏斜需求）；④ 做市商精确对冲至期权 Delta，忽略真实对冲带宽。这四条是模型假设而非经验事实；白皮书**引用 Cboe 历史统计**（预测未来 30 日 RV 相关性 `0.75`、与上月 RV `0.85`）；其四分位 1 日标准差 **0.55% vs 0.85%** 对应 **GEX 最高 vs 次高四分位**（不是 VIX 四分位，也不是最高 vs 最低四分位；VIX 最低/次低四分位为 `0.51% vs 0.66%`），仅作历史参考，非 2016/2017 年测度，也不能当作当前 SPX 证据。

### 2.2 开源 GEX 仓库源码审计

| 仓库 / 许可证 | 实读文件与具体实现 | 审计发现（机制与隐患） |
| :--- | :--- | :--- |
| `rs-monographs/0dte-options-gex-python`（双许可：代码 MIT / 文案 ARR） | `scripts/zero-gamma-flip-level-calculation.py` 与 `dealer-gamma-exposure-gex-formula-units.py` | ① 两脚本均采用朴素 `call_oi - put_oi` 启发式，无签名持仓入口；② 双行权价**示意基准**（$K_1=95$ 配 `6,000` 张 Put，$K_2=105$ 配 `4,000` 张 Call，$T=5/252$，$\sigma=0.20$，$r=q=0$）解析解与 `brentq` 数值根均落在 $S_{\text{flip}} \approx 100.1568$，但脚本将 $\sigma$ **冻结为平坦常数 `0.20`**，未在假想现价移动时重算隐含偏斜曲面 $\sigma(S')$。 |
| `itsfabtrading/Gex-Multi`（Apache-2.0） | `gamma_exposure.py` | 硬编码 `option_chain_long.loc[idx_puts,'gammaExposure'] *= -1`，同样属于无签名 Total OI 启发式；在日内高散户买 Call 或指数卖 Put 场景下符号将整体翻转。 |

---

## 3. 公开 GEX 口径谱系与正反证据对照

### 3.1 朴素 OI、Signed Open-Close 与 SpotGamma TRACE

公开未平仓量（OI）是前一交易日收盘后的静态快照，不含当日开平仓与买卖方向；朴素 GEX 只能按“客户卖 Call、买 Put”的约定给 Call 赋正号、Put 赋负号。SpotGamma 为 TRACE 商业卖方立场；其官方方法论称，TRACE 口径在公开 OI 之外加入专有的 Options Inventory Model 与日内成交流（含 0DTE），并按 $\text{Dollar GEX}_{1\%}=\Gamma\cdot\text{modeled dealer position}\cdot\text{multiplier}\cdot S^2\cdot 0.01$ 计算。该模型不可审计，只能引用其方法论陈述；其 support 页公式缺 $\times 0.01$（与 pillar 页差 100 倍）且符号段自相矛盾，本卡不采用，公式仅引 pillar 页。其官方示例为：\$200 股票、Gamma 0.02、做多 1,000 张、乘数 100，对应每 1% 变动 \$800,000。关键语义是：**做多 Call 与做多 Put 的 Gamma 都为正，做空 Call 与做空 Put 的 Gamma 都为负；Call 正、Put 负只是库存符号假设**，不是期权数学（三层语义见 [Gamma 入门](../01-foundations/gamma-positive-negative-primer.md)）。SpotGamma 还强调零 Gamma 会随假想现价重新计算，GEX 描述的是波动率与市场结构而非方向。社媒流传的两种口径零伽马点位差异（`7,357` vs `7,500`）仅属未核验社媒示意，不可复现，也不作为事实引用。

### 3.2 QuantDaddy / I ♡ VOL：24 年朴素 GEX 证据（供应方自有数据一手自测，未同行评审）

QuantDaddy / I ♡ VOL（2026-10-24）用 2002-02-08 至 2026-10-23 的日频 SPX 收盘期权链，按“做市商多 Call、空 Put”的朴素假设计算净 GEX 占毛 Gamma 的比例。其报告称：

- 3,404 个正 GEX 交易日的次日年化波动均值为 **11.9%**，2,801 个负 GEX 交易日为 **25.1%**（约 2.11 倍）；
- 次日涨跌幅超过 $\pm2\%$ 的频率为 **2.3%** vs **13.4%**（下跌 1.6%→7.1%，上涨 0.7%→6.3%，约 5.83 倍，原文标题取整为 **5.9×**）；
- 分位两端次日波动为 **36.9%** vs **7.8%**（约 4.73 倍）；
- 反直觉警示：负 GEX 次日平均年化收益为 **12.0%**，反而高于正 GEX 的 **4.5%**——大波动不等于看跌；
- 体制聚集：2008 年全年为负 GEX、最长连续 **217** 个交易日为负，2022 年约 **82%** 交易日为负；
- 作者还报告 VIX 分层（VIX<15 时 8% vs 12%，VIX 20–25 时 15% vs 20%）、预测**未来 5 日**对数已实现波动率的 $R^2$ 从 0.511 升至 0.545/0.567，以及 1 日方差卖方按 GEX 过滤的示意（每日 0.33bp/日、Sharpe 1.2、最大回撤 -542bp；仅 GEX≥0 时 0.32bp/日、Sharpe 5.0、最大回撤 -34bp；VIX<18 时 0.22bp/日、Sharpe 5.0、最大回撤 -20bp）。

证据折价：该文为数据供应方自有数据的一手自测，未同行评审，采用朴素 OI 符号假设、未经独立复核、未计交易成本与期限结构，且用 30 日 VIX 对照 1 日已实现波动存在期限错配；绝对 Sharpe 高估，不能当作可交易 Alpha 外推。

### 3.3 Buis 等（2024）：零智能订单簿模拟的因果机制隔离

Buis、Pieterse-Bloem、Verschoor & Zwinkels（2024，*Journal of Economic Dynamics and Control* 164，104880）用零智能订单簿模拟研究 Gamma 仓位与市场质量：单一动态对冲者滚动持有常青平值跨式，Gamma 仓位范围为 $[-80, 80]$ 张合约，参数为 $N=100$ 条路径、$T=20$ 个交易日、$H=10$ 个区间、$Q=4$ 个子区间。结果：

- 常态下负 Gamma 流动性反而更好（买卖价差 **0.403 vs 0.681**，LOS **2.534 vs 1.892**）；仅在压力情景下负 Gamma 才耗尽流动性并提高市场失败概率，正 Gamma 则降低波动、维持流动性（防止市场失败）；
- 价格发现总体随 $|\Gamma|$ 仓位增大而变差，但在无新闻基准（表 A1）下正 Gamma 反而改善价格发现；
- 非正 Gamma 首次穿越需 11–12 个子区间，而正 Gamma 下最长可达 53 个子区间；
- 冲击自相关从无对冲基线的 **-0.254** 变为负 Gamma 的 **+0.091**、正 Gamma 的 **-0.347**；
- 订单簿挂单量在 +80 张多头时增加 **+205%**；在 $-80$ 张时，未失败路径上平均挂单量更高（**+137%**）；正 Gamma 在即时性需求参数 $i=0.4$（市价单占比）下也能避免失败。

该文是模拟研究而非真实 SPX 实证，不能把模拟幅度直接外推到真实市场；参数与设定必须与结论一并引用。政策含义是引导净 Gamma 可能改善市场质量。

---

## 4. 如何识别真实库存：Signed Open-Close 与 2021 GME 争议

- **学术基准（Gârleanu, Pedersen & Poteshman, 2009 *RFS*）**：使用带交易方方向标签的签名持仓数据建立需求驱动期权定价模型，证实终端客户需求压力通过做市商**不可完全对冲的方差/协方差**进入定价核，系统性塑造指数与个股期权的昂贵度与 Skew。该文样本早于 0DTE 与免佣散户期权时代，**不可僵化外推为“2020s 个股做市商永远净多 Gamma”**。
- **交易所签名数据边界**：真实库存重构需依赖区分客户 / 专业客户 / 自营 / 经纪商 / 做市商身份与开平仓方向的 **Signed Open-Close 数据**（逐笔累加至到期清零）。但 SPX 等单一交易所独家品种覆盖度高，而 **SPY 与个股分散在十余家美股期权交易所**——只买单所 Open-Close 无法看见跨所另一腿对冲，依然会产生错误净库存。
- **跨市场对比（加密期权与低透明市场）**：主流加密期权交易所通常不披露监管级账户分类 Open-Close 报告，公开看板只能靠逐笔主动成交方向（Aggressor Side）近似累加，容易把客户间撮合或做市商主动吃单误记为被动库存变化。
- **监管级数据下仍存在口径争议（2021 GME 案例）**：SEC (2021-10) Staff Report 结论认为 2021 年 1 月 GME 暴涨主要由散户情绪与买入推动，而非传统空头挤压或 Gamma Squeeze；但 Glosten、Mitts、Battalio、Brogaard、Cain & Kochuba (2022-02) 委员会在 CLS Blue Sky Blog 反驳称，SEC 报告低估了借券回补量，且评估 Gamma/Delta Squeeze 时**必须同时纳入 Put 与 Call 两侧做市商的 Delta 对冲流**。这证明：即便拥有监管全量数据，库存归因仍高度依赖口径与净额边界。

---

## 5. 失效边界与反面证据

1. **Naïve GEX 系统性符号反转**：散户追涨狂买 Call（高动量科技股 / Meme 股）时做市商实为 Short Call（负 Gamma 加速区），但启发式公式仍标为“正 Gamma Call Wall 阻力”；指数端客户净卖 Put / 0DTE 双边平衡流时同理会将支撑误标为崩盘区。
2. **冻结平坦 IV 求 Gamma Flip**：真实股指偏斜显著向下倾斜；在假想现价 $S'$ 下不更新 $\sigma(S')$ 会系统性偏移 Gamma Flip 根的位置。
3. **假设做市商“每跳必瞬时对冲”**：真实交易台普遍采用容忍带、跨期限净额抵消与策略性择时对冲（事件先后顺序为：终端客户下单 → 做市商建库存 → 现价/IV/时间变动 → 做市商权衡滑点与库存风险择时对冲），并非每 1 美分就机械扫单。
4. **Vanna / Charm 社媒叙事缺乏顶刊独立因果证实**：现有核心顶刊实证（Gârleanu et al. 2009）与工作论文（Barbon & Buraschi 2021，working paper，SSRN 3725454）聚焦需求压力与 Gamma 对冲流；剥离常规月末再平衡与宏观事件日历后的“每日固定 Vanna/Charm 必买 X 亿美元”说法缺乏大样本同行评审 $t$ 检验支撑，常态下也易被期货/ETF 大额流动性淹没。
5. **用单一静态 Gamma 指标做方向择时**：即使真实净 Gamma 为负，它刻画的是**波动放大倾向与自相关符号**，而非“必然下跌或必然上涨”；忽视基本面与流动性深度直接押注方向极易在逼空或震荡中受损。

---

## 关联卡片

- [Gamma 入门：从期权希腊字母到做市商正负 Gamma 的三层语义](../01-foundations/gamma-positive-negative-primer.md)
- [SPX 0DTE 微结构：VIX1D 时钟、到期奇异性与做市商对冲流](../02-strategies/options-volatility/spx-0dte-microstructure-and-dealer-hedging-flows.md)
- [波动率曲面无套利、远期方差、VVIX 与做市商 Gamma 流向](../02-strategies/options-volatility/vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)
- [动态对冲的影子希腊字母：曲面动态、Vanna-Volga 与已实现波动率估计器](../02-strategies/options-volatility/dynamic-hedging-shadow-greeks-and-rv-estimators.md)
- [自动赎回 / 雪球结构化产品的交易商对冲流与跨市场踩踏](../02-strategies/options-volatility/autocallable-snowball-dealer-hedging-and-crashes.md)
- [系统化期权供给端：JHEQX 季度 Collar 展期、Covered-Call 与 Buffer ETF](../02-strategies/options-volatility/systematic-option-supply-jheqx-collar-and-covered-call-etfs.md)
- [跨族群规则化资金流同步耦合与联合去杠杆反应函数](systematic-cohorts-coupled-flows-and-deleveraging.md)
- [宏观日历与期权结构事件：Pre-FOMC 漂移衰减、CPI/NFP 波动率塌缩与 OpEx 钉扎](../02-strategies/multi-asset/macro-calendar-fomc-cpi-opex.md)
- [期权实盘清算与爆仓防坑：OCC 自动行权、Pin Risk 与结算](options-exercise-assignment-pin-risk-and-settlement.md)
