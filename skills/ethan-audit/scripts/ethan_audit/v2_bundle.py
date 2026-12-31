"""v2 evidence checks, provenance, handoff, exception grouping, and 3-tier bundle builder."""

from __future__ import annotations

import math
from typing import Any

from . import definitions as defs_mod
from .contract import (
    SCHEMA_VERSION,
    build_brief,
    build_dataset_hash,
    build_handoff,
    build_provenance,
    generate_run_id,
    make_check,
    make_coverage,
    sha256_payload,
    utc_now_iso,
)
from .records import sanitize_json


def _is_finite(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val))


def _unavail_check(
    claim: str,
    reason_codes: list[str],
    definition_ref: str,
    detail_ref: str,
    *,
    unit: str = "items",
    parameters: dict[str, Any] | None = None,
    finding: str | None = None,
) -> dict[str, Any]:
    return make_check(
        claim=claim,
        signal=None,
        coverage=make_coverage("unavailable", used=0, eligible=None, unit=unit),
        evidence="none",
        estimate={},
        reason_codes=reason_codes or ["UNAVAILABLE"],
        definition_ref=definition_ref,
        detail_ref=detail_ref,
        parameters=parameters,
        finding=finding or (reason_codes[0] if reason_codes else "unavailable"),
    )


def build_v2_checks(
    layers: dict[str, Any],
    config: dict[str, Any],
    *,
    profile: str = "core",
) -> dict[str, dict[str, Any]]:
    """Map L1-L6 results onto validated atomic v2 checks with 3 orthogonal status axes."""
    ana = config["analysis"]
    th = config["thresholds"]
    checks: dict[str, dict[str, Any]] = {}

    # --- L1 ---
    l1 = layers["layer1_compounding_edge"]
    l1_params = {"noise_deadband": ana["noise_deadband"]}
    if l1["signal"] == "unavailable":
        checks["L1.compounding_edge"] = _unavail_check(
            "positive_per_unit_edge_beyond_compounding",
            list(l1.get("reason_codes") or ["MISSING_INPUT"]),
            "L1.compounding_edge",
            "details/L1.json",
            unit="trades_or_periods",
            parameters=l1_params,
            finding="no_input",
        )
    else:
        src = l1.get("source", "period_returns")
        unit = "trades" if src == "trade_cycles" else "periods"
        used = int(l1.get("total_paired", 0))
        if src == "trade_cycles":
            elig = int(l1.get("inner_shared", 0)) + int(l1.get("cand_only", 0)) + int(l1.get("base_only", 0))
            cov_state = "partial" if float(l1.get("shared_coverage", 1.0)) < 1.0 - 1e-9 else "full"
        else:
            elig = used
            cov_state = "full"
        ruin = bool(l1.get("ruin_detected"))
        w = l1["wilcoxon_deadband"]
        pt = l1["paired_t_deadband"]
        d_log = l1.get("delta_log_wealth")
        d1x = float(l1.get("delta_sum_1x", 0.0))
        amp = l1.get("compounding_amplification_ratio")
        rc = list(l1.get("reason_codes") or [])
        if ruin:
            rc.append("EQUITY_RUIN_DETECTED")
        if l1["signal"] == "warning":
            sig = "contradicts"
            if not ruin and _is_finite(d_log) and float(d_log) <= 0.0:
                rc.append("NON_POSITIVE_LOG_EDGE")
            elif d1x <= 0.0:
                rc.append("NON_POSITIVE_1X_EDGE")
        elif (
            not ruin
            and _is_finite(w.get("p_greater"))
            and float(w["p_greater"]) <= 0.05
            and (not _is_finite(amp) or float(amp) <= 5.0)
        ):
            sig = "supports"
        else:
            sig = "inconclusive"
            if _is_finite(w.get("p_greater")) and float(w["p_greater"]) > 0.05:
                rc.append("WILCOXON_P_ABOVE_005")
            if _is_finite(amp) and float(amp) > 5.0:
                rc.append("HIGH_COMPOUNDING_AMPLIFICATION")
        finding = (
            f"ruin,d1x={d1x:+.3f}"
            if ruin
            else f"dlog={float(d_log):+.3f},d1x={d1x:+.3f},p={float(w['p_greater']):.4f}"
        )
        checks["L1.compounding_edge"] = make_check(
            claim="positive_per_unit_edge_beyond_compounding",
            signal=sig,
            coverage=make_coverage(cov_state, used=used, eligible=elig, unit=unit),
            evidence="descriptive" if ruin else "exploratory",
            estimate={
                "source": src,
                "delta_log_wealth": d_log,
                "delta_sum_1x": d1x,
                "compounding_amplification_ratio": amp,
                "wilcoxon_p_greater": w.get("p_greater"),
                "paired_t_p_greater": pt.get("p_greater"),
                "base_pf_1x": l1.get("base_pf_1x"),
                "cand_pf_1x": l1.get("cand_pf_1x"),
            },
            reason_codes=list(dict.fromkeys(rc)),
            definition_ref="L1.compounding_edge",
            detail_ref="details/L1.json",
            parameters=l1_params,
            finding=finding,
        )

    # --- L2 ---
    l2 = layers["layer2_temporal_consistency"]
    l2_params = {
        "split_period": ana.get("split_period"),
        "split_policy": ana.get("split_policy", "exact"),
        "discovery_ratio": ana["discovery_ratio"],
    }
    if l2["signal"] == "unavailable":
        rc2 = list(l2.get("reason_codes") or ["MISSING_INPUT"])
        checks["L2.era_split"] = _unavail_check(
            "holdout_outperforms_baseline",
            rc2,
            "L2.era_split",
            "details/L2.json",
            unit="periods",
            parameters=l2_params,
            finding=rc2[0],
        )
        checks["L2.rolling_subperiods"] = _unavail_check(
            "consistent_subperiod_outperformance",
            rc2,
            "L2.rolling_subperiods",
            "details/L2.json",
            unit="subperiods",
            finding=rc2[0],
        )
    else:
        es = l2["era_split"]
        rs = l2["rolling_subperiods"]
        disc = es["discovery"]
        hold = es["holdout"]
        n_tot = int(disc["n_periods"]) + int(hold["n_periods"])
        h_status = str(l2.get("holdout_status", "unknown"))
        rc_era = list(l2.get("reason_codes") or [])
        if h_status == "touched":
            ev_era = "descriptive"
            if "HOLDOUT_ALREADY_TOUCHED" not in rc_era:
                rc_era.append("HOLDOUT_ALREADY_TOUCHED")
        elif h_status == "untouched" and ana.get("split_period") and not l2.get("split_shifted"):
            ev_era = "confirmatory"
        else:
            ev_era = "exploratory"

        if not hold["beats_baseline"]:
            sig_era = "contradicts"
            rc_era.append("HOLDOUT_UNDERPERFORMS_BASELINE")
        elif es["beats_both_eras"]:
            sig_era = "supports"
        else:
            sig_era = "inconclusive"
            rc_era.append("DISCOVERY_UNDERPERFORMS_BASELINE")

        finding_era = (
            f"d={disc['delta_log_return']:+.3f},h={hold['delta_log_return']:+.3f}"
            + (",touched" if h_status == "touched" else "")
        )
        checks["L2.era_split"] = make_check(
            claim="holdout_outperforms_baseline",
            signal=sig_era,
            coverage=make_coverage("full", used=n_tot, eligible=n_tot, unit="periods"),
            evidence=ev_era,
            estimate={
                "holdout_status": h_status,
                "discovery_delta_log": disc["delta_log_return"],
                "holdout_delta_log": hold["delta_log_return"],
                "holdout_sr_retention": es["holdout_sr_retention"],
                "beats_both_eras": es["beats_both_eras"],
            },
            reason_codes=list(dict.fromkeys(rc_era)),
            definition_ref="L2.era_split",
            detail_ref="details/L2.json",
            parameters=l2_params,
            finding=finding_era,
        )

        beat_rate = float(rs["beat_rate_all"])
        sig_rs = "supports" if beat_rate >= 0.55 else ("contradicts" if beat_rate < 0.40 else "inconclusive")
        rc_rs = []
        if beat_rate < 0.40:
            rc_rs.append("LOW_SUBPERIOD_BEAT_RATE")
        elif beat_rate < 0.55:
            rc_rs.append("MODERATE_SUBPERIOD_BEAT_RATE")
        checks["L2.rolling_subperiods"] = make_check(
            claim="consistent_subperiod_outperformance",
            signal=sig_rs,
            coverage=make_coverage(
                "full", used=int(rs["total_subperiods"]), eligible=int(rs["total_subperiods"]), unit="subperiods"
            ),
            evidence="descriptive",
            estimate={
                "beat_count": rs["beat_count"],
                "total_subperiods": rs["total_subperiods"],
                "beat_rate_all": beat_rate,
                "beat_rate_changed": rs["beat_rate_changed"],
                "worst_subperiod_mdd": rs["worst_subperiod_mdd"],
            },
            reason_codes=rc_rs,
            definition_ref="L2.rolling_subperiods",
            detail_ref="details/L2.json",
            finding=f"beat={rs['beat_count']}/{rs['total_subperiods']}",
        )

    # --- L3 ---
    l3 = layers["layer3_outlier_jackknife"]
    l3_params = {"ex_top_k": list(ana["ex_top_k"]), "max_single_period_share": th["max_single_period_share"]}
    if l3["signal"] == "unavailable":
        rc3 = list(l3.get("reason_codes") or ["MISSING_INPUT"])
        checks["L3.outlier_jackknife"] = _unavail_check(
            "edge_persists_without_top_outliers",
            rc3,
            "L3.outlier_jackknife",
            "details/L3.json",
            unit="subchecks",
            parameters=l3_params,
            finding=rc3[0],
        )
    else:
        ex_map = (l3.get("ex_top_k") or {}).get("ex_top_k") or {}
        valid_ex = sum(1 for v in ex_map.values() if isinstance(v, dict) and v.get("status") == "ok")
        lopo = l3.get("lopo")
        lopo_ok = bool(lopo and lopo.get("periods_count", 0) > 0)
        used3 = valid_ex + (1 if lopo_ok else 0)
        elig3 = len(ana["ex_top_k"]) + (1 if lopo is not None else 0)
        cov3 = "partial" if l3.get("coverage") == "partial" else "full"
        sig3 = (
            "contradicts"
            if l3["signal"] == "warning"
            else ("supports" if l3["signal"] == "clear" else "inconclusive")
        )
        max_sh = lopo.get("max_single_period_share") if lopo_ok and lopo else None
        finding3 = (
            f"lopo={lopo['positive_log_count']}/{lopo['periods_count']}"
            + (f",sh={float(max_sh):.2f}" if _is_finite(max_sh) else "")
            if lopo_ok and lopo
            else f"ex_ok={valid_ex}/{len(ana['ex_top_k'])}"
        )
        checks["L3.outlier_jackknife"] = make_check(
            claim="edge_persists_without_top_outliers",
            signal=sig3,
            coverage=make_coverage(cov3, used=used3, eligible=elig3, unit="subchecks"),
            evidence="descriptive",
            estimate={
                "ex_top_k_status": l3.get("ex_top_k_status"),
                "valid_ex_top_k": valid_ex,
                "lopo_positive_count": lopo.get("positive_log_count") if lopo_ok and lopo else None,
                "lopo_periods_count": lopo.get("periods_count") if lopo_ok and lopo else None,
                "max_single_period_share": max_sh,
            },
            reason_codes=list(l3.get("reason_codes") or []),
            definition_ref="L3.outlier_jackknife",
            detail_ref="details/L3.json",
            parameters=l3_params,
            finding=finding3,
        )

    # --- L4 ---
    l4 = layers["layer4_multiple_testing"]
    basis = "abs" if l4.get("standalone") else "excess"
    if l4["signal"] == "unavailable" and "dsr_scenarios" not in l4:
        rc4 = list(l4.get("reason_codes") or ["MISSING_INPUT"])
        for cid, claim, unit in (
            ("L4.dsr", "sharpe_survives_selection_deflation", "trials"),
            ("L4.cscv_pbo", "low_backtest_overfitting_probability", "splits"),
            ("L4.spa", "pool_contains_model_beating_baseline", "trials"),
            ("L4.maxt_joint", "candidate_survives_pool_joint_maxt_selection", "trials"),
            ("L4.sr_hac", "candidate_excess_sharpe_positive_under_hac", "periods"),
        ):
            checks[cid] = _unavail_check(claim, rc4, cid, "details/L4.json", unit=unit, finding=rc4[0])
    else:
        primary_key = l4["primary_dsr_scenario"]
        dsr_prim = l4["dsr_scenarios"][primary_key][basis]
        dsr_raw = l4["dsr_scenarios"]["pool_raw_M"][basis]
        dsr_params = {
            "primary_scenario": primary_key,
            "claim_scope": l4["claim_scope"],
            "dsr_clear": th["dsr_clear"],
            "dsr_warning": th["dsr_warning"],
        }
        if not _is_finite(dsr_prim.get("dsr_vfloor")):
            checks["L4.dsr"] = _unavail_check(
                "sharpe_survives_selection_deflation",
                ["ZERO_VARIANCE_CANDIDATE" if dsr_prim.get("degenerate") else "DSR_NON_FINITE"],
                "L4.dsr",
                "details/L4.json",
                unit="trials",
                parameters=dsr_params,
                finding="dsr_unavailable",
            )
        else:
            rc_dsr: list[str] = []
            if l4["claim_scope"] == "observed_pool_only":
                rc_dsr.append("OBSERVED_POOL_ONLY")
            if l4.get("cumulative_dsr_below_threshold"):
                rc_dsr.append("CUMULATIVE_DSR_BELOW_THRESHOLD")
            if l4.get("provenance_trial_count_lt_pool"):
                rc_dsr.append("PROVENANCE_TRIAL_COUNT_LT_POOL")
            prim_v = float(dsr_prim["dsr_vfloor"])
            raw_v = float(dsr_raw["dsr_vfloor"]) if _is_finite(dsr_raw.get("dsr_vfloor")) else prim_v
            if prim_v < th["dsr_warning"] or raw_v < th["dsr_warning"]:
                sig_dsr = "contradicts"
                rc_dsr.append("DSR_BELOW_WARNING")
            elif (
                prim_v >= th["dsr_clear"]
                and raw_v >= th["dsr_clear"]
                and not l4.get("cumulative_dsr_below_threshold")
            ):
                sig_dsr = "supports"
            else:
                sig_dsr = "inconclusive"
            cov_dsr = "full" if l4["historical_selection_coverage"] == "declared" else "partial"
            checks["L4.dsr"] = make_check(
                claim="sharpe_survives_selection_deflation",
                signal=sig_dsr,
                coverage=make_coverage(
                    cov_dsr,
                    used=int((l4.get("trial_ledger") or {}).get("pool_unique", l4["pool_size"])),
                    eligible=l4.get("declared_trial_count"),
                    unit="trials",
                ),
                evidence="exploratory",
                estimate={
                    "primary_scenario": primary_key,
                    "n_trials_primary": dsr_prim["n_trials"],
                    "dsr": dsr_prim["dsr"],
                    "dsr_vfloor": prim_v,
                    "pool_raw_M_dsr_vfloor": raw_v,
                    "claim_scope": l4["claim_scope"],
                },
                reason_codes=list(dict.fromkeys(rc_dsr)),
                definition_ref="L4.dsr",
                detail_ref="details/L4.json",
                parameters=dsr_params,
                finding=f"fl={prim_v:.3f}(N={dsr_prim['n_trials']:g})",
            )

        # L4.cscv_pbo
        cscv = l4.get("cscv_pbo") or {}
        cscv_params = {
            "cscv_blocks": ana["cscv_blocks"],
            "purge_bars": ana["purge_bars"],
            "metric": ana["cscv_metric"],
            "max_cscv_splits": ana.get("max_cscv_splits", 20000),
        }
        if cscv.get("status") != "ok" or not _is_finite(cscv.get("pbo")):
            rc_c = [str(cscv.get("reason_code") or "CSCV_UNAVAILABLE").upper()]
            checks["L4.cscv_pbo"] = _unavail_check(
                "low_backtest_overfitting_probability",
                rc_c,
                "L4.cscv_pbo",
                "details/L4.json",
                unit="splits",
                parameters=cscv_params,
                finding=rc_c[0].lower(),
            )
        else:
            pbo_v = float(cscv["pbo"])
            oos_loss_raw = cscv.get("oos_loss_prob")
            oos_loss_v = float(oos_loss_raw) if _is_finite(oos_loss_raw) else None
            mode = cscv.get("sampling_mode", "exact")
            cov_c = "partial" if (mode != "exact" or cscv.get("excluded_degenerate_strategies")) else "full"
            ev_c = "descriptive" if mode != "exact" else "exploratory"
            rc_c = []
            if mode != "exact":
                rc_c.append("CSCV_SAMPLED_APPROX")
            if pbo_v > th["pbo_warning"]:
                rc_c.append("PBO_ABOVE_WARNING")
            elif pbo_v > th["pbo_clear"]:
                rc_c.append("PBO_ABOVE_CLEAR")
            if oos_loss_v is not None and oos_loss_v > 0.50:
                rc_c.append("OOS_LOSS_PROB_ABOVE_HALF")

            if pbo_v > th["pbo_warning"] or (oos_loss_v is not None and oos_loss_v >= 0.80):
                sig_c = "contradicts"
            elif (oos_loss_v is not None and oos_loss_v > 0.50) or pbo_v > th["pbo_clear"]:
                sig_c = "inconclusive"
            else:
                sig_c = "supports"
            if (cscv.get("pool_sensitivity") or {}).get("warning"):
                rc_c.append("PBO_DILUTED_BY_WEAK_POOL")
                if sig_c == "supports":
                    sig_c = "inconclusive"
            checks["L4.cscv_pbo"] = make_check(
                claim="low_backtest_overfitting_probability",
                signal=sig_c,
                coverage=make_coverage(
                    cov_c,
                    used=int(cscv["n_splits"]),
                    eligible=int(cscv.get("total_combinations", cscv["n_splits"])),
                    unit="splits",
                ),
                evidence=ev_c,
                estimate={
                    "pbo": pbo_v,
                    "median_oos_rank": cscv.get("median_oos_rank"),
                    "oos_loss_prob": cscv.get("oos_loss_prob"),
                    "degradation_slope": cscv.get("degradation_slope"),
                    "sampling_mode": mode,
                },
                reason_codes=rc_c,
                definition_ref="L4.cscv_pbo",
                detail_ref="details/L4.json",
                parameters=cscv_params,
                finding=("PBO_DILUTED_BY_WEAK_POOL" if "PBO_DILUTED_BY_WEAK_POOL" in rc_c
                         else f"pbo={pbo_v:.3f},loss={float(cscv['oos_loss_prob']):.2f}"),
            )

        # L4.spa & L4.maxt_joint
        spa = l4.get("hansen_spa_" + basis) or {}
        spa_params = {
            "n_boot": ana["bootstrap_samples"],
            "mean_block_len": spa.get("mean_block_len"),
            "spa_clear": th["spa_clear"],
            "spa_warning": th["spa_warning"],
        }
        if spa.get("status") != "ok" or not _is_finite(spa.get("p_consistent")):
            rc_s = [str(spa.get("spa_status") or spa.get("error") or "SPA_UNAVAILABLE").upper()]
            checks["L4.spa"] = _unavail_check(
                "pool_contains_model_beating_baseline",
                rc_s,
                "L4.spa",
                "details/L4.json",
                unit="trials",
                parameters=spa_params,
                finding=rc_s[0].lower(),
            )
            checks["L4.maxt_joint"] = _unavail_check(
                "candidate_survives_pool_joint_maxt_selection",
                rc_s,
                "L4.maxt_joint",
                "details/L4.json",
                unit="trials",
                parameters=spa_params,
                finding=rc_s[0].lower(),
            )
        else:
            p_c = float(spa["p_consistent"])
            p_rc = spa.get("p_white_rc")
            cov_s = "full" if spa.get("M_active") == spa.get("M") else "partial"
            rc_s = []
            if cov_s == "partial":
                rc_s.append("ZERO_VARIANCE_TRIALS_EXCLUDED")
            if p_c <= th["spa_clear"]:
                sig_s = "supports"
            elif float(spa.get("best_trial_t_hac", 0.0)) <= 0.0:
                sig_s = "contradicts"
                rc_s.append("NO_POSITIVE_POOL_EXCESS")
            else:
                sig_s = "inconclusive"
                if p_c > th["spa_warning"]:
                    rc_s.append("SPA_P_ABOVE_WARNING")
            checks["L4.spa"] = make_check(
                claim="pool_contains_model_beating_baseline",
                signal=sig_s,
                coverage=make_coverage(
                    cov_s, used=int(spa["M_active"]), eligible=int(spa["M"]), unit="trials"
                ),
                evidence="exploratory",
                estimate={
                    "p_lower": spa["p_lower"],
                    "p_consistent": p_c,
                    "p_upper": spa["p_upper"],
                    "p_white_rc": p_rc,
                    "best_trial": spa.get("best_trial"),
                    "t_spa_obs": spa.get("t_spa_obs"),
                },
                reason_codes=rc_s,
                definition_ref="L4.spa",
                detail_ref="details/L4.json",
                parameters=spa_params,
                finding=f"p_c={p_c:.4f}" + (f",rc={float(p_rc):.4f}" if _is_finite(p_rc) else ""),
            )

            p_adj = spa.get("p_adj_candidate")
            c_t = spa.get("candidate_t_hac")
            ne_exc = l4.get("n_eff_" + basis) or {}
            if not _is_finite(p_adj) or not _is_finite(c_t):
                checks["L4.maxt_joint"] = _unavail_check(
                    "candidate_survives_pool_joint_maxt_selection",
                    ["CANDIDATE_DEGENERATE_IN_SPA"],
                    "L4.maxt_joint",
                    "details/L4.json",
                    unit="trials",
                    parameters=spa_params,
                    finding="candidate_degenerate",
                )
            else:
                rc_m: list[str] = []
                if ne_exc.get("mirror_pair_warning"):
                    rc_m.append("NEGATIVE_CORRELATION_POOL_DETECTED")
                if float(p_adj) <= th["spa_clear"]:
                    sig_m = "supports"
                elif float(c_t) <= 0.0:
                    sig_m = "contradicts"
                    rc_m.append("CANDIDATE_NON_POSITIVE_T_HAC")
                else:
                    sig_m = "inconclusive"
                    rc_m.append("MAXT_P_ABOVE_CLEAR")
                checks["L4.maxt_joint"] = make_check(
                    claim="candidate_survives_pool_joint_maxt_selection",
                    signal=sig_m,
                    coverage=make_coverage(
                        cov_s, used=int(spa["M_active"]), eligible=int(spa["M"]), unit="trials"
                    ),
                    evidence="exploratory",
                    estimate={
                        "candidate_t_hac": float(c_t),
                        "p_adj_candidate": float(p_adj),
                        "maxt_q95": spa.get("maxt_q95"),
                        "min_offdiag_corr": ne_exc.get("min_offdiag_corr"),
                        "neg_corr_pair_share": ne_exc.get("neg_corr_pair_share"),
                    },
                    reason_codes=rc_m,
                    definition_ref="L4.maxt_joint",
                    detail_ref="details/L4.json",
                    parameters=spa_params,
                    finding=f"p_adj={float(p_adj):.4f},t={float(c_t):.2f}",
                )

        # L4.sr_hac
        sr_hac = l4.get("sr_hac_" + basis) or {}
        sr_params = {"mean_block_len": sr_hac.get("mean_block_len")}
        if sr_hac.get("status") != "ok" or not _is_finite(sr_hac.get("sr_se_hac")):
            rc_h = [str(sr_hac.get("reason") or "SR_HAC_UNAVAILABLE").upper()]
            checks["L4.sr_hac"] = _unavail_check(
                "candidate_excess_sharpe_positive_under_hac",
                rc_h,
                "L4.sr_hac",
                "details/L4.json",
                unit="periods",
                parameters=sr_params,
                finding=rc_h[0].lower(),
            )
        else:
            ci = sr_hac["sr_ci95_hac"]
            p_h = float(sr_hac["sr_p_hac"])
            rc_h = []
            if p_h <= 0.05 and float(ci[0]) > 0.0:
                sig_h = "supports"
            elif float(ci[1]) < 0.0:
                sig_h = "contradicts"
                rc_h.append("SR_HAC_CI_NEGATIVE")
            else:
                sig_h = "inconclusive"
                rc_h.append("SR_HAC_CI_INCLUDES_ZERO")
            checks["L4.sr_hac"] = make_check(
                claim="candidate_excess_sharpe_positive_under_hac",
                signal=sig_h,
                coverage=make_coverage("full", used=int(sr_hac["T"]), eligible=int(sr_hac["T"]), unit="periods"),
                evidence="exploratory",
                estimate={
                    "sr": sr_hac["sr"],
                    "sr_se_iid": sr_hac["sr_se_iid"],
                    "sr_se_hac": sr_hac["sr_se_hac"],
                    "sr_ci95_hac": ci,
                    "sr_p_hac": p_h,
                    "psr_original": sr_hac["psr_original"],
                },
                reason_codes=rc_h,
                definition_ref="L4.sr_hac",
                detail_ref="details/L4.json",
                parameters=sr_params,
                finding=f"sr={float(sr_hac['sr']):.3f},se={float(sr_hac['sr_se_hac']):.3f},p={p_h:.4f}",
            )

    if basis == "abs":
        for cid, check in checks.items():
            if cid.startswith("L4."):
                check["claim"] = check["claim"].replace("beating_baseline", "above_zero").replace("excess", "absolute")
                check.setdefault("parameters", {})["basis"] = "absolute"
    elif l4.get("paired_risk"):
        risk = l4["paired_risk"]
        check = checks["L4.sr_hac"]
        check.setdefault("estimate", {})["paired_risk"] = risk
        if risk["reason_codes"]:
            check["reason_codes"].extend(risk["reason_codes"])
            if check["status"]["signal"] == "supports":
                check["status"]["signal"] = "inconclusive"
            check["finding"] = risk["reason_codes"][0]

    # --- L5 ---
    l5 = layers["layer5_parameter_plateau"]
    l5_params = {
        "plateau_neighborhood_pct": ana["plateau_neighborhood_pct"],
        "plateau_prr_min": th["plateau_prr_min"],
        "cliff_drop_max": th["cliff_drop_max"],
    }
    if l5["signal"] == "unavailable":
        rc5 = list(l5.get("reason_codes") or ["MISSING_INPUT"])
        checks["L5.parameter_plateau"] = _unavail_check(
            "candidate_sits_on_stable_parameter_plateau",
            rc5,
            "L5.parameter_plateau",
            "details/L5.json",
            unit="grid_neighbors",
            parameters=l5_params,
            finding=rc5[0],
        )
    else:
        cov5 = "partial" if l5.get("coverage") == "partial" else "full"
        sig5 = (
            "contradicts"
            if l5["signal"] == "warning"
            else ("supports" if l5["signal"] == "clear" else "inconclusive")
        )
        prr = l5.get("prr")
        drop = l5.get("max_cliff_drop_pct")
        finding5 = (
            f"prr={float(prr):.2f},drop={float(drop):.2f}"
            if (_is_finite(prr) and _is_finite(drop))
            else f"nonpos_cand={float(l5['candidate_metric']):.3f}"
        )
        checks["L5.parameter_plateau"] = make_check(
            claim="candidate_sits_on_stable_parameter_plateau",
            signal=sig5,
            coverage=make_coverage(
                cov5,
                used=int(l5["neighborhood_count"]),
                eligible=max(int(l5["grid_size"]) - 1, 0),
                unit="grid_neighbors",
            ),
            evidence="descriptive",
            estimate={
                "candidate_metric": l5["candidate_metric"],
                "prr": prr,
                "npr": l5["npr"],
                "max_cliff_drop_pct": drop,
                "cliff_detected": l5["cliff_detected"],
                "cliff_axes": l5.get("cliff_axes", []),
                "on_grid_boundary": l5.get("on_grid_boundary"),
            },
            reason_codes=list(l5.get("reason_codes") or []),
            definition_ref="L5.parameter_plateau",
            detail_ref="details/L5.json",
            parameters=l5_params,
            finding=finding5,
        )

    # --- L6 ---
    l6 = layers["layer6_friction_and_transfer"]
    fr = l6.get("friction_stress") or {"status": "unavailable"}
    tr = l6.get("cross_domain_transfer") or {"status": "unavailable"}

    fr_params = {"friction_2x_retention_min": th["friction_2x_retention_min"]}
    if fr.get("status") not in ("ok", "partial", "insufficient_stress"):
        rc_fr = [str(fr.get("reason_code") or "MISSING_INPUT").upper()]
        checks["L6.friction_stress"] = _unavail_check(
            "edge_survives_2x_friction_stress",
            rc_fr,
            "L6.friction_stress",
            "details/L6.json",
            unit="stress_levels",
            parameters=fr_params,
            finding=rc_fr[0].lower(),
        )
    else:
        ret2x = fr.get("retention_at_2x")
        base_non_pos = bool(fr.get("base_1x_non_positive"))
        rc_fr = []
        if base_non_pos:
            sig_fr = "contradicts"
            rc_fr.append("FRICTION_BASE_NON_POSITIVE")
        elif fr["status"] == "insufficient_stress":
            sig_fr = "inconclusive"
            rc_fr.append("INSUFFICIENT_STRESS")
        elif fr["status"] == "partial" or ret2x is None:
            sig_fr = "inconclusive"
            rc_fr.append("MISSING_2X_STRESS")
        elif float(ret2x) < th["friction_2x_retention_min"]:
            sig_fr = "contradicts"
            rc_fr.append("2X_FRICTION_COLLAPSE")
        elif float(ret2x) < 0.70:
            sig_fr = "inconclusive"
            rc_fr.append("2X_FRICTION_SOFT")
        else:
            sig_fr = "supports"
        cov_fr = "full" if fr["status"] == "ok" else "partial"
        hsc = int(fr.get("higher_stress_count", 0))
        checks["L6.friction_stress"] = make_check(
            claim="edge_survives_2x_friction_stress",
            signal=sig_fr,
            coverage=make_coverage(cov_fr, used=hsc, eligible=max(hsc, 1), unit="stress_levels"),
            evidence="descriptive",
            estimate={
                "base_1x_metric": fr.get("base_1x_metric"),
                "retention_at_2x": ret2x,
                "matched_2x_multiplier": fr.get("matched_2x_multiplier"),
                "matched_2x_exact": fr.get("matched_2x_exact"),
                "breakeven_multiplier": fr.get("breakeven_multiplier"),
            },
            reason_codes=rc_fr,
            definition_ref="L6.friction_stress",
            detail_ref="details/L6.json",
            parameters=fr_params,
            finding=f"ret2x={float(ret2x):.2f}" if _is_finite(ret2x) else fr["status"],
        )

    tr_params = {"transfer_tr_min": th["transfer_tr_min"]}
    if tr.get("status") not in ("ok", "partial"):
        rc_tr = [str(tr.get("reason_code") or "MISSING_INPUT").upper()]
        checks["L6.cross_domain_transfer"] = _unavail_check(
            "strategy_transfers_to_untouched_domains",
            rc_tr,
            "L6.cross_domain_transfer",
            "details/L6.json",
            unit="target_domains",
            parameters=tr_params,
            finding=rc_tr[0].lower(),
        )
    else:
        med_tr = tr.get("median_transfer_ratio")
        pos_rate = float(tr.get("untouched_positive_rate", 0.0))
        lie = bool(tr.get("lie_detector_alert"))
        rc_tr = []
        if tr.get("source_metric_non_positive"):
            rc_tr.append("CROSS_DOMAIN_SOURCE_NON_POSITIVE")
        if lie:
            sig_tr = "contradicts"
            rc_tr.append("CROSS_DOMAIN_LIE_DETECTOR")
        elif tr["status"] == "ok" and _is_finite(med_tr) and float(med_tr) >= 0.50:
            sig_tr = "supports"
        else:
            sig_tr = "inconclusive"
            if _is_finite(med_tr) and float(med_tr) < 0.50:
                rc_tr.append("CROSS_DOMAIN_WEAK")
        if tr["status"] == "partial":
            rc_tr.append("MISSING_UNTOUCHED_DOMAINS")
        ev_tr = "confirmatory" if (tr["status"] == "ok" and int(tr.get("untouched_count", 0)) >= 2) else "exploratory"
        checks["L6.cross_domain_transfer"] = make_check(
            claim="strategy_transfers_to_untouched_domains",
            signal=sig_tr,
            coverage=make_coverage(
                "full" if tr["status"] == "ok" else "partial",
                used=int(tr.get("untouched_count", 0)),
                eligible=int(tr.get("target_domain_count", 0)),
                unit="target_domains",
            ),
            evidence=ev_tr,
            estimate={
                "source_metric": tr.get("source_metric"),
                "median_transfer_ratio": med_tr,
                "untouched_positive_rate": pos_rate,
                "untouched_beat_baseline_rate": tr.get("untouched_beat_baseline_rate"),
                "lie_detector_alert": lie,
            },
            reason_codes=list(dict.fromkeys(rc_tr)),
            definition_ref="L6.cross_domain_transfer",
            detail_ref="details/L6.json",
            parameters=tr_params,
            finding=(
                f"tr={float(med_tr):.2f},pos={pos_rate:.2f}"
                if _is_finite(med_tr)
                else "src_nonpos"
            ),
        )

    return checks


