---
id: strat-spx-0dte-microstructure-and-dealer-hedging-flows
title: "SPX 0DTE 微结构：VIX1D 时钟、到期奇异性与做市商对冲流"
domain: 02-strategies
subdomain: options-volatility
kind: concept
markets: [options, equities, futures]
tags: [0dte, spx, options, gamma-exposure, dealer-flows, vix1d, microstructure, charm, vanna, vrp]
evidence: empirical
sources:
  - "Quantpedia (2026-09-14). *From Barrier Crossings to Terminal Distributions: A Skellam-Based Options Pricing Framework for 0-DTE Markets.* https://quantpedia.com/from-barrier-crossings-to-terminal-distributions-a-skellam-based-options-pricing-framework-for-0-dte-markets/（摘要来源 SSRN 7029658；2026-12-22 读全文核验）"
  - "Cboe Global Indices, Cboe 1-Day Volatility Index (VIX1D) Methodology & SPX/SPXW Product Specifications"
  - "Adams, Dim, Eraker, Fontaine, Ornthanalai & Vilkov (2026), Do S&P 500 Options Increase Market Volatility? Evidence from 0DTEs, Working Paper (SSRN 4692190)"
  - "Amaya, Garcia-Ares, Pearson & Vasquez (2025), 0DTE Index Options and Market Volatility: How Large is Their Impact?, Working Paper (SSRN 5113405 / Cboe Research Grant)"
  - "Brogaard, Han & Won (2023/2026), How Does Zero-Day-To-Expiry Options Trading Affect the Volatility of Underlying Assets?, Working Paper (SSRN 4426358)"
  - "Almeida, Freire & Hizmeri (2025), 0DTE Asset Pricing, Working Paper"
  - "Bandi, Fusari & Renò (2023/2024), 0DTE Option Pricing, Working Paper (SSRN 4503344, forthcoming Journal of Finance)"
  - "itsfabtrading/Gex-Multi (Apache-2.0, https://github.com/itsfabtrading/Gex-Multi — gex_multi.py:215)"
  - "Ni, Pearson & Poteshman (2005), JFE 78(1), 49-87"
  - "Ni, Pearson, Poteshman & White (2021), RFS 34(4), 1952-1986"
  - "Baltussen, Da, Lammers & Martens (2021), JFE 142(1), 377-403"
  - "Cboe / Xu, M. (2023-09-08), Volatility Insights: Much Ado About 0DTEs: Evaluating the Market Impact of SPX 0DTE Options, https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options/ (exchange research; SPX 0DTE only)."
  - "Cboe (2026-10-19), *State of the Options Industry Q3 2026: Volume Growth Concentrated in Index and ETF Options*, https://www.cboe.com/insights/posts/state-of-the-options-industry-q-3-2026-volume-growth-concentrated-in-index-and-etf-options（2026-12-22 读全文核验）"
  - "X post @TapeWise_pro (2026-12-13, https://x.com/TapeWise_pro/status/2132003337595683219) — unverified social capture, ES conversion illustration only."
updated: 2026-12-22
summary: "滚入到期日的做市商正 Gamma 可缓冲波动，当日投机流和负 Gamma 却可放大冲击；判断尾盘对冲方向须同时看库存、实际路径和 IV 变化。"
---

# SPX 0DTE 微结构：VIX1D 时钟、到期奇异性与做市商对冲流

> **核心判断**：有合约今天到期，与今天有大量新单成交，是两个不同的冲击。前者可带来正 Gamma 库存的逆向对冲，后者可能放大波动。即使临近到期，也不能从单项 Charm 或 VIX1D 的切换时点推出买卖方向。

## 1. SPXW 0DTE 合约制度与 VIX1D 业务分钟时钟

0DTE 指剩余期限为当天的期权，不要求当天才开仓。复原日内风险时，先选对结算序列，再取剩余时间。

| 合约或日历 | 制度 | 对日内数据的影响 |
| :--- | :--- | :--- |
| SPXW Weeklys | PM 结算、欧式、现金结算，乘数 \$100 | 当天到期的序列于 16:00 ET 停盘；未到期序列交易至 16:15 ET |
| 月度 SPX | AM 结算，采用开盘特别报价（SOQ） | 不可与当日 PM 序列拼成同一剩余期限 |
| 到期日扩展 | 周二到期自 2022-04-18、周四到期自 2022-05-11 起补齐，覆盖周一至周五 | 扩展前后，同一星期几是否有当日到期合约发生变化 |

**指数时钟**：30 天 VIX 每年按 525,600 个日历分钟计；VIX1D 改用业务分钟。Cboe 的常规时段折算为每天 6.75 小时：

