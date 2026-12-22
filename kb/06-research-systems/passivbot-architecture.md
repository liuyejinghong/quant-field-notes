---
id: sys-passivbot-architecture
title: "Passivbot 架构审计：Rust 核心 DCA 机器人、动态间距、unstuck 认亏与回测真实度边界"
domain: 06-research-systems
subdomain: execution-frameworks
kind: architecture
markets: [crypto-perp, crypto-spot]
tags: [passivbot, dca, martingale, grid-trading, rust, backtesting, crypto, execution-framework]
evidence: practitioner
sources:
  - "enarjord/passivbot Release v9.0.0 (2026-12-05), https://github.com/enarjord/passivbot/releases/tag/v9.0.0（2026-12-22 读 release 摘要核验）"
  - "enarjord/passivbot PR #2413 (merged 2026-12-03): Fix Hyperliquid position replay after flips and partial closes, https://github.com/enarjord/passivbot/pull/2413（2026-12-22 读 PR 核验）"
  - "enarjord/passivbot (Unlicense), passivbot-rust/src/{entries.rs, closes.rs, dynamic.rs, limit_fills.rs, backtest.rs}, configs/examples/default_trailing_martingale_long.json, src/config/bot_defaults.py 源码审计（gh api, 2026-12-10）"
updated: 2026-12-22
summary: "Passivbot 是 Rust 核心的多币种 DCA/马丁类机器人标杆：钱包敞口硬上限、次几何加仓、动态间距与 unstuck 认亏构成能活下来的风控骨架，但其 K 线穿价成交、同根先止盈后入场与净值下限强平三项假设使回测系统性偏乐观。"
---

# Passivbot 架构审计：Rust 核心 DCA 机器人、动态间距、unstuck 认亏与回测真实度边界

> **核心判断**：`enarjord/passivbot`（Unlicense，Rust 核心 + Python 胶水）是开源界最流行的 DCA / 马丁类机器人之一，它的价值不在“马丁格尔能赚”，而在于把马丁骨架**去毒化**的四道护栏——钱包敞口硬上限裁剪、次几何加仓倍数、随波动率与已用敞口放大的动态间距、显式 unstuck 亏损认输——做成了可优化的参数；它的危险在于回测器用“K 线穿价即足额成交 + 同根先止盈后入场 + 账户净值下限代替交易所强平”三项乐观假设，再用 ≥ 25 个自由参数在 6 个场景上寻优，直接拿回测曲线上线等于把引擎幻觉当成 Alpha。

| 维度 | 结论 |
|---|---|
| 仓库状态 | ★2206，Unlicense，2026-12-10 仍在推送（`gh api` 实测） |
| 语言分层 | Rust 核心（回测、优化、实盘循环）+ Python 胶水（CCXT / 交易所连接、配置生成） |
| 策略族 | `trailing_martingale` 等多空配置模板，默认配置 531 行 JSON |
| 适合 | 想理解“带护栏的 DCA 机器人如何工程化”的读者；作为被审计对象而非被推荐策略 |
| 不适合 | 直接用其回测结果做资金决策；高频 / 队列敏感策略 |

## 1. 分层与数据流

- **配置层**：Python 侧按 `bot_defaults.py` 与策略模板生成带优化边界的 JSON（`min` / `max` / `value` 三元组），Rust 侧只读配置运行。
- **回测 / 优化层**：`backtest.rs` 逐币种逐 K 线推进 `check_for_fills`，每根 K 线先处理止盈成交再处理入场成交，`check_and_apply_liquidation` 判定爆仓；优化器在多场景上同时寻优。
- **实盘层**：Rust 侧按同一套 `entries.rs` / `closes.rs` 计算每根 K 线的目标挂单，Python 侧（`bybit` / `binance` / `ccxt_bot` 连接器）负责下单与对账——回测与实盘共享同一份入场 / 止盈数学，减少实现漂移。

## 2. 核心算法（函数级）

### 2.1 入场量与钱包敞口裁剪（`entries.rs`）

