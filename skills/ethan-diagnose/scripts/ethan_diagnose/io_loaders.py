"""Schema-validated loaders for trades, reference trades, columnar OHLCV bars, and causal pre-entry features."""

from __future__ import annotations

import csv
import math
from array import array
from dataclasses import dataclass, field
from itertools import chain
from pathlib import Path
from typing import Any, Sequence

from .records import (
    LoaderError,
    _validate_csv_headers,
    iter_records,
    read_headers,
    resolve_data_path,
    to_bool,
    to_float,
    to_optional_float,
)
from .time_utils import NS_PER_SEC, parse_side, parse_timestamp_ns, sec_to_ns

VALID_RETURN_BASES = ("notional_net", "margin_net", "unknown")
VALID_TIMESTAMP_FORMATS = ("auto", "iso8601-aware", "iso8601-naive-utc", "unix-s", "unix-ms", "unix-us", "unix-ns")

BUILTIN_FILTER_FIELDS = frozenset({"trade_id", "domain", "rule", "exit_reason", "side"})
OUTCOME_COL_NAMES = frozenset(
    {
        "return",
        "ret",
        "net_ret",
        "net_return",
        "gross_ret",
        "gross_return",
        "pnl",
        "net_pnl",
        "gross_pnl",
        "pnl_amount",
        "gross_amount",
        "mae",
        "mfe",
        "profit",
        "loss",
    }
)
FEATURE_OUTCOME_BLACKLIST = OUTCOME_COL_NAMES | frozenset(
    {
        "exit_price",
        "exit_ts",
        "exit_reason",
        "tp_reached",
        "be_swept",
        "mfe_capture_ratio",
        "time_to_mfe_s",
        "time_to_mae_s",
        "is_win",
        "win",
        "label",
        "target",
        "y",
        "outcome",
    }
)


def normalize_return_basis(raw: Any, label: str) -> str:
    if raw is None:
        return "notional_net"
    s = str(raw).strip()
    if s == "net":
        return "notional_net"
    if s not in VALID_RETURN_BASES:
        raise LoaderError(f"[{label}].return_basis must be one of {VALID_RETURN_BASES} (or 'net'), got {raw!r}")
    return s


def resolve_time_options(cfg: dict[str, Any], label: str) -> tuple[str, str]:
    """Resolve (timestamp_unit, naive_timezone) honoring optional timestamp_format."""
    ts_fmt = cfg.get("timestamp_format")
    default_unit = "auto"
    default_tz = "UTC"
    if ts_fmt is not None:
        if not isinstance(ts_fmt, str) or ts_fmt not in VALID_TIMESTAMP_FORMATS:
            raise LoaderError(
                f"[{label}].timestamp_format must be one of {VALID_TIMESTAMP_FORMATS}, got {ts_fmt!r}"
            )
        if ts_fmt == "iso8601-aware":
            default_tz = "reject"
        elif ts_fmt == "iso8601-naive-utc":
            default_tz = "UTC"
        elif ts_fmt == "unix-s":
            default_unit = "s"
        elif ts_fmt == "unix-ms":
            default_unit = "ms"
        elif ts_fmt == "unix-us":
            default_unit = "us"
        elif ts_fmt == "unix-ns":
            default_unit = "ns"
    ts_unit = str(cfg.get("timestamp_unit", default_unit))
    naive_tz = str(cfg.get("naive_timezone", default_tz))
    return ts_unit, naive_tz


@dataclass(frozen=True, slots=True)
class TradeRecord:
    trade_id: str
    domain: str
    entry_ts: float
    exit_ts: float
    side: int  # +1 long, -1 short
    entry_price: float
    ret: float  # net decimal return (e.g., -0.015 = -1.5%)
    rule: str
    exit_reason: str
    tp_reached: bool | None
    stop_price: float | None
    exit_price: float | None
    mae: float | None  # decimal <= 0
    mfe: float | None  # decimal >= 0
    # Optional economics & metadata fields (never fabricated when absent)
    gross_ret: float | None = None
    fee_ret: float | None = None  # trader-perspective signed decimal (usually <= 0)
    funding_ret: float | None = None  # trader-perspective signed decimal
    pnl_amount: float | None = None  # net quote-currency PnL
    gross_amount: float | None = None
    fee_amount: float | None = None  # trader-perspective signed amount (usually <= 0)
    funding_amount: float | None = None  # trader-perspective signed amount
    notional: float | None = None
    leverage: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    # Exact nanosecond timestamps and contract provenance
    entry_ts_ns: int | None = None
    exit_ts_ns: int | None = None
    return_basis: str = "notional_net"
    pnl_currency: str | None = None
    exit_reason_provided: bool | None = None
    fee_col_provided: bool = False
    funding_col_provided: bool = False

    @property
    def entry_ns(self) -> int:
        return self.entry_ts_ns if self.entry_ts_ns is not None else sec_to_ns(self.entry_ts)

    @property
    def exit_ns(self) -> int:
        return self.exit_ts_ns if self.exit_ts_ns is not None else sec_to_ns(self.exit_ts)


