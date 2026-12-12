"""M6: Lopez de Prado (2018) Purged & Embargoed K-Fold Meta-Labeling (strict sample, CI & replication guards)."""

from __future__ import annotations

import math
import random
from typing import Any

from .io_loaders import FeatureTable, TradeRecord
from .stats_core import (
    auc_ci_hanley_mcneil,
    fit_logistic_model,
    mean,
    predict_logistic_model,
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
) -> tuple[float | None, list[float | None], list[tuple[list[int], list[int], Any]]]:
    n = len(y)
    oof: list[float | None] = [None] * n
    fitted_folds: list[tuple[list[int], list[int], Any]] = []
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


def _single_feature_stats(
    vals: list[float | None],
    y: list[int],
    rets: list[float],
    min_n: int = 10,
    min_class: int = 2,
) -> tuple[float | None, float | None, tuple[float, float] | None, int, int, int]:
    pairs = [(float(v), yi, ri) for v, yi, ri in zip(vals, y, rets) if v is not None and math.isfinite(v)]
    n_valid = len(pairs)
    n_pos = sum(1 for _, yi, _ in pairs if yi == 1)
    n_neg = n_valid - n_pos
    if n_valid < min_n or n_pos < min_class or n_neg < min_class:
        return None, None, None, n_valid, n_pos, n_neg
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    auc = roc_auc_exact(ys, xs)
    ci = auc_ci_hanley_mcneil(auc, n_pos, n_neg)
    q20 = quantile(xs, 0.20)
    q80 = quantile(xs, 0.80)
    if q20 is None or q80 is None:
        return auc, None, ci, n_valid, n_pos, n_neg
    bot = [p[2] for p in pairs if p[0] <= q20]
    top = [p[2] for p in pairs if p[0] >= q80]
    spread = (mean(top) - mean(bot)) * 100.0 if (bot and top) else None
    return auc, spread, ci, n_valid, n_pos, n_neg


def _row_has_usable_feature(row: list[float | None]) -> bool:
    return any(v is not None and math.isfinite(v) for v in row)


