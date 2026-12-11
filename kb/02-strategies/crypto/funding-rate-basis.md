---
id: strat-funding-rate-basis
title: "资金费率套息 / 期现基差（Cash-and-Carry）"
domain: 02-strategies
subdomain: crypto
kind: strategy
markets: [crypto-spot, crypto-perp]
tags: [crypto, funding, rate, basis, cash-and-carry, perpetuals, arbitrage]
evidence: empirical
sources:
  - "He, S., Manela, A., Ross, O. & von Wachter, V. (2022; rev. 2026-09-17). *Fundamentals of Perpetual Futures.* Working paper (arXiv:2212.06888)."
  - "Ackerer, D., Hugonnier, J. & Jermann, U. (2023/2024). *Perpetual Futures Pricing.* arXiv:2310.11771."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
updated: 2026-12-11
summary: "单交易所内买入现货并等名义做空永续或交割期货，保持 Delta 中性以收割散户杠杆多头支付的资金费率与正基差；与跨所永续套利不同，核心约束是现货占资与统一账户保证金缓冲。"
---

# 资金费率套息 / 期现基差（Cash-and-Carry）

> **核心判断**：单所期现套利（Cash-and-Carry）是加密市场最接近“结构性风险溢价”的 Delta 中性策略，本质是向高杠杆多头出租现货资产负债表；但扣除双边手续费、闲置保证金缓冲和熊市负费率空窗后，实际净收益远低于牛市瞬时年化费率，真正的杀手不是方向看错，而是逼空插针爆仓与交易所对手方违约。

| 难度 | 持有周期 | 市场 |
|---|---|---|
| 🟡 中级 | 数天至数月（按费率周期动态持有） | 单一 CEX 内 BTC、ETH、主流币现货 + 永续 / 季度交割期货 |

## 核心机制与经济逻辑

期现套利在**同一交易所内**买入现货（或使用币本位现货作抵押）并做空等名义价值的永续合约或交割期货，从而剥离币价涨跌敞口。需与 [跨交易所资金费率套利](crypto-cross-exchange-funding-arb.md) 明确区分：跨所套利依赖两家交易所永续合约之间的费率差且双腿可加杠杆，但承受致命的跨所保证金错配风险；单所期现套利虽需为现货腿付出 $1\times$ 资金占用（资本效率较低），却可依托统一账户（Unified/Portfolio Margin）或币本位合约（Coin-M）实现现货与空单保证金实时互抵，从根本上消除跨所划转延迟风险。

- **杠杆供需失衡溢价**：加密散户偏好通过永续合约获取 $5\times\text{–}20\times$ 多头杠杆，而原生现货套保盘供给有限，导致永续价格长期相对现货溢价（正资金费率），交割期货长期处于升水（Contango）。套利者充当“合成借贷提供方”，赚取这一结构性利差。
- **锚定与收敛机制**：永续合约通过每 $8$ 小时（部分交易所 $1\text{–}4$ 小时）多空互付资金费率强制锚定指数价格；交割期货则在到期日以指数均价现金交割，正基差必定收敛至零。

## 精确信号公式与数学定义

1. **永续合约资金费率年化折算**（主流 CEX 每日结算 $3$ 次，间隔 $H = 8$ 小时，全年 $365$ 天）：

$$\text{APR}_{\text{funding}} = f_{8\text{h}} \times \frac{24}{H} \times 365 = f_{8\text{h}} \times 1095$$

其中单期资金费率由交易所溢价指数 $P_t$ 与固定基础利率 $I$（Binance 等主流所默认 $I = 0.01\%$ / 8h，折合年化 $10.95\%$）经钳位函数（Clamp）合成：

$$f_{8\text{h}} = P_t + \text{clamp}(I - P_t, -0.05\%, +0.05\%)$$

2. **交割期货年化基差（Cash-and-Carry Basis）**：设现货价格 $S_t$、交割期货价格 $F_{t,T}$、距到期日剩余自然天数 $D = T - t$，则简单年化基差为：

$$b_{\text{ann}} = \frac{F_{t,T} - S_t}{S_t} \times \frac{365}{D}$$

3. **资金利用率修正后的净资本收益率**：若采用 USDT 本位隔离账户（现货占资 $1$ 份，合约空单预留 $1/L$ 份保证金，实际名义杠杆 $L \in [2, 3]$），扣除双腿往返交易成本 $C_{\text{rt}}$（4 次成交费率 + 滑点）与无风险稳定币收益 $r_f$，预期持有 $D_{\text{hold}}$ 天的超额年化收益为：

$$\text{NetAPR} = \frac{\text{APR}_{\text{gross}} - C_{\text{rt}} \times \frac{365}{D_{\text{hold}}}}{1 + 1/L} - r_f$$

