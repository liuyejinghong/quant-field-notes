"""Layers 4-6 evaluators and 6-layer v2 audit orchestration.

Combines L1-L3 (`layers_core`) with L4 (Multiple-Testing DSR / Sharpe HAC /
CSCV-PBO / Hansen SPA / Joint maxT), L5 (Per-Axis Mandatory Coverage Parameter
Plateau & Cliff Detection), and L6 (Friction Stress & Cross-Domain Transfer).
"""

from __future__ import annotations

import math
from array import array
from pathlib import Path
from typing import Any, Sequence

from . import io_loaders as loaders
from . import report as report_mod
from .contract import sha256_file
from .paired_risk import paired_risk
from .layers_core import eval_layer1, eval_layer2, eval_layer3
from .resampling import (
    cscv_pbo,
    hansen_spa_test,
    stream_joint_bootstrap,
)
from .stats_math import (
    ZERO_STD_TOL,
    deflated_sharpe_ratio,
    effective_num_trials,
    probabilistic_sharpe_ratio,
    sample_moments,
    sharpe_hac_inference,
)
from .v2_bundle import assemble_audit_bundle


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
    *,
    profile: str | None = None,
    trial_ledger: dict | None = None,
) -> dict[str, Any]:
    """Layer 4: N_eff, PSR/DSR (with cumulative trials), Sharpe HAC, CSCV/PBO, SPA & joint maxT."""
    if periods is None or candidate not in periods.trials_log:
        return {"signal": "unavailable", "coverage": "unavailable", "reason": "未提供 period_returns 数据"}

    ana = config["analysis"]
    th = config["thresholds"]
    prov_cfg = config.get("provenance") or {}
    eff_profile = profile or str(ana.get("profile") or "core")
    standalone = periods.standalone
    is_extended = eff_profile == "extended" and not standalone

    ppy = float(ana["periods_per_year"])
    n_boot = int(ana["bootstrap_samples"])
    seed = int(ana["seed"])
    s_blocks = int(ana["cscv_blocks"])
    purge_bars = int(ana["purge_bars"])
    max_cscv_splits = int(ana.get("max_cscv_splits", 20000))
    strict_cscv_budget = bool(ana.get("strict_cscv_budget", False))

    trial_names = list(periods.trials_log.keys())
    n_obs = len(periods.periods)
    mean_block_len = (
        float(ana["mean_block_len"])
        if ana.get("mean_block_len") is not None
        else max(2.0, float(math.ceil(max(n_obs, 1) ** (1.0 / 3.0))))
    )

    r_cols = [periods.trials_log[name] for name in trial_names]
    d_cols = r_cols if standalone else [array("d", (c - b for c, b in zip(col, periods.baseline_log, strict=True))) for col in r_cols]
    name_to_idx = {name: i for i, name in enumerate(trial_names)}
    cand_idx = name_to_idx[candidate]
    cand_r = r_cols[cand_idx]
    cand_d = d_cols[cand_idx]

    neff_exc = effective_num_trials(d_cols, compute_spectral=eff_profile == "extended")
    neff_abs = effective_num_trials(r_cols, compute_spectral=is_extended) if is_extended else None
    cand_m_abs = sample_moments(cand_r, periods_per_year=ppy)
    cand_m_exc = sample_moments(cand_d, periods_per_year=ppy)
    base_m = None if standalone else sample_moments(periods.baseline_log, periods_per_year=ppy)

    active_exc_names = [trial_names[i] for i in neff_exc["active_indices"]]
    degen_exc_names = [trial_names[i] for i in neff_exc["degenerate_indices"]]
    active_abs_names = [trial_names[i] for i in neff_abs["active_indices"]] if neff_abs else []
    degen_abs_names = [trial_names[i] for i in neff_abs["degenerate_indices"]] if neff_abs else []

    pool_ir_exc = [sample_moments(d_cols[i])["sr"] for i in neff_exc["active_indices"]]
    pool_sr_abs = (
        [sample_moments(r_cols[i])["sr"] for i in neff_abs["active_indices"]]
        if neff_abs is not None
        else []
    )
    psr_exc = probabilistic_sharpe_ratio(cand_d, sr_benchmark=0.0)
    psr_abs = probabilistic_sharpe_ratio(cand_r, sr_benchmark=0.0) if is_extended else None
    sr_hac_exc = sharpe_hac_inference(cand_d, mean_block_len, sr_benchmark=0.0)
    sr_hac_abs = sharpe_hac_inference(cand_r, mean_block_len, sr_benchmark=0.0) if is_extended else None

    def _build_dsr_entry(n_exc: float, n_abs: float | None = None) -> dict[str, Any]:
        entry: dict[str, Any] = {"excess": deflated_sharpe_ratio(cand_d, pool_ir_exc, n_exc)}
        if is_extended:
            entry["abs"] = deflated_sharpe_ratio(cand_r, pool_sr_abs, n_abs if n_abs is not None else n_exc)
        return entry

    n_eff_pr_exc = max(1.0, float(neff_exc["n_eff_pr"]))
    n_eff_pr_abs = max(1.0, float(neff_abs["n_eff_pr"])) if neff_abs is not None else n_eff_pr_exc

    scenarios: dict[str, dict[str, Any]] = {
        "pool_raw_M": _build_dsr_entry(float(len(trial_names))),
        "n_eff_pr": _build_dsr_entry(n_eff_pr_exc, n_eff_pr_abs),
    }
    if is_extended and neff_exc.get("n_eff_entropy") is not None:
        ent_exc = max(1.0, float(neff_exc["n_eff_entropy"]))
        ent_abs = max(1.0, float(neff_abs["n_eff_entropy"])) if (neff_abs and neff_abs.get("n_eff_entropy")) else ent_exc
        scenarios["n_eff_entropy"] = _build_dsr_entry(ent_exc, ent_abs)

    declared_trial_count: int | None = prov_cfg.get("trial_count")
    pool_floor = (trial_ledger["pool_unique"] if trial_ledger else len(trial_names))
    prov_trial_lt_pool = False
    cumulative_keys: list[str] = []
    if isinstance(declared_trial_count, int) and declared_trial_count >= 1:
        if declared_trial_count < pool_floor:
            prov_trial_lt_pool = True
        eff_cum_n = float(max(declared_trial_count, pool_floor))
        scenarios["cumulative_provenance"] = _build_dsr_entry(eff_cum_n)
        cumulative_keys.append("cumulative_provenance")

    for label, count in ana["trial_count_scenarios"].items():
        scenarios[label] = _build_dsr_entry(float(count))
        cumulative_keys.append(label)

    if "cumulative_provenance" in scenarios:
        primary_dsr_key = "cumulative_provenance"
        historical_coverage = "declared"
        claim_scope = "cumulative_declared"
    elif ana["trial_count_scenarios"]:
        primary_dsr_key = "pool_raw_M"
        historical_coverage = "scenario_only"
        claim_scope = "observed_pool_plus_scenarios"
    else:
        primary_dsr_key = "pool_raw_M"
        historical_coverage = "unknown"
        claim_scope = "observed_pool_only"

    dsr_primary_exc = scenarios[primary_dsr_key]["excess"]

    if len(trial_names) < 2:
        cscv_exc: dict[str, Any] = {
            "status": "not_applicable",
            "reason_code": "single_candidate_pool",
            "reason": "单一候选池（M < 2），CSCV/PBO 不适用",
        }
        cscv_abs: dict[str, Any] | None = dict(cscv_exc) if is_extended else None
    elif n_obs < s_blocks * 2:
        cscv_exc = {
            "status": "unavailable",
            "reason_code": "insufficient_periods_for_cscv",
            "reason": f"周期数不足以划分 {s_blocks} 块 CSCV（T={n_obs} < 2*S={s_blocks * 2}）",
        }
        cscv_abs = dict(cscv_exc) if is_extended else None
    else:
        rem = n_obs % s_blocks
        blk_len = (n_obs - rem) // s_blocks
        d_blocks = [
            [col[rem + s * blk_len : rem + (s + 1) * blk_len] for col in d_cols]
            for s in range(s_blocks)
        ]
        cscv_exc = cscv_pbo(
            d_blocks,
            trial_names,
            metric=ana["cscv_metric"],
            purge_bars=purge_bars,
            max_cscv_splits=max_cscv_splits,
            strict_cscv_budget=strict_cscv_budget,
            seed=seed,
        )
        del d_blocks
        if is_extended:
            r_blocks = [
                [col[rem + s * blk_len : rem + (s + 1) * blk_len] for col in r_cols]
                for s in range(s_blocks)
            ]
            cscv_abs = cscv_pbo(
                r_blocks,
                trial_names,
                metric=ana["cscv_metric"],
                purge_bars=purge_bars,
                max_cscv_splits=max_cscv_splits,
                strict_cscv_budget=strict_cscv_budget,
                seed=seed,
            )
            del r_blocks
        else:
            cscv_abs = None

    if n_obs >= 4:
        boot_paired, means = stream_joint_bootstrap(
            cand_r, None if standalone else periods.baseline_log, [d_cols, r_cols] if is_extended else [d_cols],
            mean_block_len=mean_block_len, periods_per_year=ppy, n_boot=n_boot, seed=seed,
        )
        spa_exc = hansen_spa_test(
            d_cols, trial_names, mean_block_len=mean_block_len, column_means=means[:len(d_cols)],
            candidate_name=candidate,
        )
        spa_abs = (
            hansen_spa_test(
                r_cols, trial_names, mean_block_len=mean_block_len, column_means=means[len(d_cols):],
                candidate_name=candidate,
            ) if is_extended else None
        )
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
        spa_abs = (
            {"status": "unavailable", "T": n_obs, "M": len(trial_names), "error": "insufficient_data"}
            if is_extended
            else None
        )

    # Track evidence completeness across core L4 checks; never emit clear when incomplete.
    missing_checks: list[str] = []
    reason_codes: list[str] = []

    dsr_val = dsr_primary_exc.get("dsr_vfloor")
    dsr_ok = _is_finite_num(dsr_val)
    if not dsr_ok:
        missing_checks.append("dsr_excess_vfloor")
        reason_codes.append("zero_variance_candidate" if dsr_primary_exc.get("degenerate") else "dsr_non_finite")

    cum_below_clear = False
    cum_below_warn = False
    for ckey in cumulative_keys:
        cv = scenarios[ckey]["excess"].get("dsr_vfloor")
        if _is_finite_num(cv):
            if float(cv) < th["dsr_clear"]:
                cum_below_clear = True
            if ckey == "cumulative_provenance" and float(cv) < th["dsr_warning"]:
                cum_below_warn = True
    if cum_below_clear:
        reason_codes.append("CUMULATIVE_DSR_BELOW_THRESHOLD")
    if prov_trial_lt_pool:
        reason_codes.append("PROVENANCE_TRIAL_COUNT_LT_POOL")
    if neff_exc.get("mirror_pair_warning"):
        reason_codes.append("NEGATIVE_CORRELATION_POOL_DETECTED")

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

    p_adj_cand = spa_exc.get("p_adj_candidate") if spa_exc.get("status") == "ok" else None
    maxt_ok = _is_finite_num(p_adj_cand)

    t_hac = boot_paired.get("t_hac")
    t_hac_ok = _is_finite_num(t_hac) and boot_paired.get("status") == "ok"
    if not t_hac_ok and not standalone:
        missing_checks.append("hlz_t_hac")
        if boot_paired.get("status") == "degenerate_zero_variance":
            reason_codes.append("zero_variance_excess")
        else:
            reason_codes.append("t_hac_unavailable")

    if len(missing_checks) == (3 if standalone else 4):
        coverage = "unavailable"
        signal = "unavailable"
    else:
        coverage = "partial" if missing_checks else "full"
        if (
            (dsr_ok and float(dsr_val) < th["dsr_warning"])
            or cum_below_warn
            or (pbo_ok and float(pbo_val) > th["pbo_warning"])
            or (spa_ok and float(spa_p) > th["spa_warning"])
        ):
            signal = "warning"
        elif (
            bool(missing_checks)
            or cum_below_clear
            or (dsr_ok and float(dsr_val) < th["dsr_clear"])
            or (pbo_ok and float(pbo_val) > th["pbo_clear"])
            or (spa_ok and float(spa_p) > th["spa_clear"])
            or (maxt_ok and float(p_adj_cand) > th["spa_clear"])
            or (t_hac_ok and float(t_hac) < th["hlz_t_hurdle"])
        ):
            signal = "caution"
        else:
            signal = "clear"

    risk = None if standalone else paired_risk(
        cand_r, periods.baseline_log, block=mean_block_len, samples=n_boot, seed=seed,
        return_type=periods.return_type,
    )
    guard_codes = list(risk["reason_codes"]) if risk else []
    if (cscv_exc.get("pool_sensitivity") or {}).get("warning"):
        guard_codes.append("PBO_DILUTED_BY_WEAK_POOL")
    reason_codes.extend(guard_codes)
    if guard_codes and signal == "clear":
        signal = "caution"
    if risk and risk["status"] != "ok" and coverage == "full":
        coverage = "partial"

    dsr_str = f"DSR({primary_dsr_key},V_fl)={float(dsr_val):.3f}" if dsr_ok else f"DSR({primary_dsr_key},V_fl)=—"
    pbo_str = f"PBO={float(pbo_val) * 100:.1f}%" if pbo_ok else "PBO=—"
    spa_str = f"SPA p_c={float(spa_p):.4f}" if spa_ok else "SPA p_c=—"
    maxt_str = f"maxT p={float(p_adj_cand):.4f}" if maxt_ok else "maxT p=—"
    thac_str = f"t_HAC={float(t_hac):.2f}" if t_hac_ok else "t_HAC=—"
    cov_suffix = f"（缺检：{','.join(missing_checks)}）" if missing_checks else ""

    result = {
        "signal": signal,
        "coverage": coverage,
        "standalone": standalone,
        "paired_risk": risk,
        "profile": eff_profile,
        "missing_checks": missing_checks,
        "reason_codes": list(dict.fromkeys(reason_codes)),
        "pool_size": len(trial_names),
        "declared_trial_count": declared_trial_count,
        "historical_selection_coverage": historical_coverage,
        "claim_scope": claim_scope,
        "primary_dsr_scenario": primary_dsr_key,
        "cumulative_dsr_below_threshold": cum_below_clear,
        "provenance_trial_count_lt_pool": prov_trial_lt_pool,
        "active_trials_abs": active_abs_names,
        "degenerate_trials_abs": degen_abs_names,
        "active_trials_excess": active_exc_names,
        "degenerate_trials_excess": degen_exc_names,
        "T": n_obs,
        "periods_per_year": ppy,
        "baseline_moments": base_m,
        "candidate_moments_abs": cand_m_abs,
        "candidate_moments_excess": cand_m_exc,
        "n_eff_excess": neff_exc,
        "n_eff_abs": neff_abs,
        "psr_excess": psr_exc,
        "psr_abs": psr_abs,
        "sr_hac_excess": sr_hac_exc,
        "sr_hac_abs": sr_hac_abs,
        "dsr_scenarios": scenarios,
        "cscv_pbo": cscv_exc,
        "cscv_pbo_abs": cscv_abs,
        "stationary_bootstrap_paired": boot_paired,
        "hansen_spa_excess": spa_exc,
        "hansen_spa_abs": spa_abs,
        "summary": f"{dsr_str}，{pbo_str}，{spa_str}，{maxt_str}，{thac_str}{cov_suffix}",
    }

    if trial_ledger:
        result["trial_ledger"] = trial_ledger
    if standalone:
        for key in ("n_eff", "active_trials", "degenerate_trials", "candidate_moments", "psr", "sr_hac", "hansen_spa"):
            result[key + "_abs"] = result.pop(key + "_excess")
        for entry in scenarios.values():
            entry["abs"] = entry.pop("excess")
        result["cscv_pbo_abs"] = cscv_exc
        result["summary"] = "绝对收益 " + result["summary"]
    return result