def run_meta_labeling(
    trades: list[TradeRecord],
    features: FeatureTable | None,
    analysis: dict[str, Any],
    thresholds: dict[str, float],
) -> dict[str, Any]:
    """M6: Zero-leakage Purged K-Fold meta-labeling lead generator with strict causality, sample, and CI guards."""
    if features is None:
        return {"status": "unavailable", "reason": "inputs.features not provided (and derived_features.feed_meta is false)"}

    if features.causality_status == "unverified_causality":
        return {
            "status": "unverified_causality",
            "causality_status": features.causality_status,
            "lookahead_checked": False,
            "feature_audit": features.audit,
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
                "reason": "meta_label_mode='gross_above_deadband' requires gross_return_col (or gross_amount_col + notional_col)",
            }
        before_n = len(raw_joined)
        raw_joined = [(t, row) for t, row in raw_joined if t.gross_ret is not None]
        excluded_missing_gross_ret = before_n - len(raw_joined)

    # P0-17 Layer 1: Rows with all-None features MUST NOT count as usable matched rows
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
    oof_y = [y_prim[i] for i in range(len(y_prim)) if oof_preds[i] is not None]
    oof_pos = sum(oof_y)
    oof_neg = len(oof_y) - oof_pos
    cv_ci = auc_ci_hanley_mcneil(cv_auc, oof_pos, oof_neg)

    fitted_folds_count = len(fitted_folds)
    skipped_folds_count = len(splits) - fitted_folds_count
    constant_folds_count = sum(1 for _, _, m in fitted_folds if m.constant_prob is not None)

    group_cv_auc: dict[str, float | None] = {}
    name_to_idx = {name: i for i, name in enumerate(fnames)}
    for gname, gcols in features.feature_groups.items():
        idxs = [name_to_idx[c] for c in gcols if c in name_to_idx]
        if idxs:
            xg = [[row[j] for j in idxs] for row in x_prim]
            g_auc, _, _ = _purged_oof_auc(xg, y_prim, splits, l2_reg=l2_reg)
            group_cv_auc[gname] = round(g_auc, 4) if g_auc is not None else None

    # P0-18: Guard WF split against len(prim) < 20 (prevents IndexError when n=10..19)
    if split_ts is not None:
        split_ts_ns = sec_to_ns(float(split_ts))
        wf_tr_idx = [i for i in range(len(prim)) if exit_ns[i] < split_ts_ns]
        wf_te_idx = [i for i in range(len(prim)) if entry_ns[i] >= split_ts_ns]
    elif len(prim) >= 20:
        cut = max(10, min(len(prim) - 10, int(len(prim) * disc_ratio)))
        cut_ts_ns = entry_ns[cut]
        wf_tr_idx = [i for i in range(cut) if exit_ns[i] < cut_ts_ns]
        wf_te_idx = list(range(cut, len(prim)))
    else:
        wf_tr_idx = []
        wf_te_idx = []

    wf_out: dict[str, Any] = {
        "available": False,
        "reason": f"insufficient walk-forward split (n={len(prim)}, train={len(wf_tr_idx)}, test={len(wf_te_idx)}, need >= 10 each)",
    }
    if len(wf_tr_idx) >= 10 and len(wf_te_idx) >= 10:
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
            wf_model = fit_logistic_model([x_prim[i] for i in wf_tr_idx], wf_y_tr, l2_reg=l2_reg)
            wf_preds = predict_logistic_model(wf_model, [x_prim[i] for i in wf_te_idx])
            wf_r = [r_prim[i] for i in wf_te_idx]
            wf_auc = roc_auc_exact(wf_y, wf_preds)
            wf_ci = auc_ci_hanley_mcneil(wf_auc, wf_pos, wf_neg)
            q20 = quantile(wf_preds, 0.20)
            bot_idx = [k for k, p in enumerate(wf_preds) if q20 is not None and p <= q20]
            top_idx = [k for k, p in enumerate(wf_preds) if q20 is not None and p > q20]
            bot_wr = (sum(wf_y[k] for k in bot_idx) / len(bot_idx)) if bot_idx else None
            top_wr = (sum(wf_y[k] for k in top_idx) / len(top_idx)) if top_idx else None
            bot_sum = sum(wf_r[k] for k in bot_idx) * 100.0
            top_sum = sum(wf_r[k] for k in top_idx) * 100.0

            # Remove misleading `near_noise_ceiling` verdict
            if wf_auc is None or wf_auc < 0.52:
                action_diag = "weak_or_unconfirmed_oos"
            elif wf_auc >= auc_signal_min and bot_sum > 0.0:
                action_diag = "prefer_confidence_sizing_over_binary_block"
            elif wf_auc >= auc_signal_min and bot_sum <= 0.0:
                action_diag = "filter_or_downsize_candidate"
            else:
                action_diag = "weak_signal_caution"

            wf_out = {
                "available": True,
                "train_n": len(wf_tr_idx),
                "test_n": len(wf_te_idx),
                "test_pos": wf_pos,
                "test_neg": wf_neg,
                "oos_auc": round(wf_auc, 4) if wf_auc is not None else None,
                "oos_auc_ci_95": list(wf_ci) if wf_ci is not None else None,
                "bottom_20pct_n": len(bot_idx),
                "bottom_20pct_win_rate": round(bot_wr, 4) if bot_wr is not None else None,
                "top_80pct_win_rate": round(top_wr, 4) if top_wr is not None else None,
                "bottom_20pct_sum_ret_pct": round(bot_sum, 2),
                "top_80pct_sum_ret_pct": round(top_sum, 2),
                "action_diagnosis": action_diag,
            }

    # Purged OOS Permutation MDA reusing once-fitted fold models
    rng = random.Random(seed)
    mda_scores: dict[str, float] = {}
    if cv_auc is not None and fitted_folds:
        fold_te_rows = [(te_idx, model, [x_prim[i] for i in te_idx]) for _, te_idx, model in fitted_folds]
        for j, fname in enumerate(fnames):
            drops: list[float] = []
            for _ in range(max(1, mda_repeats)):
                perm_oof: list[float | None] = [None] * len(y_prim)
                for te_idx, model, te_rows in fold_te_rows:
                    col_vals = [row[j] for row in te_rows]
                    rng.shuffle(col_vals)
                    x_te_perm = [row[:j] + [col_vals[k]] + row[j + 1 :] for k, row in enumerate(te_rows)]
                    preds = predict_logistic_model(model, x_te_perm)
                    for idx_i, p in zip(te_idx, preds):
                        perm_oof[idx_i] = p
                vy = [y_prim[i] for i in range(len(y_prim)) if perm_oof[i] is not None]
                vp = [float(perm_oof[i]) for i in range(len(y_prim)) if perm_oof[i] is not None]
                p_auc = roc_auc_exact(vy, vp)
                if p_auc is not None:
                    drops.append(cv_auc - p_auc)
            mda_scores[fname] = round(mean(drops), 5) if drops else 0.0

    # Multi-domain or Discovery/Holdout slices with strict per-feature non-null & CI validation
    slices: dict[str, list[tuple[TradeRecord, list[float | None]]]] = {}
    if len(dom_counts) >= 2:
        for dom in sorted(dom_counts.keys()):
            slices[dom] = [p for p in joined if p[0].domain == dom]
    elif len(wf_tr_idx) >= min_slice_n and len(wf_te_idx) >= min_slice_n:
        slices["discovery"] = [prim[i] for i in wf_tr_idx]
        slices["holdout"] = [prim[i] for i in wf_te_idx]
    else:
        slices[primary_dom] = prim

    valid_slice_names = [
        sname
        for sname, spairs in slices.items()
        if len(spairs) >= min_slice_n
        and sum(_label_trade(p[0], label_mode, deadband, be_cap) for p in spairs) >= min_slice_class
        and sum(1 - _label_trade(p[0], label_mode, deadband, be_cap) for p in spairs) >= min_slice_class
    ]

    sfi_rows: list[dict[str, Any]] = []
    for j, fname in enumerate(fnames):
        prim_vals = [row[j] for row in x_prim]
        prim_auc, prim_spread, prim_ci, prim_valid_n, _, _ = _single_feature_stats(
            prim_vals, y_prim, r_prim, min_n=10, min_class=2
        )
        slice_aucs: dict[str, float | None] = {}
        slice_details: dict[str, dict[str, Any]] = {}
        signs: list[int] = []
        ci_clear_count = 0
        feat_valid_slices = 0

        for sname, spairs in slices.items():
            s_vals = [p[1][j] for p in spairs]
            s_y = [_label_trade(p[0], label_mode, deadband, be_cap) for p in spairs]
            s_r = [p[0].ret for p in spairs]
            s_auc, _, s_ci, s_valid_n, s_pos, s_neg = _single_feature_stats(
                s_vals, s_y, s_r, min_n=10, min_class=2
            )
            slice_aucs[sname] = round(s_auc, 4) if s_auc is not None else None
            ci_excl = bool(s_ci is not None and (s_ci[0] > 0.5 or s_ci[1] < 0.5))
            meets_slice_gate = bool(
                sname in valid_slice_names
                and s_valid_n >= min_slice_n
                and s_pos >= min_slice_class
                and s_neg >= min_slice_class
                and s_auc is not None
            )
            slice_details[sname] = {
                "n": len(spairs),
                "non_null_n": s_valid_n,
                "pos": s_pos,
                "neg": s_neg,
                "auc": slice_aucs[sname],
                "ci_95": list(s_ci) if s_ci is not None else None,
                "ci_excludes_half": ci_excl,
                "meets_feature_slice_gate": meets_slice_gate,
            }
            if meets_slice_gate:
                feat_valid_slices += 1
                assert s_auc is not None
                if abs(s_auc - 0.5) >= 0.015:
                    signs.append(1 if s_auc > 0.5 else -1)
                    if ci_excl:
                        ci_clear_count += 1

        # P0-17 / Demo noise_feature fix:
        # `direction_consistent` is purely descriptive; `validated` requires ALL valid slices to pass
        # per-feature sample gates, agree in direction, exclude 0.5 in 95% CI, and have non-negative MDA.
        direction_consistent = bool(
            len(valid_slice_names) >= 2
            and feat_valid_slices == len(valid_slice_names)
            and len(signs) == len(valid_slice_names)
            and len(set(signs)) == 1
        )
        mda_val = mda_scores.get(fname, 0.0)
        mda_non_neg = mda_val >= 0.0
        validated = bool(
            direction_consistent
            and ci_clear_count == len(valid_slice_names)
            and mda_non_neg
        )

        sfi_rows.append(
            {
                "feature": fname,
                "primary_non_null_n": prim_valid_n,
                "primary_auc": round(prim_auc, 4) if prim_auc is not None else None,
                "primary_auc_ci_95": list(prim_ci) if prim_ci is not None else None,
                "abs_edge": round(abs(prim_auc - 0.5), 4) if prim_auc is not None else 0.0,
                "top_minus_bottom_20pct_ret_pct": round(prim_spread, 3) if prim_spread is not None else None,
                "mda_auc_drop": mda_val,
                "mda_non_negative": mda_non_neg,
                "slice_aucs": slice_aucs,
                "slice_details": slice_details,
                "valid_slices_checked": len(valid_slice_names),
                "feature_valid_slices": feat_valid_slices,
                "ci_clear_slices": ci_clear_count,
                "direction_consistent": direction_consistent,
                "validated": validated,
            }
        )

    sfi_rows.sort(
        key=lambda r: (r["validated"], r["ci_clear_slices"], r["direction_consistent"], r["abs_edge"], r["mda_auc_drop"]),
        reverse=True,
    )
    validated_feats = [r["feature"] for r in sfi_rows if r["validated"]]

    # P0-17: Separate no_usable_features, insufficient_oof, insufficient_replication, diagnostic_signal, near_noise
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
        status = "near_noise"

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
        "purged_cv_folds": cv_folds,
        "purged_cv_folds_requested": cv_folds,
        "purged_cv_folds_fitted": fitted_folds_count,
        "purged_cv_folds_skipped": skipped_folds_count,
        "purged_cv_folds_constant": constant_folds_count,
        "purged_cv_oof_n": len(oof_y),
        "embargo_pct": embargo_pct,
        "purged_cv_oof_auc": round(cv_auc, 4) if cv_auc is not None else None,
        "purged_cv_oof_auc_ci_95": list(cv_ci) if cv_ci is not None else None,
        "group_purged_cv_auc": group_cv_auc,
        "walk_forward": wf_out,
        "replication_slices": list(slices.keys()),
        "valid_replication_slices": valid_slice_names,
        "validated_features": validated_feats,
        "replicated_features": validated_feats,
        "feature_ranking": sfi_rows[:25],
    }
    if reason is not None:
        out_meta["reason"] = reason
    if label_mode == "gross_above_deadband":
        out_meta["excluded_missing_gross_ret"] = excluded_missing_gross_ret
    return out_meta
