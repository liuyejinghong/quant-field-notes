"""Structured dataset loaders for ethan-audit layers (L1-L6)."""

from __future__ import annotations

from array import array
from itertools import chain
from typing import Sequence
from dataclasses import dataclass
from datetime import date, datetime, timezone
import math
import hashlib
import heapq
import json
import struct
import re
from pathlib import Path
from typing import Any

from .records import (
    LoaderError,
    iter_records,
    read_headers,
    read_records,
    resolve_data_path,
    to_bool,
    to_float,
    to_optional_bool,
)

__all__ = [
    "FrictionStressData",
    "LoaderError",
    "ParamGridData",
    "PeriodReturnMatrix",
    "TradeCycleTable",
    "TransferData",
    "load_friction_stress",
    "load_param_grid",
    "load_period_returns",
    "load_trade_cycles",
    "load_transfer_matrix",
    "parse_period_sort_key",
    "read_headers",
    "read_records",
    "resolve_data_path",
    "to_log_return",
]

_CONVENTION_COLS = frozenset({"return_type", "return_unit"})
_PAIRING_POLICIES = frozenset({"strict", "intersection", "opportunity_union_zero"})


def to_log_return(val: float, return_type: str, context: str) -> float:
    if return_type == "log":
        return val
    if val <= -1.0:
        raise LoaderError(f"Simple return <= -1.0 ({val}) cannot convert to log-return ({context})")
    return math.log1p(val)


@dataclass(frozen=True)
class PeriodReturnMatrix:
    periods: list[str]
    baseline_name: str
    baseline_log: Sequence[float]
    trials_log: dict[str, Sequence[float]]
    return_type: str
    block_labels: list[str] | None
    group_labels: list[str] | None
    return_unit: str = "decimal"
    raw_return_quantiles: dict[str, float] | None = None
    log_return_quantiles: dict[str, float] | None = None
    standalone: bool = False


_YM_RE = re.compile(r"^(\d{4})-(\d{1,2})$")
_YQ_RE = re.compile(r"^(\d{4})-?[Qq]([1-4])$")
_YH_RE = re.compile(r"^(\d{4})-?[Hh]([1-2])$")
_YW_RE = re.compile(r"^(\d{4})-?[Ww](\d{1,2})$")
_YD_RE = re.compile(r"^(\d{4})-?[Dd](\d{1,3})$")
_NUM_RE = re.compile(r"^[+-]?\d+(?:\.\d+)?$")


def parse_period_sort_key(label: str) -> tuple[str, Any]:
    """Parse a period label into a host-timezone-independent comparable (kind, key) tuple."""
    text = str(label).strip()
    if not text:
        raise LoaderError("Empty period label cannot be ordered chronologically")
    if len(text) == 10 and text[4:5] == "-" and text[7:8] == "-":
        try:
            d = date.fromisoformat(text)
            return ("date", (d.year, d.month, d.day))
        except ValueError:
            pass
    if "T" in text or "t" in text or (" " in text and ":" in text):
        iso_cand = text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text
        try:
            dt = datetime.fromisoformat(iso_cand)
            if dt.tzinfo is not None:
                return ("datetime_utc", dt.astimezone(timezone.utc).timestamp())
            return ("datetime_naive", dt.replace(tzinfo=timezone.utc).timestamp())
        except ValueError:
            pass
    m = _YM_RE.match(text)
    if m:
        yr, mo = int(m.group(1)), int(m.group(2))
        if 1 <= mo <= 12:
            return ("ym", (yr, mo))
    m = _YQ_RE.match(text)
    if m:
        return ("yq", (int(m.group(1)), int(m.group(2))))
    m = _YH_RE.match(text)
    if m:
        return ("yh", (int(m.group(1)), int(m.group(2))))
    m = _YW_RE.match(text)
    if m:
        wk = int(m.group(2))
        if 1 <= wk <= 53:
            return ("yw", (int(m.group(1)), wk))
    m = _YD_RE.match(text)
    if m:
        day = int(m.group(2))
        if 1 <= day <= 366:
            return ("yd", (int(m.group(1)), day))
    if _NUM_RE.match(text):
        return ("numeric", float(text))
    raise LoaderError(
        f"Unorderable period label {label!r}; expected ISO date/datetime, YYYY-MM, "
        "YYYY-Qn, YYYY-Hn, YYYY-Wnn, YYYY-Dnnn, or numeric index"
    )


def _validate_monotonic_periods(periods: list[str], path: Path) -> None:
    if not periods:
        return
    prev_kind, prev_key = parse_period_sort_key(periods[0])
    prev_raw = periods[0]
    for idx, p in enumerate(periods[1:], start=1):
        kind, key = parse_period_sort_key(p)
        if kind != prev_kind:
            raise LoaderError(
                f"Mixed period formats in {path}: {prev_raw!r} ({prev_kind}) vs {p!r} ({kind}) at row {idx}"
            )
        if key <= prev_key:
            raise LoaderError(
                f"Periods must be strictly ascending in {path}: {p!r} appears after {prev_raw!r} at row {idx}"
            )
        prev_key = key
        prev_raw = p


