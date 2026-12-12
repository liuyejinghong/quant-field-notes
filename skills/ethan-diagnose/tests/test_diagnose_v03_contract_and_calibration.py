"""v0.3 contract, CLI intake/drilldown, method upgrades, performance equivalence, and Monte Carlo calibration tests."""

from __future__ import annotations

import io
import json
import random
import sys
import tempfile
import unittest
from array import array
from contextlib import redirect_stderr, redirect_stdout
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
    validate_config_dict,
)
from ethan_diagnose.io_loaders import (  # noqa: E402
    BarSeries,
    FeatureTable,
    TradeRecord,
    load_features,
    load_ohlcv,
    load_trades,
)
from ethan_diagnose.module_meta import compute_purged_mda_cached, run_meta_labeling  # noqa: E402
from ethan_diagnose.modules_accounting import (  # noqa: E402
    run_hygiene_filter,
    run_reference_reconciliation,
)
from ethan_diagnose.modules_regime import (  # noqa: E402
    assign_volatility_buckets,
    derive_standard_features,
    run_regime_and_period_attribution,
)
from ethan_diagnose.modules_sequence import (  # noqa: E402
    run_loss_clustering,
    run_whipsaw_attribution,
)
from ethan_diagnose.reporting import render_markdown  # noqa: E402
from ethan_diagnose.stats_core import (  # noqa: E402
    auc_cluster_inference,
    build_overlap_clusters,
    fit_logistic_model,
    predict_logistic_model,
    purged_kfold_splits,
    roc_auc_exact,
    wald_wolfowitz_runs_test,
)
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
        exit_reason_provided=kw.get("exit_reason_provided", True),
        fee_col_provided=kw.get("fee_col_provided", False),
        funding_col_provided=kw.get("funding_col_provided", False),
    )


def _run_cli(argv: list[str]) -> tuple[int, str, str]:
    out_buf, err_buf = io.StringIO(), io.StringIO()
    with redirect_stdout(out_buf), redirect_stderr(err_buf):
        rc = main(argv)
    return rc, out_buf.getvalue(), err_buf.getvalue()