$$
M_{\mathrm{CM}}=405,\qquad M_{\mathrm{year}}=252\times405=102{,}060.
$$

把剩余业务分钟换算成年，以 102,060 作分母。405 是日尺度，不能据此把到期合约的交易截止推迟到 16:15 ET。

**近端过渡**：以 16:00 ET 倒推，15:00 ET 整还剩 60 分钟。剩余业务分钟 **少于 60** 时，VIX1D 稳定近端方差估计，向下一到期序列过渡。
这限制了极短期限下 $1/T$ 年化对近端报价误差的放大。指数调整权重时，当天到期合约仍在交易，库存风险并未消失。

## 2. 到期奇异性与无分红 PDE 下的 Speed / Charm 抵消

### 2.1 平值峰变高，固定虚值合约的敏感度反而消失

设 $S$ 为标的价格，$K$ 为行权价，$t$ 为向前走的日历时间，$\tau=T-t$ 为剩余年数。以下取日内无连续分红、利率 $r$ 和波动率 $\sigma>0$ 固定的 BSM 欧式期权多头。

当 $\tau\to0^+$ 且 $S=K$ 时，平值（ATM）主项为：

$$
\Gamma_{\mathrm{ATM}}\approx\frac{1}{S\sigma\sqrt{2\pi\tau}}\propto\tau^{-1/2},\qquad
V_{\mathrm{ATM}}\propto\sqrt{\tau},\qquad
\Theta_{\mathrm{ATM}}=\frac{\partial V}{\partial t}\bigg|_{S=K}\propto-\tau^{-1/2}.
$$

时间价值趋零与每单位时间损耗加速可以同时成立。剩余时间缩至原来的四分之一，平值 Gamma 的主项翻倍，时间价值主项减半。

离开平值区，令 $k=[\ln(S/K)+(r+\sigma^2/2)\tau]/(\sigma\sqrt{\tau})$，则

$$
\Gamma=\frac{\phi(k)}{S\sigma\sqrt{\tau}},\qquad \phi(k)=\frac{\exp(-k^2/2)}{\sqrt{2\pi}}.
$$

固定 $K$ 且标的与行权价保持非零距离时，指数衰减压过根号分母，非平值（OTM 与 ITM）Gamma 均趋零。Delta 在行权价两侧二元化：看涨趋于 0 或 1，看跌趋于 −1 或 0。恰好平值不适用这个二分法。

### 2.2 日历时间的符号与精确恒等式

记 $\Delta=V_S$、$\Gamma=V_{SS}$、$\text{Speed}=V_{SSS}$。固定现价和波动率，本文的符号约定是：

$$
\text{Charm}_t\equiv\frac{\partial\Delta}{\partial t}=V_{St}=-\frac{\partial\Delta}{\partial\tau}.
$$

从日内无连续分红的定价方程出发：

$$
\tfrac12\sigma^2 S^2 V_{SS}+rS V_S+V_t-rV=0.
$$

对 $S$ 求偏导，乘积法则给出：

$$
\sigma^2 S\Gamma+\tfrac12\sigma^2 S^2\,\text{Speed}
+r\Delta+rS\Gamma+\frac{\partial\Delta}{\partial t}-r\Delta=0.
$$

两个利率乘 Delta 的项相消，留下的各项都是每单位时间的 Delta 变化率：

$$
\boxed{\tfrac12\sigma^2 S^2\,\text{Speed}+\frac{\partial\Delta}{\partial t}=-(\sigma^2+r)S\Gamma}.
$$

### 2.3 何时能抵消，何时需要额外对冲

对 Delta 应用伊藤公式。在连续扩散、实际二次变差匹配隐含方差，即 $(dS)^2\approx\sigma^2 S^2dt$ 时，

$$
d\Delta=\Gamma\,dS+\tfrac12\text{Speed}\,(dS)^2+\text{Charm}_t\,dt
\approx\Gamma\,[dS-(\sigma^2+r)S\,dt].
$$

在平值附近两侧，Speed 加权项和 Charm 各自可以很大，方向却相反。恒等式约束的是两项之和，**抵消后仍有 Gamma 漂移项**，也不要求每个行权价上两项都异号。
对离散对冲，把实际价格变动的平方换成模型方差预算之前，先检查两个窗口：

