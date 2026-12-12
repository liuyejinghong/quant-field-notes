---
name: ethan-diagnose
description: Run pure-stdlib trade loss forensics when the user has a closed-trade ledger (backtest or live CSV/JSON/JSONL/Parquet) to diagnose losing months, execution shortfall, friction bleed, or stop/entry failures before changing strategy rules (for conceptual questions without ledgers, use ask-ethan). Trigger on "ethan-diagnose", "亏损诊断", "亏损归因", "实盘复盘", "实盘复盘找死因", or legacy alias "trade-autopsy".
---

# Ethan Diagnose — 回测与实盘交易亏损诊断引擎

> **AI 时代的一人量化公共基础设施：一手溯源、挤干水分、先看清失效边界，永久开源。**
> **改策略之前，先分清亏的是“脏单/摩擦/执行漂移”，还是“不可避免的风格税”。** 用纯 Python 3.11+ 标准库同时支持**回测账本**与**实盘账本**亏损归因——**各模块独立输出、不合成总分、因果与配置严格 fail-closed**。

**最小可用输入**：只要提供 `[inputs.trades]` 一张闭环成交表即可直接跑 M0（卫生/经济学）、M4、M5 与 M7（若表内预计算了 `mae_col`/`mfe_col` 亦可解锁 M1）；可选叠加 `reference_trades`、`ohlcv_fine`/`ohlcv_anchor` 与带时间戳的 `features` 解锁 M0c 对账、M1/M2/M3 价格路径与 M6 元标签线索，未提供或零覆盖的模块一律诚实标为 `unavailable`。

精确公式、`bar_open` vs `bar_close` 零前瞻边界、对账守恒律与文献出处见 [`references/formulas.md`](references/formulas.md)；配套方法论卡片见 [`../../kb/03-backtesting-validation/trade-loss-forensics.md`](../../kb/03-backtesting-validation/trade-loss-forensics.md)。

---

## 选择模式

- **回测亏损体检**：从 [`examples/trade-autopsy.toml`](examples/trade-autopsy.toml) 起步，提供 `trades` 及可选 `ohlcv_fine`、`ohlcv_anchor`、`features`。
- **实盘亏损月复盘**：从 [`examples/live-autopsy.toml`](examples/live-autopsy.toml) 起步，补充经济学/元数据列（`pnl_amount_col`, `fee_col`, `funding_col`, `notional_col`, `metadata_cols`）、`[hygiene].exclude_if`（带完整剔除损益留痕）、可选 `[inputs.reference_trades]` + `[reconciliation]`（分离匹配执行落差、未匹配实盘单与漏单机会成本）、`[analysis.derived_features]`（严格因果 `standard_v1` 市场状态切片）与 `[report]`。

---

## 执行流程

### 1. 核对环境与数据口径（先验口径再写配置）
- 确认 Python 3.11+ 可用（`python3 -c 'import tomllib'`，macOS 自带 3.9 需改用 Homebrew / venv Python）。
- 逐项核对：收益单位（`decimal` vs `percent`）、手续费与资金费正负号约定（`cost_positive` vs `signed`）、K 线时间戳口径（`bar_open` vs `bar_close`），以及实盘部分成交是否已聚合为闭环交易周期。
- 严禁伪造缺失的毛利/费用/名义本金列；缺列直接省略，让依赖子报告标为 `unavailable`。
- **完成标准**：路径、列映射、符号约定与 K 线时间戳口径全部核实。

### 2. 编写 Fail-Closed TOML/JSON 配置
- `[hygiene].exclude_if` 只能按事前客观元数据排除人工操作、已知 Bug 或极小探针单——**严禁事后剔除正常亏损策略单**。
- `[inputs.features]` 必须提供 `feature_ts_col` 以强制执行 `feature_ts <= entry_ts` 因果门禁；缺该列时 M6 默认拒跑（`unverified_causality`），除非对静态开仓前表显式声明 `allow_unverified_causality = true`。
- 路径规则：`[inputs.*]` 内相对路径以**配置文件所在目录**为基准；CLI 输出参数以当前工作目录为基准。
- **完成标准**：配置零未知键、零类型错误。

### 3. 运行诊断 CLI
```bash
python3 "<skill-dir>/scripts/trade_autopsy.py" \
  --config path/to/config.toml \
  --json out/autopsy.json \
  --markdown out/autopsy.md \
  --lang zh
```
- `<skill-dir>` 为本 `SKILL.md` 所在目录；在任意策略仓调用时始终指向 `"<skill-dir>/scripts/trade_autopsy.py"`。
- `--lang zh` / `--lang en` 按用户语言自动匹配；可选 `--embed page.html [--embed-id trade-autopsy-data]` 更新已有 HTML 的 JSON `<script>` 块。
- **完成标准**：退出码为 `0`，产出严格 RFC 8259 JSON（禁止 `NaN`/`Infinity`）与 Markdown 报告。

