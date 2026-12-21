---
id: ind-ranking-losses-conformal-prediction-and-factor-crowding
title: "截面排序损失、非交换共形预测与因子拥挤对称正交：预测到组合的三层现代校准"
domain: 09-indicators-factors
subdomain: alpha-factors
kind: concept
markets: [equities, futures, crypto-perp, multi-asset]
tags: [learning-to-rank, lambdarank, listnet, ic-loss, sharpe-loss, conformal-prediction, adaptive-conformal-inference, enbpi, factor-crowding, comomentum, symmetric-orthogonalization]
evidence: peer-reviewed
sources:
  - "Burges, C. J. C. (2010), From RankNet to LambdaRank to LambdaMART: An Overview, Microsoft Research Technical Report MSR-TR-2010-82"
  - "Cao, Z., Qin, T., Liu, T.-Y., Tsai, M.-F., & Li, H. (2007), Learning to Rank: From Pairwise Approach to Listwise Approach, Proc. 24th International Conference on Machine Learning (ICML), MSR-TR-2007-40"
  - "Zhang, Z., Zohren, S., & Roberts, S. (2020), Deep Learning for Portfolio Optimization, The Journal of Financial Data Science, 2(4), 8–20, arXiv:2005.13665"
  - "Gibbs, I., & Candès, E. (2021), Adaptive Conformal Inference Under Distribution Shift, Advances in Neural Information Processing Systems 34 (NeurIPS 2021)"
  - "Xu, C., & Xie, Y. (2021), Conformal Prediction Interval for Dynamic Time-Series, Proc. 38th International Conference on Machine Learning (ICML), PMLR 139:11559–11569"
  - "scikit-learn-contrib/MAPIE (BSD-3-Clause), mapie/regression/time_series_regression.py（practitioner 源码审计：TimeSeriesRegressor 的 update 滚动残差队列与 adapt_conformal_inference；update 内 gamma 默认 0.0 且已弃用）"
  - "Klein, R. F., & Chow, V. K. (2013), Orthogonalized factors and systematic risk decomposition, The Quarterly Review of Economics and Finance, 53(2), 175–187"
  - "Lou, D., & Polk, C. (2022), Comomentum: Inferring Arbitrage Activity from Return Correlations, The Review of Financial Studies, 35(7), 3272–3302"
  - "Asness, C., Chandra, S., Ilmanen, A., & Israel, R. (2017), Contrarian Factor Timing is Deceptively Difficult, The Journal of Portfolio Management, 43(5), 72–87"
  - "国盛证券研究所，林志朋、刘富兵（2019-03-11），《量化专题报告：因子择时的三个标尺——因子动量、因子离散度与因子拥挤度》，BigQuant 解析页（secondary，券商回测，无公开代码）"
updated: 2026-12-21
summary: "截面预测的损失函数、区间的不确定性校准与因子的共线处理是三件独立的事；把它们混成一个端到端目标，是宽截面过拟合的主要来源。"
---

# 截面排序损失、非交换共形预测与因子拥挤对称正交：预测到组合的三层现代校准

> **核心判断**：从"预测收益"到"持有组合"之间有三层相互独立的校准，每一层都有各自的数学对象：损失函数决定优化关注截面的哪一段，共形预测给出无分布假设的区间宽度，对称正交决定多个共线因子如何共享解释力。三层可以用同一个神经网络端到端串起来，但串起来之后每一层的失效边界会互相掩盖——端到端夏普损失把排序损失与仓位约束混在一个标量里，一旦样本外崩掉，无法判断是信号错、区间错还是正交化把噪声放大了。工程上应先分层验证，再考虑合并。

---

## 1. 目标函数错配：MSE 为什么不适合选股

截面多空策略消费的是**头尾两段的相对顺序**，不是全样本的绝对精度。MSE 的梯度被极端收益主导：涨 30% 的股票贡献的误差是涨 3% 的 100 倍，容量被花在拟合少数极值上，而组合只在多空各取 10% 的尾部，中间 80% 的排序精度完全闲置。

三代方案，复杂度与适配性不同：

