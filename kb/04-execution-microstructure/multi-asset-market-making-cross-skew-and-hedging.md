---
id: exec-multi-asset-market-making-cross-skew-and-hedging
title: "多资产协同做市：协方差交叉库存偏斜、内部化与外部 Taker 对冲边界"
domain: 04-execution-microstructure
subdomain: market-making
kind: concept
markets: [equities, etf, futures, crypto-perp, crypto-options, otc-fx]
tags: [multi-asset, market-making, cross-inventory-skew, covariance, internalization, hedging, portfolio-margin, funding-rate, price-discovery]
evidence: empirical
sources:
  - "Guéant, O. (2017), Optimal Market Making, Applied Mathematical Finance, 24(2), 112-154, DOI: 10.1080/1350486X.2017.1342552"
  - "Bergault, P. & Guéant, O. (2021), Size matters for OTC market makers: general results and dimensionality reduction techniques, Mathematical Finance, DOI: 10.1111/mafi.12286"
  - "Barzykin, A., Bergault, P., & Guéant, O. (2023), Algorithmic Market Making in Dealer Markets with Hedging and Market Impact, Mathematical Finance, 33(1), 41-79, DOI: 10.1111/mafi.12367"
  - "Hasbrouck, J. (2003), Intraday Price Formation in U.S. Equity Index Markets, The Journal of Finance, 58(6), 2375-2400, DOI: 10.1046/j.1540-6261.2003.00609.x"
  - "Deribit Support, Margin Types and Usage (Cross Portfolio Margin X:PM vs S:PM)"
updated: 2026-12-17
summary: "多资产做市的核心是把库存偏斜从单品种扩展为协方差矩阵驱动的交叉偏斜；客户流足够大时靠报价偏斜内部化消化库存，越过影子价格边界才去高流动性代理市场 Taker 对冲。"
---

# 多资产协同做市：协方差交叉库存偏斜、内部化与外部 Taker 对冲边界

> **核心判断**：多资产做市不是给每个品种各跑一套单资产 Avellaneda-Stoikov。真正的风险来源是**组合方差** $\mathbf{q}^\top \boldsymbol{\Sigma} \mathbf{q}$：在 ETH 上被动接多的库存，会通过正相关协方差自动把 BTC 的买卖报价一起下压。当客户流足够大、报价偏斜能在安全带内消化库存时，最优策略是不支付外部冲击成本；只有库存影子价格越过外部对冲摩擦边界，才切换到高流动性代理市场 Taker 对冲。

---

## 1. 多资产向量库存与协方差交叉偏斜

考虑做市商同时在 $d$ 个相关资产上做市。参考价向量 $\mathbf{S}_t \in \mathbb{R}^d$ 服从协方差矩阵为 $\boldsymbol{\Sigma} \in \mathbb{R}^{d \times d}$（半正定，量纲：$\text{price}^2/\text{time}$）的布朗运动；当前有符号库存向量为 $\mathbf{q}_t \in \mathbb{R}^d$（多头为正），风险厌恶系数 $\gamma > 0$，各资产双边成交强度为 $\Lambda_i(\delta_i) = A_i e^{-k_i \delta_i}$。按 Guéant (2017) 的二次价值函数近似，资产 $i$ 的最优买卖报价偏移 $(\delta_i^b, \delta_i^a)$ 满足：

$$
\delta_i^b(\mathbf{q}) \approx \frac{1}{k_i} + \frac{1}{2}\left(\Gamma_{ii}\Delta_i + 2\sum_{j=1}^d \Gamma_{ij} q_j\right)
$$

$$
\delta_i^a(\mathbf{q}) \approx \frac{1}{k_i} + \frac{1}{2}\left(\Gamma_{ii}\Delta_i - 2\sum_{j=1}^d \Gamma_{ij} q_j\right)
$$

变量定义与量纲必须写清，否则符号极易反：