### 4. 分模块独立解读并归类下一步行动
禁止合成单一评分，按模块核查：
- **M0（卫生 / 经济学 / 对账）**：对照原始 vs 剔除损益、表面胜率 vs **实质胜率**（剥离保本微盈）、摩擦反杀笔数、1x 等权 vs 名义加权仓位拖累，以及 `matched_execution_gap` vs `live_only_unmatched`（严禁把 `missed_reference_only_opportunity` 加进实盘已实现盈亏）。
- **M1–M3（价格路径）**：区分低 MFE 桶 `instant_adverse`（启发式分桶 `mfe < instant_adverse_mfe_pct`——务必结合入场机制与数据覆盖核查，不可自动断定为不可避免噪声）、`post_tp_friction` 与 `wick_sweep_stop`；结合出场/反手角色判读 M2 `E-Ratio`；权衡 M3 收回率及离场后 `1h/4h/12h` 反弹与真破位等收盘多亏的净期望。
- **M4–M5（序列结构）**：分域独立看 Wald-Wolfowitz 游程（多域默认不拼接）与严格因果入场/离场事件流条件连亏后收益观测（仅作描述性参考，须经状态机回测验证冷静期，不做布尔否决）；排查 M5 毒性反手双杀规则对（缺 `exit_reason_col` 时为 `unavailable`）。
- **M6（元标签研究线索）**：严格当作**研究线索生成器**而非最终改规则判决；尊重 `unverified_causality`、`insufficient_sample` 与 95% Hanley-McNeil 置信区间；`near_noise` 也不等价于证明无非线性优势。
- **M7（最差周期与市场状态）**：结合最差月/周/季与盘面涨跌、振幅、Kaufman ER、顺逆势及波动率分桶；单月线索必须跨多年、跨品种复验后再动参数。
- **完成标准**：报告数据覆盖与 `unavailable` 模块，并将每条实证发现归入四类之一——(a) 运维/版本/摩擦修复，(b) 不可避免的风格税，(c) 需绕开的陷阱，或 (d) 进入状态机回测并交由 [`ethan-audit`](../ethan-audit/SKILL.md) 验真的**可证伪假设**。

---

## 配置段速查

| 配置段 | 用途与关键项 |
| :--- | :--- |
| `[inputs.trades]`（必填） | 闭环成交记录（`trade_id, entry_ts, exit_ts, side, entry_price, return` + 可选 `rule, exit_reason, tp_reached, stop_price, exit_price, mae, mfe, domain, gross_return_col, fee_col, funding_col, pnl_amount_col, gross_amount_col, notional_col, leverage_col, fee_unit/sign, funding_unit/sign, metadata_cols`） |
| `[inputs.reference_trades]` | 可选参考回测账本（同 schema），用于一对一对账 |
| `[inputs.ohlcv_fine]` / `[inputs.ohlcv_anchor]` | 可选细粒度与决策周期 K 线（`ts_convention = "bar_open" \| "bar_close"`） |
| `[inputs.features]` | 可选开仓前特征（`(domain, trade_id)` 关联、`feature_ts_col` 因果门禁、`allow_unverified_causality`） |
| `[hygiene]` | 可选确定性 `exclude_if` 过滤（`eq, neq, in, not_in, exists, missing`），保留完整剔除损益账 |
| `[reconciliation]` | 可选匹配容差（`entry_window_seconds`, `exit_window_seconds`, `price_tolerance_pct`, `ambiguous_match = "best_cost" \| "fail"`） |
| `[analysis]` / `[analysis.derived_features]` | 阈值、`breakeven_win_cap_pct`、`post_exit_horizons_hours`、`m4_pool_domains`、M6 样本/标签门禁与严格因果 `standard_v1` 衍生特征 |
| `[report]` | `period = "month" \| "week" \| "quarter"`, `top_periods_n`, `top_losers_n`, `include_regime_slices` |

---

## 能力边界与套件交接

- **只做诊断，不改策略代码**：不运行状态机回测器（修改策略与重跑回测属于外部步骤），也绝不替代过拟合验真。
- **零静默造数**：缺失列、零覆盖、未验时间戳或小样本 M6 一律显式输出 `unavailable` / `unverified_causality` / `insufficient_sample`。
- **双向交接载荷**（遵循 [`ask-ethan`](../ask-ethan/SKILL.md) 最小 JSON 交接契约）：
  - **将 (d) 类可证伪假设经外部回测改写后验真** → 转交 [`ethan-audit`](../ethan-audit/SKILL.md)，携带 `{run_id, strategy_version, dataset_hash, candidate, baseline, return_unit, time_basis, trial_count, holdout_status, 可证伪假设清单, 导出试验池/参数网格路径}`；
  - **查阅微结构/止损/执行经验卡** → 咨询 [`ask-ethan`](../ask-ethan/SKILL.md)。
