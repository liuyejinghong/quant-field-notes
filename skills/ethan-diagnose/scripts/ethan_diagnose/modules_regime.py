"""M7 Period & Market-Regime Attribution + Strictly Causal Standard Feature Layer (standard_v1)."""

from __future__ import annotations

import math
from array import array
from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

from .io_loaders import BarSeries, FeatureTable, TradeRecord
from .stats_core import mean, quantile
from .time_utils import format_utc_iso
from .windows import BarIndex, build_bar_indices, compute_atr_series

STANDARD_V1_FEATURES = [
    "atr_pct",
    "dist_ma20_atr",
    "boll_width_pct",
    "kaufman_er",
    "ret_24h",
    "trend_alignment",
]

STANDARD_V1_GROUPS = {
    "volatility": ["atr_pct", "boll_width_pct"],
    "price_extension": ["dist_ma20_atr", "ret_24h"],
    "regime_structure": ["kaufman_er", "trend_alignment"],
}


def _period_key(ts_sec: float, period: str) -> str:
    dt = datetime.fromtimestamp(ts_sec, tz=timezone.utc)
    if period == "week":
        iso = dt.isocalendar()
        return f"{iso.year}-W{iso.week:02d}"
    if period == "quarter":
        q = (dt.month - 1) // 3 + 1
        return f"{dt.year}-Q{q}"
    return dt.strftime("%Y-%m")


def _compute_standard_v1_series(
    bidx: BarIndex,
    atr_period: int = 14,
    ma_fast: int = 20,
    ma_slow: int = 50,
    er_window: int = 20,
    precomputed_atr: list[float | None] | None = None,
) -> dict[str, array]:
    """Precompute strictly causal per-bar standard_v1 indicator series (no lookahead, gap-aware)."""
    n = bidx.n
    cl = bidx.close
    atrs = precomputed_atr if precomputed_atr is not None else compute_atr_series(bidx, atr_period)
    bars_24h = max(1, int(round(86400.0 / max(1.0, bidx.bars.bar_seconds))))

    # Missing values are private sentinels. Restore None at the FeatureTable boundary.
    atr_pct, dist_ma20_atr, boll_w, er_ser, ret24, trend_dir = (
        array("d", [math.nan]) * n for _ in range(6)
    )

    ps = array("d", [0.0]) * (n + 1)
    abs_diff_ps = array("d", [0.0]) * (n + 1)
    for i in range(n):
        c = cl[i]
        ps[i + 1] = ps[i] + c
        ad = abs(c - cl[i - 1]) if i > 0 else 0.0
        abs_diff_ps[i + 1] = abs_diff_ps[i] + ad

    for i in range(n):
        c = cl[i]
        if c <= 0.0:
            continue
        atr_i = atrs[i]
        if atr_i is not None and atr_i > 1e-12:
            atr_pct[i] = atr_i / c

        if i + 1 >= ma_fast and not bidx.has_internal_gap(i + 1 - ma_fast, i + 1):
            ma20 = (ps[i + 1] - ps[i + 1 - ma_fast]) / ma_fast
            var20 = sum((cl[k] - ma20) ** 2 for k in range(i + 1 - ma_fast, i + 1)) / ma_fast
            sd20 = math.sqrt(max(0.0, var20))
            if ma20 > 1e-12:
                boll_w[i] = (4.0 * sd20) / ma20
            if atr_i is not None and atr_i > 1e-12:
                dist_ma20_atr[i] = (c - ma20) / atr_i

            if i + 1 >= ma_slow and not bidx.has_internal_gap(i + 1 - ma_slow, i + 1):
                ma50 = (ps[i + 1] - ps[i + 1 - ma_slow]) / ma_slow
                if c > ma20 and ma20 > ma50:
                    trend_dir[i] = 1.0
                elif c < ma20 and ma20 < ma50:
                    trend_dir[i] = -1.0
                else:
                    trend_dir[i] = 0.0

        if i >= er_window and not bidx.has_internal_gap(i - er_window, i + 1):
            net_move = abs(c - cl[i - er_window])
            path_len = abs_diff_ps[i + 1] - abs_diff_ps[i + 1 - er_window]
            er_ser[i] = (net_move / path_len) if path_len > 1e-12 else 0.0

        if i >= bars_24h and cl[i - bars_24h] > 1e-12 and not bidx.has_internal_gap(i - bars_24h, i + 1):
            ret24[i] = (c / cl[i - bars_24h]) - 1.0

    return {
        "atr_pct": atr_pct,
        "dist_ma20_atr": dist_ma20_atr,
        "boll_width_pct": boll_w,
        "kaufman_er": er_ser,
        "ret_24h": ret24,
        "trend_dir": trend_dir,
    }


