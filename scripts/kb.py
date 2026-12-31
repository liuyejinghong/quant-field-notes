#!/usr/bin/env python3
"""quant-field-notes: zero-dependency CLI for building, querying, linting, gating, and auditing the quant KB."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
KB_DIR = REPO_ROOT / "kb"
INDEX_JSON = REPO_ROOT / "index.json"
INDEX_MD = REPO_ROOT / "INDEX.md"
LLMS_TXT = REPO_ROOT / "llms.txt"
CAPSULES_JSON = REPO_ROOT / "kb_capsules.json"
CAPSULE_TAXONOMY_JSON = Path(__file__).with_name("capsule_taxonomy.json")
CAPSULE_BASE_URL = "https://liuyejinghong.github.io/quant-field-notes-web/"
CAPSULE_RULE_MAX = 40
CAPSULE_REF_MAX = 60
CAPSULE_TAGS_MIN = 1
CAPSULE_TAGS_MAX = 3
SYNONYMS_JSON = Path(__file__).with_name("synonyms.json")

DOMAIN_META: dict[str, tuple[str, str]] = {
    "01-foundations": ("数理基础与术语", "Foundations & Glossary"),
    "02-strategies": ("策略家族百科", "Strategy Library"),
    "03-backtesting-validation": ("回测验证与反过拟合", "Backtesting & Validation"),
    "04-execution-microstructure": ("执行微结构与链上机制", "Execution, Microstructure & On-Chain"),
    "05-risk-portfolio": ("风控与仓位组合", "Risk & Portfolio Construction"),
    "06-research-systems": ("量化系统与模型架构", "Research Systems, Models & Data"),
    "07-postmortems-cases": ("外部案例与实证尸检", "Postmortems & Empirical Case Studies"),
    "08-agent-workflows": ("AI 辅助量化工作流与护栏", "Agent Workflows & Safety Guardrails"),
    "09-indicators-factors": ("技术指标与量化因子库", "Indicators & Alpha Factors"),
}

REQUIRED_FIELDS = ("id", "title", "domain", "kind", "tags", "evidence", "updated", "summary")
ALLOWED_KINDS = {
    "strategy",
    "concept",
    "pitfall",
    "case-study",
    "architecture",
    "checklist",
    "glossary",
    "tooling",
    "indicator",
}
ALLOWED_EVIDENCE = {"peer-reviewed", "empirical", "practitioner", "heuristic"}
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FAILURE_H2_KEYWORDS = ("失效", "陷阱", "局限", "边界", "反面", "风险", "误区", "脆弱")

CLAUDE_RESIDUE_PATTERNS = [
    "claude.ai/new",
    "claude.ai/code",
    "Ask Claude",
    "Open in Claude Code",
    "让 Claude 来写",
    "让Claude来写",
    ".claude/commands",
    "quants.md/hooks",
    "quants.md/settings",
    "quants.md/commands",
    "quants.md/brokers",
    "hft.md",
    "仅供学习，不构成投资建议",
    "img.shields.io/badge/Follow-@RitOnchain",
]

SESSION_RESIDUE_PATTERNS = [
    "本会话",
    "本轮未",
    "本轮审计",
    "本轮只核对",
    "未在会话",
    "未在本会话",
    "本次扫描",
    "本次审计",
]

# Public generic path & secret patterns only. Personal/private instance patterns
# live in gitignored `.local-private/privacy_patterns.txt` and are merged at runtime.
PRIVACY_PATTERNS = [
    r"/Users/",
    r"/home/[A-Za-z0-9._-]+/",
    r"C:\\Users\\",
    r"\bghp_[A-Za-z0-9]{20,}\b",
    r"\bgho_[A-Za-z0-9]{20,}\b",
    r"\bsk-[A-Za-z0-9]{20,}\b",
    r"\bAKIA[0-9A-Z]{16}\b",
    r"BEGIN [A-Z ]*PRIVATE KEY",
]


def load_local_privacy_patterns(root: Path = REPO_ROOT) -> list[str]:
    """Extra local-only patterns from gitignored `.local-private/privacy_patterns.txt`."""
    local_file = root / ".local-private" / "privacy_patterns.txt"
    out: list[str] = []
    if local_file.exists():
        for line in local_file.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s and not s.startswith("#"):
                out.append(s)
    return out


def load_privacy_patterns(root: Path = REPO_ROOT) -> list[str]:
    return list(PRIVACY_PATTERNS) + load_local_privacy_patterns(root)


def _gitignored_untracked_files(root: Path = REPO_ROOT) -> set[str]:
    """Files ignored by git (.gitignore, .git/info/exclude, global excludes) — local-only."""
    try:
        res = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--others", "--ignored", "--exclude-standard"],
            capture_output=True,
            text=True,
            check=True,
        )
    except (subprocess.SubprocessError, OSError):
        return set()
    return {line.strip() for line in res.stdout.splitlines() if line.strip()}


def load_synonym_groups(path: Path = SYNONYMS_JSON) -> list[list[str]]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return [list(grp) for grp in data if isinstance(grp, list)]


SYNONYM_GROUPS: list[list[str]] = load_synonym_groups()

_SYN_LOOKUP: dict[str, set[str]] = defaultdict(set)
for _grp in SYNONYM_GROUPS:
    _normed = [w.lower() for w in _grp]
    for _w in _normed:
        _SYN_LOOKUP[_w].update(_normed)

ASCII_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_+-]*")
CJK_RUN_RE = re.compile(r"[\u4e00-\u9fff]+")
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
_GREEK_FINANCIAL_MAP = str.maketrans(
    {
        "α": " alpha ",
        "β": " beta ",
        "γ": " gamma ",
        "δ": " delta ",
        "σ": " sigma ",
        "ρ": " rho ",
        "λ": " lambda ",
        "μ": " mu ",
        "θ": " theta ",
        "ν": " nu ",
        "κ": " kappa ",
        "ω": " omega ",
    }
)


def _is_ascii(text: str) -> bool:
    return all(ord(ch) < 128 for ch in text)


def _strip_quotes(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        return val[1:-1]
    return val


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Parse minimal YAML frontmatter without external dependencies."""
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return {}, text
    lines = text.splitlines()
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {}, text

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n")
    meta: dict[str, Any] = {}
    current_list_key: str | None = None
    current_map_key: str | None = None

    for raw in fm_lines:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indented = raw[:1] in (" ", "\t")
        if indented and current_map_key is not None and ":" in stripped:
            subkey, srest = stripped.split(":", 1)
            subkey = subkey.strip()
            sval = srest.strip()
            if sval.startswith("[") and sval.endswith("]"):
                inner = sval[1:-1].strip()
                meta[current_map_key][subkey] = (
                    [_strip_quotes(x.strip()) for x in inner.split(",") if x.strip()] if inner else []
                )
            else:
                meta[current_map_key][subkey] = _strip_quotes(sval)
            continue
        if indented and current_list_key is not None and ":" in stripped and not stripped.startswith("- "):
            # Nested mapping block (e.g. `capsule:` with indented `key: value` children).
            meta[current_list_key] = {}
            current_map_key = current_list_key
            current_list_key = None
            subkey, srest = stripped.split(":", 1)
            subkey = subkey.strip()
            sval = srest.strip()
            if sval.startswith("[") and sval.endswith("]"):
                inner = sval[1:-1].strip()
                meta[current_map_key][subkey] = (
                    [_strip_quotes(x.strip()) for x in inner.split(",") if x.strip()] if inner else []
                )
            else:
                meta[current_map_key][subkey] = _strip_quotes(sval)
            continue
        if stripped.startswith("- ") and current_list_key is not None:
            meta[current_list_key].append(_strip_quotes(stripped[2:]))
            continue
        current_list_key = None
        current_map_key = None
        if ":" not in raw:
            continue
        key, rest = raw.split(":", 1)
        key = key.strip()
        val = rest.strip()
        if val == "":
            meta[key] = []
            current_list_key = key
        elif val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            if not inner:
                meta[key] = []
            else:
                meta[key] = [_strip_quotes(x) for x in inner.split(",") if x.strip()]
        else:
            meta[key] = _strip_quotes(val)
    return meta, body


def extract_headings(body: str) -> list[str]:
    headings: list[str] = []
    in_code = False
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if s.startswith("## ") or s.startswith("### "):
            headings.append(s.lstrip("#").strip())
    return headings


def tokenize(text: str, *, include_cjk_unigrams: bool = True) -> list[str]:
    """Bilingual tokenizer: English words + Greek math symbols + CJK bigrams (and optional unigrams)."""
    low = text.lower().translate(_GREEK_FINANCIAL_MAP)
    tokens: list[str] = []
    for m in ASCII_TOKEN_RE.findall(low):
        tokens.append(m)
        if len(m) > 4 and m.endswith("s") and not m.endswith("ss"):
            tokens.append(m[:-1])
        if "-" in m:
            tokens.extend(p for p in m.split("-") if p)
    for run in CJK_RUN_RE.findall(low):
        n = len(run)
        if n == 1:
            tokens.append(run)
        else:
            for i in range(n - 1):
                tokens.append(run[i : i + 2])
            if include_cjk_unigrams:
                for ch in run:
                    tokens.append(ch)
    return tokens


def _expand_query_with_cjk_terms(query: str) -> tuple[list[str], set[str], list[str]]:
    """Return primary tokens, expanded synonym tokens, and raw CJK synonym runs."""
    primary = tokenize(query, include_cjk_unigrams=True)
    primary_set = set(primary)
    expanded: set[str] = set()
    expanded_cjk_runs: list[str] = []
    low_q = query.lower()

    matched_ascii: list[str] = []
    matched_cjk: list[str] = []
    for key in _SYN_LOOKUP:
        if _is_ascii(key):
            if key in primary_set or (
                ("-" in key or " " in key or "_" in key or "." in key)
                and re.search(rf"(?<![a-z0-9]){re.escape(key)}(?![a-z0-9])", low_q)
            ):
                matched_ascii.append(key)
        else:
            if (len(key) >= 2 and key in low_q) or key in primary_set:
                matched_cjk.append(key)

    # Longest-match suppression for both CJK and compound ASCII keys:
    # - CJK: '收盘集合竞价' suppresses '集合竞价'
    # - ASCII: 'treasury-basis' suppresses constituent 'basis'
    suppressed_cjk = {
        short for short in matched_cjk if any(short != long_k and short in long_k for long_k in matched_cjk)
    }
    suppressed_ascii = {
        short
        for short in matched_ascii
        if any(
            short != long_k
            and ("-" in long_k or " " in long_k or "_" in long_k)
            and short in re.split(r"[-_.\s]+", long_k)
            for long_k in matched_ascii
        )
    }
    active_keys = [k for k in matched_ascii if k not in suppressed_ascii] + [
        k for k in matched_cjk if k not in suppressed_cjk
    ]
    for key in active_keys:
        for term in _SYN_LOOKUP[key]:
            expanded.update(tokenize(term, include_cjk_unigrams=False))
            if len(term) == 1:
                expanded.add(term)
            expanded_cjk_runs.extend(CJK_RUN_RE.findall(term.lower()))
    expanded -= primary_set
    return primary, expanded, expanded_cjk_runs


