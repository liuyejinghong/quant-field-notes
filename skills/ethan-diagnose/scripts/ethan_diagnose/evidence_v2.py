"""v2 evidence checks, grouped exceptions, handoff, provenance, and Agent decision brief builder for ethan-diagnose."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .contract import (
    SCHEMA_VERSION,
    build_brief,
    build_dataset_hash,
    build_handoff,
    build_provenance,
    generate_run_id,
    make_check,
    make_coverage,
    sha256_file,
    sha256_payload,
    utc_now_iso,
)
from .records import resolve_data_path
from .reporting_defs import get_definitions_hash

METHOD_VERSION = "diagnose-3"


def collect_input_provenance(config: dict[str, Any], base_dir: Path, row_counts: dict[str, int | None]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for role, sec in sorted(config.get("inputs", {}).items()):
        raw_file = sec.get("file")
        if not raw_file:
            continue
        p = resolve_data_path(raw_file, base_dir)
        items.append(
            {
                "role": role,
                "path": str(raw_file),
                "sha256": sha256_file(p),
                "rows": row_counts.get(role),
            }
        )
    return items


def build_v2_checks(
    *,
    config: dict[str, Any],
    hyg: dict[str, Any],
    eco: dict[str, Any],
    rec: dict[str, Any],
    m1: dict[str, Any],
    m2: dict[str, Any],
    m3: dict[str, Any],
    m4: dict[str, Any],
    m5: dict[str, Any],
    m6: dict[str, Any],
    m7: dict[str, Any],
    total_trades: int,
) -> tuple[dict[str, dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Build all 10 atomic v2 checks, grouped exceptions, and testable strategy hypotheses."""
    analysis = config["analysis"]
    thresholds = config["thresholds"]
    hyg_cfg = config.get("hygiene", {})
    rec_cfg = config.get("reconciliation", {})
    rep_cfg = config.get("report", {})

    checks: dict[str, dict[str, Any]] = {}
    exception_groups: list[dict[str, Any]] = []
    hypotheses: list[dict[str, Any]] = []

    # M0a Hygiene
    raw_n = int(hyg.get("raw_trade_count", 0))
    inc_n = int(hyg.get("included_trade_count", 0))
    exc_n = int(hyg.get("excluded_trade_count", 0))
    if raw_n == 0:
        checks["M0a.hygiene"] = make_check(
            claim="ledger_hygiene_clean",
            signal=None,
            coverage=make_coverage("unavailable", used=0, eligible=0, unit="trades"),
            evidence="none",
            reason_codes=["NO_TRADES"],
            definition_ref="M0a.hygiene",
            detail_ref="details/M0.json",
            finding="no_trades",
        )
    else:
        cov_s = "full" if exc_n == 0 else "partial"
        sig_m0a = "contradicts" if hyg["status"] == "warning" else ("inconclusive" if hyg["status"] == "caution" else "supports")
        rc_m0a: list[str] = []
        if inc_n == 0:
            rc_m0a.append("ALL_TRADES_EXCLUDED")
        elif exc_n > 0:
            rc_m0a.append("NON_STRATEGY_TRADES_EXCLUDED")
        else:
            rc_m0a.append("LEDGER_CLEAN")
        checks["M0a.hygiene"] = make_check(
            claim="ledger_hygiene_clean",
            signal=sig_m0a,
            coverage=make_coverage(cov_s, used=inc_n, eligible=raw_n, unit="trades"),
            evidence="confirmatory",
            estimate={"excluded_count": exc_n, "excluded_share": hyg.get("excluded_share", 0.0)},
            reason_codes=rc_m0a,
            definition_ref="M0a.hygiene",
            detail_ref="details/M0.json",
            parameters={"missing_policy": hyg.get("missing_policy", "keep"), "rules": len(hyg_cfg.get("exclude_if") or [])},
            action="audit_excluded_trades" if exc_n > 0 else "none",
            finding=f"excl={exc_n}/{raw_n}" if exc_n > 0 else f"clean={inc_n}",
        )

    # M0b Economics
    if eco.get("status") == "unavailable":
        checks["M0b.economics"] = make_check(
            claim="accounting_and_economics_healthy",
            signal=None,
            coverage=make_coverage("unavailable", used=0, eligible=total_trades, unit="trades"),
            evidence="none",
            reason_codes=["NO_INCLUDED_TRADES"],
            definition_ref="M0b.economics",
            detail_ref="details/M0.json",
            finding="unavailable",
        )
    else:
        cons = eco.get("accounting_conservation") or {}
        amt_c = eco.get("amount_components") or {}
        nw = eco.get("notional_vs_equal_weight") or {}
        ff = eco.get("friction_flipped_to_loss") or {}
        has_cons_fail = cons.get("status") == "warning" or (cons.get("notional_return_mismatch_count", 0) > 0)
        rc_m0b: list[str] = []
        if cons.get("status") == "warning":
            rc_m0b.append("ACCOUNTING_CONSERVATION_MISMATCH")
            exception_groups.append(
                {
                    "code": "ACCOUNTING_CONSERVATION_MISMATCH",
                    "count": int(cons.get("mismatch_count", 0)) + int(cons.get("return_mismatch_count", 0)),
                    "examples": list(cons.get("mismatch_trade_ids") or [])[:3],
                    "detail_ref": "details/M0.json",
                }
            )
        if cons.get("notional_return_mismatch_count", 0) > 0:
            rc_m0b.append("RETURN_BASIS_MISMATCH")
        if amt_c.get("partial_available"):
            rc_m0b.append("PARTIAL_AMOUNT_COVERAGE")
        if amt_c.get("mixed_currencies"):
            rc_m0b.append("MIXED_CURRENCIES")
        if ff.get("count", 0) > 0 and ff.get("rate") is not None and ff["rate"] >= 0.10:
            rc_m0b.append("HIGH_FRICTION_FLIP_RATE")
        if nw.get("available") and nw.get("sizing_drag_bps_per_trade", 0.0) <= -30.0:
            rc_m0b.append("SEVERE_SIZING_DRAG")
        if not rc_m0b:
            rc_m0b.append("ECONOMICS_HEALTHY")

        cov_m0b_state = "partial" if (amt_c.get("partial_available") or amt_c.get("mixed_currencies")) else "full"
        sig_m0b = "contradicts" if (has_cons_fail or eco["status"] == "warning") else ("inconclusive" if eco["status"] == "caution" else "supports")
        ev_m0b = "confirmatory" if (cons.get("checked_count", 0) > 0 or cons.get("return_checked_count", 0) > 0) else "descriptive"
        checks["M0b.economics"] = make_check(
            claim="accounting_and_economics_healthy",
            signal=sig_m0b,
            coverage=make_coverage(cov_m0b_state, used=total_trades, eligible=total_trades, unit="trades"),
            evidence=ev_m0b,
            estimate={
                "headline_win_rate": eco.get("headline_win_rate"),
                "substantive_win_rate": eco.get("substantive_win_rate"),
                "friction_flip_count": ff.get("count"),
                "sizing_drag_bps": nw.get("sizing_drag_bps_per_trade") if nw.get("available") else None,
            },
            reason_codes=rc_m0b,
            definition_ref="M0b.economics",
            detail_ref="details/M0.json",
            parameters={"breakeven_win_cap_pct": analysis["breakeven_win_cap_pct"]},
            action="fix_accounting_or_fees" if sig_m0b == "contradicts" else "none",
            finding=(
                f"subWR={eco['substantive_win_rate']*100:.1f}% ff={ff.get('count',0)}"
                + (" cons_err" if has_cons_fail else "")
            ),
        )

    # M0c Reconciliation
    if rec.get("status") == "unavailable":
        checks["M0c.reconciliation"] = make_check(
            claim="live_matches_reference_execution",
            signal=None,
            coverage=make_coverage("unavailable", used=0, eligible=total_trades, unit="trades"),
            evidence="none",
            reason_codes=["NO_REFERENCE_TRADES"],
            definition_ref="M0c.reconciliation",
            detail_ref="details/M0.json",
            action="provide_reference_ledger",
            finding="no_reference",
        )
    else:
        mcnt = int(rec.get("matched_count", 0))
        lcnt = int(rec.get("live_included_count", 0))
        cov_m0c = "full" if (rec.get("live_match_rate", 0.0) >= 0.999 and rec.get("reference_coverage_rate", 0.0) >= 0.999) else "partial"
        sig_m0c = "contradicts" if rec["status"] == "warning" else ("inconclusive" if rec["status"] == "caution" else "supports")
        ev_m0c = "confirmatory" if rec.get("matching_solver") == "exact_mcmf" else "exploratory"
        rc_m0c: list[str] = []
        if rec.get("matching_solver") != "exact_mcmf":
            rc_m0c.append("APPROXIMATE_MATCHING_SOLVER")
        if min(rec.get("live_match_rate", 0.0), rec.get("reference_coverage_rate", 0.0)) < 0.80:
            rc_m0c.append("LOW_RECONCILIATION_COVERAGE")
        gap_bps = (rec.get("matched_execution_gap") or {}).get("mean_ret_gap_bps")
        if gap_bps is not None and gap_bps < -8.0:
            rc_m0c.append("NEGATIVE_EXECUTION_SHORTFALL")
        if not rc_m0c:
            rc_m0c.append("EXECUTION_ALIGNED")
        checks["M0c.reconciliation"] = make_check(
            claim="live_matches_reference_execution",
            signal=sig_m0c,
            coverage=make_coverage(cov_m0c, used=mcnt, eligible=lcnt, unit="trades"),
            evidence=ev_m0c,
            estimate={
                "live_match_rate": rec.get("live_match_rate"),
                "reference_coverage_rate": rec.get("reference_coverage_rate"),
                "mean_ret_gap_bps": gap_bps,
                "matched_net_return_gap": rec.get("matched_net_return_gap"),
            },
            reason_codes=rc_m0c,
            definition_ref="M0c.reconciliation",
            detail_ref="details/M0.json",
            parameters={"entry_window_seconds": rec_cfg.get("entry_window_seconds", 3600.0)},
            action="fix_execution_divergence" if sig_m0c == "contradicts" else "none",
            finding=f"match={mcnt}/{lcnt} gap={gap_bps}bps",
        )

    # M1 MAE/MFE
    if m1.get("status") == "unavailable":
        checks["M1.mae_mfe"] = make_check(
            claim="elevated_instant_adverse_or_wick_loss",
            signal=None,
            coverage=make_coverage("unavailable", used=0, eligible=total_trades, unit="trades"),
            evidence="none",
            reason_codes=["OHLCV_FINE_OR_EXCURSION_MISSING"],
            definition_ref="M1.mae_mfe",
            detail_ref="details/M1.json",
            action="provide_ohlcv_fine_or_mae_mfe",
            finding="unavailable",
        )
    else:
        comp_n = int(m1.get("computed_trades", 0))
        tot_n = int(m1.get("total_trades", total_trades))
        cov_m1 = "full" if (m1.get("coverage_rate", 0.0) >= 0.999 and m1.get("loser_coverage_rate", 1.0) >= 0.999) else "partial"
        tx = m1.get("taxonomy") or {}
        inst_s = tx.get("instant_adverse", {}).get("loss_share", 0.0) if tx else 0.0
        wick_s = tx.get("wick_sweep_stop", {}).get("loss_share", 0.0) if tx else 0.0
        sig_m1 = "supports" if m1["status"] == "warning" else ("inconclusive" if m1["status"] == "caution" else "contradicts")
        rc_m1: list[str] = []
        if inst_s >= thresholds["instant_adverse_caution"]:
            rc_m1.append("HIGH_INSTANT_ADVERSE_SHARE")
        if wick_s >= thresholds["wick_loss_share_caution"]:
            rc_m1.append("HIGH_WICK_SWEEP_SHARE")
        if cov_m1 == "partial":
            rc_m1.append("PARTIAL_EXCURSION_COVERAGE")
            excl_ws = m1.get("excluded_by_window_status") or {}
            excl_tot = sum(int(v) for v in excl_ws.values())
            if excl_tot > 0:
                exception_groups.append(
                    {
                        "code": "M1_WINDOW_EXCLUDED",
                        "count": excl_tot,
                        "examples": [f"{k}={v}" for k, v in excl_ws.items() if v > 0][:3],
                        "detail_ref": "details/M1.json",
                    }
                )
        if not rc_m1:
            rc_m1.append("EXCURSION_BALANCED")
        checks["M1.mae_mfe"] = make_check(
            claim="elevated_instant_adverse_or_wick_loss",
            signal=sig_m1,
            coverage=make_coverage(cov_m1, used=comp_n, eligible=tot_n, unit="trades"),
            evidence="descriptive",
            estimate={"losing_trades": m1.get("losing_trades"), "instant_adverse_share": inst_s, "wick_sweep_share": wick_s},
            reason_codes=rc_m1,
            definition_ref="M1.mae_mfe",
            detail_ref="details/M1.json",
            parameters={
                "instant_adverse_mfe_pct": analysis["instant_adverse_mfe_pct"],
                "friction_loss_cap_pct": analysis["friction_loss_cap_pct"],
            },
            finding=f"inst={inst_s*100:.0f}% wick={wick_s*100:.0f}%",
        )

    # M2 Edge Ratio
    if m2.get("status") == "unavailable":
        checks["M2.edge_ratio"] = make_check(
            claim="positive_raw_entry_edge",
            signal=None,
            coverage=make_coverage("unavailable", used=0, eligible=total_trades, unit="trades"),
            evidence="none",
            reason_codes=["OHLCV_OR_HORIZON_UNAVAILABLE"],
            definition_ref="M2.edge_ratio",
            detail_ref="details/M2.json",
            action="provide_ohlcv_bars",
            finding="unavailable",
        )
    else:
        comp_map = m2.get("computed_trades_by_horizon") or {}
        cens_map = m2.get("censored_trades_by_horizon") or {}
        gap_map = m2.get("internal_gap_by_horizon") or {}
        min_comp = min(comp_map.values(), default=0)
        has_cens = any(v > 0 for v in cens_map.values()) or any(v > 0 for v in gap_map.values())
        cov_m2 = "partial" if (has_cens or min_comp < total_trades) else "full"
        sig_m2 = "contradicts" if m2["status"] == "warning" else ("inconclusive" if m2["status"] == "caution" else "supports")
        adv_rules = list(m2.get("adverse_entry_rules") or [])
        rc_m2: list[str] = []
        if m2["status"] == "warning":
            rc_m2.append("OVERALL_EDGE_RATIO_BELOW_THRESHOLD")
        if adv_rules:
            rc_m2.append("ADVERSE_ENTRY_RULES_DETECTED")
            hypotheses.append(
                {
                    "id": f"H{len(hypotheses)+1:02d}",
                    "source_checks": ["M2.edge_ratio"],
                    "claim": f"review_or_filter_adverse_rules:{','.join(adv_rules[:3])}",
                    "required_test": "state_machine_backtest",
                }
            )
        if cov_m2 == "partial":
            rc_m2.append("PARTIAL_HORIZON_COVERAGE")
        if not rc_m2:
            rc_m2.append("ENTRY_EDGE_POSITIVE")
        ers = m2.get("overall_raw_edge_ratio") or {}
        first_er = next(((k, v) for k, v in ers.items() if v is not None), None)
        er_s = f"{first_er[0]}={first_er[1]:.2f}" if first_er else "n/a"
        checks["M2.edge_ratio"] = make_check(
            claim="positive_raw_entry_edge",
            signal=sig_m2,
            coverage=make_coverage(cov_m2, used=min_comp, eligible=total_trades, unit="trades"),
            evidence="descriptive",
            estimate={
                "overall_raw_edge_ratio": ers,
                "adverse_entry_rules": adv_rules,
                "computed_by_horizon": comp_map,
                "censored_by_horizon": cens_map,
            },
            reason_codes=rc_m2,
            definition_ref="M2.edge_ratio",
            detail_ref="details/M2.json",
            parameters={
                "edge_ratio_warning": thresholds["edge_ratio_warning"],
                "horizons_hours": analysis["edge_horizons_hours"],
                "min_rule_trades": analysis["min_rule_trades"],
            },
            action="test_rule_changes_in_backtester" if adv_rules else "none",
            finding=f"{er_s} adv={','.join(adv_rules[:2]) or 'none'}",
        )

    # M3 Wick Sweep
    if m3.get("status") == "unavailable":
        checks["M3.wick_sweep"] = make_check(
            claim="elevated_stop_wick_reclaim",
            signal=None,
            coverage=make_coverage("unavailable", used=0, eligible=int(m3.get("candidate_stop_losses", 0)), unit="stop_losses"),
            evidence="none",
            reason_codes=["NO_ANCHOR_OR_ALIGNED_STOPS"],
            definition_ref="M3.wick_sweep",
            detail_ref="details/M3.json",
            action="provide_ohlcv_anchor_and_stop_levels",
            finding="unavailable",
        )
    else:
        aud_n = int(m3.get("audited_stop_losses", 0))
        cand_n = int(m3.get("candidate_stop_losses", 0))
        cov_m3 = "full" if (aud_n == cand_n and m3.get("unaligned_stop_losses", 0) == 0) else "partial"
        sig_m3 = "supports" if m3["status"] == "warning" else ("inconclusive" if m3["status"] == "caution" else "contradicts")
        rc_m3 = ["HIGH_WICK_RECLAIM_RATE"] if m3["status"] == "warning" else (["MODERATE_WICK_RECLAIM_RATE"] if m3["status"] == "caution" else ["LOW_WICK_RECLAIM_RATE"])
        if m3["status"] in ("warning", "caution"):
            hypotheses.append(
                {
                    "id": f"H{len(hypotheses)+1:02d}",
                    "source_checks": ["M3.wick_sweep"],
                    "claim": "close_confirmed_or_buffered_stop_improves_net_expectancy",
                    "required_test": "state_machine_backtest",
                }
            )
        checks["M3.wick_sweep"] = make_check(
            claim="elevated_stop_wick_reclaim",
            signal=sig_m3,
            coverage=make_coverage(cov_m3, used=aud_n, eligible=cand_n, unit="stop_losses"),
            evidence="descriptive",
            estimate={
                "wick_reclaim_rate": m3.get("wick_reclaim_rate"),
                "reclaimed_rebound_to_tp_rate": m3.get("reclaimed_rebound_to_tp_rate"),
                "true_breakout_extra_loss_pct": m3.get("true_breakout_extra_loss_pct"),
            },
            reason_codes=rc_m3,
            definition_ref="M3.wick_sweep",
            detail_ref="details/M3.json",
            parameters={
                "wick_reclaim_warning": thresholds["wick_reclaim_warning"],
                "post_exit_horizons_hours": analysis.get("post_exit_horizons_hours"),
            },
            action="test_stop_mechanics_in_backtester" if m3["status"] != "clear" else "none",
            finding=f"reclaim={m3['wick_reclaim_rate']*100:.0f}% n={aud_n}/{cand_n}",
        )

    # M4 Loss Clustering
    if m4.get("status") in ("unavailable", "insufficient_sample"):
        checks["M4.loss_clustering"] = make_check(
            claim="non_random_loss_clustering",
            signal=None,
            coverage=make_coverage("unavailable", used=0, eligible=total_trades, unit="trades"),
            evidence="none",
            reason_codes=["RUNS_TEST_UNAVAILABLE"],
            definition_ref="M4.loss_clustering",
            detail_ref="details/M4.json",
            finding="unavailable",
        )
    else:
        sig_m4 = "supports" if m4.get("significant_loss_clustering") else "inconclusive"
        rc_m4 = ["SIGNIFICANT_LOSS_CLUSTERING"] if m4.get("significant_loss_clustering") else ["NO_SIGNIFICANT_CLUSTERING"]
        rt = m4.get("overall_runs_test") or {}
        d_eff = (m4.get("conditional_effects") or {}).get("prior_closed_losses>=2") or {}
        checks["M4.loss_clustering"] = make_check(
            claim="non_random_loss_clustering",
            signal=sig_m4,
            coverage=make_coverage("full", used=total_trades, eligible=total_trades, unit="trades"),
            evidence="exploratory",
            estimate={
                "p_lower_holm": rt.get("p_lower_holm", rt.get("p_lower")),
                "method": rt.get("method"),
                "significant_domains": m4.get("significant_domains", []),
                "delta_ge2_mean_diff": d_eff.get("mean_difference"),
                "delta_ge2_ci95": d_eff.get("ci95"),
            },
            reason_codes=rc_m4,
            definition_ref="M4.loss_clustering",
            detail_ref="details/M4.json",
            parameters={"runs_p_warning": thresholds["runs_p_warning"], "m4_pool_domains": analysis["m4_pool_domains"]},
            action="test_external_cooldown_counterfactual" if sig_m4 == "supports" else "none",
            finding=f"sig={bool(m4.get('significant_loss_clustering'))} pH={rt.get('p_lower_holm', rt.get('p_lower'))}",
        )

    # M5 Whipsaw
    if m5.get("status") in ("unavailable", "insufficient_sample"):
        checks["M5.whipsaw"] = make_check(
            claim="elevated_reverse_whipsaw_double_hit",
            signal=None,
            coverage=make_coverage("unavailable", used=0, eligible=int(m5.get("reverse_losing_exits", 0)), unit="reverse_exits"),
            evidence="none",
            reason_codes=["EXIT_REASON_OR_PAIR_UNAVAILABLE"],
            definition_ref="M5.whipsaw",
            detail_ref="details/M5.json",
            finding="unavailable",
        )
    else:
        rev_n = int(m5.get("reverse_losing_exits", 0))
        pair_n = int(m5.get("paired_opposite_entries", 0))
        dh_rate = m5.get("double_hit_rate")
        cov_m5 = "full" if (m5.get("exit_reason_coverage", 1.0) >= 0.999 and m5.get("end_censored_reverses", 0) == 0 and m5.get("overlapping_ambiguity_count", 0) == 0) else "partial"
        if m5["status"] == "warning":
            sig_m5 = "supports"
            rc_m5 = ["HIGH_WHIPSAW_DOUBLE_HIT"]
            hypotheses.append(
                {
                    "id": f"H{len(hypotheses)+1:02d}",
                    "source_checks": ["M5.whipsaw"],
                    "claim": "filter_or_delay_toxic_reverse_pairs",
                    "required_test": "state_machine_backtest",
                }
            )
        elif m5["status"] == "caution" or dh_rate is None:
            sig_m5 = "inconclusive"
            rc_m5 = ["MODERATE_WHIPSAW_OR_ZERO_PAIRS"]
        else:
            sig_m5 = "contradicts"
            rc_m5 = ["LOW_WHIPSAW_RATE"]
        checks["M5.whipsaw"] = make_check(
            claim="elevated_reverse_whipsaw_double_hit",
            signal=sig_m5,
            coverage=make_coverage(cov_m5, used=pair_n, eligible=max(rev_n, pair_n), unit="reverse_exits"),
            evidence="descriptive",
            estimate={
                "double_hit_rate": dh_rate,
                "pair_loss_sum": m5.get("pair_loss_sum"),
                "unique_trade_loss_sum": m5.get("unique_trade_loss_sum"),
                "overlap_trade_count": m5.get("overlap_trade_count"),
            },
            reason_codes=rc_m5,
            definition_ref="M5.whipsaw",
            detail_ref="details/M5.json",
            parameters={"whipsaw_double_hit_warning": thresholds["whipsaw_double_hit_warning"]},
            action="test_reverse_rules_in_backtester" if sig_m5 == "supports" else "none",
            finding=f"dh={dh_rate*100:.0f}%({pair_n})" if dh_rate is not None else "no_pairs",
        )

    # M6 Meta-Labeling
    unavail_m6 = {"unavailable", "unverified_causality", "no_usable_features", "insufficient_sample", "insufficient_oof"}
    if m6.get("status") in unavail_m6:
        rc_m6_u = [str(m6.get("status", "unavailable")).upper()]
        checks["M6.meta_labeling"] = make_check(
            claim="directional_pre_entry_predictive_edge",
            signal=None,
            coverage=make_coverage("unavailable", used=0, eligible=total_trades, unit="trades"),
            evidence="none",
            reason_codes=rc_m6_u,
            definition_ref="M6.meta_labeling",
            detail_ref="details/M6.json",
            action="provide_timestamped_features" if m6.get("status") in ("unavailable", "unverified_causality") else "collect_more_samples",
            finding=str(m6.get("status", "unavailable")),
        )
    else:
        conf_f = list(m6.get("confirmatory_features") or [])
        val_f = list(m6.get("validated_features") or [])
        oof_n = int(m6.get("purged_cv_oof_n", 0))
        prim_n = int(m6.get("primary_trades", total_trades))
        cov_m6 = "partial" if (m6["status"] == "insufficient_replication" or m6.get("purged_cv_folds_skipped", 0) > 0 or m6.get("usable_trades", 0) < total_trades) else "full"
        if conf_f:
            sig_m6 = "supports"
            ev_m6 = "confirmatory"
            rc_m6 = ["CONFIRMATORY_FEATURE_REPLICATED"]
            hypotheses.append(
                {
                    "id": f"H{len(hypotheses)+1:02d}",
                    "source_checks": ["M6.meta_labeling"],
                    "claim": f"pre_entry_feature_edge:{','.join(conf_f[:3])}",
                    "required_test": "state_machine_backtest",
                }
            )
        elif val_f:
            sig_m6 = "supports"
            ev_m6 = "exploratory"
            rc_m6 = ["EXPLORATORY_STATIC_CAUSALITY_ONLY"]
        else:
            sig_m6 = "inconclusive"
            ev_m6 = "exploratory"
            rc_m6 = ["INSUFFICIENT_REPLICATION_SLICES"] if m6["status"] == "insufficient_replication" else ["NO_CONFIRMATORY_MONOTONIC_EDGE"]

        # Group non-confirmatory features with CI crossing 0.5 into exception_groups (zero silent drops)
        all_rows = m6.get("single_feature_importance") or m6.get("feature_ranking") or []
        non_conf_names = [r["feature"] for r in all_rows if r.get("evidence_tier") != "confirmatory"]
        if non_conf_names:
            exception_groups.append(
                {
                    "code": "M6_NON_CONFIRMATORY_FEATURES",
                    "count": len(non_conf_names),
                    "examples": non_conf_names[:3],
                    "detail_ref": "details/M6.json",
                }
            )

        checks["M6.meta_labeling"] = make_check(
            claim="directional_pre_entry_predictive_edge",
            signal=sig_m6,
            coverage=make_coverage(cov_m6, used=oof_n, eligible=prim_n, unit="trades"),
            evidence=ev_m6,
            estimate={
                "purged_cv_oof_auc": m6.get("purged_cv_oof_auc"),
                "purged_cv_oof_auc_block_ci_95": m6.get("purged_cv_oof_auc_block_ci_95"),
                "confirmatory_features": conf_f,
                "exploratory_features": list(m6.get("exploratory_features") or []),
            },
            reason_codes=rc_m6,
            definition_ref="M6.meta_labeling",
            detail_ref="details/M6.json",
            parameters={"cv_folds": analysis["cv_folds"], "embargo_pct": analysis["embargo_pct"], "meta_auc_signal_min": thresholds["meta_auc_signal_min"]},
            action="test_feature_in_external_backtester" if conf_f else "retain_as_observation",
            finding=f"auc={m6.get('purged_cv_oof_auc')} conf={','.join(conf_f[:2]) or 'none'}",
        )

    # M7 Worst Periods & Regimes
    if m7.get("status") == "unavailable":
        checks["M7.worst_periods"] = make_check(
            claim="period_or_regime_loss_concentration",
            signal=None,
            coverage=make_coverage("unavailable", used=0, eligible=total_trades, unit="trades"),
            evidence="none",
            reason_codes=["NO_INCLUDED_TRADES"],
            definition_ref="M7.worst_periods",
            detail_ref="details/M7.json",
            finding="unavailable",
        )
    else:
        wp = (m7.get("worst_periods") or [None])[0]
        sig_m7 = "supports" if m7["status"] == "caution" else "inconclusive"
        rc_m7 = ["CONCENTRATED_WORST_PERIOD"] if m7["status"] == "caution" else ["DISPERSED_PERIOD_OUTCOMES"]
        wp_s = f"{wp['period']}({wp['sum_ret_pct']:+.1f}%)" if wp else "n/a"
        checks["M7.worst_periods"] = make_check(
            claim="period_or_regime_loss_concentration",
            signal=sig_m7,
            coverage=make_coverage("full", used=total_trades, eligible=total_trades, unit="trades"),
            evidence="descriptive",
            estimate={"worst_period": wp["period"] if wp else None, "worst_sum_ret_pct": wp["sum_ret_pct"] if wp else None},
            reason_codes=rc_m7,
            definition_ref="M7.worst_periods",
            detail_ref="details/M7.json",
            parameters={
                "period": rep_cfg.get("period", "month"),
                "period_basis": rep_cfg.get("period_basis", "entry"),
                "volatility_bucket_mode": (analysis.get("derived_features") or {}).get("volatility_bucket_mode", "expanding_asof"),
            },
            finding=f"worst={wp_s}",
        )

    return checks, exception_groups, hypotheses


