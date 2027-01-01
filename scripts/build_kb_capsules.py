#!/usr/bin/env python3
"""Offline compiler for the quant-field-notes knowledge capsule table (kb_capsules/v1).

Pure Python standard library. Scans published cards under kb/**/*.md, extracts a
compact counter-evidence capsule per card, and writes deterministic JSON for
KBarOS L1/L2 retrieval. No network, embeddings, or third-party dependencies.

Usage:
    python3 scripts/build_kb_capsules.py            # write kb_capsules.json + self-check
    python3 scripts/build_kb_capsules.py --check    # validate existing file only
    python3 scripts/build_kb_capsules.py --out path --generated-at 2027-01-01T00:00:00Z

The default generated_at is derived from the latest card updated date so two
runs produce byte-identical output (override with --generated-at if needed).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
CAPSULES_JSON = REPO_ROOT / "kb_capsules.json"
BASE_URL = "https://liuyejinghong.github.io/quant-field-notes-web/"
SCHEMA_VERSION = "kb_capsules/v1"
TITLE_MAX = 24  # schema hard limit
RULE_MAX = 40   # schema hard limit
REF_MAX = 60    # schema hard limit
TITLE_TRIM = 20  # compact target (<=24)
RULE_TRIM = 35   # compact target (<=40)
REF_TRIM = 35    # compact target (<=60)
SIZE_LIMIT = 250_000  # hard assertion (target <= 200 KB, ~150 KB)
TAGS_MIN = 1
TAGS_MAX = 3

# Controlled 22-tag vocabulary: practical, closed, no synonyms.
TAG_VOCABULARY: list[dict[str, str]] = [
    {"tag": "false_breakout", "zh": "假突破", "en": "false breakout", "desc": "突破失败、插针诱多/诱空与真假突破辨别"},
    {"tag": "stop_hunt", "zh": "止损扫损", "en": "stop hunt", "desc": "止损簇被扫、猎杀止损与过紧止损"},
    {"tag": "leverage_crowding", "zh": "暗加杠杆与拥挤", "en": "leverage crowding", "desc": "隐性杠杆、保证金错配与拥挤交易"},
    {"tag": "liquidation_cascade", "zh": "连环清算", "en": "liquidation cascade", "desc": "爆仓瀑布、强平连锁与去杠杆冲击"},
    {"tag": "funding_extreme", "zh": "资金费率极端", "en": "funding extreme", "desc": "资金费率、基差与套息拥挤极端"},
    {"tag": "oi_divergence", "zh": "持仓量背离", "en": "OI divergence", "desc": "持仓量/成交量与价格背离及增减压解读"},
    {"tag": "mean_reversion_trap", "zh": "均值回归陷阱", "en": "mean reversion trap", "desc": "逆势抄底、网格/马丁与回归失效"},
    {"tag": "trend_chasing", "zh": "追涨杀跌", "en": "trend chasing", "desc": "动量拥挤、趋势衰竭与追单风险"},
    {"tag": "regime_mismatch", "zh": "市场状态错配", "en": "regime mismatch", "desc": "高低波/趋势震荡切换与策略失配"},
    {"tag": "macro_event_risk", "zh": "宏观事件风险", "en": "macro event risk", "desc": "宏观数据、财报公告与事件窗口跳空"},
    {"tag": "correlation_breakdown", "zh": "相关性崩溃", "en": "correlation breakdown", "desc": "分散失效、同涨同跌与相关性切换"},
    {"tag": "liquidity_crunch", "zh": "流动性枯竭", "en": "liquidity crunch", "desc": "深度不足、容量上限与冲击成本"},
    {"tag": "overfitting_bias", "zh": "过拟合偏差", "en": "overfitting bias", "desc": "多重检验、样本外衰减与回测虚高"},
    {"tag": "lookahead_bias", "zh": "前视偏差", "en": "lookahead bias", "desc": "未来函数、时点泄漏与数据修订"},
    {"tag": "survivorship_bias", "zh": "幸存者偏差", "en": "survivorship bias", "desc": "退市缺失、股票池选择与样本偏差"},
    {"tag": "friction_bleed", "zh": "摩擦侵蚀", "en": "friction bleed", "desc": "手续费、滑点、换手与净收益侵蚀"},
    {"tag": "fill_illusion", "zh": "成交幻觉", "en": "fill illusion", "desc": "撮合队列失真、成交假设与延迟偏差"},
    {"tag": "repaint_bias", "zh": "指标重绘", "en": "repaint bias", "desc": "指标重绘、信号闪烁与事后重算"},
    {"tag": "risk_sizing", "zh": "仓位风控错配", "en": "risk sizing", "desc": "凯利/波动目标/回撤控制与仓位失配"},
    {"tag": "execution_toxicity", "zh": "订单流毒性", "en": "execution toxicity", "desc": "逆向选择、知情流与做市被吃"},
    {"tag": "ops_reconcile", "zh": "系统对账运维", "en": "ops reconcile", "desc": "OMS 对账、时钟同步、数据缺口与实盘事故"},
    {"tag": "closing_auction", "zh": "集合竞价尾盘", "en": "closing auction", "desc": "集合竞价、尾盘异动与收盘失衡"},
]
VALID_TAGS = [t["tag"] for t in TAG_VOCABULARY]
TAG_ORDER = {t: i for i, t in enumerate(VALID_TAGS)}

# Each rule: (tag, tag_hints, text_hints). tag_hints match card frontmatter tags
# (weight 4); text_hints match title/headings/summary (title/heading weight 3,
# summary weight 2). Rules stay deterministic and inspectable.
TAG_RULES: list[tuple[str, tuple[str, ...], tuple[str, ...]]] = [
    ("false_breakout",
     ("false-breakout", "false_breakout", "fakeout", "stop-hunt", "wick-sweep", "round-numbers", "liquidity-sweep", "pivot-breakout"),
     ("假突破", "突破失败", "假信号", "诱多", "诱空", "插针", "真假突破", "突破陷阱", "failed breakout", "false breakout", "wick sweep", "stop hunt", "扫损", "突破回落", "whipsaw", "冲高回落")),
    ("stop_hunt",
     ("stop-loss", "stop-loss-hunting", "stop-hunt", "tight-stop", "wick-sweep", "mark-price"),
     ("扫损", "猎杀止损", "止损簇", "止损单", "止损被扫", "标记价", "插针", "stop hunt", "stop-loss", "保本", "追踪止损", "止损几何")),
    ("leverage_crowding",
     ("leverage", "margin", "crowding", "crowded", "margin-call", "leverage-etf", "debt"),
     ("暗加杠杆", "杠杆", "保证金", "拥挤", "杠杆率", "追保", "杠杆 ETF", "杠杆ETF", "保证金错配", "杠杆幻觉", "去杠杆", "抵押", "借贷")),
    ("liquidation_cascade",
     ("liquidation", "liquidation-cascade", "cascade", "margin-call", "adl", "forced-liquidation", "liquidations"),
     ("清算", "爆仓", "强平", "连环", "瀑布", "liquidation", "连环清算", "去杠杆", "保证金耗尽", "强平瀑布", "ADL")),
    ("funding_extreme",
     ("funding-rate", "funding", "basis", "basis-trade", "perp-basis", "extreme-funding", "funding-arbitrage"),
     ("资金费率", "funding", "基差", "费率极端", "负费率", "正费率", "期现", "套息", "基差套利", "资金费", "费率上限", "费率套利")),
    ("oi_divergence",
     ("open-interest", "oi", "oi-divergence"),
     ("持仓量", "open interest", "OI 背离", "OI背离", "量价背离", "背离陷阱", "CVD", "Delta 背离", "主动买卖差")),
    ("mean_reversion_trap",
     ("mean-reversion", "mean_reversion", "pairs-trading", "grid-trading", "martingale", "dca", "contrarian", "connors", "rsi2"),
     ("均值回归", "逆势", "抄底", "接飞刀", "网格", "马丁", "短期反转", "反转策略", "超卖", "配对交易", "回归陷阱", "逆势加仓", "摊平")),
    ("trend_chasing",
     ("momentum", "trend-following", "cta", "tsmom", "momentum-crash", "trend"),
     ("追涨", "追高", "追空", "动量", "趋势跟踪", "趋势衰竭", "动量崩溃", "momentum crash", "趋势策略", "动量策略", "追单", "趋势拥挤", "突破追")),
    ("regime_mismatch",
     ("regime", "volatility-regime", "vol-regime", "market-regime", "adaptive", "volatility-targeting"),
     ("状态切换", "市场状态", "regime", "波动率切换", "高低波", "策略失配", "适应性", "震荡市", "趋势市", "波动率目标", "体制切换", "市场环境")),
    ("macro_event_risk",
     ("macro", "macro-event", "event-window", "earnings", "earnings-surprise", "fomc", "cpi", "gap", "overnight", "economic-calendar", "announcement"),
     ("宏观", "事件窗口", "FOMC", "CPI", "非农", "财报", "公告", "跳空", "gap", "议息", "经济数据", "数据公布", "隔夜", "周末跳空", "事件合约", "宏观数据")),
    ("correlation_breakdown",
     ("correlation", "correlation-crash", "diversification", "cointegration", "correlation-breakdown"),
     ("相关性", "correlation", "分散失效", "同涨同跌", "相关性崩溃", "协整", "尾部相关", "共振", "相关性切换", "分散化失效", "跨资产相关")),
    ("liquidity_crunch",
     ("liquidity", "market-impact", "capacity", "order-book-depth", "liquidity-risk"),
     ("流动性", "liquidity", "容量", "capacity", "冲击成本", "market impact", "买卖价差", "枯竭", "承接", "流动性风险", "容量上限", "市场冲击")),
    ("overfitting_bias",
     ("overfitting", "multiple-testing", "data-snooping", "pbo", "dsr", "out-of-sample", "validation", "walk-forward", "cpcv", "cross-validation", "selection-bias", "low-sample", "p-hacking", "deflated-sharpe"),
     ("过拟合", "overfit", "多重检验", "数据窥探", "PBO", "DSR", "Deflated Sharpe", "样本外", "样本不足", "参数优化", "网格搜索", "曲线拟合", "过度拟合", "样本量", "交叉验证", "前推", "回测虚高")),
    ("lookahead_bias",
     ("lookahead-bias", "look-ahead", "point-in-time", "pit", "temporal-contamination", "leakage", "as-of", "data-leakage", "temporal"),
     ("前视", "look-ahead", "lookahead", "未来函数", "时点", "PIT", "point-in-time", "泄漏", "数据修订", "restatement", "双时态", "对齐", "时间污染", "未来数据", "事后信息")),
    ("survivorship_bias",
     ("survivorship-bias", "delisting", "delisted", "universe", "selection-bias", "survivorship"),
     ("幸存者", "survivorship", "退市", "摘牌", "样本选择", "退市偏差", "股票池", "成分股调整", "纳入剔除", "指数纳入")),
    ("friction_bleed",
     ("transaction-cost", "slippage", "turnover", "fee", "fees", "cost-model", "commission", "tax", "rebalancing-cost", "friction"),
     ("手续费", "滑点", "摩擦", "换手", "佣金", "税费", "成本侵蚀", "净收益", "盈亏平衡", "交易成本", "费率", "成本模型", "换手率", "费用", "印花税")),
    ("fill_illusion",
     ("phantom-fill", "queue-position", "fill-realism", "fill", "latency", "latency-assumption", "limit-order", "maker", "execution-model", "backtest-fill", "order-book", "queue", "latency-arbitrage"),
     ("幽灵成交", "成交幻觉", "撮合", "队列", "排队", "成交概率", "延迟假设", "延迟偏差", "限价单", "盘口", "挂单", "被吃", "成交假设", "重放", "MBO", "事件序", "成交模型", "追价", "成交率")),
    ("repaint_bias",
     ("repainting", "repaint", "pinescript", "tradingview", "signal-repaint"),
     ("重绘", "repaint", "信号闪烁", "闪烁", "重算", "指标漂移", "TradingView", "Pine Script", "指标滞后", "事后重算", "重绘陷阱")),
    ("risk_sizing",
     ("position-sizing", "kelly", "volatility-targeting", "risk-management", "risk-control", "drawdown", "kill-switch", "risk-parity", "var", "cvar", "risk", "martingale", "dca", "concentration"),
     ("仓位", "凯利", "kelly", "波动率目标", "回撤", "风险预算", "止损", "破产", "定仓", "风险控制", "风控", "熔断", "kill switch", "风险平价", "仓位管理", "头寸", "杠杆率", "风险敞口", "风险价值")),
    ("execution_toxicity",
     ("adverse-selection", "market-making", "order-flow", "vpin", "toxicity", "markout", "informed-trading", "ofi", "obi", "microprice", "order-book-imbalance"),
     ("逆向选择", "adverse selection", "毒性", "VPIN", "知情交易", "做市", "被吃", "markout", "订单簿失衡", "OFI", "OBI", "微价格", "逆向", "订单流毒性", "被动挂单", "做市商")),
    ("ops_reconcile",
     ("oms", "reconciliation", "clock-sync", "data-quality", "data-gap", "backtest-live", "live-trading", "incident", "reconcile", "data-pipeline"),
     ("对账", "reconcile", "时钟", "clock", "数据缺口", "断线", "补数", "OMS", "运维", "宕机", "限频", "实盘偏差", "纸盘", "回测实盘", "事故", "数据质量", "延迟链路")),
    ("closing_auction",
     ("closing-auction", "nasdaq-cross", "moc"),
     ("集合竞价", "收盘竞价", "尾盘", "closing auction", "收盘失衡", "MOC", "收盘集合", "收盘集合竞价")),
]

DOMAIN_FALLBACK = {
    "01-foundations": "regime_mismatch",
    "02-strategies": "trend_chasing",
    "03-backtesting-validation": "overfitting_bias",
    "04-execution-microstructure": "execution_toxicity",
    "05-risk-portfolio": "risk_sizing",
    "06-research-systems": "ops_reconcile",
    "07-postmortems-cases": "risk_sizing",
    "08-agent-workflows": "overfitting_bias",
    "09-indicators-factors": "overfitting_bias",
}


def load_taxonomy(path: Path | None = None) -> tuple[dict[str, Any], list[str]]:
    """Load the closed tag vocabulary from scripts/capsule_taxonomy.json."""
    tax_path = path or (Path(__file__).resolve().with_name("capsule_taxonomy.json"))
    data = json.loads(tax_path.read_text(encoding="utf-8"))
    entries = data.get("tags", [])
    tags = [str(e.get("tag", "")) for e in entries]
    if len(set(tags)) != len(tags) or any(not t for t in tags):
        raise ValueError("scripts/capsule_taxonomy.json: empty or duplicate tags")
    if tags != VALID_TAGS:
        raise ValueError("scripts/capsule_taxonomy.json: tags out of sync with build_kb_capsules.TAG_VOCABULARY")
    return data, tags


def _strip_quotes(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        return val[1:-1]
    return val


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Minimal YAML-ish frontmatter parser (stdlib only, matches repo card schema)."""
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
    meta: dict[str, Any] = {}
    current_list_key: str | None = None
    current_map_key: str | None = None
    for raw in lines[1:end_idx]:
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indented = raw[:1] in (" ", "\t")
        if indented and current_map_key is not None and ":" in stripped:
            subkey, srest = stripped.split(":", 1)
            meta[current_map_key][subkey.strip()] = _strip_quotes(srest.strip())
            continue
        if indented and current_list_key is not None and ":" in stripped and not stripped.startswith("- "):
            meta[current_list_key] = {}
            current_map_key = current_list_key
            current_list_key = None
            subkey, srest = stripped.split(":", 1)
            meta[current_map_key][subkey.strip()] = _strip_quotes(srest.strip())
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
            meta[key] = [_strip_quotes(x) for x in inner.split(",") if x.strip()] if inner else []
        else:
            meta[key] = _strip_quotes(val)
    body = "\n".join(lines[end_idx + 1 :])
    return meta, body


