---
id: exec-crypto-rpi-orderflow-segmentation-and-anti-toxic-design
title: "加密 CEX/DEX 订单流分层、RPI（零售价格改善）双轨盘口与链上防毒流工具箱"
domain: 04-execution-microstructure
subdomain: market-making
kind: concept
markets: [crypto-perp, crypto-spot]
tags: [rpi, orderflow-segmentation, retail-price-improvement, hyperliquid, bybit, okx, paradex, bitget, toxic-flow]
evidence: empirical
sources:
  - "Bybit Help Center — Retail Price Improvement (RPI) Order (https://www.bybit.com/en/help-center/article/Retail-Price-Improvement-RPI-Order, 2026-07-30 扩展公告)"
  - "OKX Help — Retail Price Improvement Program & API Changelog (https://www.okx.com/help/okx-retail-price-improvement-program-rpi , https://www.okx.com/docs-v5/log_en/)"
  - "Paradex Docs — Retail Price Improvement (https://docs.paradex.trade/trading/rpi)；A1 Research 2026-01-16 三小时盘口快照（协议博客自报样本）"
  - "Bitget Support — RPI 规则说明 (https://www.bitget.com/support/articles/12560603867770)"
  - "Hyperliquid Docs — Optimizing Latency (https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/optimizing-latency)"
  - "Hyperliquid Docs — Exchange Endpoint (https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/exchange-endpoint)"
  - "suoha888/Trader-Archives (MIT) — 订单流分层与做市防毒流工程笔记"
updated: 2026-12-19
summary: "交易所原生的 RPI 把价差按订单流毒性拆成零售/API 双轨：没有第三方 PFOF，却用可见性差异、最低优先级与 API 不可成交污染盘口，并把防毒流执行推向链上优先级与隐藏降级规则。"
---

# 加密 CEX/DEX 订单流分层、RPI（零售价格改善）双轨盘口与链上防毒流工具箱

> **核心判断**：加密市场没有美股式的第三方 Wholesaler/PFOF，但交易所原生 **RPI（Retail Price Improvement）** 已把同一个盘口拆成“零售可吃、算法不可吃（或反之）”的双轨。它把竞争半价差 $h^* = \alpha \Delta V$（完整买卖价差 $s^* = 2\alpha \Delta V$）按订单流毒性切成 $h_{\text{RPI}}^* = \alpha_{\text{retail}} \Delta V \ll h_{\text{org}}^* = \alpha_{\text{API}} \Delta V$，让做市商愿意在零售侧报更窄的价；代价是**交叉价隐藏却可成交、API 盘口被不可成交挂单污染、以及各所参数/可见性规则不一致**，算法交易与做市商必须按场所分别建模。

---

## 1. 订单流分层的经济学：把价差拆成两段

在单一连续限价簿中，做市商面对混合订单流，零利润**半价差**满足：

$$h^* = \alpha \Delta V,\qquad s^* = 2h^* = 2\alpha \Delta V$$

其中 $\alpha$ 为知情/toxic flow 占比，$\Delta V$ 为单边成交后预期价值漂移（markout 幅度），故 $h^*$ 是**半价差**而 $s^*$ 才是完整买卖价差。如果交易所能够把零售流量（低 $\alpha_{\text{retail}}$）与算法流量（高 $\alpha_{\text{API}}$）区分开，且只让做市商的 RPI 挂单与零售流撮合，则：

$$h_{\text{RPI}}^* = \alpha_{\text{retail}} \Delta V \ll h_{\text{org}}^* = \alpha_{\text{API}} \Delta V$$

这解释了为什么做市商愿意在 RPI 通道给出比公开盘口更窄的报价：它锁定的对手方是低毒性的零售单，而不是会在新闻或跨所价差出现时瞬间反向选择自己的算法单。与美国股票市场不同，加密交易所通常由**平台自己运营这套分层规则**，没有独立第三方 Wholesaler/PFOF 中间层，但保留了同样的价格歧视与可见性工程（对照 [美股订单路由、Wholesaler 内部化与 PFOF](us-equity-order-routing-pfof-and-internalization.md)）。

---

## 2. 四家场所 RPI 机制对照矩阵

