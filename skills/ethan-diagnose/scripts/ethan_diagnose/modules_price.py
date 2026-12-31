"""Price-path forensic modules: M1 MAE/MFE Taxonomy, M2 Entry Edge Ratio, M3 Wick-Sweep & Post-Exit Audit."""

from __future__ import annotations

from array import array
from typing import Any, Mapping

from .records import to_optional_bool

from .io_loaders import BarSeries, TradeRecord
from .stats_core import mean, quantile
from .time_utils import NS_PER_SEC
from .windows import (
    BarIndex,
    build_bar_indices,
    compute_atr_series,
    compute_post_exit_horizons,
    favorable_adverse,
    find_enclosing_bar_idx,
    last_closed_bar_idx,
    window_hi_lo,
    window_hi_lo_status,
)

# Backwards-compatible aliases
_window_hi_lo = window_hi_lo
_compute_atr_series = compute_atr_series
_favorable_adverse = favorable_adverse


def _quantiles_pct(values, *, scale=100.0, full=False):
    ordered = sorted(values)
    def at(p):
        if not ordered:
            return None
        pos = (p / 100.) * (len(ordered) - 1)
        lo = int(pos)
        frac = pos - lo
        v = ordered[lo] * (1 - frac) + ordered[min(lo + 1, len(ordered)-1)] * frac
        return round(v * scale, 3 if scale == 100 else 9)

    return {f"p{p}": at(p) for p in (range(101) if full else (5, 10, 25, 50, 75, 90, 95))}


def _first_extrema(t, idx, window, mfe, mae):
    # First bar containing the extremum. Its close is the first observable time.
    def elapsed(series, target):
        for i in range(window.i0, window.i1):
            if series[i] == target:
                return (idx.bar_close_ns(i) - t.entry_ns) / NS_PER_SEC
        return None

    hi = elapsed(idx.high, window.hi)
    lo = elapsed(idx.low, window.lo)
    fav, adv = (hi, lo) if t.side > 0 else (lo, hi)
    return (fav if mfe else 0.), (adv if mae else 0.)


def right_tail_decomposition(trades, reference):
    """Paired counterfactual, never infer the unobserved original exit from live MFE."""
    groups = {name: [] for name in ("rev", "shake", "big")}
    base = {(t.domain, t.trade_id): t for t in reference or ()}
    eligible = 0
    for t in trades:
        if t.tp_reached is not True:
            continue
        eligible += 1
        ref = base.get((t.domain, t.trade_id))
        if (ref is None or ref.entry_ns != t.entry_ns or ref.side != t.side or
                ref.entry_price != t.entry_price or ref.return_basis != t.return_basis or
                ref.tp_reached is False or t.return_basis == "unknown" or
                (ref.return_basis == "margin_net" and (ref.leverage is None or ref.leverage != t.leverage))):
            continue
        swept = to_optional_bool(t.metadata.get("be_swept"))
        if swept is None or ref.ret == 0 or (ref.ret < 0 and not swept):
            continue
        name = "rev" if ref.ret < 0 else ("shake" if swept else "big")
        groups[name].append(t.ret - ref.ret)
    count = sum(map(len, groups.values()))
    return {"eligible": eligible, "paired": count, "unclassified": eligible - count,
            "coverage": "unavailable" if not count else ("full" if count == eligible else "partial"),
            **{"p_" + key: len(g)/count if count else None for key, g in groups.items()},
            "net_delta_contributions": {key: sum(g)/count if count else None for key, g in groups.items()},
            "mean_net_delta": sum(map(sum, groups.values()))/count if count else None}


