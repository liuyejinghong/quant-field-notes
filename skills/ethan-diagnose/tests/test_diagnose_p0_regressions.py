"""Deterministic regression tests covering all 18 P0 fixes (P0-01..P0-18), demo invariants, CLI hygiene, and namespace isolation."""

from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ethan_diagnose.config_schema import (  # noqa: E402
    ConfigError,
    _ANALYSIS_DEFAULTS,
    _THRESHOLD_DEFAULTS,
    load_and_validate_config,
)
from ethan_diagnose.io_loaders import (  # noqa: E402
    BarSeries,
    FeatureTable,
    TradeRecord,
    load_features,
    load_ohlcv,
    load_trades,
)
from ethan_diagnose.module_meta import run_meta_labeling  # noqa: E402
from ethan_diagnose.modules_accounting import (  # noqa: E402
    run_economics_breakdown,
    run_hygiene_filter,
    run_reference_reconciliation,
)
from ethan_diagnose.modules_price import (  # noqa: E402
    run_edge_ratio,
    run_mae_mfe_taxonomy,
    run_wick_sweep_audit,
)
from ethan_diagnose.modules_regime import derive_standard_features  # noqa: E402
from ethan_diagnose.modules_sequence import (  # noqa: E402
    run_loss_clustering,
    run_whipsaw_attribution,
)
from ethan_diagnose.records import LoaderError  # noqa: E402
from ethan_diagnose.reporting import render_markdown  # noqa: E402
from ethan_diagnose.time_utils import parse_timestamp_ns  # noqa: E402
from ethan_diagnose.windows import BarIndex, compute_post_exit_horizons, window_hi_lo_query  # noqa: E402
from trade_autopsy import main, run_autopsy  # noqa: E402


def _tr(
    tid: str,
    entry_ts: float,
    exit_ts: float,
    *,
    side: int = 1,
    entry_price: float = 100.0,
    ret: float = -0.01,
    domain: str = "ETH",
    rule: str = "r1",
    exit_reason: str = "stop_loss",
    **kw,
) -> TradeRecord:
    return TradeRecord(
        trade_id=tid,
        domain=domain,
        entry_ts=entry_ts,
        exit_ts=exit_ts,
        side=side,
        entry_price=entry_price,
        ret=ret,
        rule=rule,
        exit_reason=exit_reason,
        tp_reached=kw.get("tp_reached"),
        stop_price=kw.get("stop_price"),
        exit_price=kw.get("exit_price"),
        mae=kw.get("mae"),
        mfe=kw.get("mfe"),
        gross_ret=kw.get("gross_ret"),
        fee_ret=kw.get("fee_ret"),
        funding_ret=kw.get("funding_ret"),
        pnl_amount=kw.get("pnl_amount"),
        gross_amount=kw.get("gross_amount"),
        fee_amount=kw.get("fee_amount"),
        funding_amount=kw.get("funding_amount"),
        notional=kw.get("notional"),
        leverage=kw.get("leverage"),
        metadata=kw.get("metadata", {}),
        entry_ts_ns=kw.get("entry_ts_ns"),
        exit_ts_ns=kw.get("exit_ts_ns"),
        return_basis=kw.get("return_basis", "notional_net"),
        pnl_currency=kw.get("pnl_currency"),
        exit_reason_provided=kw.get("exit_reason_provided"),
        fee_col_provided=kw.get("fee_col_provided", False),
        funding_col_provided=kw.get("funding_col_provided", False),
    )


