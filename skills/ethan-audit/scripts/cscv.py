"""Combinatorially Symmetric Cross-Validation (CSCV/PBO) and jackknife tests."""

from __future__ import annotations

import itertools
import math
from typing import Any, Sequence

from stats_math import rankdata_average


def _median(sorted_vals: Sequence[float]) -> float:
    n = len(sorted_vals)
    if n == 0:
        return float("nan")
    mid = n // 2
    if n % 2 == 1:
        return sorted_vals[mid]
    return 0.5 * (sorted_vals[mid - 1] + sorted_vals[mid])


def cscv_pbo(
    blocks: Sequence[Sequence[Sequence[float]]],
    strategy_names: Sequence[str],
    *,
    metric: str = "sharpe",
    purge_bars: int = 0,
) -> dict[str, Any]:
    """Combinatorially Symmetric Cross-Validation (Bailey et al. 2014/2017).

    `blocks` has shape [S][M][n_b] (S contiguous blocks, M strategies).
    `purge_bars` trims `purge_bars` observations from both ends of each block
    when the block has > 2 * purge_bars + 4 observations, creating a
    2 * purge_bars seam purge gap for stateful strategies.
    """
    s_blocks = len(blocks)
    if s_blocks < 2 or s_blocks % 2 != 0:
        raise ValueError(f"CSCV requires an even number of blocks >= 2, got {s_blocks}")
    m_strats = len(strategy_names)
    if m_strats < 2:
        raise ValueError(f"CSCV requires at least 2 strategies, got {m_strats}")
    if metric not in ("sharpe", "mean", "sum"):
        raise ValueError(f"Unsupported CSCV metric: {metric}")
    if purge_bars < 0:
        raise ValueError(f"purge_bars must be >= 0, got {purge_bars}")

    min_block_len = min((len(blk[0]) for blk in blocks if blk), default=0)
    if purge_bars > 0 and min_block_len <= 2 * purge_bars + 4:
        return {
            "status": "unavailable",
            "reason": (
                f"块长度不足以完成请求的边界清洗（min_block_len={min_block_len} <= "
                f"2*purge_bars+4={2 * purge_bars + 4}）"
            ),
            "metric": metric,
            "S_blocks": s_blocks,
            "requested_purge_bars_per_side": purge_bars,
            "applied_purge_bars_per_side": 0,
            "min_block_len": min_block_len,
            "M_strategies": m_strats,
        }

    purged: list[list[list[float]]] = []
    for blk in blocks:
        if len(blk) != m_strats:
            raise ValueError(f"Expected {m_strats} strategy columns per block, got {len(blk)}")
        if purge_bars > 0:
            purged.append([list(col[purge_bars:-purge_bars]) for col in blk])
        else:
            purged.append([list(col) for col in blk])

    col_shifts = [0.0] * m_strats
    for m in range(m_strats):
        total_n = sum(len(purged[s][m]) for s in range(s_blocks))
        if total_n > 0:
            col_shifts[m] = math.fsum(
                math.fsum(purged[s][m]) for s in range(s_blocks)
            ) / total_n

    blk_n = [len(purged[s][0]) for s in range(s_blocks)]
    blk_u_sum = [[0.0] * m_strats for _ in range(s_blocks)]
    blk_u_sq = [[0.0] * m_strats for _ in range(s_blocks)]
    for s in range(s_blocks):
        for m in range(m_strats):
            shift = col_shifts[m]
            col = purged[s][m]
            blk_u_sum[s][m] = math.fsum(v - shift for v in col)
            blk_u_sq[s][m] = math.fsum((v - shift) ** 2 for v in col)

    tot_n = sum(blk_n)
    tot_u_sum = [math.fsum(blk_u_sum[s][m] for s in range(s_blocks)) for m in range(m_strats)]
    tot_u_sq = [math.fsum(blk_u_sq[s][m] for s in range(s_blocks)) for m in range(m_strats)]

    def _scores_from_stats(n_obs: int, u_sum: list[float], u_sq: list[float]) -> list[float]:
        out = [0.0] * m_strats
        if n_obs <= 0:
            return out
        for m in range(m_strats):
            mean_val = col_shifts[m] + u_sum[m] / n_obs
            if metric == "mean":
                out[m] = mean_val
            elif metric == "sum":
                out[m] = mean_val * n_obs
            elif n_obs > 1:
                ss = u_sq[m] - (u_sum[m] * u_sum[m]) / n_obs
                sd = math.sqrt(max(ss, 0.0) / (n_obs - 1))
                out[m] = (mean_val / sd) if sd > 1e-12 else 0.0
        return out

    half = s_blocks // 2
    splits = list(itertools.combinations(range(s_blocks), half))
    n_splits = len(splits)

    is_best_scores: list[float] = []
    oos_best_scores: list[float] = []
    rel_ranks: list[float] = []
    logits: list[float] = []
    winner_counts = [0] * m_strats
    per_strat_ranks: list[list[float]] = [[] for _ in range(m_strats)]
    per_strat_oos_pos = [0] * m_strats

    for is_idx in splits:
        n_is = sum(blk_n[s] for s in is_idx)
        n_oos = tot_n - n_is
        is_u = [math.fsum(blk_u_sum[s][m] for s in is_idx) for m in range(m_strats)]
        is_q = [math.fsum(blk_u_sq[s][m] for s in is_idx) for m in range(m_strats)]
        oos_u = [tot_u_sum[m] - is_u[m] for m in range(m_strats)]
        oos_q = [tot_u_sq[m] - is_q[m] for m in range(m_strats)]

        j_is = _scores_from_stats(n_is, is_u, is_q)
        j_oos = _scores_from_stats(n_oos, oos_u, oos_q)

        best_m = 0
        best_val = j_is[0]
        for m in range(1, m_strats):
            if j_is[m] > best_val:
                best_val = j_is[m]
                best_m = m

        winner_counts[best_m] += 1
        is_best_scores.append(best_val)
        oos_best_scores.append(j_oos[best_m])

        ranks_oos, _ = rankdata_average(j_oos)
        denom = m_strats + 1.0
        for m in range(m_strats):
            w_m = ranks_oos[m] / denom
            per_strat_ranks[m].append(w_m)
            if j_oos[m] > 0.0:
                per_strat_oos_pos[m] += 1

        w_bar = ranks_oos[best_m] / denom
        rel_ranks.append(w_bar)
        logits.append(math.log(w_bar / (1.0 - w_bar)))

    pbo_le = sum(1 for v in logits if v <= 0.0) / n_splits
    pbo_lt = sum(1 for v in logits if v < 0.0) / n_splits
    oos_loss_prob = sum(1 for v in oos_best_scores if v < 0.0) / n_splits

    x_mean = math.fsum(is_best_scores) / n_splits
    y_mean = math.fsum(oos_best_scores) / n_splits
    sxx = math.fsum((x - x_mean) ** 2 for x in is_best_scores)
    if sxx > 1e-18 and n_splits > 1:
        sxy = math.fsum(
            (x - x_mean) * (y - y_mean) for x, y in zip(is_best_scores, oos_best_scores)
        )
        slope = sxy / sxx
        intercept = y_mean - slope * x_mean
        ss_res = math.fsum(
            (y - (intercept + slope * x)) ** 2
            for x, y in zip(is_best_scores, oos_best_scores)
        )
        ss_tot = math.fsum((y - y_mean) ** 2 for y in oos_best_scores)
        r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-18 else 0.0
    else:
        slope, intercept, r2 = 0.0, y_mean, 0.0

    per_trial: dict[str, dict[str, Any]] = {}
    for m, name in enumerate(strategy_names):
        sr_ranks = sorted(per_strat_ranks[m])
        per_trial[name] = {
            "is_winner_splits": winner_counts[m],
            "is_winner_share": winner_counts[m] / n_splits,
            "oos_rel_rank_median": _median(sr_ranks),
            "oos_rel_rank_mean": math.fsum(sr_ranks) / n_splits,
            "oos_positive_rate": per_strat_oos_pos[m] / n_splits,
        }

    top_winners = sorted(
        [(strategy_names[m], winner_counts[m]) for m in range(m_strats) if winner_counts[m] > 0],
        key=lambda item: (-item[1], item[0]),
    )[:10]

    return {
        "status": "ok",
        "metric": metric,
        "S_blocks": s_blocks,
        "purge_bars_per_side": purge_bars,
        "requested_purge_bars_per_side": purge_bars,
        "applied_purge_bars_per_side": purge_bars,
        "min_block_len": min_block_len,
        "purged_blocks_count": s_blocks if purge_bars > 0 else 0,
        "M_strategies": m_strats,
        "n_splits": n_splits,
        "pbo": pbo_le,
        "pbo_strict_lt_half": pbo_lt,
        "median_oos_rank": _median(sorted(rel_ranks)),
        "mean_oos_rank": math.fsum(rel_ranks) / n_splits,
        "oos_logit_median": _median(sorted(logits)),
        "oos_logit_mean": math.fsum(logits) / n_splits,
        "oos_loss_prob": oos_loss_prob,
        "degradation_slope": slope,
        "degradation_intercept": intercept,
        "degradation_r2": r2,
        "mean_is_winner_score": x_mean,
        "mean_oos_winner_score": y_mean,
        "top_is_winners": top_winners,
        "per_trial": per_trial,
    }


