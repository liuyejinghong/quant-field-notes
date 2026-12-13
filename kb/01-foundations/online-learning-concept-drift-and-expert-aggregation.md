---
id: found-online-learning-concept-drift-and-expert-aggregation
title: "在线学习、概念漂移检测与专家聚合：遗忘因子 RLS、FTRL、Hedge 与金融假阳性"
domain: 01-foundations
subdomain: afml
kind: concept
markets: [equities, futures, crypto-perp, multi-asset]
tags: [online-learning, recursive-least-squares, forgetting-factor, ftrl, multiplicative-weights, concept-drift, adwin, page-hinkley, kswin, online-portfolio-selection]
evidence: peer-reviewed
sources:
  - "Arora, S., Hazan, E., & Kale, S. (2012), The Multiplicative Weights Update Method: A Meta-Algorithm and Applications, Theory of Computing, 8(1), 121–164, DOI: 10.4086/toc.2012.v008a006"
  - "Zinkevich, M. (2003), Online Convex Programming and Generalized Infinitesimal Gradient Ascent, Proc. 20th ICML, pp. 928–936；McMahan, H. B. et al. (2013), Ad Click Prediction: a View from the Trenches, Proc. 19th ACM SIGKDD, pp. 1222–1230（FTRL-Proximal）；Herbster, M., & Warmuth, M. K. (1998), Tracking the Best Expert, Machine Learning, 32(2), 151–178（Fixed-Share）"
  - "Li, B., & Hoi, S. C. H. (2014), Online Portfolio Selection: A Survey, ACM Computing Surveys, 46(3), Article 35, DOI: 10.1145/2512962（含 OLMAR 与 PAMR 综述）"
  - "Bifet, A., & Gavaldà, R. (2007), Learning from Time-Changing Data with Adaptive Windowing, Proc. 7th SIAM International Conference on Data Mining (SDM), pp. 443–448, DOI: 10.1137/1.9781611972771.42"
  - "online-ml/river (BSD-3-Clause, Copyright 2020 the river developers), river/drift/{adwin.py,page_hinkley.py,kswin.py} 及 Rust 核心 river/_river_rust.drift（practitioner 源码审计：默认超参与统计量构造）"
updated: 2026-12-13
summary: "在线学习的收益来自单步适应，代价是把方差与换手一并放大；遗忘因子、混合地板与漂移阈值三个旋钮决定了它是稳健自适应还是噪声放大器。"
---

# 在线学习、概念漂移检测与专家聚合：遗忘因子 RLS、FTRL、Hedge 与金融假阳性

> **核心判断**：在线学习在金融里唯一可靠的增量价值是**降低适应延迟**，而不是提高预测精度。凡是把"每天用最新一条数据更新参数"当作免费午餐的做法，都会在三个地方付账：协方差的指数膨胀、专家权重归零后无法复活、以及把波动率聚集误判成体制漂移。这三笔账都有明确的数学形式，也都有明确的工程修法，但修法本身会吃掉一部分适应速度——这个权衡才是选型的真正内容。

---

## 1. 严格无前视的时序约定

在线学习的形式化必须先钉死事件顺序，否则后面所有公式都会被前视悄悄污染。约定如下：

在时步 $t$，模型只掌握截至 $t-1$ 的信息：

1. 用 $\theta_{t-1}$（或专家权重 $w_{t-1}$）对当期做决策，得到持仓或预测 $\hat y_t$；
2. 决策锁定后，观测到当期实现值 $y_t$ 与当期特征 $x_t$；
3. 计算损失 $\ell_t(\theta_{t-1})$，更新到 $\theta_t$。

这三步的顺序不可交换。工程上还有一层容易忽略的延迟：如果决策在 $t$ 日收盘产生、$t+1$ 日成交、$t+2$ 日才结算，那么 $y_t$ 要等到 $t+2$ 才可用，更新必须按结算日对齐，而不是按信号日对齐。把未结算的浮盈当作已实现标签去更新参数，是最隐蔽的一类前视。

