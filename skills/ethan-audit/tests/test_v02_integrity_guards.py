"""Regression tests for v0.2.0 statistical integrity and fail-closed guards."""

from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import cscv  # noqa: E402
import io_loaders  # noqa: E402
import layers_and_report  # noqa: E402
import layers_core  # noqa: E402
import overfit_guard  # noqa: E402


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


class TestV02IntegrityGuards(unittest.TestCase):
    def test_l2_explicit_split_period_out_of_range_returns_unavailable(self) -> None:
        mat = io_loaders.PeriodReturnMatrix(
            periods=[f"2026-0{m}" for m in range(1, 7)],
            baseline_name="base",
            baseline_log=[0.01] * 6,
            trials_log={"cand": [0.02] * 6},
            return_type="log",
            block_labels=None,
            group_labels=None,
        )
        cfg = {
            "analysis": {
                "periods_per_year": 12.0,
                "discovery_ratio": 0.7,
                "split_period": "2026-07",
                "cscv_blocks": 2,
            }
        }
        res = layers_core.eval_layer2(mat, "cand", cfg)
        self.assertEqual(res["signal"], "unavailable")
        self.assertEqual(res["requested_split_period"], "2026-07")
        self.assertEqual(res["discovery_n"], 6)
        self.assertEqual(res["holdout_n"], 0)

        cfg_early = {**cfg, "analysis": {**cfg["analysis"], "split_period": "2026-02"}}
        res_early = layers_core.eval_layer2(mat, "cand", cfg_early)
        self.assertEqual(res_early["signal"], "unavailable")
        self.assertEqual(res_early["discovery_n"], 1)

    def test_l6_friction_missing_1x_returns_unavailable(self) -> None:
        fr = io_loaders.FrictionStressData(rows=[{"multiplier": 2.0, "metric": 0.2}])
        cfg = {
            "inputs": {"friction_stress": {"file": "f.csv"}},
            "thresholds": {"friction_2x_retention_min": 0.5, "transfer_tr_min": 0.25},
        }
        res = layers_and_report.eval_layer6(fr, None, cfg)
        self.assertEqual(res["signal"], "unavailable")
        self.assertEqual(res["friction_stress"]["status"], "unavailable")
        self.assertNotIn("retention_at_2x", res["friction_stress"])

    def test_l6_transfer_unmatched_source_and_missing_explicit_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "t1.csv",
                ["domain", "candidate_metric"],
                [
                    {"domain": "A", "candidate_metric": 10.0},
                    {"domain": "B", "candidate_metric": 1.0},
                ],
            )
            tr1 = io_loaders.load_transfer_matrix(
                {"file": "t1.csv", "source_domain": "ETH"}, root
            )
            cfg1 = {
                "inputs": {"cross_domain_transfer": {"file": "t1.csv", "source_domain": "ETH"}},
                "thresholds": {"friction_2x_retention_min": 0.5, "transfer_tr_min": 0.25},
            }
            res1 = layers_and_report.eval_layer6(None, tr1, cfg1)
            self.assertEqual(res1["signal"], "unavailable")
            self.assertEqual(res1["cross_domain_transfer"]["status"], "unavailable")

            # Explicit untouched_col with blank value must NOT default to True
            _write_csv(
                root / "t2.csv",
                ["domain", "candidate_metric", "is_untouched"],
                [
                    {"domain": "ETH", "candidate_metric": 1.5, "is_untouched": "false"},
                    {"domain": "SOL", "candidate_metric": 1.1, "is_untouched": ""},
                ],
            )
            tr2 = io_loaders.load_transfer_matrix(
                {"file": "t2.csv", "source_domain": "ETH", "untouched_col": "is_untouched"}, root
            )
            res2 = layers_and_report.eval_layer6(None, tr2, cfg1)
            self.assertEqual(res2["signal"], "unavailable")
            self.assertEqual(res2["cross_domain_transfer"]["untouched_evidence_missing_domains"], ["SOL"])

    def test_duplicate_identities_rejected_across_loaders(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Wide duplicate period
            _write_csv(
                root / "wide.csv",
                ["period", "baseline", "cand"],
                [
                    {"period": "2026-01", "baseline": 0.01, "cand": 0.02},
                    {"period": "2026-01", "baseline": 0.01, "cand": -0.02},
                ],
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_period_returns({"file": "wide.csv", "format": "wide"}, root)

            # Long duplicate (period, variant)
            _write_csv(
                root / "long.csv",
                ["period", "variant", "return"],
                [
                    {"period": "2026-01", "variant": "baseline", "return": 0.01},
                    {"period": "2026-01", "variant": "cand", "return": 0.1},
                    {"period": "2026-01", "variant": "cand", "return": -0.1},
                ],
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_period_returns({"file": "long.csv", "format": "long"}, root)

            # Paired trade_cycles duplicate trade_id
            _write_csv(
                root / "paired.csv",
                ["trade_id", "baseline_ret", "candidate_ret"],
                [
                    {"trade_id": "T1", "baseline_ret": 0.01, "candidate_ret": 0.02},
                    {"trade_id": "T1", "baseline_ret": 0.01, "candidate_ret": -0.02},
                ],
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_trade_cycles({"file": "paired.csv"}, root)

            # Split trade_cycles duplicate trade_id
            _write_csv(
                root / "b.csv",
                ["trade_id", "return"],
                [{"trade_id": "T1", "return": 0.01}, {"trade_id": "T1", "return": 0.02}],
            )
            _write_csv(root / "c.csv", ["trade_id", "return"], [{"trade_id": "T1", "return": 0.03}])
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_trade_cycles({"baseline_file": "b.csv", "candidate_file": "c.csv"}, root)

            # Duplicate domain in transfer matrix
            _write_csv(
                root / "tr.csv",
                ["domain", "candidate_metric"],
                [{"domain": "ETH", "candidate_metric": 1.0}, {"domain": "ETH", "candidate_metric": 2.0}],
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_transfer_matrix({"file": "tr.csv"}, root)

    def test_l5_explicit_candidate_outside_grid_returns_unavailable(self) -> None:
        grid = io_loaders.ParamGridData(
            param_cols=["x"],
            metric_col="sharpe",
            rows=[{"x": 1.0, "sharpe": 0.8}, {"x": 2.0, "sharpe": 1.0}, {"x": 3.0, "sharpe": 1.2}],
            baseline_metric=0.5,
            candidate_params={"x": 100.0},
        )
        cfg = {
            "analysis": {"plateau_neighborhood_pct": 0.2},
            "thresholds": {"plateau_prr_min": 0.7, "cliff_drop_max": 0.5},
        }
        res = layers_and_report.eval_layer5(grid, cfg)
        self.assertEqual(res["signal"], "unavailable")
        self.assertEqual(res["requested_candidate_params"], {"x": 100.0})

    def test_l1_and_l3_ruin_equity_return_does_not_fabricate_compounding(self) -> None:
        trades = io_loaders.TradeCycleTable(
            trade_ids=["T1", "T2", "T3"],
            baseline_1x=[0.01, 0.01, 0.01],
            candidate_1x=[-1.0, 1.0, 0.05],
            baseline_eq=[0.01, 0.01, 0.01],
            candidate_eq=[-1.0, 1.0, 0.05],
            periods=None,
            inner_shared=3,
            cand_only=0,
            base_only=0,
        )
        cfg = {
            "analysis": {"noise_deadband": 0.0001, "ex_top_k": [1, 3], "cscv_blocks": 2},
            "thresholds": {"max_single_period_share": 0.55},
        }
        l1 = overfit_guard._sanitize_json(layers_core.eval_layer1(trades, None, "cand", cfg))
        self.assertTrue(l1["ruin_detected"])
        self.assertTrue(l1["cand_ruined"])
        self.assertEqual(l1["signal"], "warning")
        self.assertIsNone(l1["delta_log_wealth"])
        self.assertIsNone(l1["cand_log_wealth"])

        l3 = layers_core.eval_layer3(trades, None, "cand", cfg)
        self.assertEqual(l3["ex_top_k_status"], "unavailable_due_to_ruin")
        self.assertEqual(l3["signal"], "warning")
        self.assertEqual(l3["ex_top_k"]["ex_top_k"], {})

    def test_reserved_dsr_scenario_names_rejected(self) -> None:
        for reserved in ("n_eff_pr", "n_eff_entropy", "pool_raw_M"):
            with self.subTest(reserved=reserved), tempfile.TemporaryDirectory() as tmp:
                cfg_path = Path(tmp) / "bad.json"
                cfg_path.write_text(
                    json.dumps(
                        {
                            "project": {"name": "x"},
                            "inputs": {"friction_stress": {"file": "f.csv"}},
                            "analysis": {"trial_count_scenarios": {reserved: 1000}},
                        }
                    ),
                    encoding="utf-8",
                )
                with self.assertRaises(overfit_guard.ConfigError):
                    overfit_guard.load_config(cfg_path)

    def test_cscv_purge_boundary_block_len_6_vs_7(self) -> None:
        # purge_bars=1 requires block length > 2*1 + 4 = 6
        blocks_len6 = [[[0.01 * (i + 1) for i in range(6)], [-0.01 * (i + 1) for i in range(6)]] for _ in range(4)]
        res6 = cscv.cscv_pbo(blocks_len6, ["a", "b"], metric="sharpe", purge_bars=1)
        self.assertEqual(res6["status"], "unavailable")
        self.assertEqual(res6["requested_purge_bars_per_side"], 1)
        self.assertEqual(res6["applied_purge_bars_per_side"], 0)
        self.assertNotIn("pbo", res6)

        blocks_len7 = [[[0.01 * (i + 1) for i in range(7)], [-0.01 * (i + 1) for i in range(7)]] for _ in range(4)]
        res7 = cscv.cscv_pbo(blocks_len7, ["a", "b"], metric="sharpe", purge_bars=1)
        self.assertEqual(res7["status"], "ok")
        self.assertEqual(res7["applied_purge_bars_per_side"], 1)
        self.assertEqual(res7["purged_blocks_count"], 4)
        self.assertIn("pbo", res7)

    def test_p0_omitted_untouched_col_never_fabricates_oos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "t.csv",
                ["domain", "candidate_metric"],
                [
                    {"domain": "ETH", "candidate_metric": 1.5},
                    {"domain": "SOL", "candidate_metric": 1.2},
                ],
            )
            tr = io_loaders.load_transfer_matrix({"file": "t.csv", "source_domain": "ETH"}, root)
            cfg = {
                "inputs": {"cross_domain_transfer": {"file": "t.csv", "source_domain": "ETH"}},
                "thresholds": {"friction_2x_retention_min": 0.5, "transfer_tr_min": 0.25},
            }
            res = layers_and_report.eval_layer6(None, tr, cfg)
            self.assertEqual(res["signal"], "unavailable")
            self.assertEqual(res["cross_domain_transfer"]["status"], "unavailable")
            self.assertEqual(res["cross_domain_transfer"]["untouched_evidence_missing_domains"], ["SOL"])

    def test_p0_non_monotonic_and_unorderable_periods_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "rev.csv",
                ["period", "baseline", "cand"],
                [
                    {"period": "2026-01-03", "baseline": 0.01, "cand": 0.02},
                    {"period": "2026-01-02", "baseline": 0.01, "cand": 0.02},
                    {"period": "2026-01-01", "baseline": 0.01, "cand": 0.02},
                ],
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_period_returns({"file": "rev.csv", "format": "wide"}, root)

            _write_csv(
                root / "bad_lbl.csv",
                ["period", "baseline", "cand"],
                [
                    {"period": "alpha", "baseline": 0.01, "cand": 0.02},
                    {"period": "beta", "baseline": 0.01, "cand": 0.02},
                ],
            )
            with self.assertRaises(io_loaders.LoaderError):
                io_loaders.load_period_returns({"file": "bad_lbl.csv", "format": "wide"}, root)

    def test_p0_period_return_unit_percent_and_quantiles(self) -> None:
        import math
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "pct.csv",
                ["period", "baseline", "cand"],
                [
                    {"period": "2026-01-01", "baseline": 1.0, "cand": 2.0},
                    {"period": "2026-01-02", "baseline": -0.5, "cand": 1.0},
                ],
            )
            mat = io_loaders.load_period_returns(
                {"file": "pct.csv", "format": "wide", "return_type": "simple", "return_unit": "percent"},
                root,
            )
            self.assertEqual(mat.return_unit, "percent")
            self.assertAlmostEqual(mat.baseline_log[0], math.log1p(0.01), places=12)
            self.assertAlmostEqual(mat.trials_log["cand"][0], math.log1p(0.02), places=12)
            self.assertIsNotNone(mat.raw_return_quantiles)
            self.assertIsNotNone(mat.log_return_quantiles)

    def test_p0_multi_trial_requires_explicit_candidate_and_non_positive_source_warns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _write_csv(
                root / "p.csv",
                ["period", "baseline", "t1", "t2"],
                [
                    {"period": f"2026-01-0{i}", "baseline": 0.01, "t1": 0.02, "t2": 0.03}
                    for i in range(1, 7)
                ],
            )
            cfg_path = root / "c.toml"
            cfg_path.write_text(
                '[project]\nname = "no-cand"\n[inputs.period_returns]\nfile = "p.csv"\n',
                encoding="utf-8",
            )
            cfg = overfit_guard.load_config(cfg_path)
            with self.assertRaises(io_loaders.LoaderError):
                layers_and_report.run_audit(cfg, root)

            # Non-positive source domain metric must NOT look like positive transfer ratio (-0.8 / -1.0 = +0.8)
            tr = io_loaders.TransferData(
                rows=[
                    {"domain": "SRC", "candidate_metric": -1.0, "is_source": True, "untouched": False},
                    {"domain": "TGT", "candidate_metric": -0.8, "is_source": False, "untouched": True},
                ]
            )
            res = layers_and_report.eval_layer6(
                None,
                tr,
                {
                    "inputs": {"cross_domain_transfer": {"file": "x.csv"}},
                    "thresholds": {"friction_2x_retention_min": 0.5, "transfer_tr_min": 0.25},
                },
            )
            self.assertEqual(res["signal"], "warning")
            self.assertTrue(res["cross_domain_transfer"]["source_metric_non_positive"])
            self.assertTrue(res["cross_domain_transfer"]["lie_detector_alert"])

            # Non-positive 1x friction base must NOT divide negative/negative into +150% clear
            fr_neg = io_loaders.FrictionStressData(
                rows=[{"multiplier": 1.0, "metric": -1.0}, {"multiplier": 2.0, "metric": -1.5}]
            )
            res_fr = layers_and_report.eval_layer6(
                fr_neg,
                None,
                {
                    "inputs": {"friction_stress": {"file": "f.csv"}},
                    "thresholds": {"friction_2x_retention_min": 0.5, "transfer_tr_min": 0.25},
                },
            )
            self.assertEqual(res_fr["signal"], "warning")
            self.assertTrue(res_fr["friction_stress"]["base_1x_non_positive"])
            self.assertIsNone(res_fr["friction_stress"]["retention_at_2x"])

            # Pure ISO date vs timezone-aware ISO datetime must not silently mix
            k_date = io_loaders.parse_period_sort_key("2025-03-08")
            k_next = io_loaders.parse_period_sort_key("2025-03-09")
            self.assertEqual(k_date[0], "date")
            self.assertLess(k_date[1], k_next[1])
            k_utc = io_loaders.parse_period_sort_key("2025-03-08T00:00:00Z")
            self.assertEqual(k_utc[0], "datetime_utc")


if __name__ == "__main__":
    unittest.main()