- $\delta_i^b = S_i - P_i^b$：买价低于中间价的距离（价格量纲）；$\delta_i^b$ **增大**表示买价下压。
- $\delta_i^a = P_i^a - S_i$：卖价高于中间价的距离（价格量纲）；$\delta_i^a$ **减小**表示卖价下压。
- $\Delta_i$：资产 $i$ 的标准报价手数/参考规模；$k_i$：成交强度对深度的弹性。
- $\boldsymbol{\Gamma} \in \mathbb{R}^{d \times d}$：由资产风险协方差 $\boldsymbol{\Sigma}$ 与流动性响应对角矩阵 $\mathbf{D}$ 联合求解得到（Guéant 2017 原式经流动性归一化后呈 $\frac{1}{2}\mathbf{D}^{-1/2}(\mathbf{D}^{1/2}\gamma\boldsymbol{\Sigma}\mathbf{D}^{1/2})^{1/2}\mathbf{D}^{-1/2}$ 形式，可粗略理解为风险协方差经流动性加权的矩阵平方根），量纲为价格/手。常见双资产情形下 $\Gamma_{ij}$ 与相关性同号；多资产矩阵平方根求解后应直接检查元素符号，不可只凭相关系数心算。

| 符号 | 含义 | 量纲 / 取值 |
| :--- | :--- | :--- |
| $\mathbf{S}_t$ | $d$ 维参考价向量 | 价格（price） |
| $\boldsymbol{\Sigma}$ | 瞬时风险协方差矩阵（半正定） | $\text{price}^2/\text{time}$ |
| $\mathbf{q}_t$ | 有符号库存向量（多头为正） | 手或基础单位 |
| $\gamma$ | 风险厌恶参数 | 与 $\boldsymbol{\Sigma}$、$A_i$、$k_i$ 联合标定，使 $\boldsymbol{\Gamma}$ 为价格/手 |
| $A_i, k_i$ | 成交强度截距与深度弹性 | $\Lambda_i$ 为笔/时间（$1/\text{time}$），$\Delta_i \Lambda_i$ 为手/时间；$k_i$ 为 1/price |
| $\delta_i^b,\delta_i^a$ | 买/卖报价相对中间价的偏移距离 | 价格（price） |
| $\Gamma_{ij}$ | 风险-流动性矩阵元素 | 价格/手（将库存映射为价格偏移） |
| $\Delta_i$ | 标准报价手数 / 参考规模 | 手 |

由偏移定义可直接还原双边价格：$P_i^b = S_i - \delta_i^b$、$P_i^a = S_i + \delta_i^a$，报价中心为 $r_i = (P_i^b + P_i^a)/2 = S_i - (\boldsymbol{\Gamma}\mathbf{q})_i$。因此 $\delta_i^b$ 增大与 $\delta_i^a$ 减小同时发生，等价于整个保留价下移、双边报价同步下压。

**符号自检**（多头与正相关）：设 $d=2$，做市商在 ETH 上被动买入导致 $q_{\text{ETH}} > 0$，而 BTC 库存 $q_{\text{BTC}} = 0$。只要 $\Sigma_{\text{BTC,ETH}} > 0$（从而 $\Gamma_{\text{BTC,ETH}} > 0$），对 $i=\text{BTC}$ 有 $\sum_j \Gamma_{ij} q_j = \Gamma_{\text{BTC,ETH}} q_{\text{ETH}} > 0$。代入上式：

- $\delta_{\text{BTC}}^b$ **增大** $\Rightarrow$ BTC 买价下压（更不愿继续买 BTC）；
- $\delta_{\text{BTC}}^a$ **减小** $\Rightarrow$ BTC 卖价下压（更愿意卖出 BTC）。

两者共同使 BTC 的保留价 $r_{\text{BTC}}$ 下移（忽略点差宽度项，报价中心为 $r_i = S_i - (\boldsymbol{\Gamma}\mathbf{q})_i$），做市商通过**主动做空 BTC** 来交叉抵消 ETH 多头的组合方差。若 $q_{\text{BTC}} > 0$ 自身多头，同样使 $\delta_{\text{BTC}}^b$ 增大、$\delta_{\text{BTC}}^a$ 减小，即单资产情形自然退化为「多头降保留价、空头升保留价」。若两资产负相关（$\Gamma_{ij}<0$），ETH 多头反而使 BTC 报价中心上移，因为 BTC 空头会加大组合方差。