def collect_cards(root: Path) -> list[dict[str, Any]]:
    cards: list[dict[str, Any]] = []
    kb_dir = root / "kb"
    for path in sorted(kb_dir.rglob("*.md")):
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        rel = path.relative_to(root).as_posix()
        headings = [
            line.strip().lstrip("#").strip()
            for line in body.splitlines()
            if line.strip().startswith("## ") or line.strip().startswith("### ")
        ]
        cards.append(
            {
                "id": str(meta.get("id", "")),
                "title": str(meta.get("title", "")),
                "domain": str(meta.get("domain", "")),
                "kind": str(meta.get("kind", "")),
                "tags": [str(t) for t in (meta.get("tags") or [])],
                "sources": [str(s) for s in (meta.get("sources") or [])],
                "updated": str(meta.get("updated", "")),
                "summary": str(meta.get("summary", "")),
                "path": rel,
                "headings": headings,
            }
        )
    cards.sort(key=lambda c: c["id"])
    return cards


def _truncate(text: str, limit: int) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip("，、,;；:： ") + "…"


def _short_title(title: str) -> str:
    t = " ".join(title.split())
    for sep in ("：", ":", " — ", " – ", " - ", "（", "("):
        idx = t.find(sep)
        if idx >= 6:
            t = t[:idx].strip()
            break
    if len(t) > TITLE_TRIM:
        cut = t[:TITLE_TRIM]
        for sep in ("，", "、", ",", "；", ";", " "):
            idx = cut.rfind(sep)
            if idx >= 9:
                cut = cut[:idx]
                break
        t = cut.rstrip("，、,;；:： ") + "…"
        if len(t) > TITLE_TRIM:
            t = t[: TITLE_TRIM - 1] + "…"
    return t