---

## 2. 四类更新算子与各自的失效点

### 2.1 指数遗忘递推最小二乘（RLS）

指数遗忘 RLS 最小化加权平方误差 $\sum_{\tau=1}^{t}\lambda^{t-\tau}\left(y_\tau-x_\tau^{\top}\theta\right)^{2}$，$\lambda\in(0,1]$。权重按 $\lambda^{k}$ 衰减，按权重和约定的**记忆长度**为几何级数的和：

$$
L_{\lambda}=\sum_{k=0}^{\infty}\lambda^{k}=\frac{1}{1-\lambda}
$$

$\lambda=0.99$ 对应权重和记忆长度 $L_\lambda=100$（注：若按 Kish 有效样本量 $(\sum w_k)^2 / \sum w_k^2 = \frac{1+\lambda}{1-\lambda}$ 口径，则约为 199）。跨品种调参时应当按统一记忆长度口径而不是裸 $\lambda$ 对齐。

用 Sherman-Morrison 恒等式可以把 $O(d^{3})$ 的矩阵求逆降成每步 $O(d^{2})$ 的秩一更新。记 $P_t\in\mathbb{R}^{d\times d}$ 为加权设计矩阵逆的估计、$K_t\in\mathbb{R}^{d}$ 为增益向量，则

$$
K_t=\frac{P_{t-1}x_t}{\lambda+x_t^{\top}P_{t-1}x_t},\qquad
\theta_t=\theta_{t-1}+K_t\left(y_t-x_t^{\top}\theta_{t-1}\right),\qquad
P_t=\frac{1}{\lambda}\left(P_{t-1}-K_tx_t^{\top}P_{t-1}\right)
$$

**量纲自检**：分母 $\lambda+x_t^{\top}P_{t-1}x_t$ 必须是无量纲标量。$x_t$ 的量纲是特征单位，$P_{t-1}$ 的量纲是其逆平方（因为 $P$ 近似 $(X^{\top}X)^{-1}$），二者相乘正好抵消；若特征未标准化，不同特征的量纲混在同一个 $P$ 里，增益向量各分量的尺度会相差几个数量级，这是 RLS 在原始价格上直接跑必然发散的原因。

**协方差风积（Covariance Wind-Up）** 的机理：当连续若干步 $x_t\approx 0$（低激励期，例如某类事件特征长期为零、或市场进入极低成交状态），$K_t\approx 0$，$P$ 的递推退化为 $P_t=P_{t-1}/\lambda$，于是 $P$ 按 $\lambda^{-t}$ 指数膨胀。下一次真实激励到来时，$P_{t-1}x_t$ 已经巨大，增益 $K_t$ 接近"全信新样本"，一次更新就把参数从历史均值甩到单点估计上。表现就是"平静三周后突然对一根异常 K 线过敏"。

两类修法，可以叠加：

1. **协方差正则化**：把逆协方差递推改成 $\left(P_t\right)^{-1}=\lambda\left(P_{t-1}\right)^{-1}+x_tx_t^{\top}+\delta I$，$\delta>0$。由 $P^{-1}\succeq\delta I$ 直接得到 $P\preceq\delta^{-1}I$，即 $P$ 的最大特征值被 $1/\delta$ 封顶，风积被硬性截断。$\delta$ 的代价是稳态估计有偏——它等价于假设参数在每一步都受到一个虚拟的先验样本约束。
2. **参数泄漏（leakage）**：在每步更新后对参数做收缩 $\theta_t\leftarrow(1-\gamma)\theta_t$，$\gamma\ll 1$。这不会限制 $P$，但能阻止参数在无激励期漂移到荒谬区域，并让模型在体制切换后更快忘记旧水平。

还有一个更廉价的护栏：对 $P$ 的迹设上限，超限时整体重标定。它不改变递推结构，只保证任何单步增益不会超过阈值。

### 2.2 在线梯度下降与 FTRL-Proximal