**数值算例**：设 $d=2$（BTC、ETH），$1/k_{\text{BTC}}=1$，$\Gamma_{\text{BTC,BTC}}=0.02$，$\Gamma_{\text{BTC,ETH}}=0.01$，$\Gamma_{\text{ETH,ETH}}=0.02$，当前 $q_{\text{BTC}}=0$、$q_{\text{ETH}}=10$ 手，为简化设 $\Delta_i=0$。无库存时 $\delta^b=\delta^a=1$；代入得 $(\boldsymbol{\Gamma}\mathbf{q})_{\text{BTC}}=0.01\times 10=0.1$，于是 $\delta_{\text{BTC}}^b=1+0.1=1.1$、$\delta_{\text{BTC}}^a=1-0.1=0.9$。买价从 $S_{\text{BTC}}-1$ 降至 $S_{\text{BTC}}-1.1$，卖价从 $S_{\text{BTC}}+1$ 降至 $S_{\text{BTC}}+0.9$，双边同步下压 0.1，保留价中心下移 0.1，与文字方向完全一致。

**高维计算**：Bergault & Guéant (2021) 在 OTC 做市场景下讨论规模效应（Size matters）并给出一般结果与降维技术，用于缓解高维协方差矩阵求解与实时重标定的计算负担；但降维只降低计算成本，不能消除协方差矩阵本身在危机期的估计误差。

---

## 2. 内部化（Internalization）vs 外部 Taker 对冲（Externalization）

Barzykin, Bergault & Guéant (2023) 把做市商的库存管理形式化为两条路径的最优切换：

- **内部化**：继续留在盘口，通过报价偏斜 $\delta(\mathbf{q})$ 吸引反向客户流自然消化库存；赚取正价差，但承担持仓期间方差风险 $\frac{1}{2}\gamma\,\mathbf{q}^\top \boldsymbol{\Sigma}\mathbf{q}\,dt$。
- **外部化（Taker Hedging）**：立即去高流动性代理市场（如 ES 期货或主流永续合约）吃单对冲；支付线性与二次成本 $c_{\text{prop},i}\lvert v_i\rvert + \eta_i v_i^2$（半价差 + Taker 费率 + 临时冲击），其中 $v_i$ 为外部对冲速率（单位：手/时间）。若存在固定过路费，则切换为脉冲控制（Impulse Control）。

设库存价值函数的边际风险影子价格为 $\partial_{q_i}\theta(\mathbf{q})$。最优切换边界为：

1. **纯内部化带（Pure Internalization Band）**：当 $\lvert\partial_{q_i}\theta(\mathbf{q})\rvert \le c_{\text{prop},i}$ 时，最优外部对冲速率 $v_i^* = 0$——宁可靠报价偏斜慢慢自然消化，也不支付外部吃单摩擦。
2. **外部 Taker 对冲触发**：一旦大额有毒单把库存推过边界使 $\lvert\partial_{q_i}\theta(\mathbf{q})\rvert > c_{\text{prop},i}$，最优策略立刻启动连续外部对冲，二次冲击下速率满足 $v_i^* \propto \left(\lvert\partial_{q_i}\theta(\mathbf{q})\rvert - c_{\text{prop},i}\right)/(2\eta_i)$；若外部成本含固定费用，则改为离散脉冲大单，把库存直接拉回安全带边界。

**核心结论**（Franchise 效应）：Barzykin et al. (2023) 以 USDCNH 现汇做市数值示例表明，**客户流（Franchise）越大，纯内部化安全库存带越宽**——因为更多反向客户流意味着偏斜报价能更快成交、库存方差暴露时间更短，值得容忍更大的库存偏离而不去支付外部冲击成本。迁移到全透明 CLOB 加密市场时，还须额外考虑外部 Taker 对冲单本身冲击盘口并触发跟风/抢跑，数值示例不能直接照搬。

