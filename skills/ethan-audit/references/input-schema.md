# Ethan Audit v0.3 输入表 Schema 与配置规范

本文件供自定义表头、编写持久 TOML/JSON 配置或确认 `inspect` 草稿时按需查阅。所有表格原生支持 `.csv`、`.json`、`.jsonl`（纯 Python 3.11+ 标准库）；`.parquet` 按需延迟导入可选依赖 `pyarrow`。

## 1. 五类输入表 Schema

| 配置段 | 必填列 / 参数 | 可选列 / 参数 | 强校验不变量 |
| :--- | :--- | :--- | :--- |
| `[inputs.period_returns]` | 宽表：`period`, `baseline`, 试验列（或 `trial_cols`）；长表：`period`, `variant`, `return`；必须显式声明 `return_type` (`log`/`simple`) 与 `return_unit` (`decimal`/`percent`) | `format` (`wide`/`long`), `period_col`, `baseline_col`, `trial_cols`, `block_col`, `group_col` | `period` 须严格递增且格式一致；无重复 `period` 或 `(period, variant)`；`block_col` 连续；多变体池必须显式指定 `[project].candidate` |
| `[inputs.trade_cycles]` | 单表 `file`: `baseline_ret`, `candidate_ret`；或双表 `baseline_file` + `candidate_file`: `trade_id`, `return`；显式 `return_unit` | `id_col`, `baseline_col`, `candidate_col`, `baseline_equity_col`, `candidate_equity_col`, `return_col`, `equity_return_col`, `period_col`, `pairing_policy` (`strict`/`intersection`/`opportunity_union_zero`) | 显式列名缺失一律 fail-closed；无重复 `trade_id`；`<= -100%` 权益归零标 `ruin_detected=true` 而不钳位 |
| `[inputs.param_grid]` | `file`, `param_cols = [...]`, `metric_col` | `baseline_metric`, `[inputs.param_grid.candidate_params]` | 无重复参数坐标；显式 `candidate_params` 必须精确命中网格点；按轴强制补齐缺失邻域 |
| `[inputs.friction_stress]` | `file`, `multiplier`, `metric` | `multiplier_col`, `metric_col`, `baseline_metric_col`, `extra_bps_col`, `label_col` | `multiplier > 0` 且无重复；缺 `~1x` 基线返回 `unavailable`；`2.0x` 精确点优先于 `1.9x` 近邻 |
| `[inputs.cross_domain_transfer]` | `file`, `domain`, `candidate_metric`；目标域须有显式 `untouched_col` 证明 OOS | `domain_col`, `candidate_col`, `baseline_col`, `is_source_col`, `source_domain`, `untouched_col` | 无重复 `domain`；未提供或留空的 `untouched` 视作未知并阻止 `clear`；源域非正触发告警 |

## 2. 可选 `[provenance]` 血缘配置段

```toml
[provenance]
run_id = "20261212-run01"
parent_run_id = "20261211-diag01"
strategy_version = "git-sha-or-tag"
trial_count = 120                  # 正整数：自动加入 L4 cumulative_provenance DSR 场景并参与判定
holdout_status = "untouched"       # "untouched" | "touched" | "unknown"（"touched" 强制降级 L2 为 descriptive）
time_basis = "period_label"
closed_trade_ledger = "trades.csv" # 供 handoff.json 交接给 ethan-diagnose
```

## 3. 零 TOML 直跑与草稿锁定协议

- **标准宽表直跑**：`--returns FILE --schema wide-returns-v1 --candidate C --baseline B --return-type log --return-unit decimal --periods-per-year 252 [--trials-prefix trial_]`（经济口径绝不静默猜填，缺项退出码 2）。
- **`inspect` → `--draft`**：`inspect` 生成含 `unresolved` 与 `input_fingerprint` 的草稿 JSON；未清空 `unresolved` 或输入文件改动后执行 `run --draft` 直接以退出码 `3` 拒跑。
- **退出码**：`0` 正常完成（含风险预警或部分不可用）；`2` 配置/输入/口径校验错误；`3` 严格前提未满足（未确认草稿或文件指纹漂移）；`4` 运行时/IO 异常。