def _validate_contiguous_blocks(blocks: list[str] | None, path: Path) -> None:
    if not blocks:
        return
    closed: set[str] = set()
    cur = blocks[0]
    for idx, lbl in enumerate(blocks[1:], start=1):
        if lbl != cur:
            if lbl in closed:
                raise LoaderError(
                    f"Non-contiguous block_col label {lbl!r} reappears at row {idx} in {path}"
                )
            closed.add(cur)
            cur = lbl


def _nonempty_rows(path: Path, error: str):
    rows = iter_records(path)
    first = next(rows, None)
    if first is None:
        raise LoaderError(error)
    return chain((first,), rows)


def _return_quantiles(values, scale, return_type):
    # Both transforms are monotone. Transform order statistics before interpolation.
    n = len(values)
    positions = {key: p * (n - 1) for key, p in (
        ("min", 0), ("p05", .05), ("p50", .5), ("p95", .95), ("max", 1))}
    wanted = {min(int(pos) + d, n - 1) for pos in positions.values() for d in (0, 1)}
    # One stable external-style sort, entirely in RAM. Avoid n boxed Python floats.
    size = 32768
    chunks = [array("d", sorted(values[i:i + size])) for i in range(0, n, size)]
    ordered = {i: v for i, v in enumerate(heapq.merge(*chunks)) if i in wanted}
    raw, log = {}, {}
    for key, pos in positions.items():
        lo = int(pos)
        frac = pos - lo
        a, b = ordered[lo], ordered[min(lo + 1, n - 1)]
        raw[key] = round(a + frac * (b - a), 6)
        x, y = (to_log_return(v * scale, return_type, key) for v in (a, b))
        log[key] = round(x + frac * (y - x), 6)
    return {"raw_return_quantiles": raw, "log_return_quantiles": log}


def _check_row_convention(
    row: dict[str, Any],
    *,
    expected_type: str | None,
    expected_unit: str | None,
    row_idx: int,
    path: Path,
) -> None:
    if expected_type is not None and "return_type" in row:
        raw_rt = row["return_type"]
        if raw_rt is not None and str(raw_rt).strip() != "":
            got = str(raw_rt).strip().lower()
            if got != expected_type:
                raise LoaderError(
                    f"Return type conflict at row {row_idx} in {path}: "
                    f"data declares {got!r}, config specifies {expected_type!r}"
                )
    if expected_unit is not None and "return_unit" in row:
        raw_ru = row["return_unit"]
        if raw_ru is not None and str(raw_ru).strip() != "":
            got = str(raw_ru).strip().lower()
            if got != expected_unit:
                raise LoaderError(
                    f"Return unit conflict at row {row_idx} in {path}: "
                    f"data declares {got!r}, config specifies {expected_unit!r}"
                )


def _require_nonempty_str(row: dict[str, Any], col: str, row_idx: int, path: Path) -> str:
    if col not in row:
        raise LoaderError(f"Missing column {col!r} at row {row_idx} in {path}")
    raw = row[col]
    if raw is None or isinstance(raw, bool):
        raise LoaderError(f"Missing or invalid string value for {col!r} at row {row_idx} in {path}")
    text = str(raw).strip()
    if not text:
        raise LoaderError(f"Empty value for {col!r} at row {row_idx} in {path}")
    return text


def _validate_explicit_trial_cols(
    raw_trial_cols: Any,
    *,
    baseline_col: str,
    meta_cols: set[str],
    path: Path,
) -> list[str]:
    if not isinstance(raw_trial_cols, list) or not raw_trial_cols:
        raise LoaderError(f"Explicit trial_cols must be a non-empty list of strings ({path})")
    seen: set[str] = set()
    cleaned: list[str] = []
    for col in raw_trial_cols:
        if not isinstance(col, str) or not col.strip():
            raise LoaderError(f"trial_cols contains invalid/empty column name {col!r} ({path})")
        if col in seen:
            raise LoaderError(f"Duplicate column {col!r} in trial_cols ({path})")
        if col == baseline_col:
            raise LoaderError(f"trial_cols cannot include baseline_col {baseline_col!r} ({path})")
        if col in meta_cols:
            raise LoaderError(f"trial_cols cannot include metadata column {col!r} ({path})")
        seen.add(col)
        cleaned.append(col)
    return cleaned


@dataclass(frozen=True)
class TradeCycleTable:
    trade_ids: list[str]
    baseline_1x: list[float]
    candidate_1x: list[float]
    baseline_eq: list[float]
    candidate_eq: list[float]
    periods: list[str] | None
    inner_shared: int
    cand_only: int
    base_only: int
    pairing_policy: str = "strict"


