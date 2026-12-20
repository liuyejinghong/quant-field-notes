---
id: ind-japanese-candlestick-patterns-empirical
title: "日本蜡烛图形态：跨市场同行评审实证、TA-Lib 源码陷阱与连续 OHLC 重构"
domain: 09-indicators-factors
subdomain: price-action
kind: indicator
markets: [equities, futures, crypto-perp, fx]
tags: [candlestick-patterns, ta-lib, price-action, morning-star, hammer, engulfing, data-snooping, bar-clock-aliasing, ohlc-features]
evidence: peer-reviewed
sources:
  - "Nison, S. (1991), Japanese Candlestick Charting Techniques, New York Institute of Finance"
  - "Caginalp, G. & Laurent, H. (1998), The Predictive Power of Price Patterns, Applied Mathematical Finance, 5(3-4), 181-205"
  - "Fock, J. H., Klein, C. & Zwergel, B. (2005), Performance of Candlestick Analysis on Intraday Futures Data, The Journal of Derivatives, 13(1), 28-40"
  - "Marshall, B. R., Young, M. R. & Rose, L. C. (2006), Candlestick technical trading strategies: Can they create value for investors?, Journal of Banking & Finance, 30(8), 2303-2323"
  - "Marshall, B. R., Young, M. R. & Cahan, R. H. (2008), Are candlestick technical trading strategies profitable in the Japanese equity market?, Review of Quantitative Finance and Accounting, 31(2), 191-207"
  - "Horton, M. J. (2009), Stars, crows, and doji: The use of candlesticks in stock selection, The Quarterly Review of Economics and Finance, 49(2), 283-294"
  - "Duvinage, M., Mazza, P. & Petitjean, M. (2013), The intra-day performance of market timing strategies and trading systems based on Japanese candlesticks, Quantitative Finance, 13(7), 1059-1070"
  - "Lu, T.-H., Shiu, Y.-M. & Liu, T.-C. (2012), Profitable candlestick trading strategies—The evidence from a new perspective, Review of Financial Economics, 21(2), 63-68"
  - "Lu, T.-H. (2014), The profitability of candlestick charting in the Taiwan stock market, Pacific-Basin Finance Journal, 26, 65-78"
  - "Lu, T.-H., Chen, Y.-C. & Hsu, Y.-C. (2015), Trend definition or holding strategy: What determines the profitability of candlestick charting?, Journal of Banking & Finance, 61, 172-183"
  - "Zhu, M., Atri, S. & Yegen, E. (2016), Are candlestick trading strategies effective in certain stocks with distinct features?, Pacific-Basin Finance Journal, 37, 116-127"
  - "Tharavanij, P., Siraprapasiri, V. & Rajchamaha, K. (2017), Profitability of Candlestick Charting Patterns in the Stock Exchange of Thailand, SAGE Open"
  - "Park, C.-H. & Irwin, S. H. (2007), What do we know about the profitability of technical analysis?, Journal of Economic Surveys, 21(4), 786-826; Lo, A. W., Mamaysky, H. & Wang, J. (2000), Foundations of Technical Analysis, Journal of Finance, 55(4), 1705-1765"
  - "TA-Lib/ta-lib (BSD-3-Clause) — 源码审计：src/ta_common/ta_global.c L87-L110、L298-L357，src/ta_func/ta_utility.h L465-L488，src/ta_func/ta_CDLHAMMER.c L66-L73、L200-L203，src/ta_func/ta_CDLHANGINGMAN.c L200-L203，src/ta_func/ta_CDLENGULFING.c L64-L67、L137-L139，src/ta_func/ta_CDLMORNINGSTAR.c L67-L76、L190-L197，src/ta_func/ta_CDLBREAKAWAY.c L150-L173，src/ta_func/ta_CDLHIKKAKE.c L171-L199"
  - "microsoft/qlib (MIT) — 源码审计：qlib/contrib/data/loader.py L104-L125（Alpha158 kbar 特征表达式）"
updated: 2026-12-12
summary: "发达市场扣费与数据窥探校正后蜡烛图形态普遍无稳健超额收益，CL 均价退出需在实盘约束下核验；TA-Lib 核心形态无趋势校验且易受切分契约影响，宜改用连续无量纲 OHLC 特征。"
---

# 日本蜡烛图形态：跨市场同行评审实证、TA-Lib 源码陷阱与连续 OHLC 重构