| 损失 | 优化对象 | 计算复杂度 | 金融上的主要问题 |
| :--- | :--- | :--- | :--- |
| MSE | 全截面绝对误差 | $O(N)$ | 被极端收益主导，与多空头尾目标错配 |
| Pairwise（RankNet） | 同一截面内两两偏序 | $O(N^{2})$ | logistic 偏序概率下的交叉熵，尾部权重仍均等 |
| LambdaRank / LambdaMART | 加权偏序，权重为交换排名的指标变化 | $O(N^{2})$ | 需要离散相关性标签，金融上须人为构造 |
| Listwise（ListNet） | 整条列表的 Top-1 概率分布 | $O(N)$ | 目标分布构造依赖标签标准化与温度 |
| 可微 IC | 截面相关系数 | $O(N)$ | 对极值敏感，须先做截面排名或缩尾 |
| 端到端夏普 | 扣费后的组合风险调整收益 | $O(N)$ | 宽截面自由度爆炸，极易过拟合协方差噪声 |

Pairwise 的起点是 RankNet：对同截面内满足 $y_i>y_j$ 的一对股票，定义 $P_{ij}=\sigma\left(s_i-s_j\right)$，其中 $\sigma$ 为 logistic 函数，损失为该偏序的交叉熵

$$
C_{ij}=-\log P_{ij}=\log\left(1+e^{-\left(s_i-s_j\right)}\right)
$$

对得分求导得 $\partial C_{ij}/\partial s_i=-1/\left(1+e^{s_i-s_j}\right)$，即梯度随分差饱和：一旦模型已经把这一对排对且分差足够大，梯度自动趋零。这个性质让 RankNet 比 MSE 稳健，但它仍然**对所有配对一视同仁**，而组合只关心头尾。

LambdaRank 的修正是直接在梯度上乘一个权重，而不去构造新的可微损失：

$$
\lambda_{ij}=-\frac{\sigma}{1+e^{\sigma\left(s_i-s_j\right)}}\left|\Delta \mathrm{NDCG}_{ij}\right|
$$

$\left|\Delta \mathrm{NDCG}_{ij}\right|$ 是交换 $i$ 与 $j$ 的名次后排序指标的变化量。因为 NDCG 按排名位置做对数折扣，**头部名次互换权重最大**（若要严格对齐多空两条截断线，需自定义对应多空截断的指标变化 $|\Delta Z_{ij}|$ 替代标准 NDCG）。Burges (2010) 的这条推导链，本质是把"指标不可微"转化成"梯度可乘权重"。

LambdaMART 用树模型拟合这些 $\lambda$ 梯度，是这套方法最常见的落地形态，代价是 $\left|\Delta \mathrm{NDCG}\right|$ 需要**离散的相关性等级**，而收益是连续含噪的。按截面分位分桶会带来边界不稳定：同一只股票在相邻两日可能跨档，梯度随之跳变。

ListNet 走另一条路：把排序问题变成分布匹配。定义得分分布与标签分布

$$
P_s(i)=\frac{e^{s_i}}{\sum_{k=1}^{N}e^{s_k}},\qquad P_y(i)=\frac{e^{y_i}}{\sum_{k=1}^{N}e^{y_k}},\qquad L=-\sum_{i=1}^{N}P_y(i)\log P_s(i)
$$

交叉熵把 $O(N^{2})$ 的配对数量降到 $O(N)$，且天然是 listwise 的（每个样本的梯度都依赖全截面得分）。**金融上的关键前提**：$P_y$ 的温度由标签绝对尺度决定。若 $y$ 是原始收益（量级 $10^{-2}$）而 $s$ 是模型得分（量级 $10^{0}$），$P_y$ 接近均匀、$P_s$ 接近 one-hot，交叉熵退化成"猜最大值"，排序信息几乎全丢。因此必须先对 $y$ 做截面标准化或排名映射——这不是可选细节，而是 ListNet 能否工作的前提。

---

## 2. 可微 IC 与端到端夏普：能到哪一步

比排序损失更贴目标的两种写法是直接优化截面相关性与组合夏普。

Pearson IC 损失把负的截面相关系数当作损失：

$$
\mathcal{L}_{\mathrm{IC}}=-\frac{\sum_{i=1}^{N}\left(s_i-\bar s\right)\left(r_i-\bar r\right)}{\sqrt{\sum_i\left(s_i-\bar s\right)^{2}}\sqrt{\sum_i\left(r_i-\bar r\right)^{2}}}
$$

它可微、$O(N)$、与因子评价口径一致。问题是对极值敏感：$+50\%$ 的异常收益同时拉动分子与分母，梯度由少数样本决定。实务上须先对 $r$ 做截面排名或缩尾，此时 IC 退化成 Spearman 型目标，与排名的差别只剩一个单调映射。

端到端夏普损失更进一步，让网络直接输出权重：

