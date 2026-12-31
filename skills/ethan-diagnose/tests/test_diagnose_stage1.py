"""Conservation, future-data isolation and legacy CI regression fixtures."""
from dataclasses import replace
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from ethan_diagnose.config_schema import _ANALYSIS_DEFAULTS as A, _THRESHOLD_DEFAULTS as T
from ethan_diagnose.io_loaders import BarSeries, FeatureTable, TradeRecord
from ethan_diagnose.module_meta import run_meta_labeling
from ethan_diagnose.modules_accounting import run_economics_breakdown, run_hygiene_filter, run_reference_reconciliation
from ethan_diagnose.modules_price import right_tail_decomposition, run_edge_ratio, run_mae_mfe_taxonomy
from ethan_diagnose.modules_regime import assign_volatility_buckets
from ethan_diagnose.stats_core import block_bootstrap_mean_diff_ci, quantile


def trade(i):
    return TradeRecord(str(i), "X", i*7200, i*7200+3600, 1, 100., .01 if i%2 else -.01,
                       "normal", "close", None, None, None, None, None, pnl_amount=float(i-2),
                       fee_ret=-.0005, funding_ret=-.0002,
                       metadata={"target_qty": "0.039", "qty_step": "0.01", "liquidity": "taker"})


def bars(n):
    return BarSeries("X", "bar_open", 3600, [3600*i for i in range(n)], [100.]*n,
                     [101., 105., 105., 102.] + [200.]*(n-4), [99., 98., 96., 97.] + [1.]*(n-4), [100.]*n)


class Stage1Diagnose(unittest.TestCase):
    def test_accounting_closed_partitions_and_execution_decomposition(self):
        raw = [trade(i) for i in range(7)] + [replace(trade(7), rule="ops")]
        inc, h = run_hygiene_filter(raw, {"exclude_if": [{"field": "rule", "op": "eq", "value": "ops"}]})
        ref = [replace(t, metadata={"liquidity": "maker"}, funding_ret=-.0001, fee_ret=-.0002) for t in inc[:4]]
        rec, _ = run_reference_reconciliation(inc, ref, {"entry_window_seconds": 1})
        for metric in ("sum_pnl_amount", "sum_ret_pct"):
            self.assertAlmostEqual(h["raw_pnl"][metric], h["included_pnl"][metric]+h["excluded_pnl"][metric])
            self.assertAlmostEqual(h["included_pnl"][metric], rec["matched_live"][metric]+rec["live_only_unmatched"][metric])
        drift = rec["execution_drift"]
        self.assertAlmostEqual(drift["funding_delta_bps"], -1.)
        self.assertAlmostEqual(drift["liquidity_transitions"]["maker_to_taker"]["fee_delta_bps"], -3.)
        qty = run_economics_breakdown(inc, A)["execution_components"]["quantity_floor"]
        self.assertAlmostEqual(qty["mean_unfilled_fraction"], 9/39)

    def test_m1_timing_capture_sides_and_right_tail(self):
        sample = [replace(trade(i), entry_ts=0, exit_ts=14400, side=-1 if i == 1 else 1,
                          tp_reached=True, metadata={"be_swept": i != 2}) for i in range(3)]
        derived = FeatureTable(["trend_alignment"], {}, {str(i): [1.] for i in range(3)}, True)
        m1 = run_mae_mfe_taxonomy(sample, {"X": bars(4)}, set(), A, T, derived=derived)
        exc = m1["excursions"]
        self.assertEqual(len(exc["mfe_pct"]), 101)
        self.assertEqual(exc["observations"][0][2:4], [7200., 10800.])
        self.assertEqual(exc["observations"][1][2:4], [10800., 7200.])
        self.assertAlmostEqual(exc["observations"][1][-1], .25)
        self.assertEqual(exc["by_side_regime"]["short:trend"]["n"], 1)
        ref = [replace(t, ret=r) for t, r in zip(sample, (-.05, .08, .15))]
        out = right_tail_decomposition(sample, ref)
        self.assertEqual([out[k] for k in ("p_rev", "p_shake", "p_big")], [1/3]*3)
        self.assertAlmostEqual(sum(out["net_delta_contributions"].values()), out["mean_net_delta"])
        self.assertIsNone(right_tail_decomposition(sample, None)["p_rev"])

    def test_m2_m6_m7_prefix_invariance(self):
        def edge(n):
            return run_edge_ratio([trade(0)], {"X": bars(n)}, None, dict(A, edge_horizons_hours=[1., 4.]), T)
        self.assertEqual(edge(4), edge(30))
        self.assertEqual(edge(4)["computed_trades_by_horizon"]["4h"], 1)
        r = random.Random(42)
        ts = [trade(i) for i in range(90)]
        feat = FeatureTable(["x"], {}, {t.trade_id: [r.random()] for t in ts}, True)
        def meta(n):
            return run_meta_labeling(ts[:n], feat, dict(A, split_ts=45*7200), T, block_bootstrap_samples=30)
        short, long = meta(70)["walk_forward"], meta(90)["walk_forward"]
        self.assertTrue(short["available"])
        self.assertEqual(short["q20_threshold_source"], "train_purged_oof")
        self.assertEqual(short["q20_threshold"], long["q20_threshold"])
        self.assertEqual(run_meta_labeling(ts, feat, dict(A, meta_online_min_samples=150), T)["required_min_samples"], 150)
        pairs = [(r.choice([.2, .4, .9, .95]), t) for t in ts]
        old = assign_volatility_buckets(pairs[:50])[2]
        full = assign_volatility_buckets(pairs)[2]
        self.assertEqual(old, {k: full[k] for k in old})
        for i in range(6, 90):
            prior = [p for p, _ in pairs[:i]]
            v = pairs[i][0]
            want = "T1_low" if v <= quantile(prior, 1/3) else "T2_mid" if v <= quantile(prior, 2/3) else "T3_high"
            self.assertEqual(full[f"X:{i}"], want)

    def test_m4_pre_stage1_rng_reference(self):
        clusters = [([i/100], []) if i%2 else ([], [-i/100, .15]) for i in range(34)]
        self.assertEqual(block_bootstrap_mean_diff_ci(clusters, n_boot=301), ((.121215, .225525), 34))

    def test_l2_liquidity_direct_api_ignores_surrounding_whitespace(self):
        live = replace(trade(1), metadata={"liquidity": "  TaKer\t"})
        ref = replace(trade(1), metadata={"liquidity": " Maker "}, fee_ret=-.0002)
        unknown = replace(trade(2), metadata={"liquidity": "  "})
        roles = run_economics_breakdown([live, unknown], A)["execution_components"]["liquidity"]
        self.assertEqual(set(roles), {"taker"})
        self.assertEqual(roles["taker"]["n"], 1)
        rec, _ = run_reference_reconciliation([live], [ref], {"entry_window_seconds": 1})
        change = rec["execution_drift"]["liquidity_transitions"]["maker_to_taker"]
        self.assertEqual(change["n"], 1)
        self.assertAlmostEqual(change["fee_delta_bps"], -3.)