@dataclass(frozen=True, slots=True)
class BarSeries:
    domain: str
    ts_convention: str  # "bar_open" or "bar_close"
    bar_seconds: float
    ts: Sequence[float]
    open: Sequence[float]
    high: Sequence[float]
    low: Sequence[float]
    close: Sequence[float]
    ts_ns: Sequence[int] | None = None
    bar_ns: int | None = None


@dataclass(frozen=True, slots=True)
class FeatureTable:
    feature_names: list[str]
    feature_groups: dict[str, list[str]]
    rows_by_trade_id: dict[str, Sequence[float | None]]
    lookahead_checked: bool
    causality_status: str = "verified_timestamp"
    rows_by_key: dict[tuple[str, str], Sequence[float | None]] = field(default_factory=dict)
    audit: dict[str, Any] = field(default_factory=dict)

    def lookup(self, domain: str, trade_id: str) -> Sequence[float | None] | None:
        if self.rows_by_key:
            hit = self.rows_by_key.get((domain, trade_id))
            if hit is not None:
                return hit
        return self.rows_by_trade_id.get(trade_id)


def _require_col_in(avail_cols: set[str], col: str, label: str) -> None:
    if col not in avail_cols:
        raise LoaderError(f"Required/configured column {col!r} missing in {label}; available: {sorted(avail_cols)}")


def _collect_available_columns(path: Path, rows: list[dict[str, Any]] | None = None) -> set[str]:
    if path.suffix.lower() == ".csv":
        return set(read_headers(path))
    if rows is not None:
        cols: set[str] = set()
        for r in rows:
            cols.update(r.keys())
        return cols
    return set(read_headers(path))


def _validate_col_name(val: Any, key: str, label: str) -> str | None:
    if val is None:
        return None
    if not isinstance(val, str) or not val.strip():
        raise LoaderError(f"[{label}].{key} must be a non-empty string, got {val!r}")
    return val.strip()


def _parse_cost_pair(
    raw_val: float | None,
    sign_mode: str,
    unit: str,
    notional: float | None,
    allow_cross_notional: bool = True,
) -> tuple[float | None, float | None]:
    """Return (amount, return_decimal) in trader-perspective sign without fabricating missing fields."""
    if raw_val is None:
        return None, None
    signed = -raw_val if sign_mode == "cost_positive" else raw_val
    if unit == "amount":
        ret_dec = (signed / notional) if (allow_cross_notional and notional is not None) else None
        return signed, ret_dec
    ret_dec = signed * (0.01 if unit == "percent" else 1.0)
    amt = (ret_dec * notional) if (allow_cross_notional and notional is not None) else None
    return amt, ret_dec


def validate_metadata_col_aliases(
    metadata_cols: dict[str, str],
    outcome_cols: set[str],
    label: str,
) -> None:
    """Reject metadata_cols aliases that shadow built-in fields or point to return/outcome columns."""
    forbidden_targets = {c.strip().lower() for c in outcome_cols if c} | OUTCOME_COL_NAMES
    for logical_k, raw_c in metadata_cols.items():
        if not isinstance(logical_k, str) or not logical_k.strip():
            raise LoaderError(f"[{label}].metadata_cols keys must be non-empty strings")
        if not isinstance(raw_c, str) or not raw_c.strip():
            raise LoaderError(f"[{label}].metadata_cols[{logical_k!r}] must be a non-empty string")
        lk_norm = logical_k.strip().lower()
        if lk_norm in BUILTIN_FILTER_FIELDS:
            raise LoaderError(
                f"[{label}].metadata_cols[{logical_k!r}] cannot override built-in field {lk_norm!r}"
            )
        rc_norm = raw_c.strip().lower()
        if rc_norm in forbidden_targets:
            raise LoaderError(
                f"[{label}].metadata_cols[{logical_k!r}]={raw_c!r} cannot map to return/outcome column {raw_c!r}"
            )


def _table_rows(path: Path, empty_error: str):
    """CSV has a fixed schema. For sparse JSON retain the union-of-keys contract."""
    records = iter_records(path)
    first = next(records, None)
    if first is None:
        raise LoaderError(empty_error)
    rows = chain((first,), records)
    if path.suffix.lower() == ".csv":
        return rows, set(first), list(first)
    materialized = list(rows)
    return materialized, _collect_available_columns(path, materialized), list(first)