def eval_layer5(grid: loaders.ParamGridData | None, config: dict[str, Any]) -> dict[str, Any]:
    """Layer 5: 1D/2D+ parameter plateau retention (PRR/NPR), per-axis coverage & cliff checks."""
    if grid is None:
        return {"signal": "unavailable", "coverage": "unavailable", "reason": "未提供 param_grid 数据"}

    mcol = grid.metric_col
    pcols = grid.param_cols
    rows = grid.rows
    candidate_explicit = grid.candidate_params is not None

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

    # Fast coordinate dictionary for O(|axis|) 1D slice lookups without quadratic scans
    coord_to_row: dict[tuple[float, ...], dict[str, float]] = {
        tuple(r[p] for p in pcols): r for r in rows
    }
    cand_coord = tuple(cand_row[p] for p in pcols)

    rel_neighbors = [
        r for r in rows
        if r is not cand_row and all(
            (abs(r[p] - cand_row[p]) <= abs(cand_row[p]) * pct + 1e-12)
            if abs(cand_row[p]) > 1e-12
            else (abs(axis_idx_map[p][r[p]] - cand_idx[p]) <= 1)
            for p in pcols
        )
    ]

    # Per-axis mandatory coverage: if a variable axis has zero neighbors under relative_radius,
    # automatically add the nearest measured neighbor(s) along that axis.
    neighbors: list[dict[str, float]] = list(rel_neighbors)
    neighbor_ids = {id(r) for r in neighbors}
    axis_augmented: list[str] = []
    axis_slices: dict[str, list[dict[str, float]]] = {}

    for ax_i, p in enumerate(pcols):
        sl: list[dict[str, float]] = []
        for v in axis_vals[p]:
            probe = list(cand_coord)
            probe[ax_i] = v
            hit = coord_to_row.get(tuple(probe))
            if hit is not None:
                sl.append(hit)
        axis_slices[p] = sl

        if len(axis_vals[p]) < 2:
            continue
        has_axis_neighbor = any(r[p] != cand_row[p] for r in neighbors)
        if not has_axis_neighbor:
            added_any = False
            if len(sl) >= 2:
                sl_idx_map = {id(r): i for i, r in enumerate(sl)}
                ci = sl_idx_map.get(id(cand_row))
                if ci is not None:
                    for adj_i in (ci - 1, ci + 1):
                        if 0 <= adj_i < len(sl):
                            adj_r = sl[adj_i]
                            if id(adj_r) not in neighbor_ids:
                                neighbors.append(adj_r)
                                neighbor_ids.add(id(adj_r))
                                added_any = True
            if not added_any:
                # Non-Cartesian/sparse grid fallback: pick nearest measured point(s) varying on axis p
                cands_p = [r for r in rows if r is not cand_row and r[p] != cand_row[p]]
                if cands_p:
                    min_dist = min(abs(r[p] - cand_row[p]) for r in cands_p)
                    for r in cands_p:
                        if abs(abs(r[p] - cand_row[p]) - min_dist) <= 1e-12 and id(r) not in neighbor_ids:
                            neighbors.append(r)
                            neighbor_ids.add(id(r))
                            added_any = True
            if added_any:
                axis_augmented.append(p)

    if not rel_neighbors and neighbors:
        method = "fallback_1step"
    elif axis_augmented:
        method = "relative_radius_axis_augmented"
    else:
        method = "relative_radius"

    cand_m = cand_row[mcol]
    floor = grid.baseline_metric if grid.baseline_metric is not None else 0.0
    all_m = [r[mcol] for r in rows]
    th = config["thresholds"]

    axis_profiles: dict[str, Any] = {}
    cliff_axes: list[str] = []
    for p in pcols:
        sl = axis_slices[p]
        sl_m = [r[mcol] for r in sl]
        sl_neighbors = [r for r in sl if id(r) in neighbor_ids]
        ax_neighbors = sl_neighbors if sl_neighbors else [r for r in neighbors if r[p] != cand_row[p]]
        left_cnt = sum(1 for r in ax_neighbors if r[p] < cand_row[p])
        right_cnt = sum(1 for r in ax_neighbors if r[p] > cand_row[p])
        if cand_m > ZERO_STD_TOL and ax_neighbors:
            max_ax_drop: float | None = max((cand_m - r[mcol]) / abs(cand_m) for r in ax_neighbors)
            ax_cliff = bool(max_ax_drop > th["cliff_drop_max"])
        else:
            max_ax_drop = None
            ax_cliff = False
        if ax_cliff:
            cliff_axes.append(p)
        axis_profiles[p] = {
            "n_points": len(sl),
            "left_neighbors": left_cnt,
            "right_neighbors": right_cnt,
            "axis_augmented": p in axis_augmented,
            "min_metric": min(sl_m),
            "median_metric": _median(sl_m),
            "max_metric": max(sl_m),
            "max_axis_drop_pct": max_ax_drop,
            "axis_cliff_detected": ax_cliff,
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
            "cliff_axes": [],
            "axis_augmented": [],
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

    if cand_m <= ZERO_STD_TOL:
        missing_checks = ["prr", "max_cliff_drop_pct"]
        reason_codes = ["non_positive_candidate_metric"]
        if on_boundary:
            reason_codes.append("on_grid_boundary")
        if not candidate_explicit:
            reason_codes.append("CANDIDATE_PARAMS_NOT_SPECIFIED")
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
            "cliff_axes": [],
            "axis_augmented": axis_augmented,
            "on_grid_boundary": on_boundary,
            "axis_profiles": axis_profiles,
            "summary": (
                f"候选指标非正({cand_m:.4f})，PRR/跌幅不可定义；"
                f"NPR={npr * 100:.0f}%，邻域中位差={neighbor_median_diff:+.4f}"
            ),
        }

    prr = _median(n_metrics) / cand_m
    worst_drop = (cand_m - min(n_metrics)) / abs(cand_m)

    cliff = bool(
        prr < th["plateau_prr_min"]
        or worst_drop > th["cliff_drop_max"]
        or bool(cliff_axes)
    )
    reason_codes_ok: list[str] = []
    if prr < th["plateau_prr_min"]:
        reason_codes_ok.append("prr_below_min")
    if worst_drop > th["cliff_drop_max"]:
        reason_codes_ok.append("cliff_drop_exceeded")
    if cliff_axes:
        reason_codes_ok.append("AXIS_CLIFF_DETECTED")
    if axis_augmented:
        reason_codes_ok.append("AXIS_NEIGHBOR_AUGMENTED")
    if on_boundary:
        reason_codes_ok.append("on_grid_boundary")
    if npr < 0.70:
        reason_codes_ok.append("npr_below_70pct")
    if not candidate_explicit:
        reason_codes_ok.append("CANDIDATE_PARAMS_NOT_SPECIFIED")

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
        "cliff_axes": cliff_axes,
        "axis_augmented": axis_augmented,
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


