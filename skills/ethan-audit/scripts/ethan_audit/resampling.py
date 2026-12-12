"""Politis-Romano stationary block bootstrap, Hansen (2005) SPA, and CSCV facade.

Uses exact O(T) circular recurrence for Hansen (2005) HAC long-run variance
and circular prefix sums over geometric block runs for fast, exact stdlib
bootstrap evaluation while re-exporting CSCV/PBO and jackknife utilities.
"""

from __future__ import annotations

import math
import random
from typing import Any, Sequence

from .cscv import cscv_pbo, ex_top_k_jackknife, lopo_jackknife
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
    """Generate Politis-Romano (1994) circular stationary bootstrap block runs.

    Each replication is a list of `(start_idx, length)` tuples with
    `0 <= start_idx < n_obs`, `1 <= length <= n_obs`, and `sum(length) == n_obs`.
    """
    if n_obs <= 0:
        raise ValueError("n_obs must be positive")
    if not math.isfinite(mean_block_len) or mean_block_len < 1.0:
        raise ValueError(f"mean_block_len must be finite and >= 1.0, got {mean_block_len!r}")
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
    """Hansen (2005) exact stationary-bootstrap HAC long-run variance omega_k^2.

    Uses an exact O(T) circular recurrence matching the full O(T^2) kernel
      kappa(T, h) = ((T - h) / T) * q^h + (h / T) * q^(T - h),  q = 1 - 1 / L_b
    with zero tail truncation and math.fsum accumulation for U_0, V_0, and dot sums.
    """
    if not math.isfinite(mean_block_len) or mean_block_len < 1.0:
        raise ValueError(f"mean_block_len must be finite and >= 1.0, got {mean_block_len!r}")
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
        if gamma0 <= 0.0 or q <= 0.0:
            out.append(gamma0)
            continue

        # Exact circular recurrence:
        #   U_t = sum_{h=1}^{n-1} q^h * xc[(t - h) mod n]
        #   V_t = sum_{h=1}^{n-1} h * q^h * xc[(t - h) mod n]
        #   omega^2 = gamma0 + (2 / n) * sum_{t=0}^{n-1} xc[t] * (U_t - V_t / n)
        u_terms: list[float] = []
        v_terms: list[float] = []
        q_pow = 1.0
        for h in range(1, n):
            q_pow *= q
            if q_pow == 0.0:
                break
            val = q_pow * xc[n - h]
            u_terms.append(val)
            v_terms.append(h * val)
        u = math.fsum(u_terms)
        v = math.fsum(v_terms)

        q_n = q ** n
        n_q_n = n * q_n
        inv_n = 1.0 / n
        dots: list[float] = [xc[0] * (u - v * inv_n)]
        for t in range(n - 1):
            xt = xc[t]
            xnext = xc[t + 1]
            u_plus_x = u + xt
            u = q * u_plus_x - q_n * xnext
            v = q * (v + u_plus_x) - n_q_n * xnext
            dots.append(xnext * (u - v * inv_n))

        omega_sq = gamma0 + (2.0 * inv_n) * math.fsum(dots)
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
    ratio = cum / years
    cagr = math.expm1(min(ratio, 700.0)) if ratio >= -700.0 else -1.0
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

    d = [c - b for c, b in zip(r_cand, r_base, strict=True)]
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
    d_cal_obs = cal_c_obs - cal_b_obs
    p_cal_le_zero = (1 + sum(1 for v in d_cal_boot if v <= 0.0)) / (b_count + 1)

    sorted_sums = sorted(m * n for m in d_boot_means)
    sorted_cal = sorted(d_cal_boot)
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

    Also computes White (2000) Reality Check (unstudentized LFC) `p_white_rc`
    independently across ALL finite columns (not filtered by SPA's omega > 1e-12).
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

    runs_list = (
        boot_runs
        if boot_runs is not None
        else stationary_block_bootstrap_runs(n_obs, mean_block_len, n_boot=n_boot, seed=seed)
    )
    b_count = len(runs_list)
    sqrt_t = math.sqrt(n_obs)

    rc_idx = [
        m
        for m in range(m_count)
        if all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in excess_columns[m])
    ]
    d_bar = [math.fsum(col) / n_obs if m in rc_idx else float("nan") for m, col in enumerate(excess_columns)]
    prefixes = [_circular_prefix_sum(col) if m in rc_idx else [] for m, col in enumerate(excess_columns)]
    boot_means: list[list[float]] = [
        [
            (math.fsum(prefixes[m][st + ln] - prefixes[m][st] for st, ln in runs) / n_obs)
            if m in rc_idx
            else float("nan")
            for m in range(m_count)
        ]
        for runs in runs_list
    ]

    omega_sq_hac = hansen_hac_long_run_var(excess_columns, mean_block_len)
    omega: list[float] = []
    hac_exact_used = 0
    for m in range(m_count):
        if m not in rc_idx:
            omega.append(0.0)
        elif omega_sq_hac[m] > 1e-18:
            omega.append(math.sqrt(omega_sq_hac[m]))
            hac_exact_used += 1
        else:
            bm = [boot_means[b][m] for b in range(b_count)]
            bm_mu = math.fsum(bm) / b_count
            bm_sd = math.sqrt(math.fsum((v - bm_mu) ** 2 for v in bm) / max(b_count - 1, 1))
            omega.append(bm_sd * sqrt_t)

    # Separate active sets: White RC (unstudentized, all finite columns) vs SPA (studentized, omega > 1e-12)
    spa_idx = [m for m in rc_idx if omega[m] > ZERO_STD_TOL]
    zero_var_trials = [strategy_names[m] for m in rc_idx if m not in spa_idx]
    const_pos_trials = [
        strategy_names[m] for m in rc_idx if m not in spa_idx and d_bar[m] > ZERO_STD_TOL
    ]
    data_quality_warnings: list[str] = []
    if zero_var_trials:
        data_quality_warnings.append("zero_variance_excess_trials_detected")
    if const_pos_trials:
        data_quality_warnings.append("constant_positive_excess_detected")

    if rc_idx:
        v_rc_obs = max(0.0, max(sqrt_t * d_bar[m] for m in rc_idx))
        rc_ge = 0
        for b in range(b_count):
            row = boot_means[b]
            mx = 0.0
            for m in rc_idx:
                val = sqrt_t * (row[m] - d_bar[m])
                if val > mx:
                    mx = val
            if mx >= v_rc_obs:
                rc_ge += 1
        p_white_rc = (1 + rc_ge) / (b_count + 1)
        rc_best_m = max(rc_idx, key=lambda m: d_bar[m])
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
        }

    t_vec = [0.0] * m_count
    for m in spa_idx:
        t_vec[m] = sqrt_t * d_bar[m] / omega[m]

    best_m = max(spa_idx, key=lambda m: t_vec[m])
    t_obs = max(0.0, t_vec[best_m])

    c_thresh = math.sqrt(2.0 * math.log(max(math.log(max(n_obs, 3)), 1.0001)))
    mu_u = [0.0] * m_count
    mu_c = [d_bar[m] if (m in spa_idx and t_vec[m] < -c_thresh) else 0.0 for m in range(m_count)]
    mu_l = [min(0.0, d_bar[m]) if m in spa_idx else 0.0 for m in range(m_count)]

    def _p_for_null(mu_null: list[float]) -> float:
        ge = 0
        for b in range(b_count):
            row = boot_means[b]
            mx = 0.0
            for m in spa_idx:
                val = sqrt_t * (row[m] - d_bar[m] + mu_null[m]) / omega[m]
                if val > mx:
                    mx = val
            if mx >= t_obs:
                ge += 1
        return (1 + ge) / (b_count + 1)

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
        "n_poor_models_excluded": sum(1 for m in spa_idx if t_vec[m] < -c_thresh),
        "t_spa_obs": t_obs,
        "best_trial": strategy_names[best_m],
        "best_trial_t_hac": t_vec[best_m],
        "rc_best_trial": rc_best_trial,
        "v_rc_obs": v_rc_obs,
        "zero_variance_trials": zero_var_trials,
        "data_quality_warnings": data_quality_warnings,
        "t_hac_by_trial": {strategy_names[m]: t_vec[m] for m in spa_idx},
        "p_lower": _p_for_null(mu_l),
        "p_consistent": _p_for_null(mu_c),
        "p_upper": _p_for_null(mu_u),
        "p_white_rc": p_white_rc,
    }
