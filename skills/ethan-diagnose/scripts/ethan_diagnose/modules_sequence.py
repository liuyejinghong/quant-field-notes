"""Sequence forensic modules: M4 Loss Clustering (exact/asymptotic runs + Holm + block CI) and M5 Whipsaw Attribution."""

from __future__ import annotations

from collections import deque
from typing import Any, Mapping

from .io_loaders import BarSeries, TradeRecord
from .stats_core import (
    block_bootstrap_mean_diff_ci,
    build_overlap_clusters,
    holm_bonferroni,
    lag1_autocorr,
    mean,
    quantile,
    wald_wolfowitz_runs_test,
)
from .time_utils import NS_PER_SEC, sec_to_ns
from .windows import BarIndex, build_bar_indices, favorable_adverse


def _summarize_bucket(items: list[TradeRecord], deadband: float) -> dict[str, Any]:
    if not items:
        return {"n": 0, "win_rate": None, "mean_ret_pct": None, "median_ret_pct": None, "sum_ret_pct": 0.0}
    wins = sum(1 for t in items if t.ret > deadband)
    rets = [t.ret for t in items]
    med = quantile(rets, 0.5)
    return {
        "n": len(items),
        "win_rate": round(wins / len(items), 4),
        "mean_ret_pct": round(mean(rets) * 100.0, 3),
        "median_ret_pct": round(med * 100.0, 3) if med is not None else None,
        "sum_ret_pct": round(sum(rets) * 100.0, 2),
    }


def _compute_conditional_effect(
    condition_name: str,
    target_items: list[TradeRecord],
    base_items: list[TradeRecord],
    *,
    seed: int = 42,
) -> dict[str, Any]:
    """Compute Delta_k = E[r|S=k] - E[r|S=0], median diff, ex-max-winner sensitivity, and time-block 95% CI."""
    if not target_items or not base_items:
        return {
            "condition": condition_name,
            "n": len(target_items),
            "baseline_n": len(base_items),
            "independent_blocks": 0,
            "mean_difference": None,
            "mean_difference_pct": None,
            "median_difference": None,
            "median_difference_pct": None,
            "ex_max_winner_mean_difference": None,
            "ex_max_winner_sign_flipped": None,
            "ci95": None,
            "ci95_pct": None,
            "action": "test_external_cooldown_counterfactual",
        }

    t_rets = [t.ret for t in target_items]
    b_rets = [t.ret for t in base_items]
    m_t = mean(t_rets)
    m_b = mean(b_rets)
    delta_mean = m_t - m_b

    med_t = quantile(t_rets, 0.5)
    med_b = quantile(b_rets, 0.5)
    delta_med = (med_t - med_b) if (med_t is not None and med_b is not None) else None

    if len(t_rets) >= 2:
        max_idx = max(range(len(t_rets)), key=lambda i: t_rets[i])
        t_ex_max = [r for i, r in enumerate(t_rets) if i != max_idx]
        ex_max_delta: float | None = mean(t_ex_max) - m_b
        sign_flipped: bool | None = bool((delta_mean > 0.0 and ex_max_delta <= 0.0) or (delta_mean < 0.0 and ex_max_delta >= 0.0))
    else:
        ex_max_delta = None
        sign_flipped = None

    # Build time-overlap clusters over combined target + baseline trades for block bootstrap CI
    combined: list[tuple[TradeRecord, bool]] = [(t, True) for t in target_items] + [(t, False) for t in base_items]
    clusters = build_overlap_clusters(
        [t.entry_ns for t, _ in combined],
        [t.exit_ns for t, _ in combined],
    )
    cl_pairs: list[tuple[list[float], list[float]]] = []
    for cl in clusters:
        a_vals = [combined[idx][0].ret for idx in cl if combined[idx][1]]
        b_vals = [combined[idx][0].ret for idx in cl if not combined[idx][1]]
        cl_pairs.append((a_vals, b_vals))

    ci95, n_blocks = block_bootstrap_mean_diff_ci(cl_pairs, n_boot=300, seed=seed)
    return {
        "condition": condition_name,
        "n": len(target_items),
        "baseline_n": len(base_items),
        "independent_blocks": n_blocks,
        "mean_difference": round(delta_mean, 6),
        "mean_difference_pct": round(delta_mean * 100.0, 3),
        "median_difference": round(delta_med, 6) if delta_med is not None else None,
        "median_difference_pct": round(delta_med * 100.0, 3) if delta_med is not None else None,
        "ex_max_winner_mean_difference": round(ex_max_delta, 6) if ex_max_delta is not None else None,
        "ex_max_winner_sign_flipped": sign_flipped,
        "ci95": list(ci95) if ci95 is not None else None,
        "ci95_pct": [round(ci95[0] * 100.0, 3), round(ci95[1] * 100.0, 3)] if ci95 is not None else None,
        "action": "test_external_cooldown_counterfactual",
    }


