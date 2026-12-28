---
id: strat-short-term-cta-stti-and-counter-trend
title: "短周期 CTA、STTI 与反趋势策略谱系：速度–换手成本悬崖、信号衰减与偏度对冲"
domain: 02-strategies
subdomain: multi-asset
kind: strategy
markets: [futures, multi-asset, crypto-perp]
tags: [short-term-cta, stti, counter-trend, mean-reversion, turnover-cost, sharpe-decay, range-expansion, nr7, skewness]
evidence: empirical
sources:
  - "Societe Generale CIB Prime Services Indices: SG Short-Term Traders Index (NEIXSTTI, holding period <10 days), SG Trend Index (NEIXCTAT), SG CTA Index (NEIXCTA), https://cib.societegenerale.com/en/prime-services-indices/"
  - "Societe Generale Prime Services & Clearing (2025-05-13), Keeping Up With The Trend-Followers: 25 Years of Trend-Following"
  - "Quantica Capital (2023-06-06), Quarterly Insights Q2 2023 (model speed sensitivity, half-life 1d to ~1000 trading days), https://quantica-capital.com/publications/pdf/2023Q2_QuanticaQuarterlyInsights.pdf"
  - "Mackic, A. / Man AHL (2023-01-04), The Need for Speed in Trend-Following Strategies, https://www.man.com/insights/need-for-speed-trend-following"
  - "Lemperiere, Y., Deremble, C., Seager, P., Potters, M. & Bouchaud, J.-P. (2014), Two Centuries of Trend Following, Journal of Investment Strategies, 3(3), 41-61, DOI: 10.21314/JOIS.2014.043"
  - "Dao, T.-L., Nguyen, T.-T., Deremble, C., Lemperiere, Y., Bouchaud, J.-P. & Potters, M. (2016/2017), Tail Protection for Long Investors: Trend Convexity at Work, arXiv:1607.02410"
  - "Boyarchenko, N., Larsen, L. C. & Whelan, P. (2023), The Overnight Drift, Review of Financial Studies / Federal Reserve Bank of New York Staff Report No. 917, https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf"
  - "Crabel, T. (1990), Day Trading with Short Term Price Patterns and Opening Range Breakout (NR4/NR7 定义来源)"
  - "Pruitt, G. (2026-07-31), The 30-Minute Breakout: A Classic Strategy Built on Simplicity (NR4/NR7 在 @NQ.D 2018-07 至 2023-07 样本未计成本下未提供可靠过滤增益), https://georgepruitt.com/"
updated: 2026-12-20
summary: "短周期 CTA 的核心矛盾不是信号不够快，而是持仓周期 H 缩短时换手成本与信号信噪比同时恶化：STTI 的 <10 日与机构口中 4 周 Fast Trend 不是同一频段，反趋势腿可平滑震荡却以负偏度威胁危机保护，必须靠硬止损与严格风险预算约束。"
---

# 短周期 CTA、STTI 与反趋势策略谱系：速度–换手成本悬崖、信号衰减与偏度对冲

> **核心判断**：把趋势做得更快不会自动得到更高夏普。平均往返持仓周期 $H$ 每缩短一档，年化单边换手近似按 $2D/H$ 上升（每次往返或翻仓包含两笔单边成交），单边成本刚性放大；与此同时极短周期的信号信噪比本身下降。SG STTI 的“短周期”定义为平均持仓小于 10 个交易日，而 Man AHL 所说的“Very Fast”仍属数周级快趋势，两者相差一个量级。反趋势（Counter-Trend）腿在震荡市提供高胜率与负相关缓冲，但它的负偏度会在真正单边危机中摧毁趋势腿的危机 Alpha，因此只能作为带硬止损的次级风险预算存在。

| 维度 | 趋势腿（短周期 Fast Trend） | 反趋势腿（Counter-Trend） |
| :--- | :--- | :--- |
| 典型经济来源 | 反应不足与趋势延续 | 过度反应后的均值回归 |
| 收益分布 | 胜率偏低、正偏度、少数大盈利 | 胜率偏高、负偏度、少数大亏损 |
| 主要成本敏感度 | 换手与滑点随 $H$ 缩短急剧上升 | 高频进出，同样受换手成本约束 |
| 危机表现 | 持续型危机中提供危机 Alpha | 无止损时在单边危机中放大左尾 |
| 组合角色 | 核心风险预算与凸性来源 | 震荡期分散器，风险预算须受限且带 $z_{\mathrm{stop}}$ |