- `calc_initial_entry_qty` = max(最小量, round(余额 × 钱包敞口上限 × `initial_qty_fraction` 折算量))。
- `calc_reentry_qty` = max(最小量, round(max(持仓量 × `reentry_qty_multiplier`, 余额折算下限)))——这是**次几何**加仓：默认 `reentry_qty_multiplier = 1.1436`（优化边界 `[0.1, 1.7]`），远低于马丁格尔的 2。
- `calc_cropped_reentry_qty`：新单成交后若钱包敞口 > 上限 × 1.01，按线性插值把本次入场量裁到刚好触顶——把“最大库存”从价格路径问题变成常数，是整个系统最重要的一道护栏。
- `calc_reentry_price_bid` = min(持仓均价 × (1 − 间距), 买一)，间距由 `calc_entry_threshold_fraction` 给出：再入场价永远挂在现价下方，不追单。

### 2.2 动态间距（`dynamic.rs`）

`checked_dynamic_distance` 给出再入场与止盈共用的间距形式：

$$\text{distance} = \text{base} + \max\left(0,\; r_{\text{we}} \cdot \text{slope}_{\text{we}} + \text{EMA}_{1h}(\text{对数振幅}) \cdot \text{slope}_{1h} + \text{EMA}_{1m}(\text{对数振幅}) \cdot \text{slope}_{1m}\right)$$

其中 $r_{\text{we}}$ 为已用钱包敞口比。含义：仓位越深、短期波动越大，下一层越远——与传统马丁格尔“越亏间距越密”相反，是对负面 gamma 的部分对冲。

### 2.3 止盈阶梯与 unstuck 认亏（`closes.rs`）

- `calc_close_threshold_fraction` 与间距同形式；`calc_grid_close_long` 止盈价 = max(卖一, 均价 × (1 + 阈值))。
- `calc_close_qty` 平量 = min(持仓, max(最小量, round_up(满额仓位 × `close_qty_fraction` + 超额余量)))；`calc_closes_long` 最多迭代 500 次生成阶梯止盈，同价合并、升序排列；敞口斜率为 0 时整仓平，否则分批。
- **unstuck 模块**：默认 `loss_allowance_fraction = 0.445%`，触发敞口比 0.4555——当仓位深到指定敞口比时，允许在均价下方以负阈值平掉一部分，把“扛单”换成小额、可控、预算化的认亏；`close.threshold_base` 优化边界 `[−0.03, 0.03]` 本身允许负阈值出场。

### 2.4 默认参数与优化边界（`bot_defaults.py` / 默认配置）

| 参数 | 默认值 | 含义 / 边界 |
|---|---|---|
| `initial_qty_fraction` | 0.00658 | 首单占钱包敞口上限的比例 |
| `reentry_qty_multiplier` | 1.1436 | 加仓倍数，边界 `[0.1, 1.7]` |
| `leverage` | 10 | 名义杠杆设置，不决定强平距离 |
| `total_wallet_exposure_limit_ratio` | 1.5 | 全部币种共享的钱包敞口硬上限 |
| `we_excess_allowance_fraction` | 0.39 | 钱包敞口超额许可比例 |
| `max_positions` | 10 | 同时持仓币种数 |
| `equity_floor_fraction` | 0.05 | 回测爆仓判定的净值下限（初始余额的 5%） |
| `limit_order_fill_buffer_fraction` | 0.0005 | 回测成交的穿价缓冲（5 bps） |
| 手续费 / 滑点 | maker 0.04% / taker 0.055% / 滑点 0.05% | 回测成本假设 |
| 场景 | base、3 个币种子集、`bear_2022`、`twel_stress`（总敞口 2.0）、`cost_stress_2x` | 优化器同时寻优的 6 个场景 |
| 评分 | 场景间 CAGR 均值与最小值最大化、Ulcer 最小化、持仓时间最小化 | 多目标评分函数 |

## 3. 回测器与优化器的真实度边界

