---
id: ind-high-dimensional-financial-feature-extraction
title: "超越日频 OHLCV 的高维金融特征提取：高频降频聚合、路径签名、因果小波与跨资产图溢出"
domain: 09-indicators-factors
subdomain: alpha-factors
kind: concept
markets: [equities, crypto-perp, futures]
tags: [feature-extraction, realized-semivariance, path-signature, modwt, wavelet, tsfresh, catch22, graph-spillover]
evidence: peer-reviewed
sources:
  - "Patton, A. J., & Sheppard, K. (2015), Good Volatility, Bad Volatility: Signed Jumps and The Persistence of Volatility, Review of Economics and Statistics, 97(3), 683–697"
  - "Bollerslev, T., Li, S. Z., & Zhao, B. (2020), Good Volatility, Bad Volatility, and the Cross Section of Stock Returns, Journal of Financial and Quantitative Analysis, 55(3), 751–781"
  - "Lou, D., Polk, C., & Skouras, S. (2019), A Tug of War: Overnight Versus Intraday Expected Returns, Journal of Financial Economics, 134(1), 192–213"
  - "Chevyrev, I., & Kormilitzin, A. (2016), A Primer on the Signature Method in Machine Learning, arXiv:1603.03788"
  - "Percival, D. B., & Walden, A. T. (2000), Wavelet Methods for Time Series Analysis, Cambridge University Press"
  - "Christ, M., Braun, N., Neuffer, J., & Kempa-Liehr, A. W. (2018), Time Series FeatuRe Extraction on basis of Scalable Hypothesis tests (tsfresh), Neurocomputing, 307, 72–77"
  - "Lubba, C. H., Sethi, S. S., Knaute, P., Schultz, S. R., Fulcher, B. D., & Jones, N. S. (2019), catch22: CAnonical Time-series CHaracteristics, Data Mining and Knowledge Discovery, 33, 1821–1852"
  - "Cohen, L., & Frazzini, A. (2008), Economic Links and Predictable Returns, Journal of Finance, 63(4), 1977–2011"
  - "bottler/iisignature (MIT, 128 stars, active 2026-12)、datasig-ac-uk/RoughPy (BSD-3-Clause, 59 stars, active 2026-07)、patrick-kidger/signatory (Apache-2.0, 317 stars, last pushed 2024-01) 仓库审计"
  - "PyWavelets/pywt (MIT, 2,421 stars) 源码审计：pywt/_multilevel.py::wavedec (L49, mode='symmetric')、pywt/_mra.py::mra (L20–21, transform='swt', mode='periodization')"
  - "blue-yonder/tsfresh (MIT, 9,506 stars) 源码审计：tsfresh/feature_selection/relevance.py::calculate_relevance_table (L31–46, L126–128)、tsfresh/defaults.py (FDR_LEVEL=0.05, HYPOTHESES_INDEPENDENT=False, 实值对默认 kendall)"
  - "DynamicsAndNeuralSystems/pycatch22 (GPL-3.0, 107 stars) — 22 个典范特征实现，copyleft 传染性须前置评估"
updated: 2026-12-13
summary: "日频 OHLCV 之外仍有四类可挖信息：日内高频的符号分解、路径签名的二次变差编码、多分辨小波、跨资产经济链接；四者各自的失效点分别是聚合失真、维度爆炸、边界泄露与图时点错误。"
---

# 超越日频 OHLCV 的高维金融特征提取：高频降频聚合、路径签名、因果小波与跨资产图溢出

> **核心判断**：日频 OHLCV 已经把一天内的路径压成四个点，剩下的信息不在“更多指标”里，而在**被压缩掉的路径结构**里。四类提取路线各有明确的信息来源与失效点：日内高频的符号分解提供跨期波动率不对称，路径签名把整条路径的迭代积分编码成定长向量，多分辨小波分离不同时间尺度的成分，跨资产经济链接引入价格之外的因果通道。**它们的共同风险不是算不出来，而是算出来的特征在时点上不合法**——小波默认补边、聚合窗口跨越收盘、图边用年末年报回填，三种做法都会把未来信息搬进历史特征。

