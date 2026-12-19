---
id: exec-asymmetric-speed-bumps-and-fragmented-liquidity-externalities
title: "非对称减速带（Asymmetric Speed Bump）微观结构均衡、幽灵流动性与跨所负外部性"
domain: 04-execution-microstructure
subdomain: market-design
kind: concept
markets: [equities, crypto-perp]
tags: [speed-bump, asymmetric-delay, phantom-liquidity, quote-fade, tsx-alpha, sec-edga, fragmentation, latency-arbitrage]
evidence: peer-reviewed
sources:
  - "Khapko & Zoican (2021), Journal of Financial Markets, Vol. 55, 100601; arXiv:1910.03068（受控实验室减速带与低延迟投资比较）"
  - "Chen, Foley, Goldstein & Ruf (2016/2017 Working Paper) — TSX Alpha 2015-09-21 非对称减速带改革实证"
  - "Brolley & Cimon (2020), Journal of Financial and Quantitative Analysis, 55(8), 2555–2587"
  - "Brolley & Zoican (2023), Journal of Financial Markets, 64"
  - "SEC Release No. 34-88261 (2020-02-21), File No. SR-CboeEDGA-2019-012 — 否决 Cboe EDGA 4ms 非对称 Liquidity Provider Protection 延迟"
  - "IEX 350µs 对称 inbound 减速带与 D-Limit/Pegged 重定价机制（SEC 2020 批准，2022 法院维持）"
  - "Lighter Official Docs — Trading Fees & Account Types (https://docs.lighter.xyz/trading/trading-fees , https://docs.lighter.xyz/developers/reference/account-types)"
  - "Paradex Official Docs — Trading Fees, RPI & Rate Limits (https://docs.paradex.trade/trading/trading-fees , https://docs.paradex.trade/api/general-information/rate-limits)"
updated: 2026-12-19
summary: "非对称减速带只挡住流动性提取者、豁免撤单与 Post-Only，却把毒流赶向其他场所并把本地显示深度变成 TSX Alpha 实证中约 2/3 会撤走的幽灵流动性；对称减速带更被实验室证明无法降低军备竞赛投资。"
---

# 非对称减速带（Asymmetric Speed Bump）微观结构均衡、幽灵流动性与跨所负外部性

> **核心判断**：减速带不是免费的“保护散户”开关。非对称设计（延迟 Taker、豁免 Maker 撤单与 Post-Only）虽能把本地成交条件的有效毒性占比压低到 $\alpha_{\text{local}}^{\text{eff}} = \frac{(1 - p_{\text{fade}})\alpha}{1 - p_{\text{fade}}\alpha}$（半价差 $h_{\text{local}}^* = \alpha_{\text{local}}^{\text{eff}}\Delta V$），但它同时制造两种外部性：**本地显示深度中 $p_{\text{fade}}$ 的比例会变成成交前撤走的幽灵流动性**，以及**被挤出的毒流会转嫁给其他亮池**。更关键的是，对称减速带在受控实验室里被证明只会平移时间轴，无法降低低延迟军备竞赛投资；把“减速带 = 市场质量提升”当作默认结论会系统性误判。

---

## 1. 理论均衡：非对称减速带如何改变价差与流动性

在零利润做市均衡中，基准**半价差**为：

$$h^* = \alpha \Delta V,\qquad s^* = 2h^* = 2\alpha \Delta V$$

其中 $\alpha$ 是知情/toxic flow 占比，$\Delta V$ 是单边成交后价格漂移幅度；$h^*$ 是半价差，完整买卖价差为 $s^*$。设非对称减速带对流动性提取订单施加延迟 $\Delta_{\text{bump}} > 0$，同时豁免撤单与 Post-Only 订单，则做市商在订单到达前撤单的概率变为：

$$p_{\text{fade}}(\Delta_{\text{bump}}, \tau_{\text{MM}})$$

其中 $\tau_{\text{MM}}$ 是做市商反应时间。在仅有知情单触发撤单的假设下，成交条件本地有效毒性占比按贝叶斯更新为：

