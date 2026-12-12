"""Comprehensive v0.3 tests: v2 contract, provenance/handoff, CLI, optimization & calibration."""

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

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SKILL_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ethan_audit import (  # noqa: E402
    contract,
    cscv,
    io_loaders,
    layers_and_report,
    layers_core,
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


def _naive_spa_oracle(
    excess_columns: list[list[float]],
    mean_block_len: float,
    boot_runs: list[list[tuple[int, int]]],
) -> dict[str, float]:
    """Reference O(B*M) SPA implementation for verifying O(B) streaming equivalence."""
    m_count = len(excess_columns)
    n_obs = len(excess_columns[0])
    b_count = len(boot_runs)
    sqrt_t = math.sqrt(n_obs)
    d_bar = [math.fsum(col) / n_obs for col in excess_columns]
    boot_means: list[list[float]] = []
    for runs in boot_runs:
        row: list[float] = []
        for col in excess_columns:
            col2 = col + col
            tot = 0.0
            for st, ln in runs:
                tot += math.fsum(col2[st : st + ln])
            row.append(tot / n_obs)
        boot_means.append(row)
    omega_sq = resampling.hansen_hac_long_run_var(excess_columns, mean_block_len)
    omega = [math.sqrt(v) for v in omega_sq]
    t_vec = [sqrt_t * d_bar[m] / omega[m] for m in range(m_count)]
    t_obs = max(0.0, max(t_vec))
    c_thresh = math.sqrt(2.0 * math.log(max(math.log(max(n_obs, 3)), 1.0001)))
    mu_l = [min(0.0, d_bar[m]) for m in range(m_count)]
    mu_c = [d_bar[m] if t_vec[m] < -c_thresh else 0.0 for m in range(m_count)]
    mu_u = [0.0] * m_count

    def _p(mu_null: list[float]) -> float:
        ge = 0
        for b in range(b_count):
            mx = max(0.0, max(sqrt_t * (boot_means[b][m] - d_bar[m] + mu_null[m]) / omega[m] for m in range(m_count)))
            if mx >= t_obs:
                ge += 1
        return (1 + ge) / (b_count + 1)

    v_rc_obs = max(0.0, max(sqrt_t * d_bar[m] for m in range(m_count)))
    rc_ge = sum(
        1
        for b in range(b_count)
        if max(0.0, max(sqrt_t * (boot_means[b][m] - d_bar[m]) for m in range(m_count))) >= v_rc_obs
    )
    return {
        "p_lower": _p(mu_l),
        "p_consistent": _p(mu_c),
        "p_upper": _p(mu_u),
        "p_white_rc": (1 + rc_ge) / (b_count + 1),
    }


def run_null_maxt_calibration(*, n_seeds: int = 200, m_trials: int = 6, t_obs: int = 80, n_boot: int = 120) -> dict[str, float]:
    """Configurable Monte Carlo calibration helper for joint maxT 5% FWER under global null."""
    fp_joint = 0
    fp_naive = 0
    for seed in range(n_seeds):
        rng = random.Random(10000 + seed)
        cols = [[rng.gauss(0.0, 0.01) for _ in range(t_obs)] for _ in range(m_trials)]
        names = [f"m{i}" for i in range(m_trials)]
        # Post-hoc cherry-pick the best in-sample trial as candidate
        means = [math.fsum(c) / t_obs for c in cols]
        best_i = max(range(m_trials), key=lambda i: means[i])
        spa = resampling.hansen_spa_test(
            cols, names, mean_block_len=2.0, n_boot=n_boot, seed=seed + 1, candidate_name=names[best_i]
        )
        if spa["p_adj_candidate"] <= 0.05:
            fp_joint += 1
        # Compare against unadjusted single-strategy normal z-test on the cherry-picked winner
        if spa["candidate_t_hac"] >= stats_math.norm_ppf(0.95):
            fp_naive += 1
    return {
        "n_seeds": float(n_seeds),
        "joint_maxt_fpr": fp_joint / n_seeds,
        "naive_cherry_pick_fpr": fp_naive / n_seeds,
    }


class TestV03ContractAndCLI(unittest.TestCase):
    def test_demo_bundle_contract_brief_budget_show_and_explain(self) -> None:
        demo_cfg = SKILL_DIR / "examples" / "overfit-guard.toml"
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "run-demo"
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = overfit_guard.main([
                    "run",
                    "--config", str(demo_cfg),
                    "--out", str(out_dir),
                    "--brief",
                ])
            self.assertEqual(rc, 0)
            brief_stdout = buf.getvalue().strip()
            brief = json.loads(brief_stdout)
            brief_disk = (out_dir / "brief.json").read_text(encoding="utf-8")
            self.assertEqual(brief["v"], 2)
            self.assertEqual(brief["tool"], "ethan-audit")
            self.assertEqual(brief["profile"], "core")
            self.assertLessEqual(len(brief_disk), 2500, f"brief.json too large: {len(brief_disk)} chars")

            # Verify all 3-tier bundle files exist
            for rel in (
                "brief.json",
                "report.json",
                "report.md",
                "handoff.json",
                "provenance.json",
                "resolved-config.json",
                "details/L1.json",
                "details/L2.json",
                "details/L3.json",
                "details/L4.json",
                "details/L5.json",
                "details/L6.json",
            ):
                self.assertTrue((out_dir / rel).is_file(), f"Missing bundle file {rel}")
            self.assertFalse((out_dir / "definitions.json").exists())

            report = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["schema_version"], 2)
            self.assertEqual(report["tool"], "ethan-audit")
            self.assertEqual(report["tool_version"], (SKILL_DIR / "VERSION").read_text(encoding="utf-8").strip())
            self.assertNotIn("composite_score", report["meta"])
            self.assertNotIn("scoring_policy", report["meta"])
            self.assertNotIn("definitions", report)
            self.assertNotIn("definition_metadata", report)
            self.assertNotIn("dsr_abs_primary", report["layers"]["layer4_multiple_testing"])
            self.assertNotIn("dsr_excess_primary", report["layers"]["layer4_multiple_testing"])

            # Verify v2 check invariants across every emitted check
            for cid, chk in report["checks"].items():
                sig = chk["status"]["signal"]
                ev = chk["status"]["evidence"]
                cov_st = chk["coverage"]["state"]
                self.assertIn(sig, contract.VALID_SIGNALS, cid)
                self.assertIn(ev, contract.VALID_EVIDENCE_LEVELS, cid)
                self.assertIn(cov_st, contract.VALID_COVERAGE_STATES, cid)
                if cov_st == "unavailable":
                    self.assertIsNone(sig, cid)
                    self.assertEqual(ev, "none", cid)
                if ev == "none":
                    self.assertIsNone(sig, cid)

            # Verify ask-ethan minimal handoff fields
            handoff = json.loads((out_dir / "handoff.json").read_text(encoding="utf-8"))
            for key in (
                "run_id",
                "strategy_version",
                "dataset_hash",
                "candidate",
                "baseline",
                "return_unit",
                "time_basis",
                "trial_count",
                "holdout_status",
            ):
                self.assertIn(key, handoff)

            # Verify `show` subcommand (brief, --check L4, --exceptions)
            s_buf = io.StringIO()
            with redirect_stdout(s_buf):
                rc_s = overfit_guard.main(["show", str(out_dir), "--check", "L4"])
            self.assertEqual(rc_s, 0)
            s_data = json.loads(s_buf.getvalue())
            self.assertIn("L4.dsr", s_data["checks"])
            self.assertIn("L4.maxt_joint", s_data["checks"])
            self.assertIn("L4.sr_hac", s_data["checks"])
            self.assertIsInstance(s_data["detail"], dict)
            self.assertIn("per_trial", s_data["detail"]["cscv_pbo"])

            ex_buf = io.StringIO()
            with redirect_stdout(ex_buf):
                rc_ex = overfit_guard.main(["show", str(out_dir), "--exceptions", "--limit", "5"])
            self.assertEqual(rc_ex, 0)
            ex_data = json.loads(ex_buf.getvalue())
            self.assertIn("exception_groups", ex_data)

            # Verify `explain` subcommand
            e_buf = io.StringIO()
            with redirect_stdout(e_buf):
                rc_e = overfit_guard.main(["explain", "L4.maxt_joint"])
            self.assertEqual(rc_e, 0)
            e_data = json.loads(e_buf.getvalue())
            self.assertEqual(e_data["metric_id"], "L4.maxt_joint")
            self.assertIn("formula", e_data)
            self.assertIn("limitations", e_data)

            # Unknown metric returns exit code 2 with structured JSON error
            err_buf = io.StringIO()
            with redirect_stderr(err_buf):
                rc_bad_e = overfit_guard.main(["explain", "NONEXISTENT_METRIC"])
            self.assertEqual(rc_bad_e, 2)
            err_json = json.loads(err_buf.getvalue())
            self.assertEqual(err_json["error"]["code"], "UNKNOWN_METRIC")

    def test_provenance_holdout_touched_and_cumulative_trial_count(self) -> None:
        demo_returns = SKILL_DIR / "examples" / "data" / "period_returns.csv"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = root / "prov.toml"
            cfg.write_text(
                f"""
[project]
name = "prov-test"
candidate = "trial_07"
baseline = "baseline"

[provenance]
run_id = "20261212-custom01"
parent_run_id = "20261211-diag99"
strategy_version = "abc1234"
trial_count = 1000000
holdout_status = "touched"
time_basis = "period_label"
closed_trade_ledger = "trades.csv"

[inputs.period_returns]
file = "{demo_returns}"
format = "wide"
return_type = "log"
return_unit = "decimal"

[analysis]
periods_per_year = 252.0
cscv_blocks = 8
purge_bars = 5
bootstrap_samples = 300
seed = 42
""",
                encoding="utf-8",
            )
            out_dir = root / "out"
            with redirect_stdout(io.StringIO()):
                rc = overfit_guard.main([
                    "run", "--config", str(cfg), "--out", str(out_dir), "--include-definitions"
                ])
            self.assertEqual(rc, 0)
            self.assertTrue((out_dir / "definitions.json").is_file())
            report = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["run_id"], "20261212-custom01")
            self.assertEqual(report["provenance"]["parent_run_id"], "20261211-diag99")
            self.assertEqual(report["provenance"]["strategy_version"], "abc1234")
            self.assertEqual(report["handoff"]["trial_count"], 1000000)
            self.assertEqual(report["handoff"]["holdout_status"], "touched")

            # Holdout touched MUST downgrade L2.era_split to descriptive + HOLDOUT_ALREADY_TOUCHED
            l2_chk = report["checks"]["L2.era_split"]
            self.assertEqual(l2_chk["status"]["evidence"], "descriptive")
            self.assertNotEqual(l2_chk["status"]["evidence"], "confirmatory")
            self.assertIn("HOLDOUT_ALREADY_TOUCHED", l2_chk["reason_codes"])

            # Huge trial_count adds cumulative_provenance scenario and impacts L4 DSR risk
            l4 = report["layers"]["layer4_multiple_testing"]
            self.assertIn("cumulative_provenance", l4["dsr_scenarios"])
            self.assertEqual(l4["primary_dsr_scenario"], "cumulative_provenance")
            self.assertEqual(l4["claim_scope"], "cumulative_declared")

            # Also test with weak candidate + trial_count=50000 -> CUMULATIVE_DSR_BELOW_THRESHOLD
            rng = random.Random(321)
            rows = []
            for i in range(120):
                b = rng.gauss(0.0, 0.01)
                c = b + rng.gauss(0.0012, 0.009)
                rows.append({"period": f"2025-D{i + 1:03d}", "baseline": f"{b:.6f}", "c1": f"{c:.6f}", "c2": f"{b + rng.gauss(0.0, 0.009):.6f}"})
            _write_csv(root / "weak.csv", ["period", "baseline", "c1", "c2"], rows)
            cfg_w = root / "weak.toml"
            cfg_w.write_text(
                """
[project]
name = "weak-cum"
candidate = "c1"
baseline = "baseline"

[provenance]
trial_count = 50000

[inputs.period_returns]
file = "weak.csv"
format = "wide"
return_type = "log"
return_unit = "decimal"

[analysis]
periods_per_year = 252.0
cscv_blocks = 4
bootstrap_samples = 200
seed = 42
""",
                encoding="utf-8",
            )
            rep_w = layers_and_report.run_audit(overfit_guard.load_config(cfg_w), root)
            self.assertIn("CUMULATIVE_DSR_BELOW_THRESHOLD", rep_w["checks"]["L4.dsr"]["reason_codes"])
            self.assertNotEqual(rep_w["checks"]["L4.dsr"]["status"]["signal"], "supports")
            self.assertNotEqual(rep_w["layers"]["layer4_multiple_testing"]["signal"], "clear")

    def test_inspect_draft_lock_fingerprint_drift_and_zero_toml_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rng = random.Random(88)
            rows = []
            for i in range(64):
                b = rng.gauss(0.0, 0.01)
                rows.append({
                    "period": f"2025-D{i + 1:03d}",
                    "baseline": f"{b:.6f}",
                    "trial_01": f"{b + rng.gauss(0.003, 0.005):.6f}",
                    "trial_02": f"{b + rng.gauss(0.000, 0.008):.6f}",
                    "extra_col": f"{b:.6f}",
                })
            ret_csv = root / "returns.csv"
            _write_csv(ret_csv, ["period", "baseline", "trial_01", "trial_02", "extra_col"], rows)
            draft_path = root / "audit.draft.json"

            # 1. inspect generates unresolved-locked draft without guessing semantics
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc_ins = overfit_guard.main(["inspect", "--returns", str(ret_csv), "--draft", str(draft_path)])
            self.assertEqual(rc_ins, 0)
            ins = json.loads(buf.getvalue())
            self.assertFalse(ins["ready"])
            for req in (
                "project.candidate",
                "project.baseline",
                "inputs.period_returns.return_type",
                "inputs.period_returns.return_unit",
                "analysis.periods_per_year",
            ):
                self.assertIn(req, ins["required_answers"])
            self.assertTrue(draft_path.is_file())

            # 2. Running unresolved draft MUST fail with exit code 3
            err_buf = io.StringIO()
            with redirect_stderr(err_buf):
                rc_unres = overfit_guard.main(["run", "--draft", str(draft_path)])
            self.assertEqual(rc_unres, 3)
            self.assertEqual(json.loads(err_buf.getvalue())["error"]["code"], "DRAFT_UNRESOLVED")

            # 3. Confirm draft & run -> succeeds
            draft = json.loads(draft_path.read_text(encoding="utf-8"))
            draft["resolved"]["project"]["candidate"] = "trial_01"
            draft["resolved"]["project"]["baseline"] = "baseline"
            draft["resolved"]["inputs"]["period_returns"]["return_type"] = "log"
            draft["resolved"]["inputs"]["period_returns"]["return_unit"] = "decimal"
            draft["resolved"]["analysis"]["periods_per_year"] = 252.0
            draft["resolved"]["analysis"]["cscv_blocks"] = 4
            draft["resolved"]["analysis"]["bootstrap_samples"] = 200
            draft["resolved"]["provenance"]["holdout_status"] = "untouched"
            draft["resolved"]["provenance"]["trial_count"] = None
            draft["unresolved"] = []
            draft_path.write_text(json.dumps(draft, indent=2), encoding="utf-8")

            ok_buf = io.StringIO()
            with redirect_stdout(ok_buf):
                rc_ok = overfit_guard.main(["run", "--draft", str(draft_path), "--brief"])
            self.assertEqual(rc_ok, 0)
            self.assertEqual(json.loads(ok_buf.getvalue())["v"], 2)

            # 4. Mutating returns.csv triggers fingerprint drift exit code 3
            with ret_csv.open("a", encoding="utf-8") as handle:
                handle.write("2025-D065,0.001,0.002,0.000,0.001\n")
            drift_buf = io.StringIO()
            with redirect_stderr(drift_buf):
                rc_drift = overfit_guard.main(["run", "--draft", str(draft_path)])
            self.assertEqual(rc_drift, 3)
            self.assertEqual(json.loads(drift_buf.getvalue())["error"]["code"], "INPUT_FINGERPRINT_DRIFT")

            # 5. Zero-TOML run with --trials-prefix & --validate-only
            val_buf = io.StringIO()
            with redirect_stdout(val_buf):
                rc_val = overfit_guard.main([
                    "run",
                    "--returns", str(ret_csv),
                    "--schema", "wide-returns-v1",
                    "--candidate", "trial_01",
                    "--baseline", "baseline",
                    "--trials-prefix", "trial_",
                    "--return-type", "log",
                    "--return-unit", "decimal",
                    "--periods-per-year", "252",
                    "--validate-only",
                ])
            self.assertEqual(rc_val, 0)
            self.assertTrue(json.loads(val_buf.getvalue())["valid"])

            zt_out = root / "zero-toml-run"
            zt_buf = io.StringIO()
            with redirect_stdout(zt_buf):
                rc_zt = overfit_guard.main([
                    "run",
                    "--returns", str(ret_csv),
                    "--schema", "wide-returns-v1",
                    "--candidate", "trial_01",
                    "--baseline", "baseline",
                    "--trials-prefix", "trial_",
                    "--return-type", "log",
                    "--return-unit", "decimal",
                    "--periods-per-year", "252",
                    "--cscv-blocks", "4",
                    "--bootstrap-samples", "200",
                    "--out", str(zt_out),
                    "--brief",
                ])
            self.assertEqual(rc_zt, 0)
            prov = json.loads((zt_out / "provenance.json").read_text(encoding="utf-8"))
            ts = prov["assumptions"]["trials_selection"]
            self.assertEqual(ts["included_count"], 2)
            self.assertIn("extra_col", ts["excluded_columns"])

            # Missing --return-type in zero-TOML fails closed with exit code 2
            miss_buf = io.StringIO()
            with redirect_stderr(miss_buf):
                rc_miss = overfit_guard.main([
                    "run", "--returns", str(ret_csv), "--candidate", "trial_01", "--baseline", "baseline",
                    "--return-unit", "decimal", "--periods-per-year", "252",
                ])
            self.assertEqual(rc_miss, 2)
            self.assertEqual(json.loads(miss_buf.getvalue())["error"]["code"], "MISSING_RETURN_TYPE")