| 失衡窗口 | 哪一项变了 | 如何判断交易方向 |
| :--- | :--- | :--- |
| 低波钉扎，$\mathrm{RV}\ll\mathrm{IV}$ | 若一个调仓间隔内 $(\Delta S)^2\approx0$，Speed 的二阶贡献减弱，$\text{Charm}_t\,\Delta t$ 仍在 | 按多空和行权价加总 Delta 漂移，对冲交易取反向 |
| 宏观事件落地后 IV Crush，$\Delta\sigma<0$ | 固定波动率的展开遗漏一阶项 $\text{Vanna}\,\Delta\sigma$，其中 $\text{Vanna}=\partial\Delta/\partial\sigma$ | 与价格和时间贡献一起重算；Vanna 的符号决定降波如何改变 Delta |

若公告伴随跳价，应按新现价、剩余期限和 IV 重估整本 Delta，不能把局部展开当成跨跳跃的精确等式。

**数值处理**：`itsfabtrading/Gex-Multi` 在 `gex_multi.py:215` 将零业务日的期限硬设为 `1/262` 年，避免平值奇异项支配汇总。这样也抹去了最后一段期限缩短带来的敏感度变化，不能代替 VIX1D 时钟。

## 3. 做市商 Stale 与 New 0DTE 净 Gamma：降波还是增波

### 3.1 先区分持仓与成交，再看对冲符号

- **Stale 0DTE**：前序交易日已开仓，今天滚入到期的头寸。即使今天没有新成交，价格移动与时间流逝也会改变该库存的 Gamma。
- **New 0DTE**：今天新开的当日到期头寸。成交量不带做市商净多空方向，不能把每笔成交都当成新增净库存。

在同一时点、同一标的等价单位下，做市商净 Gamma 为两组带符号敞口之和。只看现价变化，保持 Delta 中性的对冲头寸调整约为 $-\Gamma_{\mathrm{net}}\,\Delta S$。

| 先发生的价格变化 | 正净 Gamma | 负净 Gamma |
| :--- | :--- | :--- |
| 标的上涨 | 卖出对冲，缓冲上涨 | 买入对冲，追涨 |
| 标的下跌 | 买入对冲，缓冲下跌 | 卖出对冲，追跌 |

### 3.2 三个研究问题，三个不同的比较基准

| 研究 | 识别变量或反事实 | 结果与解释 |
| :--- | :--- | :--- |
| Adams 等（2026） | 借周二、周四分批扩展，比较外生安排下有无 0DTE 到期 | 有到期时，标普 500 收益的 10 分钟 RV 平均低 **61 个年化基点**，约为基准样本均值的 7%；主要由正的 Stale 净 Gamma 驱动，伴随 E-mini 逆向订单流 |
| Amaya 等（2025） | 用库存希腊字母构造做市商对冲的反事实 | 样本内平均冲击有限，负 Gamma 局部窗口仍可放大波动 |
| Brogaard 等（2023/2026） | 用工具变量识别 0DTE 成交占比变化 | 占比上升对标的波动有正向影响，符合噪声交易放大的解释 |

**库存渠道**问的是多出一批到期头寸后，旧仓再平衡如何吸收冲击。**流量渠道**问的是当日投机成交增加时，价格受到多大冲击，尤其应区分宏观公告和散户集中交易的窗口。
两者可以在同一天并存：旧仓逆向对冲，新单冲击价格；若合计净 Gamma 转负，对冲也会顺势。成交占比上升本身不能证明库存已翻负。

### 3.3 日内复盘时序（常规交易日，ET）

| 时段 | 依次记录 | 要排除的误判 |
| :--- | :--- | :--- |
| 开盘前至开盘 | 标记当日到期序列，按开仓日拆出 Stale，按当前现价重估 | 前日未平仓量就是开盘做市商净头寸 |
| 盘中及公告前后 | 先记成交方向和开平仓，再看现价、IV 与 E-mini 订单流 | 用公告后的 IV 回填公告前的对冲量 |
| 约 15:00 后 | 近端少于 60 业务分钟，分别跟踪 VIX1D 过渡与实际期权链 | 指数切换等于做市商同时平仓 |
| 最后 30 分钟 | 按当时净 Gamma 正负检查逆向或顺向反馈 | 仅凭到期日标签预判钉扎 |
| 16:00 至 16:15 | 当日到期 SPXW 先停，未到期序列仍可交易至 16:15 | 用后续序列报价模拟到期腿成交 |

**历史参照**：Ni 等（2005）记录的是个股到期钉扎；Ni 等（2021）研究净 Gamma 对次日波动及收益自相关的预测。Baltussen 等（2021）把尾盘最后 30 分钟动量放大与负 Gamma 对冲、杠杆 ETF 调仓联系起来。这些证据支持机制比较，不能替代 SPXW 的日内识别。

### 3.4 Cboe / Mandy Xu (2023-09-08)：交易所口径的反面证据