def run_loss_clustering(
    trades: list[TradeRecord],
    analysis: dict[str, Any],
    thresholds: dict[str, float],
) -> dict[str, Any]:
    """M4: Exact/asymptotic Wald-Wolfowitz runs test + multi-domain Holm + causal conditional effects."""
    if len(trades) < 6:
        return {"status": "unavailable", "reason": "fewer than 6 trades available"}

    deadband = float(analysis["loss_deadband"])
    win_ns = int(round(float(analysis["rolling_loss_window_hours"]) * 3600.0 * NS_PER_SEC))
    runs_alpha = float(thresholds["runs_p_warning"])
    pool_domains = bool(analysis.get("m4_pool_domains", False))
    seed = int(analysis.get("seed", 42))

    by_dom: dict[str, list[TradeRecord]] = {}
    for t in trades:
        by_dom.setdefault(t.domain, []).append(t)

    dom_runs: dict[str, Any] = {}
    streak_buckets: dict[str, list[TradeRecord]] = {"0": [], "1": [], "2": [], "3+": []}
    window_buckets: dict[str, list[TradeRecord]] = {"0": [], "1": [], "2+": []}

    isolated_loss_sum = 0.0
    cluster3_loss_sum = 0.0
    total_loss_sum = 0.0
    overlapping_entry_count = 0

    sorted_doms = sorted(by_dom.keys())
    for dom in sorted_doms:
        dtrades = by_dom[dom]
        entries_sorted = sorted(dtrades, key=lambda t: (t.entry_ns, t.exit_ns, t.trade_id))
        exits_sorted = sorted(dtrades, key=lambda t: (t.exit_ns, t.entry_ns, t.trade_id))

        bin_seq = [1 if t.ret < -deadband else 0 for t in entries_sorted]
        rets = [t.ret for t in entries_sorted]
        rt = wald_wolfowitz_runs_test(bin_seq)
        rt["return_lag1_autocorr"] = round(ac, 4) if (ac := lag1_autocorr(rets)) is not None else None
        rt["test_method"] = rt["method"]
        dom_runs[dom] = rt

        # Strict causal event stream — only trades with exit_ns <= entry_ns update prior streak/window
        cur_streak = 0
        recent_loss_exits: deque[int] = deque()
        exit_ptr = 0
        n_d = len(entries_sorted)
        active_open = 0

        for t in entries_sorted:
            t_entry_ns = t.entry_ns
            while exit_ptr < n_d and exits_sorted[exit_ptr].exit_ns <= t_entry_ns:
                closed = exits_sorted[exit_ptr]
                if active_open > 0:
                    active_open -= 1
                if closed.ret < -deadband:
                    cur_streak += 1
                    recent_loss_exits.append(closed.exit_ns)
                else:
                    cur_streak = 0
                exit_ptr += 1

            if active_open > 0:
                overlapping_entry_count += 1

            while recent_loss_exits and (t_entry_ns - recent_loss_exits[0]) > win_ns:
                recent_loss_exits.popleft()

            skey = "3+" if cur_streak >= 3 else str(cur_streak)
            streak_buckets[skey].append(t)
            wcnt = len(recent_loss_exits)
            wkey = "2+" if wcnt >= 2 else str(wcnt)
            window_buckets[wkey].append(t)
            active_open += 1

        i = 0
        while i < n_d:
            if bin_seq[i] == 0:
                i += 1
                continue
            j = i
            while j < n_d and bin_seq[j] == 1:
                j += 1
            run_len = j - i
            run_loss = sum(entries_sorted[k].ret for k in range(i, j))
            total_loss_sum += run_loss
            if run_len == 1:
                isolated_loss_sum += run_loss
            elif run_len >= 3:
                cluster3_loss_sum += run_loss
            i = j

    # Holm-Bonferroni correction across domains for lower-tail clustering p-values
    raw_dom_p_lowers = [
        dom_runs[d].get("p_lower") if dom_runs[d]["n"] >= 6 else None
        for d in sorted_doms
    ]
    holm_dom_p_lowers = holm_bonferroni(raw_dom_p_lowers)
    significant_domains: list[str] = []
    for dom, p_holm in zip(sorted_doms, holm_dom_p_lowers):
        rt = dom_runs[dom]
        rt["p_lower_holm"] = p_holm
        if (
            rt["n"] >= 6
            and rt["z_stat"] is not None
            and p_holm is not None
            and rt["z_stat"] < 0
            and p_holm < runs_alpha
        ):
            significant_domains.append(dom)

    if len(dom_runs) == 1:
        overall_runs = dict(dom_runs[sorted_doms[0]])
        overall_runs["scope"] = "single_domain"
        significant_clustering = bool(significant_domains)
        runs_test_available = overall_runs.get("p_lower") is not None
    elif pool_domains:
        chrono = sorted(trades, key=lambda t: (t.entry_ns, t.exit_ns, t.domain, t.trade_id))
        bin_all = [1 if t.ret < -deadband else 0 for t in chrono]
        ret_all = [t.ret for t in chrono]
        overall_runs = wald_wolfowitz_runs_test(bin_all)
        overall_runs["return_lag1_autocorr"] = (
            round(ac, 4) if (ac := lag1_autocorr(ret_all)) is not None else None
        )
        overall_runs["scope"] = "chronological_pooled"
        overall_runs["test_method"] = overall_runs["method"]
        overall_runs["p_lower_holm"] = overall_runs.get("p_lower")
        z_val, p_low = overall_runs.get("z_stat"), overall_runs.get("p_lower")
        significant_clustering = bool(z_val is not None and p_low is not None and z_val < 0 and p_low < runs_alpha)
        runs_test_available = p_low is not None
    else:
        total_n = sum(r["n"] for r in dom_runs.values())
        total_losses = sum(r["n_losses"] for r in dom_runs.values())
        runs_test_available = any(r.get("p_lower") is not None for r in dom_runs.values())
        overall_runs = {
            "scope": "per_domain_only",
            "n": total_n,
            "n_losses": total_losses,
            "n_non_losses": total_n - total_losses,
            "observed_runs": None,
            "expected_runs": None,
            "z_stat": None,
            "p_value": None,
            "p_lower": None,
            "p_lower_holm": min((p for p in holm_dom_p_lowers if p is not None), default=None),
            "method": "per_domain_holm",
            "lag1_autocorr": None,
            "return_lag1_autocorr": None,
            "significant_domains": significant_domains,
            "note": (
                "Multi-domain runs are evaluated per domain with Holm-Bonferroni FWER adjustment without concatenating separate assets; "
                "set analysis.m4_pool_domains=true only when domains share a single chronological state."
            ),
        }
        significant_clustering = bool(significant_domains)

    streak_summary = {k: _summarize_bucket(v, deadband) for k, v in streak_buckets.items()}
    window_summary = {k: _summarize_bucket(v, deadband) for k, v in window_buckets.items()}

    # Conditional post-streak effects (Delta_k, median diff, leave-out-max-winner, time-block 95% CI)
    streak2plus = streak_buckets["2"] + streak_buckets["3+"]
    cond_effects = {
        "prior_closed_losses>=2": _compute_conditional_effect(
            "prior_closed_losses>=2", streak2plus, streak_buckets["0"], seed=seed
        ),
        "prior_closed_losses==2": _compute_conditional_effect(
            "prior_closed_losses==2", streak_buckets["2"], streak_buckets["0"], seed=seed + 1
        ),
        "prior_closed_losses>=3": _compute_conditional_effect(
            "prior_closed_losses>=3", streak_buckets["3+"], streak_buckets["0"], seed=seed + 2
        ),
    }

    m0 = streak_summary["0"]["mean_ret_pct"]
    m2 = streak_summary["2"]["mean_ret_pct"]
    m3 = streak_summary["3+"]["mean_ret_pct"]
    post_streak_observation = {
        "streak0_n": streak_summary["0"]["n"],
        "streak0_mean_ret_pct": m0,
        "streak2_n": streak_summary["2"]["n"],
        "streak2_mean_ret_pct": m2,
        "streak3plus_n": streak_summary["3+"]["n"],
        "streak3plus_mean_ret_pct": m3,
        "positive_post_streak2_expectancy": bool(m2 is not None and m2 > 0.0),
        "positive_post_streak3plus_expectancy": bool(m3 is not None and m3 > 0.0),
        "delta_ge2_vs_0": cond_effects["prior_closed_losses>=2"],
        "uncertainty_note": (
            "Descriptive conditional observation only (not a cooldown veto); "
            "small streak buckets carry high variance and must be validated in a stateful backtester."
        ),
    }

    if not runs_test_available:
        status = "insufficient_sample"
        reason: str | None = "runs test unavailable (all trades share a single outcome class or sample too small)"
    elif significant_clustering:
        status = "warning"
        reason = None
    else:
        status = "clear"
        reason = None

    denom = abs(total_loss_sum)
    out: dict[str, Any] = {
        "status": status,
        "runs_test_available": runs_test_available,
        "causal_event_stream": True,
        "overlapping_entry_count": overlapping_entry_count,
        "overall_runs_test": overall_runs,
        "by_domain_runs_test": dom_runs,
        "significant_domains": significant_domains,
        "isolated_loss_share": round(abs(isolated_loss_sum) / denom, 4) if denom > 1e-12 else 0.0,
        "streak3plus_loss_share": round(abs(cluster3_loss_sum) / denom, 4) if denom > 1e-12 else 0.0,
        "conditional_by_prior_loss_streak": streak_summary,
        "conditional_effects": cond_effects,
        "conditional_by_rolling_window_losses": {
            "window_hours": float(analysis["rolling_loss_window_hours"]),
            "buckets": window_summary,
        },
        "post_streak_observation": post_streak_observation,
        "significant_loss_clustering": significant_clustering,
    }
    if reason is not None:
        out["reason"] = reason
    return out