def expand_query_tokens(query: str) -> tuple[list[str], set[str]]:
    """Return primary tokens and expanded synonym tokens with ASCII boundary & CJK longest-match safety."""
    primary, expanded, _ = _expand_query_with_cjk_terms(query)
    return primary, expanded


def compute_kb_fingerprint(root: Path = REPO_ROOT) -> str:
    """Deterministic content fingerprint over all kb/**/*.md files."""
    kb_dir = root / "kb"
    h = hashlib.sha256()
    if not kb_dir.exists():
        return h.hexdigest()[:16]
    for path in sorted(kb_dir.rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update(path.read_bytes())
        h.update(b"\0")
    return h.hexdigest()[:16]


def collect_cards(root: Path = REPO_ROOT) -> list[dict[str, Any]]:
    kb_dir = root / "kb"
    cards: list[dict[str, Any]] = []
    for path in sorted(kb_dir.rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text)
        headings = extract_headings(body)
        cards.append(
            {
                "id": str(meta.get("id", "")),
                "title": str(meta.get("title", "")),
                "domain": str(meta.get("domain", "")),
                "subdomain": str(meta.get("subdomain", "")),
                "kind": str(meta.get("kind", "")),
                "markets": list(meta.get("markets", [])) if isinstance(meta.get("markets"), list) else [],
                "tags": list(meta.get("tags", [])) if isinstance(meta.get("tags"), list) else [],
                "evidence": str(meta.get("evidence", "")),
                "sources": list(meta.get("sources", [])) if isinstance(meta.get("sources"), list) else [],
                "updated": str(meta.get("updated", "")),
                "summary": str(meta.get("summary", "")),
                "capsule": meta.get("capsule") if isinstance(meta.get("capsule"), dict) else None,
                "path": rel,
                "lines": len(text.splitlines()),
                "headings": headings,
                "body": body,
            }
        )
    return cards


CAPSULE_KEYWORD_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("pattern:false_breakout", ("false breakout", "false-breakout", "假突破", "突破失败", "false break")),
    ("pattern:limit_up_magnet", ("limit-up", "limit up", "涨停", "磁吸")),
    ("pattern:wick_sweep", ("wick", "插针", "扫损", "stop hunt", "stop-hunt", "长下影", "长上影")),
    ("pattern:liquidation_cascade", ("liquidation", "清算", "强平", "爆仓", "cascade")),
    ("pattern:gap_open", ("跳空", "gap open", "gap-open", "overnight gap", "隔夜跳空")),
    ("pattern:closing_auction_pin", ("closing auction", "收盘竞价", "收盘集合竞价", "opex", "钉扎", "pin risk")),
    ("regime:extreme_funding", ("funding", "资金费")),
    ("regime:vol_crush", ("vol crush", "vol-crush", "波动率压缩", "波动率塌缩", "波动塌缩", "vix crush")),
    ("regime:correlation_crash", ("correlation", "相关性", "同涨同跌")),
    ("regime:event_window", ("event", "财报", "fomc", "cpi", "非农", "earnings", "公告")),
    ("regime:low_liquidity", ("low liquidity", "低流动性", "流动性枯竭", "清淡", "thin liquidity")),
    ("audit:pbo_high", ("pbo", "probability of backtest overfitting", "过拟合")),
    ("audit:dsr_low", ("deflated sharpe", "deflated-sharpe", "dsr")),
    ("audit:multiple_testing", ("multiple testing", "multiple-testing", "多重检验", "p-hacking", "family-wise", "spa test", "data snooping", "数据窥探")),
    ("audit:lookahead_bias", ("lookahead", "look-ahead", "look ahead", "前视", "未来函数")),
    ("audit:survivorship_bias", ("survivorship", "幸存者")),
    ("audit:point_in_time_leak", ("point-in-time", "point in time", "时点", "复权", "as-of", "pit ")),
    ("audit:low_sample", ("low sample", "small sample", "小样本", "样本量", "样本不足")),
    ("backtest:phantom_fill", ("phantom", "幽灵成交")),
    ("backtest:queue_position", ("queue", "队列", "排队")),
    ("backtest:latency_assumption", ("latency", "延迟")),
    ("backtest:fill_assumption", ("fill model", "fill-model", "撮合", "成交假设", "fill assumption", "fill probability", "成交概率")),
    ("backtest:cost_model_missing", ("cost model", "transaction cost", "交易成本", "费率", "手续费", "滑点", "slippage")),
    ("backtest:repaint", ("repaint", "重绘", "repainting")),
    ("diagnose:tight_stop_sweep", ("stop loss", "stop-loss", "止损", "stop sweep")),
    ("diagnose:adverse_selection", ("adverse selection", "adverse-selection", "逆向选择", "markout")),
    ("diagnose:over_trading", ("turnover", "换手", "overtrading", "over-trading", "过度交易")),
    ("diagnose:leverage_illusion", ("leverage", "杠杆", "强平", "爆仓", "liquidation price")),
    ("diagnose:correlation_breakdown", ("correlation breakdown", "相关性失效", "相关性崩溃", "相关性风险")),
    ("risk:kelly_overbet", ("kelly", "凯利")),
    ("risk:vol_target_misspec", ("vol target", "volatility target", "volatility targeting", "波动率目标")),
    ("risk:drawdown_circuit", ("drawdown", "回撤", "circuit breaker", "熔断")),
    ("risk:concentration_skew", ("concentration", "集中度", "skew", "偏度")),
    ("risk:liquidity_capacity", ("capacity", "容量", "market impact", "冲击成本")),
    ("sys:oms_reconcile", ("oms", "reconcil", "对账", "order management")),
    ("sys:clock_sync", ("clock", "时钟", "ptp", "ntp")),
    ("sys:data_gap", ("data gap", "missing data", "数据缺失", "断线", "补数", "data quality")),
    ("sys:backtest_live_gap", ("live trading", "paper trading", "实盘", "回测偏差", "backtest-live", "纸盘")),
]

CAPSULE_DOMAIN_FALLBACK: dict[str, str] = {
    "01-foundations": "audit:multiple_testing",
    "02-strategies": "backtest:cost_model_missing",
    "03-backtesting-validation": "audit:lookahead_bias",
    "04-execution-microstructure": "diagnose:adverse_selection",
    "05-risk-portfolio": "risk:drawdown_circuit",
    "06-research-systems": "sys:backtest_live_gap",
    "07-postmortems-cases": "diagnose:leverage_illusion",
    "08-agent-workflows": "sys:backtest_live_gap",
    "09-indicators-factors": "backtest:repaint",
}


def load_capsule_taxonomy() -> tuple[dict[str, Any], list[str]]:
    data = json.loads(CAPSULE_TAXONOMY_JSON.read_text(encoding="utf-8"))
    tags = list(data.get("tags", []))
    classes = data.get("classes", {})
    flat = [t for cls in classes.values() for t in cls.get("tags", [])]
    if flat != tags:
        raise ValueError("scripts/capsule_taxonomy.json: `tags` must equal flattened `classes[*].tags`")
    if len(set(tags)) != len(tags):
        raise ValueError("scripts/capsule_taxonomy.json: duplicate tags")
    return data, tags


def _capsule_web_path(rel_path: str) -> str:
    p = rel_path
    if p.startswith("kb/"):
        p = p[3:]
    if p.endswith(".md"):
        p = p[:-3]
    return p


def _truncate_chars(text: str, limit: int) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip("，、,;；:： ") + "…"


def _derive_one_line_rule(summary: str) -> str:
    s = " ".join(str(summary).split()).strip()
    if not s:
        return ""
    first = re.split(r"(?<=[。；;！!])", s)[0].strip().rstrip("。；;！!").strip()
    if len(first) <= CAPSULE_RULE_MAX:
        return first
    cut = first[: CAPSULE_RULE_MAX - 1]
    for sep in ("，", ",", "：", ":"):
        idx = cut.rfind(sep)
        if idx >= 16:
            return cut[:idx].rstrip() + "…"
    return cut.rstrip() + "…"


def _derive_evidence_ref(sources: list[str]) -> str:
    if not sources:
        return ""
    src = " ".join(str(sources[0]).split()).strip()
    m_arxiv = re.search(r"arXiv[:\s]*(\d{4}\.\d{4,5})", src)
    m_year = re.search(r"\((\d{4})(?:-\d{2})?", src)
    m_author = re.match(r"^([A-Z][A-Za-z\-']+)", src)
    if m_author and m_year:
        head = src[: m_year.start()]
        multi = bool(re.search(r",|&|\band\b", head))
        ref = f"{m_author.group(1)}{' et al.' if multi else ''} ({m_year.group(1)})"
        if m_arxiv:
            ref += f" arXiv:{m_arxiv.group(1)}"
    elif m_arxiv:
        ref = f"arXiv:{m_arxiv.group(1)}"
    else:
        ref = src
    return _truncate_chars(ref, CAPSULE_REF_MAX)


def _capsule_kw_hit(hay: str, kw: str) -> bool:
    if kw.isascii() and kw.isalpha() and len(kw) <= 4:
        return re.search(rf"(?<![a-z]){re.escape(kw)}(?![a-z])", hay) is not None
    return kw in hay


def _derive_trigger_tags(card: dict[str, Any], valid_tags: list[str]) -> list[str]:
    hay = " ".join(
        [
            str(card.get("id", "")),
            str(card.get("title", "")),
            str(card.get("summary", "")),
            " ".join(card.get("tags", []) or []),
        ]
    ).lower()
    scores: dict[str, int] = {}
    for tag, kws in CAPSULE_KEYWORD_RULES:
        if tag not in valid_tags:
            continue
        hits = sum(1 for kw in kws if _capsule_kw_hit(hay, kw))
        if hits:
            scores[tag] = hits
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], valid_tags.index(kv[0])))
    out = [t for t, _ in ranked[:CAPSULE_TAGS_MAX]]
    if not out:
        out = [CAPSULE_DOMAIN_FALLBACK.get(str(card.get("domain", "")), "audit:low_sample")]
    return out


def _capsule_block_is_populated(raw: Any) -> bool:
    return isinstance(raw, dict) and any(str(v).strip() for v in raw.values())