---

## 1. 日内高频降频聚合：符号分解把方差拆成两半

### 1.1 已实现半方差与符号跳跃变差

把一天切成 $n$ 个等间隔子区间，子区间对数收益 $r_{t,i}$，则已实现方差与其符号分解为：

$$
\begin{aligned}
RV_t &= \sum_{i=1}^{n} r_{t,i}^2 \\
RS_t^{-} &= \sum_{i=1}^{n} r_{t,i}^2\,\mathbf{1}\{r_{t,i} < 0\} \\
RS_t^{+} &= RV_t - RS_t^{-}
\end{aligned}
$$

符号跳跃变差取 $SJV_t = RS_t^{+} - RS_t^{-}$，在 $RV_t > 0$ 时其归一化版本落在 $[-1, 1]$：

$$
RSJ_t = \frac{RS_t^{+} - RS_t^{-}}{RV_t} = \frac{2\,RS_t^{+}}{RV_t} - 1,\qquad RV_t > 0
$$

符号自检：若整日全为上行子区间，$RS_t^{+} = RV_t$，得 $RSJ_t = +1$；若全为下行，得 $RSJ_t = -1$；上下行方差相等时为 $0$；若 $RV_t = 0$（如停牌或极低流动性全天无价变），$RSJ_t$ 未定义，必须记为缺失（`NaN`）而非 `0`。因此 $RSJ_t$ 是“好波动占比”的无量纲度量，方向单调。

Patton 与 Sheppard（2015）证明未来波动率对负收益与负跳跃的反应远强于正跳跃，跨 1 日至 3 个月的期限均成立——即波动率的持续性本身带符号。Bollerslev、Li 与 Zhao（2020）把这一分解搬到横截面：用 20 余年、近 20,000 只美股的日内数据，发现相对“好减坏”已实现半方差（即高 $RSJ$）的股票，后续横截面收益**显著更低**，在标准控制变量下稳健。

这条结论的工程含义与直觉相反：高 $RSJ$ 不是“好消息”，而是**已被过度定价的上行波动**。因子符号必须是负向——把 $RSJ$ 当正向 alpha 使用，等于系统性地做多被高估的标的。

### 1.2 隔夜与日内的收益拔河

Lou、Polk 与 Skouras（2019）在 14 个经典异象上发现：收益几乎完全在**单一时段**兑现——要么隔夜、要么日内——并在另一时段反向。机制解释是投资者客户群分割：不同时段的边际交易者不同，对同一信号的定价方向也不同。

工程上的三条硬约束：

1. **同一天的开盘缺口与日内收益是两个特征，不是一个**：把 `close/open - 1` 与 `open/prev_close - 1` 拼成一个日收益，等于把两份方向相反的 alpha 相加抵消。
2. **成交时点必须落到时段内**：隔夜信号只能在开盘时段交易，日内信号必须在收盘前平掉；若回测用“次日收盘成交”统一处理，会同时吃掉两段收益的一部分并制造虚假的容量。
3. **成本结构完全不同**：隔夜持仓承担跳空与融资成本，日内持仓承担双边点差与冲击，两者的成本不可互换——这条直接决定同一 IC 的两个时段版本在净收益上不等价。

### 1.3 成交量知情交易切片与聚合失真

“知情交易”只能通过可观测量（主动买卖不平衡、大单占比、成交价相对中价的位置）代理推断，无法直接观测。任何把它包装成确定性标签的指标都越过了观测边界，相关概念边界与画线陷阱见[订单流与聪明钱概念卡](smart-money-concepts-fvg-ob.md)。

高频降频聚合在两类标的上会系统性失真：

| 失真来源 | 机制 | 后果 |
| :--- | :--- | :--- |
| 采样稀疏 | 低流动性标的日内成交笔数少，等间隔子区间的多数格子无成交 | $RV$ 被低估、$RSJ$ 由个别大单决定，横截面上噪声主导 |
| 微盘标的的价格离散 | 最小报价单位相对价格偏高，子区间收益大量为 0 | $RS^{+}/RS^{-}$ 的符号判定退化为掷硬币，$RSJ$ 失去经济含义 |