def _collect_inputs_provenance(
    inputs: dict[str, Any],
    base_dir: Path,
    loaded: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, str]]:
    prov_list: list[dict[str, Any]] = []
    artifacts: dict[str, str] = {}

    def _add(role: str, raw_path: str, row_count: int | None) -> None:
        resolved = loaders.resolve_data_path(raw_path, base_dir)
        prov_list.append({
            "role": role,
            "path": raw_path,
            "sha256": sha256_file(resolved),
            "rows": row_count,
        })
        artifacts[role] = str(resolved)

    if "period_returns" in inputs and loaded["periods"] is not None:
        _add("period_returns", inputs["period_returns"]["file"], len(loaded["periods"].periods))
    if "trial_ledger" in inputs:
        _add("trial_ledger", inputs["trial_ledger"]["file"], loaded["trial_ledger"]["rows"])
    if "trade_cycles" in inputs and loaded["trades"] is not None:
        tc_spec = inputs["trade_cycles"]
        if "file" in tc_spec:
            _add("trade_cycles", tc_spec["file"], len(loaded["trades"].trade_ids))
        else:
            _add("trade_cycles_baseline", tc_spec["baseline_file"], None)
            _add("trade_cycles_candidate", tc_spec["candidate_file"], None)
            artifacts["trade_cycles"] = str(loaders.resolve_data_path(tc_spec["candidate_file"], base_dir))
    if "param_grid" in inputs and loaded["grid"] is not None:
        _add("param_grid", inputs["param_grid"]["file"], len(loaded["grid"].rows))
    if "friction_stress" in inputs and loaded["friction"] is not None:
        _add("friction_stress", inputs["friction_stress"]["file"], len(loaded["friction"].rows))
    if "cross_domain_transfer" in inputs and loaded["transfer"] is not None:
        _add("cross_domain_transfer", inputs["cross_domain_transfer"]["file"], len(loaded["transfer"].rows))
    return prov_list, artifacts