> **核心判断**：传统蜡烛图形态在美股、日股与股指期货上被多篇同行评审研究证伪——扣减交易成本并校正多重检验后普遍不存在稳健超额收益；少数正结果高度依赖“持有期逐日按收盘价等权分批平仓（CL）”的理想成交假设或特定新兴市场样本。工程上，本文实读的 TA-Lib 核心形态识别器（`CDLHAMMER` / `CDLHANGINGMAN` / `CDLENGULFING` / `CDLMORNINGSTAR`）只做局部相对阈值比较、不做多期趋势与流动性校验，在不同 K 线聚合契约与时间桶锚点下还会出现命中率漂移与信号冲突。

---

## 1. 经典蜡烛图形态的数学形式化与 TA-Lib 默认参数体系

### 1.1 起源与两条互不相通的技术路线

Nison (1991) 把日本蜡烛图术语（锤子线 Hammer、上吊线 Hanging Man、吞没 Engulfing、启明星 Morning Star、黄昏星 Evening Star、十字星 Doji 等）系统引入西方金融从业界。该书是**术语与图形态的整理**，不是统计显著性证据，不应被引作形态胜率的实证出处。

量化研究随后分叉为两条路线，混用时必须明确口径：

- **离散 OHLC 布尔谓词路线**：以 Nison 的形态定义为基础，把“长下影线”“实体吞没”写成少数相邻 K 线的初等不等式，输出离散整数标志（如本文审计的四个核心函数取自 `{+100, +80, 0, -80, -100}`，而库内另有 `ta_CDLBREAKAWAY.c` 使用 5 根 K 线、`ta_CDLHIKKAKE.c` 在确认时输出 `±200`）。TA-Lib 的 61 个 `ta_CDL*.c` 与 Caginalp & Laurent (1998) 的参数化形态都属此路线。
- **连续核回归形态路线**：Lo, Mamaysky & Wang (2000) 用核回归平滑价格路径，在平滑曲线上用局部极值定义头肩顶、双底等连续图表形态，再做统计推断。它不使用离散 K 线谓词，与蜡烛图识别器不可互相替代。技术分析盈利性的整体综述见 Park & Irwin (2007)。

1–3 根 K 线离散谓词与多周几何形态核回归算法/实证不可互换，多周几何形态的算法与实证边界见[经典几何图表形态：核回归算法、前视泄露与跨时代实证](classical-chart-patterns-algorithms-lookahead-and-empirical-evidence.md)。

### 1.2 蜡烛几何量与本卡记号

对第 $t$ 根 K 线定义实体、上影线、下影线、全幅：

$$B_t=|C_t-O_t|,\qquad U_t=H_t-\max(O_t,C_t),\qquad D_t=\min(O_t,C_t)-L_t,\qquad R_t=H_t-L_t$$

$\overline{B}^{(n)}_{<t}$ 与 $\overline{R}^{(n)}_{<t}$ 分别表示**不含第 $t$ 根**、截至 $t-1$ 的最近 $n$ 根实体的算术平均与高低幅平均。这个“不含当期”约定正是 TA-Lib `TA_CANDLEAVERAGE_OF` 的语义，也是所有阈值口径争议的源头。

### 1.3 三大代表形态的判定不等式

**锤子线（Hammer）**：

$$\text{Hammer}_t=\mathbf{1}\Big[D_t>1.0\,B_t,\quad U_t<0.1\,\overline{R}^{(10)}_{<t},\quad B_t<\overline{B}^{(10)}_{<t},\quad \big(O_t\le L_{t-1}+\eta_{t-1}\ \vee\ C_t\le L_{t-1}+\eta_{t-1}\big)\Big]$$

其中 $\eta_{t-1}=0.2\,\overline{R}^{(5)}_{<t-1}$。源码里下影线阈值是 `ShadowLong`（`avgPeriod=0, factor=1.0`），即 $D_t>1.0\,B_t$；教科书常见的“下影线至少 2 倍实体”在这里只有一半强度。

**上吊线（Hanging Man）**：前三项与锤子线完全相同，仅“贴近前一根”的判据换成 AND：

$$\text{HangingMan}_t=\mathbf{1}\Big[D_t>1.0\,B_t,\quad U_t<0.1\,\overline{R}^{(10)}_{<t},\quad B_t<\overline{B}^{(10)}_{<t},\quad O_t\ge H_{t-1}-\eta_{t-1}\ \wedge\ C_t\ge H_{t-1}-\eta_{t-1}\Big]$$

**吞没（Engulfing，以看涨为例）**：前一阴一阳、当根阳线实体完整包住前一根实体（允许一端相等）：

$$\text{Engulf}^{\text{bull}}_t=\mathbf{1}\Big[C_t\ge O_t,\ C_{t-1}<O_{t-1},\ \big[(C_t\ge O_{t-1}\wedge O_t<C_{t-1})\vee(C_t>O_{t-1}\wedge O_t\le C_{t-1})\big]\Big]$$

