"""Pure-stdlib statistical estimators for backtest overfitting detection.

All Sharpe, skewness, and kurtosis quantities operate on non-annualized
per-period returns unless explicitly labeled annualized. Kurtosis uses the
raw Pearson convention (Gaussian = 3.0) with excess kurtosis reported
separately (kurtosis_raw - 3.0).
"""

from __future__ import annotations

from array import array

import math
from typing import Any, Sequence

from .math_core import (
    EULER_MASCHERONI,
    finite_floats,
    hansen_hac_long_run_var,
    jacobi_eigenvalues_symmetric,
    jacobi_eigenvalues_symmetric_with_diagnostics,
    norm_cdf,
    norm_pdf,
    norm_ppf,
    norm_sf,
    rankdata_average,
    regularized_incomplete_beta,
    student_t_pvalues,
)

ZERO_STD_TOL = 1e-12
ZERO_VAR_TOL = ZERO_STD_TOL * ZERO_STD_TOL
_Z_975 = norm_ppf(0.975)

__all__ = [
    "EULER_MASCHERONI",
    "ZERO_STD_TOL",
    "ZERO_VAR_TOL",
    "deflated_sharpe_ratio",
    "effective_num_trials",
    "expected_max_normal",
    "finite_floats",
    "hansen_hac_long_run_var",
    "jacobi_eigenvalues_symmetric",
    "jacobi_eigenvalues_symmetric_with_diagnostics",
    "norm_cdf",
    "norm_pdf",
    "norm_ppf",
    "norm_sf",
    "paired_t_test",
    "probabilistic_sharpe_ratio",
    "rankdata_average",
    "regularized_incomplete_beta",
    "sample_moments",
    "sharpe_hac_inference",
    "student_t_pvalues",
    "wilcoxon_signed_rank",
]


def sample_moments(
    values: Sequence[float],
    *,
    periods_per_year: float | None = None,
) -> dict[str, Any]:
    """Compute non-annualized Sharpe (ddof=1), skew, RAW kurtosis, and Lo (2002) SR."""
    arr = finite_floats(values)
    n = len(arr)
    if n < 3:
        out: dict[str, Any] = {
            "status": "insufficient_sample",
            "degenerate": True,
            "reason": "insufficient_sample",
            "T": n,
            "mean": float("nan"),
            "std": float("nan"),
            "sr": float("nan"),
            "skew": float("nan"),
            "kurtosis_raw": float("nan"),
            "kurtosis_excess": float("nan"),
            "lag1_autocorr": float("nan"),
        }
        if periods_per_year is not None:
            out["sr_ann_naive"] = float("nan")
            out["sr_ann_lo2002"] = float("nan")
            out["lo_status"] = "insufficient_sample"
        return out

    mu = math.fsum(arr) / n
    xc = [v - mu for v in arr]
    ss = math.fsum(u * u for u in xc)
    m2 = ss / n
    std = math.sqrt(ss / (n - 1))
    if std <= ZERO_STD_TOL or m2 <= ZERO_VAR_TOL:
        out = {
            "status": "degenerate",
            "degenerate": True,
            "reason": "zero_variance",
            "T": n,
            "mean": mu,
            "std": std,
            "sr": float("nan"),
            "skew": float("nan"),
            "kurtosis_raw": float("nan"),
            "kurtosis_excess": float("nan"),
            "lag1_autocorr": float("nan"),
        }
        if periods_per_year is not None:
            out["sr_ann_naive"] = float("nan")
            out["sr_ann_lo2002"] = float("nan")
            out["lo_status"] = "degenerate"
        return out

    sr = mu / std
    m3 = math.fsum(u * u * u for u in xc) / n
    m4 = math.fsum((u * u) * (u * u) for u in xc) / n
    skew = m3 / (m2 ** 1.5)
    kurt_raw = m4 / (m2 * m2)
    rho1 = math.fsum(xc[i] * xc[i + 1] for i in range(n - 1)) / ss
    out = {
        "status": "ok",
        "degenerate": False,
        "reason": None,
        "T": n,
        "mean": mu,
        "std": std,
        "sr": sr,
        "skew": skew,
        "kurtosis_raw": kurt_raw,
        "kurtosis_excess": kurt_raw - 3.0,
        "lag1_autocorr": rho1,
    }
    if periods_per_year is not None:
        q = float(periods_per_year)
        out["sr_ann_naive"] = sr * math.sqrt(q)
        max_lag = min(max(1, int(math.floor(q)) - 1), max(1, int(n ** (1.0 / 3.0))))
        denom_sum = q
        for lag in range(1, max_lag + 1):
            rk = math.fsum(xc[i] * xc[i + lag] for i in range(n - lag)) / ss
            denom_sum += 2.0 * (q - lag) * rk
        if denom_sum > 1e-9:
            out["sr_ann_lo2002"] = sr * (q / math.sqrt(denom_sum))
            out["lo_status"] = "ok"
        else:
            out["sr_ann_lo2002"] = float("nan")
            out["lo_status"] = "invalid_variance"
    return out


