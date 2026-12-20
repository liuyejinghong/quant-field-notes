---
id: strat-funding-rate-basis
title: "资金费率套息 / 期现基差（Cash-and-Carry）"
domain: 02-strategies
subdomain: crypto
kind: strategy
markets: [crypto-spot, crypto-perp]
tags: [crypto, funding-rate, basis, cash-and-carry, perpetuals, arbitrage]
evidence: empirical
sources:
  - "He, S., Manela, A., Ross, O. & von Wachter, V. (2022; rev. 2026-09-17). *Fundamentals of Perpetual Futures.* Working paper (arXiv:2212.06888)."
  - "Ackerer, D., Hugonnier, J. & Jermann, U. (2023/2024). *Perpetual Futures Pricing.* arXiv:2310.11771."
  - "Based on awesome-claude-trading by @RitOnchain (https://github.com/RitOnchain/awesome-claude-trading), licensed under CC BY 4.0 (adapted and restructured)"
  - "FMZ Digest 10817, 现货-交割套利策略的实践探索：从理想到现实的那些坑 (2025-11-28), ianzeng123, https://www.fmz.com/digest-topic/10817（作者自述原型开发日志，未经独立审计）"
  - "DimaQuant (2026-09-25), Trading Crypto Funding Rates — Part 1, DimaQuant Substack, https://dimaquant.substack.com/p/does-funding-contain-useful-information（Practitioner 自述，未公开代码/逐笔数据，非同行评审实证）"
  - "DimaQuant (2026-09-28), Trading Crypto Funding Rates — Part 2, DimaQuant Substack, https://dimaquant.substack.com/p/can-we-trade-funding-information（Practitioner 自述，未公开代码/逐笔数据，非同行评审实证）"
  - "Loris Tools (loris.tools), 公开搜索摘要（2026-12；仅搜索摘要核验，未直连审计）, https://loris.tools"
  - "Zuudot (逐点交易系统) 官方文档 docs.zuudot.com 与 zuudot/order-executor 仓库（Proprietary，2026-09-24；闭源商业，开发者 API 未开放）, https://docs.zuudot.com/"
updated: 2026-12-20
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

## 资金费率横截面信号与交易成本消融（DimaQuant Part 1–2，Practitioner 自述）

> 口径：Binance 2023–2025（含退役合约，非全历史覆盖），按 UTC 日汇总已结算资金费，成本 10 bps/成交额（开平都计）；作者自述回测，未公开代码/逐笔数据，非同行评审实证。

- **广样本五分位**：按当月前已知市值映射 Top20/50/100；便宜-昂贵五分位未来 1/3/7 日总回报（含资金费）毛差 10.7/19.4/21.3 bps。3 日资金费 +41.5 bps 被价格 -22.2 bps 抵消后为 19.4 bps（按披露一位小数直接相减为 19.3 bps，差 0.1 bps 系四舍五入）；剔除最大 1% 绝对结果后 19.4→38.2 bps。资金费持续性在日/3 日/7 日窗口均正相关，6 日均值下 Top20 便宜组次日 88% 仍便宜、6 日后 62%，但 2025 年转负。
- **日频多空被成本吞噬**：最简单日频 Top50 多空毛 SR 0.55、\$10k→\$12,740；扣 10 bps 后净 SR -0.47、终值 \$7,470、年换手 177.9x、净 MDD -32.7%。
- **降频与连续打分**：3 日信号日频/3 日/周频净 SR -0.47/-0.29/+0.43（周频中位换手 57.0x，7 个起始日 0.08～0.97，中位 MDD 约 33%）；6 日信号周频中位换手 53.1x、净 0.51（区间 52.0–54.1x，MDD 40%）；6 日连续打分 Top50 毛 0.85/净 0.32、换手 12.0x、平均毛敞口 10.6%、MDD -3.8%、终值 \$10,205。
- **仅做多与成本/延迟边界**：6 日仅做多 Top20/Top50 净 SR 0.61/0.50，相对等权基准日均仅优 +0.19/+0.58 bps（不确定区间含 0）；Top20 删 SOL 后净 0.61→0.35，2025 年 Top20 -1.3%/Top50 -12.3%；所有 buffer 在 20 bps 单边下转负，延迟 1 日使 0%/20% buffer 均转负；广样本归因资金费 +\$560、价格 -\$235、成本 -\$526（分项仅作方向性分解）。结论是把 carry 当多特征之一，而非独立策略。
- **工具雷达**：loris.tools 自称覆盖 40+ CEX/DEX 的永续 screener/资金费率套利扫描，将 1h/4h/8h 结算归一化为 8h bps，并提供历史资金费图表/热图（搜索摘要未核实回测器源码）；zuudot 为闭源商业跨所套利基础设施，文档按实际买入边卖价/卖出边买价定义可执行开/关仓价差、提示同名资产合约面值与双腿非原子风险，开发者 API 未开放、执行器源码未公开。详见[公共信息源与趋势图谱](../../06-research-systems/public-quant-communities-and-trend-map.md)。

