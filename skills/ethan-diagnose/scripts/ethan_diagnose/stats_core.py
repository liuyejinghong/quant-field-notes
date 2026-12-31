"""Pure-Python 3.11+ statistical primitives: tie-aware ROC-AUC, cluster-robust AUC CI, exact/asymptotic Wald-Wolfowitz, Holm-Bonferroni, Purged K-Fold, and L2 Logistic."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Any, Sequence


def norm_cdf(z: float) -> float:
    return 0.5 * math.erfc(-z / math.sqrt(2.0))


def quantile(values: Sequence[float], q: float) -> float | None:
    if not values:
        return None
    s = sorted(values)
    if len(s) == 1:
        return float(s[0])
    pos = max(0.0, min(1.0, q)) * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return float(s[lo])
    frac = pos - lo
    return float(s[lo] * (1.0 - frac) + s[hi] * frac)


def mean(values: Sequence[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _average_ranks(values: Sequence[float]) -> list[float]:
    n = len(values)
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        v = values[order[i]]
        while j + 1 < n and values[order[j + 1]] == v:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0  # 1-based average rank
        for k in range(i, j + 1):
            ranks[order[k]] = avg_rank
        i = j + 1
    return ranks


def roc_auc_exact(y_true: Sequence[int], scores: Sequence[float]) -> float | None:
    """Exact tie-aware ROC-AUC via Mann-Whitney U statistic."""
    if len(y_true) != len(scores) or len(y_true) < 2:
        return None
    n_pos = sum(1 for y in y_true if y == 1)
    n_neg = len(y_true) - n_pos
    if n_pos == 0 or n_neg == 0:
        return None
    ranks = _average_ranks(scores)
    sum_pos_ranks = sum(r for r, y in zip(ranks, y_true) if y == 1)
    u_stat = sum_pos_ranks - n_pos * (n_pos + 1) / 2.0
    return u_stat / (n_pos * n_neg)


def auc_ci_hanley_mcneil(
    auc: float | None,
    n_pos: int,
    n_neg: int,
    z_crit: float = 1.959964,
) -> tuple[float, float] | None:
    """Hanley & McNeil (1982) closed-form approximate confidence interval for ROC-AUC."""
    if auc is None or n_pos < 2 or n_neg < 2:
        return None
    a = max(0.0, min(1.0, float(auc)))
    q1 = a / (2.0 - a) if (2.0 - a) > 1e-12 else 0.5
    q2 = (2.0 * a * a) / (1.0 + a)
    var = (a * (1.0 - a) + (n_pos - 1) * (q1 - a * a) + (n_neg - 1) * (q2 - a * a)) / (n_pos * n_neg)
    se = math.sqrt(max(0.0, var))
    lo = max(0.0, a - z_crit * se)
    hi = min(1.0, a + z_crit * se)
    return round(lo, 4), round(hi, 4)


def holm_bonferroni(p_values: Sequence[float | None]) -> list[float | None]:
    """Holm (1979) step-down FWER-adjusted p-values preserving None positions."""
    indexed = [(i, float(p)) for i, p in enumerate(p_values) if p is not None and math.isfinite(p)]
    out: list[float | None] = [None] * len(p_values)
    m = len(indexed)
    if m == 0:
        return out
    indexed.sort(key=lambda pair: (pair[1], pair[0]))
    running_max = 0.0
    for rank, (orig_i, p_raw) in enumerate(indexed):
        adj = min(1.0, max(0.0, p_raw) * (m - rank))
        if adj > running_max:
            running_max = adj
        out[orig_i] = round(min(1.0, running_max), 6)
    return out


def build_overlap_clusters(entry_ns: Sequence[int], exit_ns: Sequence[int]) -> list[list[int]]:
    """Partition trade indices [0..n-1] into connected holding-interval overlap clusters."""
    n = len(entry_ns)
    if n == 0:
        return []
    order = sorted(range(n), key=lambda i: (entry_ns[i], exit_ns[i], i))
    clusters: list[list[int]] = []
    cur_cluster = [order[0]]
    cur_max_exit = exit_ns[order[0]]
    for idx in order[1:]:
        if entry_ns[idx] <= cur_max_exit:
            cur_cluster.append(idx)
            if exit_ns[idx] > cur_max_exit:
                cur_max_exit = exit_ns[idx]
        else:
            clusters.append(cur_cluster)
            cur_cluster = [idx]
            cur_max_exit = exit_ns[idx]
    clusters.append(cur_cluster)
    return clusters


def auc_cluster_inference(
    y_true: Sequence[int],
    scores: Sequence[float],
    clusters: Sequence[Sequence[int]],
    *,
    direction: int = 1,
    n_boot: int = 200,
    seed: int = 42,
) -> dict[str, Any]:
    """Cluster-robust ROC-AUC inference (Obuchowski/DeLong placement influence + cluster bootstrap CI).

    Invariance property: duplicating overlapping trades inside the same cluster leaves the cluster
    influence scores, cluster SE, and effective block count strictly unchanged.
    """
    n = len(y_true)
    if n != len(scores) or n < 2:
        return {
            "auc": None,
            "auc_oriented": None,
            "se_cluster": None,
            "p_one_sided": None,
            "block_ci_95": None,
            "effective_blocks": 0,
        }
    n_pos = sum(1 for y in y_true if y == 1)
    n_neg = n - n_pos
    if n_pos == 0 or n_neg == 0:
        return {
            "auc": None,
            "auc_oriented": None,
            "se_cluster": None,
            "p_one_sided": None,
            "block_ci_95": None,
            "effective_blocks": len(clusters),
        }

    # Placement values V10 (for positives) and V01 (for negatives) in O(n log n)
    order = sorted(range(n), key=lambda i: scores[i])
    v10 = [0.0] * n
    v01 = [0.0] * n
    neg_below = 0
    pos_below = 0
    i = 0
    while i < n:
        j = i
        val = scores[order[i]]
        while j + 1 < n and scores[order[j + 1]] == val:
            j += 1
        pos_in = sum(1 for k in range(i, j + 1) if y_true[order[k]] == 1)
        neg_in = (j - i + 1) - pos_in
        pos_above = n_pos - pos_below - pos_in
        p_val = (neg_below + 0.5 * neg_in) / n_neg
        n_val = (pos_above + 0.5 * pos_in) / n_pos
        for k in range(i, j + 1):
            idx = order[k]
            if y_true[idx] == 1:
                v10[idx] = p_val
            else:
                v01[idx] = n_val
        pos_below += pos_in
        neg_below += neg_in
        i = j + 1

    auc = sum(v10[idx] for idx in range(n) if y_true[idx] == 1) / n_pos
    auc_oriented = auc if direction >= 0 else (1.0 - auc)

    non_empty_clusters = [c for c in clusters if c]
    g = len(non_empty_clusters)
    if g < 2:
        return {
            "auc": round(auc, 4),
            "auc_oriented": round(auc_oriented, 4),
            "se_cluster": None,
            "p_one_sided": None,
            "block_ci_95": None,
            "effective_blocks": g,
        }

    # Linearized influence per cluster (invariant to replicating identical overlapping trades inside a cluster)
    phi_sq_sum = 0.0
    for cl in non_empty_clusters:
        pos_term = sum(v10[idx] - auc for idx in cl if y_true[idx] == 1) / n_pos
        neg_term = sum(v01[idx] - auc for idx in cl if y_true[idx] == 0) / n_neg
        phi = pos_term + neg_term
        phi_sq_sum += phi * phi

    # Small-cluster degrees-of-freedom inflation g / max(1, g - 2) avoids anti-conservatism at modest G
    var_cluster = (g / (g - 1.0)) * phi_sq_sum
    dof_scale = math.sqrt(g / max(1.0, g - 2.0)) if g >= 4 else math.sqrt(2.0)
    se_cluster = math.sqrt(max(0.0, var_cluster)) * dof_scale

    if se_cluster <= 1e-12:
        if auc_oriented > 0.5 + 1e-12:
            # Perfect separation on G clusters -> conservative combinatorial tail bound
            p_one = max(1e-12, 2.0 ** (-min(g, 40)))
        elif auc_oriented < 0.5 - 1e-12:
            p_one = 1.0
        else:
            p_one = 0.5
    else:
        z_val = (auc_oriented - 0.5) / se_cluster
        p_one = max(0.0, min(1.0, 1.0 - norm_cdf(z_val)))

    # Cluster bootstrap for non-parametric 95% CI
    boot_aucs: list[float] = []
    if n_boot > 0 and g >= 4:
        rng = random.Random(seed)
        cl_items = [[(y_true[idx], scores[idx]) for idx in cl] for cl in non_empty_clusters]
        for _ in range(n_boot):
            by: list[int] = []
            bs: list[float] = []
            for _ in range(g):
                for yi, si in cl_items[rng.randrange(g)]:
                    by.append(yi)
                    bs.append(si)
            ba = roc_auc_exact(by, bs)
            if ba is not None:
                boot_aucs.append(ba)

    if len(boot_aucs) >= max(20, n_boot // 4):
        b_lo = quantile(boot_aucs, 0.025)
        b_hi = quantile(boot_aucs, 0.975)
        assert b_lo is not None and b_hi is not None
        block_ci = (round(max(0.0, b_lo), 4), round(min(1.0, b_hi), 4))
    else:
        z95 = 1.959964
        block_ci = (
            round(max(0.0, auc - z95 * se_cluster), 4),
            round(min(1.0, auc + z95 * se_cluster), 4),
        )

    return {
        "auc": round(auc, 4),
        "auc_oriented": round(auc_oriented, 4),
        "se_cluster": round(se_cluster, 5),
        "p_one_sided": round(p_one, 6),
        "block_ci_95": list(block_ci),
        "effective_blocks": g,
    }


def block_bootstrap_mean_diff_ci(
    cluster_pairs: Sequence[tuple[list[float], list[float]]],
    *,
    n_boot: int = 300,
    seed: int = 42,
) -> tuple[tuple[float, float] | None, int]:
    """Time-block bootstrap 95% CI for mean(group_k) - mean(group_0) over overlap clusters."""
    active = [(sum(a), len(a), sum(b), len(b)) for a, b in cluster_pairs if a or b]
    g = len(active)
    if g < 4:
        return None, g
    rng = random.Random(seed)
    diffs: list[float] = []
    # CPython Random.randrange(g) uses this exact rejection stream, including
    # the extra bit for powers of two. Never use modulo or choices().
    getbits, bits = rng.getrandbits, g.bit_length()
    for _ in range(n_boot):
        sum_a = 0.0
        cnt_a = 0
        sum_b = 0.0
        cnt_b = 0
        for _ in range(g):
            j = getbits(bits)
            while j >= g:
                j = getbits(bits)
            a, na, b, nb = active[j]
            if na:
                sum_a += a
                cnt_a += na
            if nb:
                sum_b += b
                cnt_b += nb
        if cnt_a > 0 and cnt_b > 0:
            diffs.append((sum_a / cnt_a) - (sum_b / cnt_b))
    if len(diffs) < max(20, n_boot // 4):
        return None, g
    lo = quantile(diffs, 0.025)
    hi = quantile(diffs, 0.975)
    assert lo is not None and hi is not None
    return (round(lo, 6), round(hi, 6)), g


def spearman_corr(xs: Sequence[float], ys: Sequence[float]) -> float | None:
    n = len(xs)
    if n != len(ys) or n < 3:
        return None
    rx = _average_ranks(xs)
    ry = _average_ranks(ys)
    mx = sum(rx) / n
    my = sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if dx <= 1e-12 or dy <= 1e-12:
        return None
    return max(-1.0, min(1.0, num / (dx * dy)))


def lag1_autocorr(series: Sequence[float]) -> float | None:
    n = len(series)
    if n < 4:
        return None
    mu = sum(series) / n
    var = sum((x - mu) ** 2 for x in series)
    if var <= 1e-15:
        return None
    cov = sum((series[i] - mu) * (series[i - 1] - mu) for i in range(1, n))
    return max(-1.0, min(1.0, cov / var))


def _exact_runs_counts(n1: int, n0: int) -> dict[int, int]:
    """Exact combinatorial run counts conditioned on (n1, n0) using arbitrary-precision math.comb."""
    max_r = 2 * min(n1, n0) + (1 if n1 != n0 else 0)
    counts: dict[int, int] = {}
    for r in range(2, max_r + 1):
        if r % 2 == 0:
            k = r // 2
            c = 2 * math.comb(n1 - 1, k - 1) * math.comb(n0 - 1, k - 1)
        else:
            k = (r - 1) // 2
            c1 = math.comb(n1 - 1, k) * math.comb(n0 - 1, k - 1) if n1 - 1 >= k else 0
            c2 = math.comb(n1 - 1, k - 1) * math.comb(n0 - 1, k) if n0 - 1 >= k else 0
            c = c1 + c2
        if c > 0:
            counts[r] = c
    return counts


def wald_wolfowitz_runs_test(binary_seq: Sequence[int]) -> dict[str, Any]:
    """Wald-Wolfowitz (1940) runs test: exact combinatorial for small/imbalanced samples, normal approximation otherwise."""
    n = len(binary_seq)
    n1 = sum(1 for b in binary_seq if b == 1)
    n0 = n - n1
    if n < 4 or n1 == 0 or n0 == 0:
        return {
            "n": n,
            "n_losses": n1,
            "n_non_losses": n0,
            "observed_runs": None,
            "expected_runs": None,
            "z_stat": None,
            "p_value": None,
            "p_lower": None,
            "method": "untestable_single_class",
            "lag1_autocorr": lag1_autocorr([float(b) for b in binary_seq]),
        }
    runs = 1 + sum(1 for i in range(1, n) if binary_seq[i] != binary_seq[i - 1])
    mu_r = 1.0 + (2.0 * n1 * n0) / n
    var_r = (2.0 * n1 * n0 * (2.0 * n1 * n0 - n)) / (n * n * (n - 1))
    if var_r <= 1e-15:
        z_stat = 0.0
    else:
        std_r = math.sqrt(var_r)
        diff = runs - mu_r
        if abs(diff) <= 0.5:
            z_stat = 0.0
        else:
            z_stat = (diff - 0.5 if diff > 0 else diff + 0.5) / std_r

    if n <= 60 or min(n1, n0) <= 5:
        method = "exact_combinatorial"
        total = math.comb(n, n1)
        counts = _exact_runs_counts(n1, n0)
        p_obs = counts.get(runs, 0)
        p_lower = sum(c for r, c in counts.items() if r <= runs) / total
        p_val = sum(c for c in counts.values() if c <= p_obs) / total
    else:
        method = "normal_approximation"
        if var_r <= 1e-15:
            p_val = 1.0
            p_lower = 1.0
        else:
            std_r = math.sqrt(var_r)
            p_val = 2.0 * (1.0 - norm_cdf(abs(z_stat)))
            z_low = (runs - mu_r + 0.5) / std_r if runs < mu_r else (runs - mu_r) / std_r
            p_lower = norm_cdf(z_low)

    return {
        "n": n,
        "n_losses": n1,
        "n_non_losses": n0,
        "observed_runs": runs,
        "expected_runs": round(mu_r, 3),
        "z_stat": round(z_stat, 4),
        "p_value": round(max(0.0, min(1.0, p_val)), 6),
        "p_lower": round(max(0.0, min(1.0, p_lower)), 6),
        "method": method,
        "lag1_autocorr": (
            round(ac, 4) if (ac := lag1_autocorr([float(b) for b in binary_seq])) is not None else None
        ),
    }


def purged_kfold_splits(
    entry_ts: Sequence[float | int],
    exit_ts: Sequence[float | int],
    n_splits: int = 5,
    embargo_pct: float = 0.01,
) -> list[tuple[list[int], list[int]]]:
    """Lopez de Prado (2018) Ch. 7 Purged & Embargoed K-Fold with embargo strictly AFTER max(test_exit_ts)."""
    n = len(entry_ts)
    if n < n_splits or n_splits < 2:
        return []
    embargo = max(0, int(math.ceil(n * embargo_pct)))
    fold_sizes = [n // n_splits + (1 if i < (n % n_splits) else 0) for i in range(n_splits)]
    splits: list[tuple[list[int], list[int]]] = []
    start = 0
    for fsize in fold_sizes:
        end = start + fsize
        test_idx = list(range(start, end))
        t_min = min(entry_ts[i] for i in test_idx)
        t_max = max(exit_ts[i] for i in test_idx)

        # Count embargo trades starting strictly AFTER max(test_exit_ts) so overlapping holds cannot swallow embargo
        embargo_set: set[int] = set()
        if embargo > 0:
            post_non_overlap = [i for i in range(end, n) if entry_ts[i] > t_max]
            for i in post_non_overlap[:embargo]:
                embargo_set.add(i)

        train_idx: list[int] = []
        for i in range(n):
            if start <= i < end or i in embargo_set:
                continue
            if entry_ts[i] <= t_max and exit_ts[i] >= t_min:
                continue
            train_idx.append(i)
        splits.append((train_idx, test_idx))
        start = end
    return splits


def _sigmoid(z: float) -> float:
    if z >= 0.0:
        ez = math.exp(-min(z, 60.0))
        return 1.0 / (1.0 + ez)
    ez = math.exp(max(z, -60.0))
    return ez / (1.0 + ez)


def _solve_linear_system(a: list[list[float]], b: list[float]) -> list[float] | None:
    """Gaussian elimination with partial pivoting for small dense systems."""
    m = len(b)
    mat = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(m):
        piv = max(range(col, m), key=lambda r: abs(mat[r][col]))
        if abs(mat[piv][col]) < 1e-12:
            return None
        if piv != col:
            mat[col], mat[piv] = mat[piv], mat[col]
        diag = mat[col][col]
        for j in range(col, m + 1):
            mat[col][j] /= diag
        for r in range(m):
            if r == col:
                continue
            factor = mat[r][col]
            if factor == 0.0:
                continue
            for j in range(col, m + 1):
                mat[r][j] -= factor * mat[col][j]
    return [mat[i][m] for i in range(m)]


@dataclass(frozen=True, slots=True)
class LogisticModel:
    constant_prob: float | None
    active_cols: list[int]
    meds: list[float]
    means: list[float]
    stds: list[float]
    weights: list[float]
    converged: bool = True
    iterations: int = 0

    @property
    def active_features(self) -> int:
        return len(self.active_cols)


@dataclass(frozen=True, slots=True)
class LogisticFoldCache:
    """Pre-standardized test columns and baseline linear predictors for fast exact single-column MDA."""

    model: LogisticModel
    col_to_pos: dict[int, int]
    z_cols: list[list[float]]
    base_logits: list[float]
    base_preds: list[float]


def fit_logistic_model(
    x_train_raw: Sequence[Sequence[float | None]],
    y_train: Sequence[int],
    l2_reg: float = 1.0,
    max_iter: int = 35,
) -> LogisticModel:
    """Fit L2-regularized logistic regression with strict train-only imputation & Z-score scaling."""
    n_tr = len(x_train_raw)
    if n_tr < 4:
        base_p = sum(y_train) / n_tr if n_tr else 0.5
        return LogisticModel(base_p, [], [], [], [], [], converged=True, iterations=0)
    p_pos = sum(1 for y in y_train if y == 1)
    if p_pos == 0 or p_pos == n_tr:
        return LogisticModel(p_pos / n_tr, [], [], [], [], [], converged=True, iterations=0)

    d = len(x_train_raw[0])
    meds: list[float] = []
    means: list[float] = []
    stds: list[float] = []
    active_cols: list[int] = []
    for j in range(d):
        valid = [float(row[j]) for row in x_train_raw if row[j] is not None and math.isfinite(row[j])]
        if not valid:
            meds.append(0.0)
            means.append(0.0)
            stds.append(1.0)
            continue
        med = quantile(valid, 0.5) or 0.0
        filled = [float(row[j]) if (row[j] is not None and math.isfinite(row[j])) else med for row in x_train_raw]
        mu = sum(filled) / n_tr
        var = sum((v - mu) ** 2 for v in filled) / max(1, n_tr - 1)
        sd = math.sqrt(var)
        meds.append(med)
        means.append(mu)
        stds.append(sd if sd > 1e-12 else 1.0)
        if sd > 1e-12:
            active_cols.append(j)

    if not active_cols:
        return LogisticModel(p_pos / n_tr, [], meds, means, stds, [], converged=True, iterations=0)

    x_tr: list[list[float]] = []
    for row in x_train_raw:
        vec = [1.0]
        for j in active_cols:
            raw = row[j]
            val = float(raw) if (raw is not None and math.isfinite(raw)) else meds[j]
            z = (val - means[j]) / stds[j]
            vec.append(max(-8.0, min(8.0, z)))
        x_tr.append(vec)

    m = len(x_tr[0])
    w = [0.0] * m
    w[0] = math.log(p_pos / (n_tr - p_pos))
    lam = max(1e-4, float(l2_reg))

    converged = False
    iters = 0
    for it in range(1, max_iter + 1):
        iters = it
        grad = [0.0] * m
        hess = [[0.0] * m for _ in range(m)]
        for i in range(n_tr):
            xi = x_tr[i]
            dot = sum(w[k] * xi[k] for k in range(m))
            pi = _sigmoid(dot)
            err = pi - y_train[i]
            wt = max(1e-6, pi * (1.0 - pi))
            for k in range(m):
                xik = xi[k]
                grad[k] += err * xik
                w_xik = wt * xik
                row_h = hess[k]
                for l in range(k, m):
                    row_h[l] += w_xik * xi[l]
        for k in range(m):
            for l in range(k):
                hess[k][l] = hess[l][k]
        for k in range(1, m):
            grad[k] += lam * w[k]
            hess[k][k] += lam
        hess[0][0] += 1e-6

        step = _solve_linear_system(hess, grad)
        if step is None:
            lr = 0.1 / n_tr
            for k in range(m):
                w[k] -= lr * grad[k]
            continue
        max_step = max(abs(s) for s in step)
        scale = min(1.0, 2.0 / max_step) if max_step > 2.0 else 1.0
        for k in range(m):
            w[k] -= scale * step[k]
        if max_step < 1e-5:
            converged = True
            break

    return LogisticModel(None, active_cols, meds, means, stds, w, converged=converged, iterations=iters)


def prepare_logistic_cache(
    model: LogisticModel,
    x_test_raw: Sequence[Sequence[float | None]],
) -> LogisticFoldCache:
    """Standardize test rows once and cache base logits + predictions for O(n_te) column-permutation updates."""
    n_te = len(x_test_raw)
    if model.constant_prob is not None or not model.active_cols:
        p0 = model.constant_prob if model.constant_prob is not None else 0.5
        return LogisticFoldCache(model=model, col_to_pos={}, z_cols=[], base_logits=[], base_preds=[p0] * n_te)

    w = model.weights
    k_act = len(model.active_cols)
    col_to_pos = {j: pos for pos, j in enumerate(model.active_cols)}
    z_cols: list[list[float]] = [[0.0] * n_te for _ in range(k_act)]
    base_logits = [w[0]] * n_te

    for pos, j in enumerate(model.active_cols):
        med = model.meds[j]
        mu = model.means[j]
        sd = model.stds[j]
        wj = w[pos + 1]
        z_col = z_cols[pos]
        for r_i, row in enumerate(x_test_raw):
            raw = row[j]
            val = float(raw) if (raw is not None and math.isfinite(raw)) else med
            z = max(-8.0, min(8.0, (val - mu) / sd))
            z_col[r_i] = z
            base_logits[r_i] += wj * z

    base_preds = [_sigmoid(lg) for lg in base_logits]
    return LogisticFoldCache(
        model=model,
        col_to_pos=col_to_pos,
        z_cols=z_cols,
        base_logits=base_logits,
        base_preds=base_preds,
    )


def predict_permuted_column(
    cache: LogisticFoldCache,
    col_idx: int,
    perm_order: Sequence[int],
) -> list[float]:
    """Update cached base logits by w_j * (z_perm - z_orig) and apply sigmoid (exact match to full recompute)."""
    pos = cache.col_to_pos.get(col_idx)
    if pos is None:
        return cache.base_preds
    wj = cache.model.weights[pos + 1]
    z_col = cache.z_cols[pos]
    base_logits = cache.base_logits
    return [_sigmoid(base_logits[k] + wj * (z_col[perm_order[k]] - z_col[k])) for k in range(len(base_logits))]


def predict_logistic_model(
    model: LogisticModel,
    x_test_raw: Sequence[Sequence[float | None]],
) -> list[float]:
    n_te = len(x_test_raw)
    if n_te == 0:
        return []
    if model.constant_prob is not None:
        return [model.constant_prob] * n_te
    w = model.weights
    preds: list[float] = []
    for row in x_test_raw:
        dot = w[0]
        for idx, j in enumerate(model.active_cols, start=1):
            raw = row[j]
            val = float(raw) if (raw is not None and math.isfinite(raw)) else model.meds[j]
            z = max(-8.0, min(8.0, (val - model.means[j]) / model.stds[j]))
            dot += w[idx] * z
        preds.append(_sigmoid(dot))
    return preds


def fit_predict_logistic(
    x_train_raw: Sequence[Sequence[float | None]],
    y_train: Sequence[int],
    x_test_raw: Sequence[Sequence[float | None]],
    l2_reg: float = 1.0,
    max_iter: int = 35,
) -> list[float]:
    """Fit L2 logistic regression and predict probabilities on test rows."""
    if not x_test_raw:
        return []
    model = fit_logistic_model(x_train_raw, y_train, l2_reg=l2_reg, max_iter=max_iter)
    return predict_logistic_model(model, x_test_raw)
