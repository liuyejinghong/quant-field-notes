"""Deterministic regression tests for all 15 Phase 0+1 P0 fixes, config guards, and isolation."""

from __future__ import annotations

import csv
import io
import json
import math
import random
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ethan_audit import (  # noqa: E402
    cscv,
    definitions,
    io_loaders,
    layers_and_report,
    layers_core,
    records,
    resampling,
    stats_math,
)
import overfit_guard  # noqa: E402


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _hac_oracle_o_t2(col: list[float], mean_block_len: float) -> float:
    """Independent O(T^2) full double-sum oracle for Hansen (2005) circular HAC kernel."""
    n = len(col)
    if n < 2:
        return 0.0
    p = min(1.0, max(1e-9, 1.0 / float(mean_block_len)))
    q = 1.0 - p
    mu = math.fsum(col) / n
    xc = [v - mu for v in col]
    gamma0 = math.fsum(u * u for u in xc) / n
    omega_sq = gamma0
    for h in range(1, n):
        kappa = ((n - h) / n) * (q ** h) + (h / n) * (q ** (n - h))
        gamma_h = math.fsum(xc[i] * xc[i + h] for i in range(n - h)) / n
        omega_sq += 2.0 * kappa * gamma_h
    return omega_sq


class TestP0Regressions(unittest.TestCase):
    # --- P0-01 ---
    def test_p0_01_dsr_near_one_monotonic_and_zero_mean_vfloor_guarded(self) -> None:
        self.assertEqual(stats_math.expected_max_normal(1.0), 0.0)
        self.assertAlmostEqual(
            stats_math.expected_max_normal(2.0),
            1.0 / math.sqrt(math.pi),
            places=10,
        )
        grid = [
            1.0,
            1.000001,
            1.001,
            1.01,
            1.1,
            1.5,
            1.99,
            2.0,
            2.01,
            2.5,
            2.85,
            2.90,
            3.0,
            3.5,
            5.0,
            10.0,
            50.0,
        ]
        vals = [stats_math.expected_max_normal(n) for n in grid]
        for n, v in zip(grid, vals, strict=True):
            self.assertGreaterEqual(v, 0.0, f"negative e_max_z at N={n}")
        for prev, curr in zip(vals[:-1], vals[1:], strict=True):
            self.assertLessEqual(prev, curr, "expected_max_normal must be monotonic non-decreasing")

        # Zero-mean candidate with N_eff -> 1+ and V_emp = 0 must NOT exceed 0.5
        xs = [0.01, -0.01] * 100
        for n_eff in (1.0, 1.000001, 1.01, 1.1, 1.5, 2.0, 10.0):
            res = stats_math.deflated_sharpe_ratio(xs, [0.0, 0.0, 0.0], n_trials_effective=n_eff)
            self.assertGreaterEqual(res["e_max_z"], 0.0)
            self.assertLessEqual(res["dsr_vfloor"], res["dsr"] + 1e-12)
            self.assertLessEqual(res["dsr_vfloor"], 0.5 + 1e-12)

    # --- P0-02 ---
    def test_p0_02_hansen_hac_circular_tail_and_full_oracle(self) -> None:
        # Astra counterexample: T=100, L=2, mu=0.00035, x[0]=mu+0.01, x[99]=mu-0.01
        mu = 0.00035
        astra = [mu] * 100
        astra[0] = mu + 0.01
        astra[99] = mu - 0.01
        expected_var = _hac_oracle_o_t2(astra, 2.0)
        got_var = resampling.hansen_hac_long_run_var([astra], 2.0)[0]
        self.assertAlmostEqual(expected_var, 1.01e-6, places=11)
        self.assertLess(abs(got_var - expected_var) / abs(expected_var), 1e-12)
        t_hac = math.sqrt(len(astra)) * (math.fsum(astra) / len(astra)) / math.sqrt(got_var)
        self.assertAlmostEqual(t_hac, 3.482630, places=5)

        # Edge cases: n < 2, zero variance, q = 0 (mean_block_len = 1.0)
        self.assertEqual(resampling.hansen_hac_long_run_var([[0.5]], 2.0), [0.0])
        self.assertEqual(resampling.hansen_hac_long_run_var([[0.01] * 20], 3.0), [0.0])
        xs_q0 = [0.01, -0.02, 0.03, -0.01, 0.02]
        self.assertAlmostEqual(
            resampling.hansen_hac_long_run_var([xs_q0], 1.0)[0],
            _hac_oracle_o_t2(xs_q0, 1.0),
            places=14,
        )

        # Cross-check against O(T^2) oracle over random and AR(1) series
        rng = random.Random(2026)
        for n in (3, 12, 50, 180):
            for lb in (1.0, 1.5, 2.0, 5.0, 20.0):
                wn = [rng.gauss(0.001, 0.02) for _ in range(n)]
                ar = [0.0]
                for _ in range(n - 1):
                    ar.append(0.75 * ar[-1] + rng.gauss(0.0, 0.01))
                got_wn, got_ar = resampling.hansen_hac_long_run_var([wn, ar], lb)
                ref_wn = _hac_oracle_o_t2(wn, lb)
                ref_ar = _hac_oracle_o_t2(ar, lb)
                self.assertLess(abs(got_wn - ref_wn) / max(abs(ref_wn), 1e-18), 1e-12)
                self.assertLess(abs(got_ar - ref_ar) / max(abs(ref_ar), 1e-18), 1e-12)

    # --- P0-03 ---
    def test_p0_03_l4_missing_key_checks_cannot_clear(self) -> None:
        rng = random.Random(123)
        t_len = 48
        periods = [f"2025-D{i + 1:03d}" for i in range(t_len)]
        base = [rng.gauss(0.0, 0.005) for _ in range(t_len)]
        strong = [b + 0.015 + rng.gauss(0.0, 0.003) for b in base]
        other = [b + rng.gauss(-0.002, 0.005) for b in base]
        mat = io_loaders.PeriodReturnMatrix(
            periods=periods,
            baseline_name="baseline",
            baseline_log=base,
            trials_log={"cand": strong, "other": other},
            return_type="log",
            block_labels=None,
            group_labels=None,
        )
        cfg = {
            "analysis": {
                "periods_per_year": 252.0,
                "cscv_blocks": 8,
                "cscv_metric": "sharpe",
                "purge_bars": 1,  # block len = 6 <= 2*1 + 4 -> purge infeasible!
                "mean_block_len": 2.0,
                "bootstrap_samples": 200,
                "seed": 42,
                "trial_count_scenarios": {},
            },
            "thresholds": {
                "dsr_clear": 0.95,
                "dsr_warning": 0.80,
                "pbo_clear": 0.20,
                "pbo_warning": 0.50,
                "spa_clear": 0.05,
                "spa_warning": 0.20,
                "hlz_t_hurdle": 3.0,
            },
        }
        l4 = layers_and_report.eval_layer4(mat, "cand", cfg)
        self.assertEqual(l4["cscv_pbo"]["status"], "unavailable")
        self.assertEqual(l4["coverage"], "partial")
        self.assertIn("cscv_pbo", l4["missing_checks"])
        self.assertIn("purge_infeasible", l4["reason_codes"])
        self.assertNotEqual(l4["signal"], "clear")
        self.assertEqual(l4["signal"], "caution")

        # Single-candidate pool marks CSCV not_applicable and prevents full clear
        mat_single = io_loaders.PeriodReturnMatrix(
            periods=periods,
            baseline_name="baseline",
            baseline_log=base,
            trials_log={"cand": strong},
            return_type="log",
            block_labels=None,
            group_labels=None,
        )
        l4_single = layers_and_report.eval_layer4(mat_single, "cand", cfg)
        self.assertEqual(l4_single["cscv_pbo"]["status"], "not_applicable")
        self.assertEqual(l4_single["coverage"], "partial")
        self.assertIn("cscv_pbo", l4_single["missing_checks"])
        self.assertNotEqual(l4_single["signal"], "clear")

    # --- P0-04 ---
    def test_p0_04_constant_return_series_degenerate_no_fake_moments_or_cscv_win(self) -> None:
        const_ret = [0.001] * 252
        m = stats_math.sample_moments(const_ret, periods_per_year=252.0)
        self.assertTrue(m["degenerate"])
        self.assertEqual(m["status"], "degenerate")
        self.assertEqual(m["reason"], "zero_variance")
        self.assertTrue(math.isnan(m["sr"]))
        self.assertTrue(math.isnan(m["skew"]))
        self.assertTrue(math.isnan(m["kurtosis_raw"]))
        self.assertTrue(math.isnan(m["sr_ann_naive"]))
        self.assertTrue(math.isnan(m["sr_ann_lo2002"]))

        psr = stats_math.probabilistic_sharpe_ratio(const_ret)
        self.assertTrue(psr["degenerate"])
        self.assertTrue(math.isnan(psr["psr"]))
        sanitized = records.sanitize_json(psr)
        self.assertIsNone(sanitized["sr"])
        self.assertIsNone(sanitized["kurtosis_raw"])
        self.assertIsNone(sanitized["psr"])

        # Constant negative strategy must NOT win CSCV with fake SR=0 against real negative-SR trials
        rng = random.Random(77)
        s_blocks = 4
        blk_len = 20
        blocks = []
        for _ in range(s_blocks):
            blocks.append([
                [-0.01] * blk_len,  # constant negative (degenerate!)
                [rng.gauss(-0.002, 0.01) for _ in range(blk_len)],
                [rng.gauss(-0.003, 0.01) for _ in range(blk_len)],
            ])
        res = cscv.cscv_pbo(blocks, ["const_neg", "neg_a", "neg_b"], metric="sharpe")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["excluded_degenerate_strategies"], ["const_neg"])
        self.assertNotIn("const_neg", res["per_trial"])

    # --- P0-05 ---
    def test_p0_05_white_rc_independent_of_spa_zero_variance_filter(self) -> None:
        const_pos = [1.0 / 128.0] * 100
        spa = resampling.hansen_spa_test(
            [const_pos],
            ["const_edge"],
            mean_block_len=4.0,
            n_boot=200,
            seed=42,
        )
        self.assertEqual(spa["M_active"], 0)
        self.assertEqual(spa["M_rc_active"], 1)
        self.assertEqual(spa["spa_status"], "degenerate_zero_variance")
        self.assertAlmostEqual(spa["p_white_rc"], 1.0 / 201.0, places=12)
        self.assertIn("constant_positive_excess_detected", spa["data_quality_warnings"])
        self.assertTrue(math.isnan(spa["p_consistent"]))

    # --- P0-06 ---
    def test_p0_06_dual_trade_cycles_pairing_policy_strict_intersection_union(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "base.csv",
                ["trade_id", "return", "period"],
                [
                    {"trade_id": "B1", "return": -0.01, "period": "2025-01"},
                    {"trade_id": "B2", "return": -0.02, "period": "2025-01"},
                ],
            )
            _write_csv(
                root / "cand.csv",
                ["trade_id", "return", "period"],
                [
                    {"trade_id": "C1", "return": 0.03, "period": "2025-01"},
                    {"trade_id": "C2", "return": 0.04, "period": "2025-01"},
                ],
            )
            # Default strict rejects disjoint IDs
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_trade_cycles(
                    {"baseline_file": "base.csv", "candidate_file": "cand.csv"}, root
                )

            # Intersection yields 0 shared trades -> L1 unavailable (never fake p=0.0625 clear)
            tbl_inter = io_loaders.load_trade_cycles(
                {
                    "baseline_file": "base.csv",
                    "candidate_file": "cand.csv",
                    "pairing_policy": "intersection",
                },
                root,
            )
            self.assertEqual((tbl_inter.inner_shared, tbl_inter.cand_only, tbl_inter.base_only), (0, 2, 2))
            self.assertEqual(tbl_inter.pairing_policy, "intersection")
            l1 = layers_core.eval_layer1(
                tbl_inter, None, "cand", {"analysis": {"noise_deadband": 0.0001}}
            )
            self.assertEqual(l1["signal"], "unavailable")
            self.assertEqual(l1["inner_shared"], 0)
            self.assertEqual(l1["pairing_policy"], "intersection")

            # Explicit opportunity_union_zero preserves zero-fill semantics with full disclosure
            tbl_union = io_loaders.load_trade_cycles(
                {
                    "baseline_file": "base.csv",
                    "candidate_file": "cand.csv",
                    "pairing_policy": "opportunity_union_zero",
                },
                root,
            )
            self.assertEqual(len(tbl_union.trade_ids), 4)
            self.assertEqual(tbl_union.pairing_policy, "opportunity_union_zero")

            # Shared trade_id with conflicting period across files fails closed
            _write_csv(
                root / "b_conf.csv",
                ["trade_id", "return", "period"],
                [{"trade_id": "T1", "return": 0.01, "period": "2025-01"}],
            )
            _write_csv(
                root / "c_conf.csv",
                ["trade_id", "return", "period"],
                [{"trade_id": "T1", "return": 0.02, "period": "2025-02"}],
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_trade_cycles(
                    {
                        "baseline_file": "b_conf.csv",
                        "candidate_file": "c_conf.csv",
                        "period_col": "period",
                    },
                    root,
                )

    # --- P0-07 ---
    def test_p0_07_explicit_identity_and_equity_columns_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "paired.csv",
                ["trade_id", "baseline_ret", "candidate_ret", "candidate_eq_return"],
                [{"trade_id": "T1", "baseline_ret": 0.01, "candidate_ret": -0.20, "candidate_eq_return": -1.10}],
            )
            # Misspelled explicit candidate_equity_col must NOT silently fall back to 1x return
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_trade_cycles(
                    {"file": "paired.csv", "candidate_equity_col": "candidate_equity_return"}, root
                )
            # Explicit id_col missing must NOT fall back to row index
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_trade_cycles({"file": "paired.csv", "id_col": "missing_id"}, root)
            # Explicit period_col missing must fail closed
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_trade_cycles({"file": "paired.csv", "period_col": "month"}, root)

            # Dual files with missing explicit equity_return_col must NOT fall back to return_col
            _write_csv(root / "b.csv", ["trade_id", "return"], [{"trade_id": "T1", "return": 0.01}])
            _write_csv(root / "c.csv", ["trade_id", "return"], [{"trade_id": "T1", "return": 0.02}])
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_trade_cycles(
                    {"baseline_file": "b.csv", "candidate_file": "c.csv", "equity_return_col": "eq_ret"},
                    root,
                )

    # --- P0-08 ---
    def test_p0_08_duplicate_or_empty_trial_cols_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "p.csv",
                ["period", "baseline", "A", "B"],
                [
                    {"period": "2025-01", "baseline": 0.01, "A": 0.02, "B": 0.03},
                    {"period": "2025-02", "baseline": 0.01, "A": 0.02, "B": 0.03},
                ],
            )
            for bad_cols in (["A", "B", "B"], [], [""], ["baseline", "A"], ["period", "A"]):
                cfg_path = root / "cfg.json"
                cfg_path.write_text(
                    json.dumps(
                        {
                            "project": {"name": "dup-test", "candidate": "A"},
                            "inputs": {"period_returns": {"file": "p.csv", "trial_cols": bad_cols}},
                        }
                    ),
                    encoding="utf-8",
                )
                with self.subTest(bad_cols=bad_cols):
                    with self.assertRaises(overfit_guard.ConfigError):
                        overfit_guard.load_config(cfg_path)
                    with self.assertRaises(io_loaders.LoaderError):
                        io_loaders.load_period_returns({"file": "p.csv", "trial_cols": bad_cols}, root)

    # --- P0-09 ---
    def test_p0_09_l2_internal_split_gap_exact_vs_next_available(self) -> None:
        mat = io_loaders.PeriodReturnMatrix(
            periods=["2025-01", "2025-02", "2025-04", "2025-05", "2025-06"],
            baseline_name="base",
            baseline_log=[0.01] * 5,
            trials_log={"cand": [0.02] * 5},
            return_type="log",
            block_labels=None,
            group_labels=None,
        )
        base_ana = {"periods_per_year": 12.0, "discovery_ratio": 0.7, "split_period": "2025-03", "cscv_blocks": 2}

        # Default exact policy must NOT silently shift 2025-03 -> 2025-04
        res_exact = layers_core.eval_layer2(mat, "cand", {"analysis": base_ana})
        self.assertEqual(res_exact["signal"], "unavailable")
        self.assertEqual(res_exact["requested_split_period"], "2025-03")
        self.assertIsNone(res_exact["actual_split_period"])
        self.assertIn("split_period_not_found", res_exact["reason_codes"])

        # Explicit next_available shifts and discloses both requested & actual split periods
        res_next = layers_core.eval_layer2(
            mat, "cand", {"analysis": {**base_ana, "split_policy": "next_available"}}
        )
        self.assertEqual(res_next["signal"], "clear")
        self.assertEqual(res_next["requested_split_period"], "2025-03")
        self.assertEqual(res_next["actual_split_period"], "2025-04")
        self.assertTrue(res_next["split_shifted"])

    # --- P0-10 ---
    def test_p0_10_l3_custom_ex_top_k_no_default_true_and_insufficient_sample(self) -> None:
        trades = io_loaders.TradeCycleTable(
            trade_ids=["T1", "T2", "T3", "T4"],
            baseline_1x=[0.0, 0.0, 0.0, 0.0],
            candidate_1x=[0.10, 0.05, -0.02, -0.01],
            baseline_eq=[0.0, 0.0, 0.0, 0.0],
            candidate_eq=[0.10, 0.05, -0.02, -0.01],
            periods=None,
            inner_shared=4,
            cand_only=0,
            base_only=0,
        )
        cfg = {
            "analysis": {"ex_top_k": [2], "cscv_blocks": 2},
            "thresholds": {"max_single_period_share": 0.55},
        }
        l3 = layers_core.eval_layer3(trades, None, "cand", cfg)
        self.assertEqual(l3["signal"], "warning")
        self.assertIn("exTop2=转负", l3["summary"])
        self.assertNotIn("exTop3", l3["summary"])
        self.assertNotIn("exTop5", l3["summary"])

        # k >= n marked insufficient_sample and cannot produce clear
        cfg_big = {
            "analysis": {"ex_top_k": [4], "cscv_blocks": 2},
            "thresholds": {"max_single_period_share": 0.55},
        }
        l3_big = layers_core.eval_layer3(trades, None, "cand", cfg_big)
        self.assertEqual(l3_big["ex_top_k"]["ex_top_k"]["exTop4"]["status"], "insufficient_sample")
        self.assertIsNone(l3_big["ex_top_k"]["ex_top_k"]["exTop4"]["stays_positive_log"])
        self.assertEqual(l3_big["signal"], "unavailable")

    # --- P0-11 ---
    def test_p0_11_l5_single_point_empty_neighbors_nonpositive_cand_and_dup_coords(self) -> None:
        cfg = {
            "analysis": {"plateau_neighborhood_pct": 0.2},
            "thresholds": {"plateau_prr_min": 0.7, "cliff_drop_max": 0.5},
        }
        single_grid = io_loaders.ParamGridData(
            param_cols=["lookback"],
            metric_col="sharpe",
            rows=[{"lookback": 40.0, "sharpe": 1.5}],
            baseline_metric=0.5,
            candidate_params={"lookback": 40.0},
        )
        l5_single = layers_and_report.eval_layer5(single_grid, cfg)
        self.assertEqual(l5_single["signal"], "unavailable")
        self.assertEqual(l5_single["neighborhood_count"], 0)
        self.assertIn("single_point_grid", l5_single["reason_codes"])

        # Zero / negative candidate metric must never output clear
        neg_grid = io_loaders.ParamGridData(
            param_cols=["lookback"],
            metric_col="sharpe",
            rows=[
                {"lookback": 35.0, "sharpe": 0.8},
                {"lookback": 40.0, "sharpe": 0.0},
                {"lookback": 45.0, "sharpe": 0.9},
            ],
            baseline_metric=0.0,
            candidate_params={"lookback": 40.0},
        )
        l5_zero = layers_and_report.eval_layer5(neg_grid, cfg)
        self.assertNotEqual(l5_zero["signal"], "clear")
        self.assertEqual(l5_zero["coverage"], "partial")
        self.assertIn("non_positive_candidate_metric", l5_zero["reason_codes"])
        self.assertTrue(math.isnan(l5_zero["prr"]))

        # Duplicate parameter coordinates rejected in loader
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "dup_grid.csv",
                ["lookback", "sharpe"],
                [{"lookback": 40, "sharpe": 1.5}, {"lookback": 40, "sharpe": 0.2}],
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_param_grid(
                    {"file": "dup_grid.csv", "param_cols": ["lookback"], "metric_col": "sharpe"},
                    root,
                )

    # --- P0-12 ---
    def test_p0_12_l6_friction_exact_2x_precedence_and_invalid_multipliers(self) -> None:
        fr = io_loaders.FrictionStressData(
            rows=[
                {"multiplier": 1.0, "metric": 1.0},
                {"multiplier": 1.9, "metric": 0.8},
                {"multiplier": 2.0, "metric": -0.1},
            ]
        )
        cfg = {
            "inputs": {"friction_stress": {"file": "f.csv"}},
            "thresholds": {"friction_2x_retention_min": 0.5, "transfer_tr_min": 0.25},
        }
        l6 = layers_and_report.eval_layer6(fr, None, cfg)
        self.assertEqual(l6["signal"], "warning")
        self.assertEqual(l6["friction_stress"]["matched_2x_multiplier"], 2.0)
        self.assertTrue(l6["friction_stress"]["matched_2x_exact"])
        self.assertAlmostEqual(l6["friction_stress"]["retention_at_2x"], -0.1, places=12)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "dup_m.csv",
                ["multiplier", "metric"],
                [{"multiplier": 1.0, "metric": 1.0}, {"multiplier": 1.0, "metric": 0.9}],
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_friction_stress({"file": "dup_m.csv"}, root)

            _write_csv(
                root / "neg_m.csv",
                ["multiplier", "metric"],
                [{"multiplier": 0.0, "metric": 1.0}, {"multiplier": 1.0, "metric": 0.9}],
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_friction_stress({"file": "neg_m.csv"}, root)

    # --- P0-13 ---
    def test_p0_13_l6_only_1x_friction_insufficient_stress_cannot_clear(self) -> None:
        fr = io_loaders.FrictionStressData(rows=[{"multiplier": 1.0, "metric": 1.2}])
        cfg = {
            "inputs": {"friction_stress": {"file": "f.csv"}},
            "thresholds": {"friction_2x_retention_min": 0.5, "transfer_tr_min": 0.25},
        }
        l6 = layers_and_report.eval_layer6(fr, None, cfg)
        self.assertEqual(l6["friction_stress"]["status"], "insufficient_stress")
        self.assertNotEqual(l6["signal"], "clear")
        self.assertEqual(l6["signal"], "caution")
        self.assertEqual(l6["coverage"], "partial")
        self.assertIn("insufficient_stress", l6["reason_codes"])

    # --- P0-14 ---
    def test_p0_14_l6_partial_missing_untouched_and_strict_bool(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "tr_partial.csv",
                ["domain", "candidate_metric", "untouched"],
                [
                    {"domain": "SRC", "candidate_metric": 1.0, "untouched": "false"},
                    {"domain": "A", "candidate_metric": 0.8, "untouched": "true"},
                    {"domain": "B", "candidate_metric": -1.0, "untouched": ""},
                ],
            )
            tr = io_loaders.load_transfer_matrix(
                {"file": "tr_partial.csv", "source_domain": "SRC", "untouched_col": "untouched"},
                root,
            )
            cfg = {
                "inputs": {"cross_domain_transfer": {"file": "tr_partial.csv", "source_domain": "SRC"}},
                "thresholds": {"friction_2x_retention_min": 0.5, "transfer_tr_min": 0.25},
            }
            l6 = layers_and_report.eval_layer6(None, tr, cfg)
            self.assertNotEqual(l6["signal"], "clear")
            self.assertEqual(l6["signal"], "caution")
            self.assertEqual(l6["coverage"], "partial")
            tr_res = l6["cross_domain_transfer"]
            self.assertEqual(tr_res["status"], "partial")
            self.assertEqual(tr_res["target_domain_count"], 2)
            self.assertEqual(tr_res["untouched_count"], 1)
            self.assertEqual(tr_res["unknown_untouched_count"], 1)
            self.assertEqual(tr_res["untouched_evidence_missing_domains"], ["B"])

            # Strict boolean rejects integer 2 and -1 in JSON
            for bad_bool in (2, -1):
                p_bad = root / f"bad_bool_{bad_bool}.json"
                p_bad.write_text(
                    json.dumps(
                        [
                            {"domain": "SRC", "candidate_metric": 1.0, "untouched": False},
                            {"domain": "A", "candidate_metric": 0.8, "untouched": bad_bool},
                        ]
                    ),
                    encoding="utf-8",
                )
                with self.assertRaises(io_loaders.LoaderError):
                    io_loaders.load_transfer_matrix(
                        {"file": p_bad.name, "source_domain": "SRC", "untouched_col": "untouched"},
                        root,
                    )

    # --- P0-15 ---
    def test_p0_15_return_convention_conflicts_dup_headers_and_bool_numerics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Duplicate CSV headers rejected
            (root / "dup_hdr.csv").write_text(
                "period,baseline,A,A\n2025-01,0.01,0.02,0.03\n",
                encoding="utf-8",
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_period_returns({"file": "dup_hdr.csv"}, root)

            # Boolean in numeric JSON return rejected
            (root / "bool_ret.json").write_text(
                json.dumps([{"period": "2025-01", "baseline": 0.01, "A": True}]),
                encoding="utf-8",
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_period_returns({"file": "bool_ret.json"}, root)

            # Matching return_type/return_unit columns isolated from auto trial_cols
            _write_csv(
                root / "conv_ok.csv",
                ["period", "baseline", "A", "return_type", "return_unit"],
                [
                    {"period": "2025-01", "baseline": 0.01, "A": 0.02, "return_type": "log", "return_unit": "decimal"},
                    {"period": "2025-02", "baseline": 0.01, "A": 0.03, "return_type": "log", "return_unit": "decimal"},
                ],
            )
            mat = io_loaders.load_period_returns(
                {"file": "conv_ok.csv", "return_type": "log", "return_unit": "decimal"}, root
            )
            self.assertEqual(list(mat.trials_log.keys()), ["A"])

            # Conflicting return_unit row in long table fails closed
            _write_csv(
                root / "conv_bad.csv",
                ["period", "variant", "return", "return_unit"],
                [
                    {"period": "2025-01", "variant": "baseline", "return": 0.01, "return_unit": "decimal"},
                    {"period": "2025-01", "variant": "A", "return": 2.0, "return_unit": "percent"},
                ],
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_period_returns(
                    {"file": "conv_bad.csv", "format": "long", "return_unit": "decimal"}, root
                )

    # --- Config semantic hardening + CLI delivery + Namespace isolation ---
    def test_config_semantic_thresholds_and_bounds(self) -> None:
        bad_configs = [
            {"thresholds": {"dsr_clear": 0.2, "dsr_warning": 0.95}},
            {"thresholds": {"pbo_clear": 0.6, "pbo_warning": 0.2}},
            {"thresholds": {"spa_clear": 0.3, "spa_warning": 0.1}},
            {"thresholds": {"spa_clear": 2.0}},
            {"thresholds": {"pbo_warning": 1.5}},
            {"analysis": {"mean_block_len": 0.5}},
            {"analysis": {"trial_count_scenarios": {"hist": 0.5}}},
            {"analysis": {"split_policy": "invalid"}},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for idx, extra in enumerate(bad_configs):
                p = root / f"bad_{idx}.json"
                payload = {
                    "project": {"name": "sem-check"},
                    "inputs": {"friction_stress": {"file": "f.csv"}},
                    **extra,
                }
                p.write_text(json.dumps(payload), encoding="utf-8")
                with self.subTest(extra=extra):
                    with self.assertRaises(overfit_guard.ConfigError):
                        overfit_guard.load_config(p)

    def test_cli_output_path_collision_atomic_embed_and_ethan_audit_branding(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "fr.csv",
                ["multiplier", "metric"],
                [{"multiplier": 1.0, "metric": 1.5}, {"multiplier": 2.0, "metric": 1.2}],
            )
            cfg = root / "cfg.toml"
            cfg.write_text(
                '[project]\nname = "brand-check"\n[inputs.friction_stress]\nfile = "fr.csv"\n',
                encoding="utf-8",
            )
            # Same path for --json and --markdown rejected before writing
            same = root / "out.txt"
            with redirect_stderr(io.StringIO()):
                rc = overfit_guard.main(["--config", str(cfg), "--json", str(same), "--markdown", str(same)])
            self.assertEqual(rc, 2)
            self.assertFalse(same.exists())

            # Failed --embed must NOT leave partial --json or --markdown on disk
            out_json = root / "audit.json"
            out_md = root / "audit.md"
            bad_html = root / "bad.html"
            bad_html.write_text("<html></html>", encoding="utf-8")
            with redirect_stderr(io.StringIO()):
                rc2 = overfit_guard.main([
                    "--config", str(cfg),
                    "--json", str(out_json),
                    "--markdown", str(out_md),
                    "--embed", str(bad_html),
                ])
            self.assertEqual(rc2, 2)
            self.assertFalse(out_json.exists())
            self.assertFalse(out_md.exists())

            # Valid run produces ethan-audit branding and works with unquoted HTML id
            ok_html = root / "ok.html"
            ok_html.write_text(
                "<html><script id=overfit-guard-data type=application/json>{}</script></html>",
                encoding="utf-8",
            )
            with redirect_stdout(io.StringIO()):
                rc3 = overfit_guard.main([
                    "--config", str(cfg),
                    "--json", str(out_json),
                    "--markdown", str(out_md),
                    "--embed", str(ok_html),
                ])
            self.assertEqual(rc3, 0)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(data["meta"]["tool"], "ethan-audit")
            md = out_md.read_text(encoding="utf-8")
            self.assertIn("# ethan-audit 过拟合审计报告", md)
            self.assertIn("_由 ethan-audit 生成", md)
            self.assertIn("brand-check", ok_html.read_text(encoding="utf-8"))

    def test_namespace_isolation_no_legacy_top_level_modules(self) -> None:
        legacy = [
            "io_formats.py",
            "io_loaders.py",
            "math_core.py",
            "stats_math.py",
            "resampling.py",
            "cscv.py",
            "layers_core.py",
            "layers_and_report.py",
            "definitions.py",
        ]
        for fname in legacy:
            self.assertFalse((SCRIPTS_DIR / fname).exists(), f"Legacy top-level module still present: {fname}")
        self.assertTrue((SCRIPTS_DIR / "overfit_guard.py").is_file())
        self.assertTrue((SCRIPTS_DIR / "ethan_audit" / "records.py").is_file())

    def test_cscv_is_tie_permutation_and_small_tied_wilcoxon(self) -> None:
        # IS tie permutation invariance
        blocks_ab = [[[0.0, 0.0], [0.0, 0.0]], [[0.01, 0.01], [-0.01, -0.01]]]
        blocks_ba = [[[0.0, 0.0], [0.0, 0.0]], [[-0.01, -0.01], [0.01, 0.01]]]
        res_ab = cscv.cscv_pbo(blocks_ab, ["A", "B"], metric="mean")
        res_ba = cscv.cscv_pbo(blocks_ba, ["B", "A"], metric="mean")
        self.assertAlmostEqual(res_ab["pbo"], res_ba["pbo"], places=12)

        # Small tied Wilcoxon exact conditional sign-flip p = 1 / 2^3 = 0.125
        w = stats_math.wilcoxon_signed_rank([0.01, 0.01, 0.01], zero_tol=1e-12)
        self.assertEqual(w["method"], "exact_dp_tied")
        self.assertAlmostEqual(w["p_greater"], 0.125, places=12)


if __name__ == "__main__":
    unittest.main()
