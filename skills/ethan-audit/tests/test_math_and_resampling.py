"""Unit tests for stats_math, math_core, cscv, and resampling primitives."""

from __future__ import annotations

import itertools
import math
import random
import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from ethan_audit import resampling, stats_math  # noqa: E402


class TestStatsMath(unittest.TestCase):
    def test_norm_cdf_ppf_roundtrip(self) -> None:
        for p in (1e-6, 0.001, 0.025, 0.1, 0.5, 0.9, 0.975, 0.999, 1.0 - 1e-6):
            z = stats_math.norm_ppf(p)
            self.assertAlmostEqual(stats_math.norm_cdf(z), p, places=12)
        self.assertAlmostEqual(stats_math.norm_ppf(0.975), 1.959963984540054, places=11)

    def test_psr_gaussian_raw_kurtosis_identity(self) -> None:
        # Construct symmetric returns with exact skew=0, raw kurtosis=3 (approx via normal sample)
        rng = random.Random(12345)
        n = 400
        xs = [rng.gauss(0.002, 0.01) for _ in range(n)]
        res = stats_math.probabilistic_sharpe_ratio(xs, sr_benchmark=0.0)
        # Verify denom_sq matches algebraic identity 1 - skew*SR + ((kurt_raw - 1)/4)*SR^2
        sr = res["sr"]
        expected_denom = 1.0 - res["skew"] * sr + ((res["kurtosis_raw"] - 1.0) / 4.0) * sr * sr
        self.assertAlmostEqual(res["denom_sq"], expected_denom, places=14)
        # Also verify exact equality with excess-kurtosis form: 1 + 0.5*SR^2 - skew*SR + (kurt_ex/4)*SR^2
        excess_form = 1.0 + 0.5 * sr * sr - res["skew"] * sr + (res["kurtosis_excess"] / 4.0) * sr * sr
        self.assertAlmostEqual(res["denom_sq"], excess_form, places=14)
        self.assertGreater(res["psr"], 0.95)

    def test_dsr_vfloor_guards_narrow_grid(self) -> None:
        rng = random.Random(7)
        xs = [rng.gauss(0.001, 0.01) for _ in range(250)]
        sr_hat = stats_math.sample_moments(xs)["sr"]
        # Artificially tiny cross-trial variance (narrow grid)
        tiny_pool = [sr_hat, sr_hat - 1e-5, sr_hat + 1e-5]
        dsr = stats_math.deflated_sharpe_ratio(xs, tiny_pool, n_trials_effective=30.0)
        self.assertGreater(dsr["sr_star_vfloor"], dsr["sr_star"])
        self.assertLess(dsr["dsr_vfloor"], dsr["dsr"])
        self.assertEqual(stats_math.expected_max_normal(1.0), 0.0)
        self.assertGreater(stats_math.expected_max_normal(50.0), stats_math.expected_max_normal(10.0))

    def test_jacobi_eigenvalues_and_n_eff(self) -> None:
        # Known 3x3 symmetric matrix with eigenvalues 3, 2, 1
        mat = [[2.0, 0.5, 0.5], [0.5, 2.0, 0.5], [0.5, 0.5, 2.0]]
        eigs = stats_math.jacobi_eigenvalues_symmetric(mat)
        self.assertAlmostEqual(eigs[0], 3.0, places=10)
        self.assertAlmostEqual(eigs[1], 1.5, places=10)
        self.assertAlmostEqual(eigs[2], 1.5, places=10)

        # Identical columns -> N_eff == 1 (default skips Jacobi; extended computes spectral entropy)
        base = [math.sin(i * 0.2) for i in range(120)]
        ne_dup_core = stats_math.effective_num_trials([base, [2.0 * v for v in base], [0.5 * v for v in base]])
        self.assertAlmostEqual(ne_dup_core["n_eff_pr"], 1.0, places=6)
        self.assertIsNone(ne_dup_core["n_eff_entropy"])
        self.assertFalse(ne_dup_core["spectral_computed"])

        ne_dup = stats_math.effective_num_trials(
            [base, [2.0 * v for v in base], [0.5 * v for v in base]],
            compute_spectral=True,
        )
        self.assertAlmostEqual(ne_dup["n_eff_pr"], 1.0, places=6)
        self.assertAlmostEqual(ne_dup["n_eff_entropy"], 1.0, places=6)
        self.assertTrue(ne_dup["converged"])

        # Orthogonal / uncorrelated columns -> N_eff close to N
        rng = random.Random(99)
        indep = [[rng.gauss(0.0, 1.0) for _ in range(400)] for _ in range(5)]
        ne_ind = stats_math.effective_num_trials(indep, compute_spectral=True)
        self.assertGreater(ne_ind["n_eff_pr"], 4.5)
        self.assertLessEqual(ne_ind["n_eff_pr"], 5.0 + 1e-9)
        self.assertGreater(ne_ind["n_eff_entropy"], 4.7)

    def test_lo2002_positive_autocorr_shrinks_annualized_sharpe(self) -> None:
        rng = random.Random(11)
        ar1 = [0.0]
        for _ in range(399):
            ar1.append(0.6 * ar1[-1] + rng.gauss(0.002, 0.01))
        m = stats_math.sample_moments(ar1, periods_per_year=252.0)
        self.assertGreater(m["lag1_autocorr"], 0.4)
        self.assertLess(m["sr_ann_lo2002"], m["sr_ann_naive"])

    def test_wilcoxon_exact_dp_normal_approx_and_deadband(self) -> None:
        # Exact DP for n=10 all positive -> p_greater = 1 / 2^10
        w_exact = stats_math.wilcoxon_signed_rank([0.01 * (i + 1) for i in range(10)], zero_tol=1e-12)
        self.assertEqual(w_exact["method"], "exact_dp")
        self.assertAlmostEqual(w_exact["p_greater"], 1.0 / 1024.0, places=12)

        # Noise deadband removes micro-ripples (~1e-6)
        ripples = [1e-6, -2e-6, 3e-6, 0.02, 0.03, 0.025, 0.015, 0.04, 0.035]
        w_db = stats_math.wilcoxon_signed_rank(ripples, zero_tol=0.0001)
        self.assertEqual(w_db["n_nonzero"], 6)
        self.assertEqual(w_db["n_pos"], 6)

        # Normal approximation for n=30
        w_norm = stats_math.wilcoxon_signed_rank([0.005 + 0.001 * (i % 5) for i in range(30)], zero_tol=1e-12)
        self.assertEqual(w_norm["method"], "normal_approx_tie_cc")
        self.assertLess(w_norm["p_greater"], 0.001)

        # Paired t-test matches exact t distribution
        pt = stats_math.paired_t_test([0.02, 0.03, 0.01, 0.04, 0.025, 0.035])
        self.assertGreater(pt["t_stat"], 4.0)
        self.assertLess(pt["p_greater"], 0.005)