对策不是剔除这些标的（那会引入样本选择偏差），而是在聚合前按**有效成交笔数**做加权或直接标记不可用，把“不可靠”从“值为零”里区分出来。

---

## 2. 路径签名：把整条路径的迭代积分当作特征

### 2.1 定义与三条性质

给定 $d$ 维路径 $X: [0,T] \to \mathbb{R}^{d}$，其截断到 $M$ 阶的签名是所有多重积分的集合：

$$
S(X)^{i_1 \ldots i_k} = \int_{0 < t_1 < \cdots < t_k < T} dX_{t_1}^{i_1} \cdots dX_{t_k}^{i_k},\quad 1 \le k \le M
$$

四条性质决定了它在金融特征工程里的位置：

- **时间重参数化不变**：$X$ 与其任意单调时间变换的签名相同，因此特征只捕捉“路径形状”，不捕捉“走得多快”。这对日内数据是优点（不同标的的交易节奏差异被自动抹平），对需要刻画速度的场景是缺点（须显式加入时间通道）。
- **捕捉路径顺序与非交换面积**：原始二级项的反对称部分 $\frac{1}{2}(S^{ij} - S^{ji})$ 刻画通道间的 Lévy 面积（谁先动、谁后动）；而对于离散价格的分段线性插值，洗牌恒等式（shuffle identity）使 $S^{ij} + S^{ji} = S^i S^j$，原始签名本身无法还原离散二次变差，必须通过下文 **Lead-Lag 嵌入**打破这一恒等式，才能将已实现方差与协方差编码进二级项。
- **非缩放不变（量纲敏感）**：将路径缩放为 $c X$ 时，$k$ 阶签名按 $c^k$ 放大；用于横截面对比前必须按窗口波动率归一化或取对数收益路径，否则高价或高波动标的会主导所有高阶项。
- **维度指数爆炸**：不含恒等于 1 的 0 阶常数项 $S^0 \equiv 1$ 时（主流签名库均不输出 $S^0$），截断到 $M$ 阶的非平凡特征维数为

$$
\sum_{k=1}^{M} d^{k} = \frac{d\left(d^{M} - 1\right)}{d - 1}\quad (d \ge 2;\quad d = 1 \text{ 时为 } M)
$$

（若计入常数 0 阶项 $S^0 = 1$，总维数加 1，即 $\frac{d^{M+1} - 1}{d - 1}$。）取 $d = 5$（OHLCV）、$M = 3$ 得 $5 + 25 + 125 = 155$ 维；加到 $M = 5$ 就变成 3,905 维。**通道数与阶数的幂次才是成本，不是加法**：5 个通道的 3 阶签名已经超过绝大多数日频因子集的维度。

### 2.2 Lead-Lag 嵌入：把领先滞后与二次变差写进通道

Chevyrev 与 Kormilitzin（2016）给出的拼接技巧是把每个通道复制成“延迟版 + 当期版”：

$$
t \mapsto \left(X_{t - \delta},\, X_t\right)
$$

通道数从 $d$ 变为 $2d$，签名的二级项因而包含 $\int (X_{t-\delta}^{i} - X_0^{i})\, dX_{t}^{j}$ 与单通道延迟-当期交叉面积，既编码了离散二次变差，也捕捉跨资产领先滞后与信息流方向。代价是维度随 $2d$ 呈 $O((2d)^{M})$ 暴涨：$d = 10$（Lead-Lag 后为 $2d = 20$）、$M = 3$ 时非平凡签名已达 $\sum_{k=1}^{3} 20^k = 8{,}420$ 维（含常数 0 阶项为 8,421 维），必须先做主成分或通道筛选再取签名。

### 2.3 引擎选型与维护状态

| 引擎 | 许可证 | 活跃度 | 适配场景 |
| :--- | :--- | :--- | :--- |
| `bottler/iisignature`（128★） | MIT | 2026-12 仍活跃 | C++ 后端、Python 绑定，适合批量离线计算截断签名 |
| `datasig-ac-uk/RoughPy`（59★） | BSD-3-Clause | 2026-07 活跃 | C++ 粗糙路径与签名计算引擎，活跃维护 |
| `patrick-kidger/signatory`（317★） | Apache-2.0 | 2024-01 后停更 | PyTorch 原生签名库；停更意味着新版本 PyTorch 兼容需自行维护 |