---

## 1. 术语与速度谱系：STTI 的 `<10 日` 与 Fast Trend 的 `4 周`

机构资料里“短周期”常被混用，但定义边界差异极大。

- **SG Short-Term Traders Index（`NEIXSTTI`）**：官方追踪约 10 家最大合格短周期多元化 CTA 与全球宏观管理人（平均持仓周期小于 10 个交易日），按 **12 个月回看波动率加权**、每年 1 月 1 日重构与再平衡。对照组为 SG Trend Index（`NEIXCTAT`）与 SG CTA Index（`NEIXCTA`）。STTI 是管理人净值的不可投资聚合，含有幸存者偏差与开放募资选择偏差，不等于单一机械短周期趋势策略。
- **Man AHL 的速度分档**：Mackic (2023-01-04) 在 1995–2022 年 50 个流动期货与外汇市场（股票、债券、外汇、商品各约 25%）上比较从 Very Fast（数周级）到 Very Slow（数月级）的多档指数移动平均趋势速度，测得极快与极慢速度相关系数仅约 0.17。结论是慢速夏普更高、换手更低，但快速组合偏度更正，且在标普 500 最差五分位月份扣费后表现更好。所谓“Very Fast”在这里仍是周级趋势，不是 STTI 的 `<10 日` 短周期。
- **趋势标签下的分散度**：SG (2025-05-13) 报告显示，2024 年 SG Trend Index 成分管理人间两两平均相关系数约为 0.78，但年度收益分化区间接近 15%；SG Trend Indicator 在 2024 年初跑输 Trend Index 近 8%，6 个月滚动相关系数一度跌至 0.54。这说明速度、执行与风控的差异足以让同属趋势的管理人产生显著分散，不能把某一速度档的实证直接外推到另一档。

| 指数 / 分档 | 官方或文献口径 | 频率定位 | 解读边界 |
| :--- | :--- | :--- | :--- |
| SG `NEIXSTTI` | 平均持仓小于 10 个交易日、约 10 家合格短周期 CTA/宏观管理人，12M 波动率加权 | 短周期，含多策略与宏观 | 不可投资指数聚合，含幸存者与选择偏差 |
| SG `NEIXCTAT` | SG Trend Index | 中长周期趋势基准 | 成分管理人间执行与速度差异大 |
| SG `NEIXCTA` | SG CTA Index | 广义 CTA 基准 | 不等于纯趋势或短周期 |
| Man AHL Very Fast | 数周级 EMAC 快趋势（1995–2022，50 市场，与极慢速度相关 0.17） | 仍属于周级快趋势 | 不是 STTI 的 `<10 日` |
| Man AHL 中慢速档 | 跨数周至数月多档趋势 | 中慢速趋势 | 慢速夏普更高但危机反应更慢 |

因此，把 Man AHL 的周级快趋势风险收益特征直接套到 1–3 日策略，或把 SG STTI 的 `<10 日` 等同于“日内高频”，都是时间尺度错配。本卡把 `<10 日` 作为短周期 CTA 的主要讨论域，并在涉及周级“Very Fast”时明确标注出处。

---

## 2. 持仓周期–换手–净夏普折损方程与成本悬崖

设策略组合年化波动率目标为 $\sigma_{\mathrm{ann}}$（无量纲，如 0.10），单品种年化波动率为 $\sigma_i$（无量纲），平均单笔往返持仓周期为 $H$（交易日），每年交易日数为 $D$（传统期货约 252，加密 7×24 市场为 365），$\kappa_{\mathrm{port}} > 0$ 为组合层相对于单品种的分散/风险缩放系数（单品种为 1，低相关多品种组合在波动率目标下可大于 1）。以单边全包实现成本 $c_{\mathrm{ow}}$（手续费、佣金、半价差与冲击之和，无量纲小数，如 1 bps 为 0.0001）计，由于每次完整往返（开仓 + 平仓）或二值翻仓（$+w \to -w$）均执行 **2 笔单边成交**（$c_{\mathrm{rt}} = 2 c_{\mathrm{ow}}$），年化单边换手率与净夏普拖拽为：