def build_capsules(root: Path = REPO_ROOT) -> dict[str, Any]:
    """Compile the compact trigger-routing capsule index from card frontmatter."""
    cards = collect_cards(root)
    _, valid_tags = load_capsule_taxonomy()
    capsules: list[dict[str, Any]] = []
    for c in cards:
        raw = c.get("capsule")
        if _capsule_block_is_populated(raw):
            tags = [str(t) for t in (raw.get("trigger_tags") or [])]
            rule = str(raw.get("one_line_rule", "")).strip()
            ref = str(raw.get("evidence_ref", "")).strip()
            status = "curated"
        else:
            tags = _derive_trigger_tags(c, valid_tags)
            rule = _derive_one_line_rule(c.get("summary", ""))
            ref = _derive_evidence_ref(c.get("sources", []))
            status = "auto"
        capsules.append(
            {
                "id": c["id"],
                "path": _capsule_web_path(c["path"]),
                "domain": c["domain"],
                "kind": c["kind"],
                "markets": c.get("markets", []),
                "evidence": c["evidence"],
                "capsule_status": status,
                "trigger_tags": tags,
                "one_line_rule": rule,
                "evidence_ref": ref,
            }
        )
    return {
        "schema_version": 1,
        "generated_by": "scripts/kb.py build",
        "card_count": len(cards),
        "base_url": CAPSULE_BASE_URL,
        "taxonomy": valid_tags,
        "capsules": capsules,
    }


def serialize_capsules(payload: dict[str, Any]) -> str:
    """Deterministic compact JSON: header fields indented, one capsule per line."""
    lines = ["{"]
    for key in ("schema_version", "generated_by", "card_count", "base_url", "taxonomy"):
        if key in payload:
            lines.append(f'  {json.dumps(key)}: {json.dumps(payload[key], ensure_ascii=False)},')
    lines.append('  "capsules": [')
    caps = payload.get("capsules", [])
    for i, cap in enumerate(caps):
        suffix = "," if i < len(caps) - 1 else ""
        lines.append("    " + json.dumps(cap, ensure_ascii=False, separators=(",", ":")) + suffix)
    lines.append("  ]")
    lines.append("}")
    return "\n".join(lines) + "\n"


def validate_capsules(payload: dict[str, Any], cards: list[dict[str, Any]], taxonomy_tags: list[str]) -> list[str]:
    errors: list[str] = []
    valid = set(taxonomy_tags)
    if payload.get("card_count") != len(cards):
        errors.append(f"kb_capsules.json: card_count mismatch ({payload.get('card_count')} != {len(cards)})")
    caps = payload.get("capsules") or []
    if len(caps) != len(cards):
        errors.append(f"kb_capsules.json: capsule count mismatch ({len(caps)} != {len(cards)})")
    by_id = {c["id"]: c for c in cards}
    seen: set[str] = set()
    for cap in caps:
        cid = cap.get("id")
        if not isinstance(cid, str) or not cid:
            errors.append("kb_capsules.json: capsule missing id")
            continue
        if cid in seen:
            errors.append(f"kb_capsules.json: duplicate capsule id '{cid}'")
        seen.add(cid)
        card = by_id.get(cid)
        if card is None:
            errors.append(f"kb_capsules.json: unknown card id '{cid}'")
            continue
        if cap.get("path") != _capsule_web_path(card["path"]):
            errors.append(f"kb_capsules.json: path mismatch for '{cid}'")
        tags = cap.get("trigger_tags") or []
        if not (CAPSULE_TAGS_MIN <= len(tags) <= CAPSULE_TAGS_MAX):
            errors.append(f"kb_capsules.json: '{cid}' trigger_tags count {len(tags)} not in 1-3")
        if len(set(tags)) != len(tags):
            errors.append(f"kb_capsules.json: '{cid}' duplicate trigger_tags")
        for t in tags:
            if t not in valid:
                errors.append(f"kb_capsules.json: '{cid}' tag '{t}' not in closed taxonomy")
        rule = str(cap.get("one_line_rule", ""))
        if not rule:
            errors.append(f"kb_capsules.json: '{cid}' empty one_line_rule")
        elif len(rule) > CAPSULE_RULE_MAX:
            errors.append(f"kb_capsules.json: '{cid}' one_line_rule {len(rule)} chars > {CAPSULE_RULE_MAX}")
        ref = str(cap.get("evidence_ref", ""))
        if not ref:
            errors.append(f"kb_capsules.json: '{cid}' empty evidence_ref")
        elif len(ref) > CAPSULE_REF_MAX:
            errors.append(f"kb_capsules.json: '{cid}' evidence_ref {len(ref)} chars > {CAPSULE_REF_MAX}")
        if cap.get("capsule_status") not in ("auto", "curated"):
            errors.append(f"kb_capsules.json: '{cid}' invalid capsule_status")
        if cap.get("capsule_status") == "curated":
            raw = card.get("capsule") or {}
            if [str(t) for t in (raw.get("trigger_tags") or [])] != list(tags):
                errors.append(f"kb_capsules.json: '{cid}' curated trigger_tags out of sync with frontmatter")
            if str(raw.get("one_line_rule", "")).strip() != rule:
                errors.append(f"kb_capsules.json: '{cid}' curated one_line_rule out of sync with frontmatter")
            if str(raw.get("evidence_ref", "")).strip() != ref:
                errors.append(f"kb_capsules.json: '{cid}' curated evidence_ref out of sync with frontmatter")
    for card in cards:
        raw = card.get("capsule")
        if _capsule_block_is_populated(raw):
            tags = [str(t) for t in (raw.get("trigger_tags") or [])]
            rule = str(raw.get("one_line_rule", "")).strip()
            ref = str(raw.get("evidence_ref", "")).strip()
            if not (CAPSULE_TAGS_MIN <= len(tags) <= CAPSULE_TAGS_MAX):
                errors.append(f"{card['path']}: capsule.trigger_tags must have 1-3 tags")
            for t in tags:
                if t not in valid:
                    errors.append(f"{card['path']}: capsule tag '{t}' not in closed taxonomy")
            if not rule or len(rule) > CAPSULE_RULE_MAX:
                errors.append(f"{card['path']}: capsule.one_line_rule missing or >{CAPSULE_RULE_MAX} chars")
            if not ref or len(ref) > CAPSULE_REF_MAX:
                errors.append(f"{card['path']}: capsule.evidence_ref missing or >{CAPSULE_REF_MAX} chars")
    return errors


def build_artifacts(root: Path = REPO_ROOT) -> tuple[dict[str, Any], str, str]:
    cards = collect_cards(root)
    by_domain: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for c in cards:
        by_domain[c["domain"]].append(c)

    # 1. index.json (metadata-only searchable index + deterministic content fingerprint; body loaded on demand)
    index_records = []
    for c in cards:
        index_records.append(
            {
                "id": c["id"],
                "title": c["title"],
                "domain": c["domain"],
                "subdomain": c["subdomain"],
                "kind": c["kind"],
                "markets": c["markets"],
                "tags": c["tags"],
                "evidence": c["evidence"],
                "sources": c["sources"],
                "updated": c["updated"],
                "summary": c["summary"],
                "path": c["path"],
                "lines": c["lines"],
                "headings": c["headings"],
            }
        )
    index_payload = {
        "schema_version": 2,
        "fingerprint": compute_kb_fingerprint(root),
        "card_count": len(cards),
        "domains": {
            d: {"zh": zh, "en": en, "count": len(by_domain.get(d, []))}
            for d, (zh, en) in DOMAIN_META.items()
        },
        "cards": index_records,
    }

    # 2. INDEX.md (human + agent categorized table)
    idx_lines = [
        "# Quant Field Notes — 知识总目录 (INDEX)",
        "",
        "> 本文件由 `scripts/kb.py build` 从 `kb/**/*.md` 的 YAML Frontmatter 自动生成，请勿手工编辑。",
        f"> 当前收录 **{len(cards)}** 张结构化原子知识卡，覆盖 **{len(DOMAIN_META)}** 大量化核心域。",
        "",
        "## 快速检索（推荐 Agent 与命令行使用）",
        "",
        "```bash",
        'python3 scripts/kb.py query "止损 跳空 滑点" --top 5',
        "python3 scripts/kb.py map",
        "```",
        "",
        "## 领域总览",
        "",
        "| 领域目录 | 中文名 | English | 卡片数 |",
        "| :--- | :--- | :--- | ---: |",
    ]
    for dom, (zh, en) in DOMAIN_META.items():
        cnt = len(by_domain.get(dom, []))
        idx_lines.append(f"| `{dom}` | [{zh}](#{dom}) | {en} | {cnt} |")

    market_counts: Counter[str] = Counter()
    kind_counts: Counter[str] = Counter()
    for c in cards:
        market_counts.update(c.get("markets", []))
        if c.get("kind"):
            kind_counts[c["kind"]] += 1
    idx_lines.extend(
        [
            "",
            "## 多维快速入口（按流派 / 市场 / 类型）",
            "",
            "- **按量化流派端到端精读**：[量化流派与实战路线图（STYLES.md）](STYLES.md)（全栈系统工程 · 多因子/EMN · 指标排雷 · 统套/事件 · CTA/宏观 · 做市/执行 · 期权/波动率 · 加密/预测市场 · 固收/利率 9 条路线）",
            "- **按市场过滤**（`python3 scripts/kb.py query \"<关键词>\" --market <market>`）："
            + " · ".join(f"`{m}` ({cnt})" for m, cnt in market_counts.most_common(12)),
            "- **按类型过滤**（`python3 scripts/kb.py query \"<关键词>\" --kind <kind>`）："
            + " · ".join(f"`{k}` ({cnt})" for k, cnt in kind_counts.most_common()),
        ]
    )

    for dom, (zh, en) in DOMAIN_META.items():
        dom_cards = sorted(by_domain.get(dom, []), key=lambda x: (x["subdomain"], x["id"]))
        idx_lines.extend(["", f'<a id="{dom}"></a>', f"## {dom} · {zh} ({en})", ""])
        if not dom_cards:
            idx_lines.append("_暂无卡片。_")
            continue
        idx_lines.extend(
            [
                "| 卡片 | 子类 | 类型 | 证据等级 | 一句话核心判断 |",
                "| :--- | :--- | :--- | :--- | :--- |",
            ]
        )
        for c in dom_cards:
            sub = c["subdomain"] or "—"
            summ = c["summary"].replace("|", "\\|")
            idx_lines.append(
                f"| [{c['title']}]({c['path']}) | `{sub}` | `{c['kind']}` | `{c['evidence']}` | {summ} |"
            )

    index_md = "\n".join(idx_lines) + "\n"

    # 3. llms.txt (compact progressive-disclosure router for AI agents)
    llms_lines = [
        "# quant-field-notes",
        "",
        "> Structured, on-demand quantitative trading knowledge base for humans and AI agents.",
        '> Use progressive disclosure: run `python3 scripts/kb.py query "<keywords>" --top 5` first, then read only the top 1-3 matched cards. Never bulk-load `kb/`.',
        "",
        "## Entry Points",
        f"- [kb_capsules.json](kb_capsules.json): **Agent first stop** — {len(cards)} trigger-routing capsules (compact JSON, ≤120 tokens each: id/path/domain/kind/markets/evidence/capsule_status/trigger_tags/one_line_rule/evidence_ref). Capsules are for trigger routing only: match on `trigger_tags`, then read the full card at `base_url + path` before acting.",
        "- [README.md](README.md): Repository overview, license attribution, and installation.",
        "- [SCHEMA.md](SCHEMA.md): Card frontmatter schema, evidence levels, and ingestion workflow.",
        "- [INDEX.md](INDEX.md): Full human-readable categorized catalog.",
        "- [STYLES.md](STYLES.md): Quant style & engineering playbooks (9 curated cross-domain learning and execution tracks).",
        "- [skills/ask-ethan/SKILL.md](skills/ask-ethan/SKILL.md): Primary cross-agent skill (Ask Ethan) for on-demand retrieval, single-card ingestion, and suite routing.",
        "- [skills/ethan-scan/SKILL.md](skills/ethan-scan/SKILL.md): Portable 3-stage domain sweep, GitHub source-code audit, and batch curation skill.",
        "- [skills/ethan-audit/SKILL.md](skills/ethan-audit/SKILL.md): 6-layer pure-stdlib backtest overfitting audit (DSR/PBO/SPA, parameter plateau, friction & cross-domain transfer).",
        "- [skills/ethan-diagnose/SKILL.md](skills/ethan-diagnose/SKILL.md): Pure-stdlib backtest & live-trading loss forensics (IS reconciliation, MAE/MFE, wick-sweep, Purged K-Fold).",
        "- [sources/README.md](sources/README.md): External source registry and licenses.",
        "",
        "## Knowledge Domains",
    ]
    for dom, (zh, en) in DOMAIN_META.items():
        dom_cards = sorted(by_domain.get(dom, []), key=lambda x: (x["subdomain"], x["id"]))
        llms_lines.append(f"### {dom} — {zh} ({en}) [{len(dom_cards)}]")
        for c in dom_cards:
            llms_lines.append(f"- [{c['title']}]({c['path']}): {c['summary']}")
        llms_lines.append("")

    llms_txt = "\n".join(llms_lines).rstrip() + "\n"
    return index_payload, index_md, llms_txt


