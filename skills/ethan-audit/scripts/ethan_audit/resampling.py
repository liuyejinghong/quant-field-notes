"""Politis-Romano stationary block bootstrap, O(B) streaming Hansen SPA + joint maxT.

Uses exact O(T) circular recurrence for Hansen (2005) HAC long-run variance,
O(B) column-streaming SPA/RC/joint-maxT accumulation, and circular prefix sums
over geometric block runs.
"""

from __future__ import annotations

from array import array
from bisect import bisect_left
import math
import random
from operator import itemgetter, sub
from typing import Any, Iterable, Iterator, Sequence

from .cscv import cscv_pbo, ex_top_k_jackknife, lopo_jackknife
from .math_core import hansen_hac_long_run_var
from .stats_math import ZERO_STD_TOL

__all__ = [
    "calmar_from_log_returns",
    "cscv_pbo",
    "ex_top_k_jackknife",
    "hansen_hac_long_run_var",
    "hansen_spa_test",
    "lopo_jackknife",
    "stationary_block_bootstrap_runs",
    "stationary_bootstrap_paired_test",
]


def _percentile(sorted_vals: Sequence[float], pct: float) -> float:
    n = len(sorted_vals)
    if n == 0:
        return float("nan")
    if n == 1:
        return sorted_vals[0]
    pos = (pct / 100.0) * (n - 1)
    lo = int(math.floor(pos))
    hi = min(n - 1, lo + 1)
    frac = pos - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def stationary_block_bootstrap_runs(
    n_obs: int,
    mean_block_len: float,
    *,
    n_boot: int = 2000,
    seed: int = 42,
) -> list[list[tuple[int, int]]]:
    """Generate Politis-Romano (1994) circular stationary bootstrap block runs."""
    return list(_stationary_runs(n_obs, mean_block_len, n_boot, seed))


def _stationary_runs(n_obs: int, mean_block_len: float, n_boot: int, seed: int) -> Iterator[list[tuple[int, int]]]:
    if n_obs <= 0:
        raise ValueError("n_obs must be positive")
    if not math.isfinite(mean_block_len) or mean_block_len < 1.0:
        raise ValueError(f"mean_block_len must be finite and >= 1.0, got {mean_block_len!r}")
    p_new = min(1.0, max(1e-9, 1.0 / float(mean_block_len)))
    rng = random.Random(seed)
    log_q = math.log(1.0 - p_new) if p_new < 1.0 else None

    for _ in range(n_boot):
        runs: list[tuple[int, int]] = []
        remaining = n_obs
        while remaining > 0:
            start = rng.randrange(n_obs)
            if log_q is None:
                length = 1
            else:
                u = rng.random()
                length = 1 + int(math.log(1.0 - u) / log_q) if u > 0.0 else 1
            if length > remaining:
                length = remaining
            runs.append((start, length))
            remaining -= length
        yield runs


def _circular_prefix_sum(values: Sequence[float]) -> array:
    n = len(values)
    pref = array("d", [0.0]) * (2 * n + 1)
    acc = 0.0
    for i in range(n):
        acc += values[i]
        pref[i + 1] = acc
    for i in range(n):
        acc += values[i]
        pref[n + i + 1] = acc
    return pref


def calmar_from_log_returns(
    log_returns: Sequence[float],
    periods_per_year: float,
) -> float | None:
    """Compute Calmar ratio (CAGR / max drawdown); returns None when max_dd <= 1e-9."""
    n = len(log_returns)
    if n == 0:
        return None
    return _block_calmar(log_returns, [(0, n)], n, periods_per_year)


def _block_calmar(path, runs, n, periods_per_year):
    # Traverse in the original order. exp is monotone, so only the minimum
    # log gap needs conversion. A slice is bounded by one block, never B*T.
    cum = peak = minimum = 0.0
    for start, length in runs:
        for r in path[start:start + length]:
            cum += r
            if cum > peak:
                peak = cum
            elif cum - peak < minimum:
                minimum = cum - peak
    max_dd = 1.0 - math.exp(minimum)
    if max_dd <= 1e-9:
        return None
    years = max(n / float(periods_per_year), 1e-9)
    ratio = cum / years
    cagr = math.expm1(min(ratio, 700.0)) if ratio >= -700.0 else -1.0
    return cagr / max_dd