def load_all_inputs(config: dict[str, Any], base_dir: Path) -> dict[str, Any]:
    """Load and validate all configured input tables and resolve candidate/baseline identity."""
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

    baseline_label = (
        ("standalone" if periods.standalone else periods.baseline_name)
        if periods is not None
        else config["project"].get("baseline", "baseline")
    )
    return {
        "periods": periods,
        "trial_ledger": loaders.load_trial_ledger(inputs["trial_ledger"], base_dir, periods) if "trial_ledger" in inputs else None,
        "trades": trades,
        "grid": grid,
        "friction": friction,
        "transfer": transfer,
        "candidate": candidate,
        "baseline": baseline_label,
    }


def run_audit_bundle(
    config: dict[str, Any],
    base_dir: Path,
    *,
    profile: str | None = None,
    include_definitions: bool = False,
    extra_assumptions: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Load configured inputs, run all 6 layers, and assemble the full v2 3-tier bundle."""
    eff_profile = profile or str(config["analysis"].get("profile") or "core")
    if eff_profile not in ("core", "extended"):
        raise ValueError(f"Unsupported profile {eff_profile!r}; expected 'core' or 'extended'")

    loaded = load_all_inputs(config, base_dir)
    periods = loaded["periods"]
    trades = loaded["trades"]
    grid = loaded["grid"]
    friction = loaded["friction"]
    transfer = loaded["transfer"]
    candidate = loaded["candidate"]
    baseline_label = loaded["baseline"]

    ledger = loaded["trial_ledger"]
    if ledger:
        prov = config.get("provenance", {})
        count = max(ledger["N_total"], prov.get("trial_count") or 0)
        config = {**config, "provenance": {**prov, "trial_count": count}}
    paired_periods = None if periods and periods.standalone else periods
    layers = {
        "layer1_compounding_edge": eval_layer1(trades, paired_periods, candidate, config),
        "layer2_temporal_consistency": eval_layer2(paired_periods, candidate, config),
        "layer3_outlier_jackknife": eval_layer3(trades, paired_periods, candidate, config),
        "layer4_multiple_testing": eval_layer4(periods, candidate, config, profile=eff_profile, trial_ledger=ledger),
        "layer5_parameter_plateau": eval_layer5(grid, config),
        "layer6_friction_and_transfer": eval_layer6(friction, transfer, config),
    }

    if periods and periods.standalone:
        for key in ("layer1_compounding_edge", "layer2_temporal_consistency", "layer3_outlier_jackknife"):
            layers[key].update(reason="standalone", reason_codes=["STANDALONE_NO_BASELINE"])
    inputs_prov, available_artifacts = _collect_inputs_provenance(
        config["inputs"], base_dir, loaded
    )
    period_norm = (
        {
            "return_type": periods.return_type,
            "return_unit": periods.return_unit,
            "excess_definition": None if periods.standalone else "log_relative_wealth",
            "raw_quantiles": periods.raw_return_quantiles,
            "log_quantiles": periods.log_return_quantiles,
        }
        if periods is not None
        else None
    )

    return assemble_audit_bundle(
        config=config,
        layers=layers,
        candidate=candidate,
        baseline_label=baseline_label,
        profile=eff_profile,
        include_definitions=include_definitions,
        inputs_provenance=inputs_prov,
        period_normalization=period_norm,
        available_artifacts=available_artifacts,
        extra_assumptions=extra_assumptions,
    )


def run_audit(
    config: dict[str, Any],
    base_dir: Path,
    *,
    profile: str | None = None,
    include_definitions: bool = False,
) -> dict[str, Any]:
    """Execute all 6 anti-overfitting layers and return the v2 report dict."""
    return run_audit_bundle(
        config,
        base_dir,
        profile=profile,
        include_definitions=include_definitions,
    )["report"]


render_markdown = report_mod.render_markdown
prepare_embed_html = report_mod.prepare_embed_html
embed_json = report_mod.embed_json
EmbedError = report_mod.EmbedError