$$\alpha_{\text{local}}^{\text{eff}} = \frac{(1 - p_{\text{fade}})\alpha}{1 - p_{\text{fade}}\alpha},\qquad h_{\text{local}}^* = \alpha_{\text{local}}^{\text{eff}}\Delta V$$

常见近似 $(1 - p_{\text{fade}})\alpha$ 仅在 $\alpha$ 很小时成立（作为小 $\alpha$ 近似使用）。

但市场出清的恒等式没有消失，只是发生了转移：

1. **跨所毒流挤出**：可以改用其他场所或更快通道的知情流会被“筛选”到别处，使 away venue 的毒性占比升至 $\alpha_{\text{away}} > \alpha$，其价差 $s_{\text{away}}^*$ 随之走阔；
2. **幽灵流动性（Phantom Liquidity / Quote Fade）**：本地显示的 $p_{\text{fade}}$ 比例挂单会在成交前撤走，盘口看起来更窄更深，实际可成交深度低于显示值；
3. **价格改善的再分配**：减速带保护了留在本地的被动单，但代价由跨所执行者和依赖显示深度的路由算法承担。

---

## 2. 实证锚点：TSX Alpha 2015-09-21 非对称减速带改革

Chen、Foley、Goldstein 与 Ruf 对 TSX Alpha 实施的 `1–3ms` 随机非对称减速带（豁免 Post-Only，并移除 OPR 保护）进行了事件研究，核心读数如下：

| 指标 | 改革变化 | 说明 |
| :--- | :--- | :--- |
| Alpha 非知情订单占比 | 由 `45%` 升至 `71%` | 本地订单流毒性显著下降 |
| Alpha 逆向选择（成交后漂移） | 下降 `0.6¢`（约 `4–5 bps`） | 被保护的被动单受益 |
| 已实现价差 | 上升 `>1¢`，高信息不对称股票达 `2¢` | 做市商在改革后捕获更多价差 |
| 显示深度在成交前撤走比例 | 约 `2/3` | 幽灵流动性大规模出现 |
| 其他场所逆向选择 | 恶化 `0.3¢` | 毒流被挤出到其他亮池 |
| 高不对称股票的全市场报价/有效价差 | 走阔 `0.3–0.45¢` | 本地改善被跨所恶化部分抵消 |

这张表说明：**单看本地市场的逆向选择下降与已实现价差上升会得出改革成功的结论，但把碎片化市场的其他场所纳入后，整体市场质量未必改善**。约三分之二的显示深度会在成交前消失，对依赖盘口深度估算冲击成本或做路由拆单的算法是直接的输入偏差。

---

## 3. 对称 vs 非对称：实验室证据与军备竞赛

Khapko 与 Zoican（2021, *Journal of Financial Markets*, Vol. 55, 100601；arXiv:1910.03068）用受控实验室市场比较不同减速带设计：

1. **非对称减速带**：低延迟技术投资平均仅下降 `20%`；减速带长度每增加 `+1 SD`，投资额外下降 `8.33%`。也就是说，减速带确实有抑制军备竞赛的作用，但幅度有限，且需要不断加长才能继续压低。
2. **对称减速带**：产生与**完全没有减速带**相同的军备竞赛投资水平。原因是所有参与者被同等延迟只相当于把时间轴整体平移，参与者之间的相对先后顺序不变，先到先得的竞赛激励仍然存在。
3. **机制差异**：只有非对称地改变不同参与者（Taker vs Maker、快 vs 慢）的相对到达顺序，才会改变策略收益；对称延迟不改变相对排序，因此无法抑制投资。

### 3.1 多场所分割与费用替代

Brolley 与 Cimon（2020, *JFQA*, 55(8), 2555–2587）研究了多场所环境下订单流分割与价格发现的均衡，Brolley 与 Zoican（2023, *JFM*, 64）则提出以微突发费用（micro-burst fee）替代物理减速带。两者的共同提醒是：**在碎片化多场所市场里，单场所减速带的效应会被套利与路由重新分配到其他场所**，任何只在一个交易所内部评估减速带收益的模型都会高估其全市场效果。

