# Changelog

## 0.2.0 - 2026-12-09

Statistical integrity and fail-closed hardening:

- **L2 explicit `split_period`**: no longer clamps an out-of-range explicit split date to `n - 2`; returns `unavailable` with requested date and side counts when either side has `< 2` observations.
- **L4 CSCV seam purging**: returns `status = "unavailable"` instead of silently skipping `purge_bars > 0` when any block has `<= 2 * purge_bars + 4` bars; records `requested_purge_bars_per_side`, `applied_purge_bars_per_side`, and `min_block_len`.
- **L4 DSR scenarios**: fail-closed rejects `analysis.trial_count_scenarios` keys colliding with built-in names (`n_eff_pr`, `n_eff_entropy`, `pool_raw_M`).
- **L5 parameter grid**: requires an exact match for explicitly configured `candidate_params` instead of silently substituting the nearest Euclidean grid point.
- **L6 friction stress & cross-domain transfer**: requires an actual `~1x` baseline row before computing 2x retention; removes silent `rows[0]` source fallback so source and untouched target domains stay strictly verified and disjoint; stops defaulting missing/blank explicit `untouched_col` values to `True`.
- **L1/L3 ruin handling & duplicate identity guards**: stops clamping `<= -100%` equity wipeouts to `-0.999999` (marks log-wealth/exTopK unavailable with `ruin_detected = true`); rejects duplicate `period`, `(period, variant)`, `trade_id`, and `domain` rows across wide/long/paired/split loaders.
- Clarified `<skill-dir>/scripts/overfit_guard.py`, path-resolution conventions, Antigravity installation, and companion `trade-autopsy` link in `SKILL.md` and `README.md`.

## 0.1.0 - 2026-11-30

First public release.

- Pure Python 3.11+ standard-library core (CSV/JSON/JSONL native; optional lazy `pyarrow.parquet` loader).
- Fail-closed TOML/JSON configuration validation rejecting unknown keys, invalid types, and out-of-range parameters.
- Six independent overfitting diagnostic layers (no composite score):
  - L1: Compounding vs 1x additive edge, amplification ratio, noise-deadband paired Wilcoxon signed-rank and Student-t tests.
  - L2: Discovery/Holdout era split, holdout Sharpe retention, and rolling sub-period beat ratio.
  - L3: Outlier `exTopK` (`k=1,3,5`) and Leave-One-Period-Out (`LOPO`) jackknife with single-period max share.
  - L4: Pure-Python Jacobi symmetric eigenvalues for `N_eff` (Spectral PR, Spectral Entropy, Avg-Corr), Lo (2002) autocorrelation-adjusted Sharpe, non-annualized Bailey & Lopez de Prado PSR/DSR (`V_emp` and `max(V_emp, 1/(T-1))`, absolute and excess-IR), seam-purged `S`-block CSCV/PBO, Politis-Romano stationary block bootstrap, Hansen (2005) SPA (`p_lower <= p_consistent <= p_upper`) + White (2000) RC.
  - L5: 1D/2D parameter plateau retention (`PRR`), neighbor pass rate (`NPR`), cliff detection, and per-axis sensitivity.
  - L6: Execution friction stress retention & break-even interpolation, plus untouched cross-domain/cross-asset zero-retune transferability lie detector.
- Outputs RFC 8259 JSON (with `definitions` and literature-cited `definition_metadata`), a 1-page Chinese Markdown summary, and safe `--embed` HTML JSON replacement.