仅在吞没条件成立后，输出幅值再分两档：$O_t\ne C_{t-1}$ 且 $C_t\ne O_{t-1}$ 时输出 $+100$，只要有一端相等就输出 $+80$；看跌方向（`!(C_t >= O_t)` 且 `C_{t-1} >= O_{t-1}`）对称输出 $-100$ / $-80$，但注意源码以 $C \ge O$ 判阳，故看跌吞没允许上一根为 $O_{t-1}=C_{t-1}$ 的平盘/十字线，而看涨吞没要求上一根严格 $C_{t-1}<O_{t-1}$，二者在平盘边界并非严格镜像。`Lookback()` 固定为 2，**既不做多期趋势检查，也不设最小实体尺寸**。

**启明星（Morning Star，`optInPenetration = 0.3`）**：

$$C_{t-2}<O_{t-2},\qquad |C_{t-2}-O_{t-2}|>\overline{B}^{(10)}_{<t-2}$$
$$O_{t-1}<\min(O_{t-2},C_{t-2}),\qquad C_{t-1}<\min(O_{t-2},C_{t-2}),\qquad |C_{t-1}-O_{t-1}|\le\overline{B}^{(10)}_{<t-1}$$
$$C_t\ge O_t,\qquad C_t>C_{t-2}+0.3\,|C_{t-2}-O_{t-2}|,\qquad |C_t-O_t|>\overline{B}^{(10)}_{<t}$$

注意三处源码细节：第二组是**实体跳空**（只比较 $O_{t-1},C_{t-1}$ 与 $O_{t-2},C_{t-2}$，不要求影线留缺口）；第三根收盘要求**严格高于**首根阴线收盘向上穿透 30% 的位置，且源码**不限制** $C_t$ 必须停留在首根实体内部（即允许直接收破 $O_{t-2}$）；第三根实体门槛在源码里取自 `BodyShort`（仅因默认配置与 `BodyLong` 同为 `(10, 1.0)` 才在数值上重合），注释也明确承认“well within”并无唯一行业定义。

### 1.4 `TA_CANDLE_DEFAULT_SETTINGS` 全量口径

相对阈值统一由 `src/ta_common/ta_global.c` L87–L110 的 `TA_CANDLE_DEFAULT_SETTINGS` 驱动：

| 设置项 | 范围类型 | `avgPeriod` | `factor` | 经济含义 |
| :--- | :--- | :--- | :--- | :--- |
| `BodyLong` | `RealBody` | 10 | 1.0 | 实体长于前 10 根实体均值 |
| `BodyVeryLong` | `RealBody` | 10 | 3.0 | 实体长于前 10 根均值 3 倍 |
| `BodyShort` | `RealBody` | 10 | 1.0 | 实体短于前 10 根均值 |
| `BodyDoji` | `HighLow` | 10 | 0.1 | 实体小于前 10 根全幅均值的 10% |
| `ShadowLong` | `RealBody` | 0 | 1.0 | 影线长于当期实体 1 倍 |
| `ShadowVeryLong` | `RealBody` | 0 | 2.0 | 影线长于当期实体 2 倍 |
| `ShadowShort` | `Shadows` | 10 | 1.0 | 影线短于前 10 根影线和均值的一半 |
| `ShadowVeryShort` | `HighLow` | 10 | 0.1 | 影线小于前 10 根全幅均值的 10% |
| `Near` | `HighLow` | 5 | 0.2 | 距离不超过前 5 根全幅均值的 20% |
| `Far` | `HighLow` | 5 | 0.6 | 距离不小于前 5 根全幅均值的 60% |
| `Equal` | `HighLow` | 5 | 0.05 | 近似相等（5% 容差） |

`src/ta_func/ta_utility.h` L477–L483 的 `TA_CANDLEAVERAGE_OF` 定义了阈值的唯一计算式：

$$\text{Avg}(R,n,f,S,i)=f\cdot\Big[n\ne 0\ ?\ \frac{S}{n}\ :\ R_i\Big]\cdot\Big[R=\text{Shadows}\ ?\ \frac{1}{2}\ :\ 1\Big]$$

即 `avgPeriod != 0` 时用**当前 K 线之前** $n$ 根的累计量除以 $n$（滚动窗口不含当期），`avgPeriod == 0` 时退化为当期自身的范围量（直接使用当期）；`Shadows` 类型额外除以 2。这张表与这个公式是后面多类源码陷阱的公共根因：**阈值随近期波动率自适应缩放，且不同设置项在“历史均值 vs 当期自比”口径上并不统一**。

---

## 2. 跨市场同行评审实证全景（从证伪到条件边界）