def stationary_bootstrap_paired_test(
    r_cand: Sequence[float],
    r_base: Sequence[float],
    *,
    mean_block_len: float,
    periods_per_year: float = 252.0,
    n_boot: int = 2000,
    seed: int = 42,
    boot_runs: Iterable[list[tuple[int, int]]] | None = None,
) -> dict[str, Any]:
    """Politis-Romano Stationary Block Bootstrap paired test for excess return & Calmar."""
    n = len(r_cand)
    if n != len(r_base) or n < 4:
        raise ValueError(f"Paired series must have equal length >= 4, got {n} and {len(r_base)}")

    d = array("d", (c - b for c, b in zip(r_cand, r_base, strict=True)))
    d_sum_obs = math.fsum(d)
    d_mean_obs = d_sum_obs / n
    d_var_obs = math.fsum((v - d_mean_obs) ** 2 for v in d) / (n - 1)
    d_std_obs = math.sqrt(max(d_var_obs, 0.0))

    runs_list = boot_runs if boot_runs is not None else _stationary_runs(n, mean_block_len, n_boot, seed)
    pref_d = _circular_prefix_sum(d)
    pref_d2 = _circular_prefix_sum([v * v for v in d])
    rc2 = list(r_cand) * 2
    rb2 = list(r_base) * 2

    d_boot_means: list[float] = []
    d_boot_sds: list[float] = []
    d_cal_boot: list[float] = []

    for runs in runs_list:
        s1 = math.fsum(pref_d[st + ln] - pref_d[st] for st, ln in runs)
        s2 = math.fsum(pref_d2[st + ln] - pref_d2[st] for st, ln in runs)
        mu_b = s1 / n
        var_b = max(0.0, (s2 - s1 * s1 / n) / (n - 1))
        d_boot_means.append(mu_b)
        d_boot_sds.append(math.sqrt(var_b))

        cal_c_b = _block_calmar(rc2, runs, n, periods_per_year)
        cal_b_b = _block_calmar(rb2, runs, n, periods_per_year)
        if cal_c_b is not None and cal_b_b is not None:
            d_cal_boot.append(cal_c_b - cal_b_b)

    b_count = len(d_boot_means)
    p_onesided = (
        1 + sum(1 for m in d_boot_means if (m - d_mean_obs) >= d_mean_obs)
    ) / (b_count + 1)

    bm_mean = math.fsum(d_boot_means) / b_count
    boot_se = math.sqrt(
        math.fsum((m - bm_mean) ** 2 for m in d_boot_means) / max(b_count - 1, 1)
    )
    omega_sq = hansen_hac_long_run_var([d], mean_block_len)[0]
    omega_hac = math.sqrt(omega_sq) if omega_sq > 1e-18 else (boot_se * math.sqrt(n))
    excess_degenerate = d_std_obs <= ZERO_STD_TOL
    if omega_hac > ZERO_STD_TOL:
        t_hac = math.sqrt(n) * d_mean_obs / omega_hac
    elif abs(d_mean_obs) <= ZERO_STD_TOL:
        t_hac = 0.0
    else:
        t_hac = float("nan")

    if d_std_obs > ZERO_STD_TOL:
        t_obs = d_mean_obs / (d_std_obs / math.sqrt(n))
        ge_cnt = sum(
            1
            for mb, sb in zip(d_boot_means, d_boot_sds, strict=True)
            if sb > ZERO_STD_TOL and ((mb - d_mean_obs) / (sb / math.sqrt(n))) >= t_obs
        )
        p_studentized = (1 + ge_cnt) / (b_count + 1)
    else:
        t_obs = float("nan") if abs(d_mean_obs) > ZERO_STD_TOL else 0.0
        p_studentized = float("nan")

    cal_c_obs = calmar_from_log_returns(r_cand, periods_per_year)
    cal_b_obs = calmar_from_log_returns(r_base, periods_per_year)
    if cal_c_obs is not None and cal_b_obs is not None:
        d_cal_obs: float | None = cal_c_obs - cal_b_obs
        calmar_reason_code: str | None = None
    else:
        d_cal_obs = None
        calmar_reason_code = "CALMAR_UNDEFINED_NO_DRAWDOWN"

    sorted_sums = sorted(m * n for m in d_boot_means)
    if d_cal_boot:
        sorted_cal = sorted(d_cal_boot)
        cal_ci95: list[float | None] = [_percentile(sorted_cal, 2.5), _percentile(sorted_cal, 97.5)]
        p_cal_le_zero: float | None = (1 + sum(1 for v in d_cal_boot if v <= 0.0)) / (len(d_cal_boot) + 1)
    else:
        cal_ci95 = [None, None]
        p_cal_le_zero = None

    return {
        "status": "degenerate_zero_variance" if excess_degenerate else "ok",
        "T": n,
        "mean_block_len": float(mean_block_len),
        "n_boot": b_count,
        "obs_excess_sum": d_sum_obs,
        "obs_excess_mean": d_mean_obs,
        "boot_se_mean": boot_se,
        "t_hac": t_hac,
        "t_obs_iid": t_obs,
        "excess_sum_ci95": [_percentile(sorted_sums, 2.5), _percentile(sorted_sums, 97.5)],
        "p_excess_onesided": p_onesided,
        "p_excess_studentized": p_studentized,
        "obs_calmar_cand": cal_c_obs,
        "obs_calmar_base": cal_b_obs,
        "obs_excess_calmar": d_cal_obs,
        "calmar_reason_code": calmar_reason_code,
        "calmar_boot_valid_count": len(d_cal_boot),
        "excess_calmar_ci95": cal_ci95,
        "p_excess_calmar_le_zero": p_cal_le_zero,
    }