def derive_standard_features(
    trades: list[TradeRecord],
    anchor_bars_by_domain: Mapping[str, BarSeries | BarIndex] | None,
    analysis: dict[str, Any],
    *,
    atr_by_domain: Mapping[str, list[float | None]] | None = None,
) -> tuple[FeatureTable | None, dict[str, Any]]:
    """Derive strictly causal standard_v1 pre-entry features from inputs.ohlcv_anchor."""
    df_cfg = analysis.get("derived_features") or {}
    asof = str(df_cfg.get("asof", "closed_at_or_before"))
    atr_period = int(analysis["atr_period"])
    if not anchor_bars_by_domain:
        return None, {"available": False, "reason": "inputs.ohlcv_anchor not provided"}

    idx_by_dom = build_bar_indices(anchor_bars_by_domain)
    series_by_dom = {
        dom: _compute_standard_v1_series(
            bidx,
            atr_period=atr_period,
            precomputed_atr=atr_by_domain.get(dom) if atr_by_domain is not None else None,
        )
        for dom, bidx in idx_by_dom.items()
    }

    rows_by_key: dict[tuple[str, str], Sequence[float | None]] = {}
    cov_counts = {f: 0 for f in STANDARD_V1_FEATURES}
    usable_matched = 0
    n = len(trades)

    for t in trades:
        bidx = idx_by_dom.get(t.domain)
        ser = series_by_dom.get(t.domain)
        if bidx is None or ser is None:
            rows_by_key[(t.domain, t.trade_id)] = [None] * len(STANDARD_V1_FEATURES)
            continue
        idx = bidx.last_closed_bar_idx(t.entry_ns, asof=asof)
        if idx is None:
            rows_by_key[(t.domain, t.trade_id)] = [None] * len(STANDARD_V1_FEATURES)
            continue
        td = ser["trend_dir"][idx]
        t_align = float(t.side) * td
        vals = [
            ser["atr_pct"][idx],
            ser["dist_ma20_atr"][idx],
            ser["boll_width_pct"][idx],
            ser["kaufman_er"][idx],
            ser["ret_24h"][idx],
            t_align,
        ]
        vals = [None if math.isnan(v) else v for v in vals]
        rows_by_key[(t.domain, t.trade_id)] = array("d", vals) if None not in vals else vals
        if any(v is not None and math.isfinite(v) for v in vals):
            usable_matched += 1
        for fname, v in zip(STANDARD_V1_FEATURES, vals):
            if v is not None:
                cov_counts[fname] += 1

    ft = FeatureTable(
        feature_names=list(STANDARD_V1_FEATURES),
        feature_groups=dict(STANDARD_V1_GROUPS),
        rows_by_trade_id={tid: vals for (_, tid), vals in rows_by_key.items()},
        lookahead_checked=True,
        causality_status="verified_derived_anchor_bars",
        rows_by_key=rows_by_key,
        audit={"derived_trades": n, "matched_trades": usable_matched, "usable_matched_trades": usable_matched},
    )
    meta = {
        "available": usable_matched > 0,
        "feature_set": "standard_v1",
        "atr_period": atr_period,
        "asof": asof,
        "usable_trades": usable_matched,
        "coverage_rates": {f: round(cov_counts[f] / n, 4) if n > 0 else 0.0 for f in STANDARD_V1_FEATURES},
    }
    return ft, meta


