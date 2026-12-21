---
id: strat-0dte-short-vol-strategies-frictions-and-tail-risks
title: "0DTE 卖波策略：半价差量纲、强平与左尾风险"
domain: 02-strategies
subdomain: options-volatility
kind: strategy
markets: [options, equities]
tags: [0dte, iron-condor, short-volatility, transaction-cost, pin-risk, gamma-exposure, backtest-pitfalls, spx]
evidence: empirical
sources:
  - "Beckmeyer, Branger & Gayda (2023), Retail Traders Love 0DTE Options... But Should They?, Working Paper (SSRN 4404704)"
  - "Bryzgalova, Pavlova & Sikorskaya (2023), Retail Trading in Options and the Rise of the Big Three Wholesalers, Journal of Finance 78(6), 3465-3514 (DOI 10.1111/jofi.13285)"
  - "Vilkov (2023/2026) & vilkovgr/0dte-strategies (MIT, https://github.com/vilkovgr/0dte-strategies — KNOWN-ISSUES.md, code/analysis/cost_units.py & code/analysis/compute_implementable_pnl.py)"
  - "Cboe Global Indices, Cboe 1-Day Volatility Index (VIX1D) Methodology & SPX/SPXW Product Specifications"
  - "OCC Exercise-by-Exception & 17:30 ET Contra-Exercise"
  - "Adams, Dim, Eraker, Fontaine, Ornthanalai & Vilkov (2026), Do S&P 500 Options Increase Market Volatility? Evidence from 0DTEs, Working Paper (SSRN 4692190)"
  - "itsfabtrading/Gex-Multi (Apache-2.0, https://github.com/itsfabtrading/Gex-Multi — gex_multi.py:215 & gamma_exposure.py)"
  - "3YI29/gex-key-levels (MIT, https://github.com/3YI29/gex-key-levels — gex/model.py::{black_scholes_gamma, flip_nearby, scope}, gex/providers/yahoo.py, gex/index_futures.py, config.example.json)"
  - "Almeida, Freire & Hizmeri (2025), 0DTE Asset Pricing, Working Paper"
updated: 2026-12-13
summary: "0DTE 铁鹰的正中位数可以与负均值并存；先校验全腿半价差和手续费的单位，再按账户能否持有到期重建强平、结算与断腿损失。"
---

# 0DTE 卖波策略：半价差量纲、强平与左尾风险

> **核心判断**：卖方多数日收下小额权利金，少数单边行情却可能吃掉累计盈利。要判断策略能否赚钱，先问每条腿实际付了多少价差，再问账户能否持有到结算。高胜率回答不了这两个问题。

## 1. 0DTE 卖波的收益分布：高胜率、正中位数与负偏左尾

### 1.1 从铁鹰的一笔交易拆解均值

卖出内侧看跌与看涨，同时买入两端保护翼，构成收取净权利金的铁鹰（Iron Condor）。若到期落在两条短腿之间，卖方保留净权利金；若单边跳过保护翼，亏损可迅速接近该侧翼宽减去净权利金。

对全部腿完整持有到期的等宽铁鹰，以同一报价单位记翼宽为 $W$，中间价净收入为 $C$，执行成本为 $F$。忽略其他现金流：

| 到期位置 | 卖方净损益 | 哪种统计量容易误导 |
| :--- | :--- | :--- |
| 两条短腿之间 | $C-F$ | 频繁小赢抬高胜率和中位数 |
| 穿过一侧短腿，距该短腿 $x$，尚未到保护翼 | $C-x-F$ | 只统计是否穿越短腿，漏掉穿越幅度 |
| 到达或越过任一保护翼 | $C-W-F$ | 最大损失有限，不代表相对单笔盈利很小 |

设 $p$ 为毛盈利概率，$G$ 为盈利时的平均毛利，$L$ 为其余交易的平均损失绝对值，平手计零。统一用每笔、同一资金分母核算：

$$
\mathbb{E}[\Pi_{\mathrm{net}}]=pG-(1-p)L-\mathbb{E}[F].
$$

即使多数交易扣费后仍盈利，只要少数损失的加权金额超过其余利润，均值就为负。盘中穿翼后回到区间，静态到期账可能盈利，提前被迫平仓的账户却已实现亏损。