def stream_joint_bootstrap(candidate, baseline, groups, *, mean_block_len, periods_per_year, n_boot, seed):
    """Generate each run once. Preserve all column means for the HAC fallback."""
    n = len(candidate)
    columns = [col for group in groups for col in group]
    means = [array("d") for _ in columns]

    def shared_runs():
        prefixes = [_circular_prefix_sum(col) for col in columns]
        for runs in _stationary_runs(n, mean_block_len, n_boot, seed):
            if len(runs) == 1:
                i, k = runs[0]
                for pref, dest in zip(prefixes, means):
                    dest.append((pref[i+k] - pref[i]) / n)
            else:
                # The same gather indices serve all columns; fsum order is unchanged.
                starts = itemgetter(*(i for i, k in runs))
                ends = itemgetter(*(i+k for i, k in runs))
                for pref, dest in zip(prefixes, means):
                    dest.append(math.fsum(map(sub, ends(pref), starts(pref))) / n)
            yield runs

    if baseline is None:
        for _ in shared_runs():
            pass
        return {"status": "unavailable", "reason": "standalone", "n_boot": n_boot,
                "mean_block_len": mean_block_len}, means
    paired = stationary_bootstrap_paired_test(
        candidate, baseline, mean_block_len=mean_block_len, periods_per_year=periods_per_year,
        boot_runs=shared_runs(),
    )
    return paired, means


