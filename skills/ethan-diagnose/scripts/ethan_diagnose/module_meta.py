"""M6: Zero-leakage Purged & Embargoed K-Fold Meta-Labeling with 3-tier evidence, Holm-Bonferroni, time-block CI, and cached-logit MDA."""

from __future__ import annotations

import math
import random
from typing import Any

from .io_loaders import FeatureTable, TradeRecord
from .stats_core import (
    LogisticFoldCache,
    LogisticModel,
    auc_ci_hanley_mcneil,
    auc_cluster_inference,
    build_overlap_clusters,
    fit_logistic_model,
    holm_bonferroni,
    mean,
    predict_logistic_model,
    predict_permuted_column,
    prepare_logistic_cache,
    purged_kfold_splits,
    quantile,
    roc_auc_exact,
)
from .time_utils import sec_to_ns


def _label_trade(t: TradeRecord, mode: str, deadband: float, be_cap: float) -> int:
    if mode == "substantive_win":
        return 1 if t.ret > be_cap else 0
    if mode == "gross_above_deadband":
        if t.gross_ret is None:
            raise ValueError(f"gross_above_deadband requires non-null gross_ret (trade {t.trade_id!r})")
        return 1 if t.gross_ret > deadband else 0
    return 1 if t.ret > deadband else 0


def _purged_oof_auc(
    x_rows: list[list[float | None]],
    y: list[int],
    splits: list[tuple[list[int], list[int]]],
    l2_reg: float,
) -> tuple[float | None, list[float | None], list[tuple[list[int], list[int], LogisticModel]]]:
    n = len(y)
    oof: list[float | None] = [None] * n
    fitted_folds: list[tuple[list[int], list[int], LogisticModel]] = []
    for tr_idx, te_idx in splits:
        if len(tr_idx) < 8 or not te_idx:
            continue
        x_tr = [x_rows[i] for i in tr_idx]
        y_tr = [y[i] for i in tr_idx]
        x_te = [x_rows[i] for i in te_idx]
        model = fit_logistic_model(x_tr, y_tr, l2_reg=l2_reg)
        preds = predict_logistic_model(model, x_te)
        fitted_folds.append((tr_idx, te_idx, model))
        for i, p in zip(te_idx, preds):
            oof[i] = p
    valid_y = [y[i] for i in range(n) if oof[i] is not None]
    valid_p = [float(oof[i]) for i in range(n) if oof[i] is not None]
    return roc_auc_exact(valid_y, valid_p), oof, fitted_folds


def compute_purged_mda_cached(
    x_prim: list[list[float | None]],
    y_prim: list[int],
    fnames: list[str],
    fitted_folds: list[tuple[list[int], list[int], LogisticModel]],
    base_auc: float,
    *,
    mda_repeats: int = 3,
    seed: int = 42,
) -> dict[str, float]:
    """Compute Purged OOS Permutation MDA using cached per-fold standardized columns & base logits."""
    rng = random.Random(seed)
    n = len(y_prim)
    fold_caches: list[tuple[list[int], LogisticFoldCache]] = [
        (te_idx, prepare_logistic_cache(model, [x_prim[i] for i in te_idx]))
        for _, te_idx, model in fitted_folds
    ]
    mda_scores: dict[str, float] = {}
    reps = max(1, mda_repeats)
    for j, fname in enumerate(fnames):
        drops: list[float] = []
        for _ in range(reps):
            perm_oof: list[float | None] = [None] * n
            for te_idx, cache in fold_caches:
                perm_order = list(range(len(te_idx)))
                rng.shuffle(perm_order)
                preds = predict_permuted_column(cache, j, perm_order)
                for idx_i, p in zip(te_idx, preds):
                    perm_oof[idx_i] = p
            vy = [y_prim[i] for i in range(n) if perm_oof[i] is not None]
            vp = [float(perm_oof[i]) for i in range(n) if perm_oof[i] is not None]
            p_auc = roc_auc_exact(vy, vp)
            if p_auc is not None:
                drops.append(base_auc - p_auc)
        mda_scores[fname] = round(mean(drops), 5) if drops else 0.0
    return mda_scores