def _derive_rule(summary: str, title: str) -> str:
    s = " ".join(summary.split()).strip()
    if not s:
        return _truncate(title, RULE_TRIM)
    first = re.split(r"(?<=[。；;！!])", s)[0].strip().rstrip("。；;！!").strip()
    if len(first) <= RULE_TRIM:
        return first
    cut = first[:RULE_TRIM]
    for sep in ("，", ",", "：", ":", "；", ";"):
        idx = cut.rfind(sep)
        if idx >= 20:
            return cut[:idx].rstrip("，、,;；:： ") + "…"
    return cut[: RULE_TRIM - 1].rstrip("，、,;；:： ") + "…"


def _derive_evidence_ref(sources: list[str]) -> str:
    if not sources:
        return "原始卡片未列来源"
    src = " ".join(sources[0].split()).strip()
    m_arxiv = re.search(r"arXiv[:\s]*(\d{4}\.\d{4,5})", src)
    m_year = re.search(r"\((\d{4})(?:-\d{2})?", src) or re.search(r"\b(19\d{2}|20\d{2})\b", src)
    if m_year:
        head = src[: m_year.start()].strip(" ,;，；")
        multi = bool(re.search(r",|&|\band\b|等|et al", head))
        first = re.split(r",|&|\band\b|、|;", head)[0].strip()
        parts = first.split()
        if len(parts) >= 2 and parts[0][:1].isupper() and parts[-1][:1].isupper():
            author = parts[-1]
        else:
            author = first or src
        ref = f"{author}{' et al.' if multi else ''} ({m_year.group(1)})"
        if m_arxiv:
            ref += f" arXiv:{m_arxiv.group(1)}"
    elif m_arxiv:
        ref = f"arXiv:{m_arxiv.group(1)}"
    else:
        ref = src
    return _truncate(ref, REF_TRIM)