$$\mathrm{TO}_{\mathrm{ann}} \approx \frac{2D}{H}\cdot\frac{\sigma_{\mathrm{ann}}}{\sigma_i}\cdot\kappa_{\mathrm{port}}, \qquad \mathrm{SR}_{\mathrm{net}} \approx \mathrm{SR}_{\mathrm{gross}} - \frac{\mathrm{TO}_{\mathrm{ann}}\,c_{\mathrm{ow}}}{\sigma_{\mathrm{ann}}} = \mathrm{SR}_{\mathrm{gross}} - \frac{2 D\,c_{\mathrm{ow}}}{H\,\sigma_i}\,\kappa_{\mathrm{port}}$$

量纲核对：$D$ 为交易日/年、$H$ 为交易日，故 $2D/H$ 为年化单边成交次数（$\mathrm{yr}^{-1}$）；$c_{\mathrm{ow}}$ 无量纲；$\sigma_i$ 为年化无量纲波动率；整项无量纲，与夏普比率同量纲。盈亏平衡毛夏普门槛为：

$$\mathrm{SR}_{\mathrm{gross}}^{\min}(H) = \frac{2 D\,c_{\mathrm{ow}}}{H\,\sigma_i}\,\kappa_{\mathrm{port}}$$

**教学示意算例（全部参数仅用于说明量纲与斜率，不是交易所实时费率表或官方保证金数据）**：

| 市场 | 参数（示意） | $H = 60$ 日 | $H = 5$ 日 | $H = 1$ 日 |
| :--- | :--- | :--- | :--- | :--- |
| CME 股指期货 `/ES` | $D=252$, $\sigma_i=15\%$, $c_{\mathrm{ow}}=0.5$ bps, $\kappa_{\mathrm{port}}=1$ | 0.0028 | 0.0336 | 0.1680 |
| 加密永续 `BTCUSDT` | $D=365$, $\sigma_i=55\%$, $c_{\mathrm{ow}}=5$ bps, $\kappa_{\mathrm{port}}=1$ | 0.0111 | 0.1327 | 0.6636 |

逐项复算：`/ES` 在 $H=5$ 时为 $2 \times 252 \times 0.00005 / (5 \times 0.15) = 0.0252 / 0.75 = 0.0336$，在 $H=1$ 时为 $0.0252 / 0.15 = 0.1680$；`BTCUSDT` 在 $H=5$ 时为 $2 \times 365 \times 0.0005 / (5 \times 0.55) = 0.365 / 2.75 = 0.1327$，在 $H=1$ 时为 $0.365 / 0.55 = 0.6636$。若加密持仓进一步压到 $H=0.5$ 日（日内多次翻仓），拖拽升至约 1.3273；若把单边成本从 5 bps 压到 2 bps，$H=1$ 日拖拽降至 $2 \times 365 \times 0.0002 / 0.55 \approx 0.2655$。这说明同一 $H$ 下加密的拖拽约为上述 `/ES` 参数的 3.95 倍，高波动率虽按 $\sigma_i$ 分母稀释了部分成本，但抵不过高出约 10 倍的成本与每年多出的 113 个交易日。注意资金费率是额外的持仓 carry 项，不包含在 $c_{\mathrm{ow}}$ 中，不能混算。

推导可以拆成三步，便于逐项核对量纲：

1. 单品种达到年化目标波动 $\sigma_{\mathrm{ann}}$ 所需的名义仓位约与 $\sigma_{\mathrm{ann}}/\sigma_i$ 成正比；
2. 每 $H$ 个交易日完成一次往返或翻仓（2 笔单边成交），一年 $D$ 个交易日，年化单边交易次数为 $2D/H$，两者相乘得年化单边换手 $\mathrm{TO}_{\mathrm{ann}}$；
3. 年化成本占净值比为 $\mathrm{TO}_{\mathrm{ann}} c_{\mathrm{ow}}$，除以组合年化波动 $\sigma_{\mathrm{ann}}$ 后化为夏普拖拽，$\sigma_{\mathrm{ann}}$ 正好约去。