在线梯度下降（OGD）是最小假设的算子：

$$
\theta_{t+1}=\Pi_{\mathcal{K}}\left(\theta_t-\eta_t\nabla\ell_t(\theta_t)\right)
$$

在凸损失、梯度有界的条件下，取 $\eta_t\propto 1/\sqrt{t}$ 可对事后最优固定参数达到 $O(\sqrt{T})$ 的遗憾。遗憾的定义是 $\text{Regret}_T=\sum_{t=1}^{T}\ell_t(\theta_t)-\min_{\theta}\sum_{t=1}^{T}\ell_t(\theta)$，即"在线累计损失"与"事后看最优"之差。这个界只说明不比事后最优差太多，不说明能赚钱——它衡量的是学习算法本身的质量，与信号是否存在无关。

OGD 的问题在于梯度是稠密的：高维稀疏特征（事件标记、行业哑变量、盘口离散状态）上，每一步都会把所有权重推动一点点，权重永远不精确为零，实盘表现为微小但持续的头寸抖动。FTRL-Proximal 把累计梯度、近端项与正则统一在一个目标里：

$$
w_{t+1}=\arg\min_{w}\left\{g_{1:t}^{\top}w+\frac{1}{2}\sum_{s=1}^{t}\sigma_s\left\|w-w_s\right\|_2^{2}+\lambda_1\left\|w\right\|_1+\lambda_2\left\|w\right\|_2^{2}\right\}
$$

其中 $g_{1:t}=\sum_{s\le t}\nabla\ell_s(w_s)$ 是累计梯度，$\sigma_s = 1/\eta_s - 1/\eta_{s-1}$ 是逆步长增量序列（McMahan et al. 2013 原式对 $L_2$ 项常带 $\frac{1}{2}$ 因子，属等价重参数化）。$L_1$ 项使解产生精确零坐标（流式稀疏），$L_2$ 项与近端项共同保证坐标级的学习率自适应。金融上的直接价值是：一个新事件类型第一次出现时只更新它自己的坐标，不会把整个组合的权重推开。

**失效点**：FTRL 的 $L_1$ 强度 $\lambda_1$ 与特征尺度直接耦合。若特征未标准化，$\lambda_1$ 相当于对不同特征施加了不同强度的稀疏惩罚；同一组超参换到另一批特征上，稀疏模式会完全改变。

### 2.3 Hedge 与乘性权重：专家聚合

维护 $K$ 个子策略的权重 $w_{i,t}\ge 0$、$\sum_i w_{i,t}=1$。全信息反馈下每期可观测所有专家的损失 $\ell_{i,t}\in[0,1]$，Hedge 的更新是

$$
w_{i,t+1}=\frac{w_{i,t}\exp\left(-\eta\,\ell_{i,t}\right)}{\sum_{j=1}^{K}w_{j,t}\exp\left(-\eta\,\ell_{j,t}\right)}
$$

取 $\eta=\Theta\!\left(\sqrt{\ln K/T}\right)$ 时，Arora, Hazan & Kale (2012) 用统一的势函数方法证明：相对事后最佳单一固定专家的遗憾为 $O(\sqrt{T\ln K})$。这个界的含义必须读准——它保证"不会比事后最好的那一个专家差太多"，**不保证**任何一个专家是赚钱的，也不保证聚合后的组合有正夏普。

金融体制轮动会击穿这个前提。"事后最佳固定专家"在体制切换问题里本来就不存在：真正的比较对象是**分段最优**的专家序列。纯 Hedge 下，一个在体制 A 表现差、在体制 B 会反转的专家，权重按 $\exp(-\eta\sum\ell)$ 指数衰减，几十期后就低到浮点精度以下，即使体制已经切换也无法复活，因为它的权重再也不会被乘回一个可比较的量级。

修法是引入**混合地板（Fixed-Share）**：

$$
w_{i,t+1}=(1-\alpha)\cdot\frac{w_{i,t}\exp\left(-\eta\ell_{i,t}\right)}{Z_t}+\frac{\alpha}{K}
$$