def _kw_hit(hay: str, kw: str) -> bool:
    kw = kw.lower()
    if kw.isascii() and kw.isalpha() and len(kw) <= 4:
        return re.search(rf"(?<![a-z]){re.escape(kw)}(?![a-z])", hay) is not None
    return kw in hay


def _tag_hit(card_tags: set[str], hint: str) -> bool:
    return hint.lower() in card_tags


def derive_tags(card: dict[str, Any]) -> list[str]:
    title = card["title"].lower()
    summary = card["summary"].lower()
    headings = " ".join(card.get("headings", [])).lower()
    card_tags = {t.lower() for t in card.get("tags", [])}
    scores: dict[str, int] = {}
    for tag, tag_hints, text_hints in TAG_RULES:
        score = 0
        for hint in tag_hints:
            if _tag_hit(card_tags, hint):
                score += 6
        for hint in text_hints:
            h = hint.lower()
            if _kw_hit(title, h):
                score += 6
            if _kw_hit(summary, h):
                score += 2
            if _kw_hit(headings, h):
                score += 1
        if score >= 6:
            scores[tag] = score
    ranked = sorted(scores.items(), key=lambda kv: (-kv[1], TAG_ORDER[kv[0]]))
    out = [t for t, _ in ranked[:TAGS_MAX]]
    if not out:
        out = [DOMAIN_FALLBACK.get(card["domain"], "overfitting_bias")]
    out.sort(key=lambda t: TAG_ORDER[t])
    return out