| 研究 | 期刊/卷期 | 市场与样本期 | 方法与退出/检验口径 | 核心结论 |
| :--- | :--- | :--- | :--- | :--- |
| Caginalp & Laurent (1998) | Applied Mathematical Finance 5(3-4) | S&P 500 全部成分股，1992–1996 日线 | 8 种三日反转形态参数化，非参数检验与 z 检验，CL 持有期均价退出（2–3 日） | 极高统计显著性，单笔收益约 0.9% |
| Fock, Klein & Zwergel (2005) | Journal of Derivatives 13(1) | DAX 股指期货与 Bund 利率期货，2002–2003 日内 | 客观数学规则，单用及叠加均线/动量/RSI/MACD | 扣费前即无显著预测力，未跑赢随机基准 |
| Marshall, Young & Rose (2006) | Journal of Banking & Finance 30(8) | DJIA 成分股，1992–2002 日线 | 28 种形态，MYR 固定持有天数退出，Bootstrap 随机序列基准 | 无显著超额收益，支持弱式有效 |
| Marshall, Young & Cahan (2008) | Review of Quantitative Finance and Accounting 31(2) | 东京证交所主要成分股，1975–2004 | 扣除交易成本检验（形态发源地市场） | 同样无法产生显著正向异常收益 |
| Horton (2009) | Quarterly Review of Economics and Finance 49(2) | 349 只股票 | 星线、乌鸦、十字星用于个股选择 | 几乎无实用价值，支持弱式有效 |
| Duvinage, Mazza & Petitjean (2013) | Quantitative Finance 13(7) | 30 只 DJIA 成分股，5 分钟高频 | 约 83–85 条规则，White RC 与 Hansen SPA 校正 | 扣费与窥探校正后利润被彻底抹平 |
| Lu, Shiu & Liu (2012) | Review of Financial Economics 21(2) | 台湾 50 成分股，2002-10-29 至 2008-12-31 | 6 种二日反转形态，样本外与 Bootstrap | 看涨吞没、看涨孕线、刺透显著；3 种看跌形态不一致 |
| Lu (2014) | Pacific-Basin Finance Journal 26 | 台湾股市，1992-01-04 至 2009-12-31 | 单日形态四价位系统分类，双边 0.10% 成本 | 仅 4 种单日形态保持净盈利 |
| Lu, Chen & Hsu (2015) | Journal of Banking & Finance 61 | DJIA 成分股（清洗后 26 只），1992-01-02 至 2012-12-31 日线 | 3 种前序趋势定义 × 2 种退出机制（CL vs MYR），Step-SPA 控制数据窥探 | CL 下 8 种三日反转含 0.5% 成本仍显著（高波动期更强）；MYR 下普遍不盈利 |
| Zhu, Atri & Yegen (2016) | Pacific-Basin Finance Journal 37 | 中国沪深两市，1999–2008 日线 | 按流动性与市值分组 | 看跌孕线与十字类在低流动性股更强；看涨孕线/吞没/刺透在高流动性小盘股更好 |
| Tharavanij et al. (2017) | SAGE Open | 泰国 SET50，2006-07-03 至 2016-06-30 | 1/3/5/10 日，MYR 与 CL 双口径，%D/RSI/MFI 过滤，偏度调整 t 与二项方向检验 | 绝大多数形态不显著，少数显著者波动极高，指标过滤无增益 |

### 2.1 CL 与 MYR 之争：决定因素不是趋势定义，而是退出机制

Caginalp & Laurent (1998) 与 Marshall, Young & Rose (2006) 的结论直接对立，早期讨论多归因于“前序趋势怎么定义”或“样本期不同”。Lu, Chen & Hsu (2015) 把两个自由度拆开做正交组合后给出关键归因：**对 3 种前序趋势定义，结果都稳健；真正决定盈亏的是退出机制**——把持有期内逐日按收盘价均匀分批平仓的 **CL（Caginalp–Laurent 均价退出法）** 换成固定日期一次性平仓的 **MYR（Marshall–Young–Rose 固定期退出法）**，同一批三日反转形态的显著性就消失。

这一归因同时提醒我们严格区分“**可下单的分批计划**”与“**理想收盘成交假设**”：

- 事前约定在持有期每日收盘各平掉初始仓位的 $1/n$，不需要预知未来价格，在操作语义上是**因果可执行的**；CL 收益等于该分批计划在**恰好以每日收盘价无摩擦成交**时的均价结果。
- CL 并不在所有路径分布下都保证方差低于 MYR（例如首日退出价随机而末日退出价恒定时，CL 反而有正方差而 MYR 方差为零）；两者的真实差距在于理想化收盘撮合与实盘摩擦——逐日收盘拍卖冲击、滑点以及 T+1、涨跌停、做空约束都会侵蚀 CL 账面收益。
- Lu, Chen & Hsu (2015) 在其 DJIA 样本中观察到 CL 收益在高波动期更强，这属于特定样本与退出规则下的实证结果，是否受实盘容量或风险预算制约需按目标品种与下单规模单独重估，不能既直接当成现成阿尔法，也不能一概否定为纯统计幻觉。