## 现货-交割套利落地陷阱（FMZ 10817 工程补丁）

上述现货-永续/交割的理论框架落到交割合约原型开发时，失败往往来自执行与数据口径而非价差模型本身。FMZ 10817（ianzeng123，2025-11-28）记录了现货-交割套利从“价差偏离 2 倍标准差开平”到可运行原型的工程踩坑（本节按六类执行补丁重新归类；作者明确声明该原型仅为半成品、不具直接实盘投资价值）：

- **ADF 平稳性门控**：并非所有价差序列都会回归，临近交割日行为更易漂移。策略对价差序列做 ADF 检验（默认 `maxLag = floor(12 * (n/100)^(1/4))`，样本不足 10 条直接报错）并设 p 值阈值 `0.1`；同时维护连续失败计数器，**连续 3 次检验不通过即禁止开仓**，检验通过才清零，避免在市场状态异常时盲目开仓。作者最初叠加方差比、半衰期、KS 等检验，反而把开仓机会压得过少，最终只保留 ADF。
- **Ticker 滞后 vs Depth 实时中间价**：`Ticker.Last` 是最近一笔成交价；交割合约流动性差时可能数分钟无成交，Ticker 停留在旧价，而盘口已移动。原文给出的偏离经验值为平稳期 `0.1%–0.5%`、波动期 `1%–3%` 甚至更高，足以吞掉原本仅约 `0.5%` 的价差优势。落地采用双轨口径：用 Ticker 维护历史价差序列以保证连续性（供 ADF 与 Z-Score 估计），但**开仓前二次确认、限价单定价和实时盈亏优先改用 Depth 最优买一卖一中间价（获取失败再回退 Ticker）**；基于 Depth 重算的实时 `|Z-Score|` 跌破入场阈值即取消本次开仓。
- **现货市价买单金额口径**：期货市价单与现货限价单数量单位是币量，但**现货买单的市价路径**下单字段是 **USDT 金额**。若直接复用同一 `amount`，会按错误单位放大或缩小现货腿；需在下单封装层按当前 Depth 中间价把 `amount` 换算成 USDT 金额，并保留限价单的币量路径。
- **单腿成交回滚**：两条腿很少同时成交，一条腿成交、另一条腿失败即裸露单边方向风险。任一腿下单失败时立即用市价单平掉已成交腿，并对该交易对记冷却。市价单本身也可能因风控或深度不足被拒，因此下单需“限价优先、最多重试 3 次、市价兜底”的降级链。
- **残留仓位优先平仓与冷却**：策略重启或上次平仓失败会在期货账户留下旧仓，若直接开新仓会叠加敞口。每次开仓前先查询该交割合约持仓，`|Amount| > 0` 则先反向全平；平仓失败直接终止本次开仓。任何开仓失败（单腿失败、机会消失、残留平仓失败等）都会给该交易对加 **10 分钟冷却**，避免在流动性异常时连续重试白送手续费。
- **二次 Depth 确认**：从信号检测到实际下单之间价格会变，原文在真正下单前重新抓取双腿 Depth 中间价、重算价差与 Z-Score，机会消失就放弃；限价单价格也以 Depth 中间价为锚，按当前价差与均值价差的偏离动态调整并设置上下限，而不是沿用陈旧的 Ticker 价。