@dataclass(frozen=True)
class ParamGridData:
    param_cols: list[str]
    metric_col: str
    rows: list[dict[str, float]]
    baseline_metric: float | None
    candidate_params: dict[str, float] | None


@dataclass(frozen=True)
class FrictionStressData:
    rows: list[dict[str, Any]]


@dataclass(frozen=True)
class TransferData:
    rows: list[dict[str, Any]]


def load_period_returns(spec: dict[str, Any], base_dir: Path) -> PeriodReturnMatrix:
    """Load wide or long period-return matrix for baseline + trial pool."""
    path = resolve_data_path(spec["file"], base_dir)
    headers = read_headers(path)
    rows = _nonempty_rows(path, f"Period returns file is empty: {path}")

    fmt = spec.get("format", "wide")
    return_type = spec.get("return_type", "log")
    if return_type not in ("log", "simple"):
        raise LoaderError(f"Unsupported return_type {return_type!r}; expected 'log' or 'simple'")
    return_unit = spec.get("return_unit", "decimal")
    if return_unit not in ("decimal", "percent"):
        raise LoaderError(f"Unsupported return_unit {return_unit!r}; expected 'decimal' or 'percent'")
    scale = 0.01 if return_unit == "percent" else 1.0
    period_col = spec.get("period_col", "period")
    standalone = spec.get("standalone", False)
    baseline_col = "" if standalone else spec.get("baseline_col", "baseline")
    block_col = spec.get("block_col")
    group_col = spec.get("group_col")

    if fmt == "wide":
        if period_col not in headers:
            raise LoaderError(f"Missing period_col {period_col!r} in {path}")
        if not standalone and baseline_col not in headers:
            raise LoaderError(f"Missing baseline_col {baseline_col!r} in {path}")
        meta_cols = {period_col, baseline_col, *_CONVENTION_COLS}
        if block_col:
            if block_col not in headers:
                raise LoaderError(f"Missing block_col {block_col!r} in {path}")
            meta_cols.add(block_col)
        if group_col:
            if group_col not in headers:
                raise LoaderError(f"Missing group_col {group_col!r} in {path}")
            meta_cols.add(group_col)

        if "trial_cols" in spec and spec["trial_cols"] is not None:
            trial_cols = _validate_explicit_trial_cols(
                spec["trial_cols"], baseline_col=baseline_col, meta_cols=meta_cols, path=path
            )
        else:
            trial_cols = [c for c in headers if c not in meta_cols]
        for col in trial_cols:
            if col not in headers:
                raise LoaderError(f"Missing trial column {col!r} in {path}")
        if not trial_cols:
            raise LoaderError(f"No trial columns found in {path}")

        periods: list[str] = []
        seen_periods: set[str] = set()
        base_log = array("d")
        trials_log = {c: array("d") for c in trial_cols}
        raw_vals = array("d")
        blocks: list[str] | None = [] if block_col else None
        groups: list[str] | None = [] if group_col else None

        for idx, row in enumerate(rows):
            _check_row_convention(
                row, expected_type=return_type, expected_unit=return_unit, row_idx=idx, path=path
            )
            p = _require_nonempty_str(row, period_col, idx, path)
            if p in seen_periods:
                raise LoaderError(f"Duplicate period {p!r} at row {idx} in {path}")
            seen_periods.add(p)
            periods.append(p)
            if not standalone:
                if baseline_col not in row:
                    raise LoaderError(f"Missing baseline_col {baseline_col!r} at row {idx} in {path}")
                b_raw = to_float(row[baseline_col], baseline_col, idx)
                b_log = to_log_return(b_raw * scale, return_type, f"{baseline_col}[{idx}]")
                raw_vals.append(b_raw)
                base_log.append(b_log)
            for col in trial_cols:
                if col not in row:
                    raise LoaderError(f"Missing trial column {col!r} at row {idx} in {path}")
                t_raw = to_float(row[col], col, idx)
                t_log = to_log_return(t_raw * scale, return_type, f"{col}[{idx}]")
                raw_vals.append(t_raw)
                trials_log[col].append(t_log)
            if blocks is not None and block_col:
                blocks.append(_require_nonempty_str(row, block_col, idx, path))
            if groups is not None and group_col:
                groups.append(_require_nonempty_str(row, group_col, idx, path))

        _validate_monotonic_periods(periods, path)
        _validate_contiguous_blocks(blocks, path)

        n_periods = len(periods)
        if (not standalone and len(base_log) != n_periods) or any(len(s) != n_periods for s in trials_log.values()):
            raise LoaderError(f"Internal alignment mismatch while loading {path}")

        del seen_periods
        return PeriodReturnMatrix(
            periods=periods,
            baseline_name=baseline_col,
            baseline_log=base_log,
            trials_log=trials_log,
            return_type=return_type,
            block_labels=blocks,
            group_labels=groups,
            return_unit=return_unit,
            standalone=standalone,
            **_return_quantiles(raw_vals, scale, return_type),
        )

    if fmt == "long":
        variant_col = spec.get("variant_col", "variant")
        return_col = spec.get("return_col", "return")
        meta_cols_long = {period_col, variant_col, return_col, *_CONVENTION_COLS}
        if block_col:
            if block_col not in headers:
                raise LoaderError(f"Missing block_col {block_col!r} in {path}")
            meta_cols_long.add(block_col)
        if group_col:
            if group_col not in headers:
                raise LoaderError(f"Missing group_col {group_col!r} in {path}")
            meta_cols_long.add(group_col)

        explicit_trials: list[str] | None = None
        if "trial_cols" in spec and spec["trial_cols"] is not None:
            explicit_trials = _validate_explicit_trial_cols(
                spec["trial_cols"], baseline_col=baseline_col, meta_cols=meta_cols_long, path=path
            )

        periods_order: list[str] = []
        period_seen: set[str] = set()
        variants_order: list[str] = []
        variant_seen: set[str] = set()
        grid: dict[tuple[str, str], float] = {}
        raw_vals_long = array("d")
        block_map: dict[str, str] = {}
        group_map: dict[str, str] = {}

        for idx, row in enumerate(rows):
            _check_row_convention(
                row, expected_type=return_type, expected_unit=return_unit, row_idx=idx, path=path
            )
            p = _require_nonempty_str(row, period_col, idx, path)
            v = _require_nonempty_str(row, variant_col, idx, path)
            if return_col not in row:
                raise LoaderError(f"Missing column {return_col!r} at row {idx} in {path}")
            raw_v = to_float(row[return_col], return_col, idx)
            val = to_log_return(raw_v * scale, return_type, f"{v}@{p}")
            raw_vals_long.append(raw_v)
            if p not in period_seen:
                period_seen.add(p)
                periods_order.append(p)
            if v not in variant_seen:
                variant_seen.add(v)
                variants_order.append(v)
            if (p, v) in grid:
                raise LoaderError(f"Duplicate (period, variant)=({p!r}, {v!r}) at row {idx} in {path}")
            grid[(p, v)] = val
            if block_col:
                b_lbl = _require_nonempty_str(row, block_col, idx, path)
                if p in block_map and block_map[p] != b_lbl:
                    raise LoaderError(f"Conflicting block_col values for period {p!r} in {path}")
                block_map[p] = b_lbl
            if group_col:
                g_lbl = _require_nonempty_str(row, group_col, idx, path)
                if p in group_map and group_map[p] != g_lbl:
                    raise LoaderError(f"Conflicting group_col values for period {p!r} in {path}")
                group_map[p] = g_lbl

        _validate_monotonic_periods(periods_order, path)
        if not standalone and baseline_col not in variant_seen:
            raise LoaderError(f"Baseline variant {baseline_col!r} not found in long table {path}")
        trial_names = (
            explicit_trials
            if explicit_trials is not None
            else [v for v in variants_order if v != baseline_col]
        )
        if not trial_names:
            raise LoaderError(f"No non-baseline trial variants found in long table {path}")

        base_log = array("d")
        trials_log = {t: array("d") for t in trial_names}
        for p in periods_order:
            if not standalone and (p, baseline_col) not in grid:
                raise LoaderError(f"Missing baseline return for period {p!r} in {path}")
            if not standalone:
                base_log.append(grid[(p, baseline_col)])
            for t in trial_names:
                if (p, t) not in grid:
                    raise LoaderError(f"Missing return for variant {t!r} at period {p!r} in {path}")
                trials_log[t].append(grid[(p, t)])

        n_periods = len(periods_order)
        if (not standalone and len(base_log) != n_periods) or any(len(s) != n_periods for s in trials_log.values()):
            raise LoaderError(f"Internal alignment mismatch while loading {path}")

        blocks_long = [block_map[p] for p in periods_order] if block_col else None
        _validate_contiguous_blocks(blocks_long, path)
        groups_long = [group_map[p] for p in periods_order] if group_col else None

        del grid, period_seen
        return PeriodReturnMatrix(
            periods=periods_order,
            baseline_name=baseline_col,
            baseline_log=base_log,
            trials_log=trials_log,
            return_type=return_type,
            block_labels=blocks_long,
            group_labels=groups_long,
            return_unit=return_unit,
            standalone=standalone,
            **_return_quantiles(raw_vals_long, scale, return_type),
        )

    raise LoaderError(f"Unsupported period_returns format {fmt!r}; expected 'wide' or 'long'")