def assemble_v2_envelope(
    *,
    config: dict[str, Any],
    base_dir: Path,
    version: str,
    profile: str,
    input_rows: dict[str, int | None],
    hyg: dict[str, Any],
    eco: dict[str, Any],
    rec: dict[str, Any],
    m1: dict[str, Any],
    m2: dict[str, Any],
    m3: dict[str, Any],
    m4: dict[str, Any],
    m5: dict[str, Any],
    m6: dict[str, Any],
    m7: dict[str, Any],
    project_summary: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Assemble v2 report envelope, compact Agent brief, and per-module details dict."""
    generated_at = utc_now_iso()
    prov_cfg = config.get("provenance") or {}
    inputs_prov = collect_input_provenance(config, base_dir, input_rows)
    dataset_hash = prov_cfg.get("dataset_hash") or build_dataset_hash(inputs_prov)
    config_hash = sha256_payload(config)
    defs_hash = get_definitions_hash()
    run_id = prov_cfg.get("run_id") or generate_run_id(
        {"dataset_hash": dataset_hash, "config_hash": config_hash, "profile": profile, "method": METHOD_VERSION},
        generated_at_utc=generated_at,
    )

    trades_cfg = config["inputs"]["trades"]
    assumptions = {
        "return_unit": trades_cfg.get("return_unit", "decimal"),
        "return_basis": trades_cfg.get("return_basis", "notional_net"),
        "fee_sign": trades_cfg.get("fee_sign", "cost_positive") if "fee_col" in trades_cfg else None,
        "funding_sign": trades_cfg.get("funding_sign", "signed") if "funding_col" in trades_cfg else None,
        "period_basis": config.get("report", {}).get("period_basis", "entry"),
        "volatility_bucket_mode": (config["analysis"].get("derived_features") or {}).get("volatility_bucket_mode", "expanding_asof"),
        "holdout_status": prov_cfg.get("holdout_status", "unknown"),
    }

    provenance = build_provenance(
        run_id=run_id,
        tool="ethan-diagnose",
        tool_version=version,
        method_version=METHOD_VERSION,
        dataset_hash=dataset_hash,
        config_hash=config_hash,
        definitions_hash=defs_hash,
        profile=profile,
        seed=int(config["analysis"]["seed"]),
        inputs=inputs_prov,
        assumptions=assumptions,
        strategy_version=prov_cfg.get("strategy_version"),
        parent_run_id=prov_cfg.get("parent_run_id"),
        generated_at_utc=generated_at,
    )

    total_trades = int(project_summary["total_trades"])
    checks, exception_groups, hypotheses = build_v2_checks(
        config=config,
        hyg=hyg,
        eco=eco,
        rec=rec,
        m1=m1,
        m2=m2,
        m3=m3,
        m4=m4,
        m5=m5,
        m6=m6,
        m7=m7,
        total_trades=total_trades,
    )

    # Determine handoff state cleanly (blocked -> needs_external_backtest -> needs_data -> ready)
    blockers: list[str] = []
    required_artifacts: list[str] = []
    next_actions: list[str] = []

    cons = eco.get("accounting_conservation") or {}
    if total_trades == 0:
        blockers.append("ALL_TRADES_EXCLUDED")
        next_actions.append("review_hygiene_rules")
    if cons.get("status") == "warning" or cons.get("notional_return_mismatch_count", 0) > 0:
        blockers.append("ACCOUNTING_CONSERVATION_MISMATCH")
        next_actions.append("fix_ledger_accounting_conservation")
    if rec.get("status") == "warning":
        blockers.append("RECONCILIATION_EXECUTION_DIVERGENCE")
        next_actions.append("resolve_live_vs_reference_divergence")

    missing_data_codes: list[str] = []
    for cid in ("M0c.reconciliation", "M1.mae_mfe", "M2.edge_ratio", "M3.wick_sweep", "M6.meta_labeling"):
        if checks[cid]["coverage"]["state"] == "unavailable":
            missing_data_codes.append(cid)

    if blockers:
        handoff_state = "blocked"
        handoff_target: str | None = None
    elif hypotheses:
        handoff_state = "needs_external_backtest"
        handoff_target = "ethan-audit"
        blockers.append("EXTERNAL_BACKTEST_REQUIRED")
        required_artifacts = ["period_returns", "trial_ledger"]
        next_actions.append("run_external_state_machine_backtest")
        next_actions.append("audit_backtest_trials_with_ethan_audit")
    elif missing_data_codes:
        handoff_state = "needs_data"
        handoff_target = None
        if "M1.mae_mfe" in missing_data_codes or "M2.edge_ratio" in missing_data_codes:
            required_artifacts.append("ohlcv_fine")
        if "M3.wick_sweep" in missing_data_codes:
            required_artifacts.append("ohlcv_anchor")
        if "M0c.reconciliation" in missing_data_codes:
            required_artifacts.append("reference_trades")
        if "M6.meta_labeling" in missing_data_codes:
            required_artifacts.append("features")
        next_actions.append(f"provide_missing_inputs:{','.join(required_artifacts[:3])}")
    else:
        handoff_state = "ready"
        handoff_target = None
        next_actions.append("no_strategy_change_warranted")

    avail_artifacts = {role: str(sec.get("file")) for role, sec in sorted(config.get("inputs", {}).items()) if sec.get("file")}
    handoff = build_handoff(
        source="ethan-diagnose",
        target=handoff_target,
        state=handoff_state,
        run_id=run_id,
        strategy_version=prov_cfg.get("strategy_version"),
        dataset_hash=dataset_hash,
        candidate=prov_cfg.get("candidate"),
        baseline=prov_cfg.get("baseline"),
        return_unit=trades_cfg.get("return_unit", "decimal"),
        time_basis=config.get("report", {}).get("period_basis", "entry"),
        trial_count=prov_cfg.get("trial_count"),
        holdout_status=prov_cfg.get("holdout_status", "unknown"),
        hypotheses=hypotheses,
        available_artifacts=avail_artifacts,
        required_artifacts=required_artifacts,
        blockers=blockers,
    )

    # Split full untruncated M6 feature list & M7 trade_buckets into details/ while keeping report.json compact
    m6_full_features = m6.pop("single_feature_importance", None)
    m6_detail = {**m6, "single_feature_importance": m6_full_features if m6_full_features is not None else m6.get("feature_ranking", [])}

    m7_vol = m7.get("by_volatility_bucket") or {}
    m7_trade_buckets = m7_vol.pop("trade_buckets", None) if isinstance(m7_vol, dict) else None
    m7_detail = dict(m7)
    if m7_trade_buckets is not None:
        m7_detail["volatility_trade_buckets"] = m7_trade_buckets

    m1_detail = m1
    if "excursions" in m1:
        m1 = {**m1, "excursions": {k: v for k, v in m1["excursions"].items()
                                   if k not in ("observations", "observation_columns")}}
    details: dict[str, Any] = {
        "M0": {"hygiene": hyg, "economics": eco, "reconciliation": rec},
        "M1": m1_detail,
        "M2": m2,
        "M3": m3,
        "M4": m4,
        "M5": m5,
        "M6": m6_detail,
        "M7": m7_detail,
    }

    more_count = sum(max(0, int(g.get("count", 0)) - len(g.get("examples") or [])) for g in exception_groups)
    more_cursor = f"{exception_groups[0]['code']}:3" if (more_count > 0 and exception_groups) else None

    brief = build_brief(
        tool="ethan-diagnose",
        run_id=run_id,
        profile=profile,
        checks=checks,
        exception_groups=exception_groups,
        next_actions=next_actions,
        handoff=handoff,
        more_count=more_count,
        more_cursor=more_cursor,
    )

    report: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "tool": "ethan-diagnose",
        "tool_version": version,
        "version": version,
        "run_id": run_id,
        "generated_at_utc": generated_at,
        "project": project_summary,
        "provenance": provenance,
        "checks": checks,
        "accounting": {
            "hygiene": hyg,
            "economics": eco,
            "reconciliation": rec,
        },
        "modules": {
            "module1_mae_mfe_taxonomy": m1,
            "module2_edge_ratio": m2,
            "module3_wick_sweep_audit": m3,
            "module4_loss_clustering": m4,
            "module5_whipsaw_attribution": m5,
            "module6_meta_labeling": m6,
        },
        "regime_and_periods": m7,
        "handoff": handoff,
    }

    return report, brief, details
