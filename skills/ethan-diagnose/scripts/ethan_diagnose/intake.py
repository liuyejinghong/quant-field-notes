"""Data intake for ethan-diagnose: inspect command, locked draft resolution, and zero-TOML strict CLI mode."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .config_schema import ConfigError, PreconditionError, validate_config_dict
from .contract import (
    DRAFT_VERSION,
    build_dataset_hash,
    build_inspect_draft,
    sha256_file,
)
from .records import LoaderError, iter_records, read_headers

_STANDARD_TRADE_REQUIRED = {
    "id_col": "trade_id",
    "entry_ts_col": "entry_ts",
    "exit_ts_col": "exit_ts",
    "side_col": "side",
    "entry_price_col": "entry_price",
    "return_col": "return",
}

_STANDARD_TRADE_OPTIONAL = {
    "domain_col": "domain",
    "rule_col": "rule",
    "exit_reason_col": "exit_reason",
    "tp_reached_col": "tp_reached",
    "stop_price_col": "stop_price",
    "exit_price_col": "exit_price",
    "mae_col": "mae",
    "mfe_col": "mfe",
    "gross_return_col": "gross_return",
    "fee_col": "fee",
    "funding_col": "funding",
    "pnl_amount_col": "net_pnl",
    "gross_amount_col": "gross_pnl",
    "notional_col": "notional",
    "leverage_col": "leverage",
    "currency_col": "currency",
}

_SUGGESTED_ALIASES = {
    "commission": "fee_col",
    "fee_amount": "fee_col",
    "funding_fee": "funding_col",
    "symbol": "domain_col",
    "asset": "domain_col",
    "instrument": "domain_col",
    "pnl": "pnl_amount_col",
    "realized_pnl": "pnl_amount_col",
    "ret": "return_col",
    "net_return": "return_col",
    "entry_time": "entry_ts_col",
    "exit_time": "exit_ts_col",
}

_STANDARD_OHLCV_REQUIRED = {
    "ts_col": "ts",
    "open_col": "open",
    "high_col": "high",
    "low_col": "low",
    "close_col": "close",
}

_ISO_AWARE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:?\d{2})$")
_ISO_NAIVE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?$")


def _inspect_tabular(path: Path, sample_limit: int = 200) -> tuple[list[str], int, list[dict[str, Any]], dict[str, int]]:
    if not path.is_file():
        raise LoaderError(f"Data file not found: {path}")
    headers = read_headers(path)
    sample: list[dict[str, Any]] = []
    missing_counts = {h: 0 for h in headers}
    total_rows = 0
    for row in iter_records(path):
        total_rows += 1
        if len(sample) < sample_limit:
            sample.append(row)
        for h in headers:
            v = row.get(h)
            if v is None or (isinstance(v, str) and v.strip() == ""):
                missing_counts[h] += 1
    return headers, total_rows, sample, missing_counts


def _detect_ts_ambiguity(sample: list[dict[str, Any]], col: str | None) -> tuple[str | None, bool]:
    if not col or not sample:
        return None, True
    vals = [str(r.get(col)).strip() for r in sample if r.get(col) not in (None, "")]
    if not vals:
        return None, True
    if all(_ISO_AWARE_RE.match(v) for v in vals):
        return "iso8601-aware", False
    if any(_ISO_NAIVE_RE.match(v) for v in vals):
        return None, True
    # Numeric unix timestamps are ambiguous (s/ms/us/ns) -> must be confirmed!
    return None, True


def inspect_inputs(
    *,
    trades_path: Path,
    bars_fine_path: Path | None = None,
    bars_anchor_path: Path | None = None,
    ref_path: Path | None = None,
    features_path: Path | None = None,
) -> dict[str, Any]:
    """Inspect headers, sample counts, missingness, and produce a locked draft without guessing economic/time semantics."""
    resolved: dict[str, Any] = {
        "project": {"name": trades_path.stem},
        "inputs": {},
    }
    unresolved: list[str] = []
    inputs_summary: dict[str, Any] = {}
    fp_items: list[dict[str, Any]] = []

    def _inspect_trade_file(role: str, path: Path) -> set[str]:
        headers, nrows, sample, miss = _inspect_tabular(path)
        hset = set(headers)
        sec: dict[str, Any] = {"file": str(path.resolve())}
        recognized = 0
        mapped_cols: set[str] = set()
        missing_req: list[str] = []
        for cfg_k, std_c in _STANDARD_TRADE_REQUIRED.items():
            if std_c in hset:
                sec[cfg_k] = std_c
                recognized += 1
                mapped_cols.add(std_c)
            else:
                missing_req.append(f"{role}.{cfg_k}")
        for cfg_k, std_c in _STANDARD_TRADE_OPTIONAL.items():
            if std_c in hset:
                sec[cfg_k] = std_c
                recognized += 1
                mapped_cols.add(std_c)

        unmapped = [h for h in headers if h not in mapped_cols]
        suggestions = {c: _SUGGESTED_ALIASES[c.lower()] for c in unmapped if c.lower() in _SUGGESTED_ALIASES}

        # NEVER guess economic semantics
        unresolved.extend(missing_req)
        unresolved.append(f"{role}.return_unit")
        unresolved.append(f"{role}.return_basis")
        if "fee_col" in sec or any(v == "fee_col" for v in suggestions.values()):
            unresolved.append(f"{role}.fee_sign")
            if any(k in sec for k in ("notional_col", "pnl_amount_col", "gross_amount_col")):
                unresolved.append(f"{role}.fee_unit")
        if "funding_col" in sec or any(v == "funding_col" for v in suggestions.values()):
            unresolved.append(f"{role}.funding_sign")
            if any(k in sec for k in ("notional_col", "pnl_amount_col", "gross_amount_col")):
                unresolved.append(f"{role}.funding_unit")

        ts_fmt, ts_ambig = _detect_ts_ambiguity(sample, sec.get("entry_ts_col"))
        if ts_fmt and not ts_ambig:
            sec["timestamp_format"] = ts_fmt
        else:
            unresolved.append(f"{role}.timestamp_format")

        resolved["inputs"][role] = sec
        fp_items.append({"role": role, "sha256": sha256_file(path)})
        inputs_summary[role] = {
            "file": str(path),
            "row_count": nrows,
            "column_count": len(headers),
            "recognized": recognized,
            "unmapped": unmapped,
            "suggested_mappings": suggestions,
            "missing_counts": {k: v for k, v in miss.items() if v > 0},
        }
        return hset

    trade_headers = _inspect_trade_file("trades", trades_path)
    if ref_path is not None:
        _inspect_trade_file("reference_trades", ref_path)

    for role, bpath in (("ohlcv_fine", bars_fine_path), ("ohlcv_anchor", bars_anchor_path)):
        if bpath is None:
            continue
        headers, nrows, sample, miss = _inspect_tabular(bpath)
        hset = set(headers)
        sec = {"file": str(bpath.resolve())}
        recognized = 0
        mapped_cols: set[str] = set()
        for cfg_k, std_c in _STANDARD_OHLCV_REQUIRED.items():
            if std_c in hset:
                sec[cfg_k] = std_c
                recognized += 1
                mapped_cols.add(std_c)
            else:
                unresolved.append(f"{role}.{cfg_k}")
        if "domain" in hset:
            sec["domain_col"] = "domain"
            recognized += 1
            mapped_cols.add("domain")
        # NEVER guess bar open/close convention or bar_seconds
        unresolved.append(f"{role}.ts_convention")
        unresolved.append(f"{role}.bar_seconds")
        ts_fmt, ts_ambig = _detect_ts_ambiguity(sample, sec.get("ts_col"))
        if ts_fmt and not ts_ambig:
            sec["timestamp_format"] = ts_fmt
        else:
            unresolved.append(f"{role}.timestamp_format")
        resolved["inputs"][role] = sec
        fp_items.append({"role": role, "sha256": sha256_file(bpath)})
        inputs_summary[role] = {
            "file": str(bpath),
            "row_count": nrows,
            "column_count": len(headers),
            "recognized": recognized,
            "unmapped": [h for h in headers if h not in mapped_cols],
            "missing_counts": {k: v for k, v in miss.items() if v > 0},
        }

    if features_path is not None:
        headers, nrows, sample, miss = _inspect_tabular(features_path)
        hset = set(headers)
        sec = {"file": str(features_path.resolve())}
        mapped_cols = set()
        if "trade_id" in hset:
            sec["id_col"] = "trade_id"
            mapped_cols.add("trade_id")
        else:
            unresolved.append("features.id_col")
        if "domain" in hset:
            sec["domain_col"] = "domain"
            mapped_cols.add("domain")
        if "feature_ts" in hset:
            sec["feature_ts_col"] = "feature_ts"
            mapped_cols.add("feature_ts")
            ts_fmt, ts_ambig = _detect_ts_ambiguity(sample, "feature_ts")
            if ts_fmt and not ts_ambig:
                sec["timestamp_format"] = ts_fmt
            else:
                unresolved.append("features.timestamp_format")
        else:
            unresolved.append("features.feature_ts_col_or_allow_unverified_causality")
        cand_feats = [h for h in headers if h not in mapped_cols]
        sec["feature_cols"] = cand_feats
        resolved["inputs"]["features"] = sec
        fp_items.append({"role": "features", "sha256": sha256_file(features_path)})
        inputs_summary["features"] = {
            "file": str(features_path),
            "row_count": nrows,
            "column_count": len(headers),
            "candidate_feature_cols": cand_feats,
            "missing_counts": {k: v for k, v in miss.items() if v > 0},
        }

    # Capabilities matrix
    conditional = ["M0a", "M0b", "M4", "M7"]
    missing_caps: dict[str, str] = {}
    if "exit_reason" in trade_headers:
        conditional.append("M5")
    else:
        missing_caps["M5"] = "trades.exit_reason_col"
    if ref_path is not None:
        conditional.append("M0c")
    else:
        missing_caps["M0c"] = "reference_trades"
    if bars_fine_path is not None or ("mae" in trade_headers and "mfe" in trade_headers):
        conditional.append("M1")
    else:
        missing_caps["M1"] = "ohlcv_fine_or_mae_mfe"
    if bars_fine_path is not None or bars_anchor_path is not None:
        conditional.append("M2")
    else:
        missing_caps["M2"] = "ohlcv_fine_or_ohlcv_anchor"
    if bars_anchor_path is not None:
        conditional.append("M3")
    else:
        missing_caps["M3"] = "ohlcv_anchor"
    if features_path is not None:
        conditional.append("M6")
    else:
        missing_caps["M6"] = "features"

    capabilities = {
        "conditional": sorted(conditional),
        "missing": missing_caps,
    }
    input_fp = build_dataset_hash(fp_items)

    return build_inspect_draft(
        tool="ethan-diagnose",
        resolved=resolved,
        unresolved=unresolved,
        inputs_summary=inputs_summary,
        capabilities=capabilities,
        input_fingerprint=input_fp,
    )


def resolve_draft_config(draft_path: Path) -> tuple[dict[str, Any], Path]:
    """Load a confirmed draft JSON, rejecting non-empty unresolved items or input file fingerprint drift."""
    if not draft_path.is_file():
        raise ConfigError(f"Draft file not found: {draft_path}", code="DRAFT_NOT_FOUND", field="draft")
    try:
        draft = json.loads(draft_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid draft JSON in {draft_path}: {exc}", code="INVALID_DRAFT_JSON") from exc
    if not isinstance(draft, dict) or draft.get("draft_version") != DRAFT_VERSION:
        raise ConfigError(
            f"Unsupported draft_version {draft.get('draft_version')!r}; expected {DRAFT_VERSION}",
            code="INVALID_DRAFT_VERSION",
        )
    unresolved = draft.get("unresolved")
    if unresolved:
        raise PreconditionError(
            f"Draft has {len(unresolved)} unresolved semantic field(s): {unresolved}. Resolve all items before running.",
            code="UNRESOLVED_DRAFT",
            field="unresolved",
            allowed=list(unresolved) if isinstance(unresolved, list) else None,
        )
    resolved_cfg = draft.get("resolved")
    if not isinstance(resolved_cfg, dict):
        raise ConfigError("Draft 'resolved' section must be an object", code="INVALID_DRAFT")

    # Verify input file fingerprint has not drifted since inspect
    expected_fp = draft.get("input_fingerprint")
    if expected_fp:
        fp_items: list[dict[str, Any]] = []
        base_dir = draft_path.parent
        for role, sec in sorted((resolved_cfg.get("inputs") or {}).items()):
            if isinstance(sec, dict) and isinstance(sec.get("file"), str):
                p = Path(sec["file"])
                if not p.is_absolute():
                    p = (base_dir / p).resolve()
                if not p.is_file():
                    raise ConfigError(f"Draft input file missing for {role}: {p}", code="INPUT_FILE_MISSING")
                fp_items.append({"role": role, "sha256": sha256_file(p)})
        actual_fp = build_dataset_hash(fp_items)
        if actual_fp != expected_fp:
            raise ConfigError(
                f"Input file fingerprint drift detected (expected {expected_fp}, got {actual_fp}); re-run inspect.",
                code="INPUT_FINGERPRINT_MISMATCH",
                field="input_fingerprint",
            )

    return validate_config_dict(resolved_cfg), draft_path.parent


def build_zero_toml_config(
    *,
    trades_path: Path,
    schema: str,
    return_unit: str | None,
    return_basis: str | None,
    timestamp_format: str | None,
    project_name: str | None = None,
    bars_fine_path: Path | None = None,
    bars_anchor_path: Path | None = None,
    ref_path: Path | None = None,
    features_path: Path | None = None,
    ts_convention: str | None = None,
    bar_seconds_fine: float | None = None,
    bar_seconds_anchor: float | None = None,
) -> tuple[dict[str, Any], Path]:
    """Build strict normalized config from zero-TOML CLI arguments via the single validate_config_dict funnel."""
    if schema != "closed-trades-v1":
        raise ConfigError(
            f"Unsupported --schema {schema!r}; expected 'closed-trades-v1'",
            code="INVALID_SCHEMA",
            field="schema",
            allowed=["closed-trades-v1"],
        )
    if not return_unit:
        raise ConfigError(
            "Zero-TOML strict mode requires --return-unit ('decimal' or 'percent')",
            code="AMBIGUOUS_RETURN_UNIT",
            field="inputs.trades.return_unit",
            allowed=["decimal", "percent"],
        )
    if not return_basis:
        raise ConfigError(
            "Zero-TOML strict mode requires --return-basis ('net', 'notional_net', 'margin_net', or 'unknown')",
            code="AMBIGUOUS_RETURN_BASIS",
            field="inputs.trades.return_basis",
            allowed=["net", "notional_net", "margin_net", "unknown"],
        )
    if not timestamp_format:
        raise ConfigError(
            "Zero-TOML strict mode requires --timestamp-format (e.g. 'iso8601-aware', 'unix-s', 'unix-ms')",
            code="AMBIGUOUS_TIMESTAMP_FORMAT",
            field="inputs.trades.timestamp_format",
            allowed=["iso8601-aware", "iso8601-naive-utc", "unix-s", "unix-ms", "unix-us", "unix-ns"],
        )

    t_resolved = trades_path.resolve()
    headers = set(read_headers(t_resolved)) if t_resolved.is_file() else set()

    trades_sec: dict[str, Any] = {
        "file": str(t_resolved),
        "return_unit": return_unit,
        "return_basis": return_basis,
        "timestamp_format": timestamp_format,
    }
    # Auto-wire standard closed-trades-v1 optional columns ONLY when exact standard header names exist
    for cfg_k, std_c in (
        ("domain_col", "domain"),
        ("rule_col", "rule"),
        ("exit_reason_col", "exit_reason"),
        ("tp_reached_col", "tp_reached"),
        ("stop_price_col", "stop_price"),
        ("exit_price_col", "exit_price"),
        ("mae_col", "mae"),
        ("mfe_col", "mfe"),
    ):
        if std_c in headers:
            trades_sec[cfg_k] = std_c

    inputs: dict[str, Any] = {"trades": trades_sec}

    if ref_path is not None:
        r_res = ref_path.resolve()
        r_headers = set(read_headers(r_res)) if r_res.is_file() else set()
        ref_sec: dict[str, Any] = {
            "file": str(r_res),
            "return_unit": return_unit,
            "return_basis": return_basis,
            "timestamp_format": timestamp_format,
        }
        for cfg_k, std_c in (("domain_col", "domain"), ("rule_col", "rule"), ("exit_reason_col", "exit_reason"), ("exit_price_col", "exit_price")):
            if std_c in r_headers:
                ref_sec[cfg_k] = std_c
        inputs["reference_trades"] = ref_sec

    for role, bpath, bsec in (
        ("ohlcv_fine", bars_fine_path, bar_seconds_fine),
        ("ohlcv_anchor", bars_anchor_path, bar_seconds_anchor),
    ):
        if bpath is None:
            continue
        if not ts_convention:
            raise ConfigError(
                f"Zero-TOML strict mode with {role} requires --ts-convention ('bar_open' or 'bar_close')",
                code="AMBIGUOUS_TS_CONVENTION",
                field=f"inputs.{role}.ts_convention",
                allowed=["bar_open", "bar_close"],
            )
        b_res = bpath.resolve()
        b_headers = set(read_headers(b_res)) if b_res.is_file() else set()
        sec: dict[str, Any] = {
            "file": str(b_res),
            "ts_convention": ts_convention,
            "timestamp_format": timestamp_format,
        }
        if bsec is not None:
            sec["bar_seconds"] = bsec
        if "domain" in b_headers:
            sec["domain_col"] = "domain"
        inputs[role] = sec

    if features_path is not None:
        f_res = features_path.resolve()
        f_headers = set(read_headers(f_res)) if f_res.is_file() else set()
        f_sec: dict[str, Any] = {"file": str(f_res), "timestamp_format": timestamp_format}
        if "domain" in f_headers:
            f_sec["domain_col"] = "domain"
        if "feature_ts" in f_headers:
            f_sec["feature_ts_col"] = "feature_ts"
        inputs["features"] = f_sec

    raw_cfg: dict[str, Any] = {
        "project": {"name": project_name or t_resolved.stem},
        "inputs": inputs,
    }
    return validate_config_dict(raw_cfg), t_resolved.parent