| 场所 | 挂单/撮合规则 | 对手方与可见性 | 关键陷阱与时间线 |
| :--- | :--- | :--- | :--- |
| Bybit RPI | Post-Only，同价位最低优先级 | 仅匹配非算法 UI/App 订单；RPI 挂单在 API 盘口不可见 | 交叉的 RPI 挂单在 UI 隐藏但仍可被成交；帮助中心将 RPI 描述为面向授权/合格做市商，而 `2026-07-30` 扩展公告将访问扩大至机构/API 用户；具体资格以账户实时权限为准，套利型白名单租金被压缩 |
| OKX RPI | Post-Only，独立 `books-rpi` 频道（`totalQty - nonRpiQty`），`ordType: rpi` | Taker 需显式开启 `rpiTakerAccess: true` | `2026-07` 起以 RPI 取代 ELP，完整迁移窗口延续至 `2026-10-31`；最小名义金额报错 `54051`，受 `rpiMinLevel`/`rpiMinPxBand` 约束；订单改单时若漏传 `rpiTakerAccess` 会静默失去 RPI 权限；交叉 RPI 隐藏但仍可成交 |
| Paradex RPI | Post-Only，同价位最低优先级 | 仅匹配 Retail UI（JWT `token_usage=interactive`）订单，且这些订单同时受 `300ms` 速度缓冲与严格限频约束 | UI 会高亮显示交叉盘口，而标准 API 盘口保持未交叉且对 RPI 不可见；A1 Research `2026-01-16` 三小时快照称 UI 价差窄 `28%–61%`，属协议博客自报样本，不能当作独立长期审计 |
| Bitget RPI | `2026-03-12` 上线（金属永续试点），面向 Tier 1/2 做市商；Post-Only、同价位最低优先级 | 常规 API 订单簿流不含 RPI；独立 RPI 深度源会暴露 RPI 挂单，但 OpenAPI Taker 仍不可成交 | 若把独立 RPI 深度与 OpenAPI 可执行深度混用，会污染算法 BBO/Microprice，制造虚假套利信号与错误中间价 |

### 2.1 双轨盘口的执行含义

- **对 Taker**：若在 OKX 未显式开启 `rpiTakerAccess: true`（尤其在改单后），订单会退化为普通订单，吃不到 RPI 价差改善，却可能被当作普通流与算法对手成交。
- **对 Maker**：Bybit 与 Paradex 的 RPI 报价只在各自允许的零售通道内可成交，跨所对冲时不能假设 RPI 盘口挂单能在公开盘口被击中；OKX 的 `books-rpi` 频道才是重建 RPI 真实可成交深度的数据源。
- **对套利/路由**：Bitget 常规 API 订单簿流不含 RPI，而独立 RPI 深度源暴露的挂单对 OpenAPI Taker 不可成交；算法路由绝不能把可见 RPI 深度与 OpenAPI 可执行深度混在一起，否则会直接扭曲 BBO 与 Microprice，把幽灵流动性当成可执行深度。

---

## 3. Hyperliquid 链上防毒流与静默降级机制

Hyperliquid 把防毒流与延迟优势直接编码进共识/内存池优先规则，但大量规则是**静默失效**而非报错：

### 3.1 可用的优先级工具

- **`fast` 撤单标志**（`f: true`）：用于快速撤单，但不能用于撤销触发单。
- **撤单（`fast`）与 `ALO` 优先于同刻 `IOC`/`GTC`**：撤单（`fast`）与 `ALO` 几乎总是先于同刻 `IOC`/`GTC` 执行（约 `380ms` 端到端两块提交，发单时差 `<10ms` 仍可稳定排序）。
- **`split_client_blocks: true`**：官方文档称可为未执行输入带来 `70–150ms` 的读取加速。
- **防毒流做市工具箱**：Lead-Lag Quote Fade（检测延迟套利前兆后快速撤单）、Dual-Track Quoting（零售与算法分轨报价）、Markout/MMP 熔断（按成交后 markout 自动降风险）。这些机制与 CEX 的 RPI 目标一致，但实现层在链上内存池/排序器而非交易所内部撮合。

### 3.2 关键静默失效约束（官方文档原文语义）

| 约束 | 具体表现 | 容易踩的坑 |
| :--- | :--- | :--- |
| 抽象模式限制 | 内存池优先级仅在 Standard abstraction 下生效 | 使用 Unified Account 或 Portfolio Margin 时优先级被禁用，策略以为仍享受 ALO/fast 优先，实际没有 |
| 非交易动作降级 | 任何不属于该白名单（即 `noop, scheduledCancel, cancel, cancelByCloid, order, modify, batchModify` 之外）的 HyperCore 动作，在尚未提交前会使该主账户下发起该动作的子账户或金库的全部动作被降级（不影响同一主账户下其他子账户/金库） | 在交易流程中混入配置类等非交易动作，可能使该子账户/金库整段未提交动作失去优先排序 |
| `CoreWriter` 用户降级 | 仅直接由用户发送的 `CoreWriter` 动作会令该用户在内存池中被降级；经智能合约路由的 `CoreWriter` 调用不触发该降级 | 跨层直接调用 HyperEVM 的用户在不知情的情况下失去排序优势 |
| 优先级费余额门槛 | IOC/ALO 优先级费要求至少 `10 HYPE` 的可委托余额；优先级费仅按实际成交量计收 | 余额不足时优先级费不生效，高波动时无法获得优先排序 |