| 回测假设 | 代码事实 | 与实盘的差距 | 修复方向 |
|---|---|---|---|
| 限价成交 | `limit_fills.rs::crosses_limit`：买单成交 ⇔ `low < 价 × (1 − buffer)`，卖单 ⇔ `high > 价 × (1 + buffer)`，buffer ∈ [0, 1) | K 线穿价即 100% 足额成交，无队列位置、无部分成交、无擦边不成交；5 bps 缓冲是唯一保守修正 | 用队列感知引擎（如 hftbacktest）复核成交率 |
| 同根顺序 | `backtest.rs::check_for_fills` 每根 K 线先处理止盈成交再处理入场成交 | 同一根 K 线内止盈与入场可同时成立，真实路径未知；先止盈后入场系统性地让“买了立刻卖”获利 | 用更细周期 K 线或逐笔数据重放 |
| 成交价 | `order_fill_execution`：限价单按限价 + maker 费；市价单按收盘价 ± `market_order_slippage_fraction` + taker 费 | 未建模盘口深度与冲击 | 大资金场景叠加冲击模型 |
| 强平 | `check_and_apply_liquidation` 仅当原始余额 ≤ 0 或净值 ≤ `equity_floor_fraction × 初始余额` | 账户净值下限代替交易所逐仓阶梯 MMR 强平；高杠杆下回测存活率偏乐观 | 接入阶梯 MMR 与清算费 |
| 优化自由度 | ≥ 25 个自由参数 vs 6 个场景 | 样本内寻优空间远大于验证场景数 | 按[六层反过拟合审计](../03-backtesting-validation/overfitting-six-layer-audit.md)做 CSCV/PBO 与参数高原 |

这些假设对 DCA 策略的危害是**方向一致**的：成交率偏高、同根顺序有利、强平偏松，三者都抬高 CAGR 与存活率、压低 Ulcer，所以回测与实盘的差距不是噪声而是系统性偏差，见[回测引擎真实度陷阱](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)。

## 4. 工程取舍：它解决了什么、没解决什么

| 解决了 | 没解决 |
|---|---|
| 把“最多买多少”从价格路径问题变成常数（钱包敞口上限 + 裁剪） | 单币种归零（LUNA 类）时的信用风险——敞口上限只管量不管标的 |
| 把倍投改成次几何加仓，降低单次爆仓概率 | 次几何加仓在深度回撤下仍是负偏，只是尾部更薄 |
| 用 unstuck 预算化认亏替代扛单 | 认亏阈值本身是优化参数，场景外可能失效 |
| 回测与实盘共享同一份入场 / 止盈数学，减少实现漂移 | 回测撮合与强平的三项乐观假设（见第 3 节） |
| 多场景评分与成本压力场景（`cost_stress_2x`）优于单场景回测 | 6 个场景对 ≥ 25 个参数仍不足，需要外层反过拟合 |

## 5. 与 Hummingbot / Freqtrade 的 DCA 实现对照

| 维度 | passivbot | Hummingbot `DCAExecutor` | Freqtrade `adjust_trade_position` |
|---|---|---|---|
| 层级几何 | 按均价比例 + 动态间距 | 等差或自定义价差列表 | 策略自定义 |
| 加仓倍数 | 次几何（默认 1.1436） | 等报价量 | 策略自定义 |
| 敞口上限 | 钱包敞口硬上限 + 线性裁剪 | 仅通过 `max_amount_quote` 限定总额 | 仅可用余额 + 交易所 min/max stake + 次数上限 |
| 止盈 | 阶梯，作用于均价 | 逐层独立 | 交易级均价 |
| 止损门控 | unstuck 预算化认亏 | MAKER 模式需全部层级成交后才生效 | 策略级 `stoploss`，无 DCA 专用门控 |
| 回测真实度 | K 线穿价 + 5 bps，同根先止盈后入场，净值下限强平 | V2 executor simulator（未读） | OHLCV 柱内高低价假设成交 |

三者的共同点是都没有把“全部层级成交后的逐仓强平价”作为一等公民：passivbot 用净值下限代替，Hummingbot 与 Freqtrade 把它留给用户。哪个都不会替你算。

## 6. 参数审计清单