## 失效方式与反面证据

1. **交易所对手方毁灭风险（FTX 2022）**：期现套利必须在中心化交易所内托管全额现货与合约保证金，一旦交易所挪用资产或破产，多年累积的 $10\%\text{–}20\%$ 年化利差会一次性归零。2022 年 11 月 FTX 崩盘导致数十亿美元 Delta 中性资金费率基金净值归零或长期冻结。
2. **USDT-M 空头腿逼空强平（Short Squeeze Liquidation）**：若现货与 USDT-M 合约未打通统一保证金，当标的在数小时内暴涨 $40\%\text{–}80\%$ 时，合约空头腿在来不及卖出变现现货补充保证金前即被强制平仓，套利组合瞬间裸露为单边现货多头，随后暴跌造成双重亏损。
3. **负费率持续反转与去杠杆失血**：2021 年 5 月（519）、2022 年 6 月（LUNA/3AC 连环清算）及 2024 年 8 月去杠杆期，BTC/ETH 资金费率均连续数周维持负值，同时永续贴水扩大（负基差），若未执行严格退出纪律或平仓时遭遇盘口流动性枯竭，会产生显著实盘亏损。
4. **交割期现的基差扩大强平与自动减仓（ADL）**：持有季度交割期货空单期间，即便到期必收敛，中途牛市情绪失控导致基差从 $+8\%$ 飙升至 $+35\%$ 也会在账面产生巨额浮亏并触发强平；极端行情下高盈利空单还可能被交易所 ADL 强行平仓，破坏 Delta 中性。

## 原始研究与文献

- He, S., Manela, A., Ross, O. & von Wachter, V. (2022; rev. 2026-09-17). *Fundamentals of Perpetual Futures.* Working paper (arXiv:2212.06888). 未通过同行评审；2022 版现金流设定不一致（解出 $F_t=(1+r/\kappa)S_t$），修订版修正为钳位口径。
- Ackerer, D., Hugonnier, J. & Jermann, U. (2023/2024). *Perpetual Futures Pricing.* arXiv:2310.11771. 线性资金费下的闭式解 $F_t=\kappa/(\kappa-r)S_t$ 首见于此文。

## 关联卡片

[永续合约无套利定价与 RMA 收敛收益](perpetual-futures-no-arbitrage-pricing-and-rma.md) · [跨交易所资金费率套利](crypto-cross-exchange-funding-arb.md) · [永续合约机制：标记价格、ADL 与保证金](../../04-execution-microstructure/perp-mechanics-mark-adl-margin.md) · [永续合约引擎黑盒：资金费率、标记价与清算瀑布](../../04-execution-microstructure/perp-funding-mark-algorithm-design-and-adl.md) · [FTX 2022 对手方风险复盘](../../07-postmortems-cases/case-ftx-2022-counterparty-risk.md) · [加密货币趋势跟踪](crypto-trend-following.md) · [Boros 资金费率利率空间：三腿/四腿到期净额、计费起点与保证金错配](boros-funding-rate-spread-hedging.md)：补充固定利率/Spread 市场锁定跨所资金费率差与保证金错配边界。 · [趋势策略的非价格正交条件化：资金费率拥挤度、跨资产龙头约束与多空非对称风控](trend-conditioning-funding-crowding-and-asymmetric-risk.md) · [公共信息源与趋势图谱](../../06-research-systems/public-quant-communities-and-trend-map.md) · [加密回测捷径消融与 5 项破坏性自检](../../03-backtesting-validation/crypto-backtest-shortcut-ablations-and-smell-tests.md)
