"""Politis-Romano stationary block bootstrap, Hansen (2005) SPA, and CSCV facade.

Uses circular prefix sums over geometric block runs for fast, exact stdlib
bootstrap evaluation while re-exporting CSCV/PBO and jackknife utilities.
"""

from __future__ import annotations

import math
import random
from typing import Any, Sequence

from cscv import cscv_pbo, ex_top_k_jackknife, lopo_jackknife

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
    """Generate Politis-Romano (1994) circular stationary bootstrap block runs.

    Each replication is a list of `(start_idx, length)` tuples with
    `0 <= start_idx < n_obs`, `1 <= length <= n_obs`, and `sum(length) == n_obs`.
    """
    if n_obs <= 0:
        raise ValueError("n_obs must be positive")
    if mean_block_len <= 0.0:
        raise ValueError("mean_block_len must be positive")
    p_new = min(1.0, max(1e-9, 1.0 / float(mean_block_len)))
    rng = random.Random(seed)
    log_q = math.log(1.0 - p_new) if p_new < 1.0 else None

    all_runs: list[list[tuple[int, int]]] = []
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
            rem_run = length
            while rem_run > n_obs:
                runs.append((start, n_obs))
                rem_run -= n_obs
            runs.append((start, rem_run))
            remaining -= length
        all_runs.append(runs)
    return all_runs


def _circular_prefix_sum(values: Sequence[float]) -> list[float]:
    n = len(values)
    pref = [0.0] * (2 * n + 1)
    acc = 0.0
    for i in range(n):
        acc += values[i]
        pref[i + 1] = acc
    for i in range(n):
        acc += values[i]
        pref[n + i + 1] = acc
    return pref


def hansen_hac_long_run_var(
    columns: Sequence[Sequence[float]],
    mean_block_len: float,
) -> list[float]:
    """Hansen (2005) exact stationary-bootstrap HAC long-run variance omega_k^2."""
    p = min(1.0, max(1e-9, 1.0 / float(mean_block_len)))
    q = 1.0 - p
    out: list[float] = []
    for col in columns:
        n = len(col)
        if n < 2:
            out.append(0.0)
            continue
        mu = math.fsum(col) / n
        xc = [v - mu for v in col]
        gamma0 = math.fsum(u * u for u in xc) / n
        max_h = (
            min(n - 1, int(math.ceil(math.log(1e-12) / math.log(max(q, 1e-12)))))
            if q < 1.0
            else n - 1
        )
        omega_sq = gamma0
        q_pow = 1.0
        for h in range(1, max_h + 1):
            q_pow *= q
            kappa = ((n - h) / n) * q_pow + (h / n) * (q ** (n - h))
            gamma_h = math.fsum(xc[i] * xc[i + h] for i in range(n - h)) / n
            omega_sq += 2.0 * kappa * gamma_h
        out.append(omega_sq)
    return out


def calmar_from_log_returns(log_returns: Sequence[float], periods_per_year: float) -> float:
    """Compute Calmar ratio (CAGR / max drawdown) from period log-returns."""
    n = len(log_returns)
    if n == 0:
        return 0.0
    cum = 0.0
    peak = 0.0
    max_dd = 0.0
    for r in log_returns:
        cum += r
        if cum > peak:
            peak = cum
        dd = 1.0 - math.exp(cum - peak)
        if dd > max_dd:
            max_dd = dd
    years = max(n / float(periods_per_year), 1e-9)
    cagr = math.expm1(cum / years)
    if max_dd > 1e-9:
        return cagr / max_dd
    return 999.0 if cagr > 0.0 else 0.0