每个专家每期至少获得 $\alpha/K$ 的权重（Herbster & Warmuth 1998）。代价是总会引入一个与 $\alpha T$ 成正比的额外损失项（相当于给等权组合付费），收益是对分段最优序列的遗憾不再随切换次数线性恶化。$\alpha$ 的选取是纯工程权衡：复活速度由 $\eta$ 与 $\alpha$ 共同决定——在体制反转后有损失优势时，权重以乘性因子 $(1-\alpha)e^{\eta}$ 指数回升，约需 $\ln(K/\alpha)/\eta$ 期回到 $O(1)$ 竞争量级；无优势时在注入与衰减平衡下约需 $1/\alpha$ 期回到 $1/K$；而 $\alpha$ 太大则会退化为等权、失去选择能力。

**第二个失效点更隐蔽**：专家之间高度相关时，聚合等于没聚合。若 $K$ 个专家都是同一因子在不同窗口上的变体，它们的损失序列相关系数接近 1，Hedge 学到的权重本质上是在估计一个共同信号的强度，而不是在做模型选择。有效的专家池应当是**机制不同**的策略（趋势、反转、 carry、流动性），而不是同一机制的不同超参。

### 2.4 OLPS 的扣费证伪：OLMAR 与被动激进均值回归（PAMR）

在线组合选择（OLPS）把权重更新写成投影问题。代表算法 PAMR 假定单期反转、OLMAR 进一步假设价格向多期移动平均回归，每期求解

$$
b_{t+1}=\arg\min_{b\in\Delta_m}\ \frac{1}{2}\left\|b-b_t\right\|_2^{2}\quad\text{s.t.}\quad b^{\top}\tilde x_{t+1}\ge\epsilon,\qquad \tilde x_{t+1}=\frac{\mathrm{MA}_w\left(p_{1:t}\right)}{p_t}
$$

即"在保证预期收益不低于 $\epsilon$ 的前提下，尽量少动仓位"。约束把仓位整体压向近期超跌的标的。

Li & Hoi (2014) 的综述系统地形式化了含比例交易成本的财富递推：每期毛收益 $b_t^{\top}x_t$ 之后要扣掉与换手 $\left\|b_t-b_{t-1}\right\|_1$ 成正比的双边成本。这一步在文献的许多历史基准里被设为零，而零成本假设正是这类策略"看起来能跑出数十倍复利"的主要来源之一。

失效机理有三层，且互相叠加：

1. **换手结构**：约束每期把权重压向最超跌的标的，日换手天然极高。成本与换手成正比，所以策略越"有效"，被成本吃掉的比例越高。
2. **买卖价差反弹幻觉**：日频反转信号大量来自买卖价差跳动（bid-ask bounce）——收盘价在卖价成交后次日回到中间价，看起来是"反弹"，实际上不可交易。这类信号在含价差的回测里收益迅速蒸发。
3. **约束的边界行为**：当所有标的预期收益都低于 $\epsilon$ 时约束不可行，实现上必须放宽或退化为持有；这个分支在平静期频繁触发，形成"该调不调"的隐性择时。

本卡不复述任何具体的 bps 数字下的收益衰减幅度——那需要逐篇实证核对，而结论方向已经足够清楚：**无摩擦的 OLPS 复利曲线不能作为策略证据**，它只能作为"成本模型缺失会导致多大偏差"的教材。

---

## 3. 概念漂移检测：机制、默认值与金融假阳性

三类检测器的共同结构是"构造一个统计量，与阈值比较，超限则宣告漂移"。差别在于统计量与假设。

