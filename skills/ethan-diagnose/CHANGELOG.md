# Changelog

## 0.3.1 - 2026-12-12

- **`M2.edge_ratio` 全视野覆盖分子对齐**：修复短视野满覆盖而长视野存在右删失时 `brief.json` 显示 `partial (N/N)` 的反直觉问题；现在 `coverage.used` 采用跨所有配置视野的最小有效完成笔数（`min(computed_trades_by_horizon)`），并在 `estimate` 中暴露分视野 `computed_by_horizon` / `censored_by_horizon` 与 `PARTIAL_HORIZON_COVERAGE` 原因码。

## 0.3.0 - 2026-12-12

Evidence contract v2, pure-stdlib performance upgrades, statistical/causal calibration, and Agent-first CLI:

- **v2 Evidence Contract, Lineage & Externalized Metrics**:
  - Unified `schema_version = 2` envelope with orthogonal 3D atomic checks (`signal` / `coverage` / `evidence`) across `M0a`–`M7`, deterministic `run_id`, optional `[provenance]` section, and `ask-ethan`-compatible `handoff` (`ready` | `needs_data` | `needs_external_backtest` | `blocked`).
  - Externalized static formulas, literature citations, and limitations into `references/metrics.json`; default JSON omits embedded `definitions`/`definition_metadata` (opt-in via `--include-definitions`).
  - Refactored `reporting.py` to build a single language-agnostic fact view rendered identically to Chinese and English (fixes missing `domain` column in top-losers, dynamic M2 thresholds, dynamic M3 configured horizons, and M5 toxic pairs parity).
- **Pure-Stdlib Equivalent Performance Upgrades**:
  - Streaming columnar OHLCV ingestion directly into compact `array('q')` / `array('d')` storage, sharing one `BarIndex` and precomputed anchor ATR series across M1/M2/M3/M5/M7.
  - M6 Purged MDA caches per-fold standardized matrices and baseline logits, updating only the permuted column (`w_j * (z_perm - z_orig)`) and recording logistic convergence audit (`converged`, `iterations`, `active_features`).
- **Statistical & Causal Method Upgrades**:
  - **M6**: 3-tier feature evidence (`descriptive` / `exploratory` / `confirmatory`) with frozen discovery direction, embargo strictly after `max(test_exit_ns)`, overlap-cluster-robust AUC inference + time-block 95% CI, Holm-Bonferroni FWER adjustment (`p_raw` / `p_holm`), causal train-OOF walk-forward `q20` threshold, and auto-exclusion/warning for ledger outcome columns when `feature_cols` is omitted.
  - **M4**: Exact combinatorial Wald-Wolfowitz runs test (`method = "exact_combinatorial"`) for small/imbalanced samples (`n <= 60` or `min(n1, n0) <= 5`, fixing the 39-trade 1-loss normal-approx false alarm `p = 2/39 ≈ 0.0513`), multi-domain Holm correction, and conditional post-streak effects (`Delta_k`, median diff, ex-max-winner sensitivity, time-block 95% CI).
  - **M5**: Separates event-pair combined loss (`pair_loss_sum`) from deduplicated unique-trade loss (`unique_trade_loss_sum`) and `overlap_trade_count` on reversal chains `A -> B -> C`.
  - **M7**: Strictly prefix-invariant `expanding_asof` causal volatility buckets (default, alongside opt-in `retrospective_quantiles`), `report.period_basis = "entry" | "exit"`, unrounded ranking, and multi-domain per-domain period breakdown with explicit representative-domain disclosure.
  - **M0a / M0c**: Hygiene `missing_policy = "keep" | "exclude"` (default `"keep"`), forbidden built-in/outcome `metadata_cols` aliases, and additive `matched_net_return_gap` decomposition (`entry_price_gap`, `exit_price_gap`, `explicit_cost_gap`, `residual_gap`).
- **Agent-First CLI, 3-Tier Artifacts & Thin `SKILL.md`**:
  - Added `inspect` (locked `draft.json` with `unresolved` + input fingerprint), `run` (`--config`, `--draft`, or strict zero-TOML `--trades --schema closed-trades-v1`), `show` (drill-down without rerun), and `explain` (metric lookup from `references/metrics.json`), with structured JSON errors (`0/2/3/4` exit codes) and 100% legacy `--config` direct invocation compatibility.
  - Trimmed `SKILL.md` to ~40 lines, added `examples/minimal.toml`, `references/input-schema.md`, and paired live demo data so `examples/live-autopsy.toml` runs out of the box.

## 0.2.1 - 2026-12-09