def load_trial_ledger(spec: dict, base_dir: Path, matrix: PeriodReturnMatrix) -> dict:
    """Hash canonical, aligned log decimals. Never mix windows or unverified hashes."""
    path = resolve_data_path(spec["file"], base_dir)
    if path.suffix.lower() != ".jsonl":
        raise LoaderError("trial_ledger must be JSONL")
    def fingerprint(values):
        h = hashlib.sha256()
        for value in values:
            h.update(struct.pack(">d", value or 0.0))
        return h.hexdigest()

    def read_trial(line, lineno):
        try:
            row = json.loads(line)
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise LoaderError(f"Invalid trial_ledger JSONL at line {lineno}") from exc
        if not isinstance(row, dict) or row.get("periods") != matrix.periods:
            raise LoaderError(f"trial_ledger row {lineno}: incompatible periods")
        kind, unit = row.get("return_type"), row.get("return_unit")
        if kind not in ("simple", "log") or unit not in ("decimal", "percent"):
            raise LoaderError(f"trial_ledger row {lineno}: invalid return_type/return_unit")
        values = row.get("returns")
        if not isinstance(values, list) or len(values) != len(matrix.periods):
            raise LoaderError(f"trial_ledger row {lineno}: invalid returns vector")
        scale = .01 if unit == "percent" else 1.
        logs = array("d", (to_log_return(to_float(v, "returns", lineno) * scale, kind, "trial_ledger")
                            for v in values))
        digest = fingerprint(logs)
        if "sha256" in row and row["sha256"] != digest:
            raise LoaderError(f"trial_ledger row {lineno}: return fingerprint mismatch")
        return logs, digest, (kind, unit)

    # Percent and log conversions may round by a few ULPs. Index by the
    # largest magnitude's binary64 rank, then verify every period. Only
    # cross-convention matches get this tolerance. Never round signed hashes.
    def peak_rank(values):
        return struct.unpack(">Q", struct.pack(">d", max(map(abs, values), default=0.)))[0]

    seen = set()
    by_peak = {}
    for name, col in matrix.trials_log.items():
        digest = fingerprint(col)
        if digest not in seen:
            by_peak.setdefault(peak_rank(col), []).append(((matrix.return_type, matrix.return_unit), name))
            seen.add(digest)
    pool = total = len(seen)

    def duplicate(handle, logs, convention, peak):
        for key in range(peak - 4, peak + 5):
            for prior, source in by_peak.get(key, ()):
                if prior == convention:
                    continue
                if isinstance(source, tuple):
                    offset, lineno = source
                    handle.seek(offset)
                    other = read_trial(handle.readline(), lineno)[0]
                else:
                    other = matrix.trials_log[source]
                if all(abs(a-b) <= 4 * min(math.ulp(a), math.ulp(b)) for a, b in zip(logs, other)):
                    return True
        return False

    # Retain only offsets for historical trials, not a second in-memory matrix.
    rows = 0
    with path.open("rb") as stream, path.open("rb") as lookup:
        offset = 0
        for lineno, line in enumerate(stream, 1):
            start, offset = offset, offset + len(line)
            if not line.strip():
                continue
            rows += 1
            logs, digest, convention = read_trial(line, lineno)
            if digest in seen:
                continue
            seen.add(digest)
            peak = peak_rank(logs)
            if not duplicate(lookup, logs, convention, peak):
                by_peak.setdefault(peak, []).append((convention, (start, lineno)))
                total += 1
    if not rows:
        raise LoaderError("Empty trial_ledger")
    return {"rows": rows, "pool_unique": pool, "new_unique": total - pool,
            "N_total": total, "duplicate_rows": rows + pool - total}