def probabilistic_sharpe_ratio(
    values: Sequence[float],
    sr_benchmark: float = 0.0,
) -> dict[str, Any]:
    """Bailey & Lopez de Prado (2012/2014) non-annualized PSR.

    Uses raw Pearson kurtosis (Gaussian = 3.0):
      denom_sq = 1 - skew * SR + ((kurt_raw - 1) / 4) * SR^2
    Constant / zero-variance series return NaN (JSON null) rather than fabricated PSR=0.5.
    """
    m = sample_moments(values)
    n = int(m["T"])
    sr = m["sr"]
    if m.get("degenerate") or n < 3 or not math.isfinite(sr):
        return {
            **m,
            "sr_benchmark": float(sr_benchmark),
            "denom_sq": float("nan"),
            "psr_z": float("nan"),
            "psr": float("nan"),
        }
    denom_sq = 1.0 - m["skew"] * sr + ((m["kurtosis_raw"] - 1.0) / 4.0) * (sr * sr)
    if not math.isfinite(denom_sq) or denom_sq <= 1e-15:
        return {
            **m,
            "sr_benchmark": float(sr_benchmark),
            "denom_sq": denom_sq,
            "psr_z": float("nan"),
            "psr": float("nan"),
        }
    z = (sr - float(sr_benchmark)) * math.sqrt(n - 1) / math.sqrt(denom_sq)
    return {
        **m,
        "sr_benchmark": float(sr_benchmark),
        "denom_sq": denom_sq,
        "psr_z": z,
        "psr": norm_cdf(z),
    }


def sharpe_hac_inference(
    values: Sequence[float],
    mean_block_len: float,
    *,
    sr_benchmark: float = 0.0,
) -> dict[str, Any]:
    """Sharpe influence function + O(T) Hansen HAC serial-dependence robust SE/CI/p-value.

    Computes psi_t = z_t - (SR / 2) * (z_t^2 - 1), where z_t = (r_t - mu) / sigma,
    and estimates long-run variance Omega_psi via exact O(T) Hansen stationary-bootstrap
    HAC kernel. Reported alongside original non-annualized PSR without altering PSR.
    """
    arr = finite_floats(values)
    psr_orig = probabilistic_sharpe_ratio(arr, sr_benchmark=sr_benchmark)
    n = int(psr_orig["T"])
    sr = psr_orig["sr"]
    if psr_orig.get("degenerate") or n < 4 or not math.isfinite(sr):
        return {
            "status": "unavailable",
            "reason": psr_orig.get("reason") or "insufficient_sample",
            "T": n,
            "mean_block_len": float(mean_block_len),
            "sr": sr,
            "sr_benchmark": float(sr_benchmark),
            "psr_original": psr_orig["psr"],
            "sr_se_iid": float("nan"),
            "sr_se_hac": float("nan"),
            "sr_ci95_hac": [float("nan"), float("nan")],
            "sr_z_hac": float("nan"),
            "sr_p_hac": float("nan"),
            "sr_p_hac_two_sided": float("nan"),
        }

    mu = float(psr_orig["mean"])
    xc = [v - mu for v in arr]
    m2 = math.fsum(u * u for u in xc) / n
    sigma_pop = math.sqrt(m2)
    z_seq = [u / sigma_pop for u in xc]
    sr_pop = mu / sigma_pop
    psi = [zt - 0.5 * sr_pop * (zt * zt - 1.0) for zt in z_seq]

    denom_sq = psr_orig["denom_sq"]
    sr_se_iid = (
        math.sqrt(denom_sq / (n - 1))
        if (math.isfinite(denom_sq) and denom_sq > 0.0)
        else float("nan")
    )

    omega_psi = hansen_hac_long_run_var([psi], mean_block_len)[0]
    if not math.isfinite(omega_psi) or omega_psi <= 1e-18:
        return {
            "status": "invalid_variance",
            "reason": "non_positive_hac_variance",
            "T": n,
            "mean_block_len": float(mean_block_len),
            "sr": sr,
            "sr_benchmark": float(sr_benchmark),
            "psr_original": psr_orig["psr"],
            "sr_se_iid": sr_se_iid,
            "sr_se_hac": float("nan"),
            "sr_ci95_hac": [float("nan"), float("nan")],
            "sr_z_hac": float("nan"),
            "sr_p_hac": float("nan"),
            "sr_p_hac_two_sided": float("nan"),
        }

    se_hac = math.sqrt(omega_psi / n)
    z_hac = (sr - float(sr_benchmark)) / se_hac
    p_one = norm_sf(z_hac)
    p_two = min(1.0, 2.0 * norm_sf(abs(z_hac)))
    return {
        "status": "ok",
        "reason": None,
        "T": n,
        "mean_block_len": float(mean_block_len),
        "sr": sr,
        "sr_benchmark": float(sr_benchmark),
        "psr_original": psr_orig["psr"],
        "sr_se_iid": sr_se_iid,
        "sr_se_hac": se_hac,
        "se_inflation_ratio": (se_hac / sr_se_iid) if (math.isfinite(sr_se_iid) and sr_se_iid > 0.0) else float("nan"),
        "sr_ci95_hac": [sr - _Z_975 * se_hac, sr + _Z_975 * se_hac],
        "sr_z_hac": z_hac,
        "sr_p_hac": p_one,
        "sr_p_hac_two_sided": p_two,
    }