def _period_market_context(
    anchor_idx_by_domain: Mapping[str, BarIndex],
    domain: str,
    period: str,
) -> dict[str, dict[str, Any]]:
    bidx = anchor_idx_by_domain.get(domain)
    if bidx is None:
        return {}
    bars = bidx.bars
    grouped: dict[str, list[int]] = {}
    bar_shift = (0.5 * bars.bar_seconds) if bars.ts_convention == "bar_close" else 0.0
    for i, ts_val in enumerate(bars.ts):
        pk = _period_key(ts_val - bar_shift, period)
        grouped.setdefault(pk, []).append(i)

    ctx: dict[str, dict[str, Any]] = {}
    for pk, idxs in grouped.items():
        if not idxs:
            continue
        op = bars.open[idxs[0]]
        cl = bars.close[idxs[-1]]
        hi = max(bars.high[i] for i in idxs)
        lo = min(bars.low[i] for i in idxs)
        ret_pct = ((cl / op) - 1.0) * 100.0 if op > 1e-12 else 0.0
        rng_pct = ((hi / lo) - 1.0) * 100.0 if lo > 1e-12 else 0.0
        bar_rngs = [
            ((bars.high[i] - bars.low[i]) / bars.close[i]) * 100.0
            for i in idxs
            if bars.close[i] > 1e-12
        ]
        abs_moves = abs(bars.close[idxs[0]] - op) + sum(
            abs(bars.close[idxs[k]] - bars.close[idxs[k - 1]]) for k in range(1, len(idxs))
        )
        er = min(1.0, abs(cl - op) / abs_moves) if abs_moves > 1e-12 else None
        ctx[pk] = {
            "bar_count": len(idxs),
            "market_return_pct": round(ret_pct, 2),
            "market_range_pct": round(rng_pct, 2),
            "median_bar_range_pct": round(quantile(bar_rngs, 0.5) or 0.0, 3) if bar_rngs else None,
            "kaufman_er": round(er, 4) if er is not None else None,
        }
    return ctx


def _slice_stats(items: list[TradeRecord], deadband: float, be_cap: float) -> dict[str, Any]:
    if not items:
        return {
            "n": 0,
            "losses": 0,
            "substantive_wins": 0,
            "breakeven_wins": 0,
            "sum_ret_pct": 0.0,
            "mean_ret_pct": None,
        }
    losses = sum(1 for t in items if t.ret < -deadband)
    sub_w = sum(1 for t in items if t.ret > be_cap)
    be_w = sum(1 for t in items if deadband < t.ret <= be_cap)
    raw_sum_ret = sum(t.ret for t in items)
    out: dict[str, Any] = {
        "n": len(items),
        "losses": losses,
        "loss_rate": round(losses / len(items), 4),
        "substantive_wins": sub_w,
        "breakeven_wins": be_w,
        "sum_ret_pct": round(raw_sum_ret * 100.0, 2),
        "mean_ret_pct": round(mean([t.ret for t in items]) * 100.0, 3),
    }
    currencies = {t.pnl_currency for t in items if t.pnl_currency}
    amts = [t.pnl_amount for t in items if t.pnl_amount is not None]
    if len(amts) == len(items) and len(currencies) <= 1:
        out["sum_pnl_amount"] = round(sum(amts), 2)
    fees = [t.fee_amount for t in items if t.fee_amount is not None]
    if len(fees) == len(items) and len(currencies) <= 1:
        out["sum_fee_amount"] = round(sum(fees), 2)
    notls = [t.notional for t in items if t.notional is not None]
    if len(notls) == len(items) and len(currencies) <= 1:
        out["mean_notional"] = round(mean(notls), 2)
    levs = [t.leverage for t in items if t.leverage is not None]
    if len(levs) == len(items):
        out["mean_leverage"] = round(mean(levs), 3)
    return out