选型逻辑：离线特征生产优先 `iisignature`（MIT 且活跃），偏重粗糙路径研究可选 `RoughPy`（BSD-3-Clause），只有在必须嵌入 PyTorch 端到端梯度训练时才评估 `signatory` 并自行承担停更维护风险。

---

## 3. 多分辨小波（MODWT）的因果边界泄露

Percival 与 Walden（2000）系统化的极大重叠离散小波变换（MODWT）相对抽取式 DWT 有两个决定性优势：**时移不变**（不对系数做下采样，因此平移输入只是平移输出）与**支持任意样本长度 $N$**（不要求 $N$ 是 $2^{J}$ 的整数倍）。这两条正是金融时序需要的。

整段序列调用主流小波库之所以在回测中引入前视泄露，源于**两层独立机制**：

1. **零相位双边滤波的内部泄露（主因）**：标准多分辨分析（MRA）在 $t$ 处构造第 $j$ 层细节分量时，滤波器支撑横跨 $[t - \tau_j,\, t + \tau_j]$（尺度 $j$ 的等效滤波器长度随 $L_j = (2^j - 1)(L_1 - 1) + 1$ 增长）。只要对整段历史数组一次性做变换再按索引读取 $t$ 处系数，**所有内部时刻都直接混入了 $t$ 之后的未来观测**，与补边模式无关。
2. **边界延拓的端点污染（辅因）**：在序列两端各受滤波器支撑覆盖的区域内，补边规则决定如何伪造越界样本——`mode='symmetric'` 在右端镜像最近观测（实时场景虽无未来值，但引入人为对称失真），`mode='periodization'` 把序列尾部绕回头部（把最新数据直接混进最早期历史系数）。

源码级证据（`PyWavelets/pywt`，MIT）：

- `pywt/_multilevel.py::wavedec`（L49）默认 `mode='symmetric'`；
- `pywt/_mra.py::mra`（L20–21）默认 `transform='swt', mode='periodization'`。

后果不是“略有噪声”，而是**特征在时点上不合法**：把整段样本一次性喂给 `wavedec` 或 `mra`，再按时间索引取系数，等于用 $t$ 之后的观测计算 $t$ 处的多分辨分解。这类污染在回测里表现为“波动率与趋势分解异常平滑”，在实盘里表现为实时端点与历史值持续漂移。

正确的因果实现有两条清晰路径：

1. **严格单边因果 MODWT（推荐）**：直接按定义计算向后卷积 $W_{j,t} = \sum_{l=0}^{L_j - 1} \tilde{h}_{j,l} X_{t-l}$（仅使用 $X_{t - L_j + 1}, \ldots, X_t$）；一旦预热窗口 $L \ge L_j = (2^j - 1)(L_1 - 1) + 1$，在当前时刻 $t$ **完全不触发任何边界延拓、零前视且无边缘失真**。
2. **滚动窗口封装现有 `pywt` 函数**：在每个决策时点 $t$ 仅输入 $[t - L + 1,\, t]$ 防止未来数据进入；须明确接受一个权衡——若直接读最右端 $t$ 处系数，该点仍承受 `pywt` 右端补边带来的人为边缘失真；若改为读取内部无边界点 $t - \tau_j$，则必须接受 $\tau_j$ 期的相位滞后。

---

## 4. 自动化时序特征库：tsfresh 与 catch22 的分工

| 维度 | `blue-yonder/tsfresh`（MIT，9,506★） | `DynamicsAndNeuralSystems/pycatch22`（GPL-3.0，107★） |
| :--- | :--- | :--- |
| 特征规模 | 大量候选特征 × 每个窗口，组合爆炸 | 22 个去冗余典范特征 |
| 筛选机制 | 逐特征假设检验 + 多重检验 FDR 控制 | 无筛选，直接输出固定 22 维 |
| 计算成本 | 高（特征数与窗口数乘积爆炸） | 约 1,000 倍提速（Lubba 等，2019 的对照） |
| 许可证 | MIT，商用无约束 | GPL-3.0，**copyleft 传染**：分发衍生作品须开源 |