### 1.2 七类复现结构不是七笔同方向卖波

`vilkovgr/0dte-strategies` 的七类结构应按腿的方向和数量分别核算。下表是到期损益检查，不是各组的实测排名。

| 结构组 | 收益来源或比较基准 | 首要压力情景 |
| :--- | :--- | :--- |
| Strangle / Straddle | 卖出宽跨式或同档跨式（Short Straddle），用权利金抵消双向移动 | 单边跳离卖出区；无保护翼时不能套用铁鹰损失上限 |
| Iron Butterfly / Condor | 铁蝶两条短腿同档，铁鹰分档；买入保护翼限制到期损失 | 铁蝶的最大毛利集中于中心行权价，铁鹰的最大毛利区间较宽；均要支付多腿摩擦 |
| Risk Reversal | 看涨与看跌一买一卖，带方向与两翼相对定价敞口 | 标的朝卖出腿一侧跳动，不能按区间卖波估计损失 |
| Bull Call Spread | 买低档看涨、卖高档看涨的垂直价差 | 未涨过盈亏平衡点，价差与手续费进一步侵蚀有限收益 |
| Call Ratio Spread | 看涨腿数量不等，需展开每档净张数 | 若高档净卖出数量超过低档买入数量，向上穿透后仍有裸露空腿 |
| Bear Put Spread | 买高档看跌、卖低档看跌的垂直价差 | 下跌不足以覆盖初始净支出与摩擦 |
| Put Ratio Spread | 看跌腿数量不等，按下跌方向逐档重算 | 若低档额外卖出看跌，深跌时损失重新扩大 |

### 1.3 零售成交的证据与识别限制

Beckmeyer、Branger 与 Gayda（2023）研究零售 0DTE 交易；Bryzgalova、Pavlova 与 Sikorskaya（2023）提供更广的零售期权成交证据。两者的样本口径不能直接合并。

- **交易成本**：零售偏好超短期权，承受较宽的有效买卖价差。单腿方向买入还可能为隐含波动率支付过高价格；多腿卖方则要跨过多条腿的盘口。
- **分布形状**：0DTE 铁鹰可同时呈现高胜率、正交易中位数和严重左偏。把盈利笔数替代净损益，会忽略跳空亏损的大小。
- **识别分歧**：SLAN / MLAT / SLIM 等拍卖标签只覆盖部分零售流量。若看不到反向平仓而假设持有至到期，估算的损益也会改变。拍卖占比不能直接当作账户口径的散户占比。
- **尾盘检验**：按剩余期限和虚实程度匹配成交与当时中间价，比较盘中和尾盘有效价差。将尾盘急剧走阔列为压力情景，不把全样本宽价差当成分时结论。

## 2. 源码级尸检：`vilkovgr/0dte-strategies` 的 1/100 半价差错误

### 2.1 同一标的分母，两种数值尺度

Vilkov 复现库的 `KNOWN-ISSUES.md` 在 2026-08 记录了由 `gex.live` 报告的错误。问题出在从中间价毛收益推到可执行净收益的减法，固定手续费并没有错。

| 字段 | 存储单位 | 扣费前的处理 |
| :--- | :--- | :--- |
| `bas` | 全价差占标的的比例小数，即 `(ask - bid) / spot` | 单次从中间价跨到对手价，先取一半，再乘 100 转为百分数 |
| `mid`、`tv` | 报价中间价、时间价值各自占标的的比例小数 | 不可直接与百分数相减 |
| `reth_und` | 标的百分数，`(payoff - mid) * 100`，括号内两项均已除以标的 | 保持这个尺度作为净损益的记账单位 |
| 固定费用 | 百分数值 `0.005`，即 0.5 bp | 已经同量纲，不再乘 100 |

**复算单次跨价差**：取与约 2.2 bp 半价差对应的示例 `bas = 0.00044`。下式每个 `_pct` 数值都以标的百分数记账：

```python
bas = 0.00044
half_spread_pct = (bas / 2) * 100
fee_pct = 0.005
cost_pct = half_spread_pct + fee_pct
```

