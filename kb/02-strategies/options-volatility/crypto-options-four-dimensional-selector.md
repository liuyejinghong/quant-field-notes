---
id: strat-crypto-options-four-dimensional-selector
title: "加密期权四维选品器：凸性、期限、IV 曲面残差与执行流动性"
domain: 02-strategies
subdomain: options-volatility
kind: concept
markets: [crypto-options]
tags: [options, volatility, svi, gamma, liquidity, selection]
evidence: practitioner
sources:
  - "FMZ Digest 11010, 方向看对，期权为什么还会亏？基于 Deribit、Binance、OKX 的加密期权“四维选品器” (2026-08-12), 发明者量化-小小梦, https://www.fmz.com/digest-topic/11010（作者自述，未经独立审计）"
updated: 2026-12-19
summary: "方向信号只决定 Delta 符号；同一方向下的加密期权必须按凸性（Gamma/Speed）、期限、IV 曲面残差与执行流动性四维过滤并排序，且在可成交 Ask 上计入成本与情景重定价。"
---

# 加密期权四维选品器：凸性、期限、IV 曲面残差与执行流动性

> **核心判断**：方向只解决 Delta 符号；同一方向下真正买的是 Gamma/Speed 凸性、Theta 期限、Vega 相对曲面定价与盘口成交能力，必须分层硬过滤后再排序。跨所 IV 差不是无风险套利，因为合约乘数、保证金、结算规则与流动性不同。文中统计与 API 映射为作者自述，未经独立审计，不可外推为普适 Alpha。

## 1. 从方向信号到二阶损益

单腿期权的一阶方向只由 Delta 决定，但短期盈亏对价格路径、时间和波动率变化高度非线性：

$$\Delta V \approx \Delta \cdot \Delta S + \frac{1}{2}\Gamma(\Delta S)^2 + \nu\,\Delta\sigma + \Theta\,\Delta t - C$$

其中 $\Delta = \partial V/\partial S$、$\Gamma = \partial \Delta/\partial S$、$\nu$ 为 Vega、$\Theta$ 为 Theta、$C$ 为成本。方向看对但 Delta 过小、Gamma 不足或 Theta 太高，仍可能亏损。

## 2. 四维过滤与排序

### 维度一：凸性（Delta/Gamma/Speed）

凸性衡量标的变动时头寸 Delta 的变化速度。Speed 是价值对标的三阶导数（$\text{Speed} = \partial\Gamma/\partial F$），可用有限差分近似：

$$\text{Speed} \approx \frac{\Gamma(F(1+\varepsilon)) - \Gamma(F(1-\varepsilon))}{2\varepsilon F}$$

作者给出一个粗略排序指标：

$$\text{GammaEfficiency} = \frac{\Gamma F^2}{\text{AskPremium}}$$

（本文算例）$F=100$、$\Gamma=0.02$、可成交权利金 AskPremium $=2.5$ 时，GammaEfficiency $=0.02 \times 100^2 / 2.5 = 80$；若 AskPremium 翻倍至 5，则指标降至 40。该指标只是排序代理，不是定价定律，必须与下面三个维度硬过滤配合。

### 维度二：期限（DTE、期限结构、拥挤度）

期限选择要求预测窗口被到期日覆盖，同时查看 ATM IV 期限结构、永续基差与资金费率拥挤度。总方差满足 $w(k) = \text{IV}(k)^2 T$，其中对数虚实值 $k = \ln(K/F)$。文中给出 SVI 形式的通用参数化（仅通用形式，未核验原始论文归属）：

$$w(k) = a + b\left[\rho(k-m) + \sqrt{(k-m)^2 + \sigma^2}\right]$$

（本文算例）取 $a=0.04$、$b=0.1$、$\rho=-0.3$、$m=0$、$\sigma=0.2$、$k=0$，则 $w(0)=0.04+0.1\times0.2=0.06$；若 $T=0.25$ 年，则隐含波动率 $\text{IV}=\sqrt{0.06/0.25}\approx0.4899$，即约 48.99%。参数本身会随时间和标的漂移，曲面残差不是无风险套利。

### 维度三：Valuation（IV 曲面残差）

先在可成交报价上计算曲面残差：

$$\text{AskResidual} = \text{AskIV} - \text{FairIV}$$

必须用可成交 Ask 的 IV，不能用 Mark IV 代替；便宜的是 Mark 不等于买得到。常用曲线指标包括：