def stationary_bootstrap_paired_test(
    r_cand: Sequence[float],
    r_base: Sequence[float],
    *,
    mean_block_len: float,
    periods_per_year: float = 252.0,
    n_boot: int = 2000,
    seed: int = 42,
    boot_runs: list[list[tuple[int, int]]] | None = None,
) -> dict[str, Any]:
    """Politis-Romano Stationary Block Bootstrap paired test for excess return & Calmar."""
    n = len(r_cand)
    if n != len(r_base) or n < 4:
        raise ValueError(f"Paired series must have equal length >= 4, got {n} and {len(r_base)}")

    d = [c - b for c, b in zip(r_cand, r_base)]
    d_sum_obs = math.fsum(d)
    d_mean_obs = d_sum_obs / n
    d_var_obs = math.fsum((v - d_mean_obs) ** 2 for v in d) / (n - 1)
    d_std_obs = math.sqrt(max(d_var_obs, 0.0))

    runs_list = (
        boot_runs
        if boot_runs is not None
        else stationary_block_bootstrap_runs(n, mean_block_len, n_boot=n_boot, seed=seed)
    )
    b_count = len(runs_list)

    pref_d = _circular_prefix_sum(d)
    pref_d2 = _circular_prefix_sum([v * v for v in d])
    rc2 = list(r_cand) + list(r_cand)
    rb2 = list(r_base) + list(r_base)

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

        rc_sample: list[float] = []
        rb_sample: list[float] = []
        for st, ln in runs:
            rc_sample.extend(rc2[st : st + ln])
            rb_sample.extend(rb2[st : st + ln])
        d_cal_boot.append(
            calmar_from_log_returns(rc_sample, periods_per_year)
            - calmar_from_log_returns(rb_sample, periods_per_year)
        )

    p_onesided = (
        1 + sum(1 for m in d_boot_means if (m - d_mean_obs) >= d_mean_obs)
    ) / (b_count + 1)

    bm_mean = math.fsum(d_boot_means) / b_count
    boot_se = math.sqrt(
        math.fsum((m - bm_mean) ** 2 for m in d_boot_means) / max(b_count - 1, 1)
    )
    omega_sq = hansen_hac_long_run_var([d], mean_block_len)[0]
    omega_hac = math.sqrt(omega_sq) if omega_sq > 1e-18 else (boot_se * math.sqrt(n))
    t_hac = (math.sqrt(n) * d_mean_obs / omega_hac) if omega_hac > 1e-15 else 0.0

    if d_std_obs > 1e-15:
        t_obs = d_mean_obs / (d_std_obs / math.sqrt(n))
        ge_cnt = sum(
            1
            for mb, sb in zip(d_boot_means, d_boot_sds)
            if sb > 1e-15 and ((mb - d_mean_obs) / (sb / math.sqrt(n))) >= t_obs
        )
        p_studentized = (1 + ge_cnt) / (b_count + 1)
    else:
        t_obs = 0.0
        p_studentized = 0.5

    cal_c_obs = calmar_from_log_returns(r_cand, periods_per_year)
    cal_b_obs = calmar_from_log_returns(r_base, periods_per_year)
    d_cal_obs = cal_c_obs - cal_b_obs
    p_cal_le_zero = (1 + sum(1 for v in d_cal_boot if v <= 0.0)) / (b_count + 1)

    sorted_sums = sorted(m * n for m in d_boot_means)
    sorted_cal = sorted(d_cal_boot)
    return {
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
        "excess_calmar_ci95": [_percentile(sorted_cal, 2.5), _percentile(sorted_cal, 97.5)],
        "p_excess_calmar_le_zero": p_cal_le_zero,
    }