- **旧减法**：把 `bas / 2` 的数值 `0.00022` 直接从百分数收益扣除，只扣约 0.022 bp，即正确半价差的 `1/100`。
- **正确减法**：扣 `0.022` 个百分点，即约 2.2 bp；同一笔固定费用仍是 0.5 bp。示例总成本从约 0.522 bp 变为约 2.7 bp，并非整笔成本放大百倍。
- **多腿汇总**：每笔实际跨价差的成交按绝对张数加成本，不让买卖腿互抵。若已使用成交买卖价，勿再扣同一次半价差；到期结算与提前反向成交分开记账。

### 2.2 独立量纲体检与回归守卫

1. **还原报价**：`KNOWN-ISSUES.md` 中 `bas * spot` 对应的平均全价差约 \$1.33。若把比例小数误当百分数，反推仅约 \$0.013，低于 \$0.05 最小跳动。此处查的是全价差，不是半价差或整张合约金额。
2. **检查尺度**：`code/analysis/cost_units.py` 的 `assert_percent_of_spot_scale()` 采用 `MIN_HALF_SPREAD_PCT = 0.002` 和 `MAX_HALF_SPREAD_PCT = 0.50`，对应半价差区间 `[0.2 bp, 50 bp]`。百倍错位触发 `CostScaleError`。
3. **隔离固定费用**：对半价差单独做断言。若先把手续费混入，上例错误合计 0.522 bp 反而能越过下限，掩盖回归。

### 2.3 修复后的净夏普如何验收

固定入场时点、每腿数量和持有到期规则，逐组保存毛收益、旧扣费、修正扣费三列。用同一标的分母、样本日期和年化口径，按净收益序列重新估计均值与标准差。

若整列收益同时换单位，均值与标准差同比例变化，夏普不变；若只修正半价差，均值会下降，变动成本还会改变标准差。**七类净夏普是否全部转负**需要逐组结果验证，不能仅凭成本修复推断。

## 3. SPXW 欧式现金结算与 SPY / QQQ 美式交割的强平断层

| 时间或机制 | SPXW 当日到期 | SPY / QQQ 当日到期 |
| :--- | :--- | :--- |
| 合约权利 | 欧式、PM 现金结算，乘数 \$100 | 美式、实物交割，须考虑行权和被指派后的持股或交股能力 |
| 14:00–15:45 ET（因券商而异） | 不涉及 ETF 份额交割；仍须核对账户风控 | 资金不足的价差账户可能遭券商提前强平（具体窗口以所用券商协议为准，见[期权行权与结算卡](../../04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md)），回测应另设市价平仓情景 |
| 到期停盘 | 16:00 ET；16:15 ET 属于未到期序列 | 16:15 ET；合约仍在交易不保证账户仍能持仓 |
| 默认行权 | 按现金结算结果核算，不交割 ETF | OCC 例外行权机制（Exercise-by-Exception），价内达到 \$0.01 默认行权 |
| 盘后至 17:30 ET | 无实物腿反行权造成的隔夜股票缺口 | 反行权指令窗口（Contrary Exercise Advice）可能使两腿结果不配对，留下单边股票风险 |

**回放顺序**：先检查交割资金和券商处置，再判断能否持有到停盘，最后才对剩余合约模拟行权与指派。已被强平的腿不能继续享受收盘前反转。

**Pin Risk 例子**：若 SPY 收在短腿行权价附近，保护腿未行权，短腿却被指派，账户将承接单边股票头寸。此时用完整价差的到期损失上限衡量后续持股风险，会漏掉断腿后的价格变化。

## 4. 公开日频 OI GEX 估算器的三类结构失真

`itsfabtrading/Gex-Multi` 的 `gamma_exposure.py` 按标的变动 1% 计算美元 Gamma 敞口。对单一合约序列，先不赋予做市商方向：

$$
\mathrm{GEX}_{1\%}=\mathrm{OI}\times100\times S^2\times0.01\times\Gamma.
$$

`open_interest` 是未平仓张数。一个 $S$ 来自价格变动 $0.01S$ 对 Delta 的影响，另一个 $S$ 将对冲数量换为美元名义金额。结果不是期权盈亏，也不是下一笔实际对冲订单。