**分步数值校验**：取 $D=252$、$H=5$、$\sigma_{\mathrm{ann}}=0.10$、$\sigma_i=0.15$、$c_{\mathrm{ow}}=0.5$ bps、$\kappa_{\mathrm{port}}=1$。先算 $\mathrm{TO}_{\mathrm{ann}} = 2 \times (252/5) \times (0.10/0.15) = 100.8 \times 0.6667 = 67.2$；年化成本占比 $67.2 \times 0.00005 = 0.00336$（即 33.6 bps）；夏普拖拽 $0.00336 / 0.10 = 0.0336$，与上表 `/ES` 在 $H=5$ 的数值一致。若 $\kappa_{\mathrm{port}}=1.5$，则拖拽同比例升至 0.0504。

该方程给出三条硬结论：第一，成本拖拽对 $H$ 是 $1/H$ 的凸函数，越靠近日内越陡峭；第二，提高组合目标波动 $\sigma_{\mathrm{ann}}$ 会按同比例放大收益与成本，线性夏普拖拽不变，但标的波动率 $\sigma_i$ 下降（即名义杠杆 $1/\sigma_i$ 抬升）会直接放大夏普拖拽；第三，若毛夏普只有 0.8，则上述 `BTCUSDT` 参数在 $H < 0.830$ 日时仅靠成本就会把净夏普压到零以下，而 `/ES` 的临界值约为 $H < 0.210$ 日。

---

## 3. 短周期信号家族与严格防前视定义

设 $R_t = H_t - L_t$ 为第 $t$ 日日内高低波幅，$\mathrm{TR}_t$ 为包含前收跳空的真实波幅（True Range），$\hat{\sigma}_t$ 为事前波动率估计，所有分母均须严格滞后一期以避免前视泄漏。

1. **窄幅压缩与波动率扩张（NR-$n$ / Range Expansion）**：$\mathrm{NR}_n(t) \equiv \mathbb{I}\!\left[R_t = \min_{0 \le k < n} R_{t-k}\right]$，常用 $n=4,7$（Crabel 1990 形式化）。标准化扩张强度可写为 $S^{\mathrm{RE}}_t = (P_t - P_{t-1}) / \mathrm{ATR}_{L,t-1}$，或通道型 $S^{\mathrm{CH}}_t = \mathrm{clip}\!\left((P_t - \mathrm{EMA}_{L}(P)_{t-1})/(k\,\mathrm{ATR}_{L,t-1}),\,-1,\,1\right)$。ATR 的 $t-1$ 下标不可省略，否则当根极值进入分母。
2. **短周期趋势（Fast Breakout / 2–10 日速度）**：$S^{\mathrm{FT}}_t = (\mathrm{EWMA}_{\mathrm{fast}}(P)_t - \mathrm{EWMA}_{\mathrm{slow}}(P)_t)/\hat{\sigma}_{P,t-1}$，典型半衰期取 1–10 个交易日（于 $t$ 日收盘计算、$t+1$ 执行），对应 STTI 口径下的短周期趋势。
3. **反趋势 / 超涨回落（Overextension Reversal）**：令 $z_t = (P_t - \mu_{L,t-1}) / \hat{\sigma}_{P,t-1}$（分母严格滞后一期，信号于 $t+1$ 执行），则

$$S^{\mathrm{CT}}_t = -\operatorname{sign}(z_t)\,\max\!\left(0,\,\lvert z_t\rvert - z_{\mathrm{entry}}\right)\,\mathbb{I}\!\left[\lvert z_t\rvert \le z_{\mathrm{stop}}\right]$$

其中 $0 < z_{\mathrm{entry}} < z_{\mathrm{stop}}$，$z_{\mathrm{entry}}$ 为激活阈值（如 1.5–2.5），$z_{\mathrm{stop}}$ 为极端趋势破位截断阈值。算例：$z_t = 2.0$、$z_{\mathrm{entry}} = 1.5$、$z_{\mathrm{stop}} = 3.0$ 时，$S^{\mathrm{CT}}_t = -1 \times 0.5 \times 1 = -0.5$；若 $z_t = 3.5$，指示函数为 0，信号自动关闭，避免在趋势加速期逆势加仓。