这些规则对做市商尤其危险：策略回测里假设的“快速撤单 + ALO 优先”在切换到统一账户、混入非交易动作或调用 `CoreWriter` 后可能完全消失，且 API 不会返回“你已被降级”的显式错误。

---

## 4. 与美股 PFOF/内部化的结构对照

| 维度 | 美股 PFOF/Wholesaler | 加密交易所原生 RPI | Hyperliquid 链上防毒流 |
| :--- | :--- | :--- | :--- |
| 分层主体 | 券商卖单给 Wholesaler，批发商内部化 | 交易所自设 RPI 通道与优先级 | 协议内存池优先级与 ALO/fast 规则 |
| 价格改善来源 | NBBO 内侧成交（次美分） | 零售侧更窄半价差 $h_{\text{RPI}}^*$ | 撤销/排序优先带来的成交选择权 |
| 可见性 | 零售单不显示在公开簿 | 各所不同（API 不可见 / 隐藏可成交 / 可见不可成交） | 全链上公开但可通过私有节点与快速撤单规避逆向选择 |
| 最大风险 | 路由冲突与订单流支付监管 | API 盘口污染与参数静默变化 | 账户抽象/动作类型导致优先级静默失效 |

---

## 5. 失效方式与反面证据

1. **隐藏却可成交的交叉 RPI 引发库存爆炸**：Bybit 与 OKX 均存在 RPI 挂单在常规盘口/UI 隐藏但实际可成交的规则；做市商若只按公开盘口重建敞口，会在极端行情中被隐藏挂单成交，导致库存瞬间超限。
2. **Bitget 深度源混用污染**：常规 API 订单簿流不含 RPI，但独立 RPI 深度源暴露的挂单对 OpenAPI Taker 不可成交；任何自动做市或套利信号若把两类深度混在一起，会产生幻影价差与错误对冲。
3. **OKX 改单静默丢失 `rpiTakerAccess`**：订单修改时未显式携带 `rpiTakerAccess: true` 会静默失去 RPI 权限，Taker 以为自己在吃改善价，实际按普通订单成交。
4. **Hyperliquid 抽象模式与 `CoreWriter` 静默降级**：Unified Account / Portfolio Margin 下内存池优先级禁用、仅直接由用户发送的 `CoreWriter` 会触发该用户内存池降级、混入非交易动作导致该子账户/金库整段降级；这些都不会报错，只会在成交质量上体现为慢性劣化。
5. **UI 自动化的逆选择**：Paradex RPI 只匹配 `token_usage=interactive` 的 Retail UI 订单，但 UI 端可以被自动化脚本伪装成零售流；一旦对手方识别出伪装，零售通道的低毒性假设会被反向利用。
6. **Bybit 权限普惠压缩白名单租金**：`2026-07-30` 扩展公告将 RPI Maker 访问扩大至机构/API 用户（具体资格以账户实时权限为准），原本只有少数授权做市商能享受的零售流优先权被稀释，依赖准入壁垒的收益模型需要重估。
7. **自报样本的外推风险**：A1 Research 的 `28%–61%` 价差改善仅来自三小时快照与协议博客，不能代表长期、跨行情、跨做市商库存周期的真实改善幅度；把它当作稳定 alpha 会高估策略容量。

---

## 关联卡片

- [Perp DEX 做市微结构：费率/延迟二元权衡、防毒流排序与拥塞配额博弈](perp-dex-market-making-microstructure-and-fee-latency-tradeoff.md)
- [非对称减速带（Asymmetric Speed Bump）微观结构均衡、幽灵流动性与跨所负外部性](asymmetric-speed-bumps-and-fragmented-liquidity-externalities.md)
- [美股订单路由、Wholesaler 内部化与 PFOF：价格改善、Make-Take 利益冲突与 Rule 605 审计](us-equity-order-routing-pfof-and-internalization.md)
- [Markout 曲线与逆向选择实证审计：做市商与限价执行的生死诊断](markout-and-adverse-selection-audit.md)
- [延迟套利竞赛与市场设计：CLOB 结构性租金、租金测度与批次拍卖 / Speed Bump / D-Limit 响应谱](latency-arbitrage-races-and-market-design.md)