$$
R_t=w_t^{\top}r_{t+1}-c\left\|w_t-w_{t-1}\right\|_1,\qquad \mathcal{L}_{\mathrm{Sharpe}}=-\frac{\operatorname{Mean}\left(R_t\right)}{\operatorname{Std}\left(R_t\right)+\varepsilon}
$$

$c$ 是单边成本系数（量纲为每单位换手的收益扣减），$\varepsilon$ 只为避免分母为零。Zhang, Zohren & Roberts (2020) 用该目标在低维 ETF 组合上端到端训练，并报告相对均值-方差基线的优势。

**边界必须说清楚**：其实验标的是**低维跨资产 ETF 组合**（自由度远小于全市场个股截面、协方差较稳定）。搬到千股宽截面后，每个调仓周期只提供一个标量 $R_t$ 作为监督，却要为上千标的输出权重，梯度噪声远大于信号，表现是训练集夏普极高、样本外换手失控。缓解只有三条且都要付代价：把权重参数化成少数因子暴露（降维）、加强 $L_1$ 与换手惩罚、或先用排序损失预训练再只微调最后几层。

$\varepsilon$ 的量纲必须与 $\operatorname{Std}(R_t)$ 一致（每期收益）；若把收益放大成百分比数值却沿用教程里的 $10^{-8}$，它相对标准差就不再可忽略，损失被系统性偏置。

---

## 3. 非交换时序共形预测：ACI 与 EnbPI

标准 split conformal 的覆盖保证依赖样本**可交换性**；金融时序既有波动率聚集又有体制漂移，该前提直接不成立，需改用在线更新置信水平的方法。

### 3.1 ACI 的更新律与覆盖界

Adaptive Conformal Inference（Gibbs & Candès, 2021）在每一步用当前置信水平 $\alpha_t$ 构造区间 $\hat C_t(\alpha_t)$，观测到真实值后计算失配指示 $\mathrm{err}_t=\mathbf{1}\left\{Y_t\notin\hat C_t(\alpha_t)\right\}$，并按

$$
\alpha_{t+1}=\alpha_t+\gamma\left(\alpha-\mathrm{err}_t\right)
$$

更新，$\gamma>0$ 为步长，$\alpha$ 是名义误覆盖率（区间覆盖率目标为 $1-\alpha$）。对**任意**分布漂移序列，只要 $\alpha_t$ 被约束在合理范围内，就有

$$
\left|\frac{1}{T}\sum_{t=1}^{T}\mathrm{err}_t-\alpha\right|\le\frac{\max\left(\alpha_1,1-\alpha_1\right)+\gamma}{\gamma T}=O\!\left(\frac{1}{\gamma T}\right)
$$

这个界只用望远镜求和：把更新律从 $t=1$ 加到 $T$ 得 $\gamma\left(T\alpha-\sum_t\mathrm{err}_t\right)=\alpha_{T+1}-\alpha_1$，偏差完全由**端点值之差**决定，不依赖任何分布假设。代价是它只约束平均，因此必须保证 $\alpha_t$ 不跑出量级——这正是"$\alpha_t\le 0$ 时区间退化为 $\mathbb{R}$"的作用：$\mathrm{err}_t$ 恒为 $0$，更新式成为 $\alpha_{t+1}=\alpha_t+\gamma\alpha>\alpha_t$，水平自动回升；镜像地 $\alpha_t\ge 1$ 时区间为空集、$\mathrm{err}_t$ 恒为 $1$，水平被拉回。

**数值自检**：取 $\alpha=0.1$、$\gamma=0.01$、$\alpha_t=0.05$。若当期失配（$\mathrm{err}_t=1$），$\alpha_{t+1}=0.05+0.01\times(0.1-1)=0.041$，水平下降意味着区间变宽，符合"刚漏掉一次就要更保守"。若未失配，$\alpha_{t+1}=0.051$，区间略微收窄。长期看 $\mathrm{err}$ 的均值收敛到 $0.1$，与"90% 覆盖"一致。

### 3.2 三条必须写进实现文档的硬约束

**第一，只保证长期边际覆盖，不保证步级条件覆盖。** 上界约束的是均值，完全可以出现"前 90 步覆盖 95%、后 10 步覆盖 60%"而均值仍接近 $1-\alpha$。危机期连续漏覆盖与平静期过度覆盖互相抵消，因此不能用"长期覆盖率达标"证明风控有效。