| 信号家族 | 核心公式或参数 | 防前视要求 | 主要失效边界 |
| :--- | :--- | :--- | :--- |
| NR-$n$ / 波动率扩张 | $\mathrm{NR}_n(t)$ 为 $R_t$ 等于近 $n$ 日最小值；$S^{\mathrm{RE}}$ 用滞后 ATR 标准化 | 分母只用 $t-1$ 及之前数据 | 窄幅压缩形态在电子化时代稳定性下降 |
| 短周期趋势 | 快慢 EWMA 差除以 $\hat{\sigma}_{P,t-1}$，半衰期 1–10 日 | 均线与滞后波动不得包含未来值，于 $t+1$ 执行 | 换手高，受成本悬崖约束 |
| 反趋势超涨回落 | 负号乘以 $\max(0, \lvert z_t \rvert - z_{\mathrm{entry}})$，超过 $z_{\mathrm{stop}}$ 关闭 | $z_t$ 使用滞后均值与滞后波动，于 $t+1$ 执行 | 单边危机中负偏度左尾巨大 |

NR4/NR7 等经典形态必须接受过拟合审计。Pruitt (2026-07-31) 在 `@NQ.D`（2018-07 至 2023-07、未计手续费与滑点）的 30 分钟突破测试中，未发现 NR4、NR7 提供可靠交易过滤增益。该结果不构成对所有市场和所有实现的普适否定，但足以否定“见到 NR7 就机械突破”的圣杯化用法；严谨检验应采用样本外分段、块置换与多重检验校正。

---

## 4. 实证衰减：成本与信号信噪比的双杀

Quantica Capital (2023-06-06) 对通用趋势模型做半衰期扫描，从 1 日直至约 1000 个交易日：1 日半衰期相对最优的 100 日半衰期，总夏普比率衰减接近 -2.6，其中实现交易成本仅贡献约 -1.3 个夏普单位，另一半来自极短周期信号本身信噪比恶化；固定收益、短端利率与外汇在小于 1–2 周的回看期扣费后为负收益。这说明“短周期跑输只是手续费太贵”是单因论误区，成本与信号质量同时恶化。

更长历史的证据同样给出边界。Lempérière et al. (2014) 在 1960 年以来的 27 个期货合约上测得趋势策略总 $t$ 统计量约 5.0，扩展到 1800 年以来现货序列约 10，长期趋势没有统计衰减迹象，但明确发现较短周期趋势在近期显著萎缩。Dao et al. (2016/2017) 进一步把趋势盈亏近似分解为长期已实现方差减去短期已实现方差：约 6–9 个月回看期的趋势系统无法对冲几天内完成的闪崩，短周期趋势的凸性只在其信号时间尺度上生效。换言之，短周期与长周期不是替代关系，而是在不同危机持续期上分工。

| 证据来源 | 样本或口径 | 已核实结论 | 禁止外推边界 |
| :--- | :--- | :--- | :--- |
| Quantica (2023Q2) | 通用趋势模型，半衰期 1 日至约 1000 交易日 | 1 日相对 100 日总夏普比率衰减约 -2.6，成本约占 -1.3 | 不能推出所有 1–10 日反趋势或事件策略都负期望 |
| Lempérière et al. (2014) | 1960 年以来 27 个期货；1800 年以来现货序列 | 长期趋势总 $t$ 约 5 与约 10，短周期趋势近期萎缩 | 毛收益口径，未扣完整机构成本 |
| Dao et al. (2016/2017) | 趋势凸性与已实现方差分解 | 趋势盈亏近似长期减短期已实现方差；6–9 个月系统难对冲数日闪崩 | 不证明 1–3 日信号扣费后必为正 |
| Boyarchenko et al. (2023) | ES，1998-01 至 2020-12；收盘前 `15:15–16:15 ET` 订单失衡；样本末两年（2019–2020）隔夜约占成交量 20% | 收盘订单失衡后伴随隔夜反转，抛售后更强 | 状态依赖强，不能外推到后续所有年份 |
| Pruitt (2026-07-31) | `@NQ.D`（2018-07 至 2023-07，未计成本）NR4/NR7 过滤检验 | 所测系统中未发现可靠增量增益 | 博客级单品种复验，非普适统计定论 |

日内与隔夜微结构也在变化。Boyarchenko, Larsen & Whelan (2023, RFS / NY Fed Staff Report 917) 在 1998-01 至 2020-12 样本中发现，美股 E-mini S&P 500 收盘前 `15:15–16:15 ET`（美东时间）的订单失衡随后伴随隔夜价格反转，且在抛售后的反转显著强于上涨后；其中 2019–2020 年 ES 隔夜成交量约占总成交量的 20%。但这类隔夜漂移具有强状态依赖，不能假设该样本关系在后续年份保持不变，必须滚动样本外验证。