`tsfresh` 的筛选链路值得逐层拆开（Christ 等，2018）：

- `tsfresh/defaults.py` 默认 `TEST_FOR_REAL_TARGET_REAL_FEATURE='kendall'`（实值目标对实值特征用 Kendall $\tau$）、`FDR_LEVEL=0.05`、`HYPOTHESES_INDEPENDENT=False`；
- `tsfresh/feature_selection/relevance.py::calculate_relevance_table`（L31–46、L126–128）据此在 `HYPOTHESES_INDEPENDENT=False` 时走 Benjamini-Yekutieli 而非 Benjamini-Hochberg——BY 对任意依赖结构都控制 FDR，代价是比 BH 保守。

问题在于**行级独立性假设**。`calculate_relevance_table` 把每一行（每个“样本 × 窗口”）当作一次独立观测来做检验；而在重叠滚动窗口下，相邻行的窗口共享 $L-1$ 个观测，行间相关性接近 1。有效样本量远小于行数，检验统计量的零分布方差被系统性低估，于是 **p 值偏小**——BY 的保守性通常不足以抵消这一偏差。窗口重叠越密（步长 1 而窗口 60），虚假显著越多。

实用对策按代价从低到高：

1. **非重叠步长降采样**：将滚动步长设为不小于窗口长度 $L$ 以彻底消除窗口重叠；若保留重叠窗口，须改用块自助法或 HAC 方差调整修正显著性；
2. **块自助法**：在同一标的的连续行上做块重采样，用重采样零分布替代解析 p 值；
3. **换检验口径**：不做逐特征显著性筛选，改用基于样本外的增量 IC 或置换重要度——代价是评估次数上升，须登记试验数。

`catch22` 的价值在于把“大规模筛选”这一步整体跳过：由 Lubba 等（2019）从海量时序特征中蒸馏出的 22 个低冗余典范特征直接作为固定低维基线，尤其适合截面宽度有限的市场；不适合需要特定经济含义算子的场景（例如必须显式构造已实现半方差）。

---

## 5. 跨资产经济链接与图溢出

### 5.1 客户动量：从披露文本到可交易信号

Cohen 与 Frazzini（2008）利用 SFAS No. 131 的主要客户披露规则（占供应商销售额 $10\%$ 以上的客户须具名披露，样本平均客户营收占比约 $20\%$），构造“客户过去收益 → 供应商未来收益”的溢出信号：客户动量多空组合在原样本取得**月度毛 alpha 超过 150 bps**，且效应在小市值、分析师覆盖少的供应商中最强。

三个必须一起读的限定条件：

1. **毛 alpha**：不含交易成本、借券费与冲击。小盘供应商恰好是成本最高的那一档，净收益的折损比例远高于大盘。
2. **披露口径决定了样本**：$10\%$ 是披露门槛而非经济门槛，占比低于门槛的客户完全不出现——信号覆盖是选择性的，不是全图。
3. **效应随时间衰减**：原论文发表于 2008 年（样本期位于发表之前），此后因子被广泛引用，拥挤程度已变（衰减基准见[Alpha 工厂因子池治理：全生命周期状态机、拥挤衰减检测与动态合成的过拟合边界](../06-research-systems/alpha-factory-factor-lifecycle-and-dynamic-weighting.md)）。

### 5.2 图邻接矩阵的严格 PIT 构建纪律

把经济链接做成图特征（邻居特征加权、图溢出、图注意力）时，邻接矩阵本身就是最容易泄露的输入：