| 失真来源 | 哪一步缺数据 | 复盘时怎样处理 |
| :--- | :--- | :--- |
| 隔夜静态 OI | 前日 OCC OI 看不到当日新增与平仓，也不能完整识别做市商 Stale 库存 | 需要带方向的 Cboe Open-Close 流量才能拆分 Stale / New；缺数据时只报静态情景 |
| 固定符号 | 例如套用 `+Call / -Put`，等于用合约类型猜做市商多空 | 对关键档位反转假设重算；若净方向随之翻转，就没有稳健的方向信号 |
| 跨品种账本 | 单链无法观察其他头寸抵消了多少风险 | 将 ES、SPY 对冲及离散度组合列为待核敞口，不把单链总额当成必经某一市场的订单量 |

**期限还被截断**：`gex_multi.py:215` 对 `_bd == 0` 的合约把 `_dte_yr` 设为 `1.0 / 262`，以压制平值 Gamma 临近到期的发散。即使现价实时更新，模型期限也不会随当天剩余分钟递减。不能据此断言某行权价必然钉住收盘价。

**逐行权价穿零插值 vs 组合重定价 Zero-Gamma（`3YI29/gex-key-levels` 源码审计）**：另一类常见桌面端开源 GEX 看板（如 MIT 许可的 `3YI29/gex-key-levels`，接非官方 `yfinance` 期权链本地算 Black–Scholes Gamma）在 `gex/model.py::scope` 沿用硬编码 `+1` Call / `-1` Put 符号与 `S^2 * 0.01 / 1e6` 口径，并在 `config.example.json` 默认截断 `max_expirations = 8`、`dividend_yield = 0.0`（忽略股息折现）且以 `365` 日历天计算年化期限。更隐蔽的算法差异在 **Gamma Flip** 定义：`gex/model.py::flip_nearby` 搜索排序后**相邻行权价净 GEX 柱状条从负变正**（$v_1 < 0 < v_2$）的位置并做线性插值 $K_1 - v_1(K_2 - K_1)/(v_2 - v_1)$，而不是把全部持仓在假想标的价 $S'$ 上重算 Black–Scholes Gamma 后求解全组合零点 $\sum_i \mathrm{GEX}_i(S') = 0$。数值反例：若 $K_1 = 95$ 柱为 `-$10M`、$K_2 = 100$ 柱为 `+$10M`、$K_3 = 105$ 柱为 `+$50M`，逐行权价插值会给出 `97.5`，但当标的移至 `97.5` 时，$K_2$ 与 $K_3$ 共同贡献的正 Gamma 仍令全组合净 Gamma 显著为正；该估算同样只适合作为结构参考，不可当作精确翻转触发线。

## 5. 失效方式与反面证据

1. **止损与反转双重打击**：宏观消息跳价、盘口拉宽时，多腿止损可能按接近满损的价格成交并承担滑点，随后又错过 V 形反转。用各腿可成交报价回放，不以触发价代替成交价。
2. **错用历史毛利**：将 2022 年前低流动性样本单列；未扣全腿价差或 ES 对冲滑点的毛收益，不能当作当前可交易净收益。
3. **替换标的却沿用结算假设**：用 SPY 代替 SPXW 时，若遗漏到期日下午风控强平窗口（常见 14:00–15:45 ET，因券商而异）与盘后断腿路径，应拒绝这份回测。
4. **混淆卖方与做市商**：即便某组固定入场、跨价差持有到期的净夏普为负，也不能据此否定低延迟做市的价差收入和库存管理。反过来，也不能给静态卖方假设零跨价差成本。

## 关联卡片

- [SPX 0DTE 微结构与做市商对冲流](spx-0dte-microstructure-and-dealer-hedging-flows.md)
- [铁鹰与日历价差](options-iron-condor-and-calendar.md)
- [跨式与宽跨式波动率交易](options-straddle-and-strangle.md)
- [波动率风险溢价](volatility-risk-premium.md)
- [期权行权、指派、Pin Risk 与结算](../../04-execution-microstructure/options-exercise-assignment-pin-risk-and-settlement.md)
- [假设证伪日志与可执行回归测试](../../07-postmortems-cases/case-falsification-log.md)
- [回测引擎真实度陷阱：为何离线盈利一上实盘就失效](../../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [0DTE 买方：限价执行、权利金预算置换与凸性叠加](0dte-buyer-execution-premium-budget-and-convexity.md)
