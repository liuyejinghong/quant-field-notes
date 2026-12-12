"""Schema-validated loaders for trades, reference trades, OHLCV bars, and causal pre-entry features."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .records import (
    LoaderError,
    read_headers,
    read_records,
    resolve_data_path,
    to_bool,
    to_float,
    to_optional_float,
)
from .time_utils import NS_PER_SEC, parse_side, parse_timestamp_ns, sec_to_ns

VALID_RETURN_BASES = ("notional_net", "margin_net", "unknown")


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
    # Exact nanosecond timestamps and contract provenance (P0-02, P0-03, P0-05, P0-16)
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
    ts: list[float]
    open: list[float]
    high: list[float]
    low: list[float]
    close: list[float]
    ts_ns: list[int] | None = None
    bar_ns: int | None = None


@dataclass(frozen=True, slots=True)
class FeatureTable:
    feature_names: list[str]
    feature_groups: dict[str, list[str]]
    rows_by_trade_id: dict[str, list[float | None]]
    lookahead_checked: bool
    causality_status: str = "verified_timestamp"
    rows_by_key: dict[tuple[str, str], list[float | None]] = field(default_factory=dict)
    audit: dict[str, int] = field(default_factory=dict)

    def lookup(self, domain: str, trade_id: str) -> list[float | None] | None:
        if self.rows_by_key:
            hit = self.rows_by_key.get((domain, trade_id))
            if hit is not None:
                return hit
        return self.rows_by_trade_id.get(trade_id)


def _require_col_in(avail_cols: set[str], col: str, label: str) -> None:
    if col not in avail_cols:
        raise LoaderError(f"Required/configured column {col!r} missing in {label}; available: {sorted(avail_cols)}")


def _collect_available_columns(path: Path, rows: list[dict[str, Any]]) -> set[str]:
    if path.suffix.lower() == ".csv":
        return set(read_headers(path))
    cols: set[str] = set()
    for r in rows:
        cols.update(r.keys())
    return cols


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


def load_trades(cfg: dict[str, Any], base_dir: Path, label: str = "inputs.trades") -> list[TradeRecord]:
    path = resolve_data_path(cfg.get("file"), base_dir)
    rows = read_records(path)
    if not rows:
        raise LoaderError(f"Trades dataset is empty ({label}): {path}")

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

    return_basis = str(cfg.get("return_basis", "notional_net"))
    if return_basis not in VALID_RETURN_BASES:
        raise LoaderError(f"[{label}].return_basis must be one of {VALID_RETURN_BASES}, got {return_basis!r}")
    allow_cross_notional = return_basis == "notional_net"

    ts_unit = str(cfg.get("timestamp_unit", "auto"))
    naive_tz = str(cfg.get("naive_timezone", "UTC"))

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
    fee_unit = cfg.get("fee_unit")  # "amount" | "decimal" | "percent" | None
    fee_sign = cfg.get("fee_sign", "cost_positive")
    funding_unit = cfg.get("funding_unit")  # "amount" | "decimal" | "percent" | None
    funding_sign = cfg.get("funding_sign", "signed")
    metadata_cols: dict[str, str] = dict(cfg.get("metadata_cols") or {})

    # P0-01: Validate ALL required and explicitly configured optional columns exist in dataset headers
    avail_cols = _collect_available_columns(path, rows)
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
        if not isinstance(raw_c, str) or not raw_c.strip():
            raise LoaderError(f"[{label}].metadata_cols[{logical_k!r}] must be a non-empty string")
        if raw_c not in avail_cols:
            raise LoaderError(
                f"Configured metadata column {raw_c!r} (for {logical_k!r}) missing in {label}; "
                f"available: {sorted(avail_cols)}"
            )

    # P0-03: Never silently guess 'amount' when notional/amount cols are present alongside fee/funding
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


def _infer_bar_ns(ts_ns_list: list[int]) -> int:
    if len(ts_ns_list) < 2:
        return 3600 * NS_PER_SEC
    diffs = sorted(
        ts_ns_list[i + 1] - ts_ns_list[i]
        for i in range(min(len(ts_ns_list) - 1, 500))
        if ts_ns_list[i + 1] > ts_ns_list[i]
    )
    if not diffs:
        raise LoaderError("OHLCV timestamps are not strictly increasing")
    return diffs[len(diffs) // 2]


def _ohlc_equal(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    return all(abs(x - y) <= 1e-12 * max(1.0, abs(x), abs(y)) for x, y in zip(a, b))


def load_ohlcv(cfg: dict[str, Any], base_dir: Path, label: str) -> dict[str, BarSeries]:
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
    ts_unit = str(cfg.get("timestamp_unit", "auto"))
    naive_tz = str(cfg.get("naive_timezone", "UTC"))

    cols = [ts_col, open_col, high_col, low_col, close_col]
    if domain_col:
        cols.append(domain_col)
    rows = read_records(path, columns=cols if path.suffix.lower() == ".parquet" else None)
    if not rows:
        raise LoaderError(f"OHLCV dataset is empty ({label}): {path}")

    # P0-01: Validate ALL required and explicitly configured optional columns (including domain_col!)
    avail_cols = _collect_available_columns(path, rows)
    for col in (ts_col, open_col, high_col, low_col, close_col):
        _require_col_in(avail_cols, col, label)
    if domain_col:
        _require_col_in(avail_cols, domain_col, label)

    grouped: dict[str, list[tuple[int, float, float, float, float, int]]] = {}
    for idx, row in enumerate(rows, start=1):
        ts_ns = parse_timestamp_ns(row.get(ts_col), ts_col, idx, timestamp_unit=ts_unit, naive_timezone=naive_tz)
        op = to_float(row.get(open_col), open_col, idx)
        hi = to_float(row.get(high_col), high_col, idx)
        lo = to_float(row.get(low_col), low_col, idx)
        cl = to_float(row.get(close_col), close_col, idx)

        # P0-09: Strict positive OHLC and invariant low <= min(open, close) <= max(open, close) <= high
        if op <= 0.0 or hi <= 0.0 or lo <= 0.0 or cl <= 0.0:
            raise LoaderError(
                f"Non-positive OHLC price (o={op}, h={hi}, l={lo}, c={cl}) in {label} at row {idx}"
            )
        body_lo = min(op, cl)
        body_hi = max(op, cl)
        if hi < lo or lo > body_lo + 1e-12 or hi < body_hi - 1e-12:
            raise LoaderError(
                f"Invalid OHLCV bar invariant (o={op}, h={hi}, l={lo}, c={cl}; "
                f"require low <= min(open,close) <= max(open,close) <= high) in {label} at row {idx}"
            )

        if domain_col:
            raw_dom = row.get(domain_col)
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

        grouped.setdefault(dom, []).append((ts_ns, op, hi, lo, cl, idx))

    result: dict[str, BarSeries] = {}
    for dom, items in grouped.items():
        items.sort(key=lambda x: (x[0], x[5]))
        dedup: list[tuple[int, float, float, float, float, int]] = []
        for item in items:
            if dedup and dedup[-1][0] == item[0]:
                prev = dedup[-1]
                if not _ohlc_equal((prev[1], prev[2], prev[3], prev[4]), (item[1], item[2], item[3], item[4])):
                    raise LoaderError(
                        f"Conflicting duplicate OHLCV bar at timestamp {item[0] / NS_PER_SEC} for domain {dom!r} "
                        f"in {label} (rows {prev[5]} and {item[5]})"
                    )
                continue
            dedup.append(item)

        ts_ns_list = [x[0] for x in dedup]
        ts_list = [x / NS_PER_SEC for x in ts_ns_list]
        bar_ns = sec_to_ns(float(explicit_bar_sec)) if explicit_bar_sec is not None else _infer_bar_ns(ts_ns_list)
        bar_sec = bar_ns / NS_PER_SEC
        result[dom] = BarSeries(
            domain=dom,
            ts_convention=ts_convention,
            bar_seconds=bar_sec,
            ts=ts_list,
            open=[x[1] for x in dedup],
            high=[x[2] for x in dedup],
            low=[x[3] for x in dedup],
            close=[x[4] for x in dedup],
            ts_ns=ts_ns_list,
            bar_ns=bar_ns,
        )
    return result


def load_features(cfg: dict[str, Any], base_dir: Path, trades: list[TradeRecord]) -> FeatureTable:
    path = resolve_data_path(cfg.get("file"), base_dir)
    rows = read_records(path)
    if not rows:
        raise LoaderError(f"Features dataset is empty: {path}")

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
    ts_unit = str(cfg.get("timestamp_unit", "auto"))
    naive_tz = str(cfg.get("naive_timezone", "UTC"))

    avail_cols = _collect_available_columns(path, rows)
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

    if explicit_cols is not None:
        feature_names = [str(c) for c in explicit_cols]
        for col in feature_names:
            _require_col_in(avail_cols, col, "inputs.features")
    else:
        ordered_cols = read_headers(path) if path.suffix.lower() == ".csv" else list(rows[0].keys())
        feature_names = [k for k in ordered_cols if k not in meta_cols]
    if not feature_names:
        raise LoaderError("No numeric feature columns found in inputs.features")

    trades_by_key = {(t.domain, t.trade_id): t for t in trades}
    trades_by_tid: dict[str, list[TradeRecord]] = {}
    for t in trades:
        trades_by_tid.setdefault(t.trade_id, []).append(t)

    rows_by_tid: dict[str, list[float | None]] = {}
    rows_by_key: dict[tuple[str, str], list[float | None]] = {}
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

        # P0-02: Exact integer nanosecond causality gate — zero future tolerance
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
    audit = {
        "feature_rows": len(rows),
        "matched_trades": matched_trades_n,
        "usable_matched_trades": usable_matched_n,
        "trades_missing_features": len(trades) - matched_trades_n,
        "orphan_feature_rows": orphan_feature_rows,
        "domain_mismatch_rows": domain_mismatch_rows,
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