---

## 4. 监管边界：SEC 为何否决 4ms 非对称延迟

SEC Release No. 34-88261（2020-02-21, File No. SR-CboeEDGA-2019-012）**否决**了 Cboe EDGA 提出的 `4ms` 非对称 “Liquidity Provider Protection” 延迟，核心理由包括：

- Cboe EDGA 未能证明该 `4ms` 延迟的针对性设计（tailoring）是合理且必要的；
- 提案方未能证明该延迟不会构成《Exchange Act》下的不公平歧视。

SEC 并未在该决定中确立通用的 `1ms de minimis` 门槛，不应把 `1ms` 当作普遍监管豁免线。

对照来看：

| 机制 | 延迟属性 | 监管/市场状态 |
| :--- | :--- | :--- |
| Cboe EDGA 提案 | `4ms` 非对称，仅延迟部分 Taker | SEC 于 2020-02-21 否决 |
| IEX | `350µs` 对称 inbound 减速带 + 内部 D-Limit/Pegged 重定价 | SEC 2020 批准，2022 年法院维持 |
| 离岸 Perp DEX | Lighter 与 Paradex 均采用 `300ms` 级别的减速带/限频 | 不受 Reg NMS 约束，规则由协议自定 |

监管差异意味着：美国股票市场的非对称减速带面临明确的公平歧视审查与个案合理性检验，而非统一的 `1ms` 门槛，而离岸永续 DEX 可以在没有同等约束下使用数百毫秒级减速带；但监管豁免并不改变微观结构外部性——毒流挤出与幽灵流动性在离岸市场同样存在。

---

## 5. 失效方式与反面证据

1. **把减速带当作免费的市场质量提升**：本地价差、逆向选择指标改善可能同时伴随跨所价差走阔与全市场有效价差上升；只测被改革场所的指标会得出相反结论。
2. **忽略 TSX Alpha 实证中约 `2/3` 的 Quote Fade**：SOR 或执行算法若直接用显示深度估算可成交深度与冲击成本，会把大量会在成交前撤走的挂单计入，导致拆单规模偏大、实际成交劣于预期。
3. **混淆对称与非对称减速带**：对称减速带只平移时间轴，对相对军备竞赛投资无抑制作用；把任意“减速带”都当作抑制 HFT 军备竞赛的工具是类别错误。
4. **把实验室百分比直接外推到 colocation CAPEX**：Khapko–Zoican 的 `20%` 投资下降与 `8.33%/SD` 来自受控实验室参数，不是真实交易所资本开支弹性；直接套用到真实市场会高估政策效果。
5. **单场所结论外推到碎片化市场**：TSX Alpha 的单场所事件研究不能直接推广到多场所均衡；当存在多个可替代亮池时，毒流会重新路由，单场所减速带的净福利需要跨场所一般均衡分析。
6. **忽略减速带对做市商撤单激励的反向作用**：非对称减速带豁免撤单，等价于奖励“先挂后撤”的期权价值；在极端行情中做市商有更强动机显示并不打算成交的深度，进一步放大幽灵流动性。

---

## 关联卡片

- [延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与批次拍卖 / Speed Bump / D-Limit 响应谱](latency-arbitrage-races-and-market-design.md)
- [加密 CEX/DEX 订单流分层、RPI（零售价格改善）双轨盘口与链上防毒流工具箱](crypto-rpi-orderflow-segmentation-and-anti-toxic-design.md)
- [Perp DEX 做市微结构：费率/延迟二元权衡、防毒流排序与拥塞配额博弈](perp-dex-market-making-microstructure-and-fee-latency-tradeoff.md)
- [跨场所智能订单路由（SOR）：费率修正合并簿、延迟均衡化与抵押品影子成本路由](multi-venue-sor-latency-equalization-and-collateral-routing.md)
- [美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计](us-equity-order-routing-pfof-and-internalization.md)
