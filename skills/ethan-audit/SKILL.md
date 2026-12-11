---
name: ethan-audit
description: Ethan Audit (formerly overfit-guard) — run a 6-layer pure-stdlib backtest overfitting audit when the user has exported trial-pool period returns, paired trade cycles, parameter grids, friction stress, or cross-domain transfer tables. Trigger on "ethan-audit", "overfit-guard", "过拟合审计", "回测验真", or "检查过拟合" with exported backtest data (for conceptual questions without data files, use ask-ethan).
---

# Ethan Audit (Overfit Guard)

Run a 6-layer overfitting audit on quantitative backtests, hyperparameter sweeps, or sequential research trial pools. Uses Python 3.11+ standard library only (`csv`, `json`, `jsonl` native; optional lazy `pyarrow` for `.parquet`), validates config fail-closed, and reports each layer independently without a composite score.

**Minimum viable input**: You do **not** need all 5 tables to start. `[inputs.period_returns]` alone already runs L1/L2/L4; omit any uncollected `[inputs.*]` section cleanly and those layers report `unavailable` instead of faking zeros.

Consult [`references/formulas.md`](references/formulas.md) for mathematical conventions, kurtosis signs, variance floors, seam purging, and primary literature citations, and [`../../kb/03-backtesting-validation/overfitting-six-layer-audit.md`](../../kb/03-backtesting-validation/overfitting-six-layer-audit.md) for methodology context.

## Workflow

1. **Inventory inputs and research history.**
   - Locate available exported tables: period returns (full trial pool, not only finalists), paired trade cycles, 1D/2D parameter grid, friction stress table, and untouched cross-asset/cross-domain transfer table.
   - Ask or inspect for **cumulative prior trials** run on the same dataset (`trial_count_scenarios`) so DSR reflects sequential data snooping rather than only the last sweep.
   - *Done when*: every available dataset path, return unit (`log`/`simple`, `decimal`/`percent`), and cumulative trial count scenario is recorded.

2. **Author a strict TOML/JSON config.**
   - Copy `<skill-dir>/examples/overfit-guard.toml` (where `<skill-dir>` is the directory containing this `SKILL.md`) and populate `[project]`, available `[inputs.*]` sections, `[analysis]`, and `[thresholds]`.
   - Omit uncollected `[inputs.*]` sections cleanly; missing layers report `unavailable` instead of faking zeros.
   - Set `analysis.purge_bars` > 0 when auditing stateful multi-period strategies so CSCV/PBO purges IS/OOS block seams, and set `analysis.noise_deadband` above lot-rounding micro-ripples for paired Wilcoxon tests.
   - Relative input data paths inside `[inputs.*]` resolve against the config file's parent directory, whereas CLI output flags (`--json`, `--markdown`, `--embed`) resolve against the current working directory.
   - *Done when*: config parses with zero unknown keys (`<skill-dir>/scripts/overfit_guard.py` fails closed on typos or invalid ranges).

3. **Execute the CLI and capture both outputs.**
   ```bash
   python3 "<skill-dir>/scripts/overfit_guard.py" \
     --config path/to/overfit-guard.toml \
     --json out/overfit-audit.json \
     --markdown out/overfit-audit.md
   ```
   - Always address `"<skill-dir>/scripts/overfit_guard.py"` rather than assuming `scripts/overfit_guard.py` exists in the current working directory.
   - Optional: pass `--embed page.html [--embed-id overfit-guard-data]` to safely replace an existing `<script type="application/json" id="...">` block. Note: the built-in Markdown summary renders in Chinese; if the user speaks English, translate key findings concisely from the JSON output.
   - *Done when*: command exits 0 and JSON/Markdown files exist on disk.