**第二，$h$ 步预测必须把更新延到 $t+h$。** 若预测 5 日收益，第 $t$ 期的 $\mathrm{err}_t$ 要到 $t+5$ 才能观测，更新频率从每步一次降到每 $h$ 步一次。上界里的 $T$ 是**更新次数**而非观测数，有效收敛速度因此慢了 $h$ 倍；要保持同样的适应速度就得把 $\gamma$ 放大约 $h$ 倍，而这又加剧边界振荡。用未结算的中间价提前更新 $\alpha$ 一律是前视。

**第三，$\gamma$ 的两侧代价不对称。** 从 $\alpha_t=-\delta$ 恢复到 $0$ 约需 $\delta/(\gamma\alpha)$ 步：取 $\delta=0.05$、$\gamma=0.01$、$\alpha=0.1$ 需 50 步，这期间区间一直是全实数轴，缩仓信号等于失效。$\gamma$ 太大则水平在边界反复穿越，宽窄区间交替振荡。工程上应把 $\gamma$ 与调仓周期绑定，而非数据频率。

### 3.3 EnbPI 与开源实现的实际行为

EnbPI（Xu & Xie, 2021）绕开数据切分：训练 bootstrap 集成模型，用**留一残差**（每个样本由未见过它的那批模型预测）构造滑动残差队列，取其分位数作为区间半宽。其理论保证依赖误差序列的弱相依/强混合与近似平稳，结构性断点前仍需 ACI 式水平修正来加速适应。

开源实现可参照 MAPIE（BSD-3-Clause）的 `TimeSeriesRegressor`（`method="enbpi"` / `"aci"`）：`update()` 用 `np.roll` 把新残差压入固定长度队列并覆盖最旧段，其中 `gamma` 已为无操作的弃用默认参数 `0.0`，真正的 ACI 自适应更新改由独立方法 `adapt_conformal_inference()` 承担（并在内部将 $\alpha_t$ 裁剪至 $[0,1]$）——**只调用 `update()` 时它只是滚动残差分位数，没有自适应水平修正**；把默认配置当 ACI 用是这类库最常见的误读。

### 3.4 量化不确定性缩仓接口

把区间宽度转成仓位是纯工程约定，没有理论最优形式。可用的接口是

$$
w_t^{\text{adj}}\propto\frac{w_t^{\text{raw}}}{\max\left(W_t,W_{\min}\right)},\qquad W_t=\left|\hat C_t(\alpha_t)\right|
$$

$W_{\min}$ 是宽度下限，防止区间极窄时杠杆被放大到无界。性质要读准：它按**不确定性比例的倒数**缩仓，$W_t$ 翻倍则仓位减半；但它不区分不确定性来自波动率上升还是模型失配，后者缩仓只是掩盖模型问题。$W_{\min}$ 直接决定最大杠杆，必须与账户硬限额联动。

---

## 4. 因子拥挤度监测与对称正交合成

### 4.1 拥挤度的四个观测面

因子拥挤是"同一套信号被太多资金同向持有"，数据上留下四类痕迹：

1. **多空腿内部的异常相关性**。Lou & Polk (2022) 提出的 Comomentum 分别计算动量多头组与空头组**各自内部**个股的高频异常收益成对相关性（已控制常见风险因子），再对两腿取平均。机制是：资金集中建仓同一批股票时，残差收益被共同资金流驱动，相关性上升；论文实证高 Comomentum 预示后续动量收益强烈反转与左偏崩盘风险。
2. **估值扩散**。多头组与空头组的估值分位差（如 B/P 中位数之比）的历史 Z-score，极端值意味着定价已偏离到需要新增资金才能维持的水平。
3. **空头持仓与借券成本**。空头腿的借券费率与占流通股比例处于极端分位，说明空头侧已无新增容量。
4. **流动性恶化**。拥挤腿的 Amihud 非流动性与特质波动率同时上升，是"退出通道变窄"的直接证据。

四个面应**同时**看，单一指标的假阳性都很多。需要明确：公开文献中不存在可核验的、带官方权重的商用拥挤合成分数，本卡不给加权公式——把四个 Z-score 主观加权成 0 到 100 分，只是改名，不增加信息。

### 4.2 Löwdin 对称正交：顺序不变与最小偏离

设已按截面中心化的因子矩阵 $F\in\mathbb{R}^{N\times K}$（每列均值为零，$N$ 为股票数、$K$ 为因子数），样本协方差为

$$
S=\frac{1}{N}F^{\top}F\in\mathbb{R}^{K\times K},\qquad S=U\Lambda U^{\top}
$$

