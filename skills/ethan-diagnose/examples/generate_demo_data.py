"""Deterministic synthetic dataset generator for ethan-diagnose examples (seed=42).

Generates two domains (`asset_primary` and `asset_secondary`) with:
- 240 closed trades across 3 generic rules (`trend_breakout`, `pullback_entry`, `band_reversion`)
- Planted wick-sweep anchor stops (~58% bar-close reclaim)
- Planted adverse entry rule (`band_reversion` with Edge Ratio < 1.0)
- Planted reverse whipsaw pairs (`trend_breakout -> band_reversion`)
- Planted replicated pre-entry feature (`dist_ma20_atr`) + pure noise feature (`noise_feature`)
- Single source of truth: all 1h anchor bars are strictly aggregated from final 15m fine bars,
  guaranteeing 0 < low <= min(open, close) <= max(open, close) <= high everywhere.
"""

from __future__ import annotations

import csv
import math
import random
from datetime import datetime, timezone
from pathlib import Path


def _iso(ts_sec: int) -> str:
    return datetime.fromtimestamp(ts_sec, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _valid_bar(ts: int, o: float, hi: float, lo: float, cl: float) -> tuple[int, float, float, float, float]:
    o = max(1.0, o)
    cl = max(1.0, cl)
    hi = max(hi, o, cl)
    lo = max(0.5, min(lo, o, cl))
    return (ts, o, hi, lo, cl)


def generate(out_dir: Path, seed: int = 42) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    base_ts = int(datetime(2025, 1, 1, 0, 0, tzinfo=timezone.utc).timestamp())

    fine_rows: list[dict[str, object]] = []
    anchor_rows: list[dict[str, object]] = []
    trade_rows: list[dict[str, object]] = []
    feat_rows: list[dict[str, object]] = []

    tid_counter = 1
    for dom_idx, dom in enumerate(("asset_primary", "asset_secondary")):
        n_hours = 1600
        price = 100.0 if dom_idx == 0 else 50.0
        fine_by_hour: dict[int, list[tuple[int, float, float, float, float]]] = {}
        for h in range(n_hours):
            h_ts = base_ts + h * 3600
            flist: list[tuple[int, float, float, float, float]] = []
            for q in range(4):
                f_ts = h_ts + q * 900
                o = price
                drift = rng.gauss(0.0, 0.0045)
                c = max(5.0, o * (1.0 + drift))
                wick_up = abs(rng.gauss(0.0, 0.003))
                wick_dn = abs(rng.gauss(0.0, 0.003))
                hi = max(o, c) * (1.0 + wick_up)
                lo = min(o, c) * (1.0 - wick_dn)
                flist.append(_valid_bar(f_ts, o, hi, lo, c))
                price = c
            fine_by_hour[h] = flist

        # Plant 120 trades per domain spaced across hours 30..1540
        n_trades = 120
        h_cursor = 30
        forced_next_rule: str | None = None
        forced_next_side: int | None = None

        for k in range(n_trades):
            if h_cursor >= n_hours - 60:
                break
            if forced_next_rule is not None:
                rule = forced_next_rule
                forced_next_rule = None
            else:
                rule = ("trend_breakout", "pullback_entry", "band_reversion")[k % 3]
            if forced_next_side is not None:
                side = forced_next_side
                forced_next_side = None
            else:
                side = 1 if (k % 2 == 0) else -1

            entry_h = h_cursor
            entry_ts = base_ts + entry_h * 3600
            entry_p = fine_by_hour[entry_h][0][1]

            # Causal features at entry_ts - 3600 (last closed bar)
            dist_ma20 = rng.gauss(0.0, 1.0)
            trend_str = rng.gauss(0.0, 1.0)
            vol_reg = abs(rng.gauss(1.0, 0.3))
            noise_f = rng.gauss(0.0, 1.0)

            # Determine win/loss with planted positive edge for dist_ma20 > 0
            logit = 0.15 + 1.15 * dist_ma20 + 0.15 * trend_str + (-0.45 if rule == "band_reversion" else 0.15)
            p_win = 1.0 / (1.0 + math.exp(-logit))
            is_win = rng.random() < p_win
            dur_h = rng.randint(3, 10)
            exit_h = min(n_hours - 30, entry_h + dur_h)
            exit_ts = base_ts + exit_h * 3600

            stop_p = ""
            tp_reached = False
            if is_win:
                ret = round(rng.uniform(0.012, 0.045), 5)
                exit_reason = "trailing_tp"
                tp_reached = True
                # Nudge 15m fine bars favorably while keeping OHLC strictly valid
                for hh in range(entry_h, exit_h):
                    f_ts, o, hi, lo, cl = fine_by_hour[hh][1]
                    if side > 0:
                        target_hi = entry_p * (1.0 + ret * 1.15)
                        hi = max(hi, target_hi)
                        cl = max(cl, entry_p * (1.0 + ret * 0.7))
                    else:
                        target_lo = max(1.0, entry_p * (1.0 - ret * 1.15))
                        lo = min(lo, target_lo)
                        cl = max(1.0, min(cl, entry_p * (1.0 - ret * 0.7)))
                    fine_by_hour[hh][1] = _valid_bar(f_ts, o, hi, lo, cl)
            else:
                r_draw = rng.random()
                if rule == "band_reversion" and r_draw < 0.65:
                    exit_reason = "anchor_stop"
                    ret = round(-rng.uniform(0.010, 0.024), 5)
                    stop_lvl = max(1.0, entry_p * (1.0 + side * ret))
                    stop_p = f"{stop_lvl:.4f}"
                    reclaim = rng.random() < 0.58
                    # Exit intrabar at +15m (bar Q1 of exit_h); Q1 touches stop, Q3 sets 1h anchor close
                    ts1, o1, hi1, lo1, cl1 = fine_by_hour[exit_h][1]
                    ts3, o3, hi3, lo3, cl3 = fine_by_hour[exit_h][3]
                    if side > 0:
                        lo1 = min(lo1, stop_lvl * 0.996)
                        cl3 = stop_lvl * (1.006 if reclaim else 0.992)
                        hi3 = max(hi3, cl3 * 1.003)
                    else:
                        hi1 = max(hi1, stop_lvl * 1.004)
                        cl3 = max(1.0, stop_lvl * (0.994 if reclaim else 1.008))
                        lo3 = max(0.5, min(lo3, cl3 * 0.997))
                    fine_by_hour[exit_h][1] = _valid_bar(ts1, o1, hi1, lo1, cl1)
                    fine_by_hour[exit_h][3] = _valid_bar(ts3, o3, hi3, lo3, cl3)
                    exit_ts = base_ts + exit_h * 3600 + 900
                elif r_draw < 0.35:
                    exit_reason = "reverse_exit"
                    ret = round(-rng.uniform(0.008, 0.022), 5)
                else:
                    exit_reason = "stop_loss"
                    ret = round(-rng.uniform(0.012, 0.032), 5)
                    # Plant adverse move on 15m bars (especially for band_reversion) with valid OHLC
                    for hh in range(entry_h, min(n_hours - 1, entry_h + 12)):
                        for q in range(4):
                            f_ts, o, hi, lo, cl = fine_by_hour[hh][q]
                            if side > 0:
                                cap = entry_p * 1.003
                                o = min(o, cap)
                                cl = min(cl, cap)
                                hi = min(max(hi, o, cl), cap)
                                lo = max(1.0, min(lo, o, cl, entry_p * (1.0 + ret * 1.4)))
                            else:
                                flr = entry_p * 0.997
                                o = max(o, flr)
                                cl = max(cl, flr)
                                lo = max(min(lo, o, cl), flr)
                                hi = max(hi, o, cl, entry_p * (1.0 - ret * 1.4))
                            fine_by_hour[hh][q] = _valid_bar(f_ts, o, hi, lo, cl)

            tid = f"T{tid_counter:04d}"
            tid_counter += 1
            trade_rows.append(
                {
                    "trade_id": tid,
                    "domain": dom,
                    "entry_ts": _iso(entry_ts),
                    "exit_ts": _iso(exit_ts),
                    "side": "long" if side > 0 else "short",
                    "entry_price": f"{entry_p:.4f}",
                    "return": f"{ret:.6f}",
                    "rule": rule,
                    "exit_reason": exit_reason,
                    "tp_reached": "true" if tp_reached else "false",
                    "stop_price": stop_p,
                }
            )
            feat_rows.append(
                {
                    "trade_id": tid,
                    "domain": dom,
                    "feature_ts": _iso(entry_ts - 3600),
                    "dist_ma20_atr": f"{dist_ma20:.4f}",
                    "trend_strength": f"{trend_str:.4f}",
                    "vol_regime": f"{vol_reg:.4f}",
                    "noise_feature": f"{noise_f:.4f}",
                }
            )
            # If reverse_exit on trend_breakout, pair next trade as opposite-side band_reversion
            if exit_reason == "reverse_exit":
                h_cursor = exit_h
                forced_next_side = -side
                if rule == "trend_breakout":
                    forced_next_rule = "band_reversion"
            else:
                h_cursor = exit_h + rng.randint(2, 6)

        # Strictly aggregate 1h anchor bars from final 15m fine bars (guaranteed consistent & valid OHLC)
        for h in range(n_hours):
            flist = fine_by_hour[h]
            h_ts = flist[0][0]
            h_open = flist[0][1]
            h_hi = max(b[2] for b in flist)
            h_lo = min(b[3] for b in flist)
            h_cl = flist[-1][4]
            anchor_rows.append(
                {
                    "domain": dom,
                    "ts": _iso(h_ts),
                    "open": f"{h_open:.4f}",
                    "high": f"{h_hi:.4f}",
                    "low": f"{h_lo:.4f}",
                    "close": f"{h_cl:.4f}",
                }
            )
            for f_ts, fo, fhi, flo, fcl in flist:
                fine_rows.append(
                    {
                        "domain": dom,
                        "ts": _iso(f_ts),
                        "open": f"{fo:.4f}",
                        "high": f"{fhi:.4f}",
                        "low": f"{flo:.4f}",
                        "close": f"{fcl:.4f}",
                    }
                )

    def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    _write_csv(out_dir / "trades.csv", trade_rows)
    _write_csv(out_dir / "bars_fine.csv", fine_rows)
    _write_csv(out_dir / "bars_anchor.csv", anchor_rows)
    _write_csv(out_dir / "features.csv", feat_rows)
    print(f"Generated {len(trade_rows)} trades, {len(anchor_rows)} anchor bars, {len(fine_rows)} fine bars in {out_dir}")


if __name__ == "__main__":
    generate(Path(__file__).resolve().parent / "data")