**边界算例**：设某资产外部对冲的线性边际成本 $c_{\text{prop}}=0.5$（报价币/手，与半价差同量纲）。当库存影子价格 $\lvert\partial_{q_i}\theta(\mathbf{q})\rvert=0.3$ 时，$0.3 \le 0.5$，处于纯内部化带，最优外部对冲速率 $v_i^*=0$；当大额毒流把多头库存推高使 $\lvert\partial_{q_i}\theta(\mathbf{q})\rvert=1.5$ 时，$1.5 > 0.5$，越界并触发向减仓方向（卖出，$v_i^* < 0$）的外部对冲，其速率幅值 $\lvert v_i^*\rvert \propto (1.5-0.5)/(2\eta_i)>0$。线性成本 $c_{\text{prop}}$ 越高，纯内部化安全带越宽。

| 路径 | 显性成本 | 主要风险/约束 | 适用区间 |
| :--- | :--- | :--- | :--- |
| 报价偏斜内部化 | 无额外 Taker 成本，赚取价差 | 库存方差暴露；毒流下偏斜可能无人接盘 | $\lvert\partial_{q_i}\theta\rvert \le c_{\text{prop},i}$，客户流充裕 |
| 外部 Taker 对冲 | 半价差 + Taker 费率 + 临时冲击/固定费 | 冲击反馈、代理基差、透明市场被跟风 | $\lvert\partial_{q_i}\theta\rvert > c_{\text{prop},i}$，大额毒流或相关性断裂 |

---

## 3. 美股跨资产公允价：ES 期货 → ETF → 行业 ETF 与成分股

Hasbrouck (2003) 对美国股指市场日内价格发现的实证表明：S&P 500 与 Nasdaq-100 的日内价格发现绝大多数源自 E-mini 股指期货（ES / NQ），其次为旗舰 ETF（SPY / QQQ），且 S&P 500 ETF 对行业 ETF 存在显著的单向价格发现传导、反向影响微弱。实务中若同时跟踪期货微观价与成分股篮子实时净值（iNAV），对任意 ETF $i$ 的实时公允价可写成跨资产更新方程：

$$
\hat{P}_{i,t}^{\text{FV}} = P_{i,t-1}^{\text{mid}} + \beta_{i,\text{ES}}\,\Delta P_{\text{ES},t}^{\text{micro}} + \alpha_i\left(\text{iNAV}_{i,t}^{\text{basket}} - P_{i,t-1}^{\text{mid}}\right)
$$

其中 $P_{i,t-1}^{\text{mid}}$ 为该 ETF 上一时刻中间价；$\Delta P_{\text{ES},t}^{\text{micro}}$ 为 ES 期货 Microprice 变动（经 $\beta_{i,\text{ES}}$ 换算到该 ETF 的报价单位）；$\text{iNAV}_{i,t}^{\text{basket}} = \sum_k w_{ik} P_{k,t}^{\text{mid}} + \text{Cash}_i$ 为按权重 $w_{ik}$ 加权的实时成分股篮子净值；$\alpha_i$ 为向实时篮子净值收敛的调整系数。所有价格项均为同一报价货币（如 USD）。

**两类对冲的跟踪误差**：

- 用 ES 期货对冲行业 ETF（如 XLF/XLK）：存在行业特质残差风险 $\sigma_\varepsilon^2 = \sigma_i^2(1 - R^2)$，其中 $\sigma_i^2$ 为该 ETF 收益方差，$R^2$ 为其对 ES 收益回归的拟合优度（校准窗口内估计）。系统相关性越弱，残差越大。
- 用完整成分股篮子对冲：理论上可消除指数/行业基差，但面临零股/低流动性成分股滑点、做空借券费与多腿 Legging Risk，且篮子调仓频率与成本会侵蚀套利边际。

---

## 4. 加密多资产：现货 ↔ 永续 ↔ 季度 ↔ 山寨币 Beta

### 4.1 跨腿公允价与资金费率漂移项

永续合约相对现货存在基差 $b_t = P_t^{\text{perp}} - P_t^{\text{spot}}$，并有周期性资金费率 $f_t$（典型每 8 小时结算一次，距离下次结算剩余时间为 $\tau_f$）。若做市商持有永续库存 $q_{\text{perp}}$，在正资金费率（多头付费给空头）下，单次结算的持有成本（Carry）对应每单位合约付出 $f_{\text{next}}$。把基差均值回归、§1 的组合风险偏斜 $(\boldsymbol{\Gamma}\mathbf{q})_{\text{perp}}$ 与结算前资金费率 Carry 平移项显式写入多资产保留价：