class _PrefixQuantiles:
    """Only the coordinate dictionary is global. Counts always exclude the current trade."""
    def __init__(self, values: list[float]):
        self.values = sorted(set(values))
        self.index = {v: i for i, v in enumerate(self.values, 1)}
        self.tree = [0] * (len(self.values) + 1)
        self.count = 0

    def insert(self, value: float) -> None:
        i = self.index[value]
        self.count += 1
        while i < len(self.tree):
            self.tree[i] += 1
            i += i & -i

    def kth(self, rank: int) -> float:
        i = 0
        bit = 1 << (len(self.values).bit_length() - 1)
        while bit:
            j = i + bit
            if j < len(self.tree) and self.tree[j] <= rank:
                rank -= self.tree[j]
                i = j
            bit >>= 1
        return self.values[i]

    def quantile(self, q: float) -> float:
        if not self.count:
            return 0.0
        pos = q * (self.count - 1)
        lo = int(pos)
        frac = pos - lo
        left = self.kth(lo)
        return left if not frac else left * (1.0 - frac) + self.kth(lo + 1) * frac


def assign_volatility_buckets(
    atr_pairs: list[tuple[float, TradeRecord]],
    *,
    mode: str = "expanding_asof",
    warmup_min: int = 6,
) -> tuple[dict[str, list[TradeRecord]], dict[str, list[float]], dict[str, str], int, int]:
    """Assign trades into volatility buckets.

    Under mode='expanding_asof', cutpoints for each trade depend ONLY on strictly earlier trades'
    atr_pct with fixed 3-bucket labels (T1_low, T2_mid, T3_high), guaranteeing strict prefix invariance.
    """
    if mode == "expanding_asof":
        ordered = sorted(atr_pairs, key=lambda p: (p[1].entry_ns, p[1].exit_ns, p[1].domain, p[1].trade_id))
        labels = ["T1_low", "T2_mid", "T3_high"]
        bin_items: dict[str, list[TradeRecord]] = {lb: [] for lb in labels}
        bin_bounds: dict[str, list[float]] = {lb: [] for lb in labels}
        trade_buckets: dict[str, str] = {}
        prior_vals = _PrefixQuantiles([av for av, _ in ordered])
        warmup_count = 0
        for av, t in ordered:
            tkey = f"{t.domain}:{t.trade_id}"
            if prior_vals.count < warmup_min:
                warmup_count += 1
                trade_buckets[tkey] = "warmup"
            else:
                c1 = prior_vals.quantile(1.0 / 3.0) or 0.0
                c2 = prior_vals.quantile(2.0 / 3.0) or 0.0
                if av <= c1:
                    lb = "T1_low"
                elif av <= c2:
                    lb = "T2_mid"
                else:
                    lb = "T3_high"
                bin_items[lb].append(t)
                bin_bounds[lb].append(av * 100.0)
                trade_buckets[tkey] = lb
            prior_vals.insert(av)
        return bin_items, bin_bounds, trade_buckets, 3, warmup_count

    atr_vals = [p[0] for p in atr_pairs]
    n_bins = 4 if len(atr_pairs) >= 24 else 3
    cuts = [quantile(atr_vals, q / n_bins) or 0.0 for q in range(1, n_bins)]
    labels = ["Q1_low", "Q2_mid_low", "Q3_mid_high", "Q4_high"] if n_bins == 4 else ["T1_low", "T2_mid", "T3_high"]
    bin_items = {lb: [] for lb in labels}
    bin_bounds = {lb: [] for lb in labels}
    trade_buckets = {}
    for av, t in atr_pairs:
        b_idx = 0
        while b_idx < len(cuts) and av > cuts[b_idx]:
            b_idx += 1
        lb = labels[b_idx]
        bin_items[lb].append(t)
        bin_bounds[lb].append(av * 100.0)
        trade_buckets[f"{t.domain}:{t.trade_id}"] = lb
    return bin_items, bin_bounds, trade_buckets, n_bins, 0