class TestV03ContractAndCalibration(unittest.TestCase):
    def test_v2_envelope_invariants_provenance_handoff_and_brief_size(self) -> None:
        demo_cfg = REPO_ROOT / "examples" / "trade-autopsy.toml"
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td) / "run_demo"
            rc, stdout, stderr = _run_cli(["run", "--config", str(demo_cfg), "--out", str(out_dir), "--brief"])
            self.assertEqual(rc, 0, msg=stderr)

            # Check 3-tier artifact bundle
            for rel in ("brief.json", "report.json", "report.md", "handoff.json", "provenance.json", "resolved-config.json"):
                self.assertTrue((out_dir / rel).is_file(), f"Missing {rel}")
            for mod in ("M0", "M1", "M2", "M3", "M4", "M5", "M6", "M7"):
                self.assertTrue((out_dir / "details" / f"{mod}.json").is_file(), f"Missing details/{mod}.json")
            self.assertFalse((out_dir / "definitions.json").exists(), "definitions.json should not exist without --include-definitions")

            brief_text = (out_dir / "brief.json").read_text(encoding="utf-8").strip()
            self.assertEqual(stdout.strip(), brief_text)
            self.assertLessEqual(len(brief_text), 2500, f"brief.json too large: {len(brief_text)} chars")

            report = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(report["schema_version"], 2)
            self.assertEqual(report["tool"], "ethan-diagnose")
            self.assertEqual(report["tool_version"], (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip())
            self.assertNotIn("definitions", report)
            self.assertNotIn("definition_metadata", report)
            self.assertNotIn("score", report)
            self.assertNotIn("grade", report)

            # Verify all 10 atomic checks and global v2 invariants
            expected_checks = {
                "M0a.hygiene",
                "M0b.economics",
                "M0c.reconciliation",
                "M1.mae_mfe",
                "M2.edge_ratio",
                "M3.wick_sweep",
                "M4.loss_clustering",
                "M5.whipsaw",
                "M6.meta_labeling",
                "M7.worst_periods",
            }
            self.assertEqual(set(report["checks"].keys()), expected_checks)
            for cid, chk in report["checks"].items():
                cov_state = chk["coverage"]["state"]
                sig = chk["status"]["signal"]
                ev = chk["status"]["evidence"]
                self.assertIn(cov_state, ("full", "partial", "unavailable"))
                self.assertIn(sig, ("supports", "contradicts", "inconclusive", None))
                self.assertIn(ev, ("none", "descriptive", "exploratory", "confirmatory"))
                if cov_state == "unavailable":
                    self.assertIsNone(sig, f"{cid} unavailable must have signal=None")
                    self.assertEqual(ev, "none", f"{cid} unavailable must have evidence='none'")
                if ev == "none":
                    self.assertIsNone(sig)
                self.assertEqual(chk["definition_ref"], cid)

            # Verify redundant fields removed in M6
            m6 = report["modules"]["module6_meta_labeling"]
            self.assertNotIn("purged_cv_folds", m6)
            self.assertIn("purged_cv_folds_requested", m6)
            for row in m6["feature_ranking"]:
                self.assertNotIn("slice_aucs", row)
                self.assertIn("p_raw", row)
                self.assertIn("p_holm", row)
                self.assertIn("evidence_tier", row)
            self.assertIn("dist_ma20_atr", m6["confirmatory_features"])
            self.assertNotIn("noise_feature", m6["confirmatory_features"])
            self.assertEqual(report["handoff"]["state"], "needs_external_backtest")
            self.assertEqual(report["handoff"]["target"], "ethan-audit")

            # Verify --include-definitions writes definitions.json and embeds definitions
            out_dir_def = Path(td) / "run_demo_defs"
            rc2, _, stderr2 = _run_cli(["run", "--config", str(demo_cfg), "--out", str(out_dir_def), "--include-definitions"])
            self.assertEqual(rc2, 0, msg=stderr2)
            self.assertTrue((out_dir_def / "definitions.json").is_file())
            rep_def = json.loads((out_dir_def / "report.json").read_text(encoding="utf-8"))
            self.assertIn("definitions", rep_def)
            self.assertIn("definition_metadata", rep_def)

            # Verify show & explain subcommands
            rc_s, s_out, s_err = _run_cli(["show", str(out_dir), "--check", "M6", "--feature", "noise_feature"])
            self.assertEqual(rc_s, 0, msg=s_err)
            s_obj = json.loads(s_out)
            self.assertEqual(s_obj["detail"]["feature"], "noise_feature")
            self.assertEqual(len(s_obj["detail"]["matches"]), 1)

            rc_ex, ex_out, ex_err = _run_cli(["show", str(out_dir), "--exceptions", "--limit", "5"])
            self.assertEqual(rc_ex, 0, msg=ex_err)
            self.assertIn("exception_groups", json.loads(ex_out))

            rc_e, e_out, e_err = _run_cli(["explain", "M6.meta_labeling"])
            self.assertEqual(rc_e, 0, msg=e_err)
            e_obj = json.loads(e_out)
            self.assertEqual(e_obj["metric_id"], "M6.meta_labeling")
            self.assertIn("formula", e_obj)

            rc_bad_e, _, bad_err = _run_cli(["explain", "NONEXISTENT.metric"])
            self.assertEqual(rc_bad_e, 2)
            self.assertIn("error", json.loads(bad_err))

    def test_provenance_roundtrip_and_docs_budgets(self) -> None:
        skill_lines = (REPO_ROOT / "SKILL.md").read_text(encoding="utf-8").splitlines()
        self.assertGreaterEqual(len(skill_lines), 30)
        self.assertLessEqual(len(skill_lines), 45, f"SKILL.md too long: {len(skill_lines)} lines")
        min_lines = (REPO_ROOT / "examples" / "minimal.toml").read_text(encoding="utf-8").splitlines()
        self.assertLessEqual(len(min_lines), 15, f"minimal.toml too long: {len(min_lines)} lines")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "t.csv").write_text(
                "trade_id,entry_ts,exit_ts,side,entry_price,return\n"
                "T1,2026-01-01T00:00:00Z,2026-01-01T01:00:00Z,long,100,-0.01\n",
                encoding="utf-8",
            )
            cfg_p = p / "prov.toml"
            cfg_p.write_text(
                '[project]\nname = "prov-test"\n'
                '[provenance]\nrun_id = "custom-run-01"\nparent_run_id = "parent-00"\n'
                'strategy_version = "v4.2"\ncandidate = "cand_a"\nbaseline = "base_b"\n'
                'trial_count = 12\nholdout_status = "untouched"\n'
                '[inputs.trades]\nfile = "t.csv"\nreturn_unit = "decimal"\nreturn_basis = "net"\n',
                encoding="utf-8",
            )
            rep = run_autopsy(load_and_validate_config(cfg_p), p)
            self.assertEqual(rep["run_id"], "custom-run-01")
            self.assertEqual(rep["provenance"]["parent_run_id"], "parent-00")
            self.assertEqual(rep["provenance"]["strategy_version"], "v4.2")
            self.assertEqual(rep["handoff"]["candidate"], "cand_a")
            self.assertEqual(rep["handoff"]["baseline"], "base_b")
            self.assertEqual(rep["handoff"]["trial_count"], 12)
            self.assertEqual(rep["handoff"]["holdout_status"], "untouched")
            self.assertEqual(rep["handoff"]["state"], "needs_data")

    def test_inspect_draft_lock_drift_zero_toml_and_live_example(self) -> None:
        trades_csv = REPO_ROOT / "examples" / "data" / "trades.csv"
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            draft_p = p / "draft.json"
            rc, out, err = _run_cli(["inspect", "--trades", str(trades_csv), "--draft", str(draft_p)])
            self.assertEqual(rc, 0, msg=err)
            ins = json.loads(out)
            self.assertFalse(ins["ready"])
            self.assertIn("trades.return_unit", ins["required_answers"])
            self.assertIn("trades.return_basis", ins["required_answers"])

            # Running unresolved draft MUST fail with exit code 3
            rc_u, _, err_u = _run_cli(["run", "--draft", str(draft_p)])
            self.assertEqual(rc_u, 3)
            self.assertEqual(json.loads(err_u)["error"]["code"], "UNRESOLVED_DRAFT")

            # Resolve draft and run cleanly
            d_obj = json.loads(draft_p.read_text(encoding="utf-8"))
            d_obj["resolved"]["inputs"]["trades"]["return_unit"] = "decimal"
            d_obj["resolved"]["inputs"]["trades"]["return_basis"] = "net"
            d_obj["unresolved"] = []
            d_obj["ready"] = True
            draft_p.write_text(json.dumps(d_obj), encoding="utf-8")
            rc_ok, out_ok, err_ok = _run_cli(["run", "--draft", str(draft_p), "--brief"])
            self.assertEqual(rc_ok, 0, msg=err_ok)
            self.assertEqual(json.loads(out_ok)["tool"], "ethan-diagnose")

            # Tamper fingerprint -> MUST fail with exit code 2
            d_obj["input_fingerprint"] = "sha256:0000000000000000000000000000000000000000000000000000000000000000"
            draft_p.write_text(json.dumps(d_obj), encoding="utf-8")
            rc_fp, _, err_fp = _run_cli(["run", "--draft", str(draft_p)])
            self.assertEqual(rc_fp, 2)
            self.assertEqual(json.loads(err_fp)["error"]["code"], "INPUT_FINGERPRINT_MISMATCH")

            # Zero-TOML strict run
            out_zero = p / "zero_out"
            rc_z, out_z, err_z = _run_cli(
                [
                    "run",
                    "--trades",
                    str(trades_csv),
                    "--schema",
                    "closed-trades-v1",
                    "--return-unit",
                    "decimal",
                    "--return-basis",
                    "net",
                    "--timestamp-format",
                    "iso8601-aware",
                    "--out",
                    str(out_zero),
                    "--brief",
                ]
            )
            self.assertEqual(rc_z, 0, msg=err_z)
            self.assertEqual(json.loads(out_z)["v"], 2)

            # Validate-only mode
            rc_v, out_v, err_v = _run_cli(["run", "--config", str(REPO_ROOT / "examples/minimal.toml"), "--validate-only"])
            self.assertEqual(rc_v, 0, msg=err_v)
            self.assertTrue(json.loads(out_v)["valid"])

            # Out-of-the-box live-autopsy.toml example run!
            out_live = p / "live_out"
            rc_l, out_l, err_l = _run_cli(
                ["run", "--config", str(REPO_ROOT / "examples/live-autopsy.toml"), "--out", str(out_live), "--brief"]
            )
            self.assertEqual(rc_l, 0, msg=err_l)
            live_rep = json.loads((out_live / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(live_rep["accounting"]["hygiene"]["excluded_trade_count"], 3)
            self.assertEqual(live_rep["accounting"]["economics"]["accounting_conservation"]["mismatch_count"], 0)
            self.assertGreater(live_rep["accounting"]["reconciliation"]["matched_count"], 30)

    def test_columnar_array_ohlcv_and_bilingual_render_parity(self) -> None:
        bars = load_ohlcv(
            {"file": "bars_fine.csv", "domain_col": "domain", "bar_seconds": 900},
            REPO_ROOT / "examples" / "data",
            "demo_fine",
        )
        fb = bars["asset_primary"]
        self.assertIsInstance(fb.ts_ns, array)
        self.assertIsInstance(fb.open, array)
        self.assertIsInstance(fb.high, array)
        self.assertIsInstance(fb.low, array)
        self.assertIsInstance(fb.close, array)

        # Bilingual parity on live-autopsy with custom thresholds & horizons
        cfg = load_and_validate_config(REPO_ROOT / "examples" / "live-autopsy.toml")
        cfg["thresholds"]["edge_ratio_warning"] = 1.25
        cfg["analysis"]["post_exit_horizons_hours"] = [2.0, 6.0]
        rep = run_autopsy(cfg, (REPO_ROOT / "examples" / "live-autopsy.toml").parent)
        md_zh = render_markdown(rep, lang="zh", report_cfg=cfg["report"])
        md_en = render_markdown(rep, lang="en", report_cfg=cfg["report"])
        # Dynamic M2 threshold 1.25 in both languages
        self.assertIn("<1.25", md_zh)
        self.assertIn("<1.25", md_en)
        # Dynamic M3 configured horizons (2h, 6h) in both languages
        self.assertIn("2h=", md_zh)
        self.assertIn("2h=", md_en)
        # Domain column in top losers table in both languages
        self.assertIn("| 域 | ID |", md_zh)
        self.assertIn("| Domain | ID |", md_en)
        # Handoff section in both languages
        self.assertIn("Handoff", md_zh)
        self.assertIn("Handoff", md_en)

    def test_m0a_missing_policy_and_forbidden_metadata_aliases_and_m0c_gap_decomposition(self) -> None:
        # M0a: missing_policy='keep' prevents neq/not_in from deleting blank metadata rows
        t_blank = _tr("B1", 0, 3600, ret=-0.01, metadata={"tag": None})
        t_manual = _tr("M1", 3600, 7200, ret=-0.02, metadata={"tag": "manual"})
        t_clean = _tr("C1", 7200, 10800, ret=0.02, metadata={"tag": "strategy"})
        inc_keep, hyg_keep = run_hygiene_filter(
            [t_blank, t_manual, t_clean],
            {"missing_policy": "keep", "exclude_if": [{"field": "tag", "op": "neq", "value": "strategy"}]},
        )
        self.assertEqual([t.trade_id for t in inc_keep], ["B1", "C1"])
        self.assertEqual(hyg_keep["missing_policy"], "keep")

        inc_excl, _ = run_hygiene_filter(
            [t_blank, t_manual, t_clean],
            {"missing_policy": "exclude", "exclude_if": [{"field": "tag", "op": "neq", "value": "strategy"}]},
        )
        self.assertEqual([t.trade_id for t in inc_excl], ["C1"])

        # Forbidden metadata_cols aliases (built-in override or return/outcome column)
        with self.assertRaises(ConfigError):
            validate_config_dict(
                {
                    "project": {"name": "x"},
                    "inputs": {"trades": {"file": "t.csv", "metadata_cols": {"rule": "custom_col"}}},
                }
            )
        with self.assertRaises(ConfigError):
            validate_config_dict(
                {
                    "project": {"name": "x"},
                    "inputs": {"trades": {"file": "t.csv", "metadata_cols": {"sneaky": "return"}}},
                }
            )

        # M0c additive matched_net_return_gap decomposition
        lt = _tr("L1", 1000, 4600, side=1, entry_price=100.5, exit_price=102.0, ret=0.012, fee_ret=-0.002, funding_ret=-0.001)
        rt = _tr("R1", 1000, 4600, side=1, entry_price=100.0, exit_price=102.2, ret=0.021, fee_ret=-0.001, funding_ret=0.0)
        rec, _ = run_reference_reconciliation([lt], [rt], {"entry_window_seconds": 60.0})
        ng = rec["matched_net_return_gap"]
        self.assertIsNotNone(ng["entry_price_gap"])
        self.assertIsNotNone(ng["exit_price_gap"])
        self.assertIsNotNone(ng["explicit_cost_gap"])
        self.assertIsNotNone(ng["residual_gap"])
        self.assertAlmostEqual(
            ng["entry_price_gap"] + ng["exit_price_gap"] + ng["explicit_cost_gap"] + ng["residual_gap"],
            ng["total_sum"],
            places=5,
        )
        # Missing exit_price/cost -> missing components stay None
        lt_min = _tr("L2", 1000, 4600, side=1, entry_price=100.5, ret=0.01)
        rt_min = _tr("R2", 1000, 4600, side=1, entry_price=100.0, ret=0.02)
        rec_min, _ = run_reference_reconciliation([lt_min], [rt_min], {"entry_window_seconds": 60.0})
        ng_min = rec_min["matched_net_return_gap"]
        self.assertIsNone(ng_min["exit_price_gap"])
        self.assertIsNone(ng_min["explicit_cost_gap"])
        self.assertIsNone(ng_min["residual_gap"])

    def test_m4_exact_combinatorial_39_1_loss_holm_and_conditional_block_ci(self) -> None:
        # Famous counterexample: 39 trades with 1 loss at the boundary -> exact p = 2/39 ≈ 0.051282 (NOT 0.042!)
        seq = [1] + [0] * 38
        res = wald_wolfowitz_runs_test(seq)
        self.assertEqual(res["method"], "exact_combinatorial")
        self.assertAlmostEqual(res["p_lower"], 2.0 / 39.0, places=6)
        self.assertAlmostEqual(res["p_value"], 2.0 / 39.0, places=6)
        self.assertGreater(res["p_lower"], 0.05)

        # Large balanced sequence -> normal_approximation
        big = ([1, 0] * 50)
        res_big = wald_wolfowitz_runs_test(big)
        self.assertEqual(res_big["method"], "normal_approximation")

        # M4 conditional effects include Delta_k, median diff, ex-max-winner sensitivity, and block 95% CI
        trades = []
        t = 0.0
        for cyc in range(15):
            for idx, r in enumerate((-0.01, -0.01, 0.04 if cyc == 0 else 0.005, 0.01)):
                trades.append(_tr(f"T{cyc}_{idx}", t, t + 1800, ret=r))
                t += 3600.0
        m4 = run_loss_clustering(trades, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        eff = m4["conditional_effects"]["prior_closed_losses>=2"]
        self.assertIsNotNone(eff["mean_difference"])
        self.assertIsNotNone(eff["median_difference"])
        self.assertIsNotNone(eff["ex_max_winner_mean_difference"])
        self.assertIsNotNone(eff["ci95"])
        self.assertGreater(eff["independent_blocks"], 10)

    def test_m5_reversal_chain_a_b_c_deduplicates_unique_trade_loss(self) -> None:
        # Chain A (-1%) -> B (-2%, also reverse_exit) -> C (-3%):
        # Pair 1 (A,B) = -3%; Pair 2 (B,C) = -5% -> pair_loss_sum = -8%, unique_trade_loss_sum = -6%, overlap_trade_count = 1!
        trades = [
            _tr("A", 0, 3600, side=1, ret=-0.01, rule="r1", exit_reason="reverse_exit"),
            _tr("B", 3600, 7200, side=-1, ret=-0.02, rule="r2", exit_reason="reverse_exit"),
            _tr("C", 7200, 10800, side=1, ret=-0.03, rule="r1", exit_reason="stop_loss"),
        ]
        m5 = run_whipsaw_attribution(trades, None, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS)
        self.assertEqual(m5["double_hit_count"], 2)
        self.assertAlmostEqual(m5["pair_loss_sum"], -0.08, places=6)
        self.assertAlmostEqual(m5["unique_trade_loss_sum"], -0.06, places=6)
        self.assertEqual(m5["overlap_trade_count"], 1)
        self.assertEqual(m5["unique_double_hit_trades"], 3)

    def test_m6_embargo_after_max_exit_wf_oof_q20_mda_cache_and_outcome_col_guard(self) -> None:
        # 1. Embargo strictly AFTER max(test_exit_ns) when test fold has long overlapping holds
        entries = [i * 3600 for i in range(25)]
        exits = [(i + 5) * 3600 for i in range(25)]  # 5h holds
        splits = purged_kfold_splits(entries, exits, n_splits=5, embargo_pct=0.08)  # embargo = 2
        tr0, te0 = splits[0]
        # Fold 0: te0=[0..4], max exit = exits[4] = 9*3600. Trades 5..9 overlap <= 9*3600 (purged).
        # Trades 10, 11 are the first 2 non-overlapping post-test trades -> MUST be embargoed!
        self.assertNotIn(10, tr0)
        self.assertNotIn(11, tr0)
        self.assertIn(12, tr0)

        # 2. Cached-logit MDA numerically identical to brute-force permutation (< 1e-12)
        rng = random.Random(99)
        n = 60
        x_rows = [[rng.gauss(0, 1), rng.gauss(0, 1), None if i % 7 == 0 else rng.gauss(0, 1)] for i in range(n)]
        y_vals = [1 if (x_rows[i][0] + 0.5 * x_rows[i][1] + rng.gauss(0, 0.4)) > 0 else 0 for i in range(n)]
        e_ns = [i * 7200 * 1_000_000_000 for i in range(n)]
        x_ns = [(i * 7200 + 3600) * 1_000_000_000 for i in range(n)]
        sp = purged_kfold_splits(e_ns, x_ns, n_splits=4, embargo_pct=0.02)
        fitted = []
        oof = [None] * n
        for tr_i, te_i in sp:
            m = fit_logistic_model([x_rows[i] for i in tr_i], [y_vals[i] for i in tr_i], l2_reg=1.0)
            self.assertTrue(m.converged)
            self.assertGreater(m.iterations, 0)
            self.assertEqual(m.active_features, 3)
            preds = predict_logistic_model(m, [x_rows[i] for i in te_i])
            fitted.append((tr_i, te_i, m))
            for i, pv in zip(te_i, preds):
                oof[i] = pv
        vy = [y_vals[i] for i in range(n) if oof[i] is not None]
        vp = [float(oof[i]) for i in range(n) if oof[i] is not None]
        base_auc = roc_auc_exact(vy, vp)
        assert base_auc is not None

        fnames = ["f0", "f1", "f2"]
        cached = compute_purged_mda_cached(x_rows, y_vals, fnames, fitted, base_auc, mda_repeats=3, seed=42)
        # Re-run exact brute-force using identical perm_order sequence
        rng_bf = random.Random(42)
        bf_scores: dict[str, float] = {}
        for j, fn in enumerate(fnames):
            drops = []
            for _ in range(3):
                p_oof: list[float | None] = [None] * n
                for _, te_i, m in fitted:
                    te_rows = [x_rows[i] for i in te_i]
                    perm_order = list(range(len(te_i)))
                    rng_bf.shuffle(perm_order)
                    x_perm = [te_rows[k][:j] + [te_rows[perm_order[k]][j]] + te_rows[k][j + 1 :] for k in range(len(te_i))]
                    for idx_i, pv in zip(te_i, predict_logistic_model(m, x_perm)):
                        p_oof[idx_i] = pv
                p_auc = roc_auc_exact([y_vals[i] for i in range(n) if p_oof[i] is not None], [float(p_oof[i]) for i in range(n) if p_oof[i] is not None])
                assert p_auc is not None
                drops.append(base_auc - p_auc)
            bf_scores[fn] = round(sum(drops) / len(drops), 5)
        for fn in fnames:
            self.assertAlmostEqual(cached[fn], bf_scores[fn], places=10)

        # 3. WF q20 threshold determined strictly from train OOF (invariant to perturbing test features!)
        trades_wf = [_tr(f"W{i}", i * 7200.0, i * 7200.0 + 3600.0, ret=(0.02 if y_vals[i] else -0.02)) for i in range(n)]
        ft_a = FeatureTable(
            feature_names=fnames,
            feature_groups={},
            rows_by_trade_id={},
            lookahead_checked=True,
            causality_status="verified_timestamp",
            rows_by_key={("ETH", f"W{i}"): x_rows[i] for i in range(n)},
        )
        # Perturb final 15 test rows' features drastically -> q20_threshold MUST remain bit-for-bit identical!
        x_pert = [row[:] if i < 42 else [10.0, 10.0, 10.0] for i, row in enumerate(x_rows)]
        ft_b = FeatureTable(
            feature_names=fnames,
            feature_groups={},
            rows_by_trade_id={},
            lookahead_checked=True,
            causality_status="verified_timestamp",
            rows_by_key={("ETH", f"W{i}"): x_pert[i] for i in range(n)},
        )
        m6_a = run_meta_labeling(trades_wf, ft_a, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS, block_bootstrap_samples=50)
        m6_b = run_meta_labeling(trades_wf, ft_b, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS, block_bootstrap_samples=50)
        self.assertEqual(m6_a["walk_forward"]["q20_threshold_source"], "train_purged_oof")
        self.assertEqual(m6_a["walk_forward"]["q20_threshold"], m6_b["walk_forward"]["q20_threshold"])
        self.assertTrue(m6_a["logistic_convergence"]["converged"])

        # 4. Auto-exclude outcome columns & warn when feature_cols is omitted
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "t.csv").write_text(
                "trade_id,entry_ts,exit_ts,side,entry_price,return\n"
                "T1,2026-01-01T00:00:00Z,2026-01-01T01:00:00Z,long,100,0.01\n",
                encoding="utf-8",
            )
            (p / "f.csv").write_text(
                "trade_id,feature_ts,signal_x,return,net_pnl\n"
                "T1,2025-12-31T23:00:00Z,1.5,0.01,10.0\n",
                encoding="utf-8",
            )
            tr_l = load_trades({"file": "t.csv"}, p)
            ft_auto = load_features({"file": "f.csv", "feature_ts_col": "feature_ts"}, p, tr_l)
            self.assertEqual(ft_auto.feature_names, ["signal_x"])
            self.assertEqual(set(ft_auto.audit["excluded_outcome_cols"]), {"return", "net_pnl"})
            self.assertTrue(ft_auto.audit["warnings"])

    def test_m7_expanding_asof_prefix_invariance_and_exit_period_basis(self) -> None:
        # Prefix invariance: appending 15 high-volatility future trades MUST NOT alter any of the first 20 trades' buckets!
        rng = random.Random(123)
        trades_35 = [_tr(f"T{i:02d}", i * 3600.0, i * 3600.0 + 1800.0, ret=(-0.01 if i % 2 == 0 else 0.02)) for i in range(35)]
        pairs_20 = [(0.01 + 0.005 * rng.random(), trades_35[i]) for i in range(20)]
        pairs_35 = pairs_20 + [(0.25 + 0.05 * rng.random(), trades_35[i]) for i in range(20, 35)]

        _, _, map_20, nbins_20, warm_20 = assign_volatility_buckets(pairs_20, mode="expanding_asof")
        _, _, map_35, nbins_35, warm_35 = assign_volatility_buckets(pairs_35, mode="expanding_asof")
        self.assertEqual(nbins_20, 3)
        self.assertEqual(nbins_35, 3)
        self.assertEqual(warm_20, warm_35)
        for i in range(20):
            k = f"ETH:T{i:02d}"
            self.assertEqual(map_20[k], map_35[k], f"Historical trade {k} changed bucket after appending future trades!")

        # Period basis 'exit' vs 'entry' across month boundary (2026-01-31T23:00Z -> 2026-02-01T01:00Z)
        t_cross = _tr("X1", 1769900400.0, 1769907600.0, ret=-0.03)  # entry 2026-01-31T23:00Z, exit 2026-02-01T01:00Z
        m7_entry = run_regime_and_period_attribution(
            [t_cross], None, None, {"available": False}, _ANALYSIS_DEFAULTS, {"period": "month", "period_basis": "entry"}
        )
        m7_exit = run_regime_and_period_attribution(
            [t_cross], None, None, {"available": False}, _ANALYSIS_DEFAULTS, {"period": "month", "period_basis": "exit"}
        )
        self.assertEqual(m7_entry["all_periods"][0]["period"], "2026-01")
        self.assertEqual(m7_exit["all_periods"][0]["period"], "2026-02")

    def test_monte_carlo_calibration_null_fwer_signal_power_and_overlap_invariance(self) -> None:
        # 1. Overlap invariance: duplicating every trade 5x inside identical overlapping clusters
        #    MUST NOT inflate effective_blocks or shrink cluster SE!
        rng = random.Random(7)
        base_y = [1 if i % 2 == 0 else 0 for i in range(24)]
        base_s = [rng.gauss(0.3 if y else 0.0, 1.0) for y in base_y]
        base_e = [i * 10000 for i in range(24)]
        base_x = [i * 10000 + 1000 for i in range(24)]
        c1 = build_overlap_clusters(base_e, base_x)
        inf1 = auc_cluster_inference(base_y, base_s, c1, direction=1, n_boot=0)

        dup_y, dup_s, dup_e, dup_x = [], [], [], []
        for i in range(24):
            for k in range(5):
                dup_y.append(base_y[i])
                dup_s.append(base_s[i])
                dup_e.append(base_e[i] + k * 10)
                dup_x.append(base_x[i] + k * 10)
        c5 = build_overlap_clusters(dup_e, dup_x)
        inf5 = auc_cluster_inference(dup_y, dup_s, c5, direction=1, n_boot=0)
        self.assertEqual(inf1["effective_blocks"], 24)
        self.assertEqual(inf5["effective_blocks"], 24)
        self.assertAlmostEqual(inf1["se_cluster"], inf5["se_cluster"], places=5)
        self.assertAlmostEqual(inf1["p_one_sided"], inf5["p_one_sided"], places=5)

        # 2. 200-seed deterministic Monte Carlo calibration under H0 (pure random features across 3 candidates)
        #    Confirmatory FWER across 3 null features must stay controlled (<= 7.5% at alpha=0.05)
        null_fp = 0
        n_seeds = 200
        n_per_dom = 60
        for sd in range(n_seeds):
            r = random.Random(1000 + sd)
            # Discovery + Validation slices (non-overlapping trades)
            y_d = [1 if r.random() < 0.5 else 0 for _ in range(n_per_dom)]
            y_v = [1 if r.random() < 0.5 else 0 for _ in range(n_per_dom)]
            cl_d = [[i] for i in range(n_per_dom)]
            cl_v = [[i] for i in range(n_per_dom)]
            p_raws: list[float] = []
            disc_ok_flags: list[bool] = []
            for _f in range(3):
                s_d = [r.gauss(0.0, 1.0) for _ in range(n_per_dom)]
                s_v = [r.gauss(0.0, 1.0) for _ in range(n_per_dom)]
                auc_d = roc_auc_exact(y_d, s_d) or 0.5
                fdir = 1 if auc_d >= 0.5 else -1
                inf_d = auc_cluster_inference(y_d, s_d, cl_d, direction=fdir, n_boot=0)
                inf_v = auc_cluster_inference(y_v, s_v, cl_v, direction=fdir, n_boot=0)
                disc_ok_flags.append(bool(inf_d["p_one_sided"] is not None and inf_d["p_one_sided"] < 0.025))
                p_raws.append(float(inf_v["p_one_sided"]) if inf_v["p_one_sided"] is not None else 1.0)
            from ethan_diagnose.stats_core import holm_bonferroni

            p_holms = holm_bonferroni(p_raws)
            any_conf = any(
                d_ok and ph is not None and ph < 0.05
                for d_ok, ph in zip(disc_ok_flags, p_holms)
            )
            if any_conf:
                null_fp += 1
        fwer = null_fp / n_seeds
        self.assertLessEqual(fwer, 0.075, f"Null confirmatory FWER too high: {fwer:.4f} ({null_fp}/{n_seeds})")

        # 3. Strong planted signal feature (power >= 85% across 40 deterministic seeds)
        sig_hits = 0
        for sd in range(40):
            r = random.Random(5000 + sd)
            trades_s = []
            fmap_s = {}
            for dom in ("A", "B"):
                for i in range(50):
                    x_sig = r.gauss(0.0, 1.0)
                    x_noise = r.gauss(0.0, 1.0)
                    p_w = 1.0 / (1.0 + pow(2.718281828, -(1.6 * x_sig)))
                    win = r.random() < p_w
                    trades_s.append(_tr(f"{dom}_{i}", i * 7200.0, i * 7200.0 + 3600.0, domain=dom, ret=(0.02 if win else -0.02)))
                    fmap_s[(dom, f"{dom}_{i}")] = [x_sig, x_noise]
            ft_s = FeatureTable(
                feature_names=["strong_sig", "pure_noise"],
                feature_groups={},
                rows_by_trade_id={},
                lookahead_checked=True,
                causality_status="verified_timestamp",
                rows_by_key=fmap_s,
            )
            m6_s = run_meta_labeling(trades_s, ft_s, _ANALYSIS_DEFAULTS, _THRESHOLD_DEFAULTS, block_bootstrap_samples=60)
            if "strong_sig" in m6_s["confirmatory_features"]:
                sig_hits += 1
        self.assertGreaterEqual(sig_hits / 40.0, 0.85, f"Signal detection power too low: {sig_hits}/40")

    def test_v031_m2_partial_coverage_uses_min_completed_across_horizons(self) -> None:
        from ethan_diagnose.evidence_v2 import assemble_v2_envelope

        demo_cfg = REPO_ROOT / "examples" / "trade-autopsy.toml"
        cfg = load_and_validate_config(demo_cfg)
        rep = run_autopsy(cfg, demo_cfg.parent)
        m2 = dict(rep["modules"]["module2_edge_ratio"])
        tot = int(rep["project"]["total_trades"])
        m2["computed_trades_by_horizon"] = {"3h": tot, "24h": tot - 2}
        m2["censored_trades_by_horizon"] = {"3h": 0, "24h": 2}
        m2["internal_gap_by_horizon"] = {"3h": 0, "24h": 0}
        report, brief, _ = assemble_v2_envelope(
            config=cfg,
            base_dir=demo_cfg.parent,
            version=(REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip(),
            profile="core",
            input_rows={"trades": tot},
            hyg=rep["accounting"]["hygiene"],
            eco=rep["accounting"]["economics"],
            rec=rep["accounting"]["reconciliation"],
            m1=rep["modules"]["module1_mae_mfe_taxonomy"],
            m2=m2,
            m3=rep["modules"]["module3_wick_sweep_audit"],
            m4=rep["modules"]["module4_loss_clustering"],
            m5=rep["modules"]["module5_whipsaw_attribution"],
            m6=rep["modules"]["module6_meta_labeling"],
            m7=rep["regime_and_periods"],
            project_summary=rep["project"],
        )
        chk = report["checks"]["M2.edge_ratio"]
        self.assertEqual(chk["coverage"]["state"], "partial")
        self.assertEqual(chk["coverage"]["used"], tot - 2)
        self.assertEqual(chk["coverage"]["eligible"], tot)
        self.assertIn("PARTIAL_HORIZON_COVERAGE", chk["reason_codes"])
        brief_row = next(r for r in brief["checks"] if r[0] == "M2.edge_ratio")
        self.assertIn(f"({tot - 2}/{tot})", brief_row[4])


if __name__ == "__main__":
    unittest.main()