def run_whipsaw_attribution(
    trades: list[TradeRecord],
    fine_bars_by_domain: Mapping[str, BarSeries | BarIndex] | None,
    analysis: dict[str, Any],
    thresholds: dict[str, float],
) -> dict[str, Any]:
    """M5: Post-trade reverse / whipsaw attribution distinguishing pair losses from deduplicated unique-trade losses."""
    deadband = float(analysis["loss_deadband"])
    rev_reasons = {r.strip().lower() for r in analysis["reverse_exit_reasons"]}
    max_gap_ns = sec_to_ns(float(analysis["whipsaw_max_gap_seconds"]))
    horizon_ns = int(round(float(analysis["post_exit_horizon_hours"]) * 3600.0 * NS_PER_SEC))
    rebound_pct = float(analysis["post_exit_rebound_pct"])

    if not rev_reasons:
        return {"status": "unavailable", "reason": "analysis.reverse_exit_reasons is empty", "double_hit_rate": None}

    if not trades:
        return {"status": "unavailable", "reason": "no included trades available", "double_hit_rate": None}

    all_unprovided = all(t.exit_reason_provided is False for t in trades)
    known_reason_n = sum(
        1
        for t in trades
        if t.exit_reason_provided is not False and t.exit_reason.strip().lower() not in ("", "unknown")
    )
    reason_cov = round(known_reason_n / len(trades), 4)
    if all_unprovided or known_reason_n == 0:
        return {
            "status": "unavailable",
            "reason": "exit_reason_col not provided or has zero non-unknown exit_reason coverage",
            "exit_reason_coverage": reason_cov,
            "reverse_losing_exits": 0,
            "paired_opposite_entries": 0,
            "end_censored_reverses": 0,
            "double_hit_rate": None,
            "pair_loss_sum": 0.0,
            "unique_trade_loss_sum": 0.0,
            "overlap_trade_count": 0,
            "top_toxic_pairs": [],
        }

    all_losers = [t for t in trades if t.ret < -deadband]
    total_gross_loss = sum(t.ret for t in all_losers)
    if not all_losers or abs(total_gross_loss) <= 1e-12:
        return {
            "status": "clear",
            "exit_reason_coverage": reason_cov,
            "reverse_losing_exits": 0,
            "paired_opposite_entries": 0,
            "end_censored_reverses": 0,
            "double_hit_rate": None,
            "pair_loss_sum": 0.0,
            "unique_trade_loss_sum": 0.0,
            "overlap_trade_count": 0,
            "top_toxic_pairs": [],
        }

    fine_idx = build_bar_indices(fine_bars_by_domain)
    by_dom: dict[str, list[TradeRecord]] = {}
    for t in trades:
        by_dom.setdefault(t.domain, []).append(t)

    rev_losers = 0
    rev_loss_sum = 0.0
    pre_tp_known = 0
    pre_tp_count = 0
    paired_count = 0
    end_censored = 0
    overlap_ambiguity = 0
    double_hit_count = 0
    double_hit_pair_loss_sum = 0.0
    dh_trade_counts: dict[tuple[str, str], int] = {}
    dh_trade_rets: dict[tuple[str, str], float] = {}
    old_dir_rebound_checked = 0
    old_dir_rebound_hits = 0
    pair_stats: dict[str, dict[str, Any]] = {}

    for dom, dtrades in sorted(by_dom.items()):
        ds = sorted(dtrades, key=lambda t: (t.entry_ns, t.exit_ns, t.trade_id))
        fidx = fine_idx.get(dom)
        n_d = len(ds)
        for i, prev in enumerate(ds):
            if prev.ret >= -deadband or prev.exit_reason.strip().lower() not in rev_reasons:
                continue
            rev_losers += 1
            rev_loss_sum += prev.ret
            if prev.tp_reached is not None:
                pre_tp_known += 1
                if not prev.tp_reached:
                    pre_tp_count += 1

            if fidx is not None:
                wres = fidx.query_window(prev.exit_ns, prev.exit_ns + horizon_ns, require_full_coverage=True)
                if wres.status == "ok" and wres.hi is not None and wres.lo is not None:
                    old_dir_rebound_checked += 1
                    fav, _ = favorable_adverse(prev.side, prev.entry_price, wres.hi, wres.lo)
                    if fav >= rebound_pct:
                        old_dir_rebound_hits += 1

            if i + 1 >= n_d:
                end_censored += 1
                continue

            next_idx = i + 1
            if ds[next_idx].entry_ns < prev.exit_ns:
                overlap_ambiguity += 1
                while next_idx < n_d and ds[next_idx].entry_ns < prev.exit_ns:
                    next_idx += 1
                if next_idx >= n_d:
                    end_censored += 1
                    continue

            nxt = ds[next_idx]
            gap_ns = nxt.entry_ns - prev.exit_ns
            if 0 <= gap_ns <= max_gap_ns and nxt.side != prev.side:
                paired_count += 1
                is_dh = nxt.ret < -deadband
                if is_dh:
                    double_hit_count += 1
                    double_hit_pair_loss_sum += prev.ret + nxt.ret
                    pk_prev = (prev.domain, prev.trade_id)
                    pk_nxt = (nxt.domain, nxt.trade_id)
                    dh_trade_counts[pk_prev] = dh_trade_counts.get(pk_prev, 0) + 1
                    dh_trade_counts[pk_nxt] = dh_trade_counts.get(pk_nxt, 0) + 1
                    dh_trade_rets[pk_prev] = prev.ret
                    dh_trade_rets[pk_nxt] = nxt.ret
                pkey = f"{prev.rule} -> {nxt.rule}"
                ps = pair_stats.setdefault(
                    pkey,
                    {"paired_count": 0, "double_hit_count": 0, "prev_loss_pct": 0.0, "combined_dh_loss_pct": 0.0},
                )
                ps["paired_count"] += 1
                ps["prev_loss_pct"] += prev.ret * 100.0
                if is_dh:
                    ps["double_hit_count"] += 1
                    ps["combined_dh_loss_pct"] += (prev.ret + nxt.ret) * 100.0

    if rev_losers == 0:
        return {
            "status": "clear",
            "exit_reason_coverage": reason_cov,
            "reverse_losing_exits": 0,
            "gross_loss_share": 0.0,
            "paired_opposite_entries": 0,
            "end_censored_reverses": 0,
            "overlapping_ambiguity_count": 0,
            "double_hit_rate": None,
            "pair_loss_sum": 0.0,
            "unique_trade_loss_sum": 0.0,
            "overlap_trade_count": 0,
            "top_toxic_pairs": [],
        }

    dh_rate: float | None = (double_hit_count / paired_count) if paired_count > 0 else None
    loss_share = abs(rev_loss_sum) / abs(total_gross_loss)
    unique_loss_sum = sum(dh_trade_rets.values())
    overlap_trade_count = sum(1 for c in dh_trade_counts.values() if c > 1)

    top_pairs = []
    toxic_items = [(k, ps) for k, ps in pair_stats.items() if ps["double_hit_count"] > 0]
    for pkey, ps in sorted(toxic_items, key=lambda kv: kv[1]["combined_dh_loss_pct"])[:10]:
        top_pairs.append(
            {
                "pair": pkey,
                "paired_count": ps["paired_count"],
                "double_hit_count": ps["double_hit_count"],
                "double_hit_rate": round(ps["double_hit_count"] / ps["paired_count"], 4),
                "prev_loss_pct": round(ps["prev_loss_pct"], 2),
                "combined_double_hit_loss_pct": round(ps["combined_dh_loss_pct"], 2),
            }
        )

    reason: str | None = None
    if dh_rate is None:
        if end_censored > 0:
            status = "insufficient_sample"
            reason = f"{end_censored} of {rev_losers} reverse losing exits are right-censored at ledger end (0 paired)"
        else:
            status = "clear"
    elif dh_rate >= thresholds["whipsaw_double_hit_warning"]:
        status = "warning"
    elif dh_rate >= thresholds["whipsaw_double_hit_caution"]:
        status = "caution"
    else:
        status = "clear"

    out: dict[str, Any] = {
        "status": status,
        "exit_reason_coverage": reason_cov,
        "reverse_losing_exits": rev_losers,
        "reverse_gross_loss_pct": round(rev_loss_sum * 100.0, 2),
        "gross_loss_share": round(loss_share, 4),
        "pre_tp_share": round(pre_tp_count / pre_tp_known, 4) if pre_tp_known > 0 else None,
        "paired_opposite_entries": paired_count,
        "end_censored_reverses": end_censored,
        "overlapping_ambiguity_count": overlap_ambiguity,
        "double_hit_count": double_hit_count,
        "double_hit_rate": round(dh_rate, 4) if dh_rate is not None else None,
        "pair_loss_sum": round(double_hit_pair_loss_sum, 6),
        "double_hit_combined_loss_pct": round(double_hit_pair_loss_sum * 100.0, 2),
        "unique_trade_loss_sum": round(unique_loss_sum, 6),
        "unique_trade_loss_sum_pct": round(unique_loss_sum * 100.0, 2),
        "unique_double_hit_trades": len(dh_trade_rets),
        "overlap_trade_count": overlap_trade_count,
        "old_direction_post_exit_rebound_rate": (
            round(old_dir_rebound_hits / old_dir_rebound_checked, 4) if old_dir_rebound_checked > 0 else None
        ),
        "top_toxic_pairs": top_pairs,
    }
    if reason is not None:
        out["reason"] = reason
    return out