def _exact_expected_max_normal_small(n: float, *, steps: int = 160) -> float:
    """Exact integral E[max_{1..N} Z_i] = int x * N * phi(x) * Phi(x)^(N-1) dx via Simpson rule."""
    if n <= 1.0:
        return 0.0
    a, b = -7.5, 8.5
    h = (b - a) / steps

    def _integrand(x: float) -> float:
        phi = norm_pdf(x)
        cdf = norm_cdf(x)
        if cdf <= 0.0:
            return 0.0
        return x * n * phi * (cdf ** (n - 1.0))

    total = _integrand(a) + _integrand(b)
    for i in range(1, steps):
        weight = 4.0 if (i & 1) else 2.0
        total += weight * _integrand(a + i * h)
    return max(0.0, total * h / 3.0)


def expected_max_normal(n_trials: float) -> float:
    """Monotonic, non-negative E[max_{1..N} Z_i] for all real N >= 1."""
    n = float(n_trials)
    if math.isnan(n):
        return float("nan")
    if n <= 1.0:
        return 0.0
    if math.isinf(n):
        return float("inf")
    p1 = 1.0 - 1.0 / n
    p2 = 1.0 - 1.0 / (n * math.e)
    blp = (1.0 - EULER_MASCHERONI) * norm_ppf(p1) + EULER_MASCHERONI * norm_ppf(p2)
    if n < 3.5:
        exact = _exact_expected_max_normal_small(n)
        return max(exact, blp)
    return blp