反面证据同样重要：Tharavanij et al. (2017) 在泰国 SET50 上**同时**跑了 MYR 与 CL 两种退出，覆盖 1/3/5/10 日持有期，结果绝大多数形态的均值收益与零无统计差异，少数显著案例波动极高，二项方向检验也无法可靠预测方向。也就是说，CL 口径的正结果并非跨市场普适结论。

### 2.2 新兴市场异质性为何不能外推

台湾 2002–2008（Lu, Shiu & Liu 2012）、台湾 1992–2009（Lu 2014）与中国 A 股 1999–2008（Zhu, Atri & Yegen 2016）的正结果均来自特定市场、特定历史样本期与特定分组（例如 Zhu et al. 2016 既报告低流动性股上的看跌信号，也报告高流动性小盘股上的看涨信号）。市场参与者结构（如机构化与量化占比变化）、涨跌停板、卖空限制与微观流动性演化是待独立检验的候选机制假说，上述历史样本结论**不能直接外推到当前 A 股、美股或 24/7 加密永续**。

---

## 3. TA-Lib 源码级工程陷阱与跨市场结构性退化

### 坑 1：`CDLENGULFING` 的 ±80 与 ±100 静默漏检

`src/ta_func/ta_CDLENGULFING.c` L137–L139 的输出表达式先取 $\pm80$，仅在 `O_t != C_{t-1}` 且 `C_t != O_{t-1}` 成立时才异或升级为 $\pm100$。这项放宽来自 2009 年按 Greg Morris 规则允许“实体一端对齐”。

后果是策略侧若硬写 `signal == 100`，会**静默丢弃**所有一端对齐的吞没形态。注意区分不同的 K 线聚合契约：在**强制顺延开盘价**（`O_t := C_{t-1}`，如部分合成 K 线、标记价快照或无缝拼接源）的数据契约下，`O_t == C_{t-1}` 必然成立，看涨/看跌吞没将几乎全部落入 `±80`；而在**非重叠成交时间桶**（各桶分别取桶内首笔成交为 `O_t`、末笔成交为 `C_t`）下，相邻两笔成交价可以不同，仍可能触发 `±100`。因此不能仅凭“24/7 市场”先验推断 `±80` 占比高于股票，必须按目标数据源实际统计 `O_t == C_{t-1}` 比例与 `±80` 占比。同时 `Lookback()` 固定为 2，函数既不检查前序趋势，也不设最小实体尺寸，一根微小阳线吞没一根微小阴线同样计入。

### 坑 2：锤子线/上吊线无趋势校验，且同一根 K 线可同时输出 +100 与 −100

锤子线与上吊线的代码几乎逐字相同，差别只在最后一组“贴近前一根”的判据：锤子线是 $O_t$ 或 $C_t$ 之一**低于或等于** $L_{t-1}+\eta_{t-1}$（OR），上吊线是 $O_t$ 与 $C_t$ **同时高于或等于** $H_{t-1}-\eta_{t-1}$（AND）。两者都不校验多期前序趋势，`ShadowLong` 又只有 $1.0\,B_t$。

当 $H_{t-1}-L_{t-1}\le 2\eta_{t-1}$（前一根振幅很小）时，两个可行域重叠为 $\big[H_{t-1}-\eta_{t-1},\ L_{t-1}+\eta_{t-1}\big]$，同一根 K 线因此可以同时满足两端。两函数的 `Lookback()` 均为 11（即至少需输入 12 根 K 线、从索引 11 起产出首个有效值）；下面这组 12 根数值按源码不等式逐项成立（`t-11` 仅作有效预热行，不进入 $t$ 处 10 根均值窗）：

| 位置 | 开 Open | 高 High | 低 Low | 收 Close | 说明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| $t-11$（索引 0） | 99.20 | 100.00 | 99.00 | 99.70 | 满足 `Lookback=11` 的初始预热行 |
| $t-10$ 至 $t-2$（共 9 根） | 99.20 | 100.00 | 99.00 | 99.70 | 全幅 1.00，实体 0.50 |
| $t-1$（索引 10） | 100.05 | 100.20 | 100.00 | 100.15 | 全幅 0.20，实体 0.10 |
| $t$（索引 11） | 100.10 | 100.30 | 99.60 | 100.25 | 实体 0.15，下影 0.50，上影 0.05 |

