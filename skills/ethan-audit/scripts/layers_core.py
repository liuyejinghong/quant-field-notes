"""Layers 1-3 evaluators: compounding edge, temporal consistency, and jackknife."""

from __future__ import annotations

import math
from typing import Any, Sequence

import io_loaders as loaders
from resampling import ex_top_k_jackknife, lopo_jackknife
from stats_math import paired_t_test, sample_moments, wilcoxon_signed_rank


def max_drawdown_from_logs(log_returns: Sequence[float]) -> float:
    cum = 0.0
    peak = 0.0
    mdd = 0.0
    for r in log_returns:
        cum += r
        if cum > peak:
            peak = cum
        dd = 1.0 - math.exp(cum - peak)
        if dd > mdd:
            mdd = dd
    return mdd


def _profit_factor(returns: Sequence[float]) -> float:
    pos = math.fsum(r for r in returns if r > 0.0)
    neg = math.fsum(-r for r in returns if r < 0.0)
    if neg <= 1e-12:
        return 999.0 if pos > 0.0 else 0.0
    return pos / neg


def partition_subperiods(
    periods: loaders.PeriodReturnMatrix,
    s_blocks: int,
) -> list[tuple[str, list[int]]]:
    n = len(periods.periods)
    if periods.block_labels is not None:
        order: list[str] = []
        buckets: dict[str, list[int]] = {}
        for idx, lbl in enumerate(periods.block_labels):
            if lbl not in buckets:
                order.append(lbl)
                buckets[lbl] = []
            buckets[lbl].append(idx)
        return [(lbl, buckets[lbl]) for lbl in order]
    count = min(max(2, s_blocks), max(1, n // 2))
    base_size, rem = divmod(n, count)
    out: list[tuple[str, list[int]]] = []
    pos = 0
    for i in range(count):
        sz = base_size + (1 if i < rem else 0)
        if sz > 0:
            label = f"B{i + 1:02d}({periods.periods[pos]}..{periods.periods[pos + sz - 1]})"
            out.append((label, list(range(pos, pos + sz))))
        pos += sz
    return out


def eval_layer1(
    trades: loaders.TradeCycleTable | None,
    periods: loaders.PeriodReturnMatrix | None,
    candidate: str,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Layer 1: Compounding vs additive edge + noise-deadband paired tests."""
    deadband = float(config["analysis"]["noise_deadband"])
    base_ruined = False
    cand_ruined = False
    if trades is not None:
        source = "trade_cycles"
        b_1x, c_1x = trades.baseline_1x, trades.candidate_1x
        b_eq, c_eq = trades.baseline_eq, trades.candidate_eq
        base_ruined = any(r <= -1.0 for r in b_eq)
        cand_ruined = any(r <= -1.0 for r in c_eq)
        b_log = float("nan") if base_ruined else math.fsum(math.log1p(r) for r in b_eq)
        c_log = float("nan") if cand_ruined else math.fsum(math.log1p(r) for r in c_eq)
        diffs_1x = [c - b for c, b in zip(c_1x, b_1x)]
        meta_counts = {
            "total_paired": len(diffs_1x),
            "inner_shared": trades.inner_shared,
            "cand_only": trades.cand_only,
            "base_only": trades.base_only,
        }
    elif periods is not None and candidate in periods.trials_log:
        source = "period_returns"
        b_log_s = periods.baseline_log
        c_log_s = periods.trials_log[candidate]
        b_1x = [math.expm1(r) for r in b_log_s]
        c_1x = [math.expm1(r) for r in c_log_s]
        b_log = math.fsum(b_log_s)
        c_log = math.fsum(c_log_s)
        diffs_1x = [c - b for c, b in zip(c_1x, b_1x)]
        meta_counts = {"total_paired": len(diffs_1x)}
    else:
        return {"signal": "unavailable", "reason": "未提供 trade_cycles 或 period_returns 数据"}

    b_sum1x = math.fsum(b_1x)
    c_sum1x = math.fsum(c_1x)
    d_sum1x = c_sum1x - b_sum1x
    ruin_detected = base_ruined or cand_ruined
    if ruin_detected:
        d_log = float("nan")
        wealth_ratio = float("nan")
        amp_ratio = float("nan")
    else:
        d_log = c_log - b_log
        wealth_ratio = math.exp(d_log)
        d_comp_ret = math.expm1(c_log) - math.expm1(b_log)
        amp_ratio = (d_comp_ret / d_sum1x) if abs(d_sum1x) > 1e-9 else float("nan")

    w_db = wilcoxon_signed_rank(diffs_1x, zero_tol=deadband)
    w_raw = wilcoxon_signed_rank(diffs_1x, zero_tol=1e-12)
    pt_db = paired_t_test(diffs_1x, zero_tol=deadband)

    if cand_ruined or (not ruin_detected and (d_log <= 0.0 or (d_log > 0.0 and d_sum1x <= 0.0))) or (ruin_detected and d_sum1x <= 0.0):
        signal = "warning"
    elif ruin_detected or w_db["p_greater"] > 0.10 or (math.isfinite(amp_ratio) and amp_ratio > 5.0):
        signal = "caution"
    else:
        signal = "clear"

    if ruin_detected:
        ruin_who = "候选" if cand_ruined and not base_ruined else ("基线" if base_ruined and not cand_ruined else "候选与基线")
        summary_str = (
            f"{ruin_who}权益归零（≤-100%），对数复利不可用；"
            f"1xΔ={d_sum1x * 100:+.2f}%, Wilcoxon p={w_db['p_greater']:.4f}"
        )
    elif math.isfinite(amp_ratio):
        summary_str = (
            f"Δlog={d_log:+.4f}, 1xΔ={d_sum1x * 100:+.2f}%, 放大={amp_ratio:.2f}x, "
            f"Wilcoxon p={w_db['p_greater']:.4f}"
        )
    else:
        summary_str = f"Δlog={d_log:+.4f}, 1xΔ={d_sum1x * 100:+.2f}%, Wilcoxon p={w_db['p_greater']:.4f}"

    return {
        "signal": signal,
        "source": source,
        "noise_deadband": deadband,
        "ruin_detected": ruin_detected,
        "base_ruined": base_ruined,
        "cand_ruined": cand_ruined,
        **meta_counts,
        "base_log_wealth": b_log,
        "cand_log_wealth": c_log,
        "delta_log_wealth": d_log,
        "wealth_multiple_ratio": wealth_ratio,
        "base_sum_1x": b_sum1x,
        "cand_sum_1x": c_sum1x,
        "delta_sum_1x": d_sum1x,
        "compounding_amplification_ratio": amp_ratio,
        "base_pf_1x": _profit_factor(b_1x),
        "cand_pf_1x": _profit_factor(c_1x),
        "base_win_rate": sum(1 for r in b_1x if r > 0.0) / max(len(b_1x), 1),
        "cand_win_rate": sum(1 for r in c_1x if r > 0.0) / max(len(c_1x), 1),
        "wilcoxon_deadband": w_db,
        "wilcoxon_raw": w_raw,
        "paired_t_deadband": pt_db,
        "summary": summary_str,
    }


def _slice_era(base_s: Sequence[float], cand_s: Sequence[float], ppy: float) -> dict[str, Any]:
    b_log = math.fsum(base_s)
    c_log = math.fsum(cand_s)
    bm = sample_moments(base_s, periods_per_year=ppy)
    cm = sample_moments(cand_s, periods_per_year=ppy)
    return {
        "n_periods": len(base_s),
        "base_log_return": b_log,
        "cand_log_return": c_log,
        "delta_log_return": c_log - b_log,
        "base_compounded_return": math.expm1(b_log),
        "cand_compounded_return": math.expm1(c_log),
        "base_mdd": max_drawdown_from_logs(base_s),
        "cand_mdd": max_drawdown_from_logs(cand_s),
        "base_sr_ann_lo2002": bm.get("sr_ann_lo2002", float("nan")),
        "cand_sr_ann_lo2002": cm.get("sr_ann_lo2002", float("nan")),
        "beats_baseline": c_log > b_log,
    }


def eval_layer2(
    periods: loaders.PeriodReturnMatrix | None,
    candidate: str,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Layer 2: Discovery/Holdout era split & rolling sub-period beat ratio."""
    if periods is None or candidate not in periods.trials_log:
        return {"signal": "unavailable", "reason": "未提供 period_returns 数据"}
    n = len(periods.periods)
    if n < 4:
        return {"signal": "unavailable", "reason": f"周期数不足（T={n} < 4）"}

    ana = config["analysis"]
    ppy = float(ana["periods_per_year"])
    split_period = ana.get("split_period")
    if split_period:
        split_kind, split_key = loaders.parse_period_sort_key(split_period)
        first_kind, _ = loaders.parse_period_sort_key(periods.periods[0])
        if split_kind != first_kind:
            raise loaders.LoaderError(
                f"analysis.split_period {split_period!r} ({split_kind}) is incompatible with "
                f"period_returns format ({first_kind})"
            )
        split_idx = next(
            (i for i, p in enumerate(periods.periods) if loaders.parse_period_sort_key(p)[1] >= split_key),
            n,
        )
        if split_idx < 2 or (n - split_idx) < 2:
            return {
                "signal": "unavailable",
                "reason": (
                    f"显式切分点 {split_period!r} 两侧样本不足"
                    f"（discovery={split_idx}, holdout={n - split_idx}，各需 >= 2）"
                ),
                "requested_split_period": split_period,
                "discovery_n": split_idx,
                "holdout_n": n - split_idx,
                "summary": f"显式切分点 {split_period!r} 样本不足（{split_idx}/{n - split_idx}）",
            }
    else:
        split_idx = int(round(n * float(ana["discovery_ratio"])))
        split_idx = max(2, min(n - 2, split_idx))

    b_all = periods.baseline_log
    c_all = periods.trials_log[candidate]
    disc = _slice_era(b_all[:split_idx], c_all[:split_idx], ppy)
    hold = _slice_era(b_all[split_idx:], c_all[split_idx:], ppy)
    d_sr = disc["cand_sr_ann_lo2002"]
    h_sr = hold["cand_sr_ann_lo2002"]
    retention = (
        h_sr / d_sr
        if (math.isfinite(d_sr) and d_sr > 1e-9 and math.isfinite(h_sr))
        else float("nan")
    )

    subperiods = partition_subperiods(periods, int(ana["cscv_blocks"]))
    windows: list[dict[str, Any]] = []
    beat = lose = tie = pos_cand = 0
    for lbl, idxs in subperiods:
        bs = [b_all[i] for i in idxs]
        cs = [c_all[i] for i in idxs]
        bl = math.fsum(bs)
        cl = math.fsum(cs)
        dl = cl - bl
        if cl > 0.0:
            pos_cand += 1
        if dl > 1e-9:
            status = "beat"
            beat += 1
        elif dl < -1e-9:
            status = "lose"
            lose += 1
        else:
            status = "tie"
            tie += 1
        windows.append({
            "label": lbl,
            "n_periods": len(idxs),
            "base_log_return": bl,
            "cand_log_return": cl,
            "delta_log_return": dl,
            "cand_return": math.expm1(cl),
            "cand_mdd": max_drawdown_from_logs(cs),
            "status": status,
        })

    total_w = len(windows)
    changed_w = beat + lose
    beat_all = beat / total_w if total_w else 0.0
    beat_chg = beat / changed_w if changed_w else 0.0
    beats_both = bool(disc["beats_baseline"] and hold["beats_baseline"])

    if not hold["beats_baseline"] or beat_all < 0.40:
        signal = "warning"
    elif not beats_both or beat_all < 0.55:
        signal = "caution"
    else:
        signal = "clear"

    return {
        "signal": signal,
        "split_index": split_idx,
        "split_boundary_period": periods.periods[split_idx],
        "era_split": {
            "discovery": disc,
            "holdout": hold,
            "beats_both_eras": beats_both,
            "holdout_sr_retention": retention,
        },
        "rolling_subperiods": {
            "total_subperiods": total_w,
            "beat_count": beat,
            "lose_count": lose,
            "tie_count": tie,
            "beat_rate_all": beat_all,
            "beat_rate_changed": beat_chg,
            "cand_positive_subperiods": pos_cand,
            "worst_subperiod_return": min(w["cand_return"] for w in windows),
            "worst_subperiod_mdd": max(w["cand_mdd"] for w in windows),
            "windows": windows,
        },
        "summary": (
            f"发现/留出 Δlog={disc['delta_log_return']:+.3f}/{hold['delta_log_return']:+.3f}，"
            f"子周期胜出 {beat}/{total_w} ({beat_all * 100:.1f}%)"
        ),
    }


def eval_layer3(
    trades: loaders.TradeCycleTable | None,
    periods: loaders.PeriodReturnMatrix | None,
    candidate: str,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Layer 3: Outlier exTopK and Leave-One-Period-Out (LOPO) jackknife."""
    if trades is None and (periods is None or candidate not in periods.trials_log):
        return {"signal": "unavailable", "reason": "未提供 trade_cycles 或 period_returns 数据"}

    ks = tuple(int(k) for k in config["analysis"]["ex_top_k"])
    ruin_detected = False
    cand_ruined = False
    ex_top_k_status = "ok"
    if trades is not None:
        base_ruined = any(r <= -1.0 for r in trades.baseline_eq)
        cand_ruined = any(r <= -1.0 for r in trades.candidate_eq)
        ruin_detected = base_ruined or cand_ruined
        ex_source = "trade_cycles"
        if ruin_detected:
            ex_top_k_status = "unavailable_due_to_ruin"
            ex_res: dict[str, Any] = {
                "n_items": len(trades.trade_ids),
                "ex_top_k": {},
                "reason": "交易权益收益 <= -100%（归零爆仓），对数财富 exTopK 不可用",
            }
        else:
            log_diffs = [
                math.log1p(ce) - math.log1p(be)
                for ce, be in zip(trades.candidate_eq, trades.baseline_eq)
            ]
            add_diffs = [c - b for c, b in zip(trades.candidate_1x, trades.baseline_1x)]
            ex_res = ex_top_k_jackknife(log_diffs, add_diffs, trades.trade_ids, ks=ks)
    else:
        assert periods is not None
        b_s = periods.baseline_log
        c_s = periods.trials_log[candidate]
        log_diffs = [c - b for c, b in zip(c_s, b_s)]
        add_diffs = [math.expm1(c) - math.expm1(b) for c, b in zip(c_s, b_s)]
        ex_res = ex_top_k_jackknife(log_diffs, add_diffs, periods.periods, ks=ks)
        ex_source = "period_returns"

    lopo_res: dict[str, Any] | None = None
    if periods is not None and candidate in periods.trials_log:
        labels = periods.group_labels or periods.block_labels
        if labels is None:
            prefixes = [p[:4] for p in periods.periods]
            if len(set(prefixes)) >= 2 and all(len(y) == 4 and y.isdigit() for y in prefixes):
                labels = prefixes
            else:
                parts = partition_subperiods(
                    periods, min(6, max(2, int(config["analysis"]["cscv_blocks"])))
                )
                idx_to_lbl = {i: lbl for lbl, idxs in parts for i in idxs}
                labels = [idx_to_lbl[i] for i in range(len(periods.periods))]
        cand_by_g: dict[str, float] = {}
        base_by_g: dict[str, float] = {}
        for g, b_v, c_v in zip(labels, periods.baseline_log, periods.trials_log[candidate]):
            base_by_g[g] = base_by_g.get(g, 0.0) + b_v
            cand_by_g[g] = cand_by_g.get(g, 0.0) + c_v
        lopo_res = lopo_jackknife(cand_by_g, base_by_g)

    max_share_limit = float(config["thresholds"]["max_single_period_share"])
    ex_map = ex_res["ex_top_k"]
    ex1_ok = ex_map.get("exTop1", {}).get("stays_positive_log", True)
    ex3_ok = ex_map.get("exTop3", {}).get("stays_positive_log", True)
    ex5_ok = ex_map.get("exTop5", {}).get("stays_positive_log", True)
    max_share = lopo_res["max_single_period_share"] if lopo_res else float("nan")
    lopo_ratio = (
        lopo_res["positive_log_count"] / lopo_res["periods_count"]
        if lopo_res and lopo_res["periods_count"] > 0
        else 1.0
    )

    if (
        cand_ruined
        or (not ex1_ok)
        or (not ex3_ok)
        or lopo_ratio < 0.5
        or (math.isfinite(max_share) and max_share > max_share_limit)
    ):
        signal = "warning"
    elif ruin_detected or (not ex5_ok) or (lopo_res and not lopo_res.get("all_lopo_positive", True)):
        signal = "caution"
    else:
        signal = "clear"

    lopo_txt = (
        f"LOPO {lopo_res['positive_log_count']}/{lopo_res['periods_count']} 正"
        + (f"（最大单期 {max_share * 100:.1f}%）" if math.isfinite(max_share) else "")
        if lopo_res and lopo_res["periods_count"] > 0
        else "无 LOPO 分组"
    )
    ex_txt = (
        "exTopK 不可用（权益归零爆仓）"
        if ruin_detected
        else f"exTop3={'正' if ex3_ok else '转负'}，exTop5={'正' if ex5_ok else '转负'}"
    )
    return {
        "signal": signal,
        "ex_top_k_source": ex_source,
        "ex_top_k_status": ex_top_k_status,
        "ruin_detected": ruin_detected,
        "ex_top_k": ex_res,
        "lopo": lopo_res,
        "summary": f"{ex_txt}；{lopo_txt}",
    }