$$
r_{\text{perp}}(t,\mathbf{q}) = P_t^{\text{spot}} + \hat{b}_t^{\text{eq}} - \left(\boldsymbol{\Gamma}\mathbf{q}\right)_{\text{perp}} - \kappa_f\,\mathbb{E}\left[f_{\text{next}}\right]\,\mathbf{1}\left(\tau_f < \tau_{\text{win}}\right)
$$

变量定义：$P_t^{\text{spot}}$ 为现货参考价；$\hat{b}_t^{\text{eq}}$ 为均衡基差估计；$(\boldsymbol{\Gamma}\mathbf{q})_{\text{perp}}$ 为与 §1 一致的组合边际风险偏斜项；末项 $-\kappa_f\,\mathbb{E}[f_{\text{next}}]\,\mathbf{1}(\tau_f < \tau_{\text{win}})$ 属于**与当前库存无关的公允价 Carry 平移**（折算下一次资金费率结算的预期每合约现金流，$\kappa_f$ 量纲为价格/费率，当剩余结算时间 $\tau_f$ 进入窗口 $\tau_{\text{win}}$ 时激活），与库存偏斜项正交叠加。

**符号自检**：当资金费率极正（$f_{\text{next}} > 0$，多头付费）且临近结算窗 $\tau_f < \tau_{\text{win}}$ 时，项 $-\kappa_f\mathbb{E}[f_{\text{next}}]$ 为负，直接**下压保留价**：买价下调、卖价下调，做市商更愿意卖出、减少在结算前被动接多，避免承担高额资金费。若资金费率为负（空头付费），该项变正，保留价上移、鼓励做多。季度期货则把基差/持有成本纳入 $\hat{b}_t^{\text{eq}}$ 的期限结构项，山寨币 Beta 相关性通过非对角 $\Gamma_{ij}$ 进入交叉偏斜。

### 4.2 组合保证金：Deribit `X:PM` 的跨资产净额边界

Deribit 官方 `Margin types and usage` 规范明确了 **Cross Portfolio Margin（`X:PM`）** 的关键边界：

- **同标的内部净额冲抵**：对单一标的资产（如 BTC 现货/永续/期货/期权，或 ETH 内部）按情景压力测试识别各头寸间对冲，释放跨腿保证金；多资产盈亏实时流入同一 USD 池，并共享跨币种抵押品池。
- **跨资产不冲抵**：**不同标的资产之间（如做多 ETH 对冲做空 BTC）在 `X:PM` 下并不进行风险净额冲抵**——Hedges are recognized within each asset, not between assets。因此用 BTC/ETH 交叉对冲山寨币 Beta 时，在交易所风控层不能享受跨币种保证金减免，极端行情下两边保证金占用可能同时上升。
- **到期前 30 分钟收敛**：临近到期前 30 分钟，IM/MM 线性收敛至剔除到期合约后的 Projected IM/MM；叠加行权价附近 Gamma 急剧放大，容易出现保证金跳升与强平。

---

## 5. 工程落地要点

1. **以组合边际风险贡献报价**：每个资产 $i$ 的保留价中心用 $r_i = S_i - (\boldsymbol{\Gamma}\mathbf{q})_i$，而不是单看自身 $q_i$；相关矩阵符号翻转时交叉偏斜方向必须同步翻转。
2. **把内部化/外部化做成状态机**：实时估计影子价格 $\partial_{q_i}\theta(\mathbf{q})$，在安全带内只调报价偏斜；越界后按外部冲击系数 $\eta_i$ 与固定费用切换连续对冲或脉冲对冲，并监控外部代理基差与流动性。
3. **公允价合成分层**：美股以 ES/NQ Microprice 为领先变量、以实时成分股篮子 iNAV 做缓慢收敛；加密以现货/主流永续为锚，显式加入资金费率结算窗漂移与均衡基差。
4. **保证金按标的资产分别做压力测试**：不能把 Deribit `X:PM` 的跨币种抵押池共享误当成跨资产风险净额；到期前 30 分钟须单独模拟 Projected IM/MM 跳升并预留缓冲。