$$\text{RR25} = \text{IV}_{25C} - \text{IV}_{25P}, \qquad \text{BF25} = \frac{\text{IV}_{25C}+\text{IV}_{25P}}{2} - \text{IV}_{\text{ATM}}$$

RR25 与 BF25 刻画偏度和蝶式相对 ATM 的错位；跨所 IV 差不等于套利，因为合约乘数、结算币种、保证金与到期规则不同；跨平台横比时可构建三平台共识 FairIV 计算 Cross-Venue Residual（注意并非无风险套利）。

### 维度四：执行流动性

执行层必须从盘口而非标记价计算：

$$\text{SpreadRatio} = \frac{\text{Ask}-\text{Bid}}{\text{mid}}, \qquad \text{Slippage} = \frac{\text{VWAP}-\text{BestAsk}}{\text{BestAsk}}$$

按目标仓位扫盘口计算 Slippage，避免只用盘口一档；OI 与 Volume 要分开看，报价过期直接丢弃。作者给出的 API 字段映射（作者自述，未独立核验）：Deribit 用 `public/get_instruments`、`ticker`、`get_order_book`；Binance 用 `/eapi/v1/exchangeInfo`、`/mark`、`/ticker`、`/openInterest`、`/depth`；OKX 用 `/api/v5/public/instruments`、`opt-summary`、`open-interest`、`market/books`。

## 3. 决策表与情景重定价

| 阶段 | 检查项 | 硬过滤/排序 | 失败处理 |
|---|---|---|---|
| 方向与基础交易性 | 方向信号、合约可交易、到期与乘数正确 | 先确定 Delta 符号与可用标的 | 方向不明或合约不可交易则淘汰 |
| 凸性 | Gamma、Speed、GammaEfficiency | 排序并剔除凸性过低 | 不进入候选池 |
| 期限 | DTE 覆盖预测窗口、ATM 期限结构、Basis/Funding | 硬过滤过短/过拥挤期限 | 不交易或换期限 |
| 曲面残差 | AskResidual、RR25、BF25 | 用可成交 Ask 排序 | Mark 便宜但 Ask 贵则淘汰 |
| 执行流动性 | SpreadRatio、深度 VWAP Slippage、OI/Volume、报价新鲜度 | 滑点与价差超限淘汰 | 丢弃过期报价 |
| 情景重定价 | 标的 $\pm\Delta S$、IV $\pm\Delta\sigma$、时间流逝后的理论价值减权利金与成本 | 多情景下仍具正期望才留下 | 只留 Top-K 候选 |

固定阈值（如 Delta 0.15）不应作为普适定律，跨品种应用横截面分位数或按标的波动率/流动性校准；选品前先统一币种、到期、执行价与合约乘数。

## 4. 失效方式与边界

- **Delta 不是常数**：随标的、时间和 IV 变化；方向看对仍可能因 Gamma/Theta 结构亏损，不能把一次方向判断当长期优势。
- **Mark IV 便宜不等于可成交便宜**：Mark 与 Ask 分离，曲面残差必须在 AskIV 上重算；滑点、价差与深度不足会吞掉相对价值。
- **曲面会漂移**：IV 曲面的偏度、期限结构与流动性的变化可能持续，不保证回归；曲面拟合参数也随样本变化。
- **买方最大亏损有限不等于风险低**：期权买方最大亏损是权利金，但持续小额时间价值归零、流动性折价与事件跳空会造成高频磨损。
- **跨所规则差异**：合约乘数、保证金、结算币种与到期规则不同，跨所 IV 差不能直接当无风险套利。
- **选品不能替代方向模型**：四维框架只解决同一方向下的合约选择与成本控制，不能替代方向预测和权利金预算；作者统计、API 映射与阈值均为作者自述，未经独立审计，不可外推。

## 关联卡片

- [波动率曲面无套利、远期方差、VVIX 与做市商 Gamma 流向](vol-surface-rv-forward-vol-vvix-and-dealer-flows.md)：补充 IV 曲面、远期方差与 Gamma 流向的理论背景。
- [期权相对价值交易台闭环：跨截面 VRP 漏斗、非线性定仓与机构流拥挤边界](relative-value-vol-trading-desk-workflow-and-sizing.md)：连接跨截面 VRP 漏斗与非线性定仓流程。
- [波动率偏度 Skew 交易与尾部保护策略](options-skew-and-tail-hedging.md)：补充 RR25/BF25 等偏度指标与尾部保护用途。
- [币本位反向期权 Inverse Options 的非线性 Delta 与损益结构](crypto-inverse-options.md)：解释币本位期权的非线性 Delta 与结算差异。