def load_trade_cycles(spec: dict[str, Any], base_dir: Path) -> TradeCycleTable:
    """Load per-trade cycle returns from a paired table or two per-variant files."""
    return_unit = spec.get("return_unit", "decimal")
    if return_unit not in ("decimal", "percent"):
        raise LoaderError(f"Unsupported return_unit {return_unit!r}; expected 'decimal' or 'percent'")
    scale = 0.01 if return_unit == "percent" else 1.0
    explicit_id_col = "id_col" in spec and spec["id_col"] is not None
    id_col = spec.get("id_col", "trade_id")
    period_col = spec.get("period_col")
    pairing_policy = spec.get("pairing_policy", "strict")
    if pairing_policy not in _PAIRING_POLICIES:
        raise LoaderError(
            f"Unsupported pairing_policy {pairing_policy!r}; expected one of {sorted(_PAIRING_POLICIES)}"
        )

    if "file" in spec:
        path = resolve_data_path(spec["file"], base_dir)
        headers = read_headers(path)
        rows = _nonempty_rows(path, f"Trade cycles file is empty: {path}")
        b_col = spec.get("baseline_col", "baseline_ret")
        c_col = spec.get("candidate_col", "candidate_ret")
        b_eq_col = spec.get("baseline_equity_col")
        c_eq_col = spec.get("candidate_equity_col")

        if explicit_id_col and id_col not in headers:
            raise LoaderError(f"Explicitly configured id_col {id_col!r} not found in {path}")
        if b_col not in headers:
            raise LoaderError(f"Missing baseline_col {b_col!r} in {path}")
        if c_col not in headers:
            raise LoaderError(f"Missing candidate_col {c_col!r} in {path}")
        if b_eq_col is not None and b_eq_col not in headers:
            raise LoaderError(
                f"Explicitly configured baseline_equity_col {b_eq_col!r} not found in {path}"
            )
        if c_eq_col is not None and c_eq_col not in headers:
            raise LoaderError(
                f"Explicitly configured candidate_equity_col {c_eq_col!r} not found in {path}"
            )
        if period_col is not None and period_col not in headers:
            raise LoaderError(f"Explicitly configured period_col {period_col!r} not found in {path}")

        use_id_col = explicit_id_col or (id_col in headers)
        ids, b1x, c1x, beq, ceq = [], [], [], [], []
        seen_ids: set[str] = set()
        periods: list[str] | None = [] if period_col else None
        for idx, row in enumerate(rows):
            _check_row_convention(
                row, expected_type="simple", expected_unit=return_unit, row_idx=idx, path=path
            )
            if use_id_col:
                tid = _require_nonempty_str(row, id_col, idx, path)
                if tid in seen_ids:
                    raise LoaderError(f"Duplicate trade_id {tid!r} at row {idx} in {path}")
                seen_ids.add(tid)
            else:
                tid = str(idx)
            ids.append(tid)
            if b_col not in row:
                raise LoaderError(f"Missing baseline_col {b_col!r} at row {idx} in {path}")
            if c_col not in row:
                raise LoaderError(f"Missing candidate_col {c_col!r} at row {idx} in {path}")
            bv = to_float(row[b_col], b_col, idx) * scale
            cv = to_float(row[c_col], c_col, idx) * scale
            b1x.append(bv)
            c1x.append(cv)
            if b_eq_col is not None:
                if b_eq_col not in row:
                    raise LoaderError(
                        f"Missing baseline_equity_col {b_eq_col!r} at row {idx} in {path}"
                    )
                beq.append(to_float(row[b_eq_col], b_eq_col, idx) * scale)
            else:
                beq.append(bv)
            if c_eq_col is not None:
                if c_eq_col not in row:
                    raise LoaderError(
                        f"Missing candidate_equity_col {c_eq_col!r} at row {idx} in {path}"
                    )
                ceq.append(to_float(row[c_eq_col], c_eq_col, idx) * scale)
            else:
                ceq.append(cv)
            if periods is not None and period_col:
                periods.append(_require_nonempty_str(row, period_col, idx, path))
        return TradeCycleTable(ids, b1x, c1x, beq, ceq, periods, len(ids), 0, 0, pairing_policy)

    b_path = resolve_data_path(spec["baseline_file"], base_dir)
    c_path = resolve_data_path(spec["candidate_file"], base_dir)
    ret_col = spec.get("return_col", "return")
    eq_col = spec.get("equity_return_col")

    def _index_file(path: Path) -> tuple[dict[str, tuple[float, float]], dict[str, str]]:
        headers = read_headers(path)
        recs = _nonempty_rows(path, f"Trade cycles file is empty: {path}")
        if id_col not in headers:
            raise LoaderError(f"Missing id_col {id_col!r} in {path}")
        if ret_col not in headers:
            raise LoaderError(f"Missing return_col {ret_col!r} in {path}")
        if eq_col is not None and eq_col not in headers:
            raise LoaderError(f"Explicitly configured equity_return_col {eq_col!r} not found in {path}")
        if period_col is not None and period_col not in headers:
            raise LoaderError(f"Explicitly configured period_col {period_col!r} not found in {path}")
        out: dict[str, tuple[float, float]] = {}
        pmap: dict[str, str] = {}
        for idx, row in enumerate(recs):
            _check_row_convention(
                row, expected_type="simple", expected_unit=return_unit, row_idx=idx, path=path
            )
            tid = _require_nonempty_str(row, id_col, idx, path)
            if tid in out:
                raise LoaderError(f"Duplicate trade_id {tid!r} at row {idx} in {path}")
            if ret_col not in row:
                raise LoaderError(f"Missing return_col {ret_col!r} at row {idx} in {path}")
            r1 = to_float(row[ret_col], ret_col, idx) * scale
            if eq_col is not None:
                if eq_col not in row:
                    raise LoaderError(f"Missing equity_return_col {eq_col!r} at row {idx} in {path}")
                re_val = to_float(row[eq_col], eq_col, idx) * scale
            else:
                re_val = r1
            out[tid] = (r1, re_val)
            if period_col is not None:
                pmap[tid] = _require_nonempty_str(row, period_col, idx, path)
        return out, pmap

    b_map, b_pmap = _index_file(b_path)
    c_map, c_pmap = _index_file(c_path)
    b_ids = set(b_map)
    c_ids = set(c_map)
    shared_ids = sorted(b_ids & c_ids)
    cand_only_count = len(c_ids - b_ids)
    base_only_count = len(b_ids - c_ids)
    inner_shared_count = len(shared_ids)

    if period_col is not None:
        for tid in shared_ids:
            if b_pmap[tid] != c_pmap[tid]:
                raise LoaderError(
                    f"Conflicting period for shared trade_id {tid!r}: "
                    f"baseline={b_pmap[tid]!r} vs candidate={c_pmap[tid]!r}"
                )

    if pairing_policy == "strict":
        if cand_only_count > 0 or base_only_count > 0:
            raise LoaderError(
                f"Trade ID mismatch under pairing_policy='strict': "
                f"shared={inner_shared_count}, cand_only={cand_only_count}, base_only={base_only_count}. "
                "Align trade IDs or explicitly set pairing_policy='intersection' or 'opportunity_union_zero'."
            )
        selected_ids = shared_ids
        if not selected_ids:
            raise LoaderError("No trades found across baseline_file and candidate_file")
    elif pairing_policy == "intersection":
        selected_ids = shared_ids
    else:  # opportunity_union_zero
        selected_ids = sorted(b_ids | c_ids)
        if not selected_ids:
            raise LoaderError("No trades found across baseline_file and candidate_file")

    b1x, c1x, beq, ceq = [], [], [], []
    periods_list: list[str] | None = [] if period_col else None
    for tid in selected_ids:
        bv, bve = b_map.get(tid, (0.0, 0.0))
        cv, cve = c_map.get(tid, (0.0, 0.0))
        b1x.append(bv)
        c1x.append(cv)
        beq.append(bve)
        ceq.append(cve)
        if periods_list is not None:
            periods_list.append(c_pmap[tid] if tid in c_pmap else b_pmap[tid])

    return TradeCycleTable(
        trade_ids=selected_ids,
        baseline_1x=b1x,
        candidate_1x=c1x,
        baseline_eq=beq,
        candidate_eq=ceq,
        periods=periods_list,
        inner_shared=inner_shared_count,
        cand_only=cand_only_count,
        base_only=base_only_count,
        pairing_policy=pairing_policy,
    )


