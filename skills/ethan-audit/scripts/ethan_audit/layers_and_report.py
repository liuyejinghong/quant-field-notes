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

from . import definitions as defs_mod
from . import io_loaders as loaders
from .layers_core import eval_layer1, eval_layer2, eval_layer3
from .resampling import (
    cscv_pbo,
    hansen_spa_test,
    stationary_block_bootstrap_runs,
    stationary_bootstrap_paired_test,
)
from .stats_math import (
    ZERO_STD_TOL,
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


def _is_finite_num(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val))


def eval_layer4(
    periods: loaders.PeriodReturnMatrix | None,
    candidate: str,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Layer 4: N_eff, PSR, DSR (V_emp & V_floor), CSCV/PBO, Bootstrap, Hansen SPA."""
    if periods is None or candidate not in periods.trials_log:
        return {"signal": "unavailable", "coverage": "unavailable", "reason": "未提供 period_returns 数据"}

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
        if ana.get("mean_block_len") is not None
        else max(2.0, float(math.ceil(max(n_obs, 1) ** (1.0 / 3.0))))
    )

    r_cols = [periods.trials_log[name] for name in trial_names]
    d_cols = [[c - b for c, b in zip(col, periods.baseline_log, strict=True)] for col in r_cols]
    cand_idx = trial_names.index(candidate)
    cand_r = r_cols[cand_idx]
    cand_d = d_cols[cand_idx]

    neff_abs = effective_num_trials(r_cols)
    neff_exc = effective_num_trials(d_cols)
    cand_m_abs = sample_moments(cand_r, periods_per_year=ppy)
    cand_m_exc = sample_moments(cand_d, periods_per_year=ppy)
    base_m = sample_moments(periods.baseline_log, periods_per_year=ppy)

    active_abs_names = [trial_names[i] for i in neff_abs["active_indices"]]
    degen_abs_names = [trial_names[i] for i in neff_abs["degenerate_indices"]]
    active_exc_names = [trial_names[i] for i in neff_exc["active_indices"]]
    degen_exc_names = [trial_names[i] for i in neff_exc["degenerate_indices"]]

    # Consistent active trial set for DSR cross-sectional variance (P0-04)
    pool_sr_abs = [sample_moments(r_cols[i])["sr"] for i in neff_abs["active_indices"]]
    pool_ir_exc = [sample_moments(d_cols[i])["sr"] for i in neff_exc["active_indices"]]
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

    if len(trial_names) < 2:
        cscv_exc: dict[str, Any] = {
            "status": "not_applicable",
            "reason_code": "single_candidate_pool",
            "reason": "单一候选池（M < 2），CSCV/PBO 不适用",
        }
        cscv_abs: dict[str, Any] = {
            "status": "not_applicable",
            "reason_code": "single_candidate_pool",
            "reason": "单一候选池（M < 2），CSCV/PBO 不适用",
        }
    elif n_obs < s_blocks * 2:
        cscv_exc = {
            "status": "unavailable",
            "reason_code": "insufficient_periods_for_cscv",
            "reason": f"周期数不足以划分 {s_blocks} 块 CSCV（T={n_obs} < 2*S={s_blocks * 2}）",
        }
        cscv_abs = dict(cscv_exc)
    else:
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

    if n_obs >= 4:
        boot_runs = stationary_block_bootstrap_runs(n_obs, mean_block_len, n_boot=n_boot, seed=seed)
        boot_paired = stationary_bootstrap_paired_test(
            cand_r, periods.baseline_log, mean_block_len=mean_block_len, periods_per_year=ppy, boot_runs=boot_runs
        )
        spa_exc = hansen_spa_test(d_cols, trial_names, mean_block_len=mean_block_len, boot_runs=boot_runs)
        spa_abs = hansen_spa_test(r_cols, trial_names, mean_block_len=mean_block_len, boot_runs=boot_runs)
    else:
        boot_paired = {
            "status": "unavailable",
            "reason": f"周期数不足（T={n_obs} < 4）",
            "T": n_obs,
            "mean_block_len": mean_block_len,
            "n_boot": 0,
            "t_hac": float("nan"),
            "p_excess_onesided": float("nan"),
        }
        spa_exc = {"status": "unavailable", "T": n_obs, "M": len(trial_names), "error": "insufficient_data"}
        spa_abs = {"status": "unavailable", "T": n_obs, "M": len(trial_names), "error": "insufficient_data"}

    # P0-03: Track evidence completeness across all 4 core L4 checks; never emit clear when incomplete.
    missing_checks: list[str] = []
    reason_codes: list[str] = []

    dsr_val = dsr_exc.get("dsr_vfloor")
    dsr_ok = _is_finite_num(dsr_val)
    if not dsr_ok:
        missing_checks.append("dsr_excess_vfloor")
        reason_codes.append("zero_variance_candidate" if dsr_exc.get("degenerate") else "dsr_non_finite")

    pbo_val = cscv_exc.get("pbo") if cscv_exc.get("status") == "ok" else None
    pbo_ok = _is_finite_num(pbo_val)
    if not pbo_ok:
        missing_checks.append("cscv_pbo")
        reason_codes.append(str(cscv_exc.get("reason_code") or "cscv_unavailable"))

    spa_p = spa_exc.get("p_consistent") if spa_exc.get("status") == "ok" else None
    spa_ok = _is_finite_num(spa_p)
    if not spa_ok:
        missing_checks.append("hansen_spa")
        if spa_exc.get("status") == "degenerate_zero_variance":
            reason_codes.append("spa_all_zero_variance")
        else:
            reason_codes.append("spa_unavailable")

    t_hac = boot_paired.get("t_hac")
    t_hac_ok = _is_finite_num(t_hac) and boot_paired.get("status") == "ok"
    if not t_hac_ok:
        missing_checks.append("hlz_t_hac")
        if boot_paired.get("status") == "degenerate_zero_variance":
            reason_codes.append("zero_variance_excess")
        else:
            reason_codes.append("t_hac_unavailable")

    if len(missing_checks) == 4:
        coverage = "unavailable"
        signal = "unavailable"
    else:
        coverage = "partial" if missing_checks else "full"
        if (
            (dsr_ok and float(dsr_val) < th["dsr_warning"])
            or (pbo_ok and float(pbo_val) > th["pbo_warning"])
            or (spa_ok and float(spa_p) > th["spa_warning"])
        ):
            signal = "warning"
        elif (
            bool(missing_checks)
            or (dsr_ok and float(dsr_val) < th["dsr_clear"])
            or (pbo_ok and float(pbo_val) > th["pbo_clear"])
            or (spa_ok and float(spa_p) > th["spa_clear"])
            or (t_hac_ok and float(t_hac) < th["hlz_t_hurdle"])
        ):
            signal = "caution"
        else:
            signal = "clear"

    dsr_str = f"DSR(exc,V_fl)={float(dsr_val):.3f}" if dsr_ok else "DSR(exc,V_fl)=—"
    pbo_str = f"PBO={float(pbo_val) * 100:.1f}%" if pbo_ok else "PBO=—"
    spa_str = f"SPA p_c={float(spa_p):.4f}" if spa_ok else "SPA p_c=—"
    thac_str = f"t_HAC={float(t_hac):.2f}" if t_hac_ok else "t_HAC=—"
    cov_suffix = f"（缺检：{','.join(missing_checks)}）" if missing_checks else ""

    return {
        "signal": signal,
        "coverage": coverage,
        "missing_checks": missing_checks,
        "reason_codes": reason_codes,
        "pool_size": len(trial_names),
        "active_trials_abs": active_abs_names,
        "degenerate_trials_abs": degen_abs_names,
        "active_trials_excess": active_exc_names,
        "degenerate_trials_excess": degen_exc_names,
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
        "summary": f"{dsr_str}，{pbo_str}，{spa_str}，{thac_str}{cov_suffix}",
    }


def eval_layer5(grid: loaders.ParamGridData | None, config: dict[str, Any]) -> dict[str, Any]:
    """Layer 5: 1D/2D parameter plateau retention (PRR/NPR) & cliff detection."""
    if grid is None:
        return {"signal": "unavailable", "coverage": "unavailable", "reason": "未提供 param_grid 数据"}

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
                "coverage": "unavailable",
                "reason": f"显式指定的 candidate_params 未命中网格实测点：{grid.candidate_params}",
                "reason_codes": ["candidate_params_not_found"],
                "requested_candidate_params": dict(grid.candidate_params),
                "grid_size": len(rows),
                "summary": f"显式候选参数未命中网格实测点（{grid.candidate_params}）",
            }
        cand_row = exact_matches[0]
    else:
        cand_row = max(rows, key=lambda r: r[mcol])

    axis_vals = {p: sorted({r[p] for r in rows}) for p in pcols}
    axis_idx_map = {p: {v: i for i, v in enumerate(axis_vals[p])} for p in pcols}
    cand_idx = {p: axis_idx_map[p][cand_row[p]] for p in pcols}
    pct = float(config["analysis"]["plateau_neighborhood_pct"])

    rel_neighbors = [
        r for r in rows
        if r is not cand_row and all(
            (abs(r[p] - cand_row[p]) <= abs(cand_row[p]) * pct + 1e-12)
            if abs(cand_row[p]) > 1e-12
            else (abs(axis_idx_map[p][r[p]] - cand_idx[p]) <= 1)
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
                abs(axis_idx_map[p][r[p]] - cand_idx[p]) <= 1 for p in pcols
            )
        ]

    cand_m = cand_row[mcol]
    floor = grid.baseline_metric if grid.baseline_metric is not None else 0.0
    all_m = [r[mcol] for r in rows]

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
            "retention_median_over_cand": (_median(sl_m) / cand_m) if cand_m > ZERO_STD_TOL else float("nan"),
        }

    # P0-11: Single-point grid or empty neighborhood must NEVER emit clear.
    if len(rows) < 2 or not neighbors:
        reason_codes = ["no_grid_neighbors"]
        if len(rows) < 2:
            reason_codes.insert(0, "single_point_grid")
        return {
            "signal": "unavailable",
            "coverage": "unavailable",
            "missing_checks": ["prr", "npr", "max_cliff_drop_pct"],
            "reason_codes": reason_codes,
            "reason": "参数网格无可用邻域点（单点网格或无邻域），无法评估高原稳定性与悬崖风险",
            "grid_size": len(rows),
            "param_cols": pcols,
            "candidate_params": {p: cand_row[p] for p in pcols},
            "candidate_metric": cand_m,
            "baseline_floor": floor,
            "grid_median": _median(all_m),
            "grid_max": max(all_m),
            "neighborhood_method": method,
            "neighborhood_count": 0,
            "prr": float("nan"),
            "npr": float("nan"),
            "max_cliff_drop_pct": float("nan"),
            "cliff_detected": None,
            "on_grid_boundary": None,
            "axis_profiles": axis_profiles,
            "summary": f"参数网格无邻域点（grid_size={len(rows)}），无法评估高原稳定性",
        }

    n_metrics = [r[mcol] for r in neighbors]
    npr = sum(1 for v in n_metrics if v >= floor) / len(n_metrics)
    neighbor_median_diff = _median(n_metrics) - cand_m
    worst_neighbor_diff = min(n_metrics) - cand_m
    on_boundary = any(
        len(axis_vals[p]) >= 3 and cand_idx[p] in (0, len(axis_vals[p]) - 1) for p in pcols
    )

    # P0-11: Zero or negative candidate metric has meaningless PRR / relative cliff denominator.
    if cand_m <= ZERO_STD_TOL:
        missing_checks = ["prr", "max_cliff_drop_pct"]
        reason_codes = ["non_positive_candidate_metric"]
        if on_boundary:
            reason_codes.append("on_grid_boundary")
        signal = "warning" if (cand_m < floor or npr < 0.50) else "caution"
        return {
            "signal": signal,
            "coverage": "partial",
            "missing_checks": missing_checks,
            "reason_codes": reason_codes,
            "grid_size": len(rows),
            "param_cols": pcols,
            "candidate_params": {p: cand_row[p] for p in pcols},
            "candidate_metric": cand_m,
            "baseline_floor": floor,
            "grid_median": _median(all_m),
            "grid_max": max(all_m),
            "neighborhood_method": method,
            "neighborhood_count": len(neighbors),
            "prr": float("nan"),
            "npr": npr,
            "max_cliff_drop_pct": float("nan"),
            "neighbor_median_diff": neighbor_median_diff,
            "worst_neighbor_diff": worst_neighbor_diff,
            "cliff_detected": None,
            "on_grid_boundary": on_boundary,
            "axis_profiles": axis_profiles,
            "summary": (
                f"候选指标非正({cand_m:.4f})，PRR/跌幅不可定义；"
                f"NPR={npr * 100:.0f}%，邻域中位差={neighbor_median_diff:+.4f}"
            ),
        }

    prr = _median(n_metrics) / cand_m
    worst_drop = (cand_m - min(n_metrics)) / abs(cand_m)

    th = config["thresholds"]
    cliff = bool(prr < th["plateau_prr_min"] or worst_drop > th["cliff_drop_max"])
    reason_codes_ok: list[str] = []
    if prr < th["plateau_prr_min"]:
        reason_codes_ok.append("prr_below_min")
    if worst_drop > th["cliff_drop_max"]:
        reason_codes_ok.append("cliff_drop_exceeded")
    if on_boundary:
        reason_codes_ok.append("on_grid_boundary")
    if npr < 0.70:
        reason_codes_ok.append("npr_below_70pct")

    signal = "warning" if cliff else ("caution" if (on_boundary or npr < 0.70) else "clear")
    return {
        "signal": signal,
        "coverage": "full",
        "missing_checks": [],
        "reason_codes": reason_codes_ok,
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
        "neighbor_median_diff": neighbor_median_diff,
        "worst_neighbor_diff": worst_neighbor_diff,
        "cliff_detected": cliff,
        "on_grid_boundary": on_boundary,
        "axis_profiles": axis_profiles,
        "summary": f"PRR={prr:.2f}，NPR={npr * 100:.0f}%，最大跌幅={worst_drop * 100:.1f}%，悬崖={cliff}",
    }


def _match_multiplier_row(
    rows: Sequence[dict[str, Any]],
    target: float,
    *,
    tol: float,
    exclude: dict[str, Any] | None = None,
) -> tuple[dict[str, Any] | None, bool]:
    """Match target multiplier: exact hit (<=1e-9) strictly precedes closest within tol."""
    pool = [r for r in rows if r is not exclude]
    exact = [r for r in pool if abs(r["multiplier"] - target) <= 1e-9]
    if exact:
        return exact[0], True
    approx = [r for r in pool if abs(r["multiplier"] - target) <= tol]
    if approx:
        best = min(approx, key=lambda r: (abs(r["multiplier"] - target), -r["multiplier"]))
        return best, False
    return None, False


def eval_layer6(
    friction: loaders.FrictionStressData | None,
    transfer: loaders.TransferData | None,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Layer 6: Execution friction stress & untouched cross-domain lie detector."""
    if friction is None and transfer is None:
        return {
            "signal": "unavailable",
            "coverage": "unavailable",
            "reason": "未提供 friction_stress 或 cross_domain_transfer 数据",
        }

    th = config["thresholds"]
    fr_out: dict[str, Any] = {"status": "unavailable"}
    tr_out: dict[str, Any] = {"status": "unavailable"}
    warnings: list[str] = []
    cautions: list[str] = []
    missing_checks: list[str] = []
    reason_codes: list[str] = []
    parts: list[str] = []

    if friction is not None:
        rows = friction.rows
        base_row, base_exact = _match_multiplier_row(rows, 1.0, tol=0.05)
        if base_row is None:
            fr_out = {
                "status": "unavailable",
                "reason_code": "missing_1x_baseline",
                "reason": "缺少 1x 摩擦基线观测（未找到 multiplier ≈ 1.0 的行）",
                "observed_multipliers": [r["multiplier"] for r in rows],
                "rows": rows,
            }
            missing_checks.append("friction_stress")
            reason_codes.append("missing_1x_baseline")
        else:
            m1 = base_row["metric"]
            base_non_pos = m1 <= 0.0
            ret_map = {
                f"{r['multiplier']:g}x": (r["metric"] / m1 if not base_non_pos else float("nan"))
                for r in rows
            }
            # P0-12: Exact 2.0x strictly takes precedence over near points like 1.9x
            r2x, r2x_exact = _match_multiplier_row(rows, 2.0, tol=0.15, exclude=base_row)
            ret_2x = (r2x["metric"] / m1) if (r2x is not None and not base_non_pos) else None
            stress_rows = [r for r in rows if r["multiplier"] > base_row["multiplier"] + 1e-9]

            be_mult = None
            be_bps = None
            for a, b in zip(rows, rows[1:]):
                if a["metric"] > 0.0 >= b["metric"] and (a["metric"] - b["metric"]) > 1e-12:
                    frac = a["metric"] / (a["metric"] - b["metric"])
                    be_mult = a["multiplier"] + frac * (b["multiplier"] - a["multiplier"])
                    if "extra_bps" in a and "extra_bps" in b:
                        be_bps = a["extra_bps"] + frac * (b["extra_bps"] - a["extra_bps"])
                    break

            if not stress_rows:
                # P0-13: Only 1x baseline with zero high-friction observations -> insufficient_stress
                fr_status = "insufficient_stress"
                fr_reason: str | None = "仅有 1x 摩擦基线，缺少任何高于 1x 的压力观测"
            elif ret_2x is None and not base_non_pos:
                fr_status = "partial"
                fr_reason = "缺少 2x 附近摩擦压力观测，无法计算 2x 留存比"
            else:
                fr_status = "ok"
                fr_reason = None

            fr_out = {
                "status": fr_status,
                "reason": fr_reason,
                "base_1x_metric": m1,
                "base_1x_matched_multiplier": base_row["multiplier"],
                "base_1x_exact": base_exact,
                "base_1x_non_positive": base_non_pos,
                "higher_stress_count": len(stress_rows),
                "matched_2x_multiplier": r2x["multiplier"] if r2x is not None else None,
                "matched_2x_exact": r2x_exact if r2x is not None else False,
                "retention_by_multiplier": ret_map,
                "retention_at_2x": ret_2x,
                "breakeven_multiplier": be_mult,
                "breakeven_extra_bps": be_bps,
                "rows": rows,
            }
            if base_non_pos:
                parts.append(f"1x摩擦基线指标非正({m1:.2f})，无法计算正向留存比")
                warnings.append("friction_base_non_positive")
                reason_codes.append("friction_base_non_positive")
            if fr_status == "insufficient_stress":
                parts.append("仅有 1x 基线，缺少高压摩擦压力点")
                cautions.append("insufficient_friction_stress")
                missing_checks.append("friction_stress_2x")
                reason_codes.append("insufficient_stress")
            elif fr_status == "partial":
                parts.append("缺少 2x 摩擦压力点")
                cautions.append("missing_2x_friction_observation")
                missing_checks.append("friction_2x_retention")
                reason_codes.append("missing_2x_stress")
            elif ret_2x is not None:
                parts.append(f"2x摩擦留存={ret_2x * 100:.1f}%")
                if ret_2x < th["friction_2x_retention_min"]:
                    warnings.append("2x_friction_collapse")
                    reason_codes.append("2x_friction_collapse")
                elif ret_2x < 0.70:
                    cautions.append("2x_friction_soft")
                    reason_codes.append("2x_friction_soft")

    if transfer is not None:
        rows = transfer.rows
        src_rows = [r for r in rows if r["is_source"]]
        target_rows = [r for r in rows if not r["is_source"]]
        if not src_rows:
            tr_out = {
                "status": "unavailable",
                "reason_code": "missing_source_domain",
                "reason": "未命中任何源域（请检查 source_domain 或 is_source_col）",
                "requested_source_domain": config["inputs"]["cross_domain_transfer"].get("source_domain"),
            }
            missing_checks.append("cross_domain_transfer")
            reason_codes.append("missing_source_domain")
        else:
            src_metric = math.fsum(r["candidate_metric"] for r in src_rows) / len(src_rows)
            any_src_non_pos = any(r["candidate_metric"] <= 0.0 for r in src_rows)
            untouched = [r for r in target_rows if r["untouched"] is True]
            touched = [r for r in target_rows if r["untouched"] is False]
            missing_untouched = [r["domain"] for r in target_rows if r["untouched"] is None]
            if not untouched:
                tr_out = {
                    "status": "unavailable",
                    "reason_code": "no_untouched_target_domains",
                    "reason": (
                        "无有效未触碰目标域"
                        + (f"（缺失 untouched 标记：{missing_untouched}）" if missing_untouched else "")
                    ),
                    "source_domains": [r["domain"] for r in src_rows],
                    "target_domain_count": len(target_rows),
                    "untouched_count": 0,
                    "touched_count": len(touched),
                    "unknown_untouched_count": len(missing_untouched),
                    "untouched_evidence_missing_domains": missing_untouched,
                }
                missing_checks.append("cross_domain_transfer")
                reason_codes.append("no_untouched_target_domains")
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
                evidence_complete = len(missing_untouched) == 0
                tr_status = "ok" if evidence_complete else "partial"
                tr_out = {
                    "status": tr_status,
                    "evidence_complete": evidence_complete,
                    "source_domains": [r["domain"] for r in src_rows],
                    "source_metric": src_metric,
                    "source_metric_non_positive": src_metric <= 0.0,
                    "target_domain_count": len(target_rows),
                    "untouched_count": len(untouched),
                    "touched_count": len(touched),
                    "unknown_untouched_count": len(missing_untouched),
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
                    reason_codes.append("cross_domain_source_non_positive")
                else:
                    parts.append(f"跨领域中位TR={med_tr:.2f}（测谎警报={lie_alert}）")
                    if any_src_non_pos:
                        cautions.append("cross_domain_partial_source_non_positive")
                    if lie_alert:
                        warnings.append("cross_domain_lie_detector")
                        reason_codes.append("cross_domain_lie_detector")
                    elif math.isfinite(med_tr) and med_tr < 0.50:
                        cautions.append("cross_domain_weak")
                        reason_codes.append("cross_domain_weak")
                if not evidence_complete:
                    # P0-14: Partial missing untouched evidence blocks clear
                    parts.append(f"缺失 {len(missing_untouched)} 个目标域未触碰证明")
                    cautions.append("cross_domain_partial_untouched_evidence")
                    missing_checks.append("transfer_untouched_evidence")
                    reason_codes.append("missing_untouched_domains")

    fr_active = fr_out.get("status") in ("ok", "partial", "insufficient_stress")
    tr_active = tr_out.get("status") in ("ok", "partial")
    if not fr_active and not tr_active:
        reasons = [x["reason"] for x in (fr_out, tr_out) if x.get("reason")]
        reason_str = "；".join(reasons) or "摩擦压力与跨领域迁移均不可用"
        return {
            "signal": "unavailable",
            "coverage": "unavailable",
            "missing_checks": missing_checks,
            "reason_codes": reason_codes,
            "warnings": warnings,
            "cautions": cautions,
            "reason": reason_str,
            "friction_stress": fr_out,
            "cross_domain_transfer": tr_out,
            "summary": reason_str,
        }

    coverage = "partial" if missing_checks else "full"
    if warnings:
        signal = "warning"
    elif cautions or missing_checks:
        signal = "caution"
    else:
        signal = "clear"

    return {
        "signal": signal,
        "coverage": coverage,
        "missing_checks": missing_checks,
        "reason_codes": reason_codes,
        "warnings": warnings,
        "cautions": cautions,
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
            "tool": "ethan-audit",
            "project": config["project"]["name"],
            "candidate": candidate,
            "baseline": baseline_label,
            "composite_score": None,
            "scoring_policy": "No composite score; inspect all 6 diagnostic layers independently.",
            "period_return_normalization": (
                {
                    "return_type": periods.return_type,
                    "return_unit": periods.return_unit,
                    "excess_definition": "log_relative_wealth",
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
prepare_embed_html = defs_mod.prepare_embed_html
embed_json = defs_mod.embed_json
EmbedError = defs_mod.EmbedError