---

## 5. 反趋势 CTA 的偏度经济学与组合条件

设趋势腿标准化收益 $R_{\mathrm{TF}}$ 具有正偏度 $\gamma_{\mathrm{TF}} > 0$，反趋势腿 $R_{\mathrm{CT}}$ 具有负偏度 $\gamma_{\mathrm{CT}} < 0$，两者等波动率 $\sigma$，组合权重为 $w$ 与 $1-w$，相关系数为 $\rho$：

$$\mathrm{Var}(R_p) = \sigma^2\left[w^2 + (1-w)^2 + 2w(1-w)\rho\right]$$

取 $\sigma = 10\%$、$w = 0.8$：若震荡期 $\rho = -0.3$，方差因子为 $0.64 + 0.04 + 2(0.8)(0.2)(-0.3) = 0.584$，组合波动率为 $10\% \times \sqrt{0.584} \approx 7.64\%$；若危机期相关性翻正到 $\rho = +0.5$，方差因子升至 $0.64 + 0.04 + 0.16 = 0.84$，组合波动率升至 $10\% \times \sqrt{0.84} \approx 9.17\%$。负相关确实能在震荡市压缩回撤，但相关性翻正时分散化收益迅速消失。

真正危险的是偏度：不带硬止损的反趋势腿在单边流动性危机中会因“越跌越买、越涨越空”产生左尾巨亏，而趋势腿在同一危机中贡献正偏度。若反趋势腿风险预算过高，组合整体的正偏度会被抵消，CTA 的危机保护功能失效。因此可执行的原则是：反趋势腿风险预算严格低于趋势腿；必须设置 $z_{\mathrm{stop}}$ 硬截断与波动率上限；在低库存、单边趋势加速或宏观事件窗内降低反趋势权重；对组合滚动检验已实现偏度与最大回撤而非只看夏普。

### 反趋势腿落地清单

- [ ] 只在 $\lvert z_t \rvert$ 超过 $z_{\mathrm{entry}}$ 且未超过 $z_{\mathrm{stop}}$ 时激活，超界立即归零；
- [ ] 对信号做 ATR 或波动率缩放，禁止固定手数逆势加仓；
- [ ] 反趋势腿风险预算设为趋势腿的少数比例，并设独立最大回撤熔断；
- [ ] 设置宏观事件与涨跌停/停牌过滤，避免在流动性真空期挂逆势市价单；
- [ ] 回测必须同时报告毛利、扣双边成本与资金费率后的净收益，以及偏度与最差 5% 月份；
- [ ] 对参数 $z_{\mathrm{entry}}, z_{\mathrm{stop}}$ 做滚动样本外与块置换检验，禁止全样本调参。

---

## 6. 失效边界与反面证据

1. **成本悬崖误判**：用 0.5 bps 的机构期货成本假设去跑加密 7×24 永续或零售 Taker 账户，会低估拖拽约一个数量级；上述方程中 $H$ 缩短一半，成本拖拽直接翻倍。任何短周期回测必须显式录入实际 Maker/Taker、滑点与资金费率，不能用“固定每笔费用”笼统处理。
2. **信号信噪比同步恶化**：Quantica (2023Q2) 的拆解表明，即使把交易成本降到零，1 日半衰期相对 100 日半衰期仍有约 -1.3 个夏普单位的衰减无法消除，极短周期噪声本身会吞掉毛夏普。
3. **反趋势腿负偏度反噬**：震荡市的高胜率与光滑净值容易诱发过度加仓；无硬止损的反趋势腿在 2008、2020 或 2022 式单边行情中会产生左尾巨亏，直接摧毁整个 CTA 组合的危机 Alpha。
4. **术语混淆导致配置错配**：把 Man AHL 的周级 Very Fast 趋势实证外推到 1–3 日策略，或把 SG STTI 的 `<10 日` 当成日内高频，都会错判容量、成本斜率与危机持续期匹配关系。
5. **隔夜漂移与日历形态的非平稳性**：Boyarchenko et al. 记录的 ES 隔夜订单失衡反转具有样本期与状态依赖；NR4/NR7 在独立程序化检验中未提供可靠过滤增益。任何固定阈值形态都必须做滚动样本外与多重检验校正，否则极易沦为数据窥探。
6. **指数与管理人聚合的偏差**：SG STTI 是成分管理人净值的 12 个月波动率加权聚合，含幸存者偏差与风格漂移，不能直接当作可交易组合；SG Trend 成分 2024 年两两相关约 0.78 但收益分化接近 15%，说明“趋势”内部的执行差异极大。
7. **低波期 $1/\sigma_i$ 杠杆放大成本**：$\kappa_{\mathrm{port}} > 1$（分散乘数）会按比例同时放大组合毛夏普与成本拖拽，而标的波动率 $\sigma_i$ 下降导致 $1/\sigma_i$ 名义杠杆膨胀时，即使 $\kappa_{\mathrm{port}}=1$ 也会直接抬升成本拖拽，在成本悬崖附近更快耗尽净夏普。