| 检测器 | 统计量 | 核心假设 | river 默认值（源码审计） | 金融主要误用 |
| :--- | :--- | :--- | :--- | :--- |
| ADWIN | 变长窗口内最优切分两侧均值差 | 窗口内样本独立有界，Hoeffding/Bernstein 界成立 | `delta=0.002`、`clock=32`、`max_buckets=5`、`min_window_length=5`、`grace_period=10` | 波动率聚集使有效样本量远低于名义窗口长度，切分频繁误触发 |
| Page-Hinkley | 累计偏差与极值之差（river 默认双侧监控增/减） | 漂移前后均值差恒定，噪声近似平稳 | `min_instances=30`、`delta=0.005`、`threshold=50.0`、`alpha=1-0.0001`、`mode="both"` | `threshold` 与损失量纲强耦合，换一个指标就要重调 |
| KSWIN | 近期窗口与历史窗口的双样本 KS 统计量 | 两段样本来自同一连续分布 | `alpha=0.005`、`window_size=100`、`stat_size=30` | 厚尾与自相关使 KS 的零分布失效，假阳性率高 |

ADWIN 的设计意图是**免去手工设定窗口长度**：它维护一个变长窗口，只要存在切分使两侧均值差超过 $\epsilon_{\text{cut}}$ 就丢弃旧段。$\epsilon_{\text{cut}}$ 由 Hoeffding 界给出，量级为 $O\!\left(\sqrt{\tfrac{1}{2m}\ln\tfrac{4}{\delta'}}\right)$，其中 $m$ 是两侧的调和样本量、$\delta'$ 由 `delta` 与窗口长度换算。问题就出在这个界上：它假设样本独立，而金融残差的自相关使均值的方差放大约 $(1+\rho)/(1-\rho)$ 倍（$\rho$ 为一阶自相关），等价于**有效样本量缩水同一倍数**。于是名义 `delta=0.002` 对应的真实误报率可能高出一个数量级，检测器会把一段正常的高波簇判成永久漂移，把窗口清空，模型随即在样本不足的状态下重新拟合。

这个错误的连锁反应比"多报几次警"严重得多：清空窗口 → 样本量骤降 → 参数方差上升 → 预测误差变大 → 更容易触发下一次报警，形成自激的震荡循环。

工程上的三条修法：

1. **喂标准化残差而不是原始收益**。用 GARCH 或已实现波动率把收益标准化成 $z_t=r_t/\sigma_t$，波动率聚集被大幅吸收，检测器看到的是更接近独立的序列。这一步通常能把假阳性降一个量级，代价是 $\sigma_t$ 的估计本身有滞后。
2. **对序列做块抽样或降采样**。按块长 $L$ 聚合（例如 5 日累计收益）后再检测，把自相关压到可接受范围；代价是对短命体制的检测延迟上升到 $L$ 的量级。
3. **在合成数据上标定阈值**。用拟合好的 GARCH 或块 bootstrap 生成无漂移路径，统计检测器在名义参数下的实际报警频率，再据此上调 `delta` 或 `threshold`。这是唯一能给出可信误报率的做法，因为它直接测的是"没有漂移时会不会报警"。

Page-Hinkley 的额外注意点：它的累计量对**损失量纲**敏感。同一条策略，用日收益（量级 $10^{-3}$）和用年化收益（量级 $10^{-1}$）去喂，`threshold=50` 的含义完全不同。跨指标复用必须先把损失归一化到 $[0,1]$。

---

## 4. 三种更新范式的偏差-方差-换手权衡

| 范式 | 体制适应速度 | 方差/过拟合 | 换手与算力 | 适用域 |
| :--- | :--- | :--- | :--- | :--- |
| 在线增量更新（RLS / OGD / FTRL / Hedge） | 极快，单步响应 | 最高，易被单日离群点带偏 | 算力极低；不加换手惩罚则实盘换手剧增 | 高频微结构参数、多策略配权 |
| 定期滑窗全量重训 | 中等，滞后一个窗口加一个重训周期 | 可控，样本充足 | 周期性离线算力；换手在重训日脉冲式跃升 | 中低频多因子截面模型 |
| 指数遗忘加权全量重训 | 较快，半衰期可调，无窗口悬崖 | 中等，参数轨迹平滑 | 与滑窗相当 | 跨体制稳健性要求高的中频线性/树模型 |

三者的差别可以用一句话概括：**在线更新优化的是适应速度，滑窗重训优化的是估计精度，指数遗忘重训在两者之间买了一个平滑的中间点**。选择依据不是"哪个更先进"，而是策略的收益来源有多依赖近期状态。高频做市的成交强度参数确实在几小时内变化，必须在线；月频多因子的因子溢价不会在一天内改变，滑窗重训的滞后不构成实质损失，而它带来的方差下降是实打实的。

```mermaid
flowchart LR
    A["行情与成交回报流"] --> B["特征计算：严格按可用时点"]
    B --> C["在线模型：RLS / OGD-FTRL"]
    B --> D["漂移检测：ADWIN / PH / KSWIN"]
    C --> E["信号与权重"]
    D -->|"报警：清窗或降权"| F["重训调度器"]
    F --> G["滑窗全量重训 / 指数遗忘重训"]
    G --> C
    E --> H["组合构建：换手惩罚与限额"]
    H --> I["执行与结算回报"]
    I --> A
    D --> J["误报率标定：合成 GARCH 路径"]
    J --> D
```

这张图的要点是：**漂移检测器不直接改模型，它只触发调度**。把"检测到漂移就立即用最新数据重训"写死，等于把检测器的假阳性直接变成了模型的抖动源；正确做法是报警只提升重训优先级，同时保留最小样本量与冷却期。

---

## 5. 失效边界与反面证据

1. **"在线"不等于"自适应"**。遗忘因子固定的 RLS 在半衰期上等价于一个固定的窗长，它对体制切换的响应速度是常数；真正的自适应需要 $\lambda$ 随预测误差变化，而这又引入了新的不稳定源。
2. **专家聚合不能修复信号缺失**。若所有专家在某个体制下同时失效，Hedge 的遗憾界仍然成立（它只与事后最佳专家比），但绝对收益为负。聚合是分配器，不是信号源。
3. **漂移检测器的报警率不是模型质量的度量**。报警多可能意味着检测器过敏，也可能意味着策略真的在失效；二者只能靠"报警后的处置是否改善了样本外表现"来区分，而这需要额外的实验设计。
4. **RLS 的 $O(d^{2})$ 成本在宽截面上不可忽略**。$d=1000$ 时每步约 $10^{6}$ 次浮点运算，日频无压力，但若同时维护数千个标的的独立模型，总成本会超过全量重训。
5. **结算延迟会系统性削弱在线更新的优势**。若标签要滞后 $h$ 期才可用，在线更新实际上是在用 $t-h$ 的信息更新 $t$ 的参数，适应速度的上界被 $h$ 锁死；此时滑窗重训的相对劣势会显著缩小。
6. **不要把概念漂移与结构断点混为一谈**。漂移检测器回答"分布是否变了"，不回答"为什么变"；把统计显著当作因果解释，会导致在每一次正常波动后重写策略逻辑。

---

## 关联卡片

- [量化模型 MLOps 治理：数据版本、漂移监控、阴影运行与退役门槛](../08-agent-workflows/mlops-governance-for-trading.md)
- [市场体制识别与结构断点检验：HMM、CUSUM 与波动率分层](../03-backtesting-validation/regime-detection-and-structural-breaks.md)
- [GARCH 族模型、EWMA 与 HAR-RV 已实现波动率预测](garch-and-har-rv-volatility.md)
- [卡尔曼滤波与状态空间模型在动态参数估计中的应用](kalman-filter-state-space.md)
- [OU 均值回归过程与半衰期 Half-Life 估计](ornstein-uhlenbeck-half-life.md)
- [信息驱动 K 线：成交量柱、成交额柱、Tick 不平衡柱 TIB 对比时间柱](information-driven-bars.md)
- [多期组合优化与交易成本：SPO / MPC、aim portfolio 与交易净额化](../05-risk-portfolio/multi-period-portfolio-optimization-and-transaction-costs.md)
