# Input Schema & Configuration Reference (`ethan-diagnose` v0.3)

All tabular inputs support `.csv`, `.json`, `.jsonl`/`.ndjson`, and optional `.parquet` (lazy `pyarrow`). Relative file paths in TOML/JSON configs resolve relative to the config file directory.

## 1. Standard Closed-Trade Ledger (`closed-trades-v1`)

Required columns (customizable via `[inputs.trades]`):

| Config Key | Standard Header | Semantics |
| :--- | :--- | :--- |
| `id_col` | `trade_id` | Unique per domain; duplicate `(domain, trade_id)` fails closed |
| `entry_ts_col` | `entry_ts` | ISO-8601 (preferred aware UTC) or Unix epoch (`s`/`ms`/`us`/`ns`) |
| `exit_ts_col` | `exit_ts` | Must satisfy `exit_ts >= entry_ts` in exact integer nanoseconds |
| `side_col` | `side` | `long`/`buy`/`+1`/`1` or `short`/`sell`/`-1` |
| `entry_price_col` | `entry_price` | Strictly positive float |
| `return_col` | `return` | Net trade return; MUST declare `return_unit` (`decimal` \| `percent`) & `return_basis` (`net` \| `notional_net` \| `margin_net` \| `unknown`) |

Optional columns (omit if absent — never fabricated):
- **Structure & path**: `domain_col` (`domain`), `rule_col` (`rule`), `exit_reason_col` (`exit_reason`), `tp_reached_col` (`tp_reached`), `stop_price_col` (`stop_price`), `exit_price_col` (`exit_price`), `mae_col` (`mae`), `mfe_col` (`mfe`).
- **Live economics (M0b)**: `gross_return_col`, `fee_col`, `fee_unit` (`amount` \| `decimal` \| `percent`), `fee_sign` (`cost_positive` \| `signed`), `funding_col`, `funding_unit`, `funding_sign`, `pnl_amount_col`, `gross_amount_col`, `notional_col`, `leverage_col`, `currency_col`, `pnl_currency`.
- **Hygiene metadata (M0a)**: `[inputs.trades.metadata_cols]` maps custom logical names to CSV/JSON columns. Built-in fields (`trade_id`, `domain`, `rule`, `exit_reason`, `side`) and return/outcome columns are forbidden as aliases/targets. `[hygiene].missing_policy` defaults to `"keep"` (also configurable per rule as `"keep"` \| `"exclude"`).

## 2. Optional Companion Inputs

- `[inputs.reference_trades]`: Reference backtest ledger (same schema as `trades`) unlocking M0c Perold reconciliation.
- `[inputs.ohlcv_fine]` / `[inputs.ohlcv_anchor]`: `ts, open, high, low, close` + optional `domain`. Must declare `ts_convention = "bar_open" | "bar_close"` and `bar_seconds`. Strictly enforces `0 < low <= min(open, close) <= max(open, close) <= high`.
- `[inputs.features]`: Pre-entry features joined on `(domain, trade_id)`. Requires `feature_ts_col` (`feature_ts <= entry_ts` enforced to nanosecond precision) unless `allow_unverified_causality = true` is explicitly set (caps M6 evidence at `exploratory`).

## 3. Optional `[provenance]`, `[analysis.derived_features]`, and `[report]`

- `[provenance]`: `run_id`, `parent_run_id`, `strategy_version`, `dataset_hash`, `candidate`, `baseline`, `trial_count`, `holdout_status` (`untouched` \| `touched` \| `unknown`).
- `[analysis.derived_features]`: `enabled`, `feature_set = "standard_v1"`, `asof = "closed_at_or_before" | "strictly_before"`, `feed_meta`, `volatility_bucket_mode = "expanding_asof" | "retrospective_quantiles"` (default `"expanding_asof"`).
- `[report]`: `period = "month" | "week" | "quarter"`, `period_basis = "entry" | "exit"`, `top_periods_n`, `top_losers_n`, `include_regime_slices`.

## 4. CLI Quick Reference

```bash
# 1. Inspect unknown ledger without guessing economic/time semantics
python3 scripts/trade_autopsy.py inspect --trades trades.csv --draft out/draft.json

# 2. Zero-TOML strict run (standard closed-trades-v1 headers)
python3 scripts/trade_autopsy.py run --trades trades.csv --schema closed-trades-v1 \
  --return-unit decimal --return-basis net --timestamp-format iso8601-aware --out out/run1 --brief

# 3. Config or confirmed-draft run + 3-tier bundle
python3 scripts/trade_autopsy.py run --config examples/minimal.toml --out out/run1 --brief

# 4. Drill down or inspect metric definitions without rerunning
python3 scripts/trade_autopsy.py show out/run1 --check M6 --feature noise_feature
python3 scripts/trade_autopsy.py explain M6.meta_labeling
```