---

## 失效方式与反面证据

- **相关矩阵突发断裂**：山寨币突发项目方黑天鹅或监管利空独立暴跌，而此前按历史正相关用 BTC 空单交叉对冲了山寨多头；此时 BTC 反而上涨、山寨暴跌，交叉对冲在两个方向同时亏损，组合方差远超静态 $\boldsymbol{\Sigma}$ 估计。行业 ETF 用 ES 对冲也会在行业独立行情中留下 $\sigma_\varepsilon^2 = \sigma_i^2(1-R^2)$ 残差暴露。
- **跨币种组合保证金幻觉**：误以为开启 Deribit `X:PM` 就能用做空 BTC 抵消做多 ETH/SOL 期权的保证金占用；实际上 `X:PM` 仅在同一标的资产内部识别对冲，跨资产不冲抵风险，波动率飙升时两腿保证金可能同时翻倍。
- **到期前 30 分钟 Projected Margin 跳变与钉扎风险**：行权价附近临近到期时 Gamma 趋向无穷大，微小现货跳动使 Delta 在 0 与 $\pm 1$ 间翻转；同时 Deribit 到期前 30 分钟 IM/MM 收敛至排除近月对冲腿的 Projected IM/MM，极易在交割前夕击穿风控。
- **忽略资金费率漂移项**：在极端正资金费率且临近结算窗时，若报价公式只锚定现货价与基差均值、没有把 $-\kappa_f\mathbb{E}[f_{\text{next}}]$ 写入保留价，做市商会在结算前几分钟被动接满需要支付高额资金费的一侧库存。
- **静态协方差与 $\boldsymbol{\Gamma}$ 模型风险**：Guéant (2017) 闭式近似依赖指数成交强度与静态协方差矩阵；危机期相关性骤变、跳空或成交强度非指数衰减时，静态 $\boldsymbol{\Gamma}$ 会误判交叉对冲方向与幅度。样本协方差亦可能非半正定，工程上须取半正定近似并滚动重标定。
- **客户流假设与外部冲击反馈**：Barzykin et al. (2023) 的纯内部化带建立在客户流统计特性与外部冲击成本模型上；若客户流突然毒化或外部 Taker 对冲本身在透明 CLOB 上引发跟风，原本安全带会失效。
- **历史实证外推**：Hasbrouck (2003) 的价格发现格局来自 2000s 初美股结构，当前微秒级高流动性单只科技巨头的领先-滞后关系需按最新 L3 数据重新标定，不能把 ES→SPY→行业 ETF 的 Beta 与传导顺序硬编码为永久常数。

---

## 关联卡片

- [做市核心模型：Avellaneda-Stoikov 与 GLFT 库存偏斜报价](avellaneda-stoikov-and-glft-mm.md)
- [个人小资金零费率高频做市：Lead-Lag 公允价、GLFT 偏斜、UFR 约束与容量边界](retail-zero-fee-market-making.md)
- [OTC 外汇微结构：Last Look、聚合器泄漏与内部化](otc-fx-microstructure-last-look-and-internalization.md)
- [永续资金费率、标记价格算法、ADL 与强平机制](perp-funding-mark-algorithm-design-and-adl.md)
- [加密永续合约核心机制：指数价、标记价、自动减仓 ADL 与阶梯保证金](perp-mechanics-mark-adl-margin.md)
- [ETF 一二级市场套利与授权参与人（AP）申赎机制](../02-strategies/market-microstructure/etf-arbitrage-ap-creation-redemption.md)
- [期权自动做市（OMM）：无套利 SVI 曲面、组合 Greeks 偏斜与 Mass Quote/MMP 保护](automated-option-market-making-svi-mass-quote-mmp.md)
- [跨场所智能订单路由（SOR）：费率修正合并簿、延迟均衡化与抵押品影子成本路由](multi-venue-sor-latency-equalization-and-collateral-routing.md)
- [做市引擎在线校准、队列价值与内部化带：强度拟合、改单迟滞与跨所对冲](mm-online-calibration-queue-value-and-internalization.md)
