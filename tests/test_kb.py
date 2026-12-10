#!/usr/bin/env python3
"""Unit tests for scripts/kb.py (frontmatter, bilingual BM25 search, and lint guards)."""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import kb  # noqa: E402


class TestKnowledgeBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.cards = kb.collect_cards(REPO_ROOT)

    def test_minimum_card_count_and_unique_ids(self) -> None:
        self.assertGreaterEqual(len(self.cards), 185)
        ids = [c["id"] for c in self.cards]
        self.assertEqual(len(ids), len(set(ids)))

    def test_strict_lint_passes_on_repo(self) -> None:
        errors, _warnings = kb.run_lint(REPO_ROOT, strict=True)
        self.assertEqual(errors, [], f"Unexpected lint errors: {errors}")

    def test_bilingual_queries_hit_expected_cards(self) -> None:
        cases = [
            ("止损 跳空 滑点", "bt-engine-realism-pitfalls"),
            ("过拟合 DSR PBO", "bt-overfitting-six-layer-audit"),
            ("资金费率 基差", "strat-funding-rate-basis"),
            ("Maker 逆向选择", "exec-maker-first-and-adverse-selection"),
            ("paper PnL bug polymarket", "case-polymarket-autopsy"),
            ("Qlib 加密因子", "sys-qlib-methodology-and-crypto-migration"),
            ("凯利", "risk-kelly-criterion"),
            ("Alpha101 公式因子", "ind-worldquant-101-alphas"),
            ("海龟 唐奇安 突破", "strat-turtle-donchian-breakout"),
            ("订单簿 队列 延迟", "exec-queue-position-and-latency-modeling"),
            ("HRP 层次风险平价", "risk-hierarchical-risk-parity-hrp"),
            ("Knight Capital 事故", "case-knight-capital-2012"),
            ("COT 持仓 拥挤度", "ind-cot-and-sentiment-positioning"),
            ("Ehlers SuperSmoother 巴特沃斯", "ind-ehlers-dsp-filters-and-cycles"),
            ("Nadaraya Lorentzian 重绘", "ind-kernel-regression-and-knn-indicators"),
        ]
        for query, expected_id in cases:
            hits = kb.score_cards(self.cards, query)[:3]
            hit_ids = [c["id"] for _, c in hits]
            self.assertIn(
                expected_id,
                hit_ids,
                f"Query '{query}' expected '{expected_id}' in top 3, got {hit_ids}",
            )

    def test_lint_catches_negative_samples(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            (tmp / "kb" / "03-backtesting-validation").mkdir(parents=True)
            bad_card = tmp / "kb" / "03-backtesting-validation" / "bad.md"
            bad_card.write_text(
                "---\n"
                "id: bt-bad\n"
                'title: "Bad Card"\n'
                "domain: 03-backtesting-validation\n"
                "kind: pitfall\n"
                "tags: [test]\n"
                "evidence: empirical\n"
                "updated: 2026-12-10\n"
                'summary: "Testing negative lint."\n'
                "---\n\n"
                "See [broken](./does-not-exist.md) and Ask Claude at https://claude.ai/new\n"
                "Promo: https://hft.md/questions/ and 让 Claude 来写 ↓\n"
                "| A | B |\n|---|---|\n| 1 | 2 | 3 |\n"
                "Leak: /Users/alice/secret\n",
                encoding="utf-8",
            )
            errors, _ = kb.run_lint(tmp, strict=False)
            joined = "\n".join(errors)
            self.assertIn("broken relative link", joined)
            self.assertIn("Claude-Code/promo residue", joined)
            self.assertIn("broken markdown table", joined)
            self.assertIn("thin card body", joined)
            self.assertIn("privacy/secret guard", joined)

    def test_frontmatter_parser_multiline_and_inline(self) -> None:
        raw = (
            "---\n"
            "id: test-1\n"
            'title: "Test Card"\n'
            "tags: [alpha, beta]\n"
            "sources:\n"
            '  - "Paper A"\n'
            '  - "Paper B"\n'
            "---\n\n"
            "## Section 1\nBody text.\n"
        )
        meta, body = kb.parse_frontmatter(raw)
        self.assertEqual(meta["id"], "test-1")
        self.assertEqual(meta["tags"], ["alpha", "beta"])
        self.assertEqual(meta["sources"], ["Paper A", "Paper B"])
        self.assertEqual(kb.extract_headings(body), ["Section 1"])


if __name__ == "__main__":
    unittest.main()