def compact_layers_for_report(layers: dict[str, Any]) -> dict[str, Any]:
    """Produce lean layer summaries for report.json (heavy tables stay in details/L1..L6.json)."""
    out: dict[str, Any] = {}
    for key, val in layers.items():
        if not isinstance(val, dict):
            out[key] = val
            continue
        sec = dict(val)
        if key == "layer2_temporal_consistency" and isinstance(sec.get("rolling_subperiods"), dict):
            rs = dict(sec["rolling_subperiods"])
            rs.pop("windows", None)
            sec["rolling_subperiods"] = rs
        elif key == "layer3_outlier_jackknife" and isinstance(sec.get("lopo"), dict):
            lp = dict(sec["lopo"])
            lp.pop("details", None)
            lp.pop("per_period_delta_log", None)
            sec["lopo"] = lp
        elif key == "layer4_multiple_testing":
            if isinstance(sec.get("cscv_pbo"), dict):
                c = dict(sec["cscv_pbo"])
                c.pop("per_trial", None)
                c.pop("active_strategies", None)
                sec["cscv_pbo"] = c
            if isinstance(sec.get("cscv_pbo_abs"), dict):
                ca = dict(sec["cscv_pbo_abs"])
                ca.pop("per_trial", None)
                ca.pop("active_strategies", None)
                sec["cscv_pbo_abs"] = ca
            if isinstance(sec.get("hansen_spa_excess"), dict):
                s = dict(sec["hansen_spa_excess"])
                s.pop("t_hac_by_trial", None)
                s.pop("p_adj_by_trial", None)
                sec["hansen_spa_excess"] = s
            if isinstance(sec.get("hansen_spa_abs"), dict):
                sa = dict(sec["hansen_spa_abs"])
                sa.pop("t_hac_by_trial", None)
                sa.pop("p_adj_by_trial", None)
                sec["hansen_spa_abs"] = sa
            if isinstance(sec.get("n_eff_excess"), dict):
                ne = dict(sec["n_eff_excess"])
                ne.pop("active_indices", None)
                ne.pop("degenerate_indices", None)
                sec["n_eff_excess"] = ne
            if isinstance(sec.get("n_eff_abs"), dict):
                nea = dict(sec["n_eff_abs"])
                nea.pop("active_indices", None)
                nea.pop("degenerate_indices", None)
                sec["n_eff_abs"] = nea
            sec.pop("active_trials_abs", None)
            sec.pop("active_trials_excess", None)
        elif key == "layer6_friction_and_transfer":
            if isinstance(sec.get("friction_stress"), dict):
                fr = dict(sec["friction_stress"])
                fr.pop("rows", None)
                sec["friction_stress"] = fr
            if isinstance(sec.get("cross_domain_transfer"), dict):
                tr = dict(sec["cross_domain_transfer"])
                tr.pop("per_domain", None)
                sec["cross_domain_transfer"] = tr
        out[key] = sec
    return out


