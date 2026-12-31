"""Paired Sharpe inference on aligned, per-period log returns (zero hurdle)."""
from __future__ import annotations

from array import array
import math
import random
from typing import Sequence

from .math_core import hansen_hac_long_run_var
from .resampling import _circular_prefix_sum, _percentile
from .stats_math import ZERO_STD_TOL, sharpe_hac_inference


def _standardize(x):
    mu = math.fsum(x) / len(x)
    sd = math.sqrt(math.fsum((v - mu) ** 2 for v in x) / len(x))
    if sd <= ZERO_STD_TOL:
        return None
    return sd, mu / sd, array("d", ((v - mu) / sd for v in x))


def _studentized_interval(x, y, sx, sy, block, samples, seed):
    """Ledoit & Wolf (2008), §3.2.2. Fixed circular blocks, symmetric |t*|.
    Observed SE uses the suite's stationary HAC, not a fitted QS bandwidth.
    The last partial block contributes to means, not the full-block covariance.
    """
    n = len(x)
    b = max(1, round(block))
    count, tail = divmod(n, b)
    result = {"status": "unavailable", "block_size": b, "n_boot": samples,
              "valid": 0, "ci95": None, "observed_se_method": "stationary_hac"}
    if count < 2:
        return result
    influence = [u - v - .5 * (sx * (u*u - 1) - sy * (v*v - 1)) for u, v in zip(x, y)]
    se = math.sqrt(max(0.0, hansen_hac_long_run_var([influence], block)[0]) / n)
    if se <= ZERO_STD_TOL:
        return result
    prefixes = [_circular_prefix_sum(z) for z in (x, y, array("d", (u*u for u in x)), array("d", (v*v for v in y)))]
    rng = random.Random(seed)
    stats = []
    # Block sums are sufficient for both the resampled moments and delta-method SE.
    def sums(length):
        return [array("d", (p[j + length] - p[j] for j in range(n))) for p in prefixes]

    ax, ay, axx, ayy = sums(b)
    for _ in range(samples):
        starts = [rng.randrange(n) for _ in range(count)]
        end = rng.randrange(n) if tail else 0
        mx, my, xx, yy = (
            (math.fsum(col[j] for j in starts) + (p[end + tail] - p[end])) / n
            for col, p in zip((ax, ay, axx, ayy), prefixes)
        )
        vx, vy = xx - mx*mx, yy - my*my
        if min(vx, vy) <= 1e-24:
            continue
        rx, ry = (sx + mx) / math.sqrt(vx), (sy + my) / math.sqrt(vy)
        gx, gy = 1 / math.sqrt(vx) + rx*mx/vx, 1 / math.sqrt(vy) + ry*my/vy
        hx, hy = -.5 * rx/vx, -.5 * ry/vy
        offset = b * (gx*mx + hx*xx - gy*my - hy*yy)
        variance = math.fsum(
            (gx*ax[j] + hx*axx[j] - gy*ay[j] - hy*ayy[j] - offset) ** 2 for j in starts
        ) / (b * count * n)
        if variance > ZERO_STD_TOL ** 2:
            stats.append(abs((rx - ry) - (sx - sy)) / math.sqrt(variance))
    result.update(valid=len(stats), se=se)
    if len(stats) >= max(20, math.ceil(.9 * samples)):
        radius = se * _percentile(sorted(stats), 95)
        result.update(status="ok", ci95=[sx - sy - radius, sx - sy + radius])
    return result


def paired_risk(candidate: Sequence[float], baseline: Sequence[float], *, block: float,
                samples: int, seed: int, return_type: str = "log") -> dict:
    n = len(candidate)
    out = {"status": "unavailable", "k_vol": None, "memmel": None, "ledoit_wolf": None,
           "equal_vol_hac": None, "reason_codes": [], "basis": "log_decimal"}
    if n < 4 or len(baseline) != n:
        out["reason_codes"].append("INSUFFICIENT_PAIRED_PERIODS")
        return out
    a, b = _standardize(candidate), _standardize(baseline)
    if a is None or b is None:
        out["reason_codes"].append("ZERO_VOLATILITY")
        return out
    sc, sx, x = a
    sb, sy, y = b
    k = sc / sb
    rho = max(-1., min(1., math.fsum(u*v for u, v in zip(x, y)) / n))
    out.update(k_vol=k, correlation=rho, sharpe_difference=sx - sy)
    diff = array("d", (c - k*r for c, r in zip(candidate, baseline)))
    out["equal_vol_hac"] = sharpe_hac_inference(diff, block)
    omega = hansen_hac_long_run_var([diff], block)[0]
    out["equal_vol_hac"].update(mean=math.fsum(diff)/n,
                                 t_mean=math.fsum(diff)/math.sqrt(n*omega) if omega > 1e-18 else None)
    # Flag exact leverage even below the volatility screening thresholds. Detect it
    # on the source scale too: log1p(k*r) need not be k*log1p(r).
    transform = math.expm1 if return_type == "simple" else float
    pivot = max(range(n), key=lambda i: abs(baseline[i]))
    scale = transform(candidate[pivot]) / transform(baseline[pivot])
    if scale > 1 + 1e-9 and all(math.isclose(transform(c), scale * transform(r), rel_tol=1e-10, abs_tol=1e-14)
                                for c, r in zip(candidate, baseline)):
        out["reason_codes"].append("PURE_LEVERAGE_REPLICA")
    variance = (2*(1-rho) + .5*(sx*sx + sy*sy - 2*sx*sy*rho*rho)) / n
    # For a constant additive shift, rho=1 does not make the Sharpe
    # difference singular: the common estimated volatility is still random.
    if rho >= 1 - 1e-12 and math.isclose(k, 1., rel_tol=1e-12) and sx != sy:
        shift = math.fsum(c - r for c, r in zip(candidate, baseline)) / n
        if shift and all(abs((c - r) - shift) <= 4 * max(math.ulp(c), math.ulp(r), math.ulp(shift))
                         for c, r in zip(candidate, baseline)):
            out["constant_shift"] = shift
            variance = .5 * (sx - sy)**2 / n
    if variance <= 0 or (1 - abs(rho) <= 1e-12 and "constant_shift" not in out):
        out["reason_codes"].append("SINGULAR_SHARPE_PAIR")
        return out
    z = (sx - sy) / math.sqrt(variance)
    p = math.erfc(abs(z) / math.sqrt(2))
    p_greater = .5 * math.erfc(z / math.sqrt(2))
    out["memmel"] = {"z": z, "p_two_sided": p, "p_greater": p_greater, "se": math.sqrt(variance)}
    out["ledoit_wolf"] = _studentized_interval(x, y, sx, sy, block, samples, seed)
    out["status"] = "ok" if out["ledoit_wolf"]["status"] == "ok" else "partial"
    amplified = k > 1.05 or (k > 1.02 and rho >= .98)
    if amplified and (z <= 0 or p_greater >= .05):
        out["reason_codes"].append("VOLATILITY_UP_NO_SHARPE_GAIN")
    return out