def _single_feature_stats(
    vals: list[float | None],
    y: list[int],
    rets: list[float],
    entry_ns: list[int],
    exit_ns: list[int],
    *,
    direction: int = 1,
    min_n: int = 10,
    min_class: int = 2,
    n_boot: int = 200,
    seed: int = 42,
) -> dict[str, Any]:
    valid_indices = [i for i, v in enumerate(vals) if v is not None and math.isfinite(v)]
    n_valid = len(valid_indices)
    ys = [y[i] for i in valid_indices]
    n_pos = sum(ys)
    n_neg = n_valid - n_pos
    if n_valid < min_n or n_pos < min_class or n_neg < min_class:
        return {
            "auc": None,
            "spread": None,
            "hm_ci": None,
            "block_ci": None,
            "p_one_sided": None,
            "effective_blocks": 0,
            "n_valid": n_valid,
            "n_pos": n_pos,
            "n_neg": n_neg,
        }
    xs = [float(vals[i]) for i in valid_indices]  # type: ignore[arg-type]
    rs = [rets[i] for i in valid_indices]
    e_ns = [entry_ns[i] for i in valid_indices]
    x_ns = [exit_ns[i] for i in valid_indices]
    clusters = build_overlap_clusters(e_ns, x_ns)

    inf = auc_cluster_inference(ys, xs, clusters, direction=direction, n_boot=n_boot, seed=seed)
    auc = roc_auc_exact(ys, xs)
    hm_ci = auc_ci_hanley_mcneil(auc, n_pos, n_neg)

    q20 = quantile(xs, 0.20)
    q80 = quantile(xs, 0.80)
    spread: float | None = None
    if q20 is not None and q80 is not None:
        bot = [r for x, r in zip(xs, rs) if x <= q20]
        top = [r for x, r in zip(xs, rs) if x >= q80]
        if bot and top:
            spread = (mean(top) - mean(bot)) * 100.0

    return {
        "auc": auc,
        "spread": spread,
        "hm_ci": hm_ci,
        "block_ci": inf["block_ci_95"],
        "p_one_sided": inf["p_one_sided"],
        "effective_blocks": inf["effective_blocks"],
        "n_valid": n_valid,
        "n_pos": n_pos,
        "n_neg": n_neg,
    }


def _row_has_usable_feature(row: list[float | None]) -> bool:
    return any(v is not None and math.isfinite(v) for v in row)


def _ci_excludes_half_in_dir(ci: list[float] | tuple[float, float] | None, direction: int) -> bool:
    if ci is None:
        return False
    return (ci[0] > 0.5) if direction >= 0 else (ci[1] < 0.5)