def build_exception_groups(checks: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Group all non-trivial reason codes across checks so brief.json never silently drops issues."""
    grouped: dict[str, dict[str, Any]] = {}
    for cid, chk in checks.items():
        sig = chk["status"]["signal"]
        cov = chk["coverage"]["state"]
        if sig == "supports" and cov == "full" and not chk.get("reason_codes"):
            continue
        codes = chk.get("reason_codes") or []
        for code in codes:
            if code not in grouped:
                grouped[code] = {
                    "code": code,
                    "count": 0,
                    "examples": [],
                    "detail_ref": chk.get("detail_ref"),
                }
            grouped[code]["count"] += 1
            if len(grouped[code]["examples"]) < 3:
                grouped[code]["examples"].append(cid)
    return sorted(grouped.values(), key=lambda g: (-g["count"], g["code"]))


def assemble_audit_bundle(
    *,
    config: dict[str, Any],
    layers: dict[str, Any],
    candidate: str,
    baseline_label: str,
    profile: str,
    include_definitions: bool,
    inputs_provenance: list[dict[str, Any]],
    period_normalization: dict[str, Any] | None,
    available_artifacts: dict[str, str],
    extra_assumptions: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble v2 report, compact brief, handoff, provenance, resolved_config, and details."""
    tool_version = defs_mod.get_tool_version()
    generated_at = utc_now_iso()
    prov_cfg = config.get("provenance") or {}

    dataset_hash = prov_cfg.get("dataset_hash") or build_dataset_hash(inputs_provenance)
    config_hash = sha256_payload({"config": config, "profile": profile})
    definitions_hash = defs_mod.definitions_catalog_hash()
    run_id = prov_cfg.get("run_id") or generate_run_id(
        {
            "tool": "ethan-audit",
            "dataset_hash": dataset_hash,
            "config_hash": config_hash,
            "candidate": candidate,
            "baseline": baseline_label,
        },
        generated_at_utc=generated_at,
    )

    holdout_status = str(prov_cfg.get("holdout_status") or "unknown")
    trial_count = prov_cfg.get("trial_count")
    strategy_version = prov_cfg.get("strategy_version")
    parent_run_id = prov_cfg.get("parent_run_id")
    time_basis = prov_cfg.get("time_basis") or (
        "period_label" if "period_returns" in config["inputs"] else None
    )
    closed_trade_ledger = prov_cfg.get("closed_trade_ledger")

    pr_spec = config["inputs"].get("period_returns") or {}
    tc_spec = config["inputs"].get("trade_cycles") or {}
    return_unit = pr_spec.get("return_unit") or tc_spec.get("return_unit")

    assumptions: dict[str, Any] = {
        "return_type": pr_spec.get("return_type"),
        "return_unit": return_unit,
        "periods_per_year": config["analysis"]["periods_per_year"],
        "holdout_status": holdout_status,
        "trial_count": trial_count,
        "time_basis": time_basis,
        "pairing_policy": tc_spec.get("pairing_policy") if tc_spec else None,
        "purge_bars": config["analysis"]["purge_bars"],
        "cscv_blocks": config["analysis"]["cscv_blocks"],
        "bootstrap_samples": config["analysis"]["bootstrap_samples"],
        **(extra_assumptions or {}),
    }

    provenance = build_provenance(
        run_id=run_id,
        parent_run_id=parent_run_id,
        tool="ethan-audit",
        tool_version=tool_version,
        strategy_version=strategy_version,
        dataset_hash=dataset_hash,
        config_hash=config_hash,
        method_version="audit-3",
        definitions_hash=definitions_hash,
        profile=profile,
        seed=int(config["analysis"]["seed"]),
        inputs=inputs_provenance,
        assumptions=assumptions,
        generated_at_utc=generated_at,
    )

    checks = build_v2_checks(layers, config, profile=profile)
    exception_groups = build_exception_groups(checks)

    # Determine handoff to ethan-diagnose / ask-ethan / ready
    contradicted_ids = [cid for cid, c in checks.items() if c["status"]["signal"] == "contradicts"]
    unavailable_ids = [cid for cid, c in checks.items() if c["coverage"]["state"] == "unavailable"]
    hypotheses: list[dict[str, Any]] = []
    for cid in contradicted_ids:
        hypotheses.append({
            "id": f"R-{cid}",
            "source_checks": [cid],
            "claim": checks[cid]["claim"],
            "reason_codes": checks[cid]["reason_codes"],
            "required_test": "trade_loss_forensics",
        })

    artifacts = dict(available_artifacts)
    if closed_trade_ledger:
        artifacts["closed_trade_ledger"] = str(closed_trade_ledger)

    blockers: list[str] = []
    required_artifacts: list[str] = []
    if contradicted_ids:
        target: str | None = "ethan-diagnose"
        if closed_trade_ledger or "trade_cycles" in artifacts:
            h_state = "ready"
        else:
            h_state = "needs_data"
            required_artifacts.append("closed_trade_ledger")
            blockers.append("MISSING_CLOSED_TRADE_LEDGER")
    elif len(unavailable_ids) == len(checks):
        target = None
        h_state = "needs_data"
        blockers.append("ALL_CHECKS_UNAVAILABLE")
    else:
        target = None
        if holdout_status == "touched":
            blockers.append("HOLDOUT_ALREADY_TOUCHED")
        if checks.get("L4.dsr", {}).get("estimate", {}).get("claim_scope") == "observed_pool_only":
            blockers.append("UNKNOWN_HISTORICAL_TRIAL_COUNT")
        h_state = "needs_data" if blockers else "ready"

    flags = layers["layer4_multiple_testing"].get("reason_codes", [])
    guard_flags = [flag for flag in flags if flag in (
        "PURE_LEVERAGE_REPLICA", "VOLATILITY_UP_NO_SHARPE_GAIN", "PBO_DILUTED_BY_WEAK_POOL",
        "SINGULAR_SHARPE_PAIR", "ZERO_VOLATILITY")]
    if guard_flags:
        blockers.extend(guard_flags)
        h_state = "needs_data"
    handoff = build_handoff(
        source="ethan-audit",
        target=target,
        state=h_state,
        run_id=run_id,
        strategy_version=strategy_version,
        dataset_hash=dataset_hash,
        candidate=candidate,
        baseline=baseline_label,
        return_unit=return_unit,
        time_basis=time_basis,
        trial_count=trial_count,
        holdout_status=holdout_status,
        hypotheses=hypotheses,
        available_artifacts=artifacts,
        required_artifacts=required_artifacts,
        blockers=blockers,
    )

    next_actions: list[str] = ["review_paired_risk_and_pool"] if guard_flags else []
    if contradicted_ids:
        next_actions.append("inspect_risk_checks_with_show")
        if closed_trade_ledger or "trade_cycles" in artifacts:
            next_actions.append("handoff_to_ethan_diagnose")
        else:
            next_actions.append("export_closed_trade_ledger_for_diagnose")
    if holdout_status == "touched":
        next_actions.append("collect_untouched_holdout")
    if "UNKNOWN_HISTORICAL_TRIAL_COUNT" in blockers:
        next_actions.append("provide_cumulative_trial_count")
    if unavailable_ids and len(unavailable_ids) < len(checks):
        next_actions.append("supply_missing_layer_tables_if_needed")
    if not next_actions:
        next_actions.append("proceed_to_external_live_readiness_review")

    brief = build_brief(
        tool="ethan-audit",
        run_id=run_id,
        profile=profile,
        checks=checks,
        exception_groups=exception_groups,
        next_actions=next_actions,
        handoff=handoff,
        more_count=0,
        more_cursor=None,
    )

    compact_layers = compact_layers_for_report(layers)
    report: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "tool": "ethan-audit",
        "tool_version": tool_version,
        "run_id": run_id,
        "generated_at": generated_at,
        "profile": profile,
        "meta": {
            "tool": "ethan-audit",
            "tool_version": tool_version,
            "project": config["project"]["name"],
            "candidate": candidate,
            "baseline": baseline_label,
            "period_return_normalization": period_normalization,
        },
        "provenance": provenance,
        "checks": checks,
        "layers": compact_layers,
        "handoff": handoff,
    }

    definitions_snapshot: dict[str, Any] | None = None
    if include_definitions:
        report["definitions"] = defs_mod.build_definitions(config)
        report["definition_metadata"] = defs_mod.build_definition_metadata(config)
        definitions_snapshot = defs_mod.build_definitions_snapshot(config)

    details = {
        "L1": sanitize_json(layers["layer1_compounding_edge"]),
        "L2": sanitize_json(layers["layer2_temporal_consistency"]),
        "L3": sanitize_json(layers["layer3_outlier_jackknife"]),
        "L4": sanitize_json(layers["layer4_multiple_testing"]),
        "L5": sanitize_json(layers["layer5_parameter_plateau"]),
        "L6": sanitize_json(layers["layer6_friction_and_transfer"]),
    }

    resolved_config = sanitize_json({
        "tool": "ethan-audit",
        "tool_version": tool_version,
        "profile": profile,
        "config_hash": config_hash,
        "candidate": candidate,
        "baseline": baseline_label,
        "config": config,
    })

    return {
        "report": sanitize_json(report),
        "brief": brief,
        "handoff": handoff,
        "provenance": provenance,
        "resolved_config": resolved_config,
        "details": details,
        "definitions_snapshot": sanitize_json(definitions_snapshot) if definitions_snapshot is not None else None,
    }