Cboe / Mandy Xu（2023-09-08，样本期约 2022-09 至 2023-08，多为 VIX < 20 的低波动期）从交易所视角给出与“0DTE 做市商对冲必然放大波动”不同的证据。必须明示：这是交易所利益相关方研究，且结论仅限 SPX 0DTE，不可外推到全体到期、其他产品或全部做市商净 Gamma。

- 0DTE 占 SPX 期权成交量的比例从 2016 年约 **5%** 升至 2023-08 约 **50%**（周二/周四到期扩展后超过 40%）；2023 年日均 **123 万张**、名义 **\$500bn**，**98%** 电子化。
- Cboe 可观察客户/做市商、买卖与开平仓方向：2023-08-15 的 4440 Put 成交超过 10 万张，但买 52k、卖 55k，做市商净空仅约 **3k（约 3%）**。
- 平均做市商净 Gamma 为 **\$170M–\$670M**，仅相当于每日标普期货流动性（\$400bn）的 **0.04%–0.17%**（170/400,000=0.0425%，670/400,000=0.1675%；分母是**全天**期货成交额，若换成 30 分钟对冲窗口会大一个量级）；15:30 中位数为 **+\$173M**，IQR 为 **-\$1.1bn 至 +\$2.4bn**，`1.5×IQR` 须线（whiskers，非极值）为 **-\$5bn 至 +\$7.7bn**（约 1.3%–1.9%；5,000/400,000=1.25%，7,700/400,000=1.925%，原文取整）。
- 2023-08-15 15:00 做市商净多约 \$2bn，15:30 转为净空 -\$500M（约 0.13%），而 SPX 已稳定；YTD 收盘-收盘与日内 RV 之差为 2.7 个波动率点，与 10 年均值相同，$2\sigma$ 一分钟跳空频率未上升。

该证据的边界：Cboe 仅统计 SPX 0DTE，做市商可通过其他到期、其他产品或其他期权对冲，因此不能把 0.04%–0.17% 当作普适上限，也不能推广为“所有 0DTE 对冲都不重要”。

### 3.5 ES 手数换算示例（同期换算 vs 社媒跨期套用）

Cboe 样本（2023 年，SPX 约 4,451）的 \$170M–\$670M 是 2023 年样本口径，按**同期 ES ≈ 4,450 点**、乘数 50 美元/点换算（1 手名义约 \$222,500）：

- \$170M / \$222.5k ≈ **764 手**，\$670M / \$222.5k ≈ **3,011 手**；
- 即约 **760–3,000 手 ES / 1% 波动**（170M/222.5k=764.0，670M/222.5k=3,011.2）。

@TapeWise_pro（2026-12-13，未核验社媒换算）用 2026 年 ES ≈ 7,000 点、乘数 50 美元/点（1 手名义约 \$350,000）跨期套用同一金额：

- \$170M / \$350k ≈ **486 手**，\$670M / \$350k ≈ **1,914 手**；
- 即约 **500–1,900 手 ES / 1% 波动**（170M/350k=485.7，670M/350k=1,914.3）。

两者差异来自跨期点位套用：`ES = 7,000` 是 2026 年点位示例，不能与 2023 年样本（SPX 约 4,451、ES ≈ 4,450）混用。换算只是把 Cboe 的净 Gamma 区间除以单张 ES 名义额，不能再对 1% 或 70 点重复乘除；且它假设全部用 ES 对冲，实际可跨到期、跨产品或用其他期权抵消，不能把该手数当作真实成交。

## 4. 日内 U 型定价核、上行方差溢价与微笑定价边界

**按收益状态切分**：Almeida、Freire 与 Hizmeri（2025）发现 0DTE 日内定价核呈非单调 U 型。横轴是标的收益状态，不是开盘到收盘的钟点。与主要补偿左尾崩跌的月度期权相比，日内大涨和大跌两端都有显著风险补偿。

因此拆解方差风险溢价（VRP）时，应分别估计上行与下行方差的补偿。只看下跌保险会漏掉上行一侧；上行补偿也不等于预测现货将上涨。

**按期限检验模型**：Bandi、Fusari 与 Renò（2023/2024）的局部时间渐近定价表明，慢变随机波动率模型不足以拟合陡峭的 0DTE 隐含波动率微笑。校准需要容纳瞬时杠杆效应、波动率之波动率与价格跳跃。

两类证据回答不同问题：定价核描述哪些状态有风险补偿，微笑校准检验模型能否解释横截面报价。两者都没有替卖方扣掉跨价差成交和对冲滑点。

## 5. 失效方式与反面证据