def run_wick_sweep_audit(
    trades: list[TradeRecord],
    anchor_bars_by_domain: Mapping[str, BarSeries | BarIndex] | None,
    fine_bars_by_domain: Mapping[str, BarSeries | BarIndex] | None,
    analysis: dict[str, Any],
    thresholds: dict[str, float],
    return_domain_keys: bool = False,
) -> tuple[dict[str, Any], set[Any]]:
    """M3: Intrabar wick-sweep audit on structural stops + multi-horizon post-exit trajectory."""
    deadband = float(analysis["loss_deadband"])
    stop_reasons = {r.strip().lower() for r in analysis["anchor_stop_reasons"]}
    horizon_ns = int(round(float(analysis["post_exit_horizon_hours"]) * 3600.0 * NS_PER_SEC))
    post_horizons = [float(h) for h in analysis.get("post_exit_horizons_hours", [1.0, 4.0, 12.0])]
    tp1_pct = float(analysis["tp1_threshold_pct"])
    hard_sl_pct = float(analysis["hard_stop_pct"])
    # P2-04: Deduplicate buffer_test_pcts defensively so saved_rate can never exceed 100%
    buf_pcts: list[float] = []
    seen_bufs: set[float] = set()
    for b_raw in analysis["buffer_test_pcts"]:
        bf = float(b_raw)
        bkey = round(bf, 12)
        if bkey not in seen_bufs:
            seen_bufs.add(bkey)
            buf_pcts.append(bf)

    losers = [t for t in trades if t.ret < -deadband]
    anchor_idx = build_bar_indices(anchor_bars_by_domain)
    fine_idx = build_bar_indices(fine_bars_by_domain)
    post_idx = fine_idx or anchor_idx
    post_exit_summary = (
        compute_post_exit_horizons(losers, post_idx, post_horizons, tp1_pct)
        if (post_idx and losers)
        else None
    )

    if not anchor_idx:
        res: dict[str, Any] = {"status": "unavailable", "reason": "inputs.ohlcv_anchor not provided"}
        if post_exit_summary is not None:
            res["post_exit_horizons"] = post_exit_summary
        return res, set()

    # P0-11: Candidate stop-losses require either explicit stop exit_reason OR verified stop-price touch
    candidates: list[tuple[TradeRecord, BarIndex | None, int | None]] = []
    matched_by_reason = 0
    matched_by_stop_price = 0
    untouched_stop_price_excluded = 0

    for t in losers:
        reason_hit = bool(stop_reasons and t.exit_reason.strip().lower() in stop_reasons)
        has_stop_px = t.stop_price is not None and t.stop_price > 0.0
        aidx = anchor_idx.get(t.domain)
        bidx = aidx.find_enclosing_bar_idx(t.exit_ns) if aidx is not None else None

        if reason_hit:
            candidates.append((t, aidx, bidx))
            matched_by_reason += 1
        elif has_stop_px:
            assert t.stop_price is not None
            touched = False
            if t.exit_price is not None and t.exit_price > 0.0:
                touched = (
                    (t.exit_price <= t.stop_price * (1.0 + 1e-6))
                    if t.side > 0
                    else (t.exit_price >= t.stop_price * (1.0 - 1e-6))
                )
            if not touched and aidx is not None and bidx is not None:
                touched = (
                    (aidx.low[bidx] <= t.stop_price * (1.0 + 1e-6))
                    if t.side > 0
                    else (aidx.high[bidx] >= t.stop_price * (1.0 - 1e-6))
                )
            if touched:
                candidates.append((t, aidx, bidx))
                matched_by_stop_price += 1
            else:
                untouched_stop_price_excluded += 1

    if not candidates:
        res = {
            "status": "unavailable",
            "reason": "no losing trades matched analysis.anchor_stop_reasons or touched stop_price_col",
            "candidate_stop_losses": 0,
            "untouched_stop_price_excluded": untouched_stop_price_excluded,
        }
        if post_exit_summary is not None:
            res["post_exit_horizons"] = post_exit_summary
        return res, set()

    reclaimed_keys: set[tuple[str, str]] = set()
    reclaimed_rebound_tp = 0
    reclaimed_rebound_checked = 0
    reclaimed_rebound_censored = 0
    reclaimed_rebound_ambiguous = 0
    true_break_intrabar_rets: list[float] = []
    true_break_close_rets: list[float] = []
    buf_saved_counts = {b: 0 for b in buf_pcts}
    audited_n = 0
    unaligned_n = 0
    missing_stop_level_n = 0
    candidate_gross_loss = sum(t.ret for t, _, _ in candidates)
    audited_gross_loss = 0.0

    for t, aidx, bidx in candidates:
        if aidx is None or bidx is None:
            unaligned_n += 1
            continue

        # P0-10: Never back-solve stop/exit price from net return (which includes fees/funding/leverage)
        if t.stop_price is not None and t.stop_price > 0.0:
            stop_lvl = t.stop_price
        elif t.exit_price is not None and t.exit_price > 0.0:
            stop_lvl = t.exit_price
        else:
            missing_stop_level_n += 1
            continue

        audited_n += 1
        audited_gross_loss += t.ret

        bar_close = aidx.close[bidx]
        bar_hi = aidx.high[bidx]
        bar_lo = aidx.low[bidx]

        reclaimed = (bar_close > stop_lvl) if t.side > 0 else (bar_close < stop_lvl)
        if reclaimed:
            reclaimed_keys.add((t.domain, t.trade_id))
            fidx = fine_idx.get(t.domain) or aidx
            # P0-11: Require full coverage for rebound check and evaluate TP vs SL in chronological bar order
            wres = fidx.query_window(t.exit_ns, t.exit_ns + horizon_ns, require_full_coverage=True)
            if wres.status != "ok" or wres.hi is None or wres.lo is None:
                reclaimed_rebound_censored += 1
            else:
                reclaimed_rebound_checked += 1
                for k in range(wres.i0, wres.i1):
                    fav_k, adv_k = favorable_adverse(t.side, t.entry_price, fidx.high[k], fidx.low[k])
                    hit_tp = fav_k >= tp1_pct
                    hit_sl = abs(adv_k) >= hard_sl_pct
                    if hit_tp and hit_sl:
                        reclaimed_rebound_ambiguous += 1
                        break
                    if hit_tp:
                        reclaimed_rebound_tp += 1
                        break
                    if hit_sl:
                        break
        else:
            # P0-10: Uniform price-return comparison (no mixing price return vs net return)
            ref_exit_px = t.exit_price if (t.exit_price is not None and t.exit_price > 0.0) else stop_lvl
            intrabar_price_ret = t.side * (ref_exit_px - t.entry_price) / t.entry_price
            close_price_ret = t.side * (bar_close - t.entry_price) / t.entry_price
            true_break_intrabar_rets.append(intrabar_price_ret)
            true_break_close_rets.append(close_price_ret)

        for b in buf_pcts:
            if t.side > 0:
                if bar_lo > stop_lvl * (1.0 - b):
                    buf_saved_counts[b] += 1
            else:
                if bar_hi < stop_lvl * (1.0 + b):
                    buf_saved_counts[b] += 1

    if audited_n == 0:
        reason = (
            "candidate stop-losses lack both stop_price and exit_price (will not infer from net return)"
            if missing_stop_level_n > 0 and unaligned_n == 0
            else "no anchor-stop exits aligned with inputs.ohlcv_anchor"
        )
        res = {
            "status": "unavailable",
            "reason": reason,
            "candidate_stop_losses": len(candidates),
            "unaligned_stop_losses": unaligned_n,
            "missing_stop_level_count": missing_stop_level_n,
            "untouched_stop_price_excluded": untouched_stop_price_excluded,
        }
        if post_exit_summary is not None:
            res["post_exit_horizons"] = post_exit_summary
        return res, set()

    reclaim_rate = len(reclaimed_keys) / audited_n
    rebound_rate = (
        round(reclaimed_rebound_tp / reclaimed_rebound_checked, 4) if reclaimed_rebound_checked > 0 else None
    )
    if true_break_intrabar_rets:
        avg_tb_intra: float | None = round(mean(true_break_intrabar_rets) * 100.0, 3)
        avg_tb_close: float | None = round(mean(true_break_close_rets) * 100.0, 3)
        extra_tb_loss: float | None = round((mean(true_break_close_rets) - mean(true_break_intrabar_rets)) * 100.0, 3)
    else:
        avg_tb_intra = None
        avg_tb_close = None
        extra_tb_loss = None

    if reclaim_rate >= thresholds["wick_reclaim_warning"]:
        status = "warning"
    elif reclaim_rate >= thresholds["wick_reclaim_caution"]:
        status = "caution"
    else:
        status = "clear"

    reclaimed_out: set[Any] = reclaimed_keys if return_domain_keys else {tid for _, tid in reclaimed_keys}

    return {
        "status": status,
        "candidate_stop_losses": len(candidates),
        "matched_by_reason": matched_by_reason,
        "matched_by_stop_price_fallback": matched_by_stop_price,
        "untouched_stop_price_excluded": untouched_stop_price_excluded,
        "missing_stop_level_count": missing_stop_level_n,
        "audited_stop_losses": audited_n,
        "unaligned_stop_losses": unaligned_n,
        "candidate_gross_loss_pct": round(candidate_gross_loss * 100.0, 2),
        "audited_gross_loss_pct": round(audited_gross_loss * 100.0, 2),
        "gross_loss_pct": round(audited_gross_loss * 100.0, 2),
        "reclaimed_count": len(reclaimed_keys),
        "wick_reclaim_rate": round(reclaim_rate, 4),
        "reclaimed_rebound_checked": reclaimed_rebound_checked,
        "reclaimed_rebound_censored": reclaimed_rebound_censored,
        "reclaimed_rebound_ambiguous": reclaimed_rebound_ambiguous,
        "reclaimed_rebound_to_tp_count": reclaimed_rebound_tp,
        "reclaimed_rebound_to_tp_rate": rebound_rate,
        "true_breakout_count": len(true_break_intrabar_rets),
        "true_breakout_return_basis": "price_return",
        "true_breakout_avg_intrabar_ret_pct": avg_tb_intra,
        "true_breakout_avg_bar_close_ret_pct": avg_tb_close,
        "true_breakout_extra_loss_pct": extra_tb_loss,
        "fixed_buffer_saved_rates": {
            f"{b * 100:.2f}%": round(buf_saved_counts[b] / audited_n, 4) for b in buf_pcts
        },
        "post_exit_horizons_hours": post_horizons,
        "post_exit_horizons": post_exit_summary,
        "tradeoff_note": (
            "High wick reclaim does NOT guarantee close-confirmed stops win net: "
            "compare reclaimed rebound value against true-breakout extra loss and hard-stop tail risk in a stateful backtester."
        ),
    }, reclaimed_out