4. **Interpret all 6 layers independently and deliver the verdict chain.**
   Inspect every layer without collapsing into a single grade:
   - **L1 (Compounding vs Additive Edge)**: Verify 1x additive edge moves in the same direction as compounded log-wealth, check compounding amplification ratio, and inspect deadband-filtered Wilcoxon & paired `t` p-values.
   - **L2 (Discovery/Holdout & Rolling Sub-Periods)**: Verify holdout beats baseline, Sharpe retention holds, and sub-period beat ratio is broad rather than concentrated.
   - **L3 (Outlier & Period Jackknife)**: Verify `exTop1`/`exTop3` stay positive and LOPO confirms no single period dominates total gain.
   - **L4 (Multiple Testing — DSR / PBO / SPA)**: Check both `dsr` (`V_emp`) and conservative `dsr_vfloor` (`max(V_emp, 1/(T-1))`) under single-study `N_eff` and cumulative `trial_count_scenarios`; check seam-purged CSCV `pbo`, `oos_loss_prob`, `degradation_slope`; check Hansen SPA `p_consistent` (`p_lower <= p_consistent <= p_upper`) and HLZ `t_hac`.
   - **L5 (Parameter Plateau & Cliff)**: Check local neighborhood `prr`, `npr`, `max_cliff_drop_pct`, and `on_grid_boundary` to separate flat plateaus from isolated optimizer spikes.
   - **L6 (Friction & Cross-Domain Lie Detector)**: Check 2x friction retention and break-even cost multiplier; check untouched cross-asset/cross-domain median Transfer Ratio (`TR`) and `lie_detector_alert`.
   - *Done when*: deliver (a) 6-layer status summary (including which layers were `unavailable`), (b) the single most critical risk layer traced to concrete numbers + limitations from `definition_metadata`, and (c) the concrete next step — if the candidate fails audit and needs root-cause loss analysis before changing rules, hand off to [`ethan-diagnose`](../ethan-diagnose/SKILL.md); for conceptual backtest pitfall lookups, consult [`ask-ethan`](../ask-ethan/SKILL.md).

## Input Schemas

| Config section | Expected columns | Formats |
| --- | --- | --- |
| `[inputs.period_returns]` | Wide: `period, baseline, trial_1, ...` (+ optional `block`, `group`); Long: `period, variant, return` | `.csv`, `.json`, `.jsonl`, `.parquet`* |
| `[inputs.trade_cycles]` | Paired `file`: `trade_id, baseline_ret, candidate_ret` (+ optional `*_equity_col`); or `baseline_file` + `candidate_file` | `.csv`, `.json`, `.jsonl`, `.parquet`* |
| `[inputs.param_grid]` | `param_cols = [...]`, `metric_col` (+ optional `baseline_metric`, `candidate_params`) | `.csv`, `.json`, `.jsonl`, `.parquet`* |
| `[inputs.friction_stress]` | `multiplier`, `metric` (+ optional `baseline_metric`, `extra_bps`, `label`) | `.csv`, `.json`, `.jsonl`, `.parquet`* |
| `[inputs.cross_domain_transfer]` | `domain`, `candidate_metric` (+ optional `baseline_metric`, `is_source`, `untouched`, `source_domain`) | `.csv`, `.json`, `.jsonl`, `.parquet`* |

`*` Parquet requires optional `pyarrow`; CSV/JSON/JSONL run on pure Python 3.11+ standard library.

## Scope Boundaries

- **Reports diagnostics, never a composite score**: every metric carries `definitions` + `definition_metadata` (literature URL, threshold provenance, limitations) so human reviewers weigh trade-offs explicitly.
- **Reads exported backtest tables, never runs strategy simulators**: lookahead bugs, fill-order assumptions, and funding/fee fidelity remain the upstream backtester's responsibility.
- **Full trial pool matters**: feeding only top-ranked survivors into L4 understates PBO and overstates DSR/SPA.
- **Suite handoffs**: trade-level loss forensics before modifying rules → [`ethan-diagnose`](../ethan-diagnose/SKILL.md); knowledge-base lookup → [`ask-ethan`](../ask-ethan/SKILL.md).