def ex_top_k_jackknife(
    log_diffs: Sequence[float],
    additive_diffs: Sequence[float],
    labels: Sequence[str] | None = None,
    *,
    ks: Sequence[int] = (1, 3, 5),
) -> dict[str, Any]:
    """Remove top-k positive contributors to test outlier concentration."""
    n = len(log_diffs)
    if n != len(additive_diffs):
        raise ValueError("log_diffs and additive_diffs must have equal length")
    lbls = list(labels) if labels is not None else [str(i) for i in range(n)]
    total_log = math.fsum(log_diffs)
    total_add = math.fsum(additive_diffs)

    order_log = sorted(range(n), key=lambda i: -log_diffs[i])
    order_add = sorted(range(n), key=lambda i: -additive_diffs[i])

    ex_results: dict[str, Any] = {}
    for k in ks:
        top_log = math.fsum(log_diffs[i] for i in order_log[:k])
        top_add = math.fsum(additive_diffs[i] for i in order_add[:k])
        rem_log = total_log - top_log
        rem_add = total_add - top_add
        ex_results[f"exTop{k}"] = {
            "removed_count": min(k, n),
            "remaining_delta_log": rem_log,
            "remaining_delta_additive": rem_add,
            "stays_positive_log": rem_log > 0.0,
            "stays_positive_additive": rem_add > 0.0,
        }

    top_items = [
        {"label": lbls[i], "log_diff": log_diffs[i], "additive_diff": additive_diffs[i]}
        for i in order_log[:5]
    ]
    return {
        "n_items": n,
        "total_delta_log": total_log,
        "total_delta_additive": total_add,
        "ex_top_k": ex_results,
        "top_contributors": top_items,
    }