def run_mae_mfe_taxonomy(
    trades: list[TradeRecord],
    fine_bars_by_domain: Mapping[str, BarSeries | BarIndex] | None,
    reclaimed_ids: set[Any],
    analysis: dict[str, Any],
    thresholds: dict[str, float],
    *, derived=None,
) -> dict[str, Any]:
    """M1: John Sweeney (1985/1996) intrabar MAE/MFE loss taxonomy with strict boundary & cap guards."""
    has_precomputed = any(t.mae is not None and t.mfe is not None for t in trades)
    if not fine_bars_by_domain and not has_precomputed:
        return {
            "status": "unavailable",
            "reason": "neither inputs.ohlcv_fine nor precomputed mae_col/mfe_col provided",
        }

    fine_idx = build_bar_indices(fine_bars_by_domain)
    deadband = float(analysis["loss_deadband"])
    inst_mfe_thr = float(analysis["instant_adverse_mfe_pct"])
    tp1_pct = float(analysis["tp1_threshold_pct"])
    fric_cap = float(analysis["friction_loss_cap_pct"])
    horizon_ns = int(round(float(analysis["post_exit_horizon_hours"]) * 3600.0 * NS_PER_SEC))
    rebound_pct = float(analysis["post_exit_rebound_pct"])

    win_mfes: list[float] = []
    win_maes: list[float] = []
    loss_mfes: list[float] = []
    loss_maes: list[float] = []

    bucket_names = (
        "instant_adverse",
        "micro_profit_reversal",
        "wick_sweep_stop",
        "post_tp_friction",
        "post_tp_reversal",
    )
    buckets: dict[str, dict[str, Any]] = {
        k: {"count": 0, "gross_loss_pct": 0.0, "post_exit_rebound_count": 0, "post_exit_checked": 0}
        for k in bucket_names
    }
    by_rule: dict[str, dict[str, Any]] = {}

    total_losers = 0
    total_gross_loss = 0.0
    computed_trades = 0
    raw_losers = sum(1 for t in trades if t.ret < -deadband)
    raw_gross_loss = sum(t.ret for t in trades if t.ret < -deadband)

    # P0-07 / P0-08: Track window precision & exclusion reasons explicitly
    boundary_precision_counts = {"full_contained": 0, "partial_boundary": 0, "precomputed": 0}
    excluded_by_status = {
        "partial_boundary": 0,
        "internal_gap": 0,
        "left_truncated": 0,
        "right_truncated": 0,
        "no_overlap": 0,
    }

    all_mfe, all_mae, captures = array("d"), array("d"), array("d")
    times_f, times_a = array("d"), array("d")
    by_slice = {}
    observations = []
    align = derived.feature_names.index("trend_alignment") if derived is not None else None
    for t in trades:
        wres = None
        mfe, mae = t.mfe, t.mae
        fidx = fine_idx.get(t.domain)
        if mfe is not None and mae is not None:
            boundary_precision_counts["precomputed"] += 1
        elif fidx is not None:
            wres = fidx.query_window(
                t.entry_ns,
                t.exit_ns,
                require_full_coverage=True,
                require_exact_boundary=True,
            )
            if wres.status == "ok" and wres.hi is not None and wres.lo is not None:
                mfe, mae = favorable_adverse(t.side, t.entry_price, wres.hi, wres.lo)
                boundary_precision_counts["full_contained"] += 1
            else:
                if wres.status in excluded_by_status:
                    excluded_by_status[wres.status] += 1
                if wres.boundary_precision == "partial_boundary":
                    boundary_precision_counts["partial_boundary"] += 1
                continue
        else:
            excluded_by_status["no_overlap"] += 1
            continue

        computed_trades += 1
        all_mfe.append(mfe)
        all_mae.append(mae)
        capture = t.ret / mfe if mfe > 0 and t.return_basis == "notional_net" else None
        if capture is not None:
            captures.append(capture)
        row = derived.lookup(t.domain, t.trade_id) if derived is not None else None
        value = row[align] if row is not None else None
        regime = "unknown" if value is None else ("trend" if value > .5 else "counter" if value < -.5 else "mixed")
        key = ("long" if t.side > 0 else "short") + ":" + regime
        stats = by_slice.setdefault(key, [0, 0., 0., 0., 0, 0.])
        stats[0] += 1
        stats[1] += mfe
        stats[2] += mae
        stats[3] += t.ret
        if capture is not None:
            stats[4] += 1
            stats[5] += capture
        tf = ta = None
        if wres is None and fidx is not None:
            observed = fidx.query_window(t.entry_ns, t.exit_ns, require_exact_boundary=True)
            if observed.status == "ok" and favorable_adverse(t.side, t.entry_price, observed.hi, observed.lo) == (mfe, mae):
                wres = observed
        if wres is not None:
            tf, ta = _first_extrema(t, fidx, wres, mfe, mae)
            times_f.append(tf)
            times_a.append(ta)
        observations.append([t.domain, t.trade_id, tf, ta, capture])
        # P0-12: Winners strictly require ret > deadband (exclude flat / deadband trades)
        if t.ret > deadband:
            win_mfes.append(mfe)
            win_maes.append(mae)
            continue
        if t.ret >= -deadband:
            continue

        total_losers += 1
        total_gross_loss += t.ret
        loss_mfes.append(mfe)
        loss_maes.append(mae)

        # P0-12: post_tp_friction ALWAYS requires abs(t.ret) <= fric_cap; large post-TP loss -> post_tp_reversal
        reached_tp = (t.tp_reached is True) or (t.tp_reached is None and mfe >= tp1_pct)
        if reached_tp and abs(t.ret) <= fric_cap:
            cat = "post_tp_friction"
        elif (t.domain, t.trade_id) in reclaimed_ids or t.trade_id in reclaimed_ids:
            cat = "wick_sweep_stop"
        elif t.tp_reached is True and abs(t.ret) > fric_cap:
            cat = "post_tp_reversal"
        elif mfe < inst_mfe_thr:
            cat = "instant_adverse"
        else:
            cat = "micro_profit_reversal"

        b = buckets[cat]
        b["count"] += 1
        b["gross_loss_pct"] += t.ret * 100.0
        if fidx is not None:
            post_res = fidx.query_window(t.exit_ns, t.exit_ns + horizon_ns, require_full_coverage=True)
            if post_res.status == "ok" and post_res.hi is not None and post_res.lo is not None:
                b["post_exit_checked"] += 1
                pfav, _ = favorable_adverse(t.side, t.entry_price, post_res.hi, post_res.lo)
                if pfav >= rebound_pct:
                    b["post_exit_rebound_count"] += 1

        rr = by_rule.setdefault(
            t.rule,
            {
                "losing_trades": 0,
                "gross_loss_pct": 0.0,
                "instant_adverse": 0,
                "micro_profit_reversal": 0,
                "wick_sweep_stop": 0,
                "post_tp_friction": 0,
                "post_tp_reversal": 0,
            },
        )
        rr["losing_trades"] += 1
        rr["gross_loss_pct"] += t.ret * 100.0
        rr[cat] += 1

    coverage_rate = round(computed_trades / len(trades), 4) if trades else 0.0
    loser_coverage_rate = round(total_losers / raw_losers, 4) if raw_losers > 0 else (1.0 if computed_trades > 0 else 0.0)
    loss_amount_coverage_rate = (
        round(abs(total_gross_loss) / abs(raw_gross_loss), 4)
        if abs(raw_gross_loss) > 1e-12
        else (1.0 if computed_trades > 0 else 0.0)
    )

    if computed_trades == 0:
        reason = (
            "all trades fell on partial bar boundaries without precomputed MAE/MFE (use finer OHLCV bars or precomputed mae/mfe)"
            if excluded_by_status["partial_boundary"] > 0 and sum(excluded_by_status.values()) == excluded_by_status["partial_boundary"]
            else "no trades had computable MAE/MFE coverage (fine bars misaligned, gapped, or missing)"
        )
        return {
            "status": "unavailable",
            "reason": reason,
            "total_trades": len(trades),
            "computed_trades": 0,
            "coverage_rate": 0.0,
            "raw_losing_trades": raw_losers,
            "losing_trades": 0,
            "loser_coverage_rate": 0.0,
            "loss_amount_coverage_rate": 0.0,
            "boundary_precision_counts": boundary_precision_counts,
            "excluded_by_window_status": excluded_by_status,
            "taxonomy": {},
        }
    excursions = {
        "mfe_pct": _quantiles_pct(all_mfe, full=True), "mae_pct": _quantiles_pct(all_mae, full=True),
        "time_basis": "first_extreme_bar_close_since_entry_seconds", "timed_n": len(times_f),
        "time_to_mfe_s": _quantiles_pct(times_f, scale=1), "time_to_mae_s": _quantiles_pct(times_a, scale=1),
        "mfe_capture_ratio": _quantiles_pct(captures, scale=1), "capture_n": len(captures),
        "by_side_regime": {name: {"n": n, "mean_mfe": f/n, "mean_mae": a/n, "mean_net": r/n,
                                  "capture_n": k, "mean_capture": c/k if k else None}
                           for name, (n, f, a, r, k, c) in by_slice.items()},
        "observation_columns": ["domain", "trade_id", "time_to_mfe_s", "time_to_mae_s", "mfe_capture_ratio"],
        "observations": observations,
    }
    if total_losers == 0:
        if raw_losers > 0:
            return {
                "status": "unavailable",
                "reason": f"{raw_losers} losing trades exist, but none had computable MAE/MFE coverage",
                "total_trades": len(trades),
                "computed_trades": computed_trades,
                "excursions": excursions,
                "coverage_rate": coverage_rate,
                "raw_losing_trades": raw_losers,
                "losing_trades": 0,
                "loser_coverage_rate": 0.0,
                "loss_amount_coverage_rate": 0.0,
                "boundary_precision_counts": boundary_precision_counts,
                "excluded_by_window_status": excluded_by_status,
                "taxonomy": {},
            }
        return {
            "status": "clear",
            "total_trades": len(trades),
            "computed_trades": computed_trades,
            "excursions": excursions,
            "coverage_rate": coverage_rate,
            "raw_losing_trades": 0,
            "losing_trades": 0,
            "loser_coverage_rate": 1.0,
            "loss_amount_coverage_rate": 1.0,
            "boundary_precision_counts": boundary_precision_counts,
            "excluded_by_window_status": excluded_by_status,
            "excursion_quantiles_pct": {
                "winners_mfe": _quantiles_pct(win_mfes),
                "winners_mae": _quantiles_pct(win_maes),
                "losers_mfe": _quantiles_pct(loss_mfes),
                "losers_mae": _quantiles_pct(loss_maes),
            },
            "taxonomy": {},
        }

    denom = abs(total_gross_loss * 100.0)
    tax_out: dict[str, Any] = {}
    for k, b in buckets.items():
        share = abs(b["gross_loss_pct"]) / denom if denom > 1e-12 else 0.0
        tax_out[k] = {
            "count": b["count"],
            "count_share": round(b["count"] / total_losers, 4),
            "gross_loss_pct": round(b["gross_loss_pct"], 2),
            "loss_share": round(share, 4),
            "post_exit_rebound_rate": (
                round(b["post_exit_rebound_count"] / b["post_exit_checked"], 4)
                if b["post_exit_checked"] > 0
                else None
            ),
        }

    for rr in by_rule.values():
        rr["gross_loss_pct"] = round(rr["gross_loss_pct"], 2)
    sorted_rules = dict(sorted(by_rule.items(), key=lambda kv: kv[1]["gross_loss_pct"]))

    inst_share = tax_out["instant_adverse"]["loss_share"]
    wick_share = tax_out["wick_sweep_stop"]["loss_share"]
    if wick_share >= thresholds["wick_loss_share_warning"] or inst_share >= thresholds["instant_adverse_warning"]:
        status = "warning"
    elif (
        wick_share >= thresholds["wick_loss_share_caution"]
        or inst_share >= thresholds["instant_adverse_caution"]
        or loser_coverage_rate < 0.80
        or loss_amount_coverage_rate < 0.80
    ):
        status = "caution"
    else:
        status = "clear"

    return {
        "status": status,
        "total_trades": len(trades),
        "computed_trades": computed_trades,
        "excursions": excursions,
        "coverage_rate": coverage_rate,
        "raw_losing_trades": raw_losers,
        "losing_trades": total_losers,
        "loser_coverage_rate": loser_coverage_rate,
        "loss_amount_coverage_rate": loss_amount_coverage_rate,
        "boundary_precision_counts": boundary_precision_counts,
        "excluded_by_window_status": excluded_by_status,
        "total_gross_loss_pct": round(total_gross_loss * 100.0, 2),
        "taxonomy": tax_out,
        "excursion_quantiles_pct": {
            "winners_mfe": _quantiles_pct(win_mfes),
            "winners_mae": _quantiles_pct(win_maes),
            "losers_mfe": _quantiles_pct(loss_mfes),
            "losers_mae": _quantiles_pct(loss_maes),
        },
        "by_rule": sorted_rules,
    }


