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
        self.assertGreaterEqual(len(self.cards), 260)
        ids = [c["id"] for c in self.cards]
        self.assertEqual(len(ids), len(set(ids)))

    def test_strict_lint_passes_on_repo(self) -> None:
        errors, warnings = kb.run_lint(REPO_ROOT, strict=True)
        self.assertEqual(errors, [], f"Unexpected lint errors: {errors}")
        self.assertEqual(warnings, [], f"Unexpected lint warnings: {warnings}")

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
            ("VaR CVaR", "risk-var-cvar-and-stress-testing"),
            ("收盘集合竞价", "exec-closing-auction-nasdaq-cross-imbalance"),
            ("backwardation", "strat-commodity-term-structure"),
            ("TWR MWR 份额化净值", "risk-cash-flow-and-nav-accounting-twr-mwr"),
            ("PERMNO FIGI 代码复用", "sys-security-master-and-historical-identifiers"),
            ("整手 离散取整 min_notional", "risk-discrete-portfolio-rounding-and-lot-constraints"),
            ("Watermark 迟到数据 截面冻结", "sys-cross-sectional-realtime-snapshot-and-watermark"),
            ("RTO RPO Fencing Token 脑裂", "sys-host-failover-dr-and-single-writer-guard"),
            ("1099-B W-8BEN 税务批次", "exec-tax-lots-cost-basis-and-broker-reconciliation"),
            ("DV01 KRD 关键利率久期 凸性", "risk-fixed-income-risk-units-dv01-krd-convexity"),
        ]
        for query, expected_id in cases:
            hits = kb.score_cards(self.cards, query)[:3]
            hit_ids = [c["id"] for _, c in hits]
            self.assertIn(
                expected_id,
                hit_ids,
                f"Query '{query}' expected '{expected_id}' in top 3, got {hit_ids}",
            )

    def test_synonym_pollution_regressions_and_longest_match(self) -> None:
        # VaR CVaR must rank VaR/CVaR #1 and must NOT pull vector-autoregression into top 3
        var_top3 = [c["id"] for _, c in kb.score_cards(self.cards, "VaR CVaR")[:3]]
        self.assertEqual(var_top3[0], "risk-var-cvar-and-stress-testing")
        self.assertNotIn("found-vector-autoregression-granger-and-bvar", var_top3)
        # 收盘集合竞价 must rank NASDAQ Closing Cross #1
        close_top3 = [c["id"] for _, c in kb.score_cards(self.cards, "收盘集合竞价")[:3]]
        self.assertEqual(close_top3[0], "exec-closing-auction-nasdaq-cross-imbalance")
        # backwardation must rank commodity term structure #1
        back_top3 = [c["id"] for _, c in kb.score_cards(self.cards, "backwardation")[:3]]
        self.assertEqual(back_top3[0], "strat-commodity-term-structure")

    def test_doctor_schema_and_clean_repo(self) -> None:
        report = kb.run_doctor(REPO_ROOT)
        self.assertEqual(report["schema_version"], 1)
        self.assertEqual(report["errors"], [], f"Doctor errors: {report['errors']}")
        self.assertEqual(report["stats"]["orphan_count"], 0)
        self.assertGreaterEqual(report["stats"]["card_count"], 260)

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

            # Inline code span containing escaped \$ must also be flagged
            bad_bt = tmp / "kb" / "03-backtesting-validation" / "bad_bt.md"
            bad_bt.write_text(
                "---\n"
                "id: bt-bad-bt\n"
                'title: "Bad Backtick"\n'
                "domain: 03-backtesting-validation\n"
                "kind: concept\n"
                "tags: [test, lint, backtick]\n"
                "evidence: practitioner\n"
                "updated: 2026-12-12\n"
                'summary: "Testing escaped dollar inside inline code span."\n'
                "---\n\n"
                + ("Dense quant prose with `\\$100` inside inline backticks. " * 20),
                encoding="utf-8",
            )
            err_bt, _ = kb.run_lint(tmp, strict=False)
            self.assertIn("inside inline code span", "\n".join(err_bt))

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

    def test_ascii_synonym_boundary_no_false_substring_match(self) -> None:
        # "sr" is a synonym for "sharpe", but must NOT trigger inside "strategy"
        _, expanded = kb.expand_query_tokens("strategy layout")
        self.assertNotIn("sharpe", expanded)
        # Direct token "sr" MUST still expand to "sharpe"
        _, expanded_sr = kb.expand_query_tokens("sr comparison")
        self.assertIn("sharpe", expanded_sr)

    def test_changed_card_strict_checks_and_local_privacy_patterns(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            (tmp / "kb" / "03-backtesting-validation").mkdir(parents=True)
            (tmp / ".local-private").mkdir(parents=True)
            (tmp / ".local-private" / "privacy_patterns.txt").write_text(
                "# local custom token\n\\bsecret_project_x\\b\n",
                encoding="utf-8",
            )
            card = tmp / "kb" / "03-backtesting-validation" / "sample.md"
            card.write_text(
                "---\n"
                "id: Bad_ID\n"
                'title: "Sample"\n'
                "domain: 03-backtesting-validation\n"
                "kind: concept\n"
                "tags: [only-one]\n"
                "evidence: empirical\n"
                "updated: 2026/12/11\n"
                'summary: "A valid length summary for testing changed checks."\n'
                "---\n\n"
                "# Sample\n\n"
                + ("Dense quant text without required headings. " * 25)
                + "\nLeaked secret_project_x here.\n",
                encoding="utf-8",
            )
            rel = "kb/03-backtesting-validation/sample.md"
            import contextlib
            import io

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                errors, _ = kb.run_lint(tmp, strict=False, changed_files={rel})
            joined = "\n".join(errors)
            self.assertIn("lowercase kebab-case", joined)
            self.assertIn("YYYY-MM-DD", joined)
            self.assertIn("missing or empty frontmatter 'sources'", joined)
            self.assertIn("tags should contain 3-12", joined)
            self.assertIn("核心判断", joined)
            self.assertIn("failure-mode/boundary H2", joined)
            self.assertIn("关联卡片", joined)
            # Local-only patterns are NOTE-level `[local-private]` and never fail --strict.
            self.assertNotIn("secret_project_x", joined)
            self.assertIn("[local-private]", buf.getvalue())
            self.assertIn("secret_project_x", buf.getvalue())

    def test_summary_numeric_guard_and_code_line_refs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            (tmp / "kb" / "03-backtesting-validation").mkdir(parents=True)
            (tmp / "scripts").mkdir(parents=True)
            (tmp / "scripts" / "small.py").write_text("a=1\nb=2\nc=3\n", encoding="utf-8")
            card = tmp / "kb" / "03-backtesting-validation" / "drift.md"
            fm = (
                "---\n"
                "id: bt-drift\n"
                'title: "Drift Test"\n'
                "domain: 03-backtesting-validation\n"
                "kind: concept\n"
                "tags: [alpha, beta, gamma]\n"
                "evidence: empirical\n"
                "updated: 2026-12-31\n"
            )
            body_bad = (
                "# Drift\n\n> **核心判断**：正文写的是 1.94 倍夏普。\n\n"
                "源码见 scripts/small.py:1-99 与 small.py:9-3。\n\n"
                + ("Dense quant prose. " * 60)
            )
            rel = "kb/03-backtesting-validation/drift.md"
            card.write_text(
                fm + 'summary: "夏普 2.41。"\n---\n\n' + body_bad,
                encoding="utf-8",
            )
            errors, _ = kb.run_lint(tmp, strict=False, changed_files={rel})
            joined = "\n".join(errors)
            self.assertIn("summary number '2.41' not found", joined)
            self.assertIn("invalid code line reference", joined)
            self.assertIn("exceeds file length", joined)
            # Red -> green: summary number now appears in body, line refs are valid.
            body_ok = (
                "# Drift\n\n> **核心判断**：正文写的是 1.94 倍夏普。\n\n"
                "源码见 scripts/small.py:1-2。\n\n"
                + ("Dense quant prose. " * 60)
            )
            card.write_text(
                fm + 'summary: "夏普 1.94。"\n---\n\n' + body_ok,
                encoding="utf-8",
            )
            errors2, _ = kb.run_lint(tmp, strict=False, changed_files={rel})
            joined2 = "\n".join(errors2)
            self.assertNotIn("summary number", joined2)
            self.assertNotIn("code line reference", joined2)

    def test_claims_flags_unanchored_citations_and_missing_anchor_file(self) -> None:
        import contextlib, io
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            (tmp / "kb" / "04-execution-microstructure").mkdir(parents=True)
            card = tmp / "kb" / "04-execution-microstructure" / "demo.md"
            card.write_text(
                "---\n"
                "id: exec-demo\n"
                'title: "Demo"\n'
                "domain: 04-execution-microstructure\n"
                "kind: concept\n"
                "tags: [hft, demo, test]\n"
                "evidence: peer-reviewed\n"
                "sources:\n"
                '  - "Menkveld (2013)"\n'
                '  - "Freelanced (2018)"\n'
                "updated: 2026-12-11\n"
                'summary: "Demo card for claims anchor check."\n'
                "---\n\n"
                "Verified Menkveld (2013), Gârleanu 与 Pedersen（2013，*Journal of Finance*）, and freelanced Freelanced (2018) with $\\delta \\pm q$.\n",
                encoding="utf-8",
            )
            anchors = tmp / "anchors.md"
            anchors.write_text(
                "Verified anchor: Menkveld (2013)\n"
                "Garleanu, N. & Pedersen, L. H. (2013), Journal of Finance 68(6)\n",
                encoding="utf-8",
            )
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = kb.cmd_claims(
                    files=["kb/04-execution-microstructure/demo.md"],
                    anchors_path=str(anchors),
                    root=tmp,
                )
            self.assertEqual(rc, 0)
            out = buf.getvalue()
            self.assertIn("Menkveld (2013)", out)
            self.assertNotIn("Menkveld (2013) [CHECK-ANCHOR]", out)
            self.assertIn("Journal of Finance", out)
            self.assertNotIn("Journal of Finance [CHECK-ANCHOR]", out)
            self.assertIn("Freelanced (2018) [CHECK-ANCHOR]", out)
            # Missing anchor file must fail non-zero
            err_buf = io.StringIO()
            with contextlib.redirect_stderr(err_buf):
                rc_missing = kb.cmd_claims(
                    files=["kb/04-execution-microstructure/demo.md"],
                    anchors_path=str(tmp / "does-not-exist.md"),
                    root=tmp,
                )
            self.assertEqual(rc_missing, 1)

    def test_p0_empty_token_query_greek_symbols_negative_top_and_h3_show(self) -> None:
        import contextlib, io
        # Punctuation-only query must NOT return all cards at score 1.0
        self.assertEqual(kb.score_cards(self.cards, "!!! ??? ---"), [])
        # Bare Greek symbols normalize to English financial names
        self.assertIn("alpha", kb.tokenize("α"))
        self.assertIn("beta", kb.tokenize("β"))
        self.assertGreater(len(kb.score_cards(self.cards, "α β")), 0)
        # Compound hyphenated ASCII suppresses generic constituent synonym ('treasury-basis' must NOT pull 'funding'/'carry')
        _, exp_tb = kb.expand_query_tokens("treasury-basis")
        self.assertNotIn("funding", exp_tb)
        self.assertNotIn("资金费率", exp_tb)
        self.assertNotIn("carry", exp_tb)
        self.assertIn("implied-repo", exp_tb)
        # Negative --top must fail cleanly with exit code 2
        err_buf = io.StringIO()
        with contextlib.redirect_stderr(err_buf):
            rc_neg = kb.main(["query", "kelly", "--top", "-1"])
        self.assertEqual(rc_neg, 2)
        # --compact and --max-chars work cleanly
        out_buf = io.StringIO()
        with contextlib.redirect_stdout(out_buf):
            rc_cmp = kb.main(["query", "kelly", "--top", "5", "--compact", "--max-chars", "220"])
        self.assertEqual(rc_cmp, 0)
        self.assertIn("risk-kelly-criterion", out_buf.getvalue())
        # show --section matches H3 headings accurately
        h3_buf = io.StringIO()
        with contextlib.redirect_stdout(h3_buf):
            rc_h3 = kb.cmd_show("found-causal-factor-investing-debiased-ml", "碰撞偏误的代数直觉", REPO_ROOT)
        self.assertEqual(rc_h3, 0)
        self.assertIn("碰撞偏误的代数直觉", h3_buf.getvalue())

    def test_claims_ignores_unverified_section_and_checks_summary(self) -> None:
        import contextlib, io
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            (tmp / "kb" / "04-execution-microstructure").mkdir(parents=True)
            card = tmp / "kb" / "04-execution-microstructure" / "u.md"
            card.write_text(
                "---\n"
                "id: exec-u\n"
                'title: "U"\n'
                "domain: 04-execution-microstructure\n"
                "kind: concept\n"
                "tags: [hft, demo, test]\n"
                "evidence: empirical\n"
                "sources:\n"
                '  - "Smith (2020)"\n'
                "updated: 2026-12-12\n"
                'summary: "Summary cites FakePaper (2024) with 99% accuracy."\n'
                "---\n\n"
                "Body cites GhostAuthor (2021).\n",
                encoding="utf-8",
            )
            anchors = tmp / "anchors.md"
            anchors.write_text(
                "## Verified\n- Smith (2020)\n\n## Unverified\n- GhostAuthor (2021)\n",
                encoding="utf-8",
            )
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = kb.cmd_claims(files=["kb/04-execution-microstructure/u.md"], anchors_path=str(anchors), root=tmp)
            self.assertEqual(rc, 0)
            out = buf.getvalue()
            self.assertIn("FakePaper (2024) [CHECK-ANCHOR]", out)
            self.assertIn("GhostAuthor (2021) [CHECK-ANCHOR]", out)

    def test_styles_roadmap_integrity(self) -> None:
        import re

        styles_fp = REPO_ROOT / "STYLES.md"
        self.assertTrue(styles_fp.exists(), "STYLES.md must exist at repo root")
        text = styles_fp.read_text(encoding="utf-8")
        tracks = re.findall(r'^<a id="track-\d+-[a-z-]+"></a>$', text, re.M)
        self.assertGreaterEqual(len(tracks), 9, f"Expected >= 9 tracks, got {len(tracks)}")
        kb_links = sorted(set(re.findall(r"\((kb/[^)#]+\.md)\)", text)))
        self.assertGreaterEqual(len(kb_links), 150, f"Expected >= 150 unique KB links, got {len(kb_links)}")
        missing = [rel for rel in kb_links if not (REPO_ROOT / rel).exists()]
        self.assertEqual(missing, [], f"Broken KB links in STYLES.md: {missing}")

    def test_lint_bold_check_after_single_and_trailing_display_math(self) -> None:
        import contextlib, io

        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            (tmp / "kb" / "05-risk-portfolio").mkdir(parents=True)
            card = tmp / "kb" / "05-risk-portfolio" / "math-bold-test.md"
            card.write_text(
                "---\n"
                "id: risk-math-bold-test\n"
                'title: "Math Bold Test"\n'
                "domain: 05-risk-portfolio\n"
                "kind: concept\n"
                "tags: [risk, cppi, test]\n"
                "evidence: peer-reviewed\n"
                "sources:\n"
                '  - "Black & Jones (1987)"\n'
                "updated: 2026-12-17\n"
                'summary: "Regression test ensuring bold hygiene runs after single-line and trailing-$$ display math blocks."\n'
                "---\n\n"
                "# Math Bold Test\n\n"
                "## 失效方式与反面证据\n\n"
                "$$E_t = \\max(0, m C_t)$$\n\n"
                "$$\n"
                "x = 1 + 2$$\n\n"
                "这里触发**错误粗体（测试）**abc 应该被检出。\n",
                encoding="utf-8",
            )
            buf = io.StringIO()
            with contextlib.redirect_stderr(buf):
                rc = kb.cmd_lint(strict=True, files=["kb/05-risk-portfolio/math-bold-test.md"], root=tmp)
            self.assertEqual(rc, 1)
            self.assertIn("CommonMark right-flanking bold bug", buf.getvalue())

    def test_retrieval_and_structural_hygiene_regressions(self) -> None:
        # 1. momentum and trend synonyms are separated
        _, exp_mom = kb.expand_query_tokens("momentum")
        self.assertIn("动量", exp_mom)
        self.assertNotIn("trend", exp_mom)
        self.assertNotIn("趋势", exp_mom)

        # 2. cross-sectional momentum ranks equities cross-sectional momentum #1
        csm_top3 = [c["id"] for _, c in kb.score_cards(self.cards, "cross-sectional momentum")[:3]]
        self.assertEqual(csm_top3[0], "strat-cross-sectional-momentum")

        # 3. Fama-MacBeth must not hit Ehlers MAMA/FAMA #1
        fm_top5 = [c["id"] for _, c in kb.score_cards(self.cards, "Fama-MacBeth")[:5]]
        self.assertNotIn("ind-ehlers-dsp-filters-and-cycles", fm_top5)

        # 4. 因子分层回测 must not hit 分层回撤熔断 #1, while 分层回撤熔断 still ranks it #1
        qbt_top5 = [c["id"] for _, c in kb.score_cards(self.cards, "因子分层回测")[:5]]
        self.assertNotIn("risk-drawdown-circuit-breakers-and-exit", qbt_top5)
        cb_top3 = [c["id"] for _, c in kb.score_cards(self.cards, "分层回撤熔断")[:3]]
        self.assertEqual(cb_top3[0], "risk-drawdown-circuit-breakers-and-exit")

        # 5. Structural hygiene invariants: 0 near_duplicate_tags, 0 missing subdomains, normalized markets
        report = kb.run_doctor(REPO_ROOT)
        near_dups = [w for w in report["warnings"] if w["code"] == "near_duplicate_tags"]
        self.assertEqual(near_dups, [], f"Unexpected near_duplicate_tags: {near_dups}")
        missing_sub = [c["path"] for c in self.cards if not c["subdomain"].strip()]
        self.assertEqual(missing_sub, [], f"Cards missing subdomain: {missing_sub}")
        bad_markets = [
            (c["path"], c["markets"])
            for c in self.cards
            if "currencies" in c["markets"] or "etfs" in c["markets"]
        ]
        self.assertEqual(bad_markets, [], f"Unnormalized markets: {bad_markets}")

    def test_slim_index_query_matches_collect_cards(self) -> None:
        import contextlib, io, json

        data = kb._load_fresh_index(REPO_ROOT)
        self.assertTrue(data["cards"])
        self.assertTrue(all("body" not in c for c in data["cards"]))

        hydrated = kb._hydrate_bodies(data["cards"], REPO_ROOT)
        for query in ("cross-sectional momentum", "止损 跳空 滑点", "VaR CVaR", "Collateral Haircut"):
            full_hits = [(s, c["id"]) for s, c in kb.score_cards(self.cards, query)]
            slim_hits = [(s, c["id"]) for s, c in kb.score_cards(hydrated, query)]
            self.assertEqual(slim_hits, full_hits, f"Score mismatch on query '{query}'")

        args = kb.build_parser().parse_args(["query", "cross-sectional momentum", "--top", "5", "--json"])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = kb.cmd_query(args, REPO_ROOT)
        self.assertEqual(rc, 0)
        cli_hits = [(item["score"], item["id"]) for item in json.loads(buf.getvalue())]
        expected_hits = [(s, c["id"]) for s, c in kb.score_cards(self.cards, "cross-sectional momentum")[:5]]
        self.assertEqual(cli_hits, expected_hits)


class TestCapsules(unittest.TestCase):
    def test_taxonomy_shape(self) -> None:
        data, tags = kb.load_capsule_taxonomy()
        self.assertEqual(data.get("schema"), "kb_capsules/v1")
        self.assertGreaterEqual(len(tags), 15)
        self.assertLessEqual(len(tags), 25)
        self.assertEqual(len(set(tags)), len(tags))
        entries = data.get("tags", [])
        self.assertEqual([e["tag"] for e in entries], tags)
        for entry in entries:
            self.assertTrue(entry.get("zh") and entry.get("en") and entry.get("desc"))

    def test_capsules_build_and_validate(self) -> None:
        payload = kb.build_capsules(REPO_ROOT)
        _, tags = kb.load_capsule_taxonomy()
        cards = kb.collect_cards(REPO_ROOT)
        errors = kb.validate_capsules(payload, cards, tags)
        self.assertEqual(errors, [], f"Unexpected capsule errors: {errors}")
        self.assertEqual(payload["schema_version"], "kb_capsules/v1")
        self.assertEqual(payload["count"], len(cards))
        self.assertGreaterEqual(payload["count"], 500)
        self.assertTrue(payload["base_url"].startswith("https://"))
        self.assertTrue(payload["generated_at"])
        self.assertEqual(len(payload["tag_vocabulary"]), len(tags))
        seen = set()
        tag_hits = {t: 0 for t in tags}
        for cap in payload["capsules"]:
            self.assertNotIn(cap["id"], seen)
            seen.add(cap["id"])
            self.assertTrue(cap["url"] and not cap["url"].startswith("/"))
            self.assertTrue(cap["title"] and len(cap["title"]) <= 24)
            self.assertTrue(1 <= len(cap["trigger_tags"]) <= 3)
            for t in cap["trigger_tags"]:
                self.assertIn(t, tags)
                tag_hits[t] += 1
            self.assertTrue(cap["one_line_rule"])
            self.assertLessEqual(len(cap["one_line_rule"]), kb.CAPSULE_RULE_MAX)
            self.assertTrue(cap["evidence_ref"])
            self.assertLessEqual(len(cap["evidence_ref"]), kb.CAPSULE_REF_MAX)
            self.assertIn(cap["lang"], ("zh", "en"))
            self.assertRegex(cap["updated_at"], r"^\d{4}-\d{2}-\d{2}$")
        for scenario_tag in (
            "false_breakout",
            "stop_hunt",
            "leverage_crowding",
            "funding_extreme",
            "overfitting_bias",
            "lookahead_bias",
            "friction_bleed",
            "fill_illusion",
            "risk_sizing",
            "execution_toxicity",
        ):
            self.assertGreater(tag_hits[scenario_tag], 0, f"scenario tag {scenario_tag} has no cards")

    def test_capsules_file_matches_build(self) -> None:
        on_disk = (REPO_ROOT / "kb_capsules.json").read_text(encoding="utf-8")
        expected = kb.serialize_capsules(kb.build_capsules(REPO_ROOT))
        self.assertEqual(on_disk, expected)
        self.assertLessEqual(len(on_disk.encode("utf-8")), 250_000)

    def test_capsules_build_is_deterministic(self) -> None:
        import hashlib

        a = kb.serialize_capsules(kb.build_capsules(REPO_ROOT))
        b = kb.serialize_capsules(kb.build_capsules(REPO_ROOT))
        self.assertEqual(hashlib.sha256(a.encode()).hexdigest(), hashlib.sha256(b.encode()).hexdigest())


if __name__ == "__main__":
    unittest.main()