def load_param_grid(spec: dict[str, Any], base_dir: Path) -> ParamGridData:
    """Load 1D/2D+ parameter grid table for Layer 5 plateau and cliff checks."""
    path = resolve_data_path(spec["file"], base_dir)
    rows = _nonempty_rows(path, f"Parameter grid file is empty: {path}")
    param_cols = list(spec["param_cols"])
    if not param_cols or len(set(param_cols)) != len(param_cols):
        raise LoaderError(f"param_cols must be a non-empty list without duplicates ({path})")
    metric_col = spec.get("metric_col", "metric")
    if metric_col in param_cols:
        raise LoaderError(f"metric_col {metric_col!r} cannot also appear in param_cols ({path})")

    parsed: list[dict[str, float]] = []
    seen_coords: set[tuple[float, ...]] = set()
    for idx, row in enumerate(rows):
        entry: dict[str, float] = {}
        for col in param_cols:
            if col not in row:
                raise LoaderError(f"Missing parameter column {col!r} in {path}")
            entry[col] = to_float(row[col], col, idx)
        coord = tuple(entry[col] for col in param_cols)
        if coord in seen_coords:
            raise LoaderError(
                f"Duplicate parameter coordinates {dict(zip(param_cols, coord, strict=True))} "
                f"at row {idx} in {path}"
            )
        seen_coords.add(coord)
        if metric_col not in row:
            raise LoaderError(f"Missing metric column {metric_col!r} in {path}")
        entry[metric_col] = to_float(row[metric_col], metric_col, idx)
        parsed.append(entry)

    cand_params: dict[str, float] | None = None
    if spec.get("candidate_params") is not None:
        cand_params = {
            k: to_float(v, f"candidate_params.{k}", 0) for k, v in spec["candidate_params"].items()
        }
    base_metric = (
        to_float(spec["baseline_metric"], "baseline_metric", 0)
        if spec.get("baseline_metric") is not None
        else None
    )
    return ParamGridData(param_cols, metric_col, parsed, base_metric, cand_params)


