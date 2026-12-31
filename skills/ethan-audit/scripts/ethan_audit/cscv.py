"""Combinatorially Symmetric Cross-Validation (CSCV/PBO) and jackknife tests."""

from __future__ import annotations

from collections.abc import Iterator
import itertools
import math
import random
from typing import Any, Sequence

from .stats_math import ZERO_STD_TOL, ZERO_VAR_TOL, rankdata_average


def _median(sorted_vals: Sequence[float]) -> float:
    n = len(sorted_vals)
    if n == 0:
        return float("nan")
    mid = n // 2
    if n % 2 == 1:
        return sorted_vals[mid]
    return 0.5 * (sorted_vals[mid - 1] + sorted_vals[mid])


def _iter_symmetric_sampled_splits(
    s_blocks: int,
    half: int,
    max_splits: int,
    seed: int,
) -> tuple[Iterator[tuple[int, ...]], int]:
    """Generate unique complementary (IS, OOS) split pairs preserving exact symmetry."""
    target_pairs = max(1, max_splits // 2)
    rng = random.Random(seed)
    others = list(range(1, s_blocks))
    seen: set[tuple[int, ...]] = set()
    pairs: list[tuple[tuple[int, ...], tuple[int, ...]]] = []
    all_set = set(range(s_blocks))
    max_attempts = target_pairs * 20 + 100
    attempts = 0
    while len(pairs) < target_pairs and attempts < max_attempts:
        attempts += 1
        chosen = (0,) + tuple(sorted(rng.sample(others, half - 1)))
        if chosen in seen:
            continue
        seen.add(chosen)
        comp = tuple(sorted(all_set - set(chosen)))
        pairs.append((chosen, comp))

    def _gen() -> Iterator[tuple[int, ...]]:
        for a, b in pairs:
            yield a
            yield b

    return _gen(), 2 * len(pairs)


def cscv_pbo(
    blocks: Sequence[Sequence[Sequence[float]]],
    strategy_names: Sequence[str],
    *,
    metric: str = "sharpe",
    purge_bars: int = 0,
    max_cscv_splits: int = 20000,
    strict_cscv_budget: bool = False,
    seed: int = 42,
    _screen: bool = True,
) -> dict[str, Any]:
    """Combinatorially Symmetric Cross-Validation (Bailey et al. 2014/2017).

    Streams splits without materializing full combinations and maintains O(M)
    per-trial rank statistics instead of O(M * K) rank lists.
    """
    s_blocks = len(blocks)
    if s_blocks < 2 or s_blocks % 2 != 0:
        raise ValueError(f"CSCV requires an even number of blocks >= 2, got {s_blocks}")
    m_total = len(strategy_names)
    if m_total < 2:
        raise ValueError(f"CSCV requires at least 2 strategies, got {m_total}")
    if metric not in ("sharpe", "mean", "sum"):
        raise ValueError(f"Unsupported CSCV metric: {metric}")
    if purge_bars < 0:
        raise ValueError(f"purge_bars must be >= 0, got {purge_bars}")
    if max_cscv_splits < 2:
        raise ValueError(f"max_cscv_splits must be >= 2, got {max_cscv_splits}")

    for s_idx, blk in enumerate(blocks):
        if len(blk) != m_total:
            raise ValueError(f"Block {s_idx}: expected {m_total} strategy columns, got {len(blk)}")
        col_lens = {len(col) for col in blk}
        if len(col_lens) != 1:
            raise ValueError(f"Block {s_idx}: strategy columns have mismatched lengths {sorted(col_lens)}")

    half = s_blocks // 2
    total_combinations = math.comb(s_blocks, half)
    if total_combinations > max_cscv_splits and strict_cscv_budget:
        return {
            "status": "unavailable",
            "reason_code": "cscv_budget_exceeded",
            "reason": (
                f"CSCV 组合数 C({s_blocks}, {half})={total_combinations} 超过严格预算上限 "
                f"max_cscv_splits={max_cscv_splits}"
            ),
            "metric": metric,
            "S_blocks": s_blocks,
            "total_combinations": total_combinations,
            "max_cscv_splits": max_cscv_splits,
            "sampling_mode": "budget_exceeded",
            "M_strategies": m_total,
        }

    min_block_len = min((len(blk[0]) for blk in blocks if blk), default=0)
    if purge_bars > 0 and min_block_len <= 2 * purge_bars + 4:
        return {
            "status": "unavailable",
            "reason_code": "purge_infeasible",
            "reason": (
                f"块长度不足以完成请求的边界清洗（min_block_len={min_block_len} <= "
                f"2*purge_bars+4={2 * purge_bars + 4}）"
            ),
            "metric": metric,
            "S_blocks": s_blocks,
            "requested_purge_bars_per_side": purge_bars,
            "applied_purge_bars_per_side": 0,
            "min_block_len": min_block_len,
            "M_strategies": m_total,
        }

    purged_all: list[list[Sequence[float]]] = []
    for blk in blocks:
        if purge_bars > 0:
            purged_all.append([col[purge_bars:-purge_bars] for col in blk])
        else:
            purged_all.append(list(blk))

    active_idx: list[int] = []
    excluded_degenerate: list[str] = []
    if metric == "sharpe":
        for m in range(m_total):
            full_col = [v for s in range(s_blocks) for v in purged_all[s][m]]
            n_full = len(full_col)
            if n_full < 2:
                excluded_degenerate.append(strategy_names[m])
                continue
            mu = math.fsum(full_col) / n_full
            ss = math.fsum((v - mu) ** 2 for v in full_col)
            sd = math.sqrt(ss / (n_full - 1))
            if sd > ZERO_STD_TOL and (ss / n_full) > ZERO_VAR_TOL:
                active_idx.append(m)
            else:
                excluded_degenerate.append(strategy_names[m])
    else:
        active_idx = list(range(m_total))

    active_names = [strategy_names[m] for m in active_idx]
    m_strats = len(active_idx)
    if m_strats < 2:
        return {
            "status": "unavailable",
            "reason_code": "insufficient_active_trials",
            "reason": (
                f"剔除零方差退化列后有效候选不足 2 个（active={m_strats}, "
                f"excluded={excluded_degenerate}）"
            ),
            "metric": metric,
            "S_blocks": s_blocks,
            "requested_purge_bars_per_side": purge_bars,
            "applied_purge_bars_per_side": purge_bars,
            "min_block_len": min_block_len,
            "M_strategies": m_total,
            "M_active_strategies": m_strats,
            "active_strategies": active_names,
            "excluded_degenerate_strategies": excluded_degenerate,
        }

    purged = [[purged_all[s][m] for m in active_idx] for s in range(s_blocks)]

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

    degenerate_split_cells = 0

    def _scores_from_stats(n_obs: int, u_sum: list[float], u_sq: list[float]) -> list[float]:
        nonlocal degenerate_split_cells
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
                if sd > ZERO_STD_TOL:
                    out[m] = mean_val / sd
                else:
                    degenerate_split_cells += 1
                    if mean_val < -ZERO_STD_TOL:
                        out[m] = -1e18
                    elif mean_val > ZERO_STD_TOL:
                        out[m] = 1e18
                    else:
                        out[m] = 0.0
        return out

    if total_combinations <= max_cscv_splits:
        sampling_mode = "exact"
        split_iter: Iterator[tuple[int, ...]] = itertools.combinations(range(s_blocks), half)
        n_splits = total_combinations
    else:
        sampling_mode = "sampled_approx"
        split_iter, n_splits = _iter_symmetric_sampled_splits(
            s_blocks, half, max_cscv_splits, seed
        )

    is_best_scores: list[float] = []
    oos_best_scores: list[float] = []
    rel_ranks: list[float] = []
    logits: list[float] = []
    pbo_le_acc = 0.0
    pbo_lt_acc = 0.0
    oos_loss_acc = 0.0
    winner_counts = [0.0] * m_strats
    per_strat_rank_sum = [0.0] * m_strats
    per_strat_rank_sq = [0.0] * m_strats
    per_strat_oos_pos = [0] * m_strats

    for is_idx in split_iter:
        n_is = sum(blk_n[s] for s in is_idx)
        n_oos = tot_n - n_is
        is_u = [math.fsum(blk_u_sum[s][m] for s in is_idx) for m in range(m_strats)]
        is_q = [math.fsum(blk_u_sq[s][m] for s in is_idx) for m in range(m_strats)]
        oos_u = [tot_u_sum[m] - is_u[m] for m in range(m_strats)]
        oos_q = [tot_u_sq[m] - is_q[m] for m in range(m_strats)]

        j_is = _scores_from_stats(n_is, is_u, is_q)
        j_oos = _scores_from_stats(n_oos, oos_u, oos_q)

        best_val = max(j_is)
        tie_tol = 1e-12 * max(1.0, abs(best_val))
        winners = [m for m in range(m_strats) if abs(j_is[m] - best_val) <= tie_tol]
        w_weight = 1.0 / len(winners)

        ranks_oos, _ = rankdata_average(j_oos)
        denom = m_strats + 1.0
        for m in range(m_strats):
            w_m = ranks_oos[m] / denom
            per_strat_rank_sum[m] += w_m
            per_strat_rank_sq[m] += w_m * w_m
            if j_oos[m] > 0.0:
                per_strat_oos_pos[m] += 1

        split_oos_score = math.fsum(j_oos[m] for m in winners) * w_weight
        split_w_bar = math.fsum(ranks_oos[m] / denom for m in winners) * w_weight
        split_logit = math.fsum(
            math.log((ranks_oos[m] / denom) / (1.0 - ranks_oos[m] / denom))
            for m in winners
        ) * w_weight
        for m in winners:
            winner_counts[m] += w_weight
            wm = ranks_oos[m] / denom
            lg = math.log(wm / (1.0 - wm))
            if lg <= 0.0:
                pbo_le_acc += w_weight
            if lg < 0.0:
                pbo_lt_acc += w_weight
            if j_oos[m] < 0.0:
                oos_loss_acc += w_weight

        is_best_scores.append(best_val)
        oos_best_scores.append(split_oos_score)
        rel_ranks.append(split_w_bar)
        logits.append(split_logit)

    pbo_le = pbo_le_acc / n_splits
    pbo_lt = pbo_lt_acc / n_splits
    oos_loss_prob = oos_loss_acc / n_splits

    x_mean = math.fsum(is_best_scores) / n_splits
    y_mean = math.fsum(oos_best_scores) / n_splits
    sxx = math.fsum((x - x_mean) ** 2 for x in is_best_scores)
    if sxx > 1e-18 and n_splits > 1:
        sxy = math.fsum(
            (x - x_mean) * (y - y_mean) for x, y in zip(is_best_scores, oos_best_scores, strict=True)
        )
        slope = sxy / sxx
        intercept = y_mean - slope * x_mean
        ss_res = math.fsum(
            (y - (intercept + slope * x)) ** 2
            for x, y in zip(is_best_scores, oos_best_scores, strict=True)
        )
        ss_tot = math.fsum((y - y_mean) ** 2 for y in oos_best_scores)
        r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-18 else 0.0
    else:
        slope, intercept, r2 = float("nan"), y_mean, float("nan")

    per_trial: dict[str, dict[str, Any]] = {}
    for m, name in enumerate(active_names):
        mean_r = per_strat_rank_sum[m] / n_splits
        var_r = max(0.0, per_strat_rank_sq[m] / n_splits - mean_r * mean_r)
        per_trial[name] = {
            "is_winner_splits": winner_counts[m],
            "is_winner_share": winner_counts[m] / n_splits,
            "oos_rel_rank_mean": mean_r,
            "oos_rel_rank_std": math.sqrt(var_r),
            "oos_positive_rate": per_strat_oos_pos[m] / n_splits,
        }

    # Sensitivity only: a hindsight screen must never replace the original PBO.
    screen = None
    if _screen:
        weak = {name for name, row in per_trial.items()
                if row["is_winner_splits"] == 0 and row["oos_positive_rate"] <= .05}
        keep = [i for i in active_idx if strategy_names[i] not in weak]
        if weak and len(keep) < 2:
            screen = {"excluded": sorted(weak), "remaining_active": len(keep),
                      "pbo_filtered": None, "delta": None, "warning": True,
                      "reason": "insufficient_active_after_pruning",
                      "rule": "no_IS_wins_and_OOS_positive_rate_le_0.05"}
        elif weak:
            clean = cscv_pbo([[blk[i] for i in keep] for blk in blocks],
                             [strategy_names[i] for i in keep], metric=metric, purge_bars=purge_bars,
                             max_cscv_splits=max_cscv_splits, strict_cscv_budget=strict_cscv_budget,
                             seed=seed, _screen=False)
            delta = clean["pbo"] - pbo_le
            screen = {"excluded": sorted(weak), "remaining_active": len(keep),
                      "pbo_filtered": clean["pbo"], "delta": delta,
                      "warning": delta >= .10, "rule": "no_IS_wins_and_OOS_positive_rate_le_0.05"}

    top_winners = sorted(
        [(active_names[m], winner_counts[m]) for m in range(m_strats) if winner_counts[m] > 0],
        key=lambda item: (-item[1], item[0]),
    )[:10]

    return {
        "status": "ok",
        "metric": metric,
        "sampling_mode": sampling_mode,
        "total_combinations": total_combinations,
        "max_cscv_splits": max_cscv_splits,
        "S_blocks": s_blocks,
        "purge_bars_per_side": purge_bars,
        "requested_purge_bars_per_side": purge_bars,
        "applied_purge_bars_per_side": purge_bars,
        "min_block_len": min_block_len,
        "purged_blocks_count": s_blocks if purge_bars > 0 else 0,
        "M_strategies": m_total,
        "M_active_strategies": m_strats,
        "active_strategies": active_names,
        "excluded_degenerate_strategies": excluded_degenerate,
        "degenerate_split_cells": degenerate_split_cells,
        "n_splits": n_splits,
        "pbo": pbo_le,
        "pool_sensitivity": screen,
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
    if len(lbls) != n:
        raise ValueError("labels must match length of log_diffs")
    total_log = math.fsum(log_diffs)
    total_add = math.fsum(additive_diffs)

    order_log = sorted(range(n), key=lambda i: -log_diffs[i])
    order_add = sorted(range(n), key=lambda i: -additive_diffs[i])

    ex_results: dict[str, Any] = {}
    unique_ks = list(dict.fromkeys(int(k) for k in ks))
    for k in unique_ks:
        if k >= n:
            ex_results[f"exTop{k}"] = {
                "k": k,
                "status": "insufficient_sample",
                "removed_count": min(k, n),
                "remaining_count": 0,
                "remaining_delta_log": None,
                "remaining_delta_additive": None,
                "stays_positive_log": None,
                "stays_positive_additive": None,
            }
        else:
            top_log = math.fsum(log_diffs[i] for i in order_log[:k])
            top_add = math.fsum(additive_diffs[i] for i in order_add[:k])
            rem_log = total_log - top_log
            rem_add = total_add - top_add
            ex_results[f"exTop{k}"] = {
                "k": k,
                "status": "ok",
                "removed_count": k,
                "remaining_count": n - k,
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
    """Leave-One-Period-Out jackknife in O(P) time and single-period max share."""
    periods = sorted(set(period_cand_logs) & set(period_base_logs))
    if not periods:
        return {"periods_count": 0, "positive_log_count": 0, "details": []}

    deltas = {p: period_cand_logs[p] - period_base_logs[p] for p in periods}
    total_delta = math.fsum(deltas.values())
    details: list[dict[str, Any]] = []
    pos_cnt = 0

    for drop_p in periods:
        rem_d = total_delta - deltas[drop_p]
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