## 组合构建、权重与执行规则

| 参数项 | 推荐机构基准 | 实盘设定依据 |
|---|---|---|
| 标的池筛选 | BTC、ETH 及前 20 高流动性主流币 | 避免小币现货深度不足与永续 ADL 风险 |
| 入场阈值 | 7 日滚动年化费率 $> 12\%$ 且建仓基差不低于钳位公允折价（保守实操常取 $\ge 0$ 或 $\ge -5\text{ bp}$） | 确保至少 10–14 天内回收往返成本并跑赢国债/稳定币息，同时避免在 $r<\iota$ 正常贴水时误判 |
| 资金与杠杆架构 | 优先统一账户/币本位 $1\times$；USDT-M 合约腿 $L \le 2.5\times$ | 预留至少 $+40\%\text{–}60\%$ 上涨缓冲，抵御单日逼空 |
| 负费率切换规则 | 连续 3 个结算周期（24h）$f_{8\text{h}} < 0$ 或 7 日均值 $< 3\%$ | 及时平仓切回稳定币生息，不硬扛负费率失血 |
| 执行方式 | 现货端拆单 TWAP/Maker，合约端紧随对冲（Leg-first 流动性差的一侧） | 严控双腿成交价差（Execution Leg Risk） |

```python
# 期现资金费率套利核心状态机（每日/每 8h 结算前检查）
def evaluate_cash_and_carry(f_8h_hist, basis_pct, cost_rt=0.0018, rf_apr=0.045):
    apr_7d = sum(f_8h_hist[-21:]) / 21 * 1095
    apr_24h = sum(f_8h_hist[-3:]) / 3 * 1095
    # 建仓：7 日均化费率显著覆盖成本且当前基差不贴水
    if apr_7d > max(0.12, rf_apr + cost_rt * (365 / 14)) and basis_pct >= -0.0005:
        return "ENTER_OR_HOLD"
    # 退出：连续 24h 负费率或 7 日收益跌破稳定币无风险基准
    if apr_24h < 0.0 or apr_7d < rf_apr:
        return "EXIT_TO_STABLES"
    return "HOLD_NO_NEW_ENTRY"
```

## 市场摩擦与数据需求

- **交易成本与回收期**：普通 VIP0 吃单双腿开平（4 笔）成本可达 $0.20\%\text{–}0.35\%$；即便使用 Maker 挂单优化至 $0.08\%\text{–}0.12\%$，在年化 $15\%$ 费率下也需持有 $2\text{–}4$ 天才打平，频繁进出会将全部利差消耗在手续费上。
- **抵押折算率与借贷成本**：统一账户下非 BTC/ETH 现货的抵押率（Collateral Ratio）常阶梯折减至 $0.5\text{–}0.85$，价格暴涨时合约空单浮亏产生 USDT 负余额会触发高额小时借币利息。
- **数据需求**：交易所历史 8h 资金费率序列、现货与永续/交割合约的分钟级盘口（L1/L2）快照、标记价格（Mark Price）与指数价格偏差记录，以及各币种梯度维持保证金率表（Tiered MMR）。

## 学术与实证表现边界

期现套利呈现极强的**周期依赖性**：资金费率在牛市高企、在去杠杆期跌入负值，扣除双边费用与闲置保证金成本后，净收益与美债短端利率（T-Bills）常常持平。把它当全天候稳定收益源，是这类策略最常见的定位错误。

### 静态 carry 与动态收敛的精确对照（2020-01 至 2024-03，小时频，无费用假设）

He et al.（2022，2026-09-17 修订版）在同一 BTC 样本上给出两条口径，差异完全来自**信号结构**而非杠杆：

| 口径 | 年化收益 | 年化波动 | Sharpe | MaxDD |
| :--- | :--- | :--- | :--- | :--- |
| 静态 always-on carry（无费） | $10.18\%$ | $4.55\%$ | $2.24$ | $-5.33\%$ |
| 动态随机到期套利 RMA（无费） | $52.55\%$ | $4.51\%$ | $11.65$ | $-3.82\%$ |

$2.24$ 与 $11.65$ 的差距（约 $5\times$）说明：**全天候单向持有现货+空永续只拿到资金费这一条腿的报酬，而围绕无套利带做双向收敛交易时，收益主体切换为价格向现货的收敛**。该文对 BTC 无费 RMA 的分解为：收敛贡献 $37.61\%$、资金费贡献 $14.94\%$，合计 $52.55\%$，即约 $71.6\%$ 来自收敛。若把 RMA 当“高频收资金费”运营，会在费率回归 $0.01\%$ 均衡时误判策略已失效，进而用错误的退出规则切断真正的收益来源。

### 为什么“公允价”不是现货价：钳位资金费的方向性