def load_trades(cfg: dict[str, Any], base_dir: Path, label: str = "inputs.trades") -> list[TradeRecord]:
    path = resolve_data_path(cfg.get("file"), base_dir)

    id_col = _validate_col_name(cfg.get("id_col", "trade_id"), "id_col", label) or "trade_id"
    entry_ts_col = _validate_col_name(cfg.get("entry_ts_col", "entry_ts"), "entry_ts_col", label) or "entry_ts"
    exit_ts_col = _validate_col_name(cfg.get("exit_ts_col", "exit_ts"), "exit_ts_col", label) or "exit_ts"
    side_col = _validate_col_name(cfg.get("side_col", "side"), "side_col", label) or "side"
    entry_price_col = _validate_col_name(cfg.get("entry_price_col", "entry_price"), "entry_price_col", label) or "entry_price"
    return_col = _validate_col_name(cfg.get("return_col", "return"), "return_col", label) or "return"
    return_unit = cfg.get("return_unit", "decimal")
    if return_unit not in ("decimal", "percent"):
        raise LoaderError(f"[{label}].return_unit must be 'decimal' or 'percent', got {return_unit!r}")
    scale = 0.01 if return_unit == "percent" else 1.0

    return_basis = normalize_return_basis(cfg.get("return_basis", "notional_net"), label)
    allow_cross_notional = return_basis == "notional_net"
    ts_unit, naive_tz = resolve_time_options(cfg, label)

    rule_col = _validate_col_name(cfg.get("rule_col"), "rule_col", label)
    exit_reason_col = _validate_col_name(cfg.get("exit_reason_col"), "exit_reason_col", label)
    tp_reached_col = _validate_col_name(cfg.get("tp_reached_col"), "tp_reached_col", label)
    stop_price_col = _validate_col_name(cfg.get("stop_price_col"), "stop_price_col", label)
    exit_price_col = _validate_col_name(cfg.get("exit_price_col"), "exit_price_col", label)
    mae_col = _validate_col_name(cfg.get("mae_col"), "mae_col", label)
    mfe_col = _validate_col_name(cfg.get("mfe_col"), "mfe_col", label)
    domain_col = _validate_col_name(cfg.get("domain_col"), "domain_col", label)
    has_explicit_default_domain = "default_domain" in cfg and cfg["default_domain"] is not None
    default_domain = (
        _validate_col_name(cfg.get("default_domain"), "default_domain", label) or "primary"
        if has_explicit_default_domain
        else "primary"
    )
    pnl_currency_cfg = _validate_col_name(cfg.get("pnl_currency"), "pnl_currency", label)
    currency_col = _validate_col_name(cfg.get("currency_col"), "currency_col", label)

    gross_return_col = _validate_col_name(cfg.get("gross_return_col"), "gross_return_col", label)
    fee_col = _validate_col_name(cfg.get("fee_col"), "fee_col", label)
    funding_col = _validate_col_name(cfg.get("funding_col"), "funding_col", label)
    pnl_amount_col = _validate_col_name(cfg.get("pnl_amount_col"), "pnl_amount_col", label)
    gross_amount_col = _validate_col_name(cfg.get("gross_amount_col"), "gross_amount_col", label)
    notional_col = _validate_col_name(cfg.get("notional_col"), "notional_col", label)
    leverage_col = _validate_col_name(cfg.get("leverage_col"), "leverage_col", label)
    fee_unit = cfg.get("fee_unit")
    fee_sign = cfg.get("fee_sign", "cost_positive")
    funding_unit = cfg.get("funding_unit")
    funding_sign = cfg.get("funding_sign", "signed")
    metadata_cols: dict[str, str] = dict(cfg.get("metadata_cols") or {})

    outcome_cols = {
        c
        for c in (return_col, gross_return_col, pnl_amount_col, gross_amount_col, mae_col, mfe_col)
        if c is not None
    }
    validate_metadata_col_aliases(metadata_cols, outcome_cols, label)

    rows, avail_cols, _ = _table_rows(path, f"Trades dataset is empty ({label}): {path}")
    for col in (id_col, entry_ts_col, exit_ts_col, side_col, entry_price_col, return_col):
        _require_col_in(avail_cols, col, label)
    for opt_col in (
        domain_col,
        rule_col,
        exit_reason_col,
        tp_reached_col,
        stop_price_col,
        exit_price_col,
        mae_col,
        mfe_col,
        currency_col,
        gross_return_col,
        fee_col,
        funding_col,
        pnl_amount_col,
        gross_amount_col,
        notional_col,
        leverage_col,
    ):
        if opt_col:
            _require_col_in(avail_cols, opt_col, label)
    for logical_k, raw_c in metadata_cols.items():
        if raw_c not in avail_cols:
            raise LoaderError(
                f"Configured metadata column {raw_c!r} (for {logical_k!r}) missing in {label}; "
                f"available: {sorted(avail_cols)}"
            )

    has_amt_context = bool(pnl_amount_col or gross_amount_col or notional_col)
    if fee_col and not fee_unit:
        if has_amt_context:
            raise LoaderError(
                f"[{label}].fee_col={fee_col!r} requires explicit fee_unit ('amount', 'decimal', or 'percent') "
                "when notional_col/pnl_amount_col/gross_amount_col is configured."
            )
        eff_fee_unit = return_unit
    else:
        eff_fee_unit = fee_unit or return_unit

    if funding_col and not funding_unit:
        if has_amt_context:
            raise LoaderError(
                f"[{label}].funding_col={funding_col!r} requires explicit funding_unit ('amount', 'decimal', or 'percent') "
                "when notional_col/pnl_amount_col/gross_amount_col is configured."
            )
        eff_funding_unit = return_unit
    else:
        eff_funding_unit = funding_unit or return_unit

    out: list[TradeRecord] = []
    seen_keys: set[tuple[str, str]] = set()
    for idx, row in enumerate(rows, start=1):
        raw_tid = row.get(id_col)
        tid = "" if raw_tid is None else str(raw_tid).strip()
        if not tid:
            raise LoaderError(f"Empty trade id in {label} at row {idx}")

        if domain_col:
            raw_dom = row.get(domain_col)
            dom_s = "" if raw_dom is None else str(raw_dom).strip()
            if not dom_s:
                if has_explicit_default_domain:
                    domain = default_domain
                else:
                    raise LoaderError(
                        f"Missing domain value for configured domain_col={domain_col!r} in {label} at row {idx}"
                    )
            else:
                domain = dom_s
        else:
            domain = default_domain

        key = (domain, tid)
        if key in seen_keys:
            raise LoaderError(f"Duplicate (domain, trade_id)={key!r} in {label} at row {idx}")
        seen_keys.add(key)

        entry_ts_ns = parse_timestamp_ns(
            row.get(entry_ts_col), entry_ts_col, idx, timestamp_unit=ts_unit, naive_timezone=naive_tz
        )
        exit_ts_ns = parse_timestamp_ns(
            row.get(exit_ts_col), exit_ts_col, idx, timestamp_unit=ts_unit, naive_timezone=naive_tz
        )
        if exit_ts_ns < entry_ts_ns:
            raise LoaderError(
                f"Trade {tid!r} has exit_ts ({exit_ts_ns / NS_PER_SEC}) < entry_ts ({entry_ts_ns / NS_PER_SEC}) "
                f"in {label} at row {idx}"
            )
        entry_ts = entry_ts_ns / NS_PER_SEC
        exit_ts = exit_ts_ns / NS_PER_SEC

        side = parse_side(row.get(side_col), idx)
        entry_price = to_float(row.get(entry_price_col), entry_price_col, idx)
        if entry_price <= 0.0:
            raise LoaderError(f"Trade {tid!r} has non-positive entry_price={entry_price} in {label} at row {idx}")
        ret = to_float(row.get(return_col), return_col, idx) * scale

        rule = (
            str(row.get(rule_col)).strip()
            if (rule_col and row.get(rule_col) not in (None, "") and str(row.get(rule_col)).strip())
            else "all"
        )
        exit_reason = (
            str(row.get(exit_reason_col)).strip()
            if (exit_reason_col and row.get(exit_reason_col) not in (None, "") and str(row.get(exit_reason_col)).strip())
            else "unknown"
        )
        tp_reached = (
            to_bool(row.get(tp_reached_col))
            if (tp_reached_col and row.get(tp_reached_col) not in (None, "") and str(row.get(tp_reached_col)).strip() != "")
            else None
        )
        stop_price = to_optional_float(row.get(stop_price_col), stop_price_col, idx) if stop_price_col else None
        if stop_price is not None and stop_price <= 0.0:
            raise LoaderError(f"Trade {tid!r} has non-positive stop_price={stop_price} in {label} at row {idx}")
        exit_price = to_optional_float(row.get(exit_price_col), exit_price_col, idx) if exit_price_col else None
        if exit_price is not None and exit_price <= 0.0:
            raise LoaderError(f"Trade {tid!r} has non-positive exit_price={exit_price} in {label} at row {idx}")

        mae_raw = to_optional_float(row.get(mae_col), mae_col, idx) if mae_col else None
        mfe_raw = to_optional_float(row.get(mfe_col), mfe_col, idx) if mfe_col else None
        mae = (-abs(mae_raw * scale)) if mae_raw is not None else None
        mfe = (abs(mfe_raw * scale)) if mfe_raw is not None else None

        notional = to_optional_float(row.get(notional_col), notional_col, idx) if notional_col else None
        if notional is not None and notional <= 0.0:
            raise LoaderError(f"Trade {tid!r} has non-positive notional={notional} in {label} at row {idx}")
        leverage = to_optional_float(row.get(leverage_col), leverage_col, idx) if leverage_col else None
        if leverage is not None and leverage <= 0.0:
            raise LoaderError(f"Trade {tid!r} has non-positive leverage={leverage} in {label} at row {idx}")

        raw_curr = row.get(currency_col) if currency_col else None
        curr_val = str(raw_curr).strip().upper() if (raw_curr not in (None, "") and str(raw_curr).strip()) else None
        pnl_currency = curr_val or (pnl_currency_cfg.upper() if pnl_currency_cfg else None)

        pnl_amount = to_optional_float(row.get(pnl_amount_col), pnl_amount_col, idx) if pnl_amount_col else None
        gross_amount = to_optional_float(row.get(gross_amount_col), gross_amount_col, idx) if gross_amount_col else None
        gross_ret_raw = (
            to_optional_float(row.get(gross_return_col), gross_return_col, idx) if gross_return_col else None
        )
        gross_ret = (gross_ret_raw * scale) if gross_ret_raw is not None else None
        if gross_ret is None and allow_cross_notional and gross_amount is not None and notional is not None:
            gross_ret = gross_amount / notional

        fee_raw = to_optional_float(row.get(fee_col), fee_col, idx) if fee_col else None
        fee_amount, fee_ret = _parse_cost_pair(fee_raw, fee_sign, eff_fee_unit, notional, allow_cross_notional)
        fund_raw = to_optional_float(row.get(funding_col), funding_col, idx) if funding_col else None
        funding_amount, funding_ret = _parse_cost_pair(fund_raw, funding_sign, eff_funding_unit, notional, allow_cross_notional)

        meta: dict[str, Any] = {}
        for logical_k, raw_c in metadata_cols.items():
            val = row.get(raw_c)
            if isinstance(val, str):
                val = val.strip()
                if val == "":
                    val = None
            meta[logical_k] = val

        out.append(
            TradeRecord(
                trade_id=tid,
                domain=domain,
                entry_ts=entry_ts,
                exit_ts=exit_ts,
                side=side,
                entry_price=entry_price,
                ret=ret,
                rule=rule,
                exit_reason=exit_reason,
                tp_reached=tp_reached,
                stop_price=stop_price,
                exit_price=exit_price,
                mae=mae,
                mfe=mfe,
                gross_ret=gross_ret,
                fee_ret=fee_ret,
                funding_ret=funding_ret,
                pnl_amount=pnl_amount,
                gross_amount=gross_amount,
                fee_amount=fee_amount,
                funding_amount=funding_amount,
                notional=notional,
                leverage=leverage,
                metadata=meta,
                entry_ts_ns=entry_ts_ns,
                exit_ts_ns=exit_ts_ns,
                return_basis=return_basis,
                pnl_currency=pnl_currency,
                exit_reason_provided=bool(exit_reason_col),
                fee_col_provided=bool(fee_col),
                funding_col_provided=bool(funding_col),
            )
        )

    out.sort(key=lambda t: (t.domain, t.entry_ns, t.exit_ns, t.trade_id))
    return out


