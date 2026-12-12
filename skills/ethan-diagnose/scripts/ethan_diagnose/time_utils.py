"""High-precision integer-nanosecond timestamp parsing, timezone policy, and trade side helpers."""

from __future__ import annotations

import math
import re
from datetime import datetime, timedelta, timezone, tzinfo
from decimal import Decimal, InvalidOperation
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .records import LoaderError

NS_PER_US = 1_000
NS_PER_MS = 1_000_000
NS_PER_SEC = 1_000_000_000

_EPOCH_UTC = datetime(1970, 1, 1, tzinfo=timezone.utc)
_INT_RE = re.compile(r"^[+-]?\d+$")
_NUM_RE = re.compile(r"^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$")
_OFFSET_RE = re.compile(r"^(?:UTC)?([+-])(\d{1,2})(?::?(\d{2}))?$", re.IGNORECASE)
_ISO_FRAC_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2})\.(\d+)([Zz]|[+-]\d{2}:?\d{2})?$"
)

VALID_TIMESTAMP_UNITS = ("auto", "s", "ms", "us", "ns")


def resolve_naive_timezone(spec: Any, label: str = "naive_timezone") -> tzinfo | None:
    """Resolve naive_timezone policy: 'reject' -> None, 'UTC' / offset / IANA name -> tzinfo."""
    if not isinstance(spec, str) or not spec.strip():
        raise ValueError(f"{label} must be a non-empty string, got {spec!r}")
    s = spec.strip()
    if s.lower() == "reject":
        return None
    if s.upper() in ("UTC", "Z"):
        return timezone.utc
    m = _OFFSET_RE.match(s)
    if m:
        sign = 1 if m.group(1) == "+" else -1
        hours = int(m.group(2))
        minutes = int(m.group(3) or "0")
        if hours > 23 or minutes > 59:
            raise ValueError(f"Invalid UTC offset for {label}: {spec!r}")
        return timezone(sign * timedelta(hours=hours, minutes=minutes))
    try:
        return ZoneInfo(s)
    except ZoneInfoNotFoundError as exc:
        raise ValueError(f"Unknown timezone for {label}: {spec!r}") from exc


def parse_side(value: Any, row_idx: int) -> int:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value > 0:
            return 1
        if value < 0:
            return -1
    text = str(value or "").strip().lower()
    if text in ("long", "buy", "b", "1", "+1", "up"):
        return 1
    if text in ("short", "sell", "s", "-1", "down"):
        return -1
    raise LoaderError(f"Invalid trade side {value!r} at row {row_idx}; expected long/short/buy/sell/+1/-1")


def _unit_scale_ns(abs_val: float | int, timestamp_unit: str) -> int:
    if timestamp_unit == "ns":
        return 1
    if timestamp_unit == "us":
        return NS_PER_US
    if timestamp_unit == "ms":
        return NS_PER_MS
    if timestamp_unit == "s":
        return NS_PER_SEC
    if abs_val >= 10**17:
        return 1
    if abs_val >= 10**14:
        return NS_PER_US
    if abs_val >= 10**11:
        return NS_PER_MS
    return NS_PER_SEC