def _web_path(rel_path: str) -> str:
    p = rel_path
    if p.startswith("kb/"):
        p = p[3:]
    if p.endswith(".md"):
        p = p[:-3]
    return p


def _lang(card: dict[str, Any]) -> str:
    text = card.get("title", "") + card.get("summary", "")
    cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    return "zh" if cjk >= max(4, len(text) // 12) else "en"


def build_capsules(root: Path = REPO_ROOT, generated_at: str | None = None) -> dict[str, Any]:
    cards = collect_cards(root)
    capsules: list[dict[str, Any]] = []
    for c in cards:
        capsules.append(
            {
                "id": c["id"],
                "url": _web_path(c["path"]),
                "title": _short_title(c["title"]),
                "trigger_tags": derive_tags(c),
                "one_line_rule": _derive_rule(c["summary"], c["title"]),
                "evidence_ref": _derive_evidence_ref(c["sources"]),
                "lang": _lang(c),
                "updated_at": c["updated"],
            }
        )
    if generated_at is None:
        # Deterministic data-snapshot timestamp (max card updated date) keeps rebuilds byte-identical.
        latest = max((c.get("updated") or "" for c in cards), default="1970-01-01")
        generated_at = f"{latest}T00:00:00Z"
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": generated_at,
        "base_url": BASE_URL,
        "count": len(capsules),
        "tag_vocabulary": TAG_VOCABULARY,
        "capsules": capsules,
    }


