"""Unified BarIndex (64-bar block extrema + O(1) internal-gap detection + exact boundary precision), ATR, and post-exit helpers."""

from __future__ import annotations

import bisect
from array import array
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from .io_loaders import BarSeries, TradeRecord
from .stats_core import quantile
from .time_utils import NS_PER_MS, NS_PER_SEC, sec_to_ns

_BLOCK_SIZE = 64


@dataclass(frozen=True, slots=True)
class WindowResult:
    hi: float | None
    lo: float | None
    status: str  # "ok" | "internal_gap" | "left_truncated" | "right_truncated" | "no_overlap" | "partial_boundary"
    boundary_precision: str  # "full_contained" | "partial_boundary" | "unobservable"
    i0: int
    i1: int
    strict_hi: float | None = None
    strict_lo: float | None = None


class BarIndex:
    """Indexed OHLCV bar series with O(1) internal-gap check and 64-bar block min/max queries."""

    __slots__ = (
        "bars",
        "ts_ns",
        "bar_ns",
        "ts_convention",
        "high",
        "low",
        "open",
        "close",
        "gap_prefix",
        "block_max_high",
        "block_min_low",
        "n",
    )

    def __init__(self, bars: BarSeries) -> None:
        self.bars = bars
        self.ts_convention = bars.ts_convention
        self.high = bars.high
        self.low = bars.low
        self.open = bars.open
        self.close = bars.close
        if bars.ts_ns is not None:
            self.ts_ns: Sequence[int] = bars.ts_ns
        else:
            self.ts_ns = array("q", (sec_to_ns(t) for t in bars.ts))
        self.bar_ns: int = bars.bar_ns if bars.bar_ns is not None else sec_to_ns(bars.bar_seconds)
        self.n = len(self.ts_ns)

        # Prefix count of internal gaps where adjacent bar spacing exceeds bar_ns (+ tolerance)
        gap_tol_ns = max(NS_PER_MS, self.bar_ns // 1000)
        gap_prefix: array[int] = array("q", [0]) * self.n
        acc = 0
        for i in range(1, self.n):
            if (self.ts_ns[i] - self.ts_ns[i - 1]) > (self.bar_ns + gap_tol_ns):
                acc += 1
            gap_prefix[i] = acc
        self.gap_prefix = gap_prefix

        # 64-bar block extrema for fast range_hi_lo without slicing copies
        n_blocks = (self.n + _BLOCK_SIZE - 1) // _BLOCK_SIZE
        b_hi: array[float] = array("d", [0.0]) * n_blocks
        b_lo: array[float] = array("d", [0.0]) * n_blocks
        hi_arr = self.high
        lo_arr = self.low
        for b in range(n_blocks):
            s = b * _BLOCK_SIZE
            e = min(self.n, s + _BLOCK_SIZE)
            mhi = hi_arr[s]
            mlo = lo_arr[s]
            for k in range(s + 1, e):
                vh = hi_arr[k]
                vl = lo_arr[k]
                if vh > mhi:
                    mhi = vh
                if vl < mlo:
                    mlo = vl
            b_hi[b] = mhi
            b_lo[b] = mlo
        self.block_max_high = b_hi
        self.block_min_low = b_lo

    def bar_open_ns(self, idx: int) -> int:
        return self.ts_ns[idx] - self.bar_ns if self.ts_convention == "bar_close" else self.ts_ns[idx]

    def bar_close_ns(self, idx: int) -> int:
        return self.ts_ns[idx] if self.ts_convention == "bar_close" else self.ts_ns[idx] + self.bar_ns

    def has_internal_gap(self, i0: int, i1: int) -> bool:
        """O(1) check whether any adjacent bar pair inside [i0, i1) has a missing bar gap."""
        if i1 - i0 <= 1:
            return False
        return (self.gap_prefix[i1 - 1] - self.gap_prefix[i0]) > 0

    def range_hi_lo(self, i0: int, i1: int) -> tuple[float, float]:
        """Compute (max_high, min_low) over [i0, i1) using 64-bar block extrema (no slice copies)."""
        hi_arr = self.high
        lo_arr = self.low
        mhi = hi_arr[i0]
        mlo = lo_arr[i0]
        b0 = i0 // _BLOCK_SIZE
        b1 = (i1 - 1) // _BLOCK_SIZE
        if b0 == b1:
            for k in range(i0 + 1, i1):
                vh = hi_arr[k]
                vl = lo_arr[k]
                if vh > mhi:
                    mhi = vh
                if vl < mlo:
                    mlo = vl
            return mhi, mlo

        # Leading partial block
        end_b0 = (b0 + 1) * _BLOCK_SIZE
        for k in range(i0 + 1, end_b0):
            vh = hi_arr[k]
            vl = lo_arr[k]
            if vh > mhi:
                mhi = vh
            if vl < mlo:
                mlo = vl

        # Full middle blocks
        b_hi = self.block_max_high
        b_lo = self.block_min_low
        for b in range(b0 + 1, b1):
            vh = b_hi[b]
            vl = b_lo[b]
            if vh > mhi:
                mhi = vh
            if vl < mlo:
                mlo = vl

        # Trailing partial block
        for k in range(b1 * _BLOCK_SIZE, i1):
            vh = hi_arr[k]
            vl = lo_arr[k]
            if vh > mhi:
                mhi = vh
            if vl < mlo:
                mlo = vl
        return mhi, mlo

    def find_enclosing_bar_idx(self, ts_ns: int) -> int | None:
        """Locate the bar enclosing ts_ns respecting explicit bar_open vs bar_close convention."""
        if self.n == 0:
            return None
        ts = self.ts_ns
        bns = self.bar_ns
        if self.ts_convention == "bar_close":
            idx = bisect.bisect_left(ts, ts_ns)
            if idx < self.n and (ts[idx] - bns) < ts_ns <= ts[idx]:
                return idx
            return None
        idx = bisect.bisect_right(ts, ts_ns) - 1
        if 0 <= idx < self.n and ts[idx] <= ts_ns < ts[idx] + bns:
            return idx
        return None

    def last_closed_bar_idx(self, ts_ns: int, asof: str = "closed_at_or_before") -> int | None:
        """Strictly causal index of the last bar whose close timestamp satisfies <= ts_ns (or < ts_ns)."""
        if self.n == 0:
            return None
        ts = self.ts_ns
        if self.ts_convention == "bar_close":
            idx = bisect.bisect_left(ts, ts_ns) - 1 if asof == "strictly_before" else bisect.bisect_right(ts, ts_ns) - 1
        else:
            cutoff = ts_ns - self.bar_ns
            idx = bisect.bisect_left(ts, cutoff) - 1 if asof == "strictly_before" else bisect.bisect_right(ts, cutoff) - 1
        return idx if 0 <= idx < self.n else None

    def query_window(
        self,
        t_start_ns: int,
        t_end_ns: int,
        *,
        require_full_coverage: bool = True,
        require_exact_boundary: bool = False,
    ) -> WindowResult:
        """Query [t_start_ns, t_end_ns] with explicit gap, truncation, and boundary precision status."""
        if self.n == 0 or t_end_ns < t_start_ns:
            return WindowResult(None, None, "no_overlap", "unobservable", 0, 0)

        ts = self.ts_ns
        bns = self.bar_ns
        if t_end_ns == t_start_ns:
            enc = self.find_enclosing_bar_idx(t_start_ns)
            if enc is None:
                return WindowResult(None, None, "no_overlap", "unobservable", 0, 0)
            i0, i1 = enc, enc + 1
            if require_exact_boundary:
                return WindowResult(None, None, "partial_boundary", "partial_boundary", i0, i1)
            hi, lo = self.high[enc], self.low[enc]
            return WindowResult(hi, lo, "ok", "partial_boundary", i0, i1, None, None)

        if self.ts_convention == "bar_close":
            # Bar i covers (ts[i] - bns, ts[i]]; overlaps (t_start, t_end) iff ts[i] > t_start and ts[i] - bns < t_end
            i0 = bisect.bisect_right(ts, t_start_ns)
            i1 = bisect.bisect_left(ts, t_end_ns + bns)
        else:
            # Bar i covers [ts[i], ts[i] + bns); overlaps (t_start, t_end) iff ts[i] + bns > t_start and ts[i] < t_end
            i0 = bisect.bisect_right(ts, t_start_ns - bns)
            i1 = bisect.bisect_left(ts, t_end_ns)

        if i0 >= self.n or i1 <= i0:
            return WindowResult(None, None, "no_overlap", "unobservable", 0, 0)

        first_open = self.bar_open_ns(i0)
        last_close = self.bar_close_ns(i1 - 1)
        left_ok = first_open <= t_start_ns
        right_ok = last_close >= t_end_ns
        internal_gap = self.has_internal_gap(i0, i1)

        if internal_gap:
            status = "internal_gap"
        elif not left_ok:
            status = "left_truncated"
        elif not right_ok:
            status = "right_truncated"
        else:
            status = "ok"

        exact_left = first_open == t_start_ns
        exact_right = last_close == t_end_ns
        boundary_precision = "full_contained" if (exact_left and exact_right) else "partial_boundary"

        # Compute strictly contained interior extrema when boundary is partial
        strict_i0 = i0 if exact_left else i0 + 1
        strict_i1 = i1 if exact_right else i1 - 1
        strict_hi: float | None = None
        strict_lo: float | None = None
        if status == "ok" and strict_i0 < strict_i1:
            strict_hi, strict_lo = self.range_hi_lo(strict_i0, strict_i1)

        if require_full_coverage and status != "ok":
            return WindowResult(None, None, status, boundary_precision, i0, i1, None, None)

        if require_exact_boundary and boundary_precision != "full_contained":
            return WindowResult(None, None, "partial_boundary", "partial_boundary", i0, i1, strict_hi, strict_lo)

        hi, lo = self.range_hi_lo(i0, i1)
        return WindowResult(hi, lo, status, boundary_precision, i0, i1, strict_hi, strict_lo)


def build_bar_indices(bars_by_domain: Mapping[str, BarSeries | BarIndex] | None) -> dict[str, BarIndex]:
    if not bars_by_domain:
        return {}
    return {dom: (bs if isinstance(bs, BarIndex) else BarIndex(bs)) for dom, bs in bars_by_domain.items()}


def _ensure_index(bars: BarSeries | BarIndex) -> BarIndex:
    return bars if isinstance(bars, BarIndex) else BarIndex(bars)


def window_hi_lo_query(
    bars: BarSeries | BarIndex,
    t_start: float | int,
    t_end: float | int,
    *,
    require_full_coverage: bool = True,
    require_exact_boundary: bool = False,
    in_ns: bool = False,
) -> WindowResult:
    bidx = _ensure_index(bars)
    s_ns = int(t_start) if in_ns else sec_to_ns(t_start)
    e_ns = int(t_end) if in_ns else sec_to_ns(t_end)
    return bidx.query_window(
        s_ns,
        e_ns,
        require_full_coverage=require_full_coverage,
        require_exact_boundary=require_exact_boundary,
    )


def window_hi_lo_status(
    bars: BarSeries | BarIndex,
    t_start: float,
    t_end: float,
    *,
    require_full_coverage: bool = True,
    require_exact_boundary: bool = False,
) -> tuple[tuple[float, float] | None, str]:
    """Return ((max_high, min_low) | None, status)."""
    res = window_hi_lo_query(
        bars,
        t_start,
        t_end,
        require_full_coverage=require_full_coverage,
        require_exact_boundary=require_exact_boundary,
    )
    if res.hi is None or res.lo is None:
        return None, res.status
    return (res.hi, res.lo), res.status


def window_hi_lo(
    bars: BarSeries | BarIndex,
    t_start: float,
    t_end: float,
    *,
    require_full_coverage: bool = False,
    require_exact_boundary: bool = False,
) -> tuple[float, float] | None:
    """Return (max_high, min_low) for bars overlapping [t_start, t_end] without pre-entry leak."""
    hl, _ = window_hi_lo_status(
        bars,
        t_start,
        t_end,
        require_full_coverage=require_full_coverage,
        require_exact_boundary=require_exact_boundary,
    )
    return hl


def last_closed_bar_idx(
    bars: BarSeries | BarIndex,
    ts_val: float | int,
    asof: str = "closed_at_or_before",
    *,
    in_ns: bool = False,
) -> int | None:
    bidx = _ensure_index(bars)
    t_ns = int(ts_val) if in_ns else sec_to_ns(ts_val)
    return bidx.last_closed_bar_idx(t_ns, asof=asof)


def find_enclosing_bar_idx(
    bars: BarSeries | BarIndex,
    ts_val: float | int,
    *,
    in_ns: bool = False,
) -> int | None:
    bidx = _ensure_index(bars)
    t_ns = int(ts_val) if in_ns else sec_to_ns(ts_val)
    return bidx.find_enclosing_bar_idx(t_ns)


def compute_atr_series(bars: BarSeries | BarIndex, period: int = 14) -> list[float | None]:
    bidx = _ensure_index(bars)
    n = bidx.n
    if n < period:
        return [None] * n
    hi_arr = bidx.high
    lo_arr = bidx.low
    cl_arr = bidx.close
    trs: list[float] = []
    for i in range(n):
        hl = hi_arr[i] - lo_arr[i]
        if i == 0:
            trs.append(hl)
        else:
            pc = cl_arr[i - 1]
            trs.append(max(hl, abs(hi_arr[i] - pc), abs(lo_arr[i] - pc)))
    atrs: list[float | None] = [None] * n
    win_sum = sum(trs[:period])
    atrs[period - 1] = None if bidx.has_internal_gap(0, period) else (win_sum / period)
    for i in range(period, n):
        win_sum += trs[i] - trs[i - period]
        if bidx.has_internal_gap(i + 1 - period, i + 1):
            atrs[i] = None
        else:
            atrs[i] = win_sum / period
    return atrs


def favorable_adverse(side: int, ref_price: float, hi: float, lo: float) -> tuple[float, float]:
    """Return direction-normalized (max_favorable >= 0, max_adverse <= 0) relative to ref_price."""
    if side > 0:
        return max(0.0, (hi - ref_price) / ref_price), min(0.0, (lo - ref_price) / ref_price)
    return max(0.0, (ref_price - lo) / ref_price), min(0.0, (ref_price - hi) / ref_price)


def signed_move(side: int, ref_price: float, target_price: float) -> float:
    return side * (target_price - ref_price) / ref_price


def compute_post_exit_horizons(
    losers: list[TradeRecord],
    bars_by_domain: dict[str, BarSeries] | dict[str, BarIndex],
    horizons_hours: list[float],
    tp1_pct: float,
) -> dict[str, Any]:
    """Multi-horizon direction-normalized post-exit trajectory across all losing trades.

    P0-10: Never back-solves missing exit_price from net return. Entry-relative trajectory is always
    computed when bar coverage is full; exit-relative metrics only use explicit positive exit_price.
    """
    idx_map: dict[str, BarIndex] = {dom: _ensure_index(b) for dom, b in bars_by_domain.items()}
    out: dict[str, Any] = {}
    total_losers = len(losers)
    for h in horizons_hours:
        hkey = f"{h:g}h"
        h_ns = int(round(h * 3600.0 * NS_PER_SEC))
        checked = 0
        truncated = 0
        internal_gap = 0
        partial_boundary = 0
        full_contained = 0
        from_entry_favs: list[float] = []
        from_exit_favs: list[float] = []
        from_exit_advs: list[float] = []
        rebound_above_entry = 0
        rebound_to_tp1 = 0
        continued_adverse = 0
        exit_px_checked = 0
        missing_exit_px = 0

        for t in losers:
            bidx = idx_map.get(t.domain)
            if bidx is None:
                continue
            wres = bidx.query_window(t.exit_ns, t.exit_ns + h_ns, require_full_coverage=True)
            if wres.hi is None or wres.lo is None:
                if wres.status in ("left_truncated", "right_truncated"):
                    truncated += 1
                elif wres.status == "internal_gap":
                    internal_gap += 1
                continue
            checked += 1
            if wres.boundary_precision == "partial_boundary":
                partial_boundary += 1
            else:
                full_contained += 1

            best_px = wres.hi if t.side > 0 else wres.lo
            worst_px = wres.lo if t.side > 0 else wres.hi
            best_vs_entry = signed_move(t.side, t.entry_price, best_px)
            from_entry_favs.append(best_vs_entry)
            if best_vs_entry > 0.0:
                rebound_above_entry += 1
            if best_vs_entry >= tp1_pct:
                rebound_to_tp1 += 1

            if t.exit_price is not None and t.exit_price > 0.0:
                exit_px_checked += 1
                best_vs_exit = signed_move(t.side, t.exit_price, best_px)
                worst_vs_exit = signed_move(t.side, t.exit_price, worst_px)
                from_exit_favs.append(best_vs_exit)
                from_exit_advs.append(worst_vs_exit)
                if best_vs_entry <= 0.0 and worst_vs_exit < 0.0:
                    continued_adverse += 1
            else:
                missing_exit_px += 1

        out[hkey] = {
            "checked_losers": checked,
            "truncated_losers": truncated,
            "internal_gap_losers": internal_gap,
            "boundary_precision_counts": {
                "full_contained": full_contained,
                "partial_boundary": partial_boundary,
            },
            "coverage_rate": round(checked / total_losers, 4) if total_losers > 0 else 0.0,
            "exit_price_checked_losers": exit_px_checked,
            "missing_exit_price_losers": missing_exit_px,
            "rebound_above_entry_rate": round(rebound_above_entry / checked, 4) if checked > 0 else None,
            "rebound_to_tp1_rate": round(rebound_to_tp1 / checked, 4) if checked > 0 else None,
            "continued_adverse_rate": round(continued_adverse / exit_px_checked, 4) if exit_px_checked > 0 else None,
            "median_best_vs_entry_pct": round((quantile(from_entry_favs, 0.5) or 0.0) * 100.0, 3) if checked > 0 else None,
            "median_best_vs_exit_pct": round((quantile(from_exit_favs, 0.5) or 0.0) * 100.0, 3) if exit_px_checked > 0 else None,
            "median_worst_vs_exit_pct": round((quantile(from_exit_advs, 0.5) or 0.0) * 100.0, 3) if exit_px_checked > 0 else None,
        }
    return out
