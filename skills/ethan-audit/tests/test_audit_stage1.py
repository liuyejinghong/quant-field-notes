"""Stage 1: selection, leverage, ledger and deterministic legacy oracles."""
import json
import math
from pathlib import Path
import random
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from ethan_audit import config, cscv, io_loaders, layers_and_report, resampling
from ethan_audit.paired_risk import paired_risk


class Stage1Audit(unittest.TestCase):
    def test_leverage_replica_and_studentized_pair(self):
        r = random.Random(17)
        base = [r.gauss(.004, .01) for _ in range(160)]
        cand = [v * 1.09 for v in base]
        mat = io_loaders.PeriodReturnMatrix(list(map(str, range(160))), "B", base, {"C": cand, "X": base}, "log", None, None)
        cfg = {"analysis": dict(config._ANALYSIS_DEFAULTS, bootstrap_samples=120),
               "thresholds": config._THRESHOLD_DEFAULTS}
        out = layers_and_report.eval_layer4(mat, "C", cfg)
        self.assertIn(out["signal"], ("warning", "caution"))
        self.assertIn("PURE_LEVERAGE_REPLICA", out["reason_codes"])
        self.assertEqual(out["paired_risk"]["status"], "unavailable")
        self.assertIsNone(out["paired_risk"]["memmel"])
        simple = paired_risk(list(map(math.log1p, cand)), list(map(math.log1p, base)),
                             block=5, samples=120, seed=42, return_type="simple")
        self.assertIn("PURE_LEVERAGE_REPLICA", simple["reason_codes"])
        noisy = [v * 1.15 + r.uniform(-.0004, .0004) for v in base]
        pair = paired_risk(noisy, base, block=5, samples=120, seed=42)
        self.assertIn("VOLATILITY_UP_NO_SHARPE_GAIN", pair["reason_codes"])
        self.assertEqual(pair["equal_vol_hac"]["status"], "ok")
        self.assertGreater(pair["memmel"]["p_two_sided"], .05)
        lo, hi = pair["ledoit_wolf"]["ci95"]
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)
        self.assertEqual(pair, paired_risk(noisy, base, block=5, samples=120, seed=42))
        self.assertIsNone(paired_risk(noisy, [0.]*160, block=5, samples=120, seed=42)["k_vol"])

    def test_pool_dilution_does_not_rewrite_pbo(self):
        blocks = []
        for i in range(8):
            a = .004 if i < 4 else -.002
            b = .002 - a
            blocks.append([[v + d for d in (-.0001, .0001)] for v in (a, b, -.05, -.06, -.07, -.08)])
        data = cscv.cscv_pbo(blocks, list("abcdef"))
        ref = cscv.cscv_pbo([row[:2] for row in blocks], ["a", "b"])
        self.assertTrue(data["pool_sensitivity"]["warning"])
        self.assertEqual(data["pool_sensitivity"]["pbo_filtered"], ref["pbo"])
        self.assertLess(data["pbo"], ref["pbo"])

    def test_ledger_union_provenance_standalone_and_window_guard(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            periods = list(map(str, range(40)))
            returns = [i % 4 * .001 for i in range(40)]
            (root / "r.csv").write_text("period,C\n" + "".join(f"{p},{r}\n" for p, r in zip(periods, returns)))
            ledger = root / "trial_ledger.jsonl"
            row = dict(periods=periods, return_type="simple", return_unit="decimal", returns=returns)
            rows = [row, dict(row, returns=returns[::-1]), row]
            ledger.write_text("".join(json.dumps(item)+"\n" for item in rows))
            cfg = config.validate_config_dict({"project": {"name": "solo"}, "inputs": {
                "trial_ledger": {"file": ledger.name}, "period_returns": {
                    "file": "r.csv", "standalone": True, "return_type": "simple"}},
                "analysis": {"bootstrap_samples": 100}})
            bundle = layers_and_report.run_audit_bundle(cfg, root)
            l4 = bundle["details"]["L4"]
            self.assertEqual(l4["trial_ledger"]["N_total"], 2)
            self.assertEqual(l4["dsr_scenarios"]["cumulative_provenance"]["abs"]["n_trials"], 2)
            self.assertEqual(l4["stationary_bootstrap_paired"]["status"], "unavailable")
            self.assertNotIn("sr_hac_excess", l4)
            self.assertEqual(bundle["handoff"]["trial_count"], 2)
            self.assertEqual(bundle["details"]["L1"]["signal"], "unavailable")
            for change in ({"periods": periods[::-1]}, {"return_unit": "invalid"}, {"sha256": "incorrect"}):
                ledger.write_text(json.dumps(dict(row, **change)))
                with self.assertRaises(io_loaders.LoaderError):
                    layers_and_report.load_all_inputs(cfg, root)

    def test_same_seed_pre_stage1_golden(self):
        g = random.Random(42)
        x, y, z = [[g.uniform(-.02, .02) for _ in range(137)] for _ in range(3)]
        kw = dict(mean_block_len=5, n_boot=201, seed=42)
        paired, means = resampling.stream_joint_bootstrap(x, y, [[x, y, z]], periods_per_year=252, **kw)
        spa = resampling.hansen_spa_test([x, y, z], list("abc"), column_means=means, **kw)
        runs = resampling.stationary_block_bootstrap_runs(137, **kw)
        self.assertEqual(paired, resampling.stationary_bootstrap_paired_test(x, y, boot_runs=runs, **kw))
        self.assertEqual(spa, resampling.hansen_spa_test([x, y, z], list("abc"), boot_runs=runs, **kw))
        self.assertAlmostEqual(paired["t_hac"], -.916797661102729, delta=1e-13)
        self.assertAlmostEqual(spa["maxt_q95"], 2.064062344474401, delta=1e-13)
        self.assertEqual(spa["p_white_rc"], .5643564356435643)
        self.assertEqual(spa["p_consistent"], .5297029702970297)
        for got, want in zip(paired["excess_calmar_ci95"], [-12.432114686068395, 2.662599442301582]):
            self.assertLess(abs(got - want), 1e-12)
        self.assertIsNone(resampling.calmar_from_log_returns([.1, -1e-10], 252))

    @staticmethod
    def _bundle(base, trials):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with (root / "r.csv").open("w") as f:
                print("period", "B", *trials, sep=",", file=f)
                for i, row in enumerate(zip(base, *trials.values(), strict=True)):
                    print(i, *row, sep=",", file=f)
            cfg = config.validate_config_dict({
                "project": {"name": "guards", "candidate": "C"},
                "inputs": {"period_returns": {"file": "r.csv", "baseline_col": "B",
                                              "return_type": "log", "return_unit": "decimal"}},
                "provenance": {"trial_count": len(trials), "holdout_status": "untouched"},
                "analysis": {"bootstrap_samples": 100, "periods_per_year": 252},
            })
            return layers_and_report.run_audit_bundle(cfg, root)

    def _assert_blocked(self, bundle, code, check):
        self.assertIn(code, bundle["details"]["L4"]["reason_codes"])
        self.assertNotEqual(bundle["details"]["L4"]["signal"], "clear")
        result = bundle["report"]["checks"][check]
        self.assertIn(code, result["reason_codes"])
        self.assertNotEqual(result["status"]["signal"], "supports")
        self.assertIn(code, bundle["handoff"]["blockers"])
        self.assertEqual(bundle["handoff"]["state"], "needs_data")

    def test_h1_significantly_worse_sharpe_blocks_positive_excess(self):
        rng = random.Random(32)
        base = [rng.gauss(.01, .01) for _ in range(300)]
        cand = [1.50*b - .002 + rng.gauss(0., .004) for b in base]
        bundle = self._bundle(base, {"C": cand, "D": [b-.005 for b in base]})
        layer = bundle["details"]["L4"]
        m = layer["paired_risk"]["memmel"]
        self.assertGreater(layer["stationary_bootstrap_paired"]["t_hac"], 2)
        self.assertLess(m["z"], 0)
        self.assertLess(m["p_two_sided"], .05)
        self._assert_blocked(bundle, "VOLATILITY_UP_NO_SHARPE_GAIN", "L4.sr_hac")
        self.assertAlmostEqual(m["p_greater"], 1-m["p_two_sided"]/2)

    def test_h2_noisy_and_high_correlation_leverage_reach_handoff(self):
        rng = random.Random(2026)
        base = [rng.gauss(.004, .01) for _ in range(252)]
        noise = [rng.gauss(0, .0005) for _ in base]
        alt = [1.02*b + rng.gauss(0, .002) for b in base]
        for k in (1.09, 1.08, 1.04):
            with self.subTest(k=k):
                bundle = self._bundle(base, {"C": [k*b+e for b, e in zip(base, noise)], "D": alt})
                pair = bundle["details"]["L4"]["paired_risk"]
                self.assertGreater(pair["correlation"], .98)
                self.assertLess(pair["k_vol"], 1.10)
                self._assert_blocked(bundle, "VOLATILITY_UP_NO_SHARPE_GAIN", "L4.sr_hac")
                self.assertGreaterEqual(pair["memmel"]["p_greater"], .05)

    def test_h2_independent_alpha_and_one_sided_boundary(self):
        rng = random.Random(18)
        base = [rng.gauss(0, .01) for _ in range(300)]
        noise = [rng.gauss(0, .013) for _ in base]
        for exposure in (0., .7):
            cand = [exposure*b + e + .006 for b, e in zip(base, noise)]
            bundle = self._bundle(base, {"C": cand, "D": [e+.001 for e in noise]})
            pair = bundle["details"]["L4"]["paired_risk"]
            self.assertGreater(pair["k_vol"], 1.05)
            self.assertLess(abs(pair["correlation"]), .8)
            self.assertLess(pair["memmel"]["p_greater"], .05)
            self.assertEqual(pair["reason_codes"], [])
            self.assertNotIn("VOLATILITY_UP_NO_SHARPE_GAIN", bundle["handoff"]["blockers"])
        # Exact orthogonal zero-mean paths with z between one- and two-sided cutoffs.
        pair = paired_risk([x+.003 for x in [.012, -.012]*50],
                           [.01, .01, -.01, -.01]*25, block=3, samples=100, seed=42)
        self.assertGreater(pair["memmel"]["p_two_sided"], .05)
        self.assertLess(pair["memmel"]["p_greater"], .05)
        self.assertEqual(pair["reason_codes"], [])

    def test_h3_one_remaining_strategy_cannot_support_raw_pbo(self):
        rng = random.Random(303)
        trials = {"C": [rng.gauss(0., .01) for _ in range(160)]}
        trials.update({f"D{i}": [rng.gauss(-.02, .005) for _ in range(160)] for i in range(10)})
        bundle = self._bundle([0.]*160, trials)
        cscv_result = bundle["details"]["L4"]["cscv_pbo"]
        self.assertEqual(cscv_result["pbo"], 0.)
        self._assert_blocked(bundle, "PBO_DILUTED_BY_WEAK_POOL", "L4.cscv_pbo")
        screen = cscv_result["pool_sensitivity"]
        self.assertTrue(screen["warning"])
        self.assertEqual(screen["remaining_active"], 1)
        self.assertEqual(len(screen["excluded"]), 10)
        self.assertIsNone(screen["pbo_filtered"])
        self.assertEqual(screen["reason"], "insufficient_active_after_pruning")

    def test_m1_cross_convention_ledger_dedup_and_exact_hash(self):
        import hashlib
        import struct
        rng = random.Random(77)
        periods = list(map(str, range(60)))
        raw = [0. if i % 10 == 0 else rng.gauss(.001, .01) for i in range(60)]
        logs = list(map(math.log1p, raw))
        matrix = io_loaders.PeriodReturnMatrix(periods, "B", [0.]*60, {"C": logs}, "simple", None, None)
        def row(rt, unit, values):
            return dict(periods=periods, return_type=rt, return_unit=unit, returns=values)
        distinct = list(logs)
        distinct[2] += 1e-10
        rows = [row("log", "decimal", logs), row("simple", "percent", [v*100 for v in raw]),
                row("log", "percent", [v*100 for v in logs]), row("simple", "decimal", raw),
                row("log", "decimal", distinct), row("log", "percent", [v*100 for v in distinct])]
        rows[0]["sha256"] = hashlib.sha256(b"".join(struct.pack(">d", v) for v in logs)).hexdigest()
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "trials.jsonl"
            def load(entries):
                path.write_text("\n\n".join(map(json.dumps, entries)))
                return io_loaders.load_trial_ledger({"file": path.name}, path.parent, matrix)
            for order in (rows, rows[::-1]):
                self.assertEqual(load(order), dict(rows=6, pool_unique=1, new_unique=1,
                                                   N_total=2, duplicate_rows=5))
            for bad in (dict(rows[0], return_type="net"), dict(rows[0], return_unit=None),
                        dict(rows[0], returns=distinct), row("simple", "percent", [-100.]*60)):
                with self.assertRaises(io_loaders.LoaderError):
                    load([bad])

    def test_l1_constant_shift_keeps_inference_but_copies_do_not(self):
        rng = random.Random(98)
        base = [rng.gauss(.0005, .01) for _ in range(300)]
        shifted = [v+.002 for v in base]
        bundle = self._bundle(base, {"C": shifted, "D": [v-.001 for v in base]})
        risk = bundle["details"]["L4"]["paired_risk"]
        self.assertEqual(risk["reason_codes"], [])
        self.assertNotIn("SINGULAR_SHARPE_PAIR", bundle["handoff"]["blockers"])
        self.assertEqual(risk["status"], "ok")
        self.assertGreater(risk["memmel"]["z"], 0)
        self.assertAlmostEqual(risk["equal_vol_hac"]["mean"], .002)
        for xs, code in ((base, "SINGULAR_SHARPE_PAIR"), ([.002]*300, "ZERO_VOLATILITY"),
                         ([1.09*v for v in base], "PURE_LEVERAGE_REPLICA")):
            pair = paired_risk(xs, base, block=7, samples=100, seed=42)
            self.assertIn(code, pair["reason_codes"])
            self.assertIsNone(pair["memmel"])