def deflated_sharpe_ratio(
    values: Sequence[float],
    trial_sharpes: Sequence[float],
    n_trials_effective: float,
    *,
    sr_null_shift: float = 0.0,
) -> dict[str, Any]:
    """Bailey & Lopez de Prado (2014) DSR using both V_emp and max(V_emp, 1/(T-1))."""
    ts = finite_floats(trial_sharpes)
    if len(ts) > 1:
        mean_ts = math.fsum(ts) / len(ts)
        var_emp = math.fsum((v - mean_ts) ** 2 for v in ts) / (len(ts) - 1)
    else:
        var_emp = 0.0

    finite_x = finite_floats(values)
    var_null_floor = 1.0 / max(len(finite_x) - 1, 1)
    var_floored = max(var_emp, var_null_floor)

    e_max_z = expected_max_normal(n_trials_effective)
    sr_star_emp = float(sr_null_shift) + math.sqrt(max(var_emp, 0.0)) * e_max_z
    sr_star_floor = float(sr_null_shift) + math.sqrt(var_floored) * e_max_z

    res_emp = probabilistic_sharpe_ratio(finite_x, sr_benchmark=sr_star_emp)
    res_floor = probabilistic_sharpe_ratio(finite_x, sr_benchmark=sr_star_floor)
    return {
        "status": res_emp["status"],
        "degenerate": res_emp["degenerate"],
        "reason": res_emp["reason"],
        "n_active_trial_sharpes": len(ts),
        "n_trials": float(n_trials_effective),
        "trial_sr_std_emp": math.sqrt(max(var_emp, 0.0)),
        "trial_sr_std_vfloor": math.sqrt(var_floored),
        "e_max_z": e_max_z,
        "sr_null_shift": float(sr_null_shift),
        "sr_star": sr_star_emp,
        "sr_star_vfloor": sr_star_floor,
        "sr_hat": res_emp["sr"],
        "skew": res_emp["skew"],
        "kurtosis_raw": res_emp["kurtosis_raw"],
        "T": int(res_emp["T"]),
        "dsr_z": res_emp["psr_z"],
        "dsr": res_emp["psr"],
        "dsr_z_vfloor": res_floor["psr_z"],
        "dsr_vfloor": res_floor["psr"],
    }