def _load_fresh_index(root: Path = REPO_ROOT) -> dict[str, Any]:
    idx_path = root / "index.json"
    if idx_path.exists():
        data = json.loads(idx_path.read_text(encoding="utf-8"))
        if data.get("fingerprint") == compute_kb_fingerprint(root):
            return data
        print("WARN: index.json is out of date; rebuilding in-memory (run `python3 scripts/kb.py build`).", file=sys.stderr)
    data, _, _ = build_artifacts(root)
    return data


def _hydrate_bodies(cards: list[dict[str, Any]], root: Path = REPO_ROOT) -> list[dict[str, Any]]:
    """Populate missing 'body' fields from disk (stripping frontmatter) without mutating inputs."""
    hydrated: list[dict[str, Any]] = []
    for c in cards:
        if "body" in c:
            hydrated.append(c)
            continue
        rel = c.get("path", "")
        card_path = root / rel
        if rel and card_path.exists():
            _, body = parse_frontmatter(card_path.read_text(encoding="utf-8"))
        else:
            body = c.get("body_excerpt", "")
        hydrated.append({**c, "body": body})
    return hydrated


def cmd_build(root: Path = REPO_ROOT) -> int:
    payload, index_md, llms_txt = build_artifacts(root)
    (root / "index.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (root / "INDEX.md").write_text(index_md, encoding="utf-8")
    (root / "llms.txt").write_text(llms_txt, encoding="utf-8")
    capsules = build_capsules(root)
    (root / "kb_capsules.json").write_text(serialize_capsules(capsules), encoding="utf-8")
    print(f"Built index.json, INDEX.md, llms.txt, kb_capsules.json ({payload['card_count']} cards).")
    return 0


def cmd_map(as_json: bool, root: Path = REPO_ROOT) -> int:
    data = _load_fresh_index(root)
    tag_counts: Counter[str] = Counter()
    for c in data["cards"]:
        tag_counts.update(c.get("tags", []))

    if as_json:
        out = {
            "card_count": data["card_count"],
            "domains": data["domains"],
            "top_tags": [t for t, _ in tag_counts.most_common(25)],
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    print(f"# quant-field-notes ({data['card_count']} cards)\n")
    for dom, info in data["domains"].items():
        print(f"- `{dom}` ({info['count']}): {info['zh']} / {info['en']}")
    top_tags = ", ".join(t for t, _ in tag_counts.most_common(20))
    print(f"\nTop tags: {top_tags}")
    print('\nQuery tip: `quant-kb query "<keywords>" --top 5`')
    return 0


def score_cards(
    cards: list[dict[str, Any]],
    query: str,
    *,
    domain: str | None = None,
    kind: str | None = None,
    tag: str | None = None,
    market: str | None = None,
) -> list[tuple[float, dict[str, Any]]]:
    filtered = []
    for c in cards:
        if domain and c.get("domain") != domain and not c.get("domain", "").startswith(domain):
            continue
        if kind and c.get("kind") != kind:
            continue
        if tag and tag.lower() not in [t.lower() for t in c.get("tags", [])]:
            continue
        if market and market.lower() not in [m.lower() for m in c.get("markets", [])]:
            continue
        filtered.append(c)

    if not filtered:
        return []

    if not query.strip():
        return [(1.0, c) for c in filtered]

    primary_tokens, expanded_tokens, expanded_cjk_runs = _expand_query_with_cjk_terms(query)
    if not primary_tokens and not expanded_tokens:
        return []

    doc_tfs: list[Counter[str]] = []
    doc_lens: list[float] = []
    df: Counter[str] = Counter()

    for c in filtered:
        tf: Counter[str] = Counter()
        fields = [
            (f"{c.get('id', '')} {c.get('title', '')}", 5.0),
            (
                " ".join(c.get("tags", []) + c.get("markets", []) + [c.get("subdomain", "")]),
                4.0,
            ),
            (c.get("summary", ""), 3.0),
            (" ".join(c.get("headings", [])), 2.0),
            (" ".join(c.get("sources", [])), 1.5),
            (c.get("body", c.get("body_excerpt", "")), 1.0),
        ]
        seen_in_doc: set[str] = set()
        for text, weight in fields:
            for tok in tokenize(text, include_cjk_unigrams=True):
                tok_w = weight * (0.25 if len(tok) == 1 and "\u4e00" <= tok <= "\u9fff" else 1.0)
                tf[tok] += tok_w
                seen_in_doc.add(tok)
        for tok in seen_in_doc:
            df[tok] += 1
        doc_tfs.append(tf)
        doc_lens.append(sum(tf.values()) or 1.0)

    n_docs = len(filtered)
    avgdl = sum(doc_lens) / n_docs
    k1 = 1.5
    b = 0.75

    def _bm25(tf_map: Counter[str], dl: float, tok: str) -> float:
        f = tf_map.get(tok, 0.0)
        if f <= 0.0:
            return 0.0
        n_q = df.get(tok, 0)
        idf = math.log(1.0 + (n_docs - n_q + 0.5) / (n_q + 0.5))
        return idf * (f * (k1 + 1.0)) / (f + k1 * (1.0 - b + b * dl / avgdl))

    q_low = query.lower().strip()
    q_norm = re.sub(r"[-_]+", " ", q_low)
    q_greek = q_low.translate(_GREEK_FINANCIAL_MAP)

    # Identify split sub-tokens produced solely by breaking a hyphenated compound
    # (e.g. 'fama' and 'macbeth' from 'fama-macbeth') so a partial homonym hit like
    # Ehlers 'MAMA/FAMA' does not outrank semantically relevant cards.
    standalone_ascii: set[str] = set()
    hyphen_subtokens: set[str] = set()
    for m in ASCII_TOKEN_RE.findall(q_greek):
        if "-" in m:
            hyphen_subtokens.update(p for p in m.split("-") if p)
        else:
            standalone_ascii.add(m)
            if len(m) > 4 and m.endswith("s") and not m.endswith("ss"):
                standalone_ascii.add(m[:-1])
    split_only_tokens = hyphen_subtokens - standalone_ascii

    # Identify CJK cross-word seam bigrams via corpus DF ratios (unsupervised):
    # in '因子分层回测', '子分' (df=15) sits between '因子' (214) and '分层' (110),
    # and '层回' (df=13) sits between '分层' (110) and '回测' (286).
    # Apply the same down-weighting to expanded CJK synonym terms (e.g. '被动成交' -> '动成')
    # so cross-word fragments cannot falsely boost opposite phrases like '主动成交'.
    def _find_cjk_seam_bigrams(runs: list[str]) -> set[str]:
        seam: set[str] = set()
        non_seam: set[str] = set()
        for run in runs:
            if len(run) < 4:
                continue
            bgs = [run[i : i + 2] for i in range(len(run) - 1)]
            for i, bg in enumerate(bgs):
                if 0 < i < len(bgs) - 1:
                    d_cur = df.get(bg, 0)
                    d_left = df.get(bgs[i - 1], 0)
                    d_right = df.get(bgs[i + 1], 0)
                    if d_cur > 0 and d_cur * 3 < min(d_left, d_right):
                        seam.add(bg)
                        continue
                non_seam.add(bg)
        return seam - non_seam

    cjk_seam_bigrams = _find_cjk_seam_bigrams(CJK_RUN_RE.findall(q_greek))
    syn_seam_bigrams = _find_cjk_seam_bigrams(expanded_cjk_runs)

    scored: list[tuple[float, dict[str, Any]]] = []
    for c, tf_map, dl in zip(filtered, doc_tfs, doc_lens):
        s = 0.0
        for tok in set(primary_tokens):
            if len(tok) == 1 and "\u4e00" <= tok <= "\u9fff":
                w = 0.3
            elif tok in cjk_seam_bigrams:
                w = 0.15
            elif tok in split_only_tokens:
                w = 0.35
            else:
                w = 1.0
            s += w * _bm25(tf_map, dl, tok)
        for tok in expanded_tokens:
            ew = 0.45 * (0.15 if tok in syn_seam_bigrams else 1.0)
            s += ew * _bm25(tf_map, dl, tok)
        title_low = c.get("title", "").lower()
        id_low = c.get("id", "").lower()
        title_norm = re.sub(r"[-_]+", " ", title_low)
        id_norm = re.sub(r"[-_]+", " ", id_low)
        if q_low and (
            q_low in title_low
            or q_low in id_low
            or (q_norm and (q_norm in title_norm or q_norm in id_norm))
        ):
            s += 5.0
        elif q_low:
            summ_low = c.get("summary", "").lower()
            summ_norm = re.sub(r"[-_]+", " ", summ_low)
            if q_low in summ_low or (q_norm and q_norm in summ_norm):
                s += 2.0
        if s > 0.0:
            scored.append((round(s, 3), c))

    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    return scored


def cmd_query(args: argparse.Namespace, root: Path = REPO_ROOT) -> int:
    if args.top <= 0:
        print(f"ERROR: --top must be a positive integer (got {args.top})", file=sys.stderr)
        return 2
    max_chars = getattr(args, "max_chars", None)
    if max_chars is not None and max_chars <= 0:
        print(f"ERROR: --max-chars must be a positive integer (got {max_chars})", file=sys.stderr)
        return 2
    compact = bool(getattr(args, "compact", False))

    data = _load_fresh_index(root)
    cards = _hydrate_bodies(data["cards"], root)
    hits = score_cards(
        cards,
        args.query,
        domain=args.domain,
        kind=args.kind,
        tag=args.tag,
        market=args.market,
    )[: args.top]

    if args.json:
        payload = [
            {
                "score": score,
                "id": c["id"],
                "path": c["path"],
                "title": c["title"],
                "domain": c["domain"],
                "kind": c["kind"],
                "evidence": c["evidence"],
                "summary": c["summary"],
                "headings": c["headings"][:8],
            }
            for score, c in hits
        ]
        out_json = json.dumps(payload, ensure_ascii=False, indent=2)
        if max_chars is not None and len(out_json) > max_chars:
            # Trim result list cleanly until valid JSON fits budget (always keeping valid JSON)
            while len(payload) > 1 and len(out_json) > max_chars:
                payload.pop()
                out_json = json.dumps(payload, ensure_ascii=False, indent=2)
        print(out_json)
        return 0

    if not hits:
        print("No matching cards found. Try `quant-kb map` or broader keywords.")
        return 0

    lines_out: list[str] = [f"Top {len(hits)} matches for `{args.query}`:"]
    if not compact:
        lines_out.append("")
    used_chars = sum(len(x) + 1 for x in lines_out)
    for rank, (score, c) in enumerate(hits, 1):
        if compact:
            block = [f"{rank}. `{c['id']}` ({score}, `{c['evidence']}`) — {c['title']} [`{c['path']}`]"]
        else:
            heads = " · ".join(c["headings"][:5])
            block = [
                f"{rank}. **{c['title']}** (`{c['id']}`, score={score}, `{c['evidence']}`)",
                f"   - Path: `{c['path']}` ({c['lines']} lines)",
                f"   - Summary: {c['summary']}",
            ]
            if heads:
                block.append(f"   - Sections: {heads}")
        block_len = sum(len(x) + 1 for x in block)
        if max_chars is not None and rank > 1 and used_chars + block_len > max_chars:
            lines_out.append(f"... (truncated by --max-chars {max_chars})")
            break
        lines_out.extend(block)
        used_chars += block_len
    print("\n".join(lines_out))
    return 0


def cmd_show(target: str, section: str | None, root: Path = REPO_ROOT) -> int:
    data = _load_fresh_index(root)
    matched = None
    for c in data["cards"]:
        if c["id"] == target or c["path"] == target or c["path"].endswith(target):
            matched = c
            break
    if matched is None:
        print(f"Card not found: {target}", file=sys.stderr)
        return 1

    full_text = (root / matched["path"]).read_text(encoding="utf-8")
    if not section:
        print(full_text)
        return 0

    lines = full_text.splitlines()
    out: list[str] = []
    capturing_level: int | None = None
    in_code = False
    sec_low = section.lower()
    for line in lines:
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
        if not in_code and (line.startswith("## ") or line.startswith("### ")):
            lvl = 2 if line.startswith("## ") else 3
            if capturing_level is not None:
                if lvl <= capturing_level:
                    break
            elif sec_low in line.lower():
                capturing_level = lvl
                out.append(line)
                continue
        if capturing_level is not None:
            out.append(line)
    if not out:
        print(f"Section '{section}' not found in {matched['path']}", file=sys.stderr)
        return 1
    print("\n".join(out))
    return 0


def _normalize_rel(root: Path, raw_path: str) -> str:
    p = Path(raw_path)
    if p.is_absolute():
        try:
            return p.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            return p.as_posix()
    return p.as_posix().lstrip("./")


def get_changed_kb_files(root: Path = REPO_ROOT, base_ref: str | None = None) -> set[str]:
    """Return relative POSIX paths of modified/untracked kb/**/*.md files (plus git diff vs base_ref if set)."""
    changed: set[str] = set()
    try:
        res = subprocess.run(
            ["git", "-C", str(root), "-c", "core.quotepath=false", "status", "--porcelain", "-uall", "--", "kb"],
            capture_output=True,
            text=True,
            check=True,
        )
        for line in res.stdout.splitlines():
            if len(line) < 4:
                continue
            status = line[:2]
            if "D" in status:
                continue
            rel = line[3:].strip()
            if " -> " in rel:
                rel = rel.split(" -> ", 1)[1].strip()
            rel = rel.strip('"')
            if rel.startswith("kb/") and rel.endswith(".md") and (root / rel).exists():
                changed.add(rel)
    except (subprocess.SubprocessError, OSError):
        pass

    eff_base = base_ref or (
        f"origin/{os.environ['GITHUB_BASE_REF']}"
        if os.environ.get("GITHUB_BASE_REF")
        else None
    )
    if eff_base:
        try:
            diff_res = subprocess.run(
                [
                    "git",
                    "-C",
                    str(root),
                    "-c",
                    "core.quotepath=false",
                    "diff",
                    "--name-only",
                    "--diff-filter=ACMR",
                    f"{eff_base}...HEAD",
                    "--",
                    "kb",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            for rel in diff_res.stdout.splitlines():
                rel = rel.strip().strip('"')
                if rel.startswith("kb/") and rel.endswith(".md") and (root / rel).exists():
                    changed.add(rel)
        except (subprocess.SubprocessError, OSError):
            pass
    return changed


def _extract_h2_sections(body: str) -> list[tuple[str, list[str]]]:
    sections: list[tuple[str, list[str]]] = []
    cur_title: str | None = None
    cur_lines: list[str] = []
    in_code = False
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
        if not in_code and s.startswith("## "):
            if cur_title is not None:
                sections.append((cur_title, cur_lines))
            cur_title = s[3:].strip()
            cur_lines = []
        elif cur_title is not None:
            cur_lines.append(line)
    if cur_title is not None:
        sections.append((cur_title, cur_lines))
    return sections


_SUMMARY_NUM_RE = re.compile(r"\d+(?:\.\d+)?")
_CODE_LINE_REF_RE = re.compile(
    r"([A-Za-z0-9_./\-]+\.(?:py|ts|tsx|rs|js|md|json|ya?ml|toml|cfg|sh)):(\d+)(?:-(\d+))?"
)


def _check_summary_numeric_consistency(rel: str, meta: dict[str, Any], body: str, errors: list[str]) -> None:
    """Every number in `summary` must appear in body/sources/title (blocks magnitude drift)."""
    summary = str(meta.get("summary", "")).strip()
    if not summary:
        return
    sources = meta.get("sources") or []
    hay_parts = [body, str(meta.get("title", "")), str(meta.get("id", ""))]
    if isinstance(sources, list):
        hay_parts.extend(str(s) for s in sources)
    hay = " ".join(hay_parts).replace(",", "")
    for tok in _SUMMARY_NUM_RE.findall(summary):
        if tok not in hay:
            errors.append(
                f"{rel}: summary number '{tok}' not found in body/sources (magnitude drift guard)"
            )


def _check_code_line_refs(rel: str, body: str, root: Path, errors: list[str]) -> None:
    """Validate `path:Lstart[-Lend]` refs: ordering, plus bounds when the path exists in-repo."""
    for m in _CODE_LINE_REF_RE.finditer(body):
        ref_path, start_s, end_s = m.group(1), m.group(2), m.group(3)
        start = int(start_s)
        if start < 1 or (end_s is not None and int(end_s) < start):
            errors.append(f"{rel}: invalid code line reference '{m.group(0)}'")
            continue
        if end_s is None:
            continue
        end = int(end_s)
        for base in (root, root / "kb", root / "skills", root / "scripts"):
            cand = base / ref_path
            if cand.is_file():
                try:
                    n_lines = sum(1 for _ in cand.open(encoding="utf-8", errors="ignore"))
                except OSError:
                    n_lines = None
                if n_lines is not None and end > n_lines:
                    errors.append(
                        f"{rel}: code line reference '{m.group(0)}' exceeds file length ({n_lines} lines)"
                    )
                break


def _check_changed_card_strict(rel: str, meta: dict[str, Any], body: str, errors: list[str]) -> None:
    """Stricter schema & structural checks applied to new/edited cards without blocking legacy debt."""
    cid = str(meta.get("id", ""))
    if cid and not KEBAB_RE.match(cid):
        errors.append(f"{rel}: id '{cid}' must be lowercase kebab-case")

    upd = str(meta.get("updated", ""))
    if upd and not DATE_RE.match(upd):
        errors.append(f"{rel}: updated '{upd}' must be YYYY-MM-DD")

    sources = meta.get("sources")
    if not isinstance(sources, list) or not [s for s in sources if isinstance(s, str) and s.strip()]:
        errors.append(f"{rel}: missing or empty frontmatter 'sources' list")

    tags = meta.get("tags")
    if not isinstance(tags, list) or not (3 <= len(tags) <= 12):
        errors.append(f"{rel}: tags should contain 3-12 entries (got {len(tags) if isinstance(tags, list) else 0})")
    else:
        bad_tags = [t for t in tags if not isinstance(t, str) or not KEBAB_RE.match(t)]
        if bad_tags:
            errors.append(f"{rel}: tags must be lowercase kebab-case: {bad_tags}")

    summary_txt = str(meta.get("summary", "")).strip()
    if len(summary_txt) > 150:
        errors.append(f"{rel}: summary too long ({len(summary_txt)} chars > 150)")

    if meta.get("kind") == "glossary":
        return

    non_empty_top = [l.strip() for l in body.splitlines() if l.strip()][:15]
    if not any("核心判断" in l for l in non_empty_top):
        errors.append(f"{rel}: missing '核心判断' callout near top of card")

    h2_sections = _extract_h2_sections(body)
    h2_titles = [t for t, _ in h2_sections]
    if meta.get("kind") != "case-study" and not any(
        any(kw in t for kw in FAILURE_H2_KEYWORDS) for t in h2_titles
    ):
        errors.append(f"{rel}: missing failure-mode/boundary H2 section (e.g. '失效方式与反面证据')")

    rel_sec = [lines for t, lines in h2_sections if "关联卡片" in t]
    if not rel_sec:
        errors.append(f"{rel}: missing '## 关联卡片' section")
    else:
        rel_text = "\n".join(rel_sec[0])
        md_links = [
            tgt for tgt in MD_LINK_RE.findall(rel_text) if not tgt.startswith(("http://", "https://", "#"))
        ]
        if not md_links:
            errors.append(f"{rel}: '## 关联卡片' must contain at least one relative .md link")


def run_lint(
    root: Path = REPO_ROOT,
    *,
    strict: bool = False,
    changed_files: set[str] | None = None,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    kb_dir = root / "kb"
    seen_ids: dict[str, str] = {}

    if not kb_dir.exists():
        errors.append("Missing kb/ directory.")
        return errors, warnings

    card_count = 0
    # 1. Validate every card under kb/
    for path in sorted(kb_dir.rglob("*.md")):
        card_count += 1
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text)
        if not meta:
            errors.append(f"{rel}: missing YAML frontmatter")
            continue

        for req in REQUIRED_FIELDS:
            val = meta.get(req)
            if val is None or val == "" or val == []:
                errors.append(f"{rel}: missing required frontmatter field '{req}'")

        cid = str(meta.get("id", ""))
        if cid:
            if cid in seen_ids:
                errors.append(f"{rel}: duplicate id '{cid}' (also in {seen_ids[cid]})")
            seen_ids[cid] = rel

        expected_domain = path.relative_to(kb_dir).parts[0]
        if meta.get("domain") and meta.get("domain") != expected_domain:
            errors.append(f"{rel}: domain '{meta.get('domain')}' != folder '{expected_domain}'")

        if meta.get("kind") and meta.get("kind") not in ALLOWED_KINDS:
            errors.append(f"{rel}: invalid kind '{meta.get('kind')}'")

        if meta.get("evidence") and meta.get("evidence") not in ALLOWED_EVIDENCE:
            errors.append(f"{rel}: invalid evidence '{meta.get('evidence')}'")

        for bad in CLAUDE_RESIDUE_PATTERNS:
            if bad in text:
                errors.append(f"{rel}: Claude-Code/promo residue detected: '{bad}'")
        for bad in SESSION_RESIDUE_PATTERNS:
            if bad in text:
                errors.append(f"{rel}: conversational session residue detected: '{bad}'")

        if changed_files is not None and rel in changed_files:
            _check_changed_card_strict(rel, meta, body, errors)
            _check_summary_numeric_consistency(rel, meta, body, errors)
        _check_code_line_refs(rel, body, root, errors)

        # Quality density & table integrity guards
        summary_txt = str(meta.get("summary", "")).strip()
        if summary_txt and len(summary_txt) < 20:
            errors.append(f"{rel}: summary too short ({len(summary_txt)} chars < 20)")
        body_chars = sum(len(l.strip()) for l in body.splitlines() if l.strip())
        if meta.get("kind") != "glossary" and body_chars < 750:
            errors.append(f"{rel}: thin card body ({body_chars} chars < 750)")
        body_lines_raw = body.splitlines()
        in_tbl_code = False
        for li in range(len(body_lines_raw) - 2):
            if body_lines_raw[li].strip().startswith("```"):
                in_tbl_code = not in_tbl_code
                continue
            if in_tbl_code:
                continue
            l0 = body_lines_raw[li].strip()
            l1 = body_lines_raw[li + 1].strip()
            if l0.startswith("|") and l0.endswith("|") and re.match(r"^\|[\s:\-|]+\|$", l1):
                hdr_cols = len(re.sub(r"\\\|", "", l0).split("|")) - 2
                lj = li + 2
                while lj < len(body_lines_raw):
                    row_s = body_lines_raw[lj].strip()
                    if not (row_s.startswith("|") and row_s.endswith("|")):
                        break
                    row_cols = len(re.sub(r"\\\|", "", row_s).split("|")) - 2
                    if row_cols != hdr_cols:
                        errors.append(
                            f"{rel}: broken markdown table column count ({row_cols} != {hdr_cols})"
                        )
                        break
                    lj += 1

        # CommonMark CJK emphasis flanking & unescaped currency-$ KaTeX collision guards
        in_md_code = False
        in_md_math = False
        for li, raw_line in enumerate(body_lines_raw, 1):
            st = raw_line.strip()
            if st.startswith("```"):
                in_md_code = not in_md_code
                continue
            if in_md_code:
                continue
            if "$$" in st:
                was_in_math = in_md_math
                if st.count("$$") % 2 == 1:
                    in_md_math = not in_md_math
                if was_in_math or in_md_math or st.startswith("$$"):
                    continue
            if in_md_math:
                continue
            for m in re.finditer(r"\*\*((?:[^*\n]|\*(?!\*))+?)\*\*", raw_line):
                if raw_line[: m.start()].count("`") % 2 == 1:
                    continue
                inner = m.group(1)
                if not inner or inner[0].isspace() or inner[-1].isspace():
                    continue
                before = raw_line[m.start() - 1] if m.start() > 0 else " "
                after = raw_line[m.end()] if m.end() < len(raw_line) else " "
                b_cat = unicodedata.category(before)
                a_cat = unicodedata.category(after)
                s_cat = unicodedata.category(inner[0])
                e_cat = unicodedata.category(inner[-1])
                if e_cat.startswith(("P", "S")) and (not after.isspace() and not a_cat.startswith(("P", "S"))):
                    errors.append(
                        f"{rel}: CommonMark right-flanking bold bug on body line {li}: **{inner}**{after}"
                    )
                if s_cat.startswith(("P", "S")) and (not before.isspace() and not b_cat.startswith(("P", "S"))):
                    errors.append(
                        f"{rel}: CommonMark left-flanking bold bug on body line {li}: {before}**{inner}**"
                    )

        body_no_blocks = re.sub(r"```.*?```", "", body, flags=re.S)
        body_no_blocks = re.sub(r"\$\$.*?\$\$", "", body_no_blocks, flags=re.S)
        for m_code in re.finditer(r"`([^`\n]+)`", body_no_blocks):
            if r"\$" in m_code.group(1):
                errors.append(
                    f"{rel}: escaped '\\$' inside inline code span renders literally (use bare '$' inside backticks): {m_code.group(1)[:50]!r}"
                )
        for para in re.split(r"\n\s*\n", body_no_blocks):
            clean_p = re.sub(r"`[^`]*`", "CODE", para)
            dollars = [m.start() for m in re.finditer(r"(?<!\\)\$", clean_p)]
            for idx in range(0, len(dollars) - 1, 2):
                inner_d = clean_p[dollars[idx] + 1 : dollars[idx + 1]]
                if r"\$" in inner_d:
                    errors.append(
                        f"{rel}: escaped '\\$' inside inline KaTeX math breaks remark-math (use code span or prose '\\$' instead): {inner_d[:50]!r}"
                    )
                if (re.search(r"[\u4e00-\u9fff]", inner_d) and "\\text{" not in inner_d) or "\n" in inner_d:
                    errors.append(
                        f"{rel}: unescaped currency '$' collides with KaTeX math: {inner_d[:50]!r}"
                    )
                    break

        line_count = len(text.splitlines())
        if line_count > 380 and meta.get("kind") != "glossary":
            warnings.append(f"{rel}: {line_count} lines (>380 line guideline)")

    # 2. Validate relative markdown links across all tracked/repo .md files
    ignored_dirs = {".git", "__pycache__", ".local-private", ".venv", ".pytest_cache"}
    ignored_scratch = {".kb-scan-proposal.md", ".ethan-scan-proposal.md", ".kb-scan-s2-report.md"}
    for md_path in sorted(root.rglob("*.md")):
        if any(part in ignored_dirs for part in md_path.parts):
            continue
        rel = md_path.relative_to(root).as_posix()
        if rel in ignored_scratch:
            continue
        text = md_path.read_text(encoding="utf-8")
        in_code = False
        for line in text.splitlines():
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            line_no_code = re.sub(r"`[^`]*`", "", line)
            for raw_target in MD_LINK_RE.findall(line_no_code):
                target = raw_target.strip().split()[0]
                if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                clean_target = target.split("#", 1)[0]
                if not clean_target:
                    continue
                resolved = (md_path.parent / clean_target).resolve()
                if not resolved.exists():
                    errors.append(f"{rel}: broken relative link -> '{raw_target}'")

    # 3. Privacy and secret leak guard across repo files (public generic + local private file)
    # Local-only patterns are tagged `[local-private]` and never counted in the --strict exit code;
    # CI has no `.local-private/` file, so the public PRIVACY_PATTERNS remain the hard gate there.
    compiled_priv = [re.compile(p) for p in PRIVACY_PATTERNS]
    compiled_local = [re.compile(p) for p in load_local_privacy_patterns(root)]
    skip_files = {"scripts/kb.py", "tests/test_kb.py", "index.json"} | ignored_scratch
    gitignored = _gitignored_untracked_files(root)
    for fpath in sorted(root.rglob("*")):
        if not fpath.is_file() or any(part in ignored_dirs for part in fpath.parts):
            continue
        rel = fpath.relative_to(root).as_posix()
        if rel in skip_files or rel in gitignored:
            continue
        try:
            content = fpath.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pat in compiled_priv:
            m = pat.search(content)
            if m:
                errors.append(f"{rel}: privacy/secret guard matched '{m.group(0)}'")
        for pat in compiled_local:
            m = pat.search(content)
            if m:
                print(f"NOTE: {rel}: [local-private] privacy guard matched '{m.group(0)}' (not counted in --strict)")

    # 4. Strict freshness check for generated files & README card count consistency
    if strict:
        expected_payload, expected_index_md, expected_llms_txt = build_artifacts(root)
        expected_json = json.dumps(expected_payload, ensure_ascii=False, indent=2) + "\n"
        for fname, expected in (
            ("index.json", expected_json),
            ("INDEX.md", expected_index_md),
            ("llms.txt", expected_llms_txt),
        ):
            fp = root / fname
            if not fp.exists() or fp.read_text(encoding="utf-8") != expected:
                errors.append(f"{fname}: out of date (run `python3 scripts/kb.py build`)")

        try:
            expected_capsules = build_capsules(root)
            _, taxonomy_tags = load_capsule_taxonomy()
        except Exception as exc:  # noqa: BLE001
            errors.append(f"kb_capsules.json: build failed ({exc})")
        else:
            expected_capsules_txt = serialize_capsules(expected_capsules)
            cap_fp = root / "kb_capsules.json"
            if not cap_fp.exists() or cap_fp.read_text(encoding="utf-8") != expected_capsules_txt:
                errors.append("kb_capsules.json: out of date (run `python3 scripts/kb.py build`)")
            errors.extend(validate_capsules(expected_capsules, collect_cards(root), taxonomy_tags))

        readme_fp = root / "README.md"
        if readme_fp.exists():
            rtxt = readme_fp.read_text(encoding="utf-8")
            for pat in (r"收录\s*\*\*(\d+)\s*篇\*\*", r"九大知识主题（(\d+)\s*篇）"):
                for m in re.finditer(pat, rtxt):
                    if int(m.group(1)) != card_count:
                        errors.append(
                            f"README.md: card count mismatch ({m.group(1)} != actual {card_count})"
                        )
            actual_domains = Counter(
                p.relative_to(kb_dir).parts[0] for p in kb_dir.rglob("*.md")
            )
            for m in re.finditer(
                r"\|\s*(\d+)\s*\|\s*\[[^\]]+\]\([^)]+/(\d{2}-[a-z-]+)/\)\s*\|", rtxt
            ):
                listed, dom = int(m.group(1)), m.group(2)
                actual = actual_domains.get(dom, 0)
                if listed != actual:
                    errors.append(
                        f"README.md: domain '{dom}' count mismatch ({listed} != actual {actual})"
                    )

        syn_fp = root / "scripts" / "synonyms.json"
        if syn_fp.exists():
            syn_groups = load_synonym_groups(syn_fp)
            seen_terms: dict[str, int] = {}
            for gidx, grp in enumerate(syn_groups):
                if not (2 <= len(grp) <= 10):
                    errors.append(
                        f"scripts/synonyms.json: group {gidx} has {len(grp)} terms (must be 2-10)"
                    )
                for term in grp:
                    tlow = term.lower()
                    if tlow in seen_terms:
                        errors.append(
                            f"scripts/synonyms.json: overlapping term '{term}' in groups {seen_terms[tlow]} and {gidx}"
                        )
                    else:
                        seen_terms[tlow] = gidx

    return errors, warnings


def cmd_lint(
    strict: bool,
    *,
    changed: bool = False,
    files: list[str] | None = None,
    root: Path = REPO_ROOT,
) -> int:
    changed_set: set[str] | None = None
    if files:
        changed_set = {_normalize_rel(root, f) for f in files}
    elif changed:
        changed_set = get_changed_kb_files(root)

    errors, warnings = run_lint(root, strict=strict, changed_files=changed_set)
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)
    if errors or (strict and warnings):
        print(
            f"\nLint FAILED: {len(errors)} error(s), {len(warnings)} warning(s).",
            file=sys.stderr,
        )
        return 1
    print(f"Lint PASSED: 0 errors, {len(warnings)} warning(s).")
    return 0


def cmd_gate(*, no_build: bool = False, changed: bool = False, root: Path = REPO_ROOT) -> int:
    """Canonical verification gate shared across CI, ethan-scan, ask-ethan, and local workers."""
    if not no_build:
        rc = cmd_build(root)
        if rc != 0:
            return rc
    rc = cmd_lint(strict=True, changed=changed, root=root)
    if rc != 0:
        return rc
    suites = ["tests", "skills/ethan-audit/tests", "skills/ethan-diagnose/tests"]
    for suite in suites:
        suite_path = root / suite
        if not suite_path.exists():
            print(f"ERROR: required test suite directory missing: {suite}", file=sys.stderr)
            return 1
        res = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(suite_path)],
            cwd=str(root),
        )
        if res.returncode != 0:
            return res.returncode
    return 0


_CITATION_RE = re.compile(
    r"(?:[A-Z][A-Za-zÀ-ÿ'\-]+(?:\s+et\s+al\.|\s*(?:&|and|与)\s*[A-Z][A-Za-zÀ-ÿ'\-]+)?\s*(?:[\(（](?:18|19|20)\d{2}(?:[，,\s;；][^\)）]{0,24})?[\)）]?|(?:18|19|20)\d{2}\b)|"
    r"\b(?:QJE|JFE|RFS|JFQA|JFM|JBF|JPM|FAJ|JOIM|Econometrica|AER|NBER|SSRN\s*\d+|arXiv:\d+\.\d+|Form\s+S-1|Rule\s+\d+[a-z0-9\-]*|"
    r"Journal of Finance|Review of Financial Studies|Journal of Financial Economics|Journal of Financial Markets|Foundations and Trends in Optimization)\b)"
)
_FORMULA_RE = re.compile(r"(\\pm|\\mp|\\le|\\ge|\\approx|\\frac|\\sum|\\times|\$\$|\b(?:Sharpe|CAGR|ROC|IR|ICIR)\b)")
_NUMERIC_UNIT_RE = re.compile(
    r"(?:\\\$\d[\d,\.]*(?:[MBK]\b)?|(?<![A-Za-z0-9])\d[\d,\.]*\+?\s*(?:%|bps|µs|us|ms|ns|亿|万|万美元|亿美元|×|倍|笔|条|根|个|份|页|台|小时)|\b\d[\d,\.]*[MB]\b)"
)
_STOPWORD_TAGS = {"of", "the", "and", "to", "for", "in", "on", "with", "at", "by", "from"}


def run_doctor(root: Path = REPO_ROOT) -> dict[str, Any]:
    """Stateless, read-only structural health MRI across the entire knowledge base."""
    kb_dir = root / "kb"
    cards = sorted(kb_dir.rglob("*.md")) if kb_dir.exists() else []
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []

    all_rels: set[str] = set()
    inbound: dict[str, set[str]] = defaultdict(set)
    outbound: dict[str, set[str]] = defaultdict(set)
    tag_files: dict[str, list[str]] = defaultdict(list)
    domain_counts: Counter[str] = Counter()
    all_bodies_low: list[str] = []

    for path in cards:
        rel = path.relative_to(root).as_posix()
        all_rels.add(rel)
        text = path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(text)
        all_bodies_low.append(text.lower())

        dom = path.relative_to(kb_dir).parts[0]
        domain_counts[dom] += 1

        summary_txt = str(meta.get("summary", "")).strip()
        if len(summary_txt) > 150:
            errors.append({"code": "summary_too_long", "path": rel, "detail": f"{len(summary_txt)} chars > 150"})

        sources = meta.get("sources")
        if not isinstance(sources, list) or not [s for s in sources if isinstance(s, str) and s.strip()]:
            errors.append({"code": "missing_sources", "path": rel, "detail": "missing or empty frontmatter sources"})

        tags = meta.get("tags") or []
        if isinstance(tags, list):
            for t in tags:
                if isinstance(t, str):
                    tag_files[t].append(rel)
                    if not KEBAB_RE.match(t):
                        errors.append({"code": "non_kebab_tag", "path": rel, "detail": f"tag '{t}'"})
                    if t in _STOPWORD_TAGS:
                        errors.append({"code": "shattered_tag", "path": rel, "detail": f"stopword tag '{t}'"})

        kind = str(meta.get("kind", ""))
        if kind not in {"glossary", "case-study"}:
            h2_titles = [t for t, _ in _extract_h2_sections(body)]
            if not any(any(kw in t for kw in FAILURE_H2_KEYWORDS) for t in h2_titles):
                warnings.append({"code": "missing_failure_h2", "path": rel, "detail": f"kind={kind}"})

        for raw_target in MD_LINK_RE.findall(re.sub(r"`[^`]*`", "", body)):
            target = raw_target.strip().split()[0]
            if not target or target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            clean = target.split("#", 1)[0]
            if not clean.endswith(".md"):
                continue
            resolved = (path.parent / clean).resolve()
            try:
                trel = resolved.relative_to(root.resolve()).as_posix()
            except ValueError:
                continue
            if resolved.exists() and trel.startswith("kb/"):
                outbound[rel].add(trel)
                inbound[trel].add(rel)

    orphans = sorted(r for r in all_rels if not inbound[r])
    for r in orphans:
        errors.append({"code": "orphan_card", "path": r, "detail": "0 inbound internal .md links"})

    norm_tags: dict[str, list[str]] = defaultdict(list)
    for t in tag_files:
        norm_tags[re.sub(r"[-_]", "", t.lower()).rstrip("s")].append(t)
    for norm, members in sorted(norm_tags.items()):
        if len(members) > 1:
            warnings.append({
                "code": "near_duplicate_tags",
                "path": "kb/",
                "detail": f"{norm}: {sorted(members)}",
            })

    syn_fp = root / "scripts" / "synonyms.json"
    syn_groups = load_synonym_groups(syn_fp)
    seen_terms: dict[str, int] = {}
    cjk_keys: list[tuple[str, int]] = []
    for gidx, grp in enumerate(syn_groups):
        if not (2 <= len(grp) <= 10):
            errors.append({
                "code": "synonym_group_size",
                "path": "scripts/synonyms.json",
                "detail": f"group {gidx} has {len(grp)} terms (must be 2-10)",
            })
        for term in grp:
            tlow = term.lower()
            if tlow in seen_terms:
                errors.append({
                    "code": "synonym_overlap",
                    "path": "scripts/synonyms.json",
                    "detail": f"'{term}' in groups {seen_terms[tlow]} and {gidx}",
                })
            else:
                seen_terms[tlow] = gidx
            if not _is_ascii(tlow) and len(tlow) >= 2:
                cjk_keys.append((tlow, gidx))

    for k1, g1 in cjk_keys:
        for k2, g2 in cjk_keys:
            if g1 != g2 and k1 != k2 and k1 in k2:
                warnings.append({
                    "code": "synonym_cjk_substring",
                    "path": "scripts/synonyms.json",
                    "detail": f"'{k1}' (g{g1}) is substring of '{k2}' (g{g2})",
                })

    readme_fp = root / "README.md"
    if readme_fp.exists():
        rtxt = readme_fp.read_text(encoding="utf-8")
        for m in re.finditer(r"\|\s*(\d+)\s*\|\s*\[[^\]]+\]\([^)]+/(\d{2}-[a-z-]+)/\)\s*\|", rtxt):
            listed, dom = int(m.group(1)), m.group(2)
            actual = domain_counts.get(dom, 0)
            if listed != actual:
                errors.append({
                    "code": "readme_domain_count",
                    "path": "README.md",
                    "detail": f"{dom}: listed {listed} != actual {actual}",
                })

    link_edges = sum(len(v) for v in outbound.values())
    return {
        "schema_version": 1,
        "stats": {
            "card_count": len(cards),
            "internal_link_edges": link_edges,
            "orphan_count": len(orphans),
            "unique_tags": len(tag_files),
            "synonym_groups": len(syn_groups),
            "synonym_terms": sum(len(g) for g in syn_groups),
            "domain_counts": dict(sorted(domain_counts.items())),
        },
        "errors": errors,
        "warnings": warnings,
    }


def cmd_doctor(*, strict: bool = False, as_json: bool = False, root: Path = REPO_ROOT) -> int:
    report = run_doctor(root)
    if as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        st = report["stats"]
        print(
            f"# KB Doctor (schema v{report['schema_version']}): "
            f"{st['card_count']} cards | {st['internal_link_edges']} links | "
            f"{st['orphan_count']} orphans | {st['synonym_groups']} syn groups ({st['synonym_terms']} terms)"
        )
        for e in report["errors"]:
            print(f"ERROR [{e['code']}] {e['path']}: {e['detail']}", file=sys.stderr)
        for w in report["warnings"]:
            print(f"WARN  [{w['code']}] {w['path']}: {w['detail']}")
        if not report["errors"] and (not strict or not report["warnings"]):
            print(f"Doctor PASSED: 0 errors, {len(report['warnings'])} warning(s).")
        else:
            print(
                f"Doctor FAILED: {len(report['errors'])} error(s), {len(report['warnings'])} warning(s).",
                file=sys.stderr,
            )
    if report["errors"] or (strict and report["warnings"]):
        return 1
    return 0


def _fold_ascii(text: str) -> str:
    import unicodedata
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()


def _citation_in_anchors(cite: str, anchor_lines: list[str], *, has_anchors: bool = False) -> bool:
    if not has_anchors:
        return True
    if not anchor_lines:
        return False
    cfold = _fold_ascii(cite)
    if any(cfold in line for line in anchor_lines):
        return True
    year_m = re.search(r"\b((?:18|19|20)\d{2})\b", cfold)
    names = [w for w in re.findall(r"[a-z]{3,}", cfold) if w not in {"and", "the", "for", "with", "from", "journal", "review", "financial", "studies", "finance", "economics", "markets", "foundations", "trends", "optimization"}]
    if year_m and names:
        yr = year_m.group(1)
        return any(yr in line and all(n in line for n in names[:2]) for line in anchor_lines)
    return False


def _frontmatter_end_line(text: str) -> int:
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return 0
    lines = text.splitlines()
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return i + 1  # 1-based line number of closing '---'
    return 0


def _get_added_lines(root: Path, rel: str) -> list[tuple[int, str]]:
    """Return (1-based line_no, text) for added lines via git diff, or full file if untracked."""
    full_path = root / rel
    try:
        tracked = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--error-unmatch", "--", rel],
            capture_output=True,
            text=True,
        )
        if tracked.returncode != 0:
            return list(enumerate(full_path.read_text(encoding="utf-8").splitlines(), 1))
        diff = subprocess.run(
            ["git", "-C", str(root), "diff", "-U0", "HEAD", "--", rel],
            capture_output=True,
            text=True,
            check=True,
        )
        added: list[tuple[int, str]] = []
        cur_line = 0
        for raw in diff.stdout.splitlines():
            if raw.startswith("@@"):
                m = re.search(r"\+(\d+)", raw)
                if m:
                    cur_line = int(m.group(1))
            elif raw.startswith("+") and not raw.startswith("+++"):
                added.append((cur_line, raw[1:]))
                cur_line += 1
        if added:
            return added
    except (subprocess.SubprocessError, OSError):
        pass
    return list(enumerate(full_path.read_text(encoding="utf-8").splitlines(), 1))


