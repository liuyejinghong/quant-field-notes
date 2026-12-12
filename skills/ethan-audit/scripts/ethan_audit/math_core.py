"""Low-level pure-stdlib special functions, ranking, HAC kernel, and Jacobi solver."""

from __future__ import annotations

import math
from statistics import NormalDist
from typing import Any, Sequence

EULER_MASCHERONI = 0.5772156649015328606
_SQRT2 = math.sqrt(2.0)
_SQRT2PI = math.sqrt(2.0 * math.pi)
_STD_NORMAL = NormalDist(0.0, 1.0)


def norm_cdf(z: float) -> float:
    """Standard normal CDF Phi(z) accurate to machine precision."""
    if not math.isfinite(z):
        if math.isnan(z):
            return float("nan")
        return 1.0 if z > 0.0 else 0.0
    return 0.5 * math.erfc(-z / _SQRT2)


def norm_sf(z: float) -> float:
    """Standard normal survival function 1 - Phi(z) without cancellation in upper tail."""
    if not math.isfinite(z):
        if math.isnan(z):
            return float("nan")
        return 0.0 if z > 0.0 else 1.0
    return 0.5 * math.erfc(z / _SQRT2)


def norm_pdf(z: float) -> float:
    """Standard normal PDF phi(z)."""
    return math.exp(-0.5 * z * z) / _SQRT2PI


def norm_ppf(p: float) -> float:
    """Standard normal inverse CDF Phi^{-1}(p) via stdlib NormalDist.inv_cdf (~1e-16)."""
    if isinstance(p, bool) or not isinstance(p, (int, float)) or math.isnan(p):
        raise ValueError(f"p must be in [0, 1], got {p!r}")
    pf = float(p)
    if pf == 0.0:
        return float("-inf")
    if pf == 1.0:
        return float("inf")
    if not (0.0 < pf < 1.0):
        raise ValueError(f"p must be in (0, 1), got {p}")
    return float(_STD_NORMAL.inv_cdf(pf))


def _betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for regularized incomplete beta I_x(a, b)."""
    eps = 3.0e-14
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, 201):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def regularized_incomplete_beta(a: float, b: float, x: float) -> float:
    """Regularized incomplete beta function I_x(a, b) for x in [0, 1]."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_bt = (
        math.lgamma(a + b)
        - math.lgamma(a)
        - math.lgamma(b)
        + a * math.log(x)
        + b * math.log(1.0 - x)
    )
    bt = math.exp(ln_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def student_t_pvalues(t_stat: float, df: int) -> tuple[float, float]:
    """Return (p_two_sided, p_greater) for Student-t(df)."""
    if df <= 0 or not math.isfinite(t_stat):
        return (float("nan"), float("nan"))
    if df > 10000:
        p_greater = norm_sf(t_stat)
        p_two = min(1.0, 2.0 * norm_sf(abs(t_stat)))
        return (p_two, p_greater)
    x = df / (df + t_stat * t_stat)
    p_two = min(1.0, max(0.0, regularized_incomplete_beta(0.5 * df, 0.5, x)))
    p_greater = 0.5 * p_two if t_stat >= 0.0 else 1.0 - 0.5 * p_two
    return (p_two, p_greater)


def finite_floats(values: Sequence[float]) -> list[float]:
    """Filter sequence to finite non-boolean Python floats."""
    return [
        float(v)
        for v in values
        if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
    ]


def rankdata_average(values: Sequence[float]) -> tuple[list[float], list[int]]:
    """Assign 1-based average ranks for ties, returning (ranks, tie_counts)."""
    n = len(values)
    order = sorted(range(n), key=lambda idx: values[idx])
    ranks = [0.0] * n
    tie_counts: list[int] = []
    i = 0
    while i < n:
        j = i + 1
        vi = values[order[i]]
        while j < n and values[order[j]] == vi:
            j += 1
        avg_rank = 0.5 * (i + 1 + j)
        for k in range(i, j):
            ranks[order[k]] = avg_rank
        if j - i > 1:
            tie_counts.append(j - i)
        i = j
    return ranks, tie_counts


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


def jacobi_eigenvalues_symmetric_with_diagnostics(
    matrix: Sequence[Sequence[float]],
    *,
    tol: float = 1e-12,
    max_sweeps: int = 80,
) -> dict[str, Any]:
    """Compute eigenvalues of a real symmetric matrix via cyclic Jacobi with convergence stats."""
    n = len(matrix)
    if n == 0:
        return {"eigenvalues": [], "converged": True, "sweeps": 0, "max_offdiag": 0.0}
    if n == 1:
        return {
            "eigenvalues": [float(matrix[0][0])],
            "converged": True,
            "sweeps": 0,
            "max_offdiag": 0.0,
        }

    a = [[0.5 * (float(matrix[i][j]) + float(matrix[j][i])) for j in range(n)] for i in range(n)]
    converged = False
    sweeps_run = 0
    max_off = 0.0

    for sweep in range(1, max_sweeps + 1):
        max_off = 0.0
        for p in range(n - 1):
            row_p = a[p]
            for q in range(p + 1, n):
                val = abs(row_p[q])
                if val > max_off:
                    max_off = val
        if max_off <= tol:
            converged = True
            break
        sweeps_run = sweep
        thresh = 0.2 * max_off if max_off > 1e-6 else 0.0
        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = a[p][q]
                if abs(apq) <= max(tol, thresh):
                    continue
                app = a[p][p]
                aqq = a[q][q]
                tau = (aqq - app) / (2.0 * apq)
                t = (
                    1.0 / (tau + math.hypot(1.0, tau))
                    if tau >= 0.0
                    else -1.0 / (-tau + math.hypot(1.0, tau))
                )
                c = 1.0 / math.hypot(1.0, t)
                s = t * c
                rho = s / (1.0 + c)
                a[p][p] = app - t * apq
                a[q][q] = aqq + t * apq
                a[p][q] = 0.0
                a[q][p] = 0.0
                for r in range(n):
                    if r == p or r == q:
                        continue
                    g = a[r][p]
                    h = a[r][q]
                    nrp = g - s * (h + rho * g)
                    nrq = h + s * (g - rho * h)
                    a[r][p] = nrp
                    a[p][r] = nrp
                    a[r][q] = nrq
                    a[q][r] = nrq

    if not converged:
        max_off = 0.0
        for p in range(n - 1):
            row_p = a[p]
            for q in range(p + 1, n):
                val = abs(row_p[q])
                if val > max_off:
                    max_off = val
        converged = max_off <= tol

    return {
        "eigenvalues": sorted((a[i][i] for i in range(n)), reverse=True),
        "converged": converged,
        "sweeps": sweeps_run,
        "max_offdiag": max_off,
    }


def jacobi_eigenvalues_symmetric(
    matrix: Sequence[Sequence[float]],
    *,
    tol: float = 1e-12,
    max_sweeps: int = 80,
) -> list[float]:
    """Compute eigenvalues of a real symmetric matrix via cyclic Jacobi rotations."""
    return list(
        jacobi_eigenvalues_symmetric_with_diagnostics(matrix, tol=tol, max_sweeps=max_sweeps)[
            "eigenvalues"
        ]
    )