def run_meta_labeling(
    trades: list[TradeRecord],
    features: FeatureTable | None,
    analysis: dict[str, Any],
    thresholds: dict[str, float],
    *,
    block_bootstrap_samples: int = 200,
    return_all_features: bool = False,
) -> dict[str, Any]:
    """M6: Zero-leakage Purged K-Fold meta-labeling lead generator with 3-tier feature evidence & Holm FWER control."""
    if features is None:
        return {"status": "unavailable", "reason": "inputs.features not provided (and derived_features.feed_meta is false)"}

    online_min = analysis.get("meta_online_min_samples", 0)
    if len(trades) < online_min:
        return {"status": "insufficient_sample", "reason": "online_min_samples",
                "required_min_samples": online_min, "total_trades": len(trades)}
    feature_warnings = list(features.audit.get("warnings") or [])

    if features.causality_status == "unverified_causality":
        return {
            "status": "unverified_causality",
            "causality_status": features.causality_status,
            "lookahead_checked": False,
            "feature_audit": features.audit,
            "warnings": feature_warnings,
            "reason": (
                "inputs.features lacks feature_ts_col; add feature_ts_col for fail-closed causality verification "
                "or explicitly set inputs.features.allow_unverified_causality = true for static pre-entry tables."
            ),
        }

    deadband = float(analysis["loss_deadband"])
    be_cap = float(analysis["breakeven_win_cap_pct"])
    label_mode = str(analysis.get("meta_label_mode", "net_above_deadband"))
    cv_folds = int(analysis["cv_folds"])
    embargo_pct = float(analysis["embargo_pct"])
    l2_reg = float(analysis["meta_l2_reg"])
    disc_ratio = float(analysis["discovery_ratio"])
    split_ts = analysis.get("split_ts")
    seed = int(analysis["seed"])
    mda_repeats = int(analysis["mda_repeats"])
    auc_signal_min = float(thresholds["meta_auc_signal_min"])
    min_samples = max(int(analysis.get("meta_min_samples", 30)), cv_folds * 4)
    min_class = int(analysis.get("meta_min_class_count", 8))
    min_slice_n = int(analysis.get("meta_min_slice_samples", 15))
    min_slice_class = max(4, min_class // 2)
    min_eff_blocks = min(10, min_slice_n)

    raw_joined: list[tuple[TradeRecord, list[float | None]]] = []
    for t in trades:
        row = features.lookup(t.domain, t.trade_id)
        if row is not None:
            raw_joined.append((t, row))

    excluded_missing_gross_ret = 0
    if label_mode == "gross_above_deadband":
        if not any(t.gross_ret is not None for t in trades):
            return {
                "status": "unavailable",
                "causality_status": features.causality_status,
                "lookahead_checked": features.lookahead_checked,
                "label_mode": label_mode,
                "excluded_missing_gross_ret": len(raw_joined),
                "warnings": feature_warnings,
                "reason": "meta_label_mode='gross_above_deadband' requires gross_return_col (or gross_amount_col + notional_col)",
            }
        before_n = len(raw_joined)
        raw_joined = [(t, row) for t, row in raw_joined if t.gross_ret is not None]
        excluded_missing_gross_ret = before_n - len(raw_joined)

    joined = [(t, row) for t, row in raw_joined if _row_has_usable_feature(row)]
    all_null_feature_rows = len(raw_joined) - len(joined)

    if len(joined) == 0 and len(raw_joined) > 0:
        out_no_feat: dict[str, Any] = {
            "status": "no_usable_features",
            "causality_status": features.causality_status,
            "lookahead_checked": features.lookahead_checked,
            "label_mode": label_mode,
            "matched_trades": len(raw_joined),
            "usable_trades": 0,
            "all_null_feature_rows": all_null_feature_rows,
            "feature_audit": features.audit,
            "warnings": feature_warnings,
            "reason": f"all {len(raw_joined)} matched feature rows have exclusively null/non-finite values",
        }
        if label_mode == "gross_above_deadband":
            out_no_feat["excluded_missing_gross_ret"] = excluded_missing_gross_ret
        return out_no_feat

    if len(joined) < min_samples:
        out_insuff: dict[str, Any] = {
            "status": "insufficient_sample",
            "causality_status": features.causality_status,
            "lookahead_checked": features.lookahead_checked,
            "label_mode": label_mode,
            "matched_trades": len(joined),
            "usable_trades": len(joined),
            "all_null_feature_rows": all_null_feature_rows,
            "required_min_samples": min_samples,
            "feature_audit": features.audit,
            "warnings": feature_warnings,
            "reason": f"only {len(joined)} usable trades matched features (need >= {min_samples})",
        }
        if label_mode == "gross_above_deadband":
            out_insuff["excluded_missing_gross_ret"] = excluded_missing_gross_ret
        return out_insuff

    dom_counts: dict[str, int] = {}
    for t, _ in joined:
        dom_counts[t.domain] = dom_counts.get(t.domain, 0) + 1
    primary_dom = max(dom_counts.items(), key=lambda kv: (kv[1], kv[0]))[0]
    prim = sorted([p for p in joined if p[0].domain == primary_dom], key=lambda p: (p[0].entry_ns, p[0].exit_ns))

    entry_ns = [p[0].entry_ns for p in prim]
    exit_ns = [p[0].exit_ns for p in prim]
    y_prim = [_label_trade(p[0], label_mode, deadband, be_cap) for p in prim]
    r_prim = [p[0].ret for p in prim]
    x_prim = [p[1] for p in prim]
    n_pos_prim = sum(y_prim)
    n_neg_prim = len(y_prim) - n_pos_prim
    if len(prim) < min_samples or n_pos_prim < min_class or n_neg_prim < min_class:
        out_prim: dict[str, Any] = {
            "status": "insufficient_sample",
            "causality_status": features.causality_status,
            "lookahead_checked": features.lookahead_checked,
            "primary_domain": primary_dom,
            "matched_trades": len(joined),
            "usable_trades": len(joined),
            "all_null_feature_rows": all_null_feature_rows,
            "primary_trades": len(prim),
            "positive_labels": n_pos_prim,
            "negative_labels": n_neg_prim,
            "label_mode": label_mode,
            "feature_audit": features.audit,
            "warnings": feature_warnings,
            "reason": (
                f"primary domain has n={len(prim)}, pos={n_pos_prim}, neg={n_neg_prim} "
                f"(need n>={min_samples}, pos>={min_class}, neg>={min_class})"
            ),
        }
        if label_mode == "gross_above_deadband":
            out_prim["excluded_missing_gross_ret"] = excluded_missing_gross_ret
        return out_prim

    fnames = features.feature_names
    d = len(fnames)
    splits = purged_kfold_splits(entry_ns, exit_ns, n_splits=cv_folds, embargo_pct=embargo_pct)
    cv_auc, oof_preds, fitted_folds = _purged_oof_auc(x_prim, y_prim, splits, l2_reg=l2_reg)
    oof_idxs = [i for i in range(len(y_prim)) if oof_preds[i] is not None]
    oof_y = [y_prim[i] for i in oof_idxs]
    oof_p = [float(oof_preds[i]) for i in oof_idxs]
    oof_pos = sum(oof_y)
    oof_neg = len(oof_y) - oof_pos
    cv_ci = auc_ci_hanley_mcneil(cv_auc, oof_pos, oof_neg)
    oof_clusters = build_overlap_clusters([entry_ns[i] for i in oof_idxs], [exit_ns[i] for i in oof_idxs])
    cv_block_inf = auc_cluster_inference(
        oof_y, oof_p, oof_clusters, direction=1, n_boot=block_bootstrap_samples, seed=seed
    )

    fitted_folds_count = len(fitted_folds)
    skipped_folds_count = len(splits) - fitted_folds_count
    constant_folds_count = sum(1 for _, _, m in fitted_folds if m.constant_prob is not None)
    conv_folds = sum(1 for _, _, m in fitted_folds if m.converged)
    max_iters = max((m.iterations for _, _, m in fitted_folds), default=0)
    logistic_convergence = {
        "converged": (fitted_folds_count > 0 and conv_folds == fitted_folds_count),
        "folds_converged": conv_folds,
        "folds_total": fitted_folds_count,
        "iterations": max_iters,
        "active_features": [m.active_features for _, _, m in fitted_folds],
    }

    group_cv_auc: dict[str, float | None] = {}
    name_to_idx = {name: i for i, name in enumerate(fnames)}
    for gname, gcols in features.feature_groups.items():
        idxs = [name_to_idx[c] for c in gcols if c in name_to_idx]
        if idxs:
            xg = [[row[j] for j in idxs] for row in x_prim]
            g_auc, _, _ = _purged_oof_auc(xg, y_prim, splits, l2_reg=l2_reg)
            group_cv_auc[gname] = round(g_auc, 4) if g_auc is not None else None

    # Walk-Forward chronological split with strict purge + embargo after max(train_exit_ns)
    if split_ts is not None:
        split_ts_ns = sec_to_ns(float(split_ts))
        wf_tr_idx = [i for i in range(len(prim)) if exit_ns[i] < split_ts_ns]
        wf_te_raw = [i for i in range(len(prim)) if entry_ns[i] >= split_ts_ns]
    elif len(prim) >= 20:
        cut = max(10, min(len(prim) - 10, int(len(prim) * disc_ratio)))
        cut_ts_ns = entry_ns[cut]
        wf_tr_idx = [i for i in range(cut) if exit_ns[i] < cut_ts_ns]
        wf_te_raw = list(range(cut, len(prim)))
    else:
        wf_tr_idx = []
        wf_te_raw = []

    wf_embargo_count = max(0, int(math.ceil(len(prim) * embargo_pct))) if wf_tr_idx else 0
    if wf_tr_idx and wf_embargo_count > 0:
        max_tr_exit = max(exit_ns[i] for i in wf_tr_idx)
        post_tr = [i for i in wf_te_raw if entry_ns[i] > max_tr_exit]
        wf_te_idx = post_tr[wf_embargo_count:]
    else:
        wf_te_idx = wf_te_raw

    wf_out: dict[str, Any] = {
        "available": False,
        "reason": f"insufficient walk-forward split (n={len(prim)}, train={len(wf_tr_idx)}, test={len(wf_te_idx)}, need >= 10 each)",
    }
    if len(wf_tr_idx) >= 10 and len(wf_te_idx) >= 10:
        wf_x_tr = [x_prim[i] for i in wf_tr_idx]
        wf_y_tr = [y_prim[i] for i in wf_tr_idx]
        wf_y = [y_prim[i] for i in wf_te_idx]
        wf_tr_pos = sum(wf_y_tr)
        wf_pos = sum(wf_y)
        wf_neg = len(wf_y) - wf_pos
        if wf_tr_pos < 2 or (len(wf_y_tr) - wf_tr_pos) < 2 or wf_pos < 2 or wf_neg < 2:
            wf_out = {
                "available": False,
                "train_n": len(wf_tr_idx),
                "test_n": len(wf_te_idx),
                "reason": "walk-forward train or test partition lacks >= 2 observations per class",
            }
        else:
            wf_model = fit_logistic_model(wf_x_tr, wf_y_tr, l2_reg=l2_reg)
            wf_preds = predict_logistic_model(wf_model, [x_prim[i] for i in wf_te_idx])
            wf_r = [r_prim[i] for i in wf_te_idx]
            wf_auc = roc_auc_exact(wf_y, wf_preds)
            wf_ci = auc_ci_hanley_mcneil(wf_auc, wf_pos, wf_neg)
            wf_te_clusters = build_overlap_clusters(
                [entry_ns[i] for i in wf_te_idx], [exit_ns[i] for i in wf_te_idx]
            )
            wf_block_inf = auc_cluster_inference(
                wf_y, wf_preds, wf_te_clusters, direction=1, n_boot=block_bootstrap_samples, seed=seed + 11
            )

            # Strict causal q20 threshold: frozen on training OOF prediction distribution (ZERO test-set lookahead!)
            tr_n_splits = min(cv_folds, max(2, len(wf_tr_idx) // 5))
            tr_splits = purged_kfold_splits(
                [entry_ns[i] for i in wf_tr_idx],
                [exit_ns[i] for i in wf_tr_idx],
                n_splits=tr_n_splits,
                embargo_pct=embargo_pct,
            )
            _, tr_oof_raw, _ = _purged_oof_auc(wf_x_tr, wf_y_tr, tr_splits, l2_reg=l2_reg)
            tr_oof_valid = [float(p) for p in tr_oof_raw if p is not None]
            if len(tr_oof_valid) >= 5:
                q20 = quantile(tr_oof_valid, 0.20)
                q20_source = "train_purged_oof"
            else:
                tr_insample = predict_logistic_model(wf_model, wf_x_tr)
                q20 = quantile(tr_insample, 0.20)
                q20_source = "train_insample_fallback"

            bot_idx = [k for k, p in enumerate(wf_preds) if q20 is not None and p <= q20]
            top_idx = [k for k, p in enumerate(wf_preds) if q20 is not None and p > q20]
            bot_wr = (sum(wf_y[k] for k in bot_idx) / len(bot_idx)) if bot_idx else None
            top_wr = (sum(wf_y[k] for k in top_idx) / len(top_idx)) if top_idx else None
            bot_sum = sum(wf_r[k] for k in bot_idx) * 100.0
            top_sum = sum(wf_r[k] for k in top_idx) * 100.0

            if wf_auc is None or wf_auc < 0.52:
                action_diag = "weak_or_unconfirmed_oos"
            elif wf_auc >= auc_signal_min and bot_sum > 0.0:
                action_diag = "external_backtest_sizing_hypothesis"
            elif wf_auc >= auc_signal_min and bot_sum <= 0.0:
                action_diag = "external_backtest_filter_hypothesis"
            else:
                action_diag = "weak_signal_caution"

            wf_out = {
                "available": True,
                "train_n": len(wf_tr_idx),
                "test_n": len(wf_te_idx),
                "embargo_dropped": wf_embargo_count,
                "test_pos": wf_pos,
                "test_neg": wf_neg,
                "effective_blocks": wf_block_inf["effective_blocks"],
                "oos_auc": round(wf_auc, 4) if wf_auc is not None else None,
                "oos_auc_ci_95": list(wf_ci) if wf_ci is not None else None,
                "oos_auc_block_ci_95": wf_block_inf["block_ci_95"],
                "q20_threshold": round(q20, 6) if q20 is not None else None,
                "q20_threshold_source": q20_source,
                "bottom_20pct_n": len(bot_idx),
                "bottom_20pct_win_rate": round(bot_wr, 4) if bot_wr is not None else None,
                "top_80pct_win_rate": round(top_wr, 4) if top_wr is not None else None,
                "bottom_20pct_sum_ret_pct": round(bot_sum, 2),
                "top_80pct_sum_ret_pct": round(top_sum, 2),
                "action_diagnosis": action_diag,
            }

    # Purged OOS Permutation MDA via cached standardized matrices & base logits
    mda_scores: dict[str, float] = {}
    if cv_auc is not None and fitted_folds:
        mda_scores = compute_purged_mda_cached(
            x_prim,
            y_prim,
            fnames,
            fitted_folds,
            cv_auc,
            mda_repeats=mda_repeats,
            seed=seed,
        )

    # Discovery vs Validation slices
    slices: dict[str, list[tuple[TradeRecord, list[float | None]]]] = {}
    if len(dom_counts) >= 2:
        discovery_slice_name = primary_dom
        validation_slice_names = [dom for dom in sorted(dom_counts.keys()) if dom != primary_dom]
        for dom in [primary_dom] + validation_slice_names:
            slices[dom] = [p for p in joined if p[0].domain == dom]
    elif len(wf_tr_idx) >= min_slice_n and len(wf_te_idx) >= min_slice_n:
        discovery_slice_name = "discovery"
        validation_slice_names = ["holdout"]
        slices["discovery"] = [prim[i] for i in wf_tr_idx]
        slices["holdout"] = [prim[i] for i in wf_te_idx]
    else:
        discovery_slice_name = primary_dom
        validation_slice_names = []
        slices[primary_dom] = prim

    valid_slice_names = [
        sname
        for sname, spairs in slices.items()
        if len(spairs) >= min_slice_n
        and sum(_label_trade(p[0], label_mode, deadband, be_cap) for p in spairs) >= min_slice_class
        and sum(1 - _label_trade(p[0], label_mode, deadband, be_cap) for p in spairs) >= min_slice_class
    ]

    # Pre-extract per-slice labels/returns/timestamps once
    slice_meta: dict[str, tuple[list[int], list[float], list[int], list[int]]] = {}
    for sname, spairs in slices.items():
        slice_meta[sname] = (
            [_label_trade(p[0], label_mode, deadband, be_cap) for p in spairs],
            [p[0].ret for p in spairs],
            [p[0].entry_ns for p in spairs],
            [p[0].exit_ns for p in spairs],
        )

    causality_verified = features.causality_status in ("verified_timestamp", "verified_derived_anchor_bars")
    sfi_rows: list[dict[str, Any]] = []
    raw_val_pvals: list[float | None] = []

    for j, fname in enumerate(fnames):
        prim_vals = [row[j] for row in x_prim]
        prim_st = _single_feature_stats(
            prim_vals,
            y_prim,
            r_prim,
            entry_ns,
            exit_ns,
            direction=1,
            min_n=10,
            min_class=2,
            n_boot=block_bootstrap_samples,
            seed=seed + 100 + j,
        )
        prim_auc = prim_st["auc"]

        # Step 1: Discovery slice -> freeze direction strictly on discovery
        disc_pairs = slices[discovery_slice_name]
        disc_y, disc_r, disc_e, disc_x = slice_meta[discovery_slice_name]
        disc_vals = [p[1][j] for p in disc_pairs]
        disc_st = _single_feature_stats(
            disc_vals,
            disc_y,
            disc_r,
            disc_e,
            disc_x,
            direction=1,
            min_n=10,
            min_class=2,
            n_boot=block_bootstrap_samples,
            seed=seed + 200 + j,
        )
        disc_auc = disc_st["auc"]
        frozen_dir = 1 if (disc_auc is not None and disc_auc >= 0.5) else -1

        slice_details: dict[str, dict[str, Any]] = {}
        signs: list[int] = []
        ci_clear_count = 0
        feat_valid_slices = 0
        val_p_list: list[float] = []
        all_val_block_ci_clear = bool(validation_slice_names)
        all_val_blocks_sufficient = bool(validation_slice_names)

        for sname, spairs in slices.items():
            s_y, s_r, s_e, s_x = slice_meta[sname]
            s_vals = [p[1][j] for p in spairs]
            if sname == discovery_slice_name:
                st = disc_st
            else:
                st = _single_feature_stats(
                    s_vals,
                    s_y,
                    s_r,
                    s_e,
                    s_x,
                    direction=frozen_dir,
                    min_n=10,
                    min_class=2,
                    n_boot=block_bootstrap_samples,
                    seed=seed + 300 + j,
                )
            s_auc = st["auc"]
            hm_ci = st["hm_ci"]
            blk_ci = st["block_ci"]
            eff_blk = int(st["effective_blocks"])
            hm_excl = bool(hm_ci is not None and (hm_ci[0] > 0.5 or hm_ci[1] < 0.5))
            blk_excl_dir = _ci_excludes_half_in_dir(blk_ci, frozen_dir)
            meets_slice_gate = bool(
                sname in valid_slice_names
                and st["n_valid"] >= min_slice_n
                and st["n_pos"] >= min_slice_class
                and st["n_neg"] >= min_slice_class
                and s_auc is not None
            )
            slice_details[sname] = {
                "role": "discovery" if sname == discovery_slice_name else "validation",
                "n": len(spairs),
                "non_null_n": st["n_valid"],
                "effective_blocks": eff_blk,
                "pos": st["n_pos"],
                "neg": st["n_neg"],
                "auc": round(s_auc, 4) if s_auc is not None else None,
                "ci_95": list(hm_ci) if hm_ci is not None else None,
                "block_ci_95": blk_ci,
                "p_one_sided": st["p_one_sided"] if sname != discovery_slice_name else None,
                "ci_excludes_half": hm_excl,
                "block_ci_excludes_half": blk_excl_dir,
                "meets_feature_slice_gate": meets_slice_gate,
            }
            if meets_slice_gate:
                feat_valid_slices += 1
                assert s_auc is not None
                if abs(s_auc - 0.5) >= 0.015:
                    signs.append(1 if s_auc > 0.5 else -1)
                    if hm_excl and blk_excl_dir:
                        ci_clear_count += 1
            if sname != discovery_slice_name:
                if not meets_slice_gate or eff_blk < min_eff_blocks or st["p_one_sided"] is None:
                    all_val_blocks_sufficient = False
                    all_val_block_ci_clear = False
                else:
                    val_p_list.append(float(st["p_one_sided"]))
                    if not blk_excl_dir:
                        all_val_block_ci_clear = False

        disc_blocks_ok = (
            slice_details[discovery_slice_name]["meets_feature_slice_gate"]
            and slice_details[discovery_slice_name]["effective_blocks"] >= min_eff_blocks
            and _ci_excludes_half_in_dir(disc_st["block_ci"], frozen_dir)
        )
        val_p_raw: float | None = max(val_p_list) if (all_val_blocks_sufficient and val_p_list) else None
        raw_val_pvals.append(val_p_raw)

        direction_consistent = bool(
            len(valid_slice_names) >= 2
            and feat_valid_slices == len(valid_slice_names)
            and len(signs) == len(valid_slice_names)
            and len(set(signs)) == 1
        )
        mda_val = mda_scores.get(fname, 0.0)
        mda_non_neg = mda_val >= 0.0

        sfi_rows.append(
            {
                "feature": fname,
                "primary_non_null_n": prim_st["n_valid"],
                "primary_effective_blocks": prim_st["effective_blocks"],
                "primary_auc": round(prim_auc, 4) if prim_auc is not None else None,
                "primary_auc_ci_95": list(prim_st["hm_ci"]) if prim_st["hm_ci"] is not None else None,
                "primary_auc_block_ci_95": prim_st["block_ci"],
                "abs_edge": round(abs(prim_auc - 0.5), 4) if prim_auc is not None else 0.0,
                "top_minus_bottom_20pct_ret_pct": round(prim_st["spread"], 3) if prim_st["spread"] is not None else None,
                "frozen_direction": frozen_dir if disc_auc is not None else None,
                "mda_auc_drop": mda_val,
                "mda_non_negative": mda_non_neg,
                "p_raw": round(val_p_raw, 6) if val_p_raw is not None else None,
                "p_holm": None,
                "slice_details": slice_details,
                "valid_slices_checked": len(valid_slice_names),
                "feature_valid_slices": feat_valid_slices,
                "ci_clear_slices": ci_clear_count,
                "direction_consistent": direction_consistent,
                "_disc_blocks_ok": disc_blocks_ok,
                "_val_block_ci_clear": all_val_block_ci_clear,
                "_val_blocks_ok": all_val_blocks_sufficient,
                "evidence_tier": "none",
                "validated": False,
            }
        )

    # Apply Holm-Bonferroni FWER correction across all candidate features
    holm_pvals = holm_bonferroni(raw_val_pvals)
    for row, p_h in zip(sfi_rows, holm_pvals):
        row["p_holm"] = p_h
        disc_ok = bool(row.pop("_disc_blocks_ok"))
        val_ci_ok = bool(row.pop("_val_block_ci_clear"))
        val_blk_ok = bool(row.pop("_val_blocks_ok"))

        stat_confirmed = bool(
            row["direction_consistent"]
            and disc_ok
            and val_blk_ok
            and val_ci_ok
            and p_h is not None
            and p_h < 0.05
        )
        if stat_confirmed and causality_verified:
            row["evidence_tier"] = "confirmatory"
            row["validated"] = True
        elif stat_confirmed and not causality_verified:
            row["evidence_tier"] = "exploratory"
            row["validated"] = True
        elif (row["p_raw"] is not None and row["p_raw"] < 0.05) or (
            row["direction_consistent"] and row["abs_edge"] >= 0.03
        ):
            row["evidence_tier"] = "exploratory"
            row["validated"] = False
        elif row["primary_auc"] is not None:
            row["evidence_tier"] = "descriptive"
            row["validated"] = False
        else:
            row["evidence_tier"] = "none"
            row["validated"] = False

    tier_order = {"confirmatory": 3, "exploratory": 2, "descriptive": 1, "none": 0}
    sfi_rows.sort(
        key=lambda r: (
            tier_order[r["evidence_tier"]],
            r["validated"],
            r["ci_clear_slices"],
            r["direction_consistent"],
            r["abs_edge"],
            r["mda_auc_drop"],
        ),
        reverse=True,
    )
    validated_feats = [r["feature"] for r in sfi_rows if r["validated"]]
    confirmatory_feats = [r["feature"] for r in sfi_rows if r["evidence_tier"] == "confirmatory"]
    exploratory_feats = [r["feature"] for r in sfi_rows if r["evidence_tier"] == "exploratory"]

    reason: str | None = None
    if fitted_folds_count > 0 and constant_folds_count == fitted_folds_count:
        status = "no_usable_features"
        reason = "all fitted CV folds degenerated to constant models (no usable non-constant features)"
    elif (
        cv_auc is None
        or fitted_folds_count == 0
        or len(oof_y) < min_samples
        or oof_pos < min_class
        or oof_neg < min_class
    ):
        status = "insufficient_oof"
        reason = (
            f"purged CV produced insufficient OOF predictions "
            f"(fitted_folds={fitted_folds_count}/{len(splits)}, oof_n={len(oof_y)}, pos={oof_pos}, neg={oof_neg})"
        )
    elif len(valid_slice_names) < 2:
        status = "insufficient_replication"
        reason = (
            f"only {len(valid_slice_names)} valid replication slice(s) met min_slice_samples={min_slice_n} "
            f"(need >= 2 slices to evaluate cross-slice replication)"
        )
    elif cv_auc >= auc_signal_min and validated_feats:
        status = "diagnostic_signal"
    else:
        status = "no_monotonic_edge"

    out_meta: dict[str, Any] = {
        "status": status,
        "role": "diagnostic_lead_generator_not_strategy_verdict",
        "causality_status": features.causality_status,
        "lookahead_checked": features.lookahead_checked,
        "label_mode": label_mode,
        "primary_domain": primary_dom,
        "matched_trades": len(raw_joined),
        "usable_trades": len(joined),
        "all_null_feature_rows": all_null_feature_rows,
        "primary_trades": len(prim),
        "positive_labels": n_pos_prim,
        "negative_labels": n_neg_prim,
        "feature_count": d,
        "feature_audit": features.audit,
        "purged_cv_folds_requested": cv_folds,
        "purged_cv_folds_fitted": fitted_folds_count,
        "purged_cv_folds_skipped": skipped_folds_count,
        "purged_cv_folds_constant": constant_folds_count,
        "purged_cv_oof_n": len(oof_y),
        "purged_cv_effective_blocks": cv_block_inf["effective_blocks"],
        "embargo_pct": embargo_pct,
        "purged_cv_oof_auc": round(cv_auc, 4) if cv_auc is not None else None,
        "purged_cv_oof_auc_ci_95": list(cv_ci) if cv_ci is not None else None,
        "purged_cv_oof_auc_block_ci_95": cv_block_inf["block_ci_95"],
        "logistic_convergence": logistic_convergence,
        "group_purged_cv_auc": group_cv_auc,
        "walk_forward": wf_out,
        "discovery_slice": discovery_slice_name,
        "validation_slices": validation_slice_names,
        "replication_slices": list(slices.keys()),
        "valid_replication_slices": valid_slice_names,
        "confirmatory_features": confirmatory_feats,
        "exploratory_features": exploratory_feats,
        "validated_features": validated_feats,
        "replicated_features": validated_feats,
        "feature_ranking": sfi_rows[:25],
    }
    if return_all_features:
        out_meta["single_feature_importance"] = sfi_rows
    if feature_warnings:
        out_meta["warnings"] = feature_warnings
    if reason is not None:
        out_meta["reason"] = reason
    if label_mode == "gross_above_deadband":
        out_meta["excluded_missing_gross_ret"] = excluded_missing_gross_ret
    return out_meta