def run_edge_ratio(
    trades: list[TradeRecord],
    fine_bars_by_domain: Mapping[str, BarSeries | BarIndex] | None,
    anchor_bars_by_domain: Mapping[str, BarSeries | BarIndex] | None,
    analysis: dict[str, Any],
    thresholds: dict[str, float],
    *,
    atr_by_domain: Mapping[str, list[float | None]] | None = None,
) -> dict[str, Any]:
    """M2: Curtis Faith (2007) Exit-Independent Entry Edge Ratio with post-censoring sample gates & gap detection."""
    bars_map = fine_bars_by_domain or anchor_bars_by_domain
    if not bars_map:
        return {"status": "unavailable", "reason": "neither inputs.ohlcv_fine nor inputs.ohlcv_anchor provided"}

    bars_idx = build_bar_indices(bars_map)
    anchor_idx = build_bar_indices(anchor_bars_by_domain)

    horizons = [float(h) for h in analysis["edge_horizons_hours"]]
    horizon_keys = [f"{h:g}h" for h in horizons]
    horizon_ns_map = {f"{h:g}h": int(round(h * 3600.0 * NS_PER_SEC)) for h in horizons}
    min_rule_n = int(analysis["min_rule_trades"])
    atr_period = int(analysis["atr_period"])
    er_warn = float(thresholds["edge_ratio_warning"])
    asof = str((analysis.get("derived_features") or {}).get("asof", "closed_at_or_before"))

    atr_lookup: dict[str, tuple[BarIndex, list[float | None]]] = {}
    for dom, ab in anchor_idx.items():
        pre = atr_by_domain.get(dom) if atr_by_domain is not None else None
        atr_lookup[dom] = (ab, pre if pre is not None else compute_atr_series(ab, atr_period))

    def _entry_atr(t: TradeRecord) -> float | None:
        pair = atr_lookup.get(t.domain)
        if pair is None:
            return None
        ab, atrs = pair
        idx = ab.last_closed_bar_idx(t.entry_ns, asof=asof)
        if idx is not None and atrs[idx] is not None and atrs[idx] > 1e-12:
            return atrs[idx]
        return None

    overall_raw: dict[str, tuple[list[float], list[float]]] = {hk: ([], []) for hk in horizon_keys}
    overall_atr: dict[str, tuple[list[float], list[float]]] = {hk: ([], []) for hk in horizon_keys}
    computed_by_horizon: dict[str, int] = {hk: 0 for hk in horizon_keys}
    censored_by_horizon: dict[str, int] = {hk: 0 for hk in horizon_keys}
    gap_by_horizon: dict[str, int] = {hk: 0 for hk in horizon_keys}
    partial_boundary_by_horizon: dict[str, int] = {hk: 0 for hk in horizon_keys}

    rule_raw: dict[str, dict[str, tuple[list[float], list[float]]]] = {}
    rule_eligible: dict[str, int] = {}
    rule_computed: dict[str, dict[str, int]] = {}
    rule_censored: dict[str, dict[str, int]] = {}
    rule_gapped: dict[str, dict[str, int]] = {}

    for t in trades:
        bidx = bars_idx.get(t.domain)
        if bidx is None:
            continue
        rule_eligible[t.rule] = rule_eligible.get(t.rule, 0) + 1
        rr = rule_raw.setdefault(t.rule, {hk: ([], []) for hk in horizon_keys})
        rc = rule_computed.setdefault(t.rule, {hk: 0 for hk in horizon_keys})
        rcens = rule_censored.setdefault(t.rule, {hk: 0 for hk in horizon_keys})
        rgap = rule_gapped.setdefault(t.rule, {hk: 0 for hk in horizon_keys})
        atr_val = _entry_atr(t)
        for hk in horizon_keys:
            wres = bidx.query_window(t.entry_ns, t.entry_ns + horizon_ns_map[hk], require_full_coverage=True)
            if wres.status != "ok" or wres.hi is None or wres.lo is None:
                if wres.status in ("left_truncated", "right_truncated"):
                    censored_by_horizon[hk] += 1
                    rcens[hk] += 1
                elif wres.status == "internal_gap":
                    gap_by_horizon[hk] += 1
                    rgap[hk] += 1
                continue
            if wres.boundary_precision == "partial_boundary":
                partial_boundary_by_horizon[hk] += 1
            computed_by_horizon[hk] += 1
            rc[hk] += 1
            fav, adv = favorable_adverse(t.side, t.entry_price, wres.hi, wres.lo)
            adv_mag = abs(adv)
            overall_raw[hk][0].append(fav)
            overall_raw[hk][1].append(adv_mag)
            rr[hk][0].append(fav)
            rr[hk][1].append(adv_mag)
            if atr_val is not None:
                atr_pct = atr_val / t.entry_price
                overall_atr[hk][0].append(fav / atr_pct)
                overall_atr[hk][1].append(adv_mag / atr_pct)

    def _ratio(favs: list[float], advs: list[float]) -> tuple[float | None, bool]:
        if not favs or not advs:
            return None, False
        ma = mean(advs)
        if ma <= 1e-12:
            return None, True
        return round(mean(favs) / ma, 4), False

    overall_raw_er: dict[str, float | None] = {}
    zero_mae_horizons: list[str] = []
    for hk in horizon_keys:
        val, is_zero_mae = _ratio(*overall_raw[hk])
        overall_raw_er[hk] = val
        if is_zero_mae:
            zero_mae_horizons.append(hk)
    overall_atr_er = {hk: _ratio(*overall_atr[hk])[0] for hk in horizon_keys} if atr_lookup else None

    # P0-13: Rule eligibility & adverse voting strictly require post-censoring computed_n >= min_rule_n
    by_rule_out: dict[str, Any] = {}
    adverse_rules: list[str] = []
    for rname, hmap in sorted(rule_raw.items()):
        elig_n = rule_eligible.get(rname, 0)
        rc = rule_computed[rname]
        if max(rc.values(), default=0) < min_rule_n:
            continue
        ers: dict[str, float | None] = {}
        eligible_ers: list[float] = []
        for hk in horizon_keys:
            if rc[hk] >= min_rule_n:
                val, _ = _ratio(*hmap[hk])
                ers[hk] = val
                if val is not None:
                    eligible_ers.append(val)
            else:
                ers[hk] = None
        below = sum(1 for v in eligible_ers if v < er_warn)
        is_adverse = bool(eligible_ers and below > len(eligible_ers) / 2.0)
        if is_adverse:
            adverse_rules.append(rname)
        by_rule_out[rname] = {
            "n": max(rc.values(), default=0),
            "eligible_n": elig_n,
            "computed_n_by_horizon": dict(rc),
            "censored_n_by_horizon": dict(rule_censored[rname]),
            "internal_gap_n_by_horizon": dict(rule_gapped[rname]),
            "raw_edge_ratio": ers,
            "adverse_majority_horizons": is_adverse,
        }

    valid_overall = [v for v in overall_raw_er.values() if v is not None]
    if not valid_overall:
        if zero_mae_horizons:
            reason = f"zero adverse excursion denominator across computed horizons ({', '.join(zero_mae_horizons)})"
        elif any(v > 0 for v in censored_by_horizon.values()) or any(v > 0 for v in gap_by_horizon.values()):
            reason = "all horizon windows were censored or had internal bar gaps"
        else:
            reason = "no trades overlapped with OHLCV horizon bars"
        return {
            "status": "unavailable",
            "reason": reason,
            "horizons_hours": horizons,
            "computed_trades_by_horizon": computed_by_horizon,
            "censored_trades_by_horizon": censored_by_horizon,
            "internal_gap_by_horizon": gap_by_horizon,
            "zero_mae_horizons": zero_mae_horizons,
        }

    if any(v < er_warn for v in valid_overall):
        status = "warning"
    elif adverse_rules:
        status = "caution"
    else:
        status = "clear"

    return {
        "status": status,
        "horizons_hours": horizons,
        "edge_ratio_warning_threshold": er_warn,
        "computed_trades_by_horizon": computed_by_horizon,
        "censored_trades_by_horizon": censored_by_horizon,
        "internal_gap_by_horizon": gap_by_horizon,
        "partial_boundary_by_horizon": partial_boundary_by_horizon,
        "zero_mae_horizons": zero_mae_horizons,
        "overall_raw_edge_ratio": overall_raw_er,
        "overall_atr_edge_ratio": overall_atr_er,
        "adverse_entry_rules": adverse_rules,
        "by_rule": by_rule_out,
    }