### 研究落地清单

- [ ] 先写清 $D$、$H$、$\sigma_i$、$c_{\mathrm{ow}}$ 与 $\kappa_{\mathrm{port}}$，并按每次往返 2 笔单边成交（$2 c_{\mathrm{ow}}$）判断某档速度是否在成本上可行；
- [ ] 加密与期货分别录入 Taker/Maker 费率、滑点与资金费率，禁止把资金费率混入 $c_{\mathrm{ow}}$；
- [ ] 所有波动率、ATR 与通道分母滞后一期，事件日单独标记；
- [ ] 明确区分 SG STTI 的 `<10 日` 与 Man AHL 的周级 Very Fast，引用实证时标注样本与频率；
- [ ] 反趋势腿必须带硬止损、波动率上限与较低风险预算，并监控组合偏度；
- [ ] 对 NR4/NR7 与短周期参数做多重检验校正，优先报告扣费后与最差情景。

## 关联卡片

- [管理期货 CTA 基金层架构：多资产 × 多速度趋势集成、波动率目标与危机 Alpha](managed-futures-cta-architecture.md)
- [CTA 机构图谱、权威基准指数、CFTC COT 拥挤度与数据库偏差治理](cta-industry-landscape-benchmarks-cot-and-database-biases.md)
- [CTA 资金与产品机制：Notional Funding、Collateral Yield 与复制 ETF](cta-notional-funding-collateral-yield-and-replication-etfs.md)
- [趋势跟踪的凸性引擎：方差差恒等式、单日跳空盲区与信号饱和](trend-following-convexity-variance-and-signal-saturation.md)
- [时间序列动量（TSMOM / 跨资产趋势跟踪）](time-series-momentum.md)
- [Rob Carver EWMAC 多速度均线差趋势预测](ewmac-trend-forecast.md)
- [海龟交易法则：唐奇安通道突破与 ATR 风险单位](turtle-donchian-breakout.md)
- [CTA 流派分岔：纯价格趋势 vs 多策略另类市场](cta-schools-pure-trend-vs-diversified-and-alternative-markets.md)
- [加密趋势跟踪：日/周频、365 天波动率目标与横截面分散](../crypto/crypto-trend-following.md)
- [加密永续合约强平瀑布与去杠杆后流动性反弹](../crypto/crypto-liquidation-cascade-reversal.md)
- [调仓缓冲区 No-Trade Band 与交易成本限速规则](../../05-risk-portfolio/buffering-and-turnover-speed-limit.md)
- [CTA 组合层动态相关性、有效独立押注数（ENB）与趋势速度配置边界](../../05-risk-portfolio/cta-dynamic-correlation-enb-and-speed-allocation.md)
- [CTA 拥挤调仓足迹、换月冲击与执行跨度](../../04-execution-microstructure/cta-crowding-rebalancing-footprint-and-roll-congestion.md)
- [中国商品期货专属微结构与交易制度：平今锁仓、单边大保证金与三板强减](../../04-execution-microstructure/china-commodity-futures-microstructure-and-institutional-rules.md)
- [永续合约引擎黑盒：资金费率、标记价算法、清算瀑布与 ADL 机制对比](../../04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md)
- [回测引擎真实度 6 大通用失真陷阱](../../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [经典短线形态一手审计：Williams Smash/Oops/Bailout、Crabel NR7 衰减与快慢随机共振空白](williams-bailout-nr7-and-stochastic-audit.md)