def _dt_to_utc_ns(dt: datetime, extra_ns: int = 0) -> int:
    dt_utc = dt.astimezone(timezone.utc)
    delta = dt_utc - _EPOCH_UTC
    return ((delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds) * 1_000 + extra_ns


def parse_timestamp_ns(
    value: Any,
    field: str,
    row_idx: int,
    *,
    timestamp_unit: str = "auto",
    naive_timezone: str = "UTC",
) -> int:
    """Parse ISO-8601 string, datetime, or Unix s/ms/us/ns epoch into exact UTC integer nanoseconds."""
    if value is None or value == "":
        raise LoaderError(f"Missing timestamp for {field!r} at row {row_idx}")
    if isinstance(value, bool):
        raise LoaderError(f"Boolean not allowed for timestamp {field!r} at row {row_idx}")

    if isinstance(value, datetime):
        if value.tzinfo is None:
            tz = resolve_naive_timezone(naive_timezone)
            if tz is None:
                raise LoaderError(
                    f"Naive timestamp {value!r} for {field!r} at row {row_idx} rejected by naive_timezone='reject'"
                )
            value = value.replace(tzinfo=tz)
        return _dt_to_utc_ns(value)

    if isinstance(value, int):
        scale = _unit_scale_ns(abs(value), timestamp_unit)
        return value * scale

    if isinstance(value, float):
        if not math.isfinite(value):
            raise LoaderError(f"Non-finite timestamp {value!r} for {field!r} at row {row_idx}")
        scale = _unit_scale_ns(abs(value), timestamp_unit)
        try:
            return int((Decimal(str(value)) * Decimal(scale)).to_integral_value())
        except (InvalidOperation, ValueError) as exc:
            raise LoaderError(f"Invalid numeric timestamp {value!r} for {field!r} at row {row_idx}") from exc

    text = str(value).strip()
    if not text:
        raise LoaderError(f"Missing timestamp for {field!r} at row {row_idx}")

    if _INT_RE.match(text):
        ival = int(text)
        scale = _unit_scale_ns(abs(ival), timestamp_unit)
        return ival * scale

    if _NUM_RE.match(text):
        try:
            dval = Decimal(text)
        except InvalidOperation as exc:
            raise LoaderError(f"Invalid numeric timestamp {value!r} for {field!r} at row {row_idx}") from exc
        if not dval.is_finite():
            raise LoaderError(f"Non-finite timestamp {value!r} for {field!r} at row {row_idx}")
        scale = _unit_scale_ns(float(abs(dval)), timestamp_unit)
        return int((dval * Decimal(scale)).to_integral_value())

    extra_ns = 0
    norm = text
    m_frac = _ISO_FRAC_RE.match(text)
    if m_frac:
        base_part, frac_digits, tz_part = m_frac.group(1), m_frac.group(2), m_frac.group(3) or ""
        padded = (frac_digits + "000000000")[:9]
        us_part = padded[:6]
        extra_ns = int(padded[6:9])
        norm = f"{base_part}.{us_part}{tz_part}"

    norm = norm.replace(" ", "T")
    if norm.endswith("Z") or norm.endswith("z"):
        norm = norm[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(norm)
    except ValueError as exc:
        raise LoaderError(f"Invalid timestamp {value!r} for {field!r} at row {row_idx}") from exc

    if dt.tzinfo is None:
        tz = resolve_naive_timezone(naive_timezone)
        if tz is None:
            raise LoaderError(
                f"Naive ISO timestamp {value!r} for {field!r} at row {row_idx} rejected by naive_timezone='reject'; "
                "add explicit timezone offset or configure naive_timezone."
            )
        dt = dt.replace(tzinfo=tz)

    return _dt_to_utc_ns(dt, extra_ns=extra_ns)


def parse_timestamp_us(
    value: Any,
    field: str,
    row_idx: int,
    *,
    timestamp_unit: str = "auto",
    naive_timezone: str = "UTC",
) -> int:
    """Parse timestamp into exact integer UTC microseconds."""
    return parse_timestamp_ns(
        value,
        field,
        row_idx,
        timestamp_unit=timestamp_unit,
        naive_timezone=naive_timezone,
    ) // NS_PER_US


def parse_timestamp_sec(
    value: Any,
    field: str,
    row_idx: int,
    *,
    timestamp_unit: str = "auto",
    naive_timezone: str = "UTC",
) -> float:
    """Parse timestamp into UTC epoch seconds (float)."""
    return (
        parse_timestamp_ns(
            value,
            field,
            row_idx,
            timestamp_unit=timestamp_unit,
            naive_timezone=naive_timezone,
        )
        / NS_PER_SEC
    )


def sec_to_ns(ts_sec: float | int) -> int:
    if isinstance(ts_sec, int):
        return ts_sec * NS_PER_SEC
    return int(round(ts_sec * NS_PER_SEC))


def format_utc_iso(ts_sec: float) -> str:
    return datetime.fromtimestamp(ts_sec, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