def effective_num_trials(
    columns: Sequence[Sequence[float]],
    *,
    compute_spectral: bool = False,
) -> dict[str, Any]:
    """Compute N_eff PR, avg/min correlation diagnostics, and optional Jacobi spectral entropy.

    By default (`compute_spectral=False`), computes PR directly via pairwise squared
    correlation sums without allocating an M x M matrix or running Jacobi decomposition.
    Set `compute_spectral=True` (`--profile extended`) to also compute spectral entropy,
    top-5 eigenvalues, and Jacobi convergence diagnostics (`converged`, `sweeps`, `max_offdiag`).
    """
    n_total = len(columns)
    if n_total == 0:
        return {
            "n_total_cols": 0,
            "n_active_cols": 0,
            "active_indices": [],
            "degenerate_indices": [],
            "n_eff_pr": 0.0,
            "n_eff_entropy": 0.0 if compute_spectral else None,
            "n_eff_avg_corr": 0.0,
            "avg_offdiag_corr": 0.0,
            "min_offdiag_corr": None,
            "max_offdiag_corr": None,
            "neg_corr_pair_share": 0.0,
            "mirror_pair_warning": False,
            "spectral_computed": compute_spectral,
            "top5_eigenvalues": [],
        }

    expected_len = len(columns[0])
    for idx, col in enumerate(columns):
        if len(col) != expected_len:
            raise ValueError(
                f"All trial columns must have equal length; col[0]={expected_len}, col[{idx}]={len(col)}"
            )

    standardized: list[array] = []
    active_indices: list[int] = []
    degenerate_indices: list[int] = []
    for idx, col in enumerate(columns):
        n = len(col)
        if n < 2:
            degenerate_indices.append(idx)
            continue
        mu = math.fsum(col) / n
        xc = [v - mu for v in col]
        ss = math.fsum(u * u for u in xc)
        sd = math.sqrt(ss / (n - 1))
        m2 = ss / n
        if sd > ZERO_STD_TOL and m2 > ZERO_VAR_TOL:
            inv_norm = 1.0 / math.sqrt(ss)
            standardized.append(array("d", (u * inv_norm for u in xc)))
            active_indices.append(idx)
        else:
            degenerate_indices.append(idx)

    n_active = len(standardized)
    if n_active == 0:
        return {
            "n_total_cols": n_total,
            "n_active_cols": 0,
            "active_indices": [],
            "degenerate_indices": degenerate_indices,
            "n_eff_pr": 0.0,
            "n_eff_entropy": 0.0 if compute_spectral else None,
            "n_eff_avg_corr": 0.0,
            "avg_offdiag_corr": 0.0,
            "min_offdiag_corr": None,
            "max_offdiag_corr": None,
            "neg_corr_pair_share": 0.0,
            "mirror_pair_warning": False,
            "spectral_computed": compute_spectral,
            "top5_eigenvalues": [],
        }
    if n_active == 1:
        res_one: dict[str, Any] = {
            "n_total_cols": n_total,
            "n_active_cols": 1,
            "active_indices": active_indices,
            "degenerate_indices": degenerate_indices,
            "n_eff_pr": 1.0,
            "n_eff_entropy": 1.0 if compute_spectral else None,
            "n_eff_avg_corr": 1.0,
            "avg_offdiag_corr": 1.0,
            "min_offdiag_corr": None,
            "max_offdiag_corr": None,
            "neg_corr_pair_share": 0.0,
            "mirror_pair_warning": False,
            "spectral_computed": compute_spectral,
            "top5_eigenvalues": [1.0] if compute_spectral else [],
        }
        if compute_spectral:
            res_one.update({"converged": True, "sweeps": 0, "max_offdiag": 0.0})
        return res_one

    corr: list[list[float]] | None = (
        [[0.0] * n_active for _ in range(n_active)] if compute_spectral else None
    )
    off_sum = 0.0
    sq_sum = float(n_active)
    min_corr = 1.0
    max_corr = -1.0
    neg_pairs = 0
    total_pairs = n_active * (n_active - 1) // 2

    for i in range(n_active):
        if corr is not None:
            corr[i][i] = 1.0
        zi = standardized[i]
        for j in range(i + 1, n_active):
            zj = standardized[j]
            rij = max(-1.0, min(1.0, math.fsum(a * b for a, b in zip(zi, zj, strict=True))))
            if corr is not None:
                corr[i][j] = rij
                corr[j][i] = rij
            off_sum += 2.0 * rij
            sq_sum += 2.0 * rij * rij
            if rij < min_corr:
                min_corr = rij
            if rij > max_corr:
                max_corr = rij
            if rij < 0.0:
                neg_pairs += 1

    n_eff_pr = (n_active * n_active) / max(sq_sum, 1e-18)
    rho_bar = off_sum / (n_active * (n_active - 1))
    n_eff_rho = n_active / (1.0 + (n_active - 1.0) * max(rho_bar, 0.0))
    neg_share = neg_pairs / total_pairs if total_pairs > 0 else 0.0
    mirror_warn = bool(min_corr <= -0.5)

    out: dict[str, Any] = {
        "n_total_cols": n_total,
        "n_active_cols": n_active,
        "active_indices": active_indices,
        "degenerate_indices": degenerate_indices,
        "n_eff_pr": n_eff_pr,
        "n_eff_entropy": None,
        "n_eff_avg_corr": n_eff_rho,
        "avg_offdiag_corr": rho_bar,
        "min_offdiag_corr": min_corr,
        "max_offdiag_corr": max_corr,
        "neg_corr_pair_share": neg_share,
        "mirror_pair_warning": mirror_warn,
        "spectral_computed": compute_spectral,
        "top5_eigenvalues": [],
    }

    if compute_spectral and corr is not None:
        jac = jacobi_eigenvalues_symmetric_with_diagnostics(corr)
        eigs = [max(0.0, v) for v in jac["eigenvalues"]]
        s1 = math.fsum(eigs)
        if s1 > 1e-18:
            ent = -math.fsum((v / s1) * math.log(v / s1) for v in eigs if (v / s1) > 1e-15)
            n_eff_ent = math.exp(ent)
        else:
            n_eff_ent = 1.0
        out["n_eff_entropy"] = n_eff_ent
        out["top5_eigenvalues"] = eigs[:5]
        out["converged"] = jac["converged"]
        out["sweeps"] = jac["sweeps"]
        out["max_offdiag"] = jac["max_offdiag"]

    return out