def lopo_jackknife(
    period_cand_logs: dict[str, float],
    period_base_logs: dict[str, float],
) -> dict[str, Any]:
    """Leave-One-Period-Out jackknife and single-period max contribution share."""
    periods = sorted(set(period_cand_logs) & set(period_base_logs))
    if not periods:
        return {"periods_count": 0, "positive_log_count": 0, "details": []}

    deltas = {p: period_cand_logs[p] - period_base_logs[p] for p in periods}
    total_delta = math.fsum(deltas.values())
    details: list[dict[str, Any]] = []
    pos_cnt = 0

    for drop_p in periods:
        rem_c = math.fsum(period_cand_logs[p] for p in periods if p != drop_p)
        rem_b = math.fsum(period_base_logs[p] for p in periods if p != drop_p)
        rem_d = rem_c - rem_b
        if rem_d > 0.0:
            pos_cnt += 1
        details.append({
            "dropped_period": drop_p,
            "dropped_delta_log": deltas[drop_p],
            "remaining_delta_log": rem_d,
            "positive_log": rem_d > 0.0,
        })

    worst = min(details, key=lambda r: r["remaining_delta_log"])
    max_share = (
        worst["dropped_delta_log"] / total_delta
        if abs(total_delta) > 1e-12
        else float("nan")
    )
    return {
        "periods_count": len(periods),
        "positive_log_count": pos_cnt,
        "all_lopo_positive": pos_cnt == len(periods),
        "total_delta_log": total_delta,
        "worst_dropped_period": worst["dropped_period"],
        "worst_remaining_delta_log": worst["remaining_delta_log"],
        "max_single_period_share": max_share,
        "per_period_delta_log": deltas,
        "details": details,
    }
