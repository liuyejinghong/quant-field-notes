"""End-to-end tests for overfit-guard CLI, fail-closed config, loaders, and 6 layers."""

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
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ethan_audit import io_loaders  # noqa: E402
import overfit_guard  # noqa: E402


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _build_synthetic_suite(root: Path, *, overfit_mode: bool) -> Path:
    rng = random.Random(101 if not overfit_mode else 202)
    n_days = 480
    years = ["2022", "2023", "2024", "2025"]
    period_rows = []
    for i in range(n_days):
        yr = years[i // 120]
        half = f"{yr}-H{1 if (i % 120) < 60 else 2}"
        p_label = f"{yr}-D{(i % 120) + 1:03d}"
        base_r = rng.gauss(0.0005, 0.01)
        if not overfit_mode:
            cand_r = base_r + rng.gauss(0.0028, 0.005)
        else:
            # Overfit candidate: big positive spike in discovery only, negative in holdout
            drift = 0.0035 if i < 336 else -0.0040
            cand_r = base_r + rng.gauss(drift, 0.008)
        row: dict[str, object] = {
            "period": p_label,
            "block": half,
            "year": yr,
            "baseline": f"{base_r:.6f}",
            "cand_main": f"{cand_r:.6f}",
        }
        for k in range(1, 7):
            row[f"trial_{k}"] = f"{base_r + rng.gauss(-0.0002 * k, 0.009):.6f}"
        period_rows.append(row)

    _write_csv(
        root / "periods.csv",
        ["period", "block", "year", "baseline", "cand_main", *[f"trial_{k}" for k in range(1, 7)]],
        period_rows,
    )

    trade_rows = []
    for i in range(60):
        b = rng.gauss(0.004, 0.015)
        if not overfit_mode:
            c = b + rng.gauss(0.009, 0.008)
        else:
            # Single giant outlier trade, rest negative
            c = b + (0.45 if i == 5 else -0.008)
        trade_rows.append({"trade_id": f"T{i:03d}", "baseline_ret": f"{b:.6f}", "candidate_ret": f"{c:.6f}"})
    _write_csv(root / "trades.csv", ["trade_id", "baseline_ret", "candidate_ret"], trade_rows)

    grid_rows = []
    for p1 in (20.0, 30.0, 40.0, 50.0, 60.0):
        for p2 in (1.5, 2.0, 2.5, 3.0, 3.5):
            if not overfit_mode:
                metric = 1.60 - 0.003 * abs(p1 - 40.0) - 0.05 * abs(p2 - 2.5)
            else:
                metric = 2.10 if (p1 == 40.0 and p2 == 2.5) else 0.35
            grid_rows.append({"lookback": p1, "stop_mult": p2, "sharpe": f"{metric:.4f}"})
    _write_csv(root / "grid.csv", ["lookback", "stop_mult", "sharpe"], grid_rows)

    friction_rows = (
        [
            {"multiplier": 1.0, "metric": 1.60, "extra_bps": 0},
            {"multiplier": 1.5, "metric": 1.44, "extra_bps": 4},
            {"multiplier": 2.0, "metric": 1.28, "extra_bps": 8},
            {"multiplier": 3.0, "metric": 0.96, "extra_bps": 16},
        ]
        if not overfit_mode
        else [
            {"multiplier": 1.0, "metric": 1.50, "extra_bps": 0},
            {"multiplier": 1.5, "metric": 0.70, "extra_bps": 4},
            {"multiplier": 2.0, "metric": -0.10, "extra_bps": 8},
        ]
    )
    _write_csv(root / "friction.csv", ["multiplier", "metric", "extra_bps"], friction_rows)

    transfer_rows = (
        [
            {"domain": "asset_a", "candidate_metric": 1.60, "baseline_metric": 0.90, "untouched": "false"},
            {"domain": "asset_b", "candidate_metric": 1.15, "baseline_metric": 0.80, "untouched": "true"},
            {"domain": "asset_c", "candidate_metric": 1.05, "baseline_metric": 0.75, "untouched": "true"},
        ]
        if not overfit_mode
        else [
            {"domain": "asset_a", "candidate_metric": 1.80, "baseline_metric": 0.90, "untouched": "false"},
            {"domain": "asset_b", "candidate_metric": -0.20, "baseline_metric": 0.80, "untouched": "true"},
            {"domain": "asset_c", "candidate_metric": 0.10, "baseline_metric": 0.75, "untouched": "true"},
        ]
    )
    _write_csv(root / "transfer.csv", ["domain", "candidate_metric", "baseline_metric", "untouched"], transfer_rows)

    cfg = root / "config.toml"
    cfg.write_text(
        """
[project]
name = "synthetic-strategy"
candidate = "cand_main"
baseline = "baseline"

[inputs.period_returns]
file = "periods.csv"
format = "wide"
return_type = "log"
block_col = "block"
group_col = "year"

[inputs.trade_cycles]
file = "trades.csv"
return_unit = "decimal"

[inputs.param_grid]
file = "grid.csv"
param_cols = ["lookback", "stop_mult"]
metric_col = "sharpe"
baseline_metric = 0.90

[inputs.param_grid.candidate_params]
lookback = 40.0
stop_mult = 2.5

[inputs.friction_stress]
file = "friction.csv"
extra_bps_col = "extra_bps"

[inputs.cross_domain_transfer]
file = "transfer.csv"
source_domain = "asset_a"
untouched_col = "untouched"

[analysis]
periods_per_year = 252.0
noise_deadband = 0.0001
discovery_ratio = 0.70
cscv_blocks = 8
purge_bars = 3
bootstrap_samples = 400
seed = 42

[analysis.trial_count_scenarios]
cumulative_50 = 50
""",
        encoding="utf-8",
    )
    return cfg


class TestOverfitGuardEndToEnd(unittest.TestCase):
    def test_config_fail_closed_unknown_keys_and_bad_values(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.toml"
            p.write_text('[project]\nname = "x"\nunknown_key = 1\n[inputs.friction_stress]\nfile = "a.csv"\n', encoding="utf-8")
            with self.assertRaises(overfit_guard.ConfigError):
                overfit_guard.load_config(p)

            p2 = Path(tmp) / "odd_blocks.toml"
            p2.write_text(
                '[project]\nname = "x"\n[inputs.friction_stress]\nfile = "a.csv"\n[analysis]\ncscv_blocks = 7\n',
                encoding="utf-8",
            )
            with self.assertRaises(overfit_guard.ConfigError):
                overfit_guard.load_config(p2)

    def test_loaders_long_csv_jsonl_separate_trades_and_parquet(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Long-format JSONL period returns with simple returns
            jsonl = root / "long.jsonl"
            records = []
            for i in range(10):
                records.append({"period": f"2025-01-{i+1:02d}", "variant": "base", "return": 0.001})
                records.append({"period": f"2025-01-{i+1:02d}", "variant": "c1", "return": 0.003})
            jsonl.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
            mat = io_loaders.load_period_returns(
                {"file": "long.jsonl", "format": "long", "return_type": "simple", "baseline_col": "base"},
                root,
            )
            self.assertEqual(len(mat.periods), 10)
            self.assertAlmostEqual(mat.trials_log["c1"][0], math.log1p(0.003), places=12)

            # Separate trade files with percent unit
            (root / "base_t.json").write_text(
                json.dumps([{"trade_id": "1", "return": 1.0}, {"trade_id": "2", "return": -0.5}]),
                encoding="utf-8",
            )
            (root / "cand_t.json").write_text(
                json.dumps([{"trade_id": "1", "return": 1.5}, {"trade_id": "3", "return": 2.0}]),
                encoding="utf-8",
            )
            tbl = io_loaders.load_trade_cycles(
                {
                    "baseline_file": "base_t.json",
                    "candidate_file": "cand_t.json",
                    "return_unit": "percent",
                    "pairing_policy": "opportunity_union_zero",
                },
                root,
            )
            self.assertEqual((tbl.inner_shared, tbl.cand_only, tbl.base_only), (1, 1, 1))
            self.assertAlmostEqual(tbl.candidate_1x[0], 0.015, places=12)

            # Parquet without pyarrow raises clear LoaderError
            pq_path = root / "dummy.parquet"
            pq_path.write_bytes(b"PAR1")
            with mock.patch.dict(sys.modules, {"pyarrow": None, "pyarrow.parquet": None}):
                with self.assertRaises(io_loaders.LoaderError) as ctx:
                    io_loaders.read_records(pq_path)
                self.assertIn("pyarrow", str(ctx.exception))

            # If pyarrow IS installed in this environment, verify real parquet reading too
            try:
                import pyarrow as pa  # type: ignore[import-not-found]
                import pyarrow.parquet as pq  # type: ignore[import-not-found]
            except ImportError:
                pa = None
                pq = None
            if pa is not None and pq is not None:
                real_pq = root / "real.parquet"
                pq.write_table(pa.table({"multiplier": [1.0, 2.0], "metric": [1.2, 0.9]}), real_pq)
                loaded = io_loaders.load_friction_stress({"file": "real.parquet"}, root)
                self.assertEqual(len(loaded.rows), 2)
                self.assertAlmostEqual(loaded.rows[1]["metric"], 0.9, places=6)

    def test_cli_full_6_layers_genuine_vs_overfit_and_embed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            good_cfg = _build_synthetic_suite(root / "good", overfit_mode=False)
            out_json = root / "good_out.json"
            out_md = root / "good_out.md"
            html = root / "page.html"
            html.write_text(
                '<html><body><script id="overfit-guard-data" type="application/json">{}</script></body></html>',
                encoding="utf-8",
            )

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = overfit_guard.main([
                    "--config", str(good_cfg),
                    "--json", str(out_json),
                    "--markdown", str(out_md),
                    "--embed", str(html),
                ])
            self.assertEqual(rc, 0)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(data["schema_version"], 2)
            self.assertNotIn("composite_score", data["meta"])
            self.assertNotIn("definitions", data)
            self.assertNotIn("definition_metadata", data)
            self.assertIn("L4.dsr", data["checks"])
            self.assertEqual(data["checks"]["L4.dsr"]["definition_ref"], "L4.dsr")
            self.assertEqual(data["layers"]["layer1_compounding_edge"]["signal"], "clear")
            self.assertEqual(data["layers"]["layer5_parameter_plateau"]["signal"], "clear")
            self.assertFalse(data["layers"]["layer6_friction_and_transfer"]["cross_domain_transfer"]["lie_detector_alert"])
            self.assertIn("六层总览", out_md.read_text(encoding="utf-8"))
            self.assertIn("synthetic-strategy", html.read_text(encoding="utf-8"))

            # --include-definitions embeds static definitions & metadata on demand
            inc_json = root / "good_with_defs.json"
            with redirect_stdout(io.StringIO()):
                rc_defs = overfit_guard.main([
                    "--config", str(good_cfg),
                    "--json", str(inc_json),
                    "--include-definitions",
                ])
            self.assertEqual(rc_defs, 0)
            defs_data = json.loads(inc_json.read_text(encoding="utf-8"))
            self.assertIn("L4.dsr", defs_data["definitions"])
            self.assertIn("source_url", defs_data["definition_metadata"]["L4.spa"])

            # Overfit scenario must trigger warnings on L2, L3, L5, L6
            bad_cfg = _build_synthetic_suite(root / "bad", overfit_mode=True)
            bad_json = root / "bad_out.json"
            with redirect_stdout(io.StringIO()):
                rc_bad = overfit_guard.main(["--config", str(bad_cfg), "--json", str(bad_json)])
            self.assertEqual(rc_bad, 0)
            bad = json.loads(bad_json.read_text(encoding="utf-8"))
            self.assertEqual(bad["layers"]["layer2_temporal_consistency"]["signal"], "warning")
            self.assertEqual(bad["layers"]["layer3_outlier_jackknife"]["signal"], "warning")
            self.assertTrue(bad["layers"]["layer5_parameter_plateau"]["cliff_detected"])
            self.assertEqual(bad["layers"]["layer5_parameter_plateau"]["signal"], "warning")
            self.assertTrue(bad["layers"]["layer6_friction_and_transfer"]["cross_domain_transfer"]["lie_detector_alert"])
            self.assertEqual(bad["layers"]["layer6_friction_and_transfer"]["signal"], "warning")

            # Stdout JSON mode when no output flags are given
            stdout_buf = io.StringIO()
            with redirect_stdout(stdout_buf):
                rc_stdout = overfit_guard.main(["--config", str(good_cfg)])
            self.assertEqual(rc_stdout, 0)
            stdout_payload = json.loads(stdout_buf.getvalue())
            self.assertEqual(stdout_payload["meta"]["project"], "synthetic-strategy")

            # Missing embed target returns exit code 2
            bad_html = root / "missing.html"
            bad_html.write_text("<html></html>", encoding="utf-8")
            with redirect_stderr(io.StringIO()):
                rc_err = overfit_guard.main(["--config", str(good_cfg), "--embed", str(bad_html)])
            self.assertEqual(rc_err, 2)


if __name__ == "__main__":
    unittest.main()
