"""Low-level pure-stdlib special functions, ranking, and symmetric Jacobi solver."""

from __future__ import annotations

import math
from typing import Sequence

EULER_MASCHERONI = 0.5772156649015328606
_SQRT2 = math.sqrt(2.0)
_SQRT2PI = math.sqrt(2.0 * math.pi)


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
    """Standard normal inverse CDF Phi^{-1}(p) via Acklam + Halley (~1e-15)."""
    if not (0.0 < p < 1.0):
        if p == 0.0:
            return float("-inf")
        if p == 1.0:
            return float("inf")
        raise ValueError(f"p must be in (0, 1), got {p}")

    a = (
        -3.969683028665376e01,
        2.209460984245205e02,
        -2.759285104469687e02,
        1.383577518672690e02,
        -3.066479806614716e01,
        2.506628277459239e00,
    )
    b = (
        -5.447609879822406e01,
        1.615858368580409e02,
        -1.556989798598866e02,
        6.680131188771972e01,
        -1.328068155288572e01,
    )
    c = (
        -7.784894002430293e-03,
        -3.223964580411365e-01,
        -2.400758277161838e00,
        -2.549732539343734e00,
        4.374664141464968e00,
        2.938163982698783e00,
    )
    d = (
        7.784695709041462e-03,
        3.224671290700398e-01,
        2.445134137142996e00,
        3.754408661907416e00,
    )
    p_low = 0.02425
    p_high = 1.0 - p_low

    if p < p_low:
        q = math.sqrt(-2.0 * math.log(p))
        x = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    elif p <= p_high:
        q = p - 0.5
        r = q * q
        x = (
            (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5])
            * q
            / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)
        )
    else:
        q = math.sqrt(-2.0 * math.log(1.0 - p))
        x = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )

    err = norm_cdf(x) - p
    pdf = norm_pdf(x)
    if pdf > 0.0:
        u = err / pdf
        x -= u / (1.0 + 0.5 * x * u)
    return float(x)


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


def jacobi_eigenvalues_symmetric(
    matrix: Sequence[Sequence[float]],
    *,
    tol: float = 1e-12,
    max_sweeps: int = 80,
) -> list[float]:
    """Compute eigenvalues of a real symmetric matrix via cyclic Jacobi rotations."""
    n = len(matrix)
    if n == 0:
        return []
    if n == 1:
        return [float(matrix[0][0])]

    a = [[0.5 * (float(matrix[i][j]) + float(matrix[j][i])) for j in range(n)] for i in range(n)]
    for _ in range(max_sweeps):
        max_off = 0.0
        for p in range(n - 1):
            row_p = a[p]
            for q in range(p + 1, n):
                val = abs(row_p[q])
                if val > max_off:
                    max_off = val
        if max_off <= tol:
            break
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
    return sorted((a[i][i] for i in range(n)), reverse=True)