def serialize_capsules(payload: dict[str, Any]) -> str:
    """Deterministic JSON: compact header, one capsule per line for diffability."""
    head = {k: v for k, v in payload.items() if k != "capsules"}
    text = json.dumps(head, ensure_ascii=False, separators=(",", ":"))
    caps = payload.get("capsules", [])
    lines = [text[:-1] + ',"capsules":[']
    for i, cap in enumerate(caps):
        suffix = "," if i < len(caps) - 1 else ""
        lines.append(json.dumps(cap, ensure_ascii=False, separators=(",", ":")) + suffix)
    lines.append("]}")
    return "\n".join(lines) + "\n"


def validate_capsules(payload: dict[str, Any], cards: list[dict[str, Any]] | None = None) -> list[str]:
    errors: list[str] = []
    if payload.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}")
    if not payload.get("generated_at"):
        errors.append("missing generated_at")
    if not payload.get("base_url"):
        errors.append("missing base_url")
    vocab = payload.get("tag_vocabulary") or []
    vocab_tags = [str(v.get("tag", "")) for v in vocab]
    if len(vocab_tags) < 15 or len(vocab_tags) > 25:
        errors.append(f"tag_vocabulary size {len(vocab_tags)} not in 15-25")
    if len(set(vocab_tags)) != len(vocab_tags):
        errors.append("duplicate tag in tag_vocabulary")
    if any(not t for t in vocab_tags):
        errors.append("empty tag in tag_vocabulary")
    for v in vocab:
        if not v.get("zh") or not v.get("en"):
            errors.append(f"tag_vocabulary missing zh/en for {v.get('tag')}")
    caps = payload.get("capsules") or []
    if payload.get("count") != len(caps):
        errors.append(f"count mismatch ({payload.get('count')} != {len(caps)})")
    if cards is not None and len(caps) != len(cards):
        errors.append(f"capsule count mismatch ({len(caps)} != {len(cards)})")
    valid = set(vocab_tags)
    card_ids = {c["id"] for c in cards} if cards is not None else None
    seen: set[str] = set()
    for cap in caps:
        cid = cap.get("id")
        if not isinstance(cid, str) or not cid:
            errors.append("capsule missing id")
            continue
        if cid in seen:
            errors.append(f"duplicate capsule id '{cid}'")
        seen.add(cid)
        if card_ids is not None and cid not in card_ids:
            errors.append(f"unknown card id '{cid}'")
        url = cap.get("url")
        if not isinstance(url, str) or not url:
            errors.append(f"'{cid}' missing url")
        title = cap.get("title")
        if not isinstance(title, str) or not title:
            errors.append(f"'{cid}' missing title")
        elif len(title) > TITLE_MAX:
            errors.append(f"'{cid}' title {len(title)} chars > {TITLE_MAX}")
        tags = cap.get("trigger_tags") or []
        if not (TAGS_MIN <= len(tags) <= TAGS_MAX):
            errors.append(f"'{cid}' trigger_tags count {len(tags)} not in 1-3")
        if len(set(tags)) != len(tags):
            errors.append(f"'{cid}' duplicate trigger_tags")
        for t in tags:
            if t not in valid:
                errors.append(f"'{cid}' tag '{t}' not in tag_vocabulary")
        rule = cap.get("one_line_rule")
        if not isinstance(rule, str) or not rule:
            errors.append(f"'{cid}' empty one_line_rule")
        elif len(rule) > RULE_MAX:
            errors.append(f"'{cid}' one_line_rule {len(rule)} chars > {RULE_MAX}")
        ref = cap.get("evidence_ref")
        if not isinstance(ref, str) or not ref:
            errors.append(f"'{cid}' empty evidence_ref")
        elif len(ref) > REF_MAX:
            errors.append(f"'{cid}' evidence_ref {len(ref)} chars > {REF_MAX}")
        if cap.get("lang") not in ("zh", "en"):
            errors.append(f"'{cid}' invalid lang")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(cap.get("updated_at", ""))):
            errors.append(f"'{cid}' invalid updated_at")
    return errors


