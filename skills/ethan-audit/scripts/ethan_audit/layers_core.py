"""Layers 1-3 evaluators: compounding edge, temporal consistency, and jackknife."""

from __future__ import annotations

import math
from typing import Any, Sequence

from . import io_loaders as loaders
from .resampling import ex_top_k_jackknife, lopo_jackknife
from .stats_math import paired_t_test, sample_moments, wilcoxon_signed_rank


def max_drawdown_from_logs(log_returns: Sequence[float]) -> float:
    cum = 0.0
    peak = 0.0
    mdd = 0.0
    for r in log_returns:
        cum += r
        if cum > peak:
            peak = cum
        dd = 1.0 - math.exp(cum - peak)
        if dd > mdd:
            mdd = dd
    return mdd


def _profit_factor(returns: Sequence[float]) -> tuple[float | None, str | None]:
    pos = math.fsum(r for r in returns if r > 0.0)
    neg = math.fsum(-r for r in returns if r < 0.0)
    if neg <= 1e-12:
        return (None, "PROFIT_FACTOR_UNDEFINED_NO_LOSSES")
    return (pos / neg, None)


def partition_subperiods(
    periods: loaders.PeriodReturnMatrix,
    s_blocks: int,
) -> list[tuple[str, list[int]]]:
    n = len(periods.periods)
    if periods.block_labels is not None:
        order: list[str] = []
        buckets: dict[str, list[int]] = {}
        for idx, lbl in enumerate(periods.block_labels):
            if lbl not in buckets:
                order.append(lbl)
                buckets[lbl] = []
            buckets[lbl].append(idx)
        return [(lbl, buckets[lbl]) for lbl in order]
    count = min(max(2, s_blocks), max(1, n // 2))
    base_size, rem = divmod(n, count)
    out: list[tuple[str, list[int]]] = []
    pos = 0
    for i in range(count):
        sz = base_size + (1 if i < rem else 0)
        if sz > 0:
            label = f"B{i + 1:02d}({periods.periods[pos]}..{periods.periods[pos + sz - 1]})"
            out.append((label, list(range(pos, pos + sz))))
        pos += sz
    return out


def eval_layer1(
    trades: loaders.TradeCycleTable | None,
    periods: loaders.PeriodReturnMatrix | None,
    candidate: str,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Layer 1: Compounding vs additive edge + noise-deadband paired tests."""
    deadband = float(config["analysis"]["noise_deadband"])
    base_ruined = False
    cand_ruined = False
    if trades is not None:
        source = "trade_cycles"
        union_total = trades.inner_shared + trades.cand_only + trades.base_only
        shared_cov = trades.inner_shared / union_total if union_total > 0 else 0.0
        meta_counts: dict[str, Any] = {
            "total_paired": len(trades.trade_ids),
            "inner_shared": trades.inner_shared,
            "cand_only": trades.cand_only,
            "base_only": trades.base_only,
            "shared_coverage": shared_cov,
            "pairing_policy": trades.pairing_policy,
        }
        if not trades.trade_ids:
            return {
                "signal": "unavailable",
                "coverage": "unavailable",
                "source": source,
                "reason": (
                    f"双交易表在 pairing_policy={trades.pairing_policy!r} 下共同交易样本为 0"
                    f"（shared=0, cand_only={trades.cand_only}, base_only={trades.base_only}）"
                ),
                "reason_codes": ["no_shared_trade_ids"],
                **meta_counts,
                "summary": (
                    f"无共同配对交易（policy={trades.pairing_policy}, "
                    f"shared=0, cand_only={trades.cand_only}, base_only={trades.base_only}）"
                ),
            }
        b_1x, c_1x = trades.baseline_1x, trades.candidate_1x
        b_eq, c_eq = trades.baseline_eq, trades.candidate_eq
        base_ruined = any(r <= -1.0 for r in b_eq)
        cand_ruined = any(r <= -1.0 for r in c_eq)
        b_log = float("nan") if base_ruined else math.fsum(math.log1p(r) for r in b_eq)
        c_log = float("nan") if cand_ruined else math.fsum(math.log1p(r) for r in c_eq)
        diffs_1x = [c - b for c, b in zip(c_1x, b_1x, strict=True)]
    elif periods is not None and candidate in periods.trials_log:
        source = "period_returns"
        b_log_s = periods.baseline_log
        c_log_s = periods.trials_log[candidate]
        b_1x = [math.expm1(r) for r in b_log_s]
        c_1x = [math.expm1(r) for r in c_log_s]
        b_log = math.fsum(b_log_s)
        c_log = math.fsum(c_log_s)
        diffs_1x = [c - b for c, b in zip(c_1x, b_1x, strict=True)]
        meta_counts = {"total_paired": len(diffs_1x)}
    else:
        return {
            "signal": "unavailable",
            "coverage": "unavailable",
            "reason": "未提供 trade_cycles 或 period_returns 数据",
        }

    b_sum1x = math.fsum(b_1x)
    c_sum1x = math.fsum(c_1x)
    d_sum1x = c_sum1x - b_sum1x
    ruin_detected = base_ruined or cand_ruined
    if ruin_detected:
        d_log = float("nan")
        wealth_ratio = float("nan")
        amp_ratio = float("nan")
    else:
        d_log = c_log - b_log
        wealth_ratio = math.exp(d_log) if d_log < 700.0 else float("inf")
        d_comp_ret = (
            math.expm1(c_log) - math.expm1(b_log)
            if (c_log < 700.0 and b_log < 700.0)
            else float("nan")
        )
        amp_ratio = (
            (d_comp_ret / d_sum1x)
            if (math.isfinite(d_comp_ret) and abs(d_sum1x) > 1e-9)
            else float("nan")
        )

    w_db = wilcoxon_signed_rank(diffs_1x, zero_tol=deadband)
    w_raw = wilcoxon_signed_rank(diffs_1x, zero_tol=1e-12)
    pt_db = paired_t_test(diffs_1x, zero_tol=deadband)

    if (
        cand_ruined
        or (not ruin_detected and (d_log <= 0.0 or (d_log > 0.0 and d_sum1x <= 0.0)))
        or (ruin_detected and d_sum1x <= 0.0)
    ):
        signal = "warning"
    elif ruin_detected or w_db["p_greater"] > 0.10 or (math.isfinite(amp_ratio) and amp_ratio > 5.0):
        signal = "caution"
    else:
        signal = "clear"

    if ruin_detected:
        ruin_who = (
            "候选"
            if cand_ruined and not base_ruined
            else ("基线" if base_ruined and not cand_ruined else "候选与基线")
        )
        summary_str = (
            f"{ruin_who}权益归零（≤-100%），对数复利不可用；"
            f"1xΔ={d_sum1x * 100:+.2f}%, Wilcoxon p={w_db['p_greater']:.4f}"
        )
    elif math.isfinite(amp_ratio):
        summary_str = (
            f"Δlog={d_log:+.4f}, 1xΔ={d_sum1x * 100:+.2f}%, 放大={amp_ratio:.2f}x, "
            f"Wilcoxon p={w_db['p_greater']:.4f}"
        )
    else:
        summary_str = f"Δlog={d_log:+.4f}, 1xΔ={d_sum1x * 100:+.2f}%, Wilcoxon p={w_db['p_greater']:.4f}"

    base_pf, base_pf_reason = _profit_factor(b_1x)
    cand_pf, cand_pf_reason = _profit_factor(c_1x)
    pf_reasons = [r for r in (base_pf_reason, cand_pf_reason) if r]

    return {
        "signal": signal,
        "coverage": "full",
        "source": source,
        "noise_deadband": deadband,
        "ruin_detected": ruin_detected,
        "base_ruined": base_ruined,
        "cand_ruined": cand_ruined,
        **meta_counts,
        "base_log_wealth": b_log,
        "cand_log_wealth": c_log,
        "delta_log_wealth": d_log,
        "wealth_multiple_ratio": wealth_ratio,
        "base_sum_1x": b_sum1x,
        "cand_sum_1x": c_sum1x,
        "delta_sum_1x": d_sum1x,
        "compounding_amplification_ratio": amp_ratio,
        "base_pf_1x": base_pf,
        "cand_pf_1x": cand_pf,
        "base_pf_reason": base_pf_reason,
        "cand_pf_reason": cand_pf_reason,
        "reason_codes": list(dict.fromkeys(pf_reasons)),
        "base_win_rate": sum(1 for r in b_1x if r > 0.0) / max(len(b_1x), 1),
        "cand_win_rate": sum(1 for r in c_1x if r > 0.0) / max(len(c_1x), 1),
        "wilcoxon_deadband": w_db,
        "wilcoxon_raw": w_raw,
        "paired_t_deadband": pt_db,
        "summary": summary_str,
    }


def _slice_era(base_s: Sequence[float], cand_s: Sequence[float], ppy: float) -> dict[str, Any]:
    b_log = math.fsum(base_s)
    c_log = math.fsum(cand_s)
    bm = sample_moments(base_s, periods_per_year=ppy)
    cm = sample_moments(cand_s, periods_per_year=ppy)
    return {
        "n_periods": len(base_s),
        "base_log_return": b_log,
        "cand_log_return": c_log,
        "delta_log_return": c_log - b_log,
        "base_compounded_return": math.expm1(b_log) if b_log < 700.0 else float("inf"),
        "cand_compounded_return": math.expm1(c_log) if c_log < 700.0 else float("inf"),
        "base_mdd": max_drawdown_from_logs(base_s),
        "cand_mdd": max_drawdown_from_logs(cand_s),
        "base_sr_ann_lo2002": bm.get("sr_ann_lo2002", float("nan")),
        "cand_sr_ann_lo2002": cm.get("sr_ann_lo2002", float("nan")),
        "beats_baseline": c_log > b_log,
    }


def eval_layer2(
    periods: loaders.PeriodReturnMatrix | None,
    candidate: str,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Layer 2: Discovery/Holdout era split & rolling sub-period beat ratio."""
    if periods is None or candidate not in periods.trials_log:
        return {"signal": "unavailable", "coverage": "unavailable", "reason": "未提供 period_returns 数据"}
    n = len(periods.periods)
    if n < 4:
        return {"signal": "unavailable", "coverage": "unavailable", "reason": f"周期数不足（T={n} < 4）"}

    ana = config["analysis"]
    ppy = float(ana["periods_per_year"])
    split_period = ana.get("split_period")
    split_policy = ana.get("split_policy", "exact")
    split_shifted = False

    if split_period:
        split_kind, split_key = loaders.parse_period_sort_key(split_period)
        first_kind, _ = loaders.parse_period_sort_key(periods.periods[0])
        if split_kind != first_kind:
            raise loaders.LoaderError(
                f"analysis.split_period {split_period!r} ({split_kind}) is incompatible with "
                f"period_returns format ({first_kind})"
            )
        parsed_keys = [loaders.parse_period_sort_key(p)[1] for p in periods.periods]
        exact_idx = next((i for i, key in enumerate(parsed_keys) if key == split_key), None)
        ge_idx = next((i for i, key in enumerate(parsed_keys) if key >= split_key), n)

        if split_policy == "exact":
            if exact_idx is None:
                return {
                    "signal": "unavailable",
                    "coverage": "unavailable",
                    "reason": (
                        f"显式切分点 {split_period!r} 未命中任何观测周期"
                        f"（split_policy='exact'；若允许向后顺延请显式设置 split_policy='next_available'）"
                    ),
                    "reason_codes": ["split_period_not_found"],
                    "split_policy": split_policy,
                    "requested_split_period": split_period,
                    "actual_split_period": None,
                    "discovery_n": ge_idx,
                    "holdout_n": n - ge_idx,
                    "summary": f"显式切分点 {split_period!r} 未命中观测周期（split_policy=exact）",
                }
            split_idx = exact_idx
        elif split_policy == "next_available":
            split_idx = exact_idx if exact_idx is not None else ge_idx
            split_shifted = exact_idx is None and split_idx < n
        else:
            raise loaders.LoaderError(
                f"Unsupported split_policy {split_policy!r}; expected 'exact' or 'next_available'"
            )

        if split_idx < 2 or (n - split_idx) < 2:
            return {
                "signal": "unavailable",
                "coverage": "unavailable",
                "reason": (
                    f"显式切分点 {split_period!r} 两侧样本不足"
                    f"（discovery={split_idx}, holdout={n - split_idx}，各需 >= 2）"
                ),
                "reason_codes": ["insufficient_era_samples"],
                "split_policy": split_policy,
                "requested_split_period": split_period,
                "actual_split_period": periods.periods[split_idx] if split_idx < n else None,
                "discovery_n": split_idx,
                "holdout_n": n - split_idx,
                "summary": f"显式切分点 {split_period!r} 样本不足（{split_idx}/{n - split_idx}）",
            }
    else:
        split_idx = int(round(n * float(ana["discovery_ratio"])))
        split_idx = max(2, min(n - 2, split_idx))

    b_all = periods.baseline_log
    c_all = periods.trials_log[candidate]
    disc = _slice_era(b_all[:split_idx], c_all[:split_idx], ppy)
    hold = _slice_era(b_all[split_idx:], c_all[split_idx:], ppy)
    d_sr = disc["cand_sr_ann_lo2002"]
    h_sr = hold["cand_sr_ann_lo2002"]
    retention = (
        h_sr / d_sr
        if (math.isfinite(d_sr) and d_sr > 1e-9 and math.isfinite(h_sr))
        else float("nan")
    )

    subperiods = partition_subperiods(periods, int(ana["cscv_blocks"]))
    windows: list[dict[str, Any]] = []
    beat = lose = tie = pos_cand = 0
    for lbl, idxs in subperiods:
        bs = [b_all[i] for i in idxs]
        cs = [c_all[i] for i in idxs]
        bl = math.fsum(bs)
        cl = math.fsum(cs)
        dl = cl - bl
        if cl > 0.0:
            pos_cand += 1
        if dl > 1e-9:
            status = "beat"
            beat += 1
        elif dl < -1e-9:
            status = "lose"
            lose += 1
        else:
            status = "tie"
            tie += 1
        windows.append({
            "label": lbl,
            "n_periods": len(idxs),
            "base_log_return": bl,
            "cand_log_return": cl,
            "delta_log_return": dl,
            "cand_return": math.expm1(cl) if cl < 700.0 else float("inf"),
            "cand_mdd": max_drawdown_from_logs(cs),
            "status": status,
        })

    total_w = len(windows)
    changed_w = beat + lose
    beat_all = beat / total_w if total_w else 0.0
    beat_chg = beat / changed_w if changed_w else 0.0
    beats_both = bool(disc["beats_baseline"] and hold["beats_baseline"])

    if not hold["beats_baseline"] or beat_all < 0.40:
        signal = "warning"
    elif not beats_both or beat_all < 0.55:
        signal = "caution"
    else:
        signal = "clear"

    holdout_status = str((config.get("provenance") or {}).get("holdout_status") or "unknown")
    l2_reasons: list[str] = []
    if holdout_status == "touched":
        l2_reasons.append("HOLDOUT_ALREADY_TOUCHED")
    elif holdout_status == "unknown":
        l2_reasons.append("HOLDOUT_STATUS_UNKNOWN")
    if split_shifted:
        l2_reasons.append("SPLIT_PERIOD_SHIFTED")

    actual_split = periods.periods[split_idx]
    return {
        "signal": signal,
        "coverage": "full",
        "holdout_status": holdout_status,
        "holdout_evidence_downgraded": holdout_status == "touched",
        "reason_codes": l2_reasons,
        "split_policy": split_policy,
        "requested_split_period": split_period,
        "actual_split_period": actual_split,
        "split_shifted": split_shifted,
        "split_index": split_idx,
        "split_boundary_period": actual_split,
        "era_split": {
            "discovery": disc,
            "holdout": hold,
            "beats_both_eras": beats_both,
            "holdout_sr_retention": retention,
        },
        "rolling_subperiods": {
            "total_subperiods": total_w,
            "beat_count": beat,
            "lose_count": lose,
            "tie_count": tie,
            "beat_rate_all": beat_all,
            "beat_rate_changed": beat_chg,
            "cand_positive_subperiods": pos_cand,
            "worst_subperiod_return": min(w["cand_return"] for w in windows),
            "worst_subperiod_mdd": max(w["cand_mdd"] for w in windows),
            "windows": windows,
        },
        "summary": (
            f"发现/留出 Δlog={disc['delta_log_return']:+.3f}/{hold['delta_log_return']:+.3f}，"
            f"子周期胜出 {beat}/{total_w} ({beat_all * 100:.1f}%)"
            + ("（留出已触碰）" if holdout_status == "touched" else "")
        ),
    }


def eval_layer3(
    trades: loaders.TradeCycleTable | None,
    periods: loaders.PeriodReturnMatrix | None,
    candidate: str,
    config: dict[str, Any],
) -> dict[str, Any]:
    """Layer 3: Outlier exTopK and Leave-One-Period-Out (LOPO) jackknife."""
    if trades is None and (periods is None or candidate not in periods.trials_log):
        return {
            "signal": "unavailable",
            "coverage": "unavailable",
            "reason": "未提供 trade_cycles 或 period_returns 数据",
        }

    ks = tuple(dict.fromkeys(int(k) for k in config["analysis"]["ex_top_k"]))
    ruin_detected = False
    cand_ruined = False
    ex_top_k_status = "ok"
    missing_checks: list[str] = []
    reason_codes: list[str] = []

    if trades is not None:
        ex_source = "trade_cycles"
        if not trades.trade_ids:
            ex_top_k_status = "unavailable_no_shared_trades"
            missing_checks.append("ex_top_k")
            reason_codes.append("no_shared_trade_ids")
            ex_res: dict[str, Any] = {
                "n_items": 0,
                "ex_top_k": {},
                "reason": "无共同配对交易，无法计算 exTopK",
            }
        else:
            base_ruined = any(r <= -1.0 for r in trades.baseline_eq)
            cand_ruined = any(r <= -1.0 for r in trades.candidate_eq)
            ruin_detected = base_ruined or cand_ruined
            if ruin_detected:
                ex_top_k_status = "unavailable_due_to_ruin"
                missing_checks.append("ex_top_k")
                reason_codes.append("equity_ruin_detected")
                ex_res = {
                    "n_items": len(trades.trade_ids),
                    "ex_top_k": {},
                    "reason": "交易权益收益 <= -100%（归零爆仓），对数财富 exTopK 不可用",
                }
            else:
                log_diffs = [
                    math.log1p(ce) - math.log1p(be)
                    for ce, be in zip(trades.candidate_eq, trades.baseline_eq, strict=True)
                ]
                add_diffs = [
                    c - b for c, b in zip(trades.candidate_1x, trades.baseline_1x, strict=True)
                ]
                ex_res = ex_top_k_jackknife(log_diffs, add_diffs, trades.trade_ids, ks=ks)
    else:
        assert periods is not None
        b_s = periods.baseline_log
        c_s = periods.trials_log[candidate]
        log_diffs = [c - b for c, b in zip(c_s, b_s, strict=True)]
        add_diffs = [math.expm1(c) - math.expm1(b) for c, b in zip(c_s, b_s, strict=True)]
        ex_res = ex_top_k_jackknife(log_diffs, add_diffs, periods.periods, ks=ks)
        ex_source = "period_returns"

    lopo_res: dict[str, Any] | None = None
    if periods is not None and candidate in periods.trials_log:
        labels = periods.group_labels or periods.block_labels
        if labels is None:
            prefixes = [p[:4] for p in periods.periods]
            if len(set(prefixes)) >= 2 and all(len(y) == 4 and y.isdigit() for y in prefixes):
                labels = prefixes
            else:
                parts = partition_subperiods(
                    periods, min(6, max(2, int(config["analysis"]["cscv_blocks"])))
                )
                idx_to_lbl = {i: lbl for lbl, idxs in parts for i in idxs}
                labels = [idx_to_lbl[i] for i in range(len(periods.periods))]
        cand_by_g: dict[str, float] = {}
        base_by_g: dict[str, float] = {}
        for g, b_v, c_v in zip(labels, periods.baseline_log, periods.trials_log[candidate], strict=True):
            base_by_g[g] = base_by_g.get(g, 0.0) + b_v
            cand_by_g[g] = cand_by_g.get(g, 0.0) + c_v
        lopo_res = lopo_jackknife(cand_by_g, base_by_g)

    max_share_limit = float(config["thresholds"]["max_single_period_share"])
    ex_map = ex_res["ex_top_k"]

    # Dynamic evaluation over ACTUALLY configured ks (never default missing keys to True!)
    ex_warn = False
    ex_caution = False
    valid_ex_count = 0
    ex_parts: list[str] = []
    if ex_top_k_status == "ok":
        for k in ks:
            key = f"exTop{k}"
            entry = ex_map.get(key)
            if not entry or entry.get("status") != "ok":
                missing_checks.append(key)
                if "ex_top_k_insufficient_sample" not in reason_codes:
                    reason_codes.append("ex_top_k_insufficient_sample")
                ex_parts.append(f"{key}=样本不足")
                continue
            valid_ex_count += 1
            pos = bool(entry["stays_positive_log"])
            ex_parts.append(f"{key}={'正' if pos else '转负'}")
            if not pos:
                if k <= 3:
                    ex_warn = True
                    reason_codes.append(f"{key}_non_positive")
                else:
                    ex_caution = True
                    reason_codes.append(f"{key}_non_positive")
        if valid_ex_count == 0 and ks:
            ex_top_k_status = "insufficient_sample"

    lopo_available = bool(lopo_res and lopo_res.get("periods_count", 0) > 0)
    if valid_ex_count == 0 and not lopo_available and not ruin_detected:
        return {
            "signal": "unavailable",
            "coverage": "unavailable",
            "ex_top_k_source": ex_source,
            "ex_top_k_status": ex_top_k_status,
            "ruin_detected": ruin_detected,
            "missing_checks": missing_checks,
            "reason_codes": reason_codes,
            "ex_top_k": ex_res,
            "lopo": lopo_res,
            "reason": "所有配置的 exTopK 检验均样本不足或无共同交易，且无可用 LOPO 分组",
            "summary": ("，".join(ex_parts) if ex_parts else "exTopK 不可用") + "；无 LOPO 分组",
        }

    max_share = lopo_res["max_single_period_share"] if lopo_available and lopo_res else float("nan")
    lopo_ratio = (
        lopo_res["positive_log_count"] / lopo_res["periods_count"]
        if lopo_available and lopo_res
        else None
    )

    if (
        cand_ruined
        or ex_warn
        or (lopo_ratio is not None and lopo_ratio < 0.5)
        or (math.isfinite(max_share) and max_share > max_share_limit)
    ):
        signal = "warning"
    elif (
        ruin_detected
        or ex_caution
        or bool(missing_checks)
        or (lopo_available and lopo_res is not None and not lopo_res.get("all_lopo_positive", True))
    ):
        signal = "caution"
    else:
        signal = "clear"

    coverage = "partial" if missing_checks else "full"

    lopo_txt = (
        f"LOPO {lopo_res['positive_log_count']}/{lopo_res['periods_count']} 正"
        + (f"（最大单期 {max_share * 100:.1f}%）" if math.isfinite(max_share) else "")
        if lopo_available and lopo_res is not None
        else "无 LOPO 分组"
    )
    if ruin_detected:
        ex_txt = "exTopK 不可用（权益归零爆仓）"
    elif ex_parts:
        ex_txt = "，".join(ex_parts)
    else:
        ex_txt = "exTopK 不可用"

    return {
        "signal": signal,
        "coverage": coverage,
        "missing_checks": missing_checks,
        "reason_codes": reason_codes,
        "ex_top_k_source": ex_source,
        "ex_top_k_status": ex_top_k_status,
        "ruin_detected": ruin_detected,
        "ex_top_k": ex_res,
        "lopo": lopo_res,
        "summary": f"{ex_txt}；{lopo_txt}",
    }