class TestV03StatisticalMethodsAndCalibration(unittest.TestCase):
    def test_streaming_spa_matches_naive_oracle(self) -> None:
        rng = random.Random(2026)
        cols = [
            [rng.gauss(0.004, 0.01) for _ in range(90)],
            [rng.gauss(0.0, 0.01) for _ in range(90)],
            [rng.gauss(-0.006, 0.01) for _ in range(90)],
            [rng.gauss(0.001, 0.012) for _ in range(90)],
        ]
        names = ["m0", "m1", "m2", "m3"]
        runs = resampling.stationary_block_bootstrap_runs(90, 4.0, n_boot=300, seed=7)
        stream_res = resampling.hansen_spa_test(
            cols, names, mean_block_len=4.0, boot_runs=runs, candidate_name="m0"
        )
        oracle_res = _naive_spa_oracle(cols, 4.0, runs)
        for key in ("p_lower", "p_consistent", "p_upper", "p_white_rc"):
            self.assertAlmostEqual(stream_res[key], oracle_res[key], places=12, msg=key)

    def test_mirror_pool_joint_maxt_not_fooled_by_neff_one(self) -> None:
        # Mirror pair (X, -X) has PR == 1.0, yet directional selection produces max(Z,-Z) = |Z|.
        # Construct a borderline series with t_obs ~ 1.75 (single-sided p ~ 0.04, mirror p ~ 0.08).
        rng = random.Random(42)
        raw = [rng.gauss(0.0, 0.01) for _ in range(200)]
        mu = math.fsum(raw) / len(raw)
        centered = [v - mu for v in raw]
        sd = math.sqrt(math.fsum(u * u for u in centered) / (len(centered) - 1))
        target_mean = 1.75 * sd / math.sqrt(len(centered))
        x = [u + target_mean for u in centered]
        neg_x = [-v for v in x]

        ne = stats_math.effective_num_trials([x, neg_x])
        self.assertAlmostEqual(ne["n_eff_pr"], 1.0, places=10)
        self.assertTrue(ne["mirror_pair_warning"])
        self.assertAlmostEqual(ne["min_offdiag_corr"], -1.0, places=10)

        runs = resampling.stationary_block_bootstrap_runs(len(x), 3.0, n_boot=800, seed=11)
        spa_single = resampling.hansen_spa_test(
            [x], ["pos"], mean_block_len=3.0, boot_runs=runs, candidate_name="pos"
        )
        spa_mirror = resampling.hansen_spa_test(
            [x, neg_x], ["pos", "neg"], mean_block_len=3.0, boot_runs=runs, candidate_name="pos"
        )
        # Joint maxT on mirror pool MUST penalize directional selection (~2x higher p and higher q95)
        self.assertGreater(spa_mirror["maxt_q95"], spa_single["maxt_q95"] + 0.15)
        self.assertGreater(spa_mirror["p_adj_candidate"], spa_single["p_adj_candidate"] * 1.5)

    def test_sharpe_influence_hac_inflates_se_under_positive_autocorr(self) -> None:
        rng = random.Random(99)
        ar1 = [0.0]
        for _ in range(399):
            ar1.append(0.70 * ar1[-1] + rng.gauss(0.001, 0.01))
        hac = stats_math.sharpe_hac_inference(ar1, mean_block_len=10.0)
        self.assertEqual(hac["status"], "ok")
        self.assertGreater(hac["sr_se_hac"], hac["sr_se_iid"] * 1.4)
        # Verify psr_original is untouched Bailey-Lopez de Prado PSR
        psr_ref = stats_math.probabilistic_sharpe_ratio(ar1, sr_benchmark=0.0)["psr"]
        self.assertAlmostEqual(hac["psr_original"], psr_ref, places=14)

    def test_cscv_budget_sampled_approx_and_strict_reject(self) -> None:
        rng = random.Random(15)
        # S=16 -> C(16,8) = 12870 splits
        blocks = [
            [[rng.gauss(0.005 if m == 0 else 0.0, 0.01) for _ in range(12)] for m in range(3)]
            for _ in range(16)
        ]
        res_sampled = cscv.cscv_pbo(
            blocks, ["s0", "s1", "s2"], metric="sharpe", max_cscv_splits=200, seed=42
        )
        self.assertEqual(res_sampled["status"], "ok")
        self.assertEqual(res_sampled["sampling_mode"], "sampled_approx")
        self.assertEqual(res_sampled["total_combinations"], 12870)
        self.assertEqual(res_sampled["n_splits"], 200)

        res_strict = cscv.cscv_pbo(
            blocks, ["s0", "s1", "s2"], metric="sharpe", max_cscv_splits=200, strict_cscv_budget=True
        )
        self.assertEqual(res_strict["status"], "unavailable")
        self.assertEqual(res_strict["reason_code"], "cscv_budget_exceeded")

    def test_l5_per_axis_mandatory_coverage_and_single_axis_cliff(self) -> None:
        # Axis p1 has fine steps inside 20% radius (all flat 1.0); axis p2 has coarse step outside 20%
        # radius (10 -> 15 is 50% away) with a sharp cliff (1.0 -> 0.2).
        rows = [
            {"p1": 95.0, "p2": 10.0, "sharpe": 0.99},
            {"p1": 100.0, "p2": 10.0, "sharpe": 1.00},
            {"p1": 105.0, "p2": 10.0, "sharpe": 0.98},
            {"p1": 100.0, "p2": 15.0, "sharpe": 0.20},
        ]
        grid = io_loaders.ParamGridData(
            param_cols=["p1", "p2"],
            metric_col="sharpe",
            rows=rows,
            baseline_metric=0.5,
            candidate_params={"p1": 100.0, "p2": 10.0},
        )
        cfg = {
            "analysis": {"plateau_neighborhood_pct": 0.20},
            "thresholds": {"plateau_prr_min": 0.70, "cliff_drop_max": 0.50},
        }
        l5 = layers_and_report.eval_layer5(grid, cfg)
        self.assertEqual(l5["neighborhood_method"], "relative_radius_axis_augmented")
        self.assertIn("p2", l5["axis_augmented"])
        self.assertEqual(l5["axis_profiles"]["p1"]["left_neighbors"], 1)
        self.assertEqual(l5["axis_profiles"]["p1"]["right_neighbors"], 1)
        self.assertEqual(l5["axis_profiles"]["p2"]["right_neighbors"], 1)
        self.assertTrue(l5["axis_profiles"]["p2"]["axis_cliff_detected"])
        self.assertIn("p2", l5["cliff_axes"])
        self.assertTrue(l5["cliff_detected"])
        self.assertEqual(l5["signal"], "warning")
        self.assertIn("AXIS_CLIFF_DETECTED", l5["reason_codes"])

    def test_no_999_sentinels_and_lo2002_invalid_variance(self) -> None:
        # Zero drawdown -> Calmar is None (never 999.0)
        self.assertIsNone(resampling.calmar_from_log_returns([0.01, 0.02, 0.015, 0.01], 252.0))

        # Zero losses -> Profit Factor is None with reason code (never 999.0)
        trades = io_loaders.TradeCycleTable(
            trade_ids=["T1", "T2", "T3"],
            baseline_1x=[0.01, 0.02, 0.01],
            candidate_1x=[0.02, 0.03, 0.02],
            baseline_eq=[0.01, 0.02, 0.01],
            candidate_eq=[0.02, 0.03, 0.02],
            periods=None,
            inner_shared=3,
            cand_only=0,
            base_only=0,
        )
        l1 = layers_core.eval_layer1(trades, None, "cand", {"analysis": {"noise_deadband": 0.0001}})
        self.assertIsNone(l1["base_pf_1x"])
        self.assertIsNone(l1["cand_pf_1x"])
        self.assertEqual(l1["cand_pf_reason"], "PROFIT_FACTOR_UNDEFINED_NO_LOSSES")

        # Strongly negatively autocorrelated alternating series can drive Lo 2002 denom_sum <= 0
        alt = [0.02 if i % 2 == 0 else -0.019 for i in range(40)]
        m = stats_math.sample_moments(alt, periods_per_year=252.0)
        self.assertEqual(m["lo_status"], "invalid_variance")
        self.assertTrue(math.isnan(m["sr_ann_lo2002"]))

    def test_extended_profile_runs_jacobi_and_abs_sensitivity(self) -> None:
        demo_cfg = SKILL_DIR / "examples" / "overfit-guard.toml"
        cfg = overfit_guard.load_config(demo_cfg)
        cfg["analysis"]["bootstrap_samples"] = 200
        rep_core = layers_and_report.run_audit(cfg, demo_cfg.parent, profile="core")
        rep_ext = layers_and_report.run_audit(cfg, demo_cfg.parent, profile="extended")
        l4_core = rep_core["layers"]["layer4_multiple_testing"]
        l4_ext = rep_ext["layers"]["layer4_multiple_testing"]

        self.assertFalse(l4_core["n_eff_excess"]["spectral_computed"])
        self.assertIsNone(l4_core["hansen_spa_abs"])
        self.assertTrue(l4_ext["n_eff_excess"]["spectral_computed"])
        self.assertTrue(l4_ext["n_eff_excess"]["converged"])
        self.assertIn("sweeps", l4_ext["n_eff_excess"])
        self.assertIn("max_offdiag", l4_ext["n_eff_excess"])
        self.assertIsNotNone(l4_ext["hansen_spa_abs"])
        self.assertIn("n_eff_entropy", l4_ext["dsr_scenarios"])

    def test_monte_carlo_null_maxt_false_positive_calibration(self) -> None:
        # Fast CI-grade deterministic calibration (200 seeds; full 1000+ available via helper)
        cal = run_null_maxt_calibration(n_seeds=200, m_trials=6, t_obs=80, n_boot=120)
        self.assertLessEqual(
            cal["joint_maxt_fpr"],
            0.095,
            f"Joint maxT null FPR too high: {cal}",
        )
        # Naive cherry-picking without joint maxT suffers severe FWER inflation (~20-30%)
        self.assertGreater(cal["naive_cherry_pick_fpr"], cal["joint_maxt_fpr"])

    def test_v031_cscv_pbo_low_pbo_high_oos_loss_prob_cannot_support(self) -> None:
        # Low PBO (0.04) but OOS loss probability == 1.00 (IS winner loses vs baseline in every OOS split)
        from ethan_audit import v2_bundle

        demo_cfg = SKILL_DIR / "examples" / "overfit-guard.toml"
        cfg = overfit_guard.load_config(demo_cfg)
        cfg["analysis"]["bootstrap_samples"] = 100
        rep = layers_and_report.run_audit(cfg, demo_cfg.parent, profile="core")
        layers = rep["layers"]
        layers["layer4_multiple_testing"]["cscv_pbo"]["pbo"] = 0.043
        layers["layer4_multiple_testing"]["cscv_pbo"]["oos_loss_prob"] = 1.00
        checks_hi = v2_bundle.build_v2_checks(layers, cfg)
        chk_hi = checks_hi["L4.cscv_pbo"]
        self.assertEqual(chk_hi["status"]["signal"], "contradicts")
        self.assertIn("OOS_LOSS_PROB_ABOVE_HALF", chk_hi["reason_codes"])

        layers["layer4_multiple_testing"]["cscv_pbo"]["oos_loss_prob"] = 0.65
        checks_mid = v2_bundle.build_v2_checks(layers, cfg)
        chk_mid = checks_mid["L4.cscv_pbo"]
        self.assertEqual(chk_mid["status"]["signal"], "inconclusive")
        self.assertIn("OOS_LOSS_PROB_ABOVE_HALF", chk_mid["reason_codes"])


if __name__ == "__main__":
    unittest.main()