def _infer_bar_ns(ts_ns_arr: Sequence[int]) -> int:
    if len(ts_ns_arr) < 2:
        return 3600 * NS_PER_SEC
    diffs = sorted(
        ts_ns_arr[i + 1] - ts_ns_arr[i]
        for i in range(min(len(ts_ns_arr) - 1, 500))
        if ts_ns_arr[i + 1] > ts_ns_arr[i]
    )
    if not diffs:
        raise LoaderError("OHLCV timestamps are not strictly increasing")
    return diffs[len(diffs) // 2]


def _ohlc_equal(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    return all(abs(x - y) <= 1e-12 * max(1.0, abs(x), abs(y)) for x, y in zip(a, b))


class _ColumnarBarAccum:
    """Streaming columnar accumulator writing directly into compact C arrays ('q'/'d')."""

    __slots__ = ("ts_ns", "open", "high", "low", "close", "row_idx", "is_sorted", "prev_ts")

    def __init__(self) -> None:
        self.ts_ns: array[int] = array("q")
        self.open: array[float] = array("d")
        self.high: array[float] = array("d")
        self.low: array[float] = array("d")
        self.close: array[float] = array("d")
        self.row_idx: array[int] = array("q")
        self.is_sorted: bool = True
        self.prev_ts: int | None = None

    def append(self, ts_ns: int, op: float, hi: float, lo: float, cl: float, idx: int, dom: str, label: str) -> None:
        if self.prev_ts is not None:
            if ts_ns == self.prev_ts and self.is_sorted:
                prev_ohlc = (self.open[-1], self.high[-1], self.low[-1], self.close[-1])
                if not _ohlc_equal(prev_ohlc, (op, hi, lo, cl)):
                    raise LoaderError(
                        f"Conflicting duplicate OHLCV bar at timestamp {ts_ns / NS_PER_SEC} for domain {dom!r} "
                        f"in {label} (rows {self.row_idx[-1]} and {idx})"
                    )
                return
            if ts_ns < self.prev_ts:
                self.is_sorted = False
        self.ts_ns.append(ts_ns)
        self.open.append(op)
        self.high.append(hi)
        self.low.append(lo)
        self.close.append(cl)
        self.row_idx.append(idx)
        self.prev_ts = ts_ns

    def finalize(self, dom: str, ts_convention: str, explicit_bar_sec: float | None, label: str) -> BarSeries:
        ts_ns = self.ts_ns
        op_arr = self.open
        hi_arr = self.high
        lo_arr = self.low
        cl_arr = self.close
        ridx_arr = self.row_idx

        if not self.is_sorted:
            n = len(ts_ns)
            order = sorted(range(n), key=lambda i: (ts_ns[i], ridx_arr[i]))
            s_ts = array("q")
            s_op = array("d")
            s_hi = array("d")
            s_lo = array("d")
            s_cl = array("d")
            s_ridx = array("q")
            for k in order:
                t_k = ts_ns[k]
                if s_ts and s_ts[-1] == t_k:
                    if not _ohlc_equal((s_op[-1], s_hi[-1], s_lo[-1], s_cl[-1]), (op_arr[k], hi_arr[k], lo_arr[k], cl_arr[k])):
                        raise LoaderError(
                            f"Conflicting duplicate OHLCV bar at timestamp {t_k / NS_PER_SEC} for domain {dom!r} "
                            f"in {label} (rows {s_ridx[-1]} and {ridx_arr[k]})"
                        )
                    continue
                s_ts.append(t_k)
                s_op.append(op_arr[k])
                s_hi.append(hi_arr[k])
                s_lo.append(lo_arr[k])
                s_cl.append(cl_arr[k])
                s_ridx.append(ridx_arr[k])
            ts_ns, op_arr, hi_arr, lo_arr, cl_arr = s_ts, s_op, s_hi, s_lo, s_cl

        ts_sec = array("d", (x / NS_PER_SEC for x in ts_ns))
        bar_ns = sec_to_ns(float(explicit_bar_sec)) if explicit_bar_sec is not None else _infer_bar_ns(ts_ns)
        return BarSeries(
            domain=dom,
            ts_convention=ts_convention,
            bar_seconds=bar_ns / NS_PER_SEC,
            ts=ts_sec,
            open=op_arr,
            high=hi_arr,
            low=lo_arr,
            close=cl_arr,
            ts_ns=ts_ns,
            bar_ns=bar_ns,
        )


def load_ohlcv(cfg: dict[str, Any], base_dir: Path, label: str) -> dict[str, BarSeries]:
    """Stream OHLCV bars directly into compact array('q')/array('d') columns with strict OHLC invariants."""
    path = resolve_data_path(cfg.get("file"), base_dir)
    ts_col = _validate_col_name(cfg.get("ts_col", "ts"), "ts_col", label) or "ts"
    open_col = _validate_col_name(cfg.get("open_col", "open"), "open_col", label) or "open"
    high_col = _validate_col_name(cfg.get("high_col", "high"), "high_col", label) or "high"
    low_col = _validate_col_name(cfg.get("low_col", "low"), "low_col", label) or "low"
    close_col = _validate_col_name(cfg.get("close_col", "close"), "close_col", label) or "close"
    domain_col = _validate_col_name(cfg.get("domain_col"), "domain_col", label)
    has_explicit_default_domain = "default_domain" in cfg and cfg["default_domain"] is not None
    default_domain = (
        _validate_col_name(cfg.get("default_domain"), "default_domain", label) or "primary"
        if has_explicit_default_domain
        else "primary"
    )
    ts_convention = str(cfg.get("ts_convention", "bar_open"))
    explicit_bar_sec = cfg.get("bar_seconds")
    ts_unit, naive_tz = resolve_time_options(cfg, label)

    req_cols = [ts_col, open_col, high_col, low_col, close_col]
    if domain_col:
        req_cols.append(domain_col)

    accums: dict[str, _ColumnarBarAccum] = {}
    row_count = 0

    def _ingest_bar(raw_ts: Any, raw_o: Any, raw_h: Any, raw_l: Any, raw_c: Any, raw_dom: Any, idx: int) -> None:
        ts_ns = parse_timestamp_ns(raw_ts, ts_col, idx, timestamp_unit=ts_unit, naive_timezone=naive_tz)
        op = to_float(raw_o, open_col, idx)
        hi = to_float(raw_h, high_col, idx)
        lo = to_float(raw_l, low_col, idx)
        cl = to_float(raw_c, close_col, idx)

        if op <= 0.0 or hi <= 0.0 or lo <= 0.0 or cl <= 0.0:
            raise LoaderError(
                f"Non-positive OHLC price (o={op}, h={hi}, l={lo}, c={cl}) in {label} at row {idx}"
            )
        body_lo = op if op < cl else cl
        body_hi = cl if op < cl else op
        if hi < lo or lo > body_lo + 1e-12 or hi < body_hi - 1e-12:
            raise LoaderError(
                f"Invalid OHLCV bar invariant (o={op}, h={hi}, l={lo}, c={cl}; "
                f"require low <= min(open,close) <= max(open,close) <= high) in {label} at row {idx}"
            )

        if domain_col:
            dom_s = "" if raw_dom is None else str(raw_dom).strip()
            if not dom_s:
                if has_explicit_default_domain:
                    dom = default_domain
                else:
                    raise LoaderError(
                        f"Missing domain value for configured domain_col={domain_col!r} in {label} at row {idx}"
                    )
            else:
                dom = dom_s
        else:
            dom = default_domain

        acc = accums.get(dom)
        if acc is None:
            acc = _ColumnarBarAccum()
            accums[dom] = acc
        acc.append(ts_ns, op, hi, lo, cl, idx, dom, label)

    if path.suffix.lower() == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            try:
                raw_headers = next(reader)
            except StopIteration as exc:
                raise LoaderError(f"CSV file has no header row: {path}") from exc
            headers = _validate_csv_headers(raw_headers, path)
            col_pos = {h: i for i, h in enumerate(headers)}
            avail_cols = set(headers)
            for col in req_cols:
                _require_col_in(avail_cols, col, label)
            n_cols = len(headers)
            i_ts = col_pos[ts_col]
            i_o = col_pos[open_col]
            i_h = col_pos[high_col]
            i_l = col_pos[low_col]
            i_c = col_pos[close_col]
            i_dom = col_pos[domain_col] if domain_col else -1
            for lineno, values in enumerate(reader, start=2):
                if not values or all(not cell.strip() for cell in values):
                    continue
                if len(values) != n_cols:
                    raise LoaderError(f"CSV row {lineno} in {path} has {len(values)} fields, expected {n_cols}")
                row_count += 1
                _ingest_bar(
                    values[i_ts],
                    values[i_o],
                    values[i_h],
                    values[i_l],
                    values[i_c],
                    values[i_dom] if i_dom >= 0 else None,
                    row_count,
                )
    else:
        seen_cols: set[str] = set()
        proj_cols = req_cols if path.suffix.lower() == ".parquet" else None
        for idx, row in enumerate(iter_records(path, columns=proj_cols), start=1):
            row_count = idx
            if idx == 1:
                seen_cols.update(row.keys())
                for col in req_cols:
                    if col not in seen_cols:
                        # Check full header set before failing (in case sparse JSON object omitted optional col on row 1)
                        all_h = _collect_available_columns(path)
                        _require_col_in(all_h, col, label)
            _ingest_bar(
                row.get(ts_col),
                row.get(open_col),
                row.get(high_col),
                row.get(low_col),
                row.get(close_col),
                row.get(domain_col) if domain_col else None,
                idx,
            )

    if row_count == 0:
        raise LoaderError(f"OHLCV dataset is empty ({label}): {path}")

    return {
        dom: acc.finalize(dom, ts_convention, explicit_bar_sec, label)
        for dom, acc in accums.items()
    }


def load_features(cfg: dict[str, Any], base_dir: Path, trades: list[TradeRecord]) -> FeatureTable:
    path = resolve_data_path(cfg.get("file"), base_dir)
    rows, avail_cols, ordered_cols = _table_rows(path, f"Features dataset is empty: {path}")
    id_col = _validate_col_name(cfg.get("id_col", "trade_id"), "id_col", "inputs.features") or "trade_id"
    feature_ts_col = _validate_col_name(cfg.get("feature_ts_col"), "feature_ts_col", "inputs.features")
    domain_col = _validate_col_name(cfg.get("domain_col"), "domain_col", "inputs.features")
    has_explicit_default_domain = "default_domain" in cfg and cfg["default_domain"] is not None
    default_domain = (
        _validate_col_name(cfg.get("default_domain"), "default_domain", "inputs.features") or "primary"
        if has_explicit_default_domain
        else "primary"
    )
    explicit_cols = cfg.get("feature_cols")
    feature_groups = cfg.get("feature_groups") or {}
    allow_unverified = bool(cfg.get("allow_unverified_causality", False))
    ts_unit, naive_tz = resolve_time_options(cfg, "inputs.features")

    _require_col_in(avail_cols, id_col, "inputs.features")
    if feature_ts_col:
        _require_col_in(avail_cols, feature_ts_col, "inputs.features")
    if domain_col:
        _require_col_in(avail_cols, domain_col, "inputs.features")

    meta_cols = {id_col}
    if feature_ts_col:
        meta_cols.add(feature_ts_col)
    if domain_col:
        meta_cols.add(domain_col)

    excluded_outcome_cols: list[str] = []
    auto_warnings: list[str] = []
    if explicit_cols is not None:
        feature_names = [str(c) for c in explicit_cols]
        for col in feature_names:
            _require_col_in(avail_cols, col, "inputs.features")
    else:
        feature_names = []
        for k in ordered_cols:
            if k in meta_cols:
                continue
            if k.strip().lower() in FEATURE_OUTCOME_BLACKLIST:
                excluded_outcome_cols.append(k)
                continue
            feature_names.append(k)
        if excluded_outcome_cols:
            auto_warnings.append(
                f"inputs.features.feature_cols not configured; auto-excluded ledger outcome column(s): {excluded_outcome_cols}"
            )
        else:
            auto_warnings.append(
                "inputs.features.feature_cols not configured; auto-discovered feature columns (specify feature_cols explicitly for strict auditing)"
            )
    if not feature_names:
        raise LoaderError("No numeric feature columns found in inputs.features")

    trades_by_key = {(t.domain, t.trade_id): t for t in trades}
    trades_by_tid: dict[str, list[TradeRecord]] = {}
    for t in trades:
        trades_by_tid.setdefault(t.trade_id, []).append(t)

    rows_by_tid: dict[str, list[float | None]] = {}
    rows_by_key: dict[tuple[str, str], Sequence[float | None]] = {}
    lookahead_checked = bool(feature_ts_col)
    if lookahead_checked:
        causality_status = "verified_timestamp"
    elif allow_unverified:
        causality_status = "user_asserted_static"
    else:
        causality_status = "unverified_causality"

    orphan_feature_rows = 0
    domain_mismatch_rows = 0

    for idx, row in enumerate(rows, start=1):
        raw_tid = row.get(id_col)
        tid = "" if raw_tid is None else str(raw_tid).strip()
        if not tid:
            raise LoaderError(f"Empty trade id in inputs.features at row {idx}")
        if domain_col:
            raw_dom = row.get(domain_col)
            dom_s = "" if raw_dom is None else str(raw_dom).strip()
            if not dom_s:
                if has_explicit_default_domain:
                    dom = default_domain
                else:
                    raise LoaderError(
                        f"Missing domain value for configured domain_col={domain_col!r} in inputs.features at row {idx}"
                    )
            else:
                dom = dom_s
            key = (dom, tid)
            if key in rows_by_key:
                raise LoaderError(f"Duplicate (domain, trade_id)={key!r} in inputs.features at row {idx}")
            matched_trade = trades_by_key.get(key)
            if matched_trade is None:
                if tid in trades_by_tid:
                    domain_mismatch_rows += 1
                else:
                    orphan_feature_rows += 1
        else:
            if tid in rows_by_tid:
                raise LoaderError(f"Duplicate trade_id {tid!r} in inputs.features at row {idx}")
            cands = trades_by_tid.get(tid, [])
            if len(cands) > 1:
                raise LoaderError(
                    f"Ambiguous trade_id {tid!r} spans multiple domains in inputs.trades; "
                    "add domain_col to inputs.features"
                )
            matched_trade = cands[0] if cands else None
            if matched_trade is None:
                orphan_feature_rows += 1
            key = (matched_trade.domain, tid) if matched_trade is not None else (default_domain, tid)

        if feature_ts_col and matched_trade is not None:
            fts_ns = parse_timestamp_ns(
                row.get(feature_ts_col),
                feature_ts_col,
                idx,
                timestamp_unit=ts_unit,
                naive_timezone=naive_tz,
            )
            if fts_ns > matched_trade.entry_ns:
                raise LoaderError(
                    f"Lookahead violation in inputs.features for trade {key!r}: "
                    f"feature_ts ({fts_ns / NS_PER_SEC}) > entry_ts ({matched_trade.entry_ns / NS_PER_SEC})"
                )

        vals = [to_optional_float(row.get(c), c, idx) for c in feature_names]
        if None not in vals:
            vals = array("d", vals)
        rows_by_key[key] = vals
        if not domain_col:
            rows_by_tid[tid] = vals

    clean_groups: dict[str, list[str]] = {}
    name_set = set(feature_names)
    for gname, gcols in feature_groups.items():
        unknown = [c for c in gcols if c not in name_set]
        if unknown:
            raise LoaderError(f"feature_groups[{gname!r}] references unknown feature(s): {unknown}")
        clean_groups[str(gname)] = [str(c) for c in gcols]

    matched_trades_n = sum(1 for t in trades if (t.domain, t.trade_id) in rows_by_key)
    usable_matched_n = sum(
        1
        for t in trades
        if (vals := rows_by_key.get((t.domain, t.trade_id))) is not None
        and any(v is not None and math.isfinite(v) for v in vals)
    )
    audit: dict[str, Any] = {
        "feature_rows": idx,
        "matched_trades": matched_trades_n,
        "usable_matched_trades": usable_matched_n,
        "trades_missing_features": len(trades) - matched_trades_n,
        "orphan_feature_rows": orphan_feature_rows,
        "domain_mismatch_rows": domain_mismatch_rows,
        "excluded_outcome_cols": excluded_outcome_cols,
        "warnings": auto_warnings,
    }
    return FeatureTable(
        feature_names=feature_names,
        feature_groups=clean_groups,
        rows_by_trade_id=rows_by_tid,
        lookahead_checked=lookahead_checked,
        causality_status=causality_status,
        rows_by_key=rows_by_key,
        audit=audit,
    )
