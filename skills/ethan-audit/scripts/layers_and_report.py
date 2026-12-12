"""Layers 4-6 evaluators and 6-layer audit orchestration.

Combines L1-L3 (`layers_core`) with L4 (Multiple-Testing DSR/PBO/SPA),
L5 (1D/2D Parameter Plateau & Cliff Detection), and L6 (Execution Friction
Perturbation & Untouched Cross-Domain Transferability). No composite score.
"""

from __future__ import annotations

import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

import definitions as defs_mod
import io_loaders as loaders
from layers_core import eval_layer1, eval_layer2, eval_layer3
from resampling import (
    cscv_pbo,
    hansen_spa_test,
    stationary_block_bootstrap_runs,
    stationary_bootstrap_paired_test,
)
from stats_math import (
    deflated_sharpe_ratio,
    effective_num_trials,
    probabilistic_sharpe_ratio,
    sample_moments,
)


def _median(vals: Sequence[float]) -> float:
    if not vals:
        return float("nan")
    s = sorted(vals)
    mid = len(s) // 2
    return s[mid] if len(s) % 2 == 1 else 0.5 * (s[mid - 1] + s[mid])


def eval_layer4(
    periods: loaders.PeriodReturnMatrix | None,
    candidate: str,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Layer 4: N_eff, PSR, DSR (V_emp & V_floor), CSCV/PBO, Bootstrap, Hansen SPA."""
    if periods is None or candidate not in periods.trials_log:
        return {"signal": "unavailable", "reason": "未提供 period_returns 数据"}

    ana = config["analysis"]
    th = config["thresholds"]
    ppy = float(ana["periods_per_year"])
    n_boot = int(ana["bootstrap_samples"])
    seed = int(ana["seed"])
    s_blocks = int(ana["cscv_blocks"])
    purge_bars = int(ana["purge_bars"])

    trial_names = list(periods.trials_log.keys())
    n_obs = len(periods.periods)
    mean_block_len = (
        float(ana["mean_block_len"])
        if ana.get("mean_block_len")
        else max(2.0, round(n_obs ** (1.0 / 3.0)))
    )

    r_cols = [periods.trials_log[name] for name in trial_names]
    d_cols = [[c - b for c, b in zip(col, periods.baseline_log)] for col in r_cols]
    cand_idx = trial_names.index(candidate)
    cand_r = r_cols[cand_idx]
    cand_d = d_cols[cand_idx]

    neff_abs = effective_num_trials(r_cols)
    neff_exc = effective_num_trials(d_cols)
    cand_m_abs = sample_moments(cand_r, periods_per_year=ppy)
    cand_m_exc = sample_moments(cand_d, periods_per_year=ppy)
    base_m = sample_moments(periods.baseline_log, periods_per_year=ppy)

    pool_sr_abs = [sample_moments(col)["sr"] for col in r_cols]
    pool_ir_exc = [sample_moments(col)["sr"] for col in d_cols]
    psr_abs = probabilistic_sharpe_ratio(cand_r, sr_benchmark=0.0)
    psr_exc = probabilistic_sharpe_ratio(cand_d, sr_benchmark=0.0)

    n_eff_primary_abs = max(1.0, float(neff_abs["n_eff_pr"]))
    n_eff_primary_exc = max(1.0, float(neff_exc["n_eff_pr"]))
    dsr_abs = deflated_sharpe_ratio(cand_r, pool_sr_abs, n_eff_primary_abs)
    dsr_exc = deflated_sharpe_ratio(cand_d, pool_ir_exc, n_eff_primary_exc)

    scenarios: dict[str, dict[str, Any]] = {
        "n_eff_pr": {"abs": dsr_abs, "excess": dsr_exc},
        "n_eff_entropy": {
            "abs": deflated_sharpe_ratio(cand_r, pool_sr_abs, max(1.0, float(neff_abs["n_eff_entropy"]))),
            "excess": deflated_sharpe_ratio(cand_d, pool_ir_exc, max(1.0, float(neff_exc["n_eff_entropy"]))),
        },
        "pool_raw_M": {
            "abs": deflated_sharpe_ratio(cand_r, pool_sr_abs, float(len(trial_names))),
            "excess": deflated_sharpe_ratio(cand_d, pool_ir_exc, float(len(trial_names))),
        },
    }
    for label, count in config["analysis"]["trial_count_scenarios"].items():
        scenarios[label] = {
            "abs": deflated_sharpe_ratio(cand_r, pool_sr_abs, float(count)),
            "excess": deflated_sharpe_ratio(cand_d, pool_ir_exc, float(count)),
        }

    cscv_exc: dict[str, Any] = {"status": "skipped", "reason": "need >= 2 trials and T >= S*2"}
    cscv_abs: dict[str, Any] = {"status": "skipped", "reason": "need >= 2 trials and T >= S*2"}
    if len(trial_names) >= 2 and n_obs >= s_blocks * 2:
        rem = n_obs % s_blocks
        blk_len = (n_obs - rem) // s_blocks
        d_blocks = [
            [col[rem + s * blk_len : rem + (s + 1) * blk_len] for col in d_cols]
            for s in range(s_blocks)
        ]
        r_blocks = [
            [col[rem + s * blk_len : rem + (s + 1) * blk_len] for col in r_cols]
            for s in range(s_blocks)
        ]
        cscv_exc = cscv_pbo(d_blocks, trial_names, metric=ana["cscv_metric"], purge_bars=purge_bars)
        cscv_abs = cscv_pbo(r_blocks, trial_names, metric=ana["cscv_metric"], purge_bars=purge_bars)

    boot_runs = stationary_block_bootstrap_runs(n_obs, mean_block_len, n_boot=n_boot, seed=seed)
    boot_paired = stationary_bootstrap_paired_test(
        cand_r, periods.baseline_log, mean_block_len=mean_block_len, periods_per_year=ppy, boot_runs=boot_runs
    )
    spa_exc = hansen_spa_test(d_cols, trial_names, mean_block_len=mean_block_len, boot_runs=boot_runs)
    spa_abs = hansen_spa_test(r_cols, trial_names, mean_block_len=mean_block_len, boot_runs=boot_runs)

    dsr_val = dsr_exc["dsr_vfloor"]
    pbo_val = cscv_exc.get("pbo")
    spa_p = spa_exc.get("p_consistent", 1.0)
    if (
        (math.isfinite(dsr_val) and dsr_val < th["dsr_warning"])
        or (pbo_val is not None and pbo_val > th["pbo_warning"])
        or spa_p > th["spa_warning"]
    ):
        signal = "warning"
    elif (
        (math.isfinite(dsr_val) and dsr_val < th["dsr_clear"])
        or (pbo_val is not None and pbo_val > th["pbo_clear"])
        or spa_p > th["spa_clear"]
        or boot_paired["t_hac"] < th["hlz_t_hurdle"]
    ):
        signal = "caution"
    else:
        signal = "clear"

    pbo_str = f"PBO={pbo_val * 100:.1f}%" if pbo_val is not None else "PBO=—"
    return {
        "signal": signal,
        "pool_size": len(trial_names),
        "T": n_obs,
        "periods_per_year": ppy,
        "baseline_moments": base_m,
        "candidate_moments_abs": cand_m_abs,
        "candidate_moments_excess": cand_m_exc,
        "n_eff_abs": neff_abs,
        "n_eff_excess": neff_exc,
        "psr_abs": psr_abs,
        "psr_excess": psr_exc,
        "dsr_abs_primary": dsr_abs,
        "dsr_excess_primary": dsr_exc,
        "dsr_scenarios": scenarios,
        "cscv_pbo": cscv_exc,
        "cscv_pbo_abs": cscv_abs,
        "stationary_bootstrap_paired": boot_paired,
        "hansen_spa_excess": spa_exc,
        "hansen_spa_abs": spa_abs,
        "summary": (
            f"DSR(exc,V_fl)={dsr_val:.3f}，{pbo_str}，"
            f"SPA p_c={spa_p:.4f}，t_HAC={boot_paired['t_hac']:.2f}"
        ),
    }


def eval_layer5(grid: loaders.ParamGridData | None, config: dict[str, Any]) -> dict[str, Any]:
    """Layer 5: 1D/2D parameter plateau retention (PRR/NPR) & cliff detection."""
    if grid is None:
        return {"signal": "unavailable", "reason": "未提供 param_grid 数据"}

    mcol = grid.metric_col
    pcols = grid.param_cols
    rows = grid.rows
    if grid.candidate_params is not None:
        exact_matches = [
            r for r in rows
            if all(abs(r[p] - grid.candidate_params[p]) <= 1e-9 for p in pcols)
        ]
        if not exact_matches:
            return {
                "signal": "unavailable",
                "reason": f"显式指定的 candidate_params 未命中网格实测点：{grid.candidate_params}",
                "requested_candidate_params": dict(grid.candidate_params),
                "grid_size": len(rows),
                "summary": f"显式候选参数未命中网格实测点（{grid.candidate_params}）",
            }
        cand_row = exact_matches[0]
    else:
        cand_row = max(rows, key=lambda r: r[mcol])

    axis_vals = {p: sorted({r[p] for r in rows}) for p in pcols}
    cand_idx = {p: axis_vals[p].index(cand_row[p]) for p in pcols}
    pct = float(config["analysis"]["plateau_neighborhood_pct"])

    rel_neighbors = [
        r for r in rows
        if r is not cand_row and all(
            (abs(r[p] - cand_row[p]) <= abs(cand_row[p]) * pct + 1e-12)
            if abs(cand_row[p]) > 1e-12
            else (abs(axis_vals[p].index(r[p]) - cand_idx[p]) <= 1)
            for p in pcols
        )
    ]
    method = "relative_radius"
    neighbors = rel_neighbors
    if not neighbors:
        method = "fallback_1step"
        neighbors = [
            r for r in rows
            if r is not cand_row and all(
                abs(axis_vals[p].index(r[p]) - cand_idx[p]) <= 1 for p in pcols
            )
        ]

    cand_m = cand_row[mcol]
    floor = grid.baseline_metric if grid.baseline_metric is not None else 0.0
    n_metrics = [r[mcol] for r in neighbors]
    prr = (_median(n_metrics) / cand_m) if (n_metrics and abs(cand_m) > 1e-12) else float("nan")
    npr = (sum(1 for v in n_metrics if v >= floor) / len(n_metrics)) if n_metrics else float("nan")
    worst_drop = ((cand_m - min(n_metrics)) / abs(cand_m)) if (n_metrics and abs(cand_m) > 1e-12) else float("nan")

    th = config["thresholds"]
    cliff = bool(
        (math.isfinite(prr) and prr < th["plateau_prr_min"])
        or (math.isfinite(worst_drop) and worst_drop > th["cliff_drop_max"])
    )
    on_boundary = any(
        len(axis_vals[p]) >= 3 and cand_idx[p] in (0, len(axis_vals[p]) - 1) for p in pcols
    )

    axis_profiles: dict[str, Any] = {}
    for p in pcols:
        sl = sorted(
            [r for r in rows if all(r[o] == cand_row[o] for o in pcols if o != p)],
            key=lambda r: r[p],
        )
        sl_m = [r[mcol] for r in sl]
        axis_profiles[p] = {
            "n_points": len(sl),
            "min_metric": min(sl_m),
            "median_metric": _median(sl_m),
            "max_metric": max(sl_m),
            "retention_median_over_cand": (_median(sl_m) / cand_m) if abs(cand_m) > 1e-12 else float("nan"),
        }

    signal = "warning" if cliff else ("caution" if (on_boundary or (math.isfinite(npr) and npr < 0.70)) else "clear")
    all_m = [r[mcol] for r in rows]
    return {
        "signal": signal,
        "grid_size": len(rows),
        "param_cols": pcols,
        "candidate_params": {p: cand_row[p] for p in pcols},
        "candidate_metric": cand_m,
        "baseline_floor": floor,
        "grid_median": _median(all_m),
        "grid_max": max(all_m),
        "neighborhood_method": method,
        "neighborhood_count": len(neighbors),
        "prr": prr,
        "npr": npr,
        "max_cliff_drop_pct": worst_drop,
        "cliff_detected": cliff,
        "on_grid_boundary": on_boundary,
        "axis_profiles": axis_profiles,
        "summary": f"PRR={prr:.2f}，NPR={npr * 100:.0f}%，最大跌幅={worst_drop * 100:.1f}%，悬崖={cliff}",
    }


def eval_layer6(
    friction: loaders.FrictionStressData | None,
    transfer: loaders.TransferData | None,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Layer 6: Execution friction stress & untouched cross-domain lie detector."""
    if friction is None and transfer is None:
        return {"signal": "unavailable", "reason": "未提供 friction_stress 或 cross_domain_transfer 数据"}

    th = config["thresholds"]
    fr_out: dict[str, Any] = {"status": "unavailable"}
    tr_out: dict[str, Any] = {"status": "unavailable"}
    warnings: list[str] = []
    cautions: list[str] = []
    parts: list[str] = []

    if friction is not None:
        rows = friction.rows
        base_candidates = [r for r in rows if abs(r["multiplier"] - 1.0) <= 0.05]
        if not base_candidates:
            fr_out = {
                "status": "unavailable",
                "reason": "缺少 1x 摩擦基线观测（未找到 multiplier ≈ 1.0 的行）",
                "observed_multipliers": [r["multiplier"] for r in rows],
                "rows": rows,
            }
        else:
            base_row = min(base_candidates, key=lambda r: abs(r["multiplier"] - 1.0))
            m1 = base_row["metric"]
            base_non_pos = m1 <= 0.0
            ret_map = {
                f"{r['multiplier']:g}x": (r["metric"] / m1 if not base_non_pos else float("nan"))
                for r in rows
            }
            r2x = next((r for r in rows if r is not base_row and abs(r["multiplier"] - 2.0) <= 0.15), None)
            ret_2x = (r2x["metric"] / m1) if (r2x is not None and not base_non_pos) else None
            be_mult = None
            be_bps = None
            for a, b in zip(rows, rows[1:]):
                if a["metric"] > 0.0 >= b["metric"] and (a["metric"] - b["metric"]) > 1e-12:
                    frac = a["metric"] / (a["metric"] - b["metric"])
                    be_mult = a["multiplier"] + frac * (b["multiplier"] - a["multiplier"])
                    if "extra_bps" in a and "extra_bps" in b:
                        be_bps = a["extra_bps"] + frac * (b["extra_bps"] - a["extra_bps"])
                    break
            fr_out = {
                "status": "ok",
                "base_1x_metric": m1,
                "base_1x_non_positive": base_non_pos,
                "retention_by_multiplier": ret_map,
                "retention_at_2x": ret_2x,
                "breakeven_multiplier": be_mult,
                "breakeven_extra_bps": be_bps,
                "rows": rows,
            }
            if base_non_pos:
                parts.append(f"1x摩擦基线指标非正({m1:.2f})，无法计算正向留存比")
                warnings.append("friction_base_non_positive")
            elif ret_2x is not None:
                parts.append(f"2x摩擦留存={ret_2x * 100:.1f}%")
                if ret_2x < th["friction_2x_retention_min"]:
                    warnings.append("2x_friction_collapse")
                elif ret_2x < 0.70:
                    cautions.append("2x_friction_soft")

    if transfer is not None:
        rows = transfer.rows
        src_rows = [r for r in rows if r["is_source"]]
        if not src_rows:
            tr_out = {
                "status": "unavailable",
                "reason": "未命中任何源域（请检查 source_domain 或 is_source_col）",
                "requested_source_domain": config["inputs"]["cross_domain_transfer"].get("source_domain"),
            }
        else:
            src_metric = math.fsum(r["candidate_metric"] for r in src_rows) / len(src_rows)
            any_src_non_pos = any(r["candidate_metric"] <= 0.0 for r in src_rows)
            untouched = [r for r in rows if (r["untouched"] is True) and not r["is_source"]]
            missing_untouched = [r["domain"] for r in rows if r["untouched"] is None and not r["is_source"]]
            if not untouched:
                tr_out = {
                    "status": "unavailable",
                    "reason": (
                        "无有效未触碰目标域"
                        + (f"（缺失 untouched 标记：{missing_untouched}）" if missing_untouched else "")
                    ),
                    "source_domains": [r["domain"] for r in src_rows],
                    "untouched_evidence_missing_domains": missing_untouched,
                }
            else:
                if src_metric <= 0.0:
                    trs: list[float] = []
                    med_tr = float("nan")
                    mean_tr = float("nan")
                else:
                    trs = [r["candidate_metric"] / src_metric for r in untouched]
                    med_tr = _median(trs) if trs else float("nan")
                    mean_tr = (math.fsum(trs) / len(trs)) if trs else float("nan")
                pos_rate = sum(1 for r in untouched if r["candidate_metric"] > 0.0) / max(len(untouched), 1)
                with_base = [r for r in untouched if "baseline_metric" in r]
                beat_base_rate = (
                    sum(1 for r in with_base if r["candidate_metric"] > r["baseline_metric"]) / len(with_base)
                    if with_base
                    else None
                )
                lie_alert = bool(
                    untouched
                    and (
                        (src_metric <= 0.0)
                        or (math.isfinite(med_tr) and med_tr < th["transfer_tr_min"])
                        or pos_rate < 0.50
                    )
                )
                tr_out = {
                    "status": "ok",
                    "source_domains": [r["domain"] for r in src_rows],
                    "source_metric": src_metric,
                    "source_metric_non_positive": src_metric <= 0.0,
                    "untouched_count": len(untouched),
                    "untouched_evidence_missing_domains": missing_untouched,
                    "median_transfer_ratio": med_tr,
                    "mean_transfer_ratio": mean_tr,
                    "untouched_positive_rate": pos_rate,
                    "untouched_beat_baseline_rate": beat_base_rate,
                    "lie_detector_alert": lie_alert,
                    "per_domain": [
                        {
                            **r,
                            "transfer_ratio": (
                                r["candidate_metric"] / src_metric
                                if src_metric > 0.0
                                else float("nan")
                            ),
                        }
                        for r in rows
                    ],
                }
                if src_metric <= 0.0:
                    parts.append(f"源域指标非正({src_metric:.2f})，无法解释为正向迁移")
                    warnings.append("cross_domain_source_non_positive")
                else:
                    parts.append(f"跨领域中位TR={med_tr:.2f}（测谎警报={lie_alert}）")
                    if any_src_non_pos:
                        cautions.append("cross_domain_partial_source_non_positive")
                    if lie_alert:
                        warnings.append("cross_domain_lie_detector")
                    elif math.isfinite(med_tr) and med_tr < 0.50:
                        cautions.append("cross_domain_weak")

    if fr_out.get("status") != "ok" and tr_out.get("status") != "ok":
        reasons = [x["reason"] for x in (fr_out, tr_out) if x.get("reason")]
        reason_str = "；".join(reasons) or "摩擦压力与跨领域迁移均不可用"
        return {
            "signal": "unavailable",
            "reason": reason_str,
            "friction_stress": fr_out,
            "cross_domain_transfer": tr_out,
            "summary": reason_str,
        }

    signal = "warning" if warnings else ("caution" if cautions else "clear")
    return {
        "signal": signal,
        "friction_stress": fr_out,
        "cross_domain_transfer": tr_out,
        "summary": "；".join(parts) if parts else "已记录 L6 数据",
    }


def run_audit(config: dict[str, Any], base_dir: Path) -> dict[str, Any]:
    """Load configured inputs and execute all 6 anti-overfitting layers."""
    inputs = config["inputs"]
    periods = (
        loaders.load_period_returns(inputs["period_returns"], base_dir)
        if "period_returns" in inputs
        else None
    )
    trades = (
        loaders.load_trade_cycles(inputs["trade_cycles"], base_dir)
        if "trade_cycles" in inputs
        else None
    )
    grid = (
        loaders.load_param_grid(inputs["param_grid"], base_dir)
        if "param_grid" in inputs
        else None
    )
    friction = (
        loaders.load_friction_stress(inputs["friction_stress"], base_dir)
        if "friction_stress" in inputs
        else None
    )
    transfer = (
        loaders.load_transfer_matrix(inputs["cross_domain_transfer"], base_dir)
        if "cross_domain_transfer" in inputs
        else None
    )

    candidate = config["project"].get("candidate")
    if not candidate and periods is not None:
        if len(periods.trials_log) > 1:
            raise loaders.LoaderError(
                f"Multiple trial variants ({len(periods.trials_log)}) in period_returns; "
                "[project].candidate must be explicitly specified instead of defaulting to the first column."
            )
        candidate = next(iter(periods.trials_log.keys()))
    candidate = candidate or "candidate"
    if periods is not None and candidate not in periods.trials_log:
        raise loaders.LoaderError(
            f"Configured candidate {candidate!r} not found in period_returns trials: "
            f"{list(periods.trials_log.keys())}"
        )

    baseline_label = periods.baseline_name if periods is not None else config["project"].get("baseline", "baseline")
    layers = {
        "layer1_compounding_edge": eval_layer1(trades, periods, candidate, config),
        "layer2_temporal_consistency": eval_layer2(periods, candidate, config),
        "layer3_outlier_jackknife": eval_layer3(trades, periods, candidate, config),
        "layer4_multiple_testing": eval_layer4(periods, candidate, config),
        "layer5_parameter_plateau": eval_layer5(grid, config),
        "layer6_friction_and_transfer": eval_layer6(friction, transfer, config),
    }

    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "meta": {
            "project": config["project"]["name"],
            "candidate": candidate,
            "baseline": baseline_label,
            "composite_score": None,
            "scoring_policy": "No composite score; inspect all 6 diagnostic layers independently.",
            "period_return_normalization": (
                {
                    "return_type": periods.return_type,
                    "return_unit": periods.return_unit,
                    "raw_quantiles": periods.raw_return_quantiles,
                    "log_quantiles": periods.log_return_quantiles,
                }
                if periods is not None
                else None
            ),
        },
        "config": config,
        "definitions": defs_mod.build_definitions(config),
        "definition_metadata": defs_mod.build_definition_metadata(config),
        "layers": layers,
    }


render_markdown = defs_mod.render_markdown
embed_json = defs_mod.embed_json
EmbedError = defs_mod.EmbedError