$S$ 对称半正定，$U$ 正交、$\Lambda=\operatorname{diag}\left(\lambda_1,\dots,\lambda_K\right)$。Löwdin 对称正交定义为

$$
F_{\text{sym}}=FS^{-1/2},\qquad S^{-1/2}=U\Lambda^{-1/2}U^{\top}
$$

验证正交性只需一步：

$$
\frac{1}{N}F_{\text{sym}}^{\top}F_{\text{sym}}=S^{-1/2}\left(\frac{1}{N}F^{\top}F\right)S^{-1/2}=S^{-1/2}SS^{-1/2}=I_K
$$

注意这里用的是**有偏**的 $\frac{1}{N}$，与 $S$ 的定义保持同一口径，两边约掉才成立；若 $S$ 用无偏的 $\frac{1}{N-1}$ 估计而验证式用 $\frac{1}{N}$，结果会是 $\frac{N-1}{N}I_K$ 而不是 $I_K$（反之 $S$ 用 $\frac{1}{N}$ 而验证式用 $\frac{1}{N-1}$ 则为 $\frac{N}{N-1}I_K$）。这不是数学错误，而是口径不一致，但代码审查里极易被误判成 bug。

**顺序不变性**：设列置换矩阵为 $\Pi$，则 $F'=F\Pi$ 对应 $S'=\Pi^{\top}S\Pi$，从而 $\left(S'\right)^{-1/2}=\Pi^{\top}S^{-1/2}\Pi$，于是 $F'_{\text{sym}}=F\Pi\Pi^{\top}S^{-1/2}\Pi=F_{\text{sym}}\Pi$。即正交化结果只是列被同样置换，数值完全不变。对照之下，Gram-Schmidt 按给定顺序逐个回归取残差，排在前面的因子几乎不被改动，排在后面的因子被前面所有因子的线性组合削掉，结果强烈依赖人工排序——这正是多因子合成里"换个因子录入顺序，回测结果就变"的根源。

**最小 Frobenius 偏离**：在满足 $\frac{1}{N}\left(FA\right)^{\top}\left(FA\right)=I_K$ 的所有 $A$ 中，$A=S^{-1/2}$ 使 $\left\|FA-F\right\|_{F}$ 最小。推导要点：目标展开为 $\operatorname{tr}\left(A^{\top}SA\right)-2\operatorname{tr}\left(SA\right)+\operatorname{tr}\left(S\right)$，约束为 $A^{\top}SA=I_K$，故第一项恒为 $K$；把 $A=S^{-1/2}O$（$O$ 正交）代入，约束自动满足，需要最大化的 $\operatorname{tr}\left(SA\right)=\operatorname{tr}\left(S^{1/2}O\right)$ 在 $O=I$ 处取到上界 $\operatorname{tr}\left(S^{1/2}\right)$。因此对称正交在所有正交化方案中最大程度保留了原始因子的方向与尺度，Klein & Chow (2013) 正是据此把它引入因子模型做系统性风险归因。

### 4.3 近共线因子上的噪声放大

对称正交不是无条件的改进。$S^{-1/2}$ 的最大特征值是 $\lambda_{\min}^{-1/2}$，叠加在 $F$ 上的估计误差在最小特征值方向被放大约 $\lambda_{\min}^{-1/2}$ 倍。把 1/3/6/12 月动量这类高度相关因子直接正交化，$\lambda_{\min}$ 可能小到 $10^{-4}$，放大即达 100 倍：正交后的"独立因子"装的主要是估计噪声而非新信息。

反直觉的结果是：**正交化后的样本外夏普可能显著劣于不正交的等权合成**。修法只有两条，且都须先做再正交：

1. **协方差收缩**：用 Ledoit-Wolf 型收缩把 $S$ 拉向对角阵，抬高 $\lambda_{\min}$，代价是正交化不再严格（收缩后 $S$ 与原始样本协方差不完全一致）。
2. **特征值截断或加地板**：把 $\lambda_i<\lambda_{\text{floor}}$ 替换为 $\lambda_{\text{floor}}$，或直接截断这些小特征值方向（等价于降维）。

无论走哪条，先检查条件数 $\lambda_{\max}/\lambda_{\min}$：超过 $10^{3}$ 时对称正交的数值结果已不可信，讨论"顺序不变性"没有意义——矩阵本身接近奇异。

---

## 5. Factor Timing 的样本外边界

有了拥挤度指标，最自然的冲动是用估值扩散做逆向择时：拥挤高就减仓、低就加仓。Asness, Chandra, Ilmanen & Israel (2017) 对价值、动量、防御等风格做了系统的样本外检验，结论是这件事**比看起来难得多**：

- 基于估值扩散的逆向择时样本内常有诱人的显著性，但在多元风格组合上，样本外很少能稳定改善风险调整收益；
- 关键是共线性：它本质是在组合上叠加一个隐性的价值因子暴露；若组合已有价值因子，边际信息接近于零；
- 频繁调权引入踏空风险：拥挤的最后一段，减仓往往正好错过最陡的收益。

工程结论是分层的：**把拥挤度当作极端尾部的风控护栏，不是高频择时器**。触发条件应极保守（多面指标同时进入历史极端分位且伴随流动性恶化），动作应是降杠杆或提高保证金缓冲，而不是清仓反手。中间地带的读数，正确用法是“不改变仓位，但提高监控频率”。

还要区分**拥挤度尾部护栏**与**因子动量择时**：前者是在极端分位降杠杆或提高保证金缓冲，后者是按因子自身过去收益或 ICIR 等时序信号调整因子权重，二者信号源与动作频率都不同，详见 [因子动量与择时标尺](../02-strategies/equities/factor-momentum-and-timing-rulers.md)。A 股券商国盛证券（2019）把因子动量、因子离散度与拥挤度并列为“三个标尺”，但该材料为 BigQuant 二手解析、无公开代码且含样本内参数选择，只能作 `secondary` 对照，不能当作独立复现。

---

## 6. 失效边界与反面证据

1. **排序损失不能创造信号**。它只是把火力集中到头尾；若头尾差异本身是噪声，会更彻底地拟合噪声。判断标准是分层 IC 稳定性，而非训练集 NDCG。
2. **ListNet 的温度失控是静默失败**。损失正常下降、梯度正常回传，但学到的只是"挑最大值"。上线前须检查 $P_y$ 的熵：长期接近 $\ln N$ 说明标签尺度没校准。
3. **端到端夏普在宽截面上几乎必然过拟合**。判别很朴素：训练期调仓周期数除以参数量，若远小于 10，任何夏普提升都不值得相信。
4. **共形区间不是置信区间**。它给的是边际覆盖的无分布保证，不告诉你"这一期"的覆盖概率，也不解释不确定性来源；当作条件风险度量使用会在体制切换时低估风险。
5. **长期覆盖率达标会掩盖连续的短期失效**。必须额外监控滚动窗口覆盖率与区间宽度分布，而非只看全样本均值。
6. **对称正交会放大共线噪声**，且这种放大在样本内几乎不可见——样本内 $S$ 是精确计算的，放大只发生在样本外的估计误差上。
7. **Comomentum 是同步指标而非领先指标**。相关性在拥挤形成中已上升，用它择时会在早期就报警，长期低配正在赚钱的因子。其价值在尾部识别，不在方向判断。

---

## 关联卡片

- [因子预处理、再标准化与中性化流水线：Qlib / AlphaLens 实现对照与顺序陷阱](factor-preprocessing-neutralization-and-composite-pipeline.md)
- [分位数回归与 CAViaR：Pinball 损失、动态 VaR、分位交叉修正与 (VaR, ES) 联合评分](../01-foundations/quantile-regression-caviar-and-tail-modeling.md)
- [横截面机器学习的资产定价：零基准样本外 R²、IPCA 与无套利 SDF](../02-strategies/equities/ml-empirical-asset-pricing-and-cross-sectional-models.md)
- [案例尸检：2007 年 8 月量化地震（拥挤多因子策略的连环去杠杆踩踏）](../07-postmortems-cases/case-quant-quake-2007.md)
- [Barra/Toraniko 多因子风险模型：风格因子与中性化](barra-style-factors.md)
- [随机矩阵理论（RMT）与高维协方差去噪：Marchenko-Pastur 谱与旋转不变估计量 RIE](../05-risk-portfolio/rmt-marchenko-pastur-rie-covariance-cleaning.md)
- [VaR 的次可加性缺陷、条件风险价值 CVaR/ES 与压力测试框架](../05-risk-portfolio/var-cvar-and-stress-testing.md)
- [Alpha 因子合成全链路：加权去冗余、多期限衰减、GBDT 与归因](alpha-combination-multi-horizon-and-gbdt-factor-synthesis.md)
- [因子动量与择时标尺：时序因子动量、估值逆向择时与拥挤度](../02-strategies/equities/factor-momentum-and-timing-rulers.md)