- [ ] 回测结论先用队列感知引擎（hftbacktest）复核成交率，再谈参数；
- [ ] 把 `equity_floor_fraction` 替换为逐仓阶梯 MMR 强平价后重看存活率；
- [ ] 对 6 个场景做 CSCV/PBO，检查参数高原而非单点最优，见[六层反过拟合审计](../03-backtesting-validation/overfitting-six-layer-audit.md)；
- [ ] 在 `cost_stress_2x` 之上再跑一档更高成本，观察 CAGR 最小值是否转负；
- [ ] 多币种共享 1.5 倍敞口的崩盘日联合回撤单独压测，不外推单币回测。

## 失效方式与局限边界

1. **回测偏乐观是结构性的**：K 线穿价成交 + 同根先止盈后入场 + 净值下限强平，三项假设都朝同一方向抬高收益，优化器会主动寻找最能利用这些假设的参数组合（例如更密的间距、更高的倍数）。
2. **强平建模缺口**：在已读的 9 个文件（含 `utils.rs`、`pure_funcs.rs`、三个交易所连接器）中未见逐仓维持保证金率或强平价计算；默认 `leverage = 10` 下的回测存活率不可信，真实强平距离由“全部层级成交后的名义 / 余额”决定，约等于 $1/L_{\text{full}} - \text{MMR}$，见[期货与保证金仓位计算](../05-risk-portfolio/futures-and-margin-sizing.md)。
3. **多币种联合尾部**：`max_positions = 10` 且各币种共享 1.5 倍钱包敞口，崩盘日相关性趋向 1 时账户级回撤远大于任一单币回测。
4. **审计范围**：本卡基于 `entries.rs` / `closes.rs` / `dynamic.rs` / `limit_fills.rs` / `backtest.rs` 与默认配置的精读；`orchestrator.rs`、`risk.rs`、`hsl_*.rs`、`entry_cooldown.rs`、`coin_selection.rs` 与各策略 `spec.rs` 未精读，编排层与冷却 / 选币逻辑的事实不在本卡范围。
5. **不是策略推荐**：去毒化后的 DCA 仍然是没有方向性期望的均值回归结构，正期望只能来自区间内均值回归强于费用或多头 β，见[网格交易卡](../02-strategies/crypto/crypto-grid-trading.md)与[马丁格尔 / DCA / 反马丁仓位卡](../05-risk-portfolio/martingale-dca-anti-martingale-sizing.md)。

## 7. 2026-12 更新：v9.0.0 与 PR #2413

- **v9.0.0（2026-12-05）**：破坏性重构配置 schema、波动率距离缩放、实盘风险行为与回测/优化器输入输出；v8 亏损门控激活时才强制确认已实现亏损门控记忆变更（`--acknowledge-realized-loss-gate-memory-change`）；v8 的 fitness 与检查点绑定旧评估契约，需重跑优化器。
- **PR #2413（2026-12-03 合并）**：修复 Hyperliquid 翻转与部分平仓后的仓位回放——跨零成交先平旧方向再开剩余反方向，两腿保留稳定 ID；已实现 PnL 归平仓腿，执行费按规模分摊（开仓腿拿余数）；用原生精确数量与 PnL 隐含入场价区间核对部分平仓，原生与 CCXT PnL 矛盾时证明失效、保留现有基数；原生 `closedPnl` 为空时才回退使用 CCXT 报告的 `pnl`。

## 关联卡片

- [马丁格尔、定投 DCA 与反马丁加仓](../05-risk-portfolio/martingale-dca-anti-martingale-sizing.md)
- [网格交易与马丁格尔的数学本质](../02-strategies/crypto/crypto-grid-trading.md)
- [回测引擎真实度 6 大失真陷阱](../03-backtesting-validation/backtest-engine-realism-pitfalls.md)
- [Hummingbot 与 Freqtrade 框架对比](hummingbot-and-freqtrade-comparison.md)
- [HftBacktest 架构评析](hftbacktest-architecture.md)
- [开源量化生态项目横向评析](open-source-quant-projects-landscape.md)
- [期货与永续合约保证金仓位计算](../05-risk-portfolio/futures-and-margin-sizing.md)