1. **均值掩盖尾部**：正 Stale 净 Gamma 的样本均值不能约束另一日的净头寸。若负 Gamma 窗口出现顺势流，不能继续套用平均降波幅度。
2. **库存不可见**：重建实时净仓依赖非公开的 Cboe Open-Close 带方向流量。免费日频 OI 只能生成假设情景，不能识别盘中新仓是否抵消旧仓。
3. **孤立解释 Charm**：若未核对实际二次变差、IV 变化与带符号库存，就无法从尾盘时间流逝推出机械拉盘；单计 Charm 还会漏掉 Speed 抵消。
4. **外推研究体制**：核心 0DTE 结果来自工作论文或待刊研究。到期安排、参与者结构或政策环境改变后应重新估计，历史反事实均值不是流动性冲击时的上界。

## 6. 观察池：Skellam 跨障定价 0-DTE（Pellathy 2026，未独立验证）

Quantpedia（2026-09-14）介绍 Pellathy（SSRN 7029658）的 Skellam 定价：用上下跨障独立泊松计数之差（Skellam 分布）作为终端分布，仅以跨障不对称比 $\varphi=N^+/N^-$ 生成偏斜，无需期权 IV 曲面。2025 年 SPY 93,449 条 1 分钟线、655 个实值到期（**剔除两个黑天鹅日**）报告均值误差 −\$0.02、MAE \$1.87。作者运营 Gamma Capture 商业指标套件（NinjaTrader / TradingView），存在利益冲突；含黑天鹅日、虚值误差、与 BSM/SVI 同本对照及样本外检验缺失，故仅列观察池、不单建策略卡。

## 7. 2026 Q3 市场结构数据：0DTE 占指数期权 56%，GTH 创 28.8 万张/日（Cboe 2026-10-19）

Cboe（2026-10-19，Q3 报告）给出 2026 Q3 期权行业数据：

- 全市场期权日均成交 **7,060 万张**（-4% vs Q2 纪录）；指数期权 610 万张（-3%）、ETF 期权 2,830 万张（+1%）、个股期权 3,270 万张（-8%）。
- **0DTE 日均成交创纪录 2,420 万张**，Cboe 称约占全部期权成交 36%（按文中 24.2M / 70.6M 复算为 34.3%，与 36% 略有差异）；其中 0DTE 指数期权 340 万张/日，**占指数期权流 56%**；0DTE ETF 与个股合计约 2,080 万张/日，占该类流 **34%**。
- **GTH 夜盘**（20:15–09:25 ET 的 SPX/XSP/VIX/RUT）9 月创纪录约 **288,000 张/日**，源文称约占指数期权活动近 3%（按 288,000 / 6.1M 复算约 4.7%，与源文口径不一致）；Cboe 同时上线 27 只高流动性股票/ETF 的盘前期权（07:30–09:25 ET，覆盖 53.4% 市场成交）。
- FLEX 期权日均成交 +6% 至创纪录 233 万张，未平仓 >7,100 万张（约占市场 11%）；季末两家新交易所上线，行业总数达到 20 家、6 个运营商。
- 报告提到 2026-06 PDT 规则取消后，零售订单流在 7–8 月回落后于 9 月回升至历史高位（观察性描述，非因果证明）。

## 关联卡片

- [Gamma 入门：从期权希腊字母到做市商正负 Gamma 的三层语义](../../01-foundations/gamma-positive-negative-primer.md)
- [0DTE 卖波策略、交易摩擦与尾部风险](0dte-short-vol-strategies-frictions-and-tail-risks.md)
- [波动率曲面、远期方差、VVIX 与做市商流向](vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)
- [动态对冲、影子希腊字母与已实现波动率估计器](dynamic-hedging-shadow-greeks-and-rv-estimators.md)
- [波动率风险溢价](volatility-risk-premium.md)
- [无模型 VIX 计算与方差互换复制](vix-model-free-calculation.md)
- [宏观日历、FOMC / CPI 与 OpEx](../multi-asset/macro-calendar-fomc-cpi-opex.md)
- [期权行权、指派、Pin Risk 与结算](../../04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md)
- [期权做市商持仓识别：Total OI 启发式、Signed Open-Close 与 GEX / Vanna / Charm 实证边界](../../04-execution-microstructure/dealer-inventory-identification-gex-vanna-charm.md)
- [系统化期权供给端：JHEQX 季度领口展期、Covered-Call 与 Buffer ETF](systematic-option-supply-jheqx-collar-and-covered-call-etfs.md)
- [0DTE 买方：限价执行、权利金预算置换与凸性叠加](0dte-buyer-execution-premium-budget-and-convexity.md)