def load_friction_stress(spec: dict[str, Any], base_dir: Path) -> FrictionStressData:
    """Load execution friction / cost stress perturbation table."""
    path = resolve_data_path(spec["file"], base_dir)
    headers = read_headers(path)
    rows = _nonempty_rows(path, f"Friction stress file is empty: {path}")
    mult_col = spec.get("multiplier_col", "multiplier")
    metric_col = spec.get("metric_col", "metric")
    base_col = spec.get("baseline_metric_col")
    bps_col = spec.get("extra_bps_col")
    label_col = spec.get("label_col")

    if mult_col not in headers or metric_col not in headers:
        raise LoaderError(f"Friction file {path} missing {mult_col!r} or {metric_col!r}")
    if base_col is not None and base_col not in headers:
        raise LoaderError(f"Explicitly configured baseline_metric_col {base_col!r} not found in {path}")
    if bps_col is not None and bps_col not in headers:
        raise LoaderError(f"Explicitly configured extra_bps_col {bps_col!r} not found in {path}")
    if label_col is not None and label_col not in headers:
        raise LoaderError(f"Explicitly configured label_col {label_col!r} not found in {path}")

    parsed: list[dict[str, Any]] = []
    seen_mults: set[float] = set()
    for idx, row in enumerate(rows):
        if mult_col not in row or metric_col not in row:
            raise LoaderError(f"Friction row {idx} missing {mult_col!r} or {metric_col!r}")
        mult = to_float(row[mult_col], mult_col, idx)
        if mult <= 0.0:
            raise LoaderError(
                f"Friction multiplier must be strictly positive, got {mult!r} at row {idx} in {path}"
            )
        mult_key = round(mult, 9)
        if mult_key in seen_mults:
            raise LoaderError(f"Duplicate friction multiplier {mult!r} at row {idx} in {path}")
        seen_mults.add(mult_key)
        item: dict[str, Any] = {
            "multiplier": mult,
            "metric": to_float(row[metric_col], metric_col, idx),
        }
        if base_col is not None:
            if base_col not in row:
                raise LoaderError(f"Missing baseline_metric_col {base_col!r} at row {idx} in {path}")
            if row[base_col] != "" and row[base_col] is not None:
                item["baseline_metric"] = to_float(row[base_col], base_col, idx)
        if bps_col is not None:
            if bps_col not in row:
                raise LoaderError(f"Missing extra_bps_col {bps_col!r} at row {idx} in {path}")
            if row[bps_col] != "" and row[bps_col] is not None:
                item["extra_bps"] = to_float(row[bps_col], bps_col, idx)
        if label_col is not None:
            if label_col not in row:
                raise LoaderError(f"Missing label_col {label_col!r} at row {idx} in {path}")
            item["label"] = str(row[label_col])
        parsed.append(item)
    parsed.sort(key=lambda r: r["multiplier"])
    return FrictionStressData(parsed)