| 泄露方式 | 具体错法 | 正确做法 |
| :--- | :--- | :--- |
| **披露时点错位** | 用财年结束日作为边生效日 | 用披露文件的**实际提交日**作为边可用日，且只在提交日之后使用 |
| **回填未来关系** | 用最近一期年报的客户名单回填全部历史 | 每个历史时点只用当时已可得的最新披露，允许边随时间出现与消失 |
| **行业分类穿越** | 用当前行业分类（GICS / 申万最新版）回填历史行业图 | 使用带版本与时点的行业分类快照，或退化为不用行业图 |
| **幸存者偏差** | 图节点只保留当前仍在交易的标的 | 图必须包含当时存在、后来退市 / 被并购的节点，否则邻居特征被系统性截断 |
| **权重归一化穿越** | 用全样本的边权重均值做归一化 | 归一化常数只能来自窗口内已实现的边 |

图特征的经济含义随构建方式剧烈变化：用披露日构建的边刻画“真实供应链暴露”，用年报日构建的边刻画“财年关系 + 一次时间旅行”。后者在回测里往往表现更好——这是泄露的典型症状，而不是特征更强的证据。

---

## 6. 失效方式与反面证据

- **把 $RSJ$ 当正向因子**：Bollerslev 等的结论是高 $RSJ$ 对应更低后续收益。符号搞反的因子在样本内 IC 会呈现“显著的负值”，若流水线按 `abs(IC)` 排序入库，会静默收录一个方向错误的因子。
- **隔夜与日内混算**：合并成单一日收益后，两个方向相反的时段 alpha 互相抵消，因子看起来“无效”，实际是两个有效因子被平均掉了。
- **低频标的上的高频聚合**：成交笔数个位数的标的，$RSJ$ 的分子分母都由一两笔成交决定。这类特征在横截面上等价于噪声，且噪声与流动性因子相关，会污染整个因子池。
- **签名维度失控**：$d$ 与 $M$ 的指数关系意味着“多加一个通道”的代价是数倍维度。实践中先做主成分降到 3–5 个有效通道再取 3 阶签名，比直接对 20 个品种取 5 阶签名更可能产出可用的特征。
- **小波边界泄露**：整段序列调用 `wavedec` / `mra` 再按索引取系数，是最常见的隐性前视。它不会报错、不会产生 NaN，只会在实盘里表现为特征突然失效。
- **tsfresh 的显著性幻觉**：重叠窗口下逐行检验会批量产出“显著”特征。BY 修正在正相关结构下偏保守，但无法补救有效样本量被高估数倍的问题；筛出的特征数越多，越应怀疑筛选本身。
- **GPL 传染**：`pycatch22` 是 GPL-3.0。把它链接进闭源产品并分发，会要求整体开源；只在内部研究环境使用则不触发分发义务，但边界必须由法务确认而非工程师默认。
- **客户动量的净收益幻觉**：论文的 150 bps 是月度毛 alpha，且集中在覆盖少的小盘股。把毛 alpha 直接写进策略预期收益曲线，是这类学术因子最常见的误用。

---

## 关联卡片

- [强类型遗传规划与多目标演化因子挖掘：量纲约束、抗树膨胀、NSGA-II 与 GP-LLM 混合架构](typed-gp-and-multiobjective-alpha-mining.md)
- [因子预处理、再标准化与中性化流水线：Qlib / AlphaLens 实现对照与顺序陷阱](factor-preprocessing-neutralization-and-composite-pipeline.md)
- [ICT/SMC 量化形式化：FVG 缺口、BOS/CHoCH 与订单块](smart-money-concepts-fvg-ob.md)
- [指标计算的 6 大工程坑：预热期、重绘、共线性与对齐](technical-indicator-computation-pitfalls.md)
- [Barra/Toraniko 多因子风险模型：风格因子与中性化](barra-style-factors.md)
- [时点数据 PIT、拆股分红复权与退市偏差](../03-backtesting-validation/point-in-time-and-corporate-actions.md)
- [市场体制识别与结构断点检验：HMM、CUSUM 与波动率分层](../03-backtesting-validation/regime-detection-and-structural-breaks.md)
- [Alpha 工厂因子池治理：全生命周期状态机、拥挤衰减检测与动态合成的过拟合边界](../06-research-systems/alpha-factory-factor-lifecycle-and-dynamic-weighting.md)
- [GitHub 量化交易高含金量开源生态全景与选型指南](../06-research-systems/open-source-quant-projects-landscape.md)