def _build_period_rows(
    trades: list[TradeRecord],
    period: str,
    period_basis: str,
    mkt_ctx: dict[str, dict[str, Any]],
    deadband: float,
    be_cap: float,
    use_amount_sort: bool,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    by_period: dict[str, list[TradeRecord]] = {}
    for t in trades:
        ts_ref = t.exit_ts if period_basis == "exit" else t.entry_ts
        by_period.setdefault(_period_key(ts_ref, period), []).append(t)

    period_rows_with_raw: list[tuple[float, str, dict[str, Any]]] = []
    for pk, p_items in sorted(by_period.items()):
        row = {"period": pk, **_slice_stats(p_items, deadband, be_cap)}
        if pk in mkt_ctx:
            row["market_context"] = mkt_ctx[pk]
        if use_amount_sort:
            raw_rank_val = sum(t.pnl_amount or 0.0 for t in p_items)
        else:
            raw_rank_val = sum(t.ret for t in p_items)
        period_rows_with_raw.append((raw_rank_val, pk, row))

    all_periods = [item[2] for item in period_rows_with_raw]
    worst_sorted = [item[2] for item in sorted(period_rows_with_raw, key=lambda x: (x[0], x[1]))]
    return all_periods, worst_sorted


def run_regime_and_period_attribution(
    trades: list[TradeRecord],
    anchor_bars_by_domain: Mapping[str, BarSeries | BarIndex] | None,
    derived_table: FeatureTable | None,
    derived_meta: dict[str, Any],
    analysis: dict[str, Any],
    report_cfg: dict[str, Any],
) -> dict[str, Any]:
    """M7: Worst-N periods (entry or exit basis, unrounded sort), causal volatility buckets, and top losers."""
    if not trades:
        return {"status": "unavailable", "reason": "no included trades available"}

    deadband = float(analysis["loss_deadband"])
    be_cap = float(analysis["breakeven_win_cap_pct"])
    period = str(report_cfg.get("period", "month"))
    period_basis = str(report_cfg.get("period_basis", "entry"))
    top_periods_n = int(report_cfg.get("top_periods_n", 0))
    top_losers_n = int(report_cfg.get("top_losers_n", 0))
    vol_mode = str((analysis.get("derived_features") or {}).get("volatility_bucket_mode", "expanding_asof"))

    anchor_idx = build_bar_indices(anchor_bars_by_domain)

    dom_counts: dict[str, int] = {}
    for t in trades:
        dom_counts[t.domain] = dom_counts.get(t.domain, 0) + 1
    primary_dom = max(dom_counts.items(), key=lambda kv: (kv[1], kv[0]))[0]
    is_multi_domain = len(dom_counts) >= 2
    mkt_ctx = _period_market_context(anchor_idx, primary_dom, period)

    currencies = {t.pnl_currency for t in trades if t.pnl_currency}
    use_amount_sort = all(t.pnl_amount is not None for t in trades) and len(currencies) <= 1

    # 1. Period aggregation ranked by unrounded values
    period_rows, worst_sorted = _build_period_rows(
        trades, period, period_basis, mkt_ctx, deadband, be_cap, use_amount_sort
    )
    n_show_periods = top_periods_n if top_periods_n > 0 else min(5, len(worst_sorted))

    by_domain_periods: dict[str, list[dict[str, Any]]] | None = None
    if is_multi_domain:
        by_domain_periods = {}
        for dom in sorted(dom_counts.keys()):
            d_trades = [t for t in trades if t.domain == dom]
            d_ctx = _period_market_context(anchor_idx, dom, period)
            d_all, _ = _build_period_rows(d_trades, period, period_basis, d_ctx, deadband, be_cap, use_amount_sort)
            by_domain_periods[dom] = d_all

    # 2. Direction breakdown
    by_side = {
        "long": _slice_stats([t for t in trades if t.side > 0], deadband, be_cap),
        "short": _slice_stats([t for t in trades if t.side < 0], deadband, be_cap),
    }

    # 3. Trend-alignment & Volatility-bucket slices
    trend_slices: dict[str, Any] = {"available": False}
    vol_buckets: dict[str, Any] = {"available": False}
    if derived_table is not None:
        idx_atr = STANDARD_V1_FEATURES.index("atr_pct")
        idx_align = STANDARD_V1_FEATURES.index("trend_alignment")
        align_map: dict[str, list[TradeRecord]] = {"aligned_trend": [], "chop_mixed": [], "counter_trend": []}
        atr_pairs: list[tuple[float, TradeRecord]] = []
        align_cov = 0
        for t in trades:
            row = derived_table.lookup(t.domain, t.trade_id)
            if not row:
                continue
            al = row[idx_align]
            if al is not None:
                align_cov += 1
                if al > 0.5:
                    align_map["aligned_trend"].append(t)
                elif al < -0.5:
                    align_map["counter_trend"].append(t)
                else:
                    align_map["chop_mixed"].append(t)
            av = row[idx_atr]
            if av is not None:
                atr_pairs.append((av, t))

        if align_cov > 0:
            trend_slices = {
                "available": True,
                "coverage_rate": round(align_cov / len(trades), 4),
                "slices": {k: _slice_stats(v, deadband, be_cap) for k, v in align_map.items()},
            }

        if len(atr_pairs) >= 9:
            bin_items, bin_bounds, trade_buckets, n_bins, warmup_count = assign_volatility_buckets(
                atr_pairs, mode=vol_mode
            )
            vol_buckets = {
                "available": True,
                "bucketing_mode": vol_mode,
                "coverage_rate": round(len(atr_pairs) / len(trades), 4),
                "bucket_count": n_bins,
                "warmup_count": warmup_count,
                "buckets": {
                    lb: {
                        "atr_pct_range": [round(min(bin_bounds[lb]), 3), round(max(bin_bounds[lb]), 3)]
                        if bin_bounds[lb]
                        else None,
                        **_slice_stats(bin_items[lb], deadband, be_cap),
                    }
                    for lb in bin_items
                },
                "trade_buckets": trade_buckets,
            }

    # 4. Top-N individual losing trades (sorted by unrounded value)
    losers = [t for t in trades if t.ret < -deadband]
    losers_sorted = sorted(
        losers,
        key=lambda t: (t.pnl_amount if (use_amount_sort and t.pnl_amount is not None) else t.ret, t.entry_ns, t.trade_id),
    )
    n_show_losers = top_losers_n if top_losers_n > 0 else 0
    top_losers = []
    for t in losers_sorted[:n_show_losers]:
        item: dict[str, Any] = {
            "trade_id": t.trade_id,
            "domain": t.domain,
            "entry_utc": format_utc_iso(t.entry_ts),
            "exit_utc": format_utc_iso(t.exit_ts),
            "side": "long" if t.side > 0 else "short",
            "rule": t.rule,
            "exit_reason": t.exit_reason,
            "ret_pct": round(t.ret * 100.0, 3),
        }
        if t.pnl_amount is not None:
            item["pnl_amount"] = round(t.pnl_amount, 2)
        if t.notional is not None:
            item["notional"] = round(t.notional, 2)
        if t.mfe is not None:
            item["mfe_pct"] = round(t.mfe * 100.0, 3)
        if t.mae is not None:
            item["mae_pct"] = round(t.mae * 100.0, 3)
        top_losers.append(item)

    status = "clear"
    if worst_sorted:
        w0 = worst_sorted[0]
        w_loss = w0["sum_pnl_amount"] if use_amount_sort else w0["sum_ret_pct"]
        if w_loss < 0 and w0["loss_rate"] >= 0.60 and w0["n"] >= 5:
            status = "caution"

    out: dict[str, Any] = {
        "status": status,
        "period_granularity": period,
        "period_basis": period_basis,
        "ranking_basis": "pnl_amount" if use_amount_sort else "sum_ret_pct",
        "primary_domain_for_market_context": primary_dom,
        "market_context_domain_scope": "single_representative_domain" if is_multi_domain else "single_domain",
        "total_periods": len(period_rows),
        "worst_periods": worst_sorted[:n_show_periods],
        "all_periods": period_rows,
        "by_side": by_side,
        "by_trend_alignment": trend_slices,
        "by_volatility_bucket": vol_buckets,
        "derived_features_meta": derived_meta,
        "top_individual_losers": top_losers,
    }
    if by_domain_periods is not None:
        out["by_domain_periods"] = by_domain_periods
    return out