class TestResamplingAndCSCV(unittest.TestCase):
    def test_cscv_matches_naive_concatenation_and_separates_signal_vs_noise(self) -> None:
        rng = random.Random(2026)
        s_blocks = 6
        blk_len = 30
        # 1 genuine dominant strategy + 5 noise strategies
        names = ["dominant"] + [f"noise_{i}" for i in range(5)]
        blocks = []
        for _ in range(s_blocks):
            blk = [[rng.gauss(0.015, 0.01) for _ in range(blk_len)]]
            for _ in range(5):
                blk.append([rng.gauss(0.0, 0.01) for _ in range(blk_len)])
            blocks.append(blk)

        res = resampling.cscv_pbo(blocks, names, metric="sharpe", purge_bars=2)
        self.assertEqual(res["n_splits"], 20)
        self.assertEqual(res["purge_bars_per_side"], 2)
        self.assertEqual(res["pbo"], 0.0)

        # Independently verify ALL splits IS/OOS winner scores against naive concatenation
        purged = [[col[2:-2] for col in blk] for blk in blocks]
        naive_is_scores = []
        naive_oos_scores = []
        for is_idx in itertools.combinations(range(s_blocks), s_blocks // 2):
            oos_idx = [s for s in range(s_blocks) if s not in is_idx]
            j_is = [stats_math.sample_moments([v for s in is_idx for v in purged[s][m]])["sr"] for m in range(len(names))]
            j_oos = [stats_math.sample_moments([v for s in oos_idx for v in purged[s][m]])["sr"] for m in range(len(names))]
            best_m = max(range(len(names)), key=lambda m: j_is[m])
            naive_is_scores.append(j_is[best_m])
            naive_oos_scores.append(j_oos[best_m])
        self.assertAlmostEqual(res["mean_is_winner_score"], sum(naive_is_scores) / len(naive_is_scores), places=12)
        self.assertAlmostEqual(res["mean_oos_winner_score"], sum(naive_oos_scores) / len(naive_oos_scores), places=12)

        # Pure i.i.d. noise pool should have non-trivial PBO (near 0.5)
        noise_blocks = [
            [[rng.gauss(0.0, 0.01) for _ in range(30)] for _ in range(12)]
            for _ in range(6)
        ]
        res_noise = resampling.cscv_pbo(noise_blocks, [f"n{i}" for i in range(12)], metric="sharpe")
        self.assertGreater(res_noise["pbo"], 0.25)

    def test_hansen_spa_ordering_and_signal_detection(self) -> None:
        rng = random.Random(55)
        t_len = 240
        # 1 strong positive model, 3 neutral noise models, 2 clearly poor models
        strong = [rng.gauss(0.008, 0.01) for _ in range(t_len)]
        neutrals = [[rng.gauss(0.0, 0.01) for _ in range(t_len)] for _ in range(3)]
        poors = [[rng.gauss(-0.012, 0.01) for _ in range(t_len)] for _ in range(2)]
        cols = [strong, *neutrals, *poors]
        names = ["strong", "n1", "n2", "n3", "poor1", "poor2"]

        spa = resampling.hansen_spa_test(cols, names, mean_block_len=6.0, n_boot=600, seed=42)
        self.assertLessEqual(spa["p_lower"], spa["p_consistent"] + 1e-12)
        self.assertLessEqual(spa["p_consistent"], spa["p_upper"] + 1e-12)
        self.assertEqual(spa["best_trial"], "strong")
        self.assertLess(spa["p_consistent"], 0.02)
        self.assertGreaterEqual(spa["n_poor_models_excluded"], 2)

        # Pure noise pool should not reject H0
        noise_cols = [[rng.gauss(0.0, 0.01) for _ in range(t_len)] for _ in range(5)]
        spa_n = resampling.hansen_spa_test(noise_cols, [f"m{i}" for i in range(5)], mean_block_len=6.0, n_boot=400, seed=7)
        self.assertLessEqual(spa_n["p_lower"], spa_n["p_consistent"] + 1e-12)
        self.assertLessEqual(spa_n["p_consistent"], spa_n["p_upper"] + 1e-12)
        self.assertGreater(spa_n["p_consistent"], 0.10)

    def test_ex_top_k_and_lopo_jackknife(self) -> None:
        # One huge outlier drives all gains -> exTop1 flips negative
        diffs = [0.25, -0.02, -0.01, -0.01, -0.02, -0.01]
        ex = resampling.ex_top_k_jackknife(diffs, diffs, ks=(1, 3))
        self.assertGreater(ex["total_delta_log"], 0.0)
        self.assertFalse(ex["ex_top_k"]["exTop1"]["stays_positive_log"])

        lopo = resampling.lopo_jackknife(
            {"2021": 0.40, "2022": 0.05, "2023": 0.05, "2024": 0.05},
            {"2021": 0.05, "2022": 0.04, "2023": 0.04, "2024": 0.04},
        )
        self.assertEqual(lopo["worst_dropped_period"], "2021")
        self.assertGreater(lopo["max_single_period_share"], 0.85)


if __name__ == "__main__":
    unittest.main()