代入窗口得 $\overline{B}^{(10)}_{<t}=0.46$、$0.1\,\overline{R}^{(10)}_{<t}=0.092$、$\eta_{t-1}=0.2\times1.00=0.20$。逐项核对：

- 小实体：$B_t=0.15<0.46$ ✓；上影极短：$U_t=0.05<0.092$ ✓；长下影：$D_t=0.50>1.0\times0.15$ ✓。
- 锤子线（OR 走 $O_t$ 分支）：$O_t=100.10\le L_{t-1}+\eta_{t-1}=100.20$ ✓。
- 上吊线（AND 双条件）：$O_t=100.10\ge H_{t-1}-\eta_{t-1}=100.00$ 且 $C_t=100.25\ge100.00$ ✓。

于是同一根 K 线同时得到 `CDLHAMMER = +100` 与 `CDLHANGINGMAN = -100`。两者在教科书里分属底部与顶部反转，但在源码里仅通过前根低/高点邻近判据（OR vs AND）区分，均未校验多期前序趋势。任何把二者相加做净信号的组合都会在这一根上归零，把二者分别做多空配对则直接自相抵消。

### 坑 3：`CDLMORNINGSTAR` 的严格实体跳空受 K 线聚合契约支配

`src/ta_func/ta_CDLMORNINGSTAR.c` L190–L197 要求第 2 根星线的开盘与收盘**同时严格低于**首根阴线的实体下端 $\min(O_{t-2},C_{t-2})=C_{t-2}$，再叠加 `optInPenetration = 0.3` 的第三根穿透要求。这是股票日线“隔夜跳空”语义的直接编码。

其跨市场触发行为严格取决于**数据聚合契约**：若 24/7 连续市（或合成 K 线源）按“下一根开盘价强等于上一根收盘价（$O_{t-1}=C_{t-2}$）”构造，则 $O_{t-1}<C_{t-2}$ 恒为假，无论桶内行情如何剧烈波动都**永远无法**触发 `CDLMORNINGSTAR`；而在非重叠逐笔成交桶（$O_{t-1}$ 取该桶首笔成交）下，只要跨桶首末成交存在向下跳价，仍可能满足跳空条件。因此该识别器在连续市场上的命中率高度敏感于行情聚合规则，必须先审计数据契约再评估触发频率。

### 坑 4：`TA_SetCandleSettings` 修改进程级全局状态引发并发写竞争

`src/ta_common/ta_global.c` L298–L357 的 `TA_SetCandleSettings` 直接读写进程级全局结构体 `TA_Globals->candleSettings`，无线程局部存储。所审计的 batch 实现（如 `ta_CDLHAMMER.c` L103–L114）会在函数入口将设置值拷贝至局部变量，因此**全局设置冻结后的并发只读调用本身不必串行**；但只要存在并发修改配置（某线程调用 `TA_SetCandleSettings` 而其他线程正在进入调用或持有活跃流），就会产生未定义的数据竞争与无报错的参数串扰。正确做法是：仅在无活跃 TA 调用与无打开流时变更全局配置；若要并发测试多组不同阈值，则必须进程隔离。

### 坑 5：时间桶切分与时区混叠（Bar-Clock Aliasing）

蜡烛形态不是价格轨迹的坐标无关属性，而是“先切桶、再在桶内取 OHLC”的产物。同一段行情用 UTC 00:00 与交易所本地 00:00 切日线，或把 4H 锚点从 00/04/08 平移到 01/05/09，都**可能改变**开盘价、影线长度与实体位置，从而改变形态集合：原本满足启明星实体跳空的三根 K 线可能因边界平移 1 小时而不再跳空，原本的锤子线也可能因下影线被拆入相邻桶而消失；夏令时切换还会额外制造 23/25 小时日桶。上线前必须固定数据契约——明确交易所时区、切分锚点、时间边界归属（左闭右开 `[t0, t1)` 或左开右闭 `(t0, t1]`）、空桶处理与夏令时规则，并在不同锚点下抽检命中率稳定性。

---

## 4. 现代量化替代范式：离散标志升级为连续无量纲 OHLC 特征

把上述离散输出码（如四类核心函数的 `{+100, +80, 0, -80, -100}` 或确认型函数的 `±200`）直接喂给线性模型或做阈值过滤，本质上是在丢弃幅度信息、放大边界抖动（阈值附近 1 个 tick 就翻转符号），并把“形态是否出现”硬编码成不可微的阶跃。更稳健的做法是保留同一批几何信息，但输出**连续、无量纲、无前视**的特征：