def check_payload_file(path: Path, root: Path = REPO_ROOT) -> list[str]:
    raw = path.read_text(encoding="utf-8")
    try:
        payload = json.loads(raw)
    except Exception as exc:  # noqa: BLE001
        return [f"invalid JSON: {exc}"]
    cards = collect_cards(root)
    errors = validate_capsules(payload, cards)
    if len(raw.encode("utf-8")) > SIZE_LIMIT:
        errors.append(f"file size {len(raw.encode('utf-8'))} bytes > {SIZE_LIMIT}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=REPO_ROOT)
    parser.add_argument("--out", type=Path, default=None, help="output path (default: <root>/kb_capsules.json)")
    parser.add_argument("--generated-at", default=None, help="override generated_at (ISO timestamp)")
    parser.add_argument("--check", action="store_true", help="validate existing output without rebuilding")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    out = args.out or (root / "kb_capsules.json")
    if args.check:
        errors = check_payload_file(out, root)
        if errors:
            for e in errors:
                print(f"ERROR: {e}", file=sys.stderr)
            return 1
        payload = json.loads(out.read_text(encoding="utf-8"))
        print(f"OK: {payload['count']} capsules, {out.stat().st_size} bytes, {len(payload['tag_vocabulary'])} tags")
        return 0
    payload = build_capsules(root, generated_at=args.generated_at)
    text = serialize_capsules(payload)
    errors = validate_capsules(payload, collect_cards(root))
    size = len(text.encode("utf-8"))
    if size > SIZE_LIMIT:
        errors.append(f"file size {size} bytes > {SIZE_LIMIT}")
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    out.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    print(
        f"Built {out} — {payload['count']} capsules, {size} bytes "
        f"({size/1024:.1f} KB), {len(payload['tag_vocabulary'])} tags, sha256={digest[:12]}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