def cmd_claims(
    *,
    changed: bool = False,
    files: list[str] | None = None,
    anchors_path: str | None = None,
    root: Path = REPO_ROOT,
) -> int:
    """Extract formulas, citations, and numeric claims from target cards to feed Stage 3 review."""
    if files:
        targets = sorted({_normalize_rel(root, f) for f in files if (root / _normalize_rel(root, f)).exists()})
    elif changed:
        targets = sorted(get_changed_kb_files(root))
    else:
        print("Pass --changed or --files <path...>.", file=sys.stderr)
        return 1

    if not targets:
        print("No target kb/**/*.md files found.")
        return 0

    has_anchors = bool(anchors_path)
    anchor_lines: list[str] = []
    if anchors_path:
        ap = Path(anchors_path)
        if not ap.is_absolute():
            ap = root / ap
        if not ap.exists():
            print(f"ERROR: anchors file not found: {ap}", file=sys.stderr)
            return 1
        in_unverified = False
        for ln in ap.read_text(encoding="utf-8").splitlines():
            st = ln.strip()
            if not st:
                continue
            if re.match(r"^#{1,6}\s+.*unverified", st, re.I) or re.match(r"^unverified\s*:", st, re.I):
                in_unverified = True
                continue
            if in_unverified and re.match(r"^#{1,6}\s+", st):
                in_unverified = False
            if not in_unverified:
                anchor_lines.append(_fold_ascii(ln))

    print(f"# Stage 3 Claims & Math Audit Worksheet ({len(targets)} file(s))\n")
    for rel in targets:
        full_text = (root / rel).read_text(encoding="utf-8")
        fm_end = _frontmatter_end_line(full_text)
        meta, _ = parse_frontmatter(full_text)
        added = _get_added_lines(root, rel)

        math_hits: list[str] = []
        cite_hits: list[str] = []
        num_hits: list[str] = []
        in_display_math = False

        summary_txt = str(meta.get("summary", "")).strip()
        if summary_txt:
            sum_cites = _CITATION_RE.findall(summary_txt)
            if sum_cites:
                s_flags = [
                    c if _citation_in_anchors(c, anchor_lines, has_anchors=has_anchors) else f"{c} [CHECK-ANCHOR]"
                    for c in dict.fromkeys(sum_cites)
                ]
                cite_hits.append(f"  - summary: {', '.join(s_flags)}")
            sum_nums = _NUMERIC_UNIT_RE.findall(summary_txt)
            if sum_nums:
                num_hits.append(f"  - summary: {', '.join(dict.fromkeys(sum_nums))}")

        for lno, line in added:
            if lno <= fm_end:
                continue
            s = line.strip()
            if not s:
                continue
            if s.startswith("$$"):
                if s == "$$" or s.count("$$") == 1:
                    in_display_math = not in_display_math
                else:
                    math_hits.append(f"  - L{lno}: {s[:140]}")
                continue
            if in_display_math or _FORMULA_RE.search(s):
                math_hits.append(f"  - L{lno}: {s[:140]}")
            cites = _CITATION_RE.findall(s)
            if cites:
                flags = []
                for c in dict.fromkeys(cites):
                    in_anchor = _citation_in_anchors(c, anchor_lines, has_anchors=has_anchors)
                    flags.append(c if in_anchor else f"{c} [CHECK-ANCHOR]")
                cite_hits.append(f"  - L{lno}: {', '.join(flags)}")
            nums = _NUMERIC_UNIT_RE.findall(s)
            if nums:
                num_hits.append(f"  - L{lno}: {', '.join(dict.fromkeys(nums))}")

        print(f"## {rel} (`{meta.get('id', '?')}`, `{meta.get('evidence', '?')}`)")
        print(f"- **Check 0 (Math / Sign / Ratio lines: {len(math_hits)})**")
        for h in math_hits:
            print(h)
        print(f"- **Citations ({len(cite_hits)} lines)**")
        for h in cite_hits:
            print(h)
        print(f"- **Numeric Claims ({len(num_hits)} lines)**")
        for h in num_hits:
            print(h)
        print()
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="quant-kb",
        description="On-demand CLI for quant-field-notes (build / map / query / show / lint / gate / claims).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("build", help="Rebuild index.json, INDEX.md, and llms.txt from kb/")

    p_map = sub.add_parser("map", help="Show compact domain overview and top tags")
    p_map.add_argument("--json", action="store_true", help="Output JSON")

    p_q = sub.add_parser("query", help="Search cards with bilingual BM25 + quant synonyms")
    p_q.add_argument("query", help="Search keywords (Chinese or English)")
    p_q.add_argument("--domain", help="Filter by domain (e.g. 03-backtesting-validation)")
    p_q.add_argument("--kind", help="Filter by card kind")
    p_q.add_argument("--tag", help="Filter by exact tag")
    p_q.add_argument("--market", help="Filter by market")
    p_q.add_argument("--top", type=int, default=5, help="Max results (default 5)")
    p_q.add_argument("--compact", action="store_true", help="Single-line ultra-thin output per hit")
    p_q.add_argument("--max-chars", type=int, default=None, help="Hard character budget for output")
    p_q.add_argument("--json", action="store_true", help="Output JSON")

    p_s = sub.add_parser("show", help="Print a card by id or relative path")
    p_s.add_argument("target", help="Card id or path")
    p_s.add_argument("--section", help="Optional H2/H3 section substring to extract")

    p_l = sub.add_parser("lint", help="Validate schema, links, Claude residue, and privacy")
    p_l.add_argument("--strict", action="store_true", help="Fail on warnings and verify generated indexes & README counts")
    p_l.add_argument("--changed", action="store_true", help="Enforce strict schema & section checks on modified/untracked kb/ cards")
    p_l.add_argument("--files", nargs="+", help="Explicit relative card paths for strict changed-card checks")

    p_g = sub.add_parser("gate", help="Run canonical build + strict lint + all 3 unittest suites")
    p_g.add_argument("--no-build", action="store_true", help="Skip build step (recommended in CI to catch stale artifacts)")
    p_g.add_argument("--changed", action="store_true", help="Also run changed-card strict schema checks")

    p_c = sub.add_parser("claims", help="Extract formulas, citations, and numeric claims for Stage 3 independent audit")
    p_c.add_argument("--changed", action="store_true", help="Inspect modified/untracked kb/**/*.md files")
    p_c.add_argument("--files", nargs="+", help="Explicit relative kb/**/*.md paths to inspect")
    p_c.add_argument("--anchors", help="Optional Stage 1 proposal / anchor file to cross-check citations against")

    p_d = sub.add_parser("doctor", help="Run stateless full-KB structural health MRI (orphans, synonyms, tags, summaries, README)")
    p_d.add_argument("--strict", action="store_true", help="Fail non-zero on warnings as well as errors")
    p_d.add_argument("--json", action="store_true", help="Output machine-readable JSON (pinned schema_version)")

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "build":
        return cmd_build()
    if args.cmd == "map":
        return cmd_map(args.json)
    if args.cmd == "query":
        return cmd_query(args)
    if args.cmd == "show":
        return cmd_show(args.target, args.section)
    if args.cmd == "lint":
        return cmd_lint(args.strict, changed=args.changed, files=args.files)
    if args.cmd == "gate":
        return cmd_gate(no_build=args.no_build, changed=args.changed)
    if args.cmd == "claims":
        return cmd_claims(changed=args.changed, files=args.files, anchors_path=args.anchors)
    if args.cmd == "doctor":
        return cmd_doctor(strict=args.strict, as_json=args.json)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