| 特征 | 公式 | 对应离散形态的哪一部分 |
| :--- | :--- | :--- |
| 日内位置 IBS | $(C_t-L_t)/(H_t-L_t)$ | 收盘相对当日区间的位置 |
| 下影线占比 | $(\min(O_t,C_t)-L_t)/(H_t-L_t)$ | 锤子线/上吊线的长下影 |
| 上影线占比 | $(H_t-\max(O_t,C_t))/(H_t-L_t)$ | 射击之星/倒锤的拒绝上沿 |
| 实体强度 | $\lvert C_t-O_t\rvert/\overline{\text{TR}}^{(14)}_{<t}$ | `BodyLong` / `BodyShort` 的相对实体 |
| Alpha158 `kbar` 族 | `KMID`, `KLEN`, `KUP`, `KLOW`, `KSFT` | 实体方向、全幅、上下影与收盘偏移 |

按 `microsoft/qlib`（`qlib/contrib/data/loader.py` L104–L125）的 `Alpha158` `kbar` 定义，除以 `open` 去量纲的五个基础特征为 `KMID = (close-open)/open`、`KLEN = (high-low)/open`、`KUP = (high-max(open,close))/open`、`KLOW = (min(open,close)-low)/open`、`KSFT = (2*close-high-low)/open`（源码另提供除以 `high-low+1e-12` 的 `KMID2` / `KUP2` / `KLOW2` / `KSFT2`）；它们与蜡烛几何量一一对应，只是把布尔判据换成了连续实数。

若希望构造**单根当期几何得分**（注意：该得分刻意省去了前根位置判据与历史均值硬阈值，并非 TA-Lib 锤子线判据的等价平滑），可在合法 OHLC 且 $R_t>0,\ \text{ATR}_{t-1}>0$ 时定义为：

$$H^{\ast}_t=\frac{D_t}{R_t}\cdot\Big(1-\frac{U_t}{R_t}\Big)\cdot\exp\!\Big(-\frac{1}{2}\Big(\frac{B_t}{\text{ATR}_{t-1}}\Big)^{2}\Big)\in[0,1]$$

当 $R_t=0$（一字平盘）或 $\text{ATR}_{t-1}\le 0$ 时显式置为 `NaN`（或按策略契约置中性值 `0`），避免引入带绝对价格单位的固定 $\epsilon$ 破坏价格缩放不变性。三项分别刻画“下影线占比高”“上影线占比低”“实体相对近期真实波幅小”，消除了布尔阈值悬崖。

```python
import numpy as np
import pandas as pd

def ohlc_features(df: pd.DataFrame) -> pd.DataFrame:
    """单标的、按时间严格升序输入的纯因果连续 OHLC 特征（t 行仅在 t 收盘后可用）。"""
    o, h, l, c = (df[k].astype(float) for k in ("open", "high", "low", "close"))
    valid_ohlc = np.isfinite(o) & np.isfinite(h) & np.isfinite(l) & np.isfinite(c) & (h >= l)
    flat_valid = valid_ohlc & (h == l)
    rng = (h - l).where(valid_ohlc & (h > l))
    o_pos = o.where(valid_ohlc & (o > 0.0))      # 掩蔽 <=0 开盘价，避免 inf 污染
    body = (c - o).abs().where(valid_ohlc)
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    atr = tr.where(valid_ohlc).rolling(14, min_periods=14).mean().shift(1)
    up, dn = np.maximum(o, c), np.minimum(o, c)

    f = pd.DataFrame(index=df.index)
    f["ibs"] = ((c - l) / rng).where(~flat_valid, 0.5)            # 仅对有效平盘置 0.5，保留真缺失 NaN
    f["lower_shadow_r"] = ((dn - l) / rng).where(~flat_valid, 0.0)
    f["upper_shadow_r"] = ((h - up) / rng).where(~flat_valid, 0.0)
    f["body_atr"] = body / atr.where(atr > 0.0)
    f["kmid"] = (c - o) / o_pos
    f["klen"] = (h - l) / o_pos
    f["kup"] = (h - up) / o_pos
    f["klow"] = (dn - l) / o_pos
    f["ksft"] = (2.0 * c - h - l) / o_pos
    return f
```

调用契约：输入 `df` 须为**单标的、按时间严格升序**的真实成交 OHLC，所有列仅在第 $t$ 根收盘完成后可用（不可在当根未收盘前交易）；`ATR` 经 `shift(1)` 确保分母只取第 $t$ 根之前的已实现波动（$\text{ATR}_{t-1}$），代价是多一根 K 线的滞后。代码将有效一字平盘（`H == L`）与真缺失行情严格区分，且不使用 `clip` 掩盖除零 `inf`；若进入横截面模型，再按期做横截面去极值与标准化，严禁跨期回填统计量。