- **M6 gross-return label integrity**: `meta_label_mode = "gross_above_deadband"` now strictly excludes trades missing `gross_ret` (reporting `excluded_missing_gross_ret`) instead of silently falling back to net return `t.ret`.
- **M2/M3 full-horizon coverage**: fixed-horizon queries (`compute_post_exit_horizons` and `run_edge_ratio`) now require full time coverage across `[t_start, t_end]` and separately count right-censored samples (`truncated_losers` / `censored_trades_by_horizon`) instead of treating 1-bar partial overlaps as complete horizons.
- **M6 Purged CV fold transparency**: outputs `purged_cv_folds_requested`, `purged_cv_folds_fitted`, and `purged_cv_folds_skipped` alongside `purged_cv_folds`.
- **Fail-closed version read & docs**: raises `RuntimeError` if `VERSION` is missing/empty (removed stale `"0.2.0"` fallback); clarified `<skill-dir>/scripts/trade_autopsy.py` and config-relative input path resolution in `SKILL.md`.

## 0.2.0 - 2026-12-09

Dual-use upgrade for **live-trading postmortems** and **backtest loss forensics** (100% backward compatible with v0.1.0 configs):

- **M0 Live Accounting & Reference Reconciliation (`scripts/modules_accounting.py`)**:
  - Deterministic `[hygiene].exclude_if` filtering (`eq`, `neq`, `in`, `not_in`, `exists`, `missing`) over built-in fields or `[inputs.trades.metadata_cols]`, keeping non-strategy trades (manual/bug/probe) out of M1–M7 while preserving full raw/included/excluded counts and PnL sums.
  - Trade economics breakdown separating `substantive_win`, `breakeven_micro_win`, `flat`, and `loss`; gross/fee/funding/net decomposition (zero backward fabrication when columns are absent); friction-flipped loss counts; equal-weight 1x vs notional-weighted sizing drag; and ex-top-1/top-2 winner concentration.
  - 1-to-1 minimum-cost `[inputs.reference_trades]` reconciliation (Perold 1988 Implementation Shortfall) separating `matched_live`, `live_only_unmatched` (or `live_only_diverged` when labeled), `matched_execution_gap`, and `missed_reference_only_opportunity` (kept strictly outside realized live PnL) with configurable ambiguity handling (`best_cost` | `fail`).
- **M7 Worst-Period & Causal Market-Regime Attribution (`scripts/modules_regime.py`)**:
  - Worst-N `month`/`week`/`quarter` ranking with anchor-bar market return, range, median bar range, and Kaufman Efficiency Ratio (`ER`).
  - Opt-in strictly causal `standard_v1` derived features (`atr_pct`, `dist_ma20_atr`, `boll_width_pct`, `kaufman_er`, `ret_24h`, `trend_alignment`) powering trend-alignment and volatility-quantile slices (and optional M6 input via `feed_meta = true`).
  - Configurable `[report]` controls (`period`, `top_periods_n`, `top_losers_n`, `include_regime_slices`) defaulting to `0`/`false` to keep reports compact.
- **Hard Statistical & Causality Fixes Across M1–M6**:
  - Fixed `bar_close` boundary off-by-one leak in `window_hi_lo` and unified causal `last_closed_bar_idx` across M2 and M7.
  - Fixed M3 candidate vs aligned stop-loss denominator mismatch, added `stop_price` fallback matching, and added multi-horizon (`1h/4h/12h`) direction-normalized post-exit trajectories across all losing trades (relative to both entry and exit price).
  - Fixed M4 multi-domain sequence splicing: independent domains now run per-domain Wald-Wolfowitz tests by default (`scope = "per_domain_only"`) unless `analysis.m4_pool_domains = true`.
  - Upgraded feature joins to `(domain, trade_id)` with orphan/mismatch audit counts; gated M6 with `unverified_causality` (when `feature_ts_col` is absent unless explicitly opted in), `insufficient_sample`, Hanley-McNeil 95% AUC confidence intervals, selectable `meta_label_mode`, and 20x faster Purged MDA via once-per-fold model reuse.

## 0.1.0 - 2026-12-02

First public release.

- Pure Python 3.11+ standard-library core (native `.csv`, `.json`, `.jsonl`; optional lazy `pyarrow.parquet` loader).
- Fail-closed TOML/JSON configuration validation rejecting unknown keys, invalid types, out-of-range parameters, and feature lookahead (`feature_ts > entry_ts`).
- Six independent quantitative loss-forensics diagnostic modules (M1–M6) with strict RFC 8259 JSON, Chinese/English Markdown reports, and safe HTML `--embed`.