def wilcoxon_signed_rank(
    diffs: Sequence[float],
    *,
    zero_tol: float = 1e-12,
) -> dict[str, Any]:
    """Paired Wilcoxon signed-rank test on diffs (candidate - baseline)."""
    arr = finite_floats(diffs)
    nz = [v for v in arr if abs(v) > zero_tol]
    n = len(nz)
    if n == 0:
        return {
            "n_total": len(arr),
            "n_nonzero": 0,
            "n_pos": 0,
            "n_neg": 0,
            "w_plus": 0.0,
            "w_minus": 0.0,
            "z_two_sided": 0.0,
            "p_two_sided": 1.0,
            "p_greater": 0.5,
            "method": "degenerate_all_zero",
        }

    abs_nz = [abs(v) for v in nz]
    ranks, tie_counts = rankdata_average(abs_nz)
    w_plus = math.fsum(r for v, r in zip(nz, ranks, strict=True) if v > 0.0)
    w_minus = math.fsum(r for v, r in zip(nz, ranks, strict=True) if v < 0.0)
    n_pos = sum(1 for v in nz if v > 0.0)
    n_neg = n - n_pos

    if n <= 20:
        doubled_ranks = [int(round(2.0 * r)) for r in ranks]
        max_sum = sum(doubled_ranks)
        dp = [0] * (max_sum + 1)
        dp[0] = 1
        for dr in doubled_ranks:
            for s in range(max_sum, dr - 1, -1):
                dp[s] += dp[s - dr]
        total = float(1 << n)
        w2 = int(round(2.0 * w_plus))
        p_greater = sum(dp[w2:]) / total
        w2_min = min(w2, max_sum - w2)
        p_two = min(1.0, 2.0 * sum(dp[: w2_min + 1]) / total)
        mu = n * (n + 1) / 4.0
        tie_corr = sum(t * (t * t - 1) for t in tie_counts) / 48.0
        var = max(n * (n + 1) * (2 * n + 1) / 24.0 - tie_corr, 1e-18)
        sd = math.sqrt(var)
        z_signed = (w_plus - mu) / sd if sd > 0.0 else 0.0
        return {
            "n_total": len(arr),
            "n_nonzero": n,
            "n_pos": n_pos,
            "n_neg": n_neg,
            "w_plus": w_plus,
            "w_minus": w_minus,
            "z_two_sided": z_signed,
            "p_two_sided": p_two,
            "p_greater": p_greater,
            "method": "exact_dp" if not tie_counts else "exact_dp_tied",
        }

    mu = n * (n + 1) / 4.0
    tie_corr = sum(t * (t * t - 1) for t in tie_counts) / 48.0
    var = n * (n + 1) * (2 * n + 1) / 24.0 - tie_corr
    sd = math.sqrt(max(var, 1e-18))
    diff_mu = w_plus - mu
    z_abs = max(0.0, abs(diff_mu) - 0.5) / sd
    p_two = min(1.0, 2.0 * norm_sf(z_abs))
    p_greater = norm_sf((diff_mu - 0.5) / sd)
    return {
        "n_total": len(arr),
        "n_nonzero": n,
        "n_pos": n_pos,
        "n_neg": n_neg,
        "w_plus": w_plus,
        "w_minus": w_minus,
        "z_two_sided": diff_mu / sd,
        "p_two_sided": p_two,
        "p_greater": p_greater,
        "method": "normal_approx_tie_cc",
    }


def paired_t_test(diffs: Sequence[float], *, zero_tol: float = 0.0) -> dict[str, Any]:
    """Paired one-sample t-test on diffs (optionally filtering |diff| <= zero_tol)."""
    arr = finite_floats(diffs)
    active = [v for v in arr if abs(v) > zero_tol] if zero_tol > 0.0 else arr
    n = len(active)
    if n < 2:
        return {
            "status": "insufficient_sample",
            "n": n,
            "mean": active[0] if n == 1 else 0.0,
            "std": 0.0,
            "t_stat": float("nan"),
            "p_two_sided": float("nan"),
            "p_greater": float("nan"),
        }
    mu = math.fsum(active) / n
    ss = math.fsum((v - mu) ** 2 for v in active)
    sd = math.sqrt(ss / (n - 1))
    if sd <= ZERO_STD_TOL:
        if abs(mu) <= ZERO_STD_TOL:
            return {
                "status": "degenerate_zero_diff",
                "n": n,
                "mean": mu,
                "std": sd,
                "t_stat": 0.0,
                "p_two_sided": 1.0,
                "p_greater": 0.5,
            }
        return {
            "status": "degenerate_constant_nonzero_diff",
            "n": n,
            "mean": mu,
            "std": sd,
            "t_stat": float("nan"),
            "p_two_sided": float("nan"),
            "p_greater": float("nan"),
        }
    t_stat = mu / (sd / math.sqrt(n))
    p_two, p_greater = student_t_pvalues(t_stat, n - 1)
    return {
        "status": "ok",
        "n": n,
        "mean": mu,
        "std": sd,
        "t_stat": t_stat,
        "p_two_sided": p_two,
        "p_greater": p_greater,
    }