def hansen_spa_test(
    excess_columns: Sequence[Sequence[float]],
    strategy_names: Sequence[str],
    *,
    mean_block_len: float,
    n_boot: int = 2000,
    seed: int = 42,
    boot_runs: list[list[tuple[int, int]]] | None = None,
) -> dict[str, Any]:
    """Hansen (2005) SPA test guaranteeing p_lower <= p_consistent <= p_upper.

    Also computes White (2000) Reality Check (unstudentized LFC) `p_white_rc`.
    """
    m_count = len(excess_columns)
    if m_count == 0 or len(strategy_names) != m_count:
        raise ValueError("excess_columns and strategy_names must be non-empty and match in length")
    n_obs = len(excess_columns[0])
    if n_obs < 4:
        return {"T": n_obs, "M": m_count, "error": "insufficient_data"}

    runs_list = (
        boot_runs
        if boot_runs is not None
        else stationary_block_bootstrap_runs(n_obs, mean_block_len, n_boot=n_boot, seed=seed)
    )
    b_count = len(runs_list)
    sqrt_t = math.sqrt(n_obs)

    d_bar = [math.fsum(col) / n_obs for col in excess_columns]
    prefixes = [_circular_prefix_sum(col) for col in excess_columns]
    boot_means: list[list[float]] = [
        [
            math.fsum(pref[st + ln] - pref[st] for st, ln in runs) / n_obs
            for pref in prefixes
        ]
        for runs in runs_list
    ]

    omega_sq_hac = hansen_hac_long_run_var(excess_columns, mean_block_len)
    omega: list[float] = []
    hac_exact_used = 0
    for m in range(m_count):
        if omega_sq_hac[m] > 1e-18:
            omega.append(math.sqrt(omega_sq_hac[m]))
            hac_exact_used += 1
        else:
            bm = [boot_means[b][m] for b in range(b_count)]
            bm_mu = math.fsum(bm) / b_count
            bm_sd = math.sqrt(math.fsum((v - bm_mu) ** 2 for v in bm) / max(b_count - 1, 1))
            omega.append(bm_sd * sqrt_t)

    active_idx = [m for m in range(m_count) if omega[m] > 1e-12]
    if not active_idx:
        return {
            "T": n_obs,
            "M": m_count,
            "M_active": 0,
            "t_spa_obs": 0.0,
            "best_trial": None,
            "p_lower": 1.0,
            "p_consistent": 1.0,
            "p_upper": 1.0,
            "p_white_rc": 1.0,
        }

    t_vec = [0.0] * m_count
    for m in active_idx:
        t_vec[m] = sqrt_t * d_bar[m] / omega[m]

    best_m = max(active_idx, key=lambda m: t_vec[m])
    t_obs = max(0.0, t_vec[best_m])

    c_thresh = math.sqrt(2.0 * math.log(max(math.log(max(n_obs, 3)), 1.0001)))
    mu_u = [0.0] * m_count
    mu_c = [d_bar[m] if t_vec[m] < -c_thresh else 0.0 for m in range(m_count)]
    mu_l = [min(0.0, d_bar[m]) for m in range(m_count)]

    def _p_for_null(mu_null: list[float]) -> float:
        ge = 0
        for b in range(b_count):
            row = boot_means[b]
            mx = 0.0
            for m in active_idx:
                val = sqrt_t * (row[m] - d_bar[m] + mu_null[m]) / omega[m]
                if val > mx:
                    mx = val
            if mx >= t_obs:
                ge += 1
        return (1 + ge) / (b_count + 1)

    v_rc_obs = max(0.0, max(sqrt_t * d_bar[m] for m in active_idx))
    rc_ge = 0
    for b in range(b_count):
        row = boot_means[b]
        mx = max(0.0, max(sqrt_t * (row[m] - d_bar[m]) for m in active_idx))
        if mx >= v_rc_obs:
            rc_ge += 1
    p_white_rc = (1 + rc_ge) / (b_count + 1)

    return {
        "T": n_obs,
        "M": m_count,
        "M_active": len(active_idx),
        "hac_exact_used_count": hac_exact_used,
        "n_boot": b_count,
        "mean_block_len": float(mean_block_len),
        "hansen_consistent_threshold": c_thresh,
        "n_poor_models_excluded": sum(1 for m in active_idx if t_vec[m] < -c_thresh),
        "t_spa_obs": t_obs,
        "best_trial": strategy_names[best_m],
        "best_trial_t_hac": t_vec[best_m],
        "t_hac_by_trial": {strategy_names[m]: t_vec[m] for m in active_idx},
        "p_lower": _p_for_null(mu_l),
        "p_consistent": _p_for_null(mu_c),
        "p_upper": _p_for_null(mu_u),
        "p_white_rc": p_white_rc,
    }