资金费现金流等价于隐含回购利率，因此永续的无套利价由资金费函数本身决定。在交易所实际使用的钳位口径 $\Phi(p)=\kappa p+\operatorname{clamp}(\iota-\kappa p,-\gamma,+\gamma)$ 下，无套利解（$r\neq\iota$ 时）为

$$F_t=\frac{\kappa}{\kappa+\operatorname{sgn}(\iota-r)\,\gamma-r}\,S_t$$

代入 Binance 参数 $\kappa=1$、$\gamma=0.05\%$、$\iota=0.01\%$（每 8h）与同期 $r=0.005\%$（每 8h）得 $F_t\approx 0.99955\,S_t$，即理论永续价相对现货**折价约 4.5 bp**。这与“永续总是溢价”的直觉相反：样本内约 $93\%$ 的小时满足 $r<\iota$，此时钳位处于饱和、由价格折价来消化多余的利率项。**做期现套利时若把现货价当公允价，会在本应贴水的时段把正常折价误读成负基差**（这亦解释了上方实操代码中允许 `-5 bp` 容差的原因）。

同类钳位设计在 Hyperliquid 上同构（沿用 Binance 的 clamp 口径），因此上述折价方向在跨所对照时依然成立；完整的推导、区间解与含成本无套利带见 [永续合约无套利定价与 RMA 收敛收益](perpetual-futures-no-arbitrage-pricing-and-rma.md)。

> 口径提醒：论文对含费率阈值策略采用**活跃时段年化夏普** $\text{SR}=(\mu/\sigma)\sqrt{N_a}$——高档费率（需 30 日 \$1M 现货 / \$15M 期货 **maker** 量）下 BTC 仅约 $24.19\% / 23.22\%$ 的小时持仓，对应活跃夏普 $3.35 \to 3.27$（无费 $11.65$ 为 $100\%$ 持仓），且建立在小时价、即时成交、零冲击与零交易所违约假设上，样本止于 2024-03，不可外推为 2025–2026 当前收益。

## 失效方式与反面证据

1. **交易所对手方毁灭风险（FTX 2022）**：期现套利必须在中心化交易所内托管全额现货与合约保证金，一旦交易所挪用资产或破产，多年累积的 $10\%\text{–}20\%$ 年化利差会一次性归零。2022 年 11 月 FTX 崩盘导致数十亿美元 Delta 中性资金费率基金净值归零或长期冻结。
2. **USDT-M 空头腿逼空强平（Short Squeeze Liquidation）**：若现货与 USDT-M 合约未打通统一保证金，当标的在数小时内暴涨 $40\%\text{–}80\%$ 时，合约空头腿在来不及卖出变现现货补充保证金前即被强制平仓，套利组合瞬间裸露为单边现货多头，随后暴跌造成双重亏损。
3. **负费率持续反转与去杠杆失血**：2021 年 5 月（519）、2022 年 6 月（LUNA/3AC 连环清算）及 2024 年 8 月去杠杆期，BTC/ETH 资金费率均连续数周维持负值，同时永续贴水扩大（负基差），若未执行严格退出纪律或平仓时遭遇盘口流动性枯竭，会产生显著实盘亏损。
4. **交割期现的基差扩大强平与自动减仓（ADL）**：持有季度交割期货空单期间，即便到期必收敛，中途牛市情绪失控导致基差从 $+8\%$ 飙升至 $+35\%$ 也会在账面产生巨额浮亏并触发强平；极端行情下高盈利空单还可能被交易所 ADL 强行平仓，破坏 Delta 中性。

## 原始研究与文献

- He, S., Manela, A., Ross, O. & von Wachter, V. (2022; rev. 2026-09-17). *Fundamentals of Perpetual Futures.* Working paper (arXiv:2212.06888). 未通过同行评审；2022 版现金流设定不一致（解出 $F_t=(1+r/\kappa)S_t$），修订版修正为钳位口径。
- Ackerer, D., Hugonnier, J. & Jermann, U. (2023/2024). *Perpetual Futures Pricing.* arXiv:2310.11771. 线性资金费下的闭式解 $F_t=\kappa/(\kappa-r)S_t$ 首见于此文。

## 关联卡片

[永续合约无套利定价与 RMA 收敛收益](perpetual-futures-no-arbitrage-pricing-and-rma.md) · [跨交易所资金费率套利](crypto-cross-exchange-funding-arb.md) · [永续合约机制：标记价格、ADL 与保证金](../../04-execution-microstructure/perp-mechanics-mark-adl-margin.md) · [永续合约引擎黑盒：资金费率、标记价与清算瀑布](../../04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md) · [FTX 2022 对手方风险复盘](../../07-postmortems-cases/case-ftx-2022-counterparty-risk.md) · [加密货币趋势跟踪](crypto-trend-following.md)