class TestP0Regressions(unittest.TestCase):
    def test_namespace_isolation_only_cli_at_scripts_root(self) -> None:
        top_py = sorted(p.name for p in SCRIPTS_DIR.glob("*.py"))
        self.assertEqual(top_py, ["trade_autopsy.py"])
        self.assertTrue((SCRIPTS_DIR / "ethan_diagnose" / "__init__.py").is_file())
        self.assertTrue((SCRIPTS_DIR / "ethan_diagnose" / "records.py").is_file())

    def test_p0_01_explicit_column_mapping_typos_and_non_string_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "trades.csv").write_text(
                "trade_id,symbol,entry_ts,exit_ts,side,entry_price,return,exit_reason\n"
                "T1,ETH,2025-01-01T00:00:00Z,2025-01-01T01:00:00Z,long,100,-0.01,stop_loss\n",
                encoding="utf-8",
            )
            (p / "bars.csv").write_text(
                "symbol,ts,open,high,low,close\n"
                "ETH,2025-01-01T00:00:00Z,100,101,99,100.5\n",
                encoding="utf-8",
            )
            # Misspelled domain_col on trades -> LoaderError (NOT silent fallback to primary)
            with self.assertRaises(LoaderError):
                load_trades({"file": "trades.csv", "domain_col": "symobl"}, p)
            # Misspelled exit_reason_col on trades -> LoaderError
            with self.assertRaises(LoaderError):
                load_trades({"file": "trades.csv", "exit_reason_col": "exit_rsn"}, p)
            # Misspelled stop_price_col on trades -> LoaderError
            with self.assertRaises(LoaderError):
                load_trades({"file": "trades.csv", "stop_price_col": "sl_px"}, p)
            # Misspelled domain_col on OHLCV -> LoaderError
            with self.assertRaises(LoaderError):
                load_ohlcv({"file": "bars.csv", "domain_col": "symobl"}, p, "inputs.ohlcv_anchor")
            # Non-string file path in config -> ConfigError
            cfg_bad = p / "bad.toml"
            cfg_bad.write_text('[project]\nname="x"\n[inputs.trades]\nfile = 123\n', encoding="utf-8")
            with self.assertRaises(ConfigError):
                load_and_validate_config(cfg_bad)
            # Non-string column mapping in config -> ConfigError
            cfg_bad_col = p / "bad_col.toml"
            cfg_bad_col.write_text(
                '[project]\nname="x"\n[inputs.trades]\nfile = "trades.csv"\ndomain_col = 42\n',
                encoding="utf-8",
            )
            with self.assertRaises(ConfigError):
                load_and_validate_config(cfg_bad_col)

    def test_p0_02_nanosecond_precision_strict_causality_and_naive_timezone(self) -> None:
        # 1. Unix nanosecond precision preserved without float truncation
        ns_entry = 1735689600_000_000_000
        ns_future_1ns = 1735689600_000_000_001
        self.assertEqual(parse_timestamp_ns(ns_entry, "t", 1), ns_entry)
        self.assertEqual(parse_timestamp_ns(str(ns_future_1ns), "t", 1), ns_future_1ns)
        self.assertGreater(parse_timestamp_ns(str(ns_future_1ns), "t", 1), parse_timestamp_ns(str(ns_entry), "t", 1))

        # 2. Strict causality gate rejects feature_ts 1ns after entry_ts (no +1e-6 future grace!)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "t.csv").write_text(
                f"trade_id,entry_ts,exit_ts,side,entry_price,return\n"
                f"T1,{ns_entry},{ns_entry + 3600_000_000_000},long,100,-0.01\n",
                encoding="utf-8",
            )
            (p / "f.csv").write_text(
                f"trade_id,feature_ts,f1\n"
                f"T1,{ns_future_1ns},0.5\n",
                encoding="utf-8",
            )
            trades = load_trades({"file": "t.csv", "timestamp_unit": "ns"}, p)
            with self.assertRaises(LoaderError):
                load_features({"file": "f.csv", "feature_ts_col": "feature_ts", "timestamp_unit": "ns"}, p, trades)

            # 3. Naive ISO timestamp rejected when naive_timezone = "reject", and shifted properly with "+08:00"
            (p / "naive.csv").write_text(
                "trade_id,entry_ts,exit_ts,side,entry_price,return\n"
                "T1,2025-01-01T09:00:00,2025-01-01T10:00:00,long,100,-0.01\n",
                encoding="utf-8",
            )
            with self.assertRaises(LoaderError):
                load_trades({"file": "naive.csv", "naive_timezone": "reject"}, p)

            # 09:00+08:00 is 01:00Z -> feature at 02:00Z MUST be rejected as future leak!
            t_utc8 = load_trades({"file": "naive.csv", "naive_timezone": "+08:00"}, p)
            (p / "f_utc.csv").write_text(
                "trade_id,feature_ts,f1\nT1,2025-01-01T02:00:00Z,1.0\n",
                encoding="utf-8",
            )
            with self.assertRaises(LoaderError):
                load_features({"file": "f_utc.csv", "feature_ts_col": "feature_ts"}, p, t_utc8)

    def test_p0_03_accounting_conservation_and_ambiguous_fee_unit(self) -> None:
        # Counterexample: gross=10, signed fee=-1 misloaded under cost_positive -> +1 -> expected net=11 != 9!
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "bad_sign.csv").write_text(
                "trade_id,entry_ts,exit_ts,side,entry_price,return,gross_pnl,fee,funding,net_pnl,notional\n"
                "T1,2025-01-01T00:00:00Z,2025-01-01T01:00:00Z,long,100,0.009,10.0,-1.0,0.0,9.0,1000.0\n",
                encoding="utf-8",
            )
            # Omitting fee_unit when notional_col is present MUST fail closed (no silent guess to 'amount')
            with self.assertRaises(LoaderError):
                load_trades(
                    {
                        "file": "bad_sign.csv",
                        "gross_amount_col": "gross_pnl",
                        "fee_col": "fee",
                        "fee_sign": "cost_positive",
                        "pnl_amount_col": "net_pnl",
                        "notional_col": "notional",
                    },
                    p,
                )

            trades = load_trades(
                {
                    "file": "bad_sign.csv",
                    "gross_amount_col": "gross_pnl",
                    "fee_col": "fee",
                    "fee_unit": "amount",
                    "fee_sign": "cost_positive",
                    "funding_col": "funding",
                    "funding_unit": "amount",
                    "funding_sign": "signed",
                    "pnl_amount_col": "net_pnl",
                    "notional_col": "notional",
                },
                p,
            )
            eco = run_economics_breakdown(trades, _ANALYSIS_DEFAULTS)
            cons = eco["accounting_conservation"]
            self.assertEqual(cons["checked_count"], 1)
            self.assertEqual(cons["mismatch_count"], 1)
            self.assertAlmostEqual(cons["max_abs_residual"], 2.0, places=4)
            self.assertIn("primary:T1", cons["mismatch_trade_ids"])
            self.assertEqual(eco["status"], "warning")

    def test_p0_04_partial_pnl_amount_coverage_never_presented_as_full_net_pnl(self) -> None:
        trades = [_tr(f"W{i}", i * 3600, (i + 1) * 3600, ret=0.05, pnl_amount=50.0) for i in range(10)]
        trades += [_tr(f"L{i}", (10 + i) * 3600, (11 + i) * 3600, ret=-0.02, pnl_amount=None) for i in range(90)]
        eco = run_economics_breakdown(trades, _ANALYSIS_DEFAULTS)
        ac = eco["amount_components"]
        self.assertFalse(ac["available"])
        self.assertTrue(ac["partial_available"])
        self.assertIsNone(ac["net_sum"])
        self.assertAlmostEqual(ac["known_net_sum"], 500.0, places=2)
        self.assertEqual(ac["known_count"], 10)
        self.assertEqual(ac["missing_count"], 90)
        self.assertAlmostEqual(ac["coverage"], 0.10, places=4)

        # Hygiene summary also omits full sum_pnl_amount on partial coverage
        _, hyg = run_hygiene_filter(trades, {"exclude_if": []})
        self.assertNotIn("sum_pnl_amount", hyg["included_pnl"])
        self.assertAlmostEqual(hyg["included_pnl"]["known_pnl_sum"], 500.0, places=2)

        # Markdown report must NOT claim "+500" as full realized net PnL
        fake_report = {
            "tool": "ethan-diagnose",
            "version": "0.2.1",
            "generated_at_utc": "2025-01-01T00:00:00Z",
            "project": {"name": "partial", "raw_trades": 100, "excluded_trades": 0, "total_trades": 100, "losing_trades": 90, "net_ret_pct": -130.0, "gross_loss_pct": -180.0, "domains": ["ETH"]},
            "accounting": {"hygiene": hyg, "economics": eco, "reconciliation": {"status": "unavailable"}},
            "modules": {
                "module1_mae_mfe_taxonomy": {"status": "unavailable", "reason": "none"},
                "module2_edge_ratio": {"status": "unavailable", "reason": "none"},
                "module3_wick_sweep_audit": {"status": "unavailable", "reason": "none"},
                "module4_loss_clustering": {"status": "unavailable", "reason": "none"},
                "module5_whipsaw_attribution": {"status": "unavailable", "reason": "none"},
                "module6_meta_labeling": {"status": "unavailable", "reason": "none"},
            },
            "regime_and_periods": {"status": "unavailable"},
        }
        md_zh = render_markdown(fake_report, lang="zh")
        self.assertNotIn("实际净损益 `+500.00`", md_zh)
        self.assertIn("部分金额覆盖", md_zh)
        self.assertIn("10.0%", md_zh)

    def test_p0_05_notional_sizing_drag_guards_currency_and_return_basis(self) -> None:
        # Counterexample 1: margin return (2%) vs notional return (10/1000 = 1%) -> MUST NOT report -100 bps sizing drag
        margin_trades = [
            _tr("T1", 0, 3600, ret=0.02, pnl_amount=10.0, notional=1000.0, return_basis="margin_net"),
            _tr("T2", 3600, 7200, ret=0.02, pnl_amount=10.0, notional=1000.0, return_basis="margin_net"),
        ]
        eco_m = run_economics_breakdown(margin_trades, _ANALYSIS_DEFAULTS)
        self.assertFalse(eco_m["notional_vs_equal_weight"]["available"])
        self.assertEqual(eco_m["notional_vs_equal_weight"]["reason"], "incompatible_return_basis")

        # Undeclared margin return still caught by per-trade pnl/notional vs ret mismatch
        undecl_margin = [
            _tr("T1", 0, 3600, ret=0.02, pnl_amount=10.0, notional=1000.0),
            _tr("T2", 3600, 7200, ret=0.02, pnl_amount=10.0, notional=1000.0),
        ]
        eco_u = run_economics_breakdown(undecl_margin, _ANALYSIS_DEFAULTS)
        self.assertFalse(eco_u["notional_vs_equal_weight"]["available"])
        self.assertEqual(eco_u["notional_vs_equal_weight"]["reason"], "return_basis_mismatch_with_pnl_over_notional")
        self.assertEqual(eco_u["status"], "warning")

        # Counterexample 2: mixed currencies (BTC and USDT) -> disabled sizing drag & no summed net_sum
        mixed_curr = [
            _tr("B1", 0, 3600, ret=0.01, pnl_amount=0.1, notional=10.0, pnl_currency="BTC"),
            _tr("U1", 3600, 7200, ret=0.01, pnl_amount=100.0, notional=10000.0, pnl_currency="USDT"),
        ]
        eco_c = run_economics_breakdown(mixed_curr, _ANALYSIS_DEFAULTS)
        self.assertFalse(eco_c["notional_vs_equal_weight"]["available"])
        self.assertEqual(eco_c["notional_vs_equal_weight"]["reason"], "mixed_pnl_currencies")
        self.assertTrue(eco_c["amount_components"]["mixed_currencies"])
        self.assertIsNone(eco_c["amount_components"]["net_sum"])
        self.assertIn("BTC", eco_c["amount_components"]["by_currency"])
        self.assertIn("USDT", eco_c["amount_components"]["by_currency"])

    def test_p0_06_33x33_exact_mcmf_and_explicit_approximate_mode(self) -> None:
        # 33x33 identical timestamp & price trades -> MUST match ALL 33 pairs (previously matched 32 due to top-16 pruning!)
        live = [_tr(f"L{i:02d}", 10000.0, 13600.0, side=1, entry_price=100.0, ret=0.01) for i in range(33)]
        ref = [_tr(f"R{i:02d}", 10000.0, 13600.0, side=1, entry_price=100.0, ret=0.01) for i in range(33)]
        rec, matched_ids = run_reference_reconciliation(live, ref, {"entry_window_seconds": 60.0})
        self.assertEqual(rec["matched_count"], 33)
        self.assertEqual(len(matched_ids), 33)
        self.assertEqual(rec["matching_solver"], "exact_mcmf")
        self.assertEqual(rec["matching_edge_stats"]["original_edges"], 33 * 33)
        self.assertEqual(rec["matching_edge_stats"]["retained_edges"], 33 * 33)

        # When max_component_edges forces pruning, solver_mode explicitly reports approximate_pruned
        rec_approx, _ = run_reference_reconciliation(
            live, ref, {"entry_window_seconds": 60.0, "max_component_edges": 1000}
        )
        self.assertEqual(rec_approx["matching_solver"], "approximate_pruned")
        self.assertLess(
            rec_approx["matching_edge_stats"]["retained_edges"],
            rec_approx["matching_edge_stats"]["original_edges"],
        )

    def test_p0_07_non_aligned_bar_boundary_prevents_pre_entry_spike_contamination(self) -> None:
        # 1h bar 10:00..11:00 has pre-entry spike high=110 at 10:05; trade enters 10:45, exits 10:55 at entry_price=100
        for conv, ts_vals in (("bar_open", [36000.0]), ("bar_close", [39600.0])):
            bars = {
                "ETH": BarSeries(
                    domain="ETH",
                    ts_convention=conv,
                    bar_seconds=3600.0,
                    ts=ts_vals,
                    open=[100.0],
                    high=[110.0],
                    low=[99.0],
                    close=[100.2],
                )
            }
            wres = window_hi_lo_query(
                bars["ETH"], 38700.0, 39300.0, require_full_coverage=True, require_exact_boundary=True
            )
            self.assertEqual(wres.status, "partial_boundary")
            self.assertEqual(wres.boundary_precision, "partial_boundary")
            self.assertIsNone(wres.hi)

            # Strict M1 refuses to classify pre-entry spike as confirmed holding-period MFE
            t = _tr("T1", 38700.0, 39300.0, side=1, entry_price=100.0, ret=-0.005)
            m1 = run_mae_mfe_taxonomy([t], bars, set(), _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
            self.assertEqual(m1["status"], "unavailable")
            self.assertEqual(m1["excluded_by_window_status"]["partial_boundary"], 1)
            self.assertEqual(m1["boundary_precision_counts"]["partial_boundary"], 1)

    def test_p0_08_internal_bar_gap_detected_in_o1_and_blocks_fake_ok(self) -> None:
        # 1h bars [0, 7200] -> missing [3600, 7200] bar in the middle! Querying [0, 10800] MUST report internal_gap!
        bars = BarSeries(
            domain="ETH",
            ts_convention="bar_open",
            bar_seconds=3600.0,
            ts=[0.0, 7200.0],
            open=[100.0, 100.0],
            high=[101.0, 102.0],
            low=[99.0, 98.0],
            close=[100.0, 101.0],
        )
        bidx = BarIndex(bars)
        wres = bidx.query_window(0, 10800 * 1_000_000_000, require_full_coverage=True)
        self.assertEqual(wres.status, "internal_gap")
        self.assertIsNone(wres.hi)

        # M2 must count this as internal_gap, NOT valid 3h E-Ratio
        t = _tr("G1", 0.0, 3600.0, ret=-0.01)
        m2 = run_edge_ratio([t], {"ETH": bars}, {"ETH": bars}, {**_ANALYSIS_DEFAULTS, "edge_horizons_hours": [3.0]}, _THRESHOLD_DEFAULTS)
        self.assertEqual(m2["status"], "unavailable")
        self.assertEqual(m2["internal_gap_by_horizon"]["3h"], 1)

    def test_p0_09_strict_ohlc_validation_duplicate_conflict_and_demo_bar_consistency(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            # close > high MUST fail
            (p / "bad_ohlc.csv").write_text(
                "ts,open,high,low,close\n2025-01-01T00:00:00Z,87.5,92.6,87.3,93.0\n",
                encoding="utf-8",
            )
            with self.assertRaises(LoaderError):
                load_ohlcv({"file": "bad_ohlc.csv"}, p, "inputs.ohlcv_anchor")

            # Conflicting duplicate timestamp MUST fail
            (p / "dup_conflict.csv").write_text(
                "ts,open,high,low,close\n"
                "2025-01-01T00:00:00Z,100,101,99,100.5\n"
                "2025-01-01T00:00:00Z,100,102,99,101.0\n",
                encoding="utf-8",
            )
            with self.assertRaises(LoaderError):
                load_ohlcv({"file": "dup_conflict.csv"}, p, "inputs.ohlcv_anchor")

            # Exact duplicate timestamp deduplicates cleanly
            (p / "dup_exact.csv").write_text(
                "ts,open,high,low,close\n"
                "2025-01-01T00:00:00Z,100,101,99,100.5\n"
                "2025-01-01T00:00:00Z,100,101,99,100.5\n",
                encoding="utf-8",
            )
            ok_bars = load_ohlcv({"file": "dup_exact.csv"}, p, "inputs.ohlcv_anchor")
            self.assertEqual(len(ok_bars["primary"].ts), 1)

            # Non-positive exit_price or stop_price MUST fail
            (p / "bad_px.csv").write_text(
                "trade_id,entry_ts,exit_ts,side,entry_price,return,exit_price\n"
                "T1,2025-01-01T00:00:00Z,2025-01-01T01:00:00Z,long,100,-0.01,-5\n",
                encoding="utf-8",
            )
            with self.assertRaises(LoaderError):
                load_trades({"file": "bad_px.csv", "exit_price_col": "exit_price"}, p)

        # Verify regenerated demo CSVs satisfy strict OHLC AND exact 15m -> 1h aggregation
        demo_dir = REPO_ROOT / "examples" / "data"
        fine_bars = load_ohlcv({"file": "bars_fine.csv", "domain_col": "domain", "bar_seconds": 900}, demo_dir, "demo_fine")
        anchor_bars = load_ohlcv({"file": "bars_anchor.csv", "domain_col": "domain", "bar_seconds": 3600}, demo_dir, "demo_anchor")
        for dom in ("asset_primary", "asset_secondary"):
            fb = fine_bars[dom]
            ab = anchor_bars[dom]
            self.assertEqual(len(fb.ts), len(ab.ts) * 4)
            for h in range(len(ab.ts)):
                f0, f1, f2, f3 = 4 * h, 4 * h + 1, 4 * h + 2, 4 * h + 3
                self.assertAlmostEqual(ab.open[h], fb.open[f0], places=4)
                self.assertAlmostEqual(ab.high[h], max(fb.high[f0], fb.high[f1], fb.high[f2], fb.high[f3]), places=4)
                self.assertAlmostEqual(ab.low[h], min(fb.low[f0], fb.low[f1], fb.low[f2], fb.low[f3]), places=4)
                self.assertAlmostEqual(ab.close[h], fb.close[f3], places=4)

    def test_p0_10_p0_11_m3_no_net_return_price_inversion_untouched_stop_and_full_coverage_rebound(self) -> None:
        # 1. Trade with stop_price=95 NOT touched by bar (low=98), exit_reason=reverse_exit -> excluded from sweep candidates!
        untouched = _tr("U1", 0.0, 4500.0, side=1, entry_price=100.0, ret=-0.01, exit_reason="reverse_exit", stop_price=95.0, exit_price=99.0)
        # 2. Trade with anchor_stop but NO stop_price and NO exit_price -> NOT back-solved from net return!
        no_px = _tr("NP1", 0.0, 4500.0, side=1, entry_price=100.0, ret=-0.022, exit_reason="anchor_stop", stop_price=None, exit_price=None)
        abars = {
            "ETH": BarSeries(
                domain="ETH",
                ts_convention="bar_open",
                bar_seconds=3600.0,
                ts=[0.0, 3600.0, 7200.0],
                open=[100.0, 99.0, 99.0],
                high=[100.5, 99.5, 102.0],
                low=[99.0, 98.0, 98.8],
                close=[99.0, 98.5, 101.8],
            )
        }
        m3_u, _ = run_wick_sweep_audit([untouched], abars, abars, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        self.assertEqual(m3_u["status"], "unavailable")
        self.assertEqual(m3_u["untouched_stop_price_excluded"], 1)

        m3_np, _ = run_wick_sweep_audit([no_px], abars, abars, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        self.assertEqual(m3_np["status"], "unavailable")
        self.assertEqual(m3_np["missing_stop_level_count"], 1)

        # 3. Post-exit horizons without exit_price must NOT fabricate exit_price
        pe = compute_post_exit_horizons([no_px], abars, [1.0], tp1_pct=0.015)
        self.assertEqual(pe["1h"]["checked_losers"], 1)
        self.assertEqual(pe["1h"]["exit_price_checked_losers"], 0)
        self.assertIsNone(pe["1h"]["median_best_vs_exit_pct"])
        self.assertIsNotNone(pe["1h"]["median_best_vs_entry_pct"])

        # 4. Reclaimed trade with truncated 24h post-exit -> rebound_rate is None (not 0.0), and true_breakout mean is None when 0 breakouts
        recl = _tr("R1", 0.0, 4500.0, side=1, entry_price=100.0, ret=-0.02, exit_reason="anchor_stop", stop_price=98.0, exit_price=98.0)
        # Duplicate buffer_test_pcts defensively deduplicated -> saved rate <= 1.0
        m3_r, _ = run_wick_sweep_audit(
            [recl],
            abars,
            abars,
            {**_ANALYSIS_DEFAULTS, "buffer_test_pcts": [0.003, 0.003]},
            _THRESHOLD_DEFAULTS,
        )
        self.assertEqual(m3_r["reclaimed_count"], 1)
        self.assertEqual(m3_r["reclaimed_rebound_censored"], 1)
        self.assertIsNone(m3_r["reclaimed_rebound_to_tp_rate"])
        self.assertIsNone(m3_r["true_breakout_extra_loss_pct"])
        for rate in m3_r["fixed_buffer_saved_rates"].values():
            self.assertLessEqual(rate, 1.0)

        # 5. Chronological TP-before-SL ordering: bar 2 hits TP1 (+2%), bar 3 drops to hard SL (-6%) -> counts as TP rebound!
        seq_bars = {
            "ETH": BarSeries(
                domain="ETH",
                ts_convention="bar_open",
                bar_seconds=3600.0,
                ts=[0.0, 3600.0, 7200.0, 10800.0, 14400.0],
                open=[100.0, 99.0, 99.0, 101.5, 94.0],
                high=[100.5, 99.5, 102.5, 101.5, 95.0],
                low=[99.0, 97.5, 98.8, 93.0, 93.5],
                close=[99.0, 98.5, 101.5, 94.0, 94.5],
            )
        }
        m3_seq, _ = run_wick_sweep_audit(
            [recl],
            seq_bars,
            seq_bars,
            {**_ANALYSIS_DEFAULTS, "post_exit_horizon_hours": 2.0, "tp1_threshold_pct": 0.015, "hard_stop_pct": 0.05},
            _THRESHOLD_DEFAULTS,
        )
        self.assertEqual(m3_seq["reclaimed_rebound_to_tp_count"], 1)
        self.assertAlmostEqual(m3_seq["reclaimed_rebound_to_tp_rate"], 1.0)

    def test_p0_12_m1_post_tp_large_loss_not_friction_and_strict_winner_quantiles(self) -> None:
        trades = [
            _tr("BIG_REV", 0.0, 3600.0, ret=-0.08, tp_reached=True, mae=-0.085, mfe=0.025),
            _tr("FLAT", 3600.0, 7200.0, ret=0.0, tp_reached=False, mae=-0.001, mfe=0.001),
        ]
        m1 = run_mae_mfe_taxonomy(trades, None, set(), _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        self.assertEqual(m1["taxonomy"]["post_tp_friction"]["count"], 0)
        self.assertEqual(m1["taxonomy"]["post_tp_reversal"]["count"], 1)
        # No strict winners (ret > deadband) -> winner quantiles MUST be None, not 0.0 (and FLAT excluded)
        self.assertIsNone(m1["excursion_quantiles_pct"]["winners_mfe"]["p50"])
        self.assertIsNone(m1["excursion_quantiles_pct"]["winners_mae"]["p50"])

    def test_p0_13_m2_min_rule_trades_enforced_after_censoring_and_preserves_censored_counts(self) -> None:
        # 10 trades for rule "r_censor" (min_rule_trades=10): only 1 has full 72h bars (adverse), 9 are right-truncated!
        bars = {
            "ETH": BarSeries(
                domain="ETH",
                ts_convention="bar_open",
                bar_seconds=3600.0,
                ts=[float(h * 3600) for h in range(80)],
                open=[100.0 - 0.1 * h for h in range(80)],
                high=[100.1 - 0.1 * h for h in range(80)],
                low=[99.0 - 0.1 * h for h in range(80)],
                close=[99.9 - 0.1 * h for h in range(80)],
            )
        }
        trades = [_tr("T0", 0.0, 3600.0, side=1, entry_price=100.0, ret=-0.02, rule="r_censor")]
        for i in range(1, 10):
            trades.append(_tr(f"T{i}", float((50 + i) * 3600), float((51 + i) * 3600), side=1, entry_price=95.0, ret=-0.02, rule="r_censor"))

        m2 = run_edge_ratio(
            trades, bars, bars, {**_ANALYSIS_DEFAULTS, "edge_horizons_hours": [72.0], "min_rule_trades": 10}, _THRESHOLD_DEFAULTS
        )
        # Only 1 trade completed 72h < 10 -> r_censor MUST NOT be flagged as adverse!
        self.assertNotIn("r_censor", m2["adverse_entry_rules"])
        self.assertEqual(m2["censored_trades_by_horizon"]["72h"], 9)
        self.assertEqual(m2["computed_trades_by_horizon"]["72h"], 1)

        # When ALL horizons are censored, censored_trades_by_horizon is still preserved in unavailable output
        m2_all_c = run_edge_ratio(
            trades[1:], bars, bars, {**_ANALYSIS_DEFAULTS, "edge_horizons_hours": [72.0]}, _THRESHOLD_DEFAULTS
        )
        self.assertEqual(m2_all_c["status"], "unavailable")
        self.assertEqual(m2_all_c["censored_trades_by_horizon"]["72h"], 9)

    def test_p0_14_p0_15_m4_overlapping_no_future_label_leak_and_all_loss_no_cooldown_veto(self) -> None:
        # P0-14: A enters 09:00 exits 18:00 (loss); B enters 10:00 exits 11:00 (win).
        # When B enters at 10:00, A has NOT closed yet -> B MUST land in streak "0", NOT "1"!
        trades = [
            _tr("A", 9 * 3600.0, 18 * 3600.0, ret=-0.02),
            _tr("B", 10 * 3600.0, 11 * 3600.0, ret=0.03),
            _tr("C", 19 * 3600.0, 20 * 3600.0, ret=0.01),
            _tr("D", 21 * 3600.0, 22 * 3600.0, ret=-0.01),
            _tr("E", 23 * 3600.0, 24 * 3600.0, ret=0.02),
            _tr("F", 25 * 3600.0, 26 * 3600.0, ret=-0.01),
        ]
        m4 = run_loss_clustering(trades, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        self.assertNotIn("cooldown_likely_harmful", m4)
        self.assertEqual(m4["overlapping_entry_count"], 1)
        # B entered while A was still open -> streak "0" gets A (+0), B (+0), D (after C win -> 0), F (after E win -> 0) = 4 trades!
        # C entered at 19:00 after A closed at 18:00 (loss) and B closed at 11:00 (win) -> last closed was A (loss) -> streak "1"
        self.assertEqual(m4["conditional_by_prior_loss_streak"]["0"]["n"], 4)

        # P0-15: 6 trades all losses [-3%, -2%, -1%, -1%, -1%, -1%] -> runs test unavailable -> insufficient_sample, NO veto!
        all_loss = [
            _tr(f"L{i}", i * 3600.0, i * 3600.0 + 1800.0, ret=r)
            for i, r in enumerate((-0.03, -0.02, -0.01, -0.01, -0.01, -0.01))
        ]
        m4_al = run_loss_clustering(all_loss, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        self.assertEqual(m4_al["status"], "insufficient_sample")
        self.assertFalse(m4_al["runs_test_available"])
        self.assertNotIn("cooldown_likely_harmful", m4_al)

    def test_p0_16_m5_missing_exit_reason_unavailable_and_end_censored_null_rate(self) -> None:
        # 1. Missing exit_reason_col -> unavailable (NOT clear!)
        no_reason = [
            _tr("T1", 0.0, 3600.0, ret=-0.02, exit_reason="unknown", exit_reason_provided=False),
            _tr("T2", 3600.0, 7200.0, side=-1, ret=-0.01, exit_reason="unknown", exit_reason_provided=False),
        ]
        m5_un = run_whipsaw_attribution(no_reason, None, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        self.assertEqual(m5_un["status"], "unavailable")
        self.assertIsNone(m5_un["double_hit_rate"])

        # 2. Last trade is a reverse_exit loser (end-censored) -> double_hit_rate is None, NOT 0.0!
        end_cens = [
            _tr("T1", 0.0, 3600.0, side=1, ret=0.02, exit_reason="tp", exit_reason_provided=True),
            _tr("T2", 7200.0, 10800.0, side=1, ret=-0.02, exit_reason="reverse_exit", exit_reason_provided=True),
        ]
        m5_ec = run_whipsaw_attribution(end_cens, None, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        self.assertEqual(m5_ec["status"], "insufficient_sample")
        self.assertEqual(m5_ec["end_censored_reverses"], 1)
        self.assertIsNone(m5_ec["double_hit_rate"])

    def test_p0_17_p0_18_m6_small_sample_no_crash_and_no_false_near_noise_or_weak_replication(self) -> None:
        # P0-18: Valid config cv_folds=2, meta_min_samples=10, meta_min_class_count=2 with n=10 MUST NOT crash with IndexError!
        t10 = [
            _tr(f"S{i}", i * 7200.0, i * 7200.0 + 3600.0, ret=(0.02 if i % 2 == 0 else -0.02))
            for i in range(10)
        ]
        f10 = FeatureTable(
            feature_names=["f1"],
            feature_groups={},
            rows_by_trade_id={},
            lookahead_checked=True,
            causality_status="verified_timestamp",
            rows_by_key={("ETH", f"S{i}"): [1.0 if i % 2 == 0 else -1.0] for i in range(10)},
        )
        m6_10 = run_meta_labeling(
            t10,
            f10,
            {**_ANALYSIS_DEFAULTS, "cv_folds": 2, "meta_min_samples": 10, "meta_min_class_count": 2},
            _THRESHOLD_DEFAULTS,
        )
        self.assertFalse(m6_10["walk_forward"]["available"])
        self.assertEqual(m6_10["status"], "insufficient_oof")

        # P0-17 Layer 1: All-None derived features MUST return no_usable_features (NOT matched/near_noise!)
        t40 = [
            _tr(f"N{i}", i * 7200.0, i * 7200.0 + 3600.0, ret=(0.02 if i % 2 == 0 else -0.02))
            for i in range(40)
        ]
        f_null = FeatureTable(
            feature_names=["f1", "f2"],
            feature_groups={},
            rows_by_trade_id={},
            lookahead_checked=True,
            causality_status="verified_derived_anchor_bars",
            rows_by_key={("ETH", f"N{i}"): [None, None] for i in range(40)},
        )
        m6_null = run_meta_labeling(t40, f_null, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        self.assertEqual(m6_null["status"], "no_usable_features")

        # P0-17 Layer 2: Single-domain 40 trades with perfect feature (70/30 -> 28/12 < 15 min_slice_samples)
        # MUST return insufficient_replication, NEVER near_noise!
        f_perf = FeatureTable(
            feature_names=["perfect_f"],
            feature_groups={},
            rows_by_trade_id={},
            lookahead_checked=True,
            causality_status="verified_timestamp",
            rows_by_key={("ETH", f"N{i}"): [1.0 if i % 2 == 0 else -1.0] for i in range(40)},
        )
        m6_40 = run_meta_labeling(t40, f_perf, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        self.assertEqual(m6_40["status"], "insufficient_replication")
        self.assertAlmostEqual(m6_40["purged_cv_oof_auc"], 1.0, places=4)

        # P0-17 Layer 3: Weak same-sign noise (CI includes 0.5) has direction_consistent=True, validated=False!
        t_weak = []
        f_weak_map = {}
        for dom in ("ETH", "SOL"):
            for i in range(40):
                y = 1 if i % 2 == 0 else 0
                t_weak.append(_tr(f"{dom}_{i}", i * 7200.0, i * 7200.0 + 3600.0, domain=dom, ret=(0.02 if y else -0.02)))
                # Tiny 0.53 AUC edge (well inside 95% CI around 0.5)
                score = float(i) + (2.0 if y else 0.0)
                f_weak_map[(dom, f"{dom}_{i}")] = [score]
        ft_weak = FeatureTable(
            feature_names=["weak_f"],
            feature_groups={},
            rows_by_trade_id={},
            lookahead_checked=True,
            causality_status="verified_timestamp",
            rows_by_key=f_weak_map,
        )
        m6_w = run_meta_labeling(t_weak, ft_weak, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        row_w = m6_w["feature_ranking"][0]
        self.assertNotIn("replicated_same_sign", row_w)
        self.assertIn("direction_consistent", row_w)
        self.assertFalse(row_w["validated"])
        self.assertEqual(m6_w["validated_features"], [])

    def test_p2_04_cli_output_conflicts_embed_error_bad_jsonl_and_m0_warning_visibility(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            # 1. Duplicate buffer_test_pcts rejected at config validation
            cfg_dup = p / "dup_buf.toml"
            cfg_dup.write_text(
                '[project]\nname="x"\n[inputs.trades]\nfile="t.csv"\n'
                '[analysis]\nbuffer_test_pcts = [0.003, 0.003]\n',
                encoding="utf-8",
            )
            with self.assertRaises(ConfigError):
                load_and_validate_config(cfg_dup)

            # 2. Malformed JSONL caught cleanly by CLI (exit code 2, not uncaught JSONDecodeError)
            (p / "bad.jsonl").write_text('{"trade_id":"T1"}\n{not valid json\n', encoding="utf-8")
            cfg_jl = p / "jl.toml"
            cfg_jl.write_text('[project]\nname="x"\n[inputs.trades]\nfile="bad.jsonl"\n', encoding="utf-8")
            self.assertEqual(main(["--config", str(cfg_jl)]), 2)

            # 3. Output path conflict (--json == --markdown) rejected with exit code 2
            demo_cfg = REPO_ROOT / "examples" / "trade-autopsy.toml"
            same = p / "same.out"
            self.assertEqual(main(["--config", str(demo_cfg), "--json", str(same), "--markdown", str(same)]), 2)
            self.assertFalse(same.exists())

            # 4. Missing HTML embed block caught cleanly by CLI BEFORE writing --json (atomic/transactional!)
            bad_html = p / "bad.html"
            bad_html.write_text("<html><body>no script block</body></html>", encoding="utf-8")
            out_j = p / "should_not_exist.json"
            self.assertEqual(main(["--config", str(demo_cfg), "--json", str(out_j), "--embed", str(bad_html)]), 2)
            self.assertFalse(out_j.exists())

            # 5. M0 economics warning (friction flips >= 10%, no amounts/hygiene/recon) MUST NOT be hidden in zh/en Markdown!
            rows = ["trade_id,entry_ts,exit_ts,side,entry_price,exit_price,return"]
            for i in range(10):
                # 3 of 10 gross positive (exit_price=101 -> +1%) yet net negative (-0.5%) -> friction flip warning!
                ep = 101.0 if i < 3 else 102.0
                ret = -0.005 if i < 3 else 0.02
                rows.append(f"T{i},2025-01-01T{i:02d}:00:00Z,2025-01-01T{i:02d}:30:00Z,long,100,{ep},{ret}")
            (p / "ff.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
            cfg_ff = p / "ff.toml"
            cfg_ff.write_text(
                '[project]\nname="ff"\n[inputs.trades]\nfile="ff.csv"\nexit_price_col="exit_price"\n',
                encoding="utf-8",
            )
            rep_ff = run_autopsy(load_and_validate_config(cfg_ff), p)
            self.assertEqual(rep_ff["accounting"]["economics"]["status"], "warning")
            md_zh = render_markdown(rep_ff, lang="zh")
            md_en = render_markdown(rep_ff, lang="en")
            self.assertIn("## M0 数据卫生", md_zh)
            self.assertIn("## M0 Accounting", md_en)


if __name__ == "__main__":
    unittest.main()