---

## 5. 失效方式、反面证据与生产审计红线

- **多重检验与数据窥探**：可枚举的形态规则数量远超直观感受，Duvinage, Mazza & Petitjean (2013) 在 30 只 DJIA 成分股的 5 分钟数据上就构造出约 83–85 条规则。任何“我筛出的 5 个形态样本外很稳”的结论，都必须先过 White's Reality Check 与 Hansen's SPA（Lu, Chen & Hsu 2015 用的是 Step-SPA），否则只是把搜索空间藏在报告之外。
- **CL 退出的理想成交假设与账户约束**：事前固定每日平仓 $1/n$ 的计划在操作上可执行，但 CL 回测通常假设恰好以每日收盘价无摩擦成交。真实收盘拍卖存在冲击与滑点，T+1、停牌、涨跌停与融券约束会阻断部分退出路径，必须按目标市场与订单规模实测折损。
- **交易成本与流动性分组差异**：台湾样本的双边 0.10% 成本（Lu 2014）与三日反转的 0.5% 成本（Lu, Chen & Hsu 2015）不能直接套用于不同市值与市场；Zhu, Atri & Yegen (2016) 既包含低流动性股分组（价差与冲击较高），也包含高流动性小盘股分组，上线前须按目标标的与下单体量重新估算双向摩擦。
- **OHLC 信息维度有限与待检验过滤假设**：蜡烛图只编码 OHLC 四个价位，不包含成交量、主动买卖方向与盘口撤单信息。实务上常提出用成交量异常、订单流（CVD）或波动率状态做二次过滤的假设，但 Tharavanij et al. (2017) 已表明简单叠加 %D / RSI / MFI 指标过滤普遍不能提升盈利性，任何附加过滤都须独立做样本外与多重检验验证。
- **阈值随波动结构漂移**：TA-Lib 的相对阈值取自前 10 根或 5 根（或当期自身）范围量，波动率切换时绝对门槛同步漂移，把离散形态标签当作平稳特征直接入模容易引入结构性非平稳。

### 上线前 5 条可执行审计红线

1. **全局设置生命周期隔离**：仅在无活跃 TA 调用且无打开流时修改 `TA_SetCandleSettings`，并锁定基准配置；冻结后的只读调用可并发，但若需同时运行多套不同阈值，必须使用进程隔离。
2. **按函数与版本全枚举输出码**：禁止假设全库只有 `±100/0`——需按具体函数与锁定版本枚举全部合法输出码（例如 `CDLENGULFING` 含 `±80`、`CDLHIKKAKE` 含 `±200`），并统计各输出码占比与目标数据源的 `O_t == C_{t-1}` 对齐率。
3. **冲突记录与显式消歧**：原始 `CDLHAMMER` 与 `CDLHANGINGMAN` 在窄幅前根后可能同根双触发；生产流程应记录原始冲突率、禁止直接净额相加，仅在叠加明确前序趋势/位置互斥规则后才做互斥性断言。
4. **完整时间桶数据契约**：把交易所时区、切分锚点、时间边界归属（左闭右开或左开右闭）、开盘价聚合方式（桶内首笔成交 vs 顺延前收）、空桶填充与夏令时规则写入契约，并在备选锚点下抽检命中率与收益敏感性。
5. **实盘约束退出与敏感性对照**：用目标市场的逐日滑点、冲击成本与账户制度约束（T+1、停牌、涨跌停、做空/借券可得性）检验所选退出规则（如 CL 分批退出），并将 MYR 固定期退出作为敏感性对照并列汇报，明确区分机制稳健性与退出规则依赖。

---

## 关联卡片

- [平均 K 线 Heikin-Ashi、砖形图 Renko 与回测成交价幻觉](heikin-ashi-and-renko-bars.md)
- [ICT/SMC 量化形式化：FVG 缺口、BOS/CHoCH 与订单块](smart-money-concepts-fvg-ob.md)
- [经典 RSI、2 周期 Connors RSI 与日内位置指标 IBS](rsi-connors-and-ibs.md)
- [Qlib Alpha158/360 与 KunQuant 表达式因子体系](alpha158-and-expression-engines.md)
- [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](technical-indicator-computation-pitfalls.md)
- [回测十二大陷阱](../03-backtesting-validation/twelve-backtest-pitfalls.md)
- [艾略特波浪与斐波那契比率的数学不可证伪性与实证否定证据](elliott-wave-and-fibonacci-empirical-falsification.md)
- [经典几何图表形态：核回归算法、前视泄露与跨时代实证](classical-chart-patterns-algorithms-lookahead-and-empirical-evidence.md)