def load_transfer_matrix(spec: dict[str, Any], base_dir: Path) -> TransferData:
    """Load untouched cross-domain / cross-asset transferability table."""
    path = resolve_data_path(spec["file"], base_dir)
    headers = read_headers(path)
    rows = _nonempty_rows(path, f"Transfer matrix file is empty: {path}")
    domain_col = spec.get("domain_col", "domain")
    cand_col = spec.get("candidate_col", "candidate_metric")
    base_col = spec.get("baseline_col")
    src_col = spec.get("is_source_col")
    untouched_col = spec.get("untouched_col")
    source_domain = spec.get("source_domain")

    if domain_col not in headers or cand_col not in headers:
        raise LoaderError(f"Transfer file {path} missing {domain_col!r} or {cand_col!r}")
    if base_col is not None and base_col not in headers:
        raise LoaderError(f"Explicitly configured baseline_col {base_col!r} not found in {path}")
    if src_col is not None and source_domain is None and src_col not in headers:
        raise LoaderError(f"Explicitly configured is_source_col {src_col!r} not found in {path}")
    if untouched_col is not None and untouched_col not in headers:
        raise LoaderError(f"Explicitly configured untouched_col {untouched_col!r} not found in {path}")

    parsed: list[dict[str, Any]] = []
    seen_domains: set[str] = set()
    for idx, row in enumerate(rows):
        if domain_col not in row or cand_col not in row:
            raise LoaderError(f"Transfer row {idx} missing {domain_col!r} or {cand_col!r}")
        domain = _require_nonempty_str(row, domain_col, idx, path)
        if domain in seen_domains:
            raise LoaderError(f"Duplicate domain {domain!r} at row {idx} in {path}")
        seen_domains.add(domain)
        if source_domain is not None:
            is_src = domain == source_domain
        elif src_col is not None:
            if src_col not in row:
                raise LoaderError(f"Missing is_source_col {src_col!r} at row {idx} in {path}")
            is_src = to_bool(row[src_col], False)
        else:
            is_src = False

        if untouched_col is not None:
            untouched: bool | None = to_optional_bool(row.get(untouched_col))
        else:
            untouched = False if is_src else None
        item: dict[str, Any] = {
            "domain": domain,
            "candidate_metric": to_float(row[cand_col], cand_col, idx),
            "is_source": is_src,
            "untouched": untouched,
        }
        if base_col is not None and base_col in row and row[base_col] != "" and row[base_col] is not None:
            item["baseline_metric"] = to_float(row[base_col], base_col, idx)
        parsed.append(item)
    return TransferData(parsed)