def hansen_spa_test(
    excess_columns: Sequence[Sequence[float]],
    strategy_names: Sequence[str],
    *,
    mean_block_len: float,
    n_boot: int = 2000,
    seed: int = 42,
    boot_runs: list[list[tuple[int, int]]] | None = None,
    candidate_name: str | None = None,
    column_means: Sequence[Sequence[float]] | None = None,
) -> dict[str, Any]:
    """Column-streaming O(B) Hansen (2005) SPA, White (2000) RC, and joint maxT test.

    Streams one trial column at a time across the shared stationary bootstrap runs,
    updating 5 length-B max arrays (`max_lower`, `max_consistent`, `max_upper`,
    `max_white_rc`, and `max_joint_t`) in O(B) memory instead of storing O(B * M).
    """
    m_count = len(excess_columns)
    if m_count == 0 or len(strategy_names) != m_count:
        raise ValueError("excess_columns and strategy_names must be non-empty and match in length")
    n_obs = len(excess_columns[0])
    for idx, col in enumerate(excess_columns):
        if len(col) != n_obs:
            raise ValueError(
                f"All excess_columns must have equal length; col[0]={n_obs}, col[{idx}]={len(col)}"
            )
    if n_obs < 4:
        return {"status": "unavailable", "T": n_obs, "M": m_count, "error": "insufficient_data"}

    if column_means is not None:
        if len(column_means) != m_count or boot_runs is not None:
            raise ValueError("Provide one set of means per column instead of boot_runs")
        b_count = len(column_means[0])
        if not b_count or any(len(row) != b_count for row in column_means):
            raise ValueError("Inconsistent bootstrap count")
    else:
        b_count = len(boot_runs) if boot_runs is not None else n_boot
    sqrt_t = math.sqrt(n_obs)
    c_thresh = math.sqrt(2.0 * math.log(max(math.log(max(n_obs, 3)), 1.0001)))

    max_lower = [0.0] * b_count
    max_consistent = [0.0] * b_count
    max_upper = [0.0] * b_count
    max_white_rc = [0.0] * b_count
    max_joint_t = [float("-inf")] * b_count

    rc_idx: list[int] = []
    spa_idx: list[int] = []
    zero_var_trials: list[str] = []
    const_pos_trials: list[str] = []
    t_vec: dict[int, float] = {}
    d_bar_rc: dict[int, float] = {}
    hac_exact_used = 0
    n_poor_excluded = 0

    for m, col in enumerate(excess_columns):
        if not all(
            isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
            for v in col
        ):
            continue
        rc_idx.append(m)
        d_bar_m = math.fsum(col) / n_obs
        d_bar_rc[m] = d_bar_m
        if column_means is not None:
            col_boot_means = column_means[m]
        else:
            pref = _circular_prefix_sum(col)
            runs_list = boot_runs if boot_runs is not None else _stationary_runs(n_obs, mean_block_len, n_boot, seed)
            col_boot_means = [
                math.fsum(pref[st + ln] - pref[st] for st, ln in runs) / n_obs
                for runs in runs_list
            ]

        # Update White (2000) RC across ALL finite columns
        for b in range(b_count):
            val_rc = sqrt_t * (col_boot_means[b] - d_bar_m)
            if val_rc > max_white_rc[b]:
                max_white_rc[b] = val_rc

        omega_sq = hansen_hac_long_run_var([col], mean_block_len)[0]
        if omega_sq > 1e-18:
            omega_m = math.sqrt(omega_sq)
            hac_exact_used += 1
        else:
            bm_mu = math.fsum(col_boot_means) / b_count
            bm_sd = math.sqrt(
                math.fsum((v - bm_mu) ** 2 for v in col_boot_means) / max(b_count - 1, 1)
            )
            omega_m = bm_sd * sqrt_t

        if omega_m <= ZERO_STD_TOL:
            zero_var_trials.append(strategy_names[m])
            if d_bar_m > ZERO_STD_TOL:
                const_pos_trials.append(strategy_names[m])
            continue

        spa_idx.append(m)
        t_m = sqrt_t * d_bar_m / omega_m
        t_vec[m] = t_m
        is_poor = t_m < -c_thresh
        if is_poor:
            n_poor_excluded += 1
        mu_l_m = d_bar_m if d_bar_m < 0.0 else 0.0
        mu_c_m = d_bar_m if is_poor else 0.0
        inv_omega = 1.0 / omega_m

        for b in range(b_count):
            diff_b = col_boot_means[b] - d_bar_m
            t_u = sqrt_t * diff_b * inv_omega
            if t_u > max_joint_t[b]:
                max_joint_t[b] = t_u
            if t_u > max_upper[b]:
                max_upper[b] = t_u
            t_c = sqrt_t * (diff_b + mu_c_m) * inv_omega
            if t_c > max_consistent[b]:
                max_consistent[b] = t_c
            t_l = sqrt_t * (diff_b + mu_l_m) * inv_omega
            if t_l > max_lower[b]:
                max_lower[b] = t_l

    data_quality_warnings: list[str] = []
    if zero_var_trials:
        data_quality_warnings.append("zero_variance_excess_trials_detected")
    if const_pos_trials:
        data_quality_warnings.append("constant_positive_excess_detected")

    if rc_idx:
        rc_best_m = max(rc_idx, key=lambda m: d_bar_rc[m])
        v_rc_obs = max(0.0, sqrt_t * d_bar_rc[rc_best_m])
        p_white_rc = (1 + sum(1 for v in max_white_rc if v >= v_rc_obs)) / (b_count + 1)
        rc_best_trial: str | None = strategy_names[rc_best_m]
    else:
        v_rc_obs = float("nan")
        p_white_rc = float("nan")
        rc_best_trial = None

    if not spa_idx:
        return {
            "status": "degenerate_zero_variance",
            "spa_status": "degenerate_zero_variance",
            "T": n_obs,
            "M": m_count,
            "M_active": 0,
            "M_rc_active": len(rc_idx),
            "hac_exact_used_count": hac_exact_used,
            "n_boot": b_count,
            "mean_block_len": float(mean_block_len),
            "t_spa_obs": float("nan"),
            "best_trial": None,
            "rc_best_trial": rc_best_trial,
            "v_rc_obs": v_rc_obs,
            "zero_variance_trials": zero_var_trials,
            "data_quality_warnings": data_quality_warnings,
            "p_lower": float("nan"),
            "p_consistent": float("nan"),
            "p_upper": float("nan"),
            "p_white_rc": p_white_rc,
            "candidate_name": candidate_name,
            "candidate_t_hac": float("nan"),
            "p_adj_candidate": float("nan"),
            "maxt_q95": float("nan"),
            "p_adj_by_trial": {},
        }

    best_m = max(spa_idx, key=lambda m: t_vec[m])
    t_obs = max(0.0, t_vec[best_m])

    p_lower = (1 + sum(1 for v in max_lower if v >= t_obs)) / (b_count + 1)
    p_consistent = (1 + sum(1 for v in max_consistent if v >= t_obs)) / (b_count + 1)
    p_upper = (1 + sum(1 for v in max_upper if v >= t_obs)) / (b_count + 1)

    sorted_max_t = sorted(max_joint_t)
    maxt_q95 = _percentile(sorted_max_t, 95.0)
    p_adj_by_trial: dict[str, float] = {}
    for m in spa_idx:
        ge_cnt = b_count - bisect_left(sorted_max_t, t_vec[m])
        p_adj_by_trial[strategy_names[m]] = (1 + ge_cnt) / (b_count + 1)

    t_hac_by_trial = {strategy_names[m]: t_vec[m] for m in spa_idx}
    cand_t_hac: float | None = None
    p_adj_cand: float | None = None
    if candidate_name is not None and candidate_name in t_hac_by_trial:
        cand_t_hac = t_hac_by_trial[candidate_name]
        p_adj_cand = p_adj_by_trial[candidate_name]

    return {
        "status": "ok",
        "spa_status": "ok",
        "T": n_obs,
        "M": m_count,
        "M_active": len(spa_idx),
        "M_rc_active": len(rc_idx),
        "hac_exact_used_count": hac_exact_used,
        "n_boot": b_count,
        "mean_block_len": float(mean_block_len),
        "hansen_consistent_threshold": c_thresh,
        "n_poor_models_excluded": n_poor_excluded,
        "t_spa_obs": t_obs,
        "best_trial": strategy_names[best_m],
        "best_trial_t_hac": t_vec[best_m],
        "rc_best_trial": rc_best_trial,
        "v_rc_obs": v_rc_obs,
        "zero_variance_trials": zero_var_trials,
        "data_quality_warnings": data_quality_warnings,
        "t_hac_by_trial": t_hac_by_trial,
        "p_adj_by_trial": p_adj_by_trial,
        "candidate_name": candidate_name,
        "candidate_t_hac": cand_t_hac,
        "p_adj_candidate": p_adj_cand,
        "maxt_q95": maxt_q95,
        "p_lower": p_lower,
        "p_consistent": p_consistent,
        "p_upper": p_upper,
        "p_white_rc": p_white_rc,
    }
