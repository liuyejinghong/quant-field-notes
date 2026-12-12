"""Shared zero-dependency tabular I/O, strict coercions, and atomic JSON/text writers.

Single source of truth: tools/skill_core/records.py
Synced into skills/ethan-audit/scripts/ethan_audit/records.py and
skills/ethan-diagnose/scripts/ethan_diagnose/records.py via tools/sync_skill_core.py.
"""

from __future__ import annotations

import csv
import json
import math
import os
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any


class LoaderError(ValueError):
    """Raised when an input dataset is missing, malformed, or violates schema/causality."""


def resolve_data_path(raw_path: Any, base_dir: Path) -> Path:
    if not isinstance(raw_path, str) or not raw_path.strip():
        raise LoaderError(f"Data path must be a non-empty string, got {raw_path!r}")
    path = Path(raw_path)
    if not path.is_absolute():
        path = (base_dir / path).resolve()
    if not path.is_file():
        raise LoaderError(f"Data file not found: {path}")
    return path


def _validate_csv_headers(raw_headers: list[str], path: Path) -> list[str]:
    if not raw_headers:
        raise LoaderError(f"CSV file has no header row: {path}")
    seen: set[str] = set()
    cleaned: list[str] = []
    for idx, col in enumerate(raw_headers):
        name = col.strip()
        if not name:
            raise LoaderError(f"CSV file {path} has an empty header name at column index {idx}")
        if name in seen:
            raise LoaderError(f"CSV file {path} has duplicate header {name!r}")
        seen.add(name)
        cleaned.append(name)
    return cleaned


def _iter_parquet_rows(path: Path, columns: list[str] | None = None) -> Iterator[dict[str, Any]]:
    try:
        import pyarrow.parquet as pq  # type: ignore[import-not-found]
    except ImportError as exc:
        raise LoaderError(
            f"Parquet file {path.name!r} requested, but optional dependency "
            "'pyarrow' is not installed. Convert to CSV/JSON/JSONL or install pyarrow."
        ) from exc
    try:
        pf = pq.ParquetFile(path)
        for batch in pf.iter_batches(columns=columns):
            for row in batch.to_pylist():
                yield row
    except Exception as exc:
        if isinstance(exc, LoaderError):
            raise
        raise LoaderError(f"Failed reading Parquet file {path}: {exc}") from exc


def iter_records(path: Path, columns: list[str] | None = None) -> Iterator[dict[str, Any]]:
    """Stream rows as dicts from .csv, .json, .jsonl/.ndjson, or .parquet with strict header checks."""
    suffix = path.suffix.lower()
    keep = set(columns) if columns is not None else None

    if suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            try:
                raw_headers = next(reader)
            except StopIteration as exc:
                raise LoaderError(f"CSV file has no header row: {path}") from exc
            headers = _validate_csv_headers(raw_headers, path)
            n_cols = len(headers)
            selected = [(i, h) for i, h in enumerate(headers) if keep is None or h in keep]
            for lineno, values in enumerate(reader, start=2):
                if not values or all(not cell.strip() for cell in values):
                    continue
                if len(values) != n_cols:
                    raise LoaderError(
                        f"CSV row {lineno} in {path} has {len(values)} fields, expected {n_cols}"
                    )
                yield {h: values[i] for i, h in selected}
        return

    if suffix == ".json":
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise LoaderError(f"Invalid JSON in {path} (line {exc.lineno}, col {exc.colno}): {exc.msg}") from exc
        if isinstance(raw, list):
            for idx, item in enumerate(raw):
                if not isinstance(item, dict):
                    raise LoaderError(f"JSON list element {idx} in {path} is not an object")
                yield item if keep is None else {k: v for k, v in item.items() if k in keep}
            return
        if isinstance(raw, dict):
            for key in ("rows", "records", "data"):
                if isinstance(raw.get(key), list):
                    for idx, item in enumerate(raw[key]):
                        if not isinstance(item, dict):
                            raise LoaderError(f"JSON {key!r}[{idx}] in {path} is not an object")
                        yield item if keep is None else {k: v for k, v in item.items() if k in keep}
                    return
            if raw and all(isinstance(v, list) for v in raw.values()):
                lengths = {len(v) for v in raw.values()}
                if len(lengths) != 1:
                    raise LoaderError(f"Column-oriented JSON in {path} has mismatched lengths")
                n = next(iter(lengths))
                keys = [k for k in raw.keys() if keep is None or k in keep]
                for i in range(n):
                    yield {k: raw[k][i] for k in keys}
                return
        raise LoaderError(f"Unsupported JSON table structure in {path}")

    if suffix in (".jsonl", ".ndjson"):
        with path.open("r", encoding="utf-8") as handle:
            for lineno, line in enumerate(handle, start=1):
                text = line.strip()
                if not text:
                    continue
                try:
                    obj = json.loads(text)
                except json.JSONDecodeError as exc:
                    raise LoaderError(f"Invalid JSONL at line {lineno} in {path}: {exc.msg}") from exc
                if not isinstance(obj, dict):
                    raise LoaderError(f"JSONL line {lineno} in {path} is not an object")
                yield obj if keep is None else {k: v for k, v in obj.items() if k in keep}
        return

    if suffix == ".parquet":
        yield from _iter_parquet_rows(path, columns=columns)
        return

    raise LoaderError(
        f"Unsupported data format {suffix!r} for {path}; expected .csv, .json, .jsonl, or .parquet"
    )


def read_records(path: Path, columns: list[str] | None = None) -> list[dict[str, Any]]:
    """Read a tabular dataset into a list of dicts from .csv, .json, .jsonl/.ndjson, or .parquet."""
    return list(iter_records(path, columns=columns))


def read_headers(path: Path) -> list[str]:
    """Return validated header names for CSV, or union of keys for JSON/JSONL/Parquet."""
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            try:
                raw_headers = next(reader)
            except StopIteration as exc:
                raise LoaderError(f"CSV file has no header row: {path}") from exc
            return _validate_csv_headers(raw_headers, path)
    headers: list[str] = []
    seen: set[str] = set()
    for row in iter_records(path):
        for k in row.keys():
            if k not in seen:
                seen.add(k)
                headers.append(k)
    return headers


def to_float(value: Any, field: str, row_idx: int) -> float:
    if value is None or value == "":
        raise LoaderError(f"Missing numeric value for {field!r} at row {row_idx}")
    if isinstance(value, bool):
        raise LoaderError(f"Boolean not allowed for float field {field!r} at row {row_idx}")
    try:
        num = float(value)
    except (TypeError, ValueError) as exc:
        raise LoaderError(f"Invalid float {value!r} for {field!r} at row {row_idx}") from exc
    if not math.isfinite(num):
        raise LoaderError(f"Non-finite float {value!r} for {field!r} at row {row_idx}")
    return num


def to_optional_float(value: Any, field: str, row_idx: int) -> float | None:
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        raise LoaderError(f"Boolean not allowed for float field {field!r} at row {row_idx}")
    if isinstance(value, str) and value.strip().lower() in ("", "nan", "none", "null", "na"):
        return None
    try:
        num = float(value)
    except (TypeError, ValueError) as exc:
        raise LoaderError(f"Invalid float {value!r} for {field!r} at row {row_idx}") from exc
    if math.isnan(num):
        return None
    if not math.isfinite(num):
        raise LoaderError(f"Non-finite float {value!r} for {field!r} at row {row_idx}")
    return num


def to_bool(value: Any, default: bool = False) -> bool:
    if value is None or value == "":
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        if value in (0, 1):
            return bool(value)
        raise LoaderError(f"Invalid boolean integer {value!r}; expected 0 or 1")
    if isinstance(value, float):
        if math.isfinite(value) and value in (0.0, 1.0):
            return bool(int(value))
        raise LoaderError(f"Invalid boolean float {value!r}; expected 0 or 1")
    text = str(value).strip().lower()
    if text in ("1", "true", "yes", "y"):
        return True
    if text in ("0", "false", "no", "n"):
        return False
    raise LoaderError(f"Invalid boolean value: {value!r}")


def to_optional_bool(value: Any) -> bool | None:
    if value is None:
        return None
    if isinstance(value, str) and value.strip() == "":
        return None
    return to_bool(value)


def sanitize_json(obj: Any) -> Any:
    """Recursively convert non-finite floats to None so strict RFC 8259 serialization never fails."""
    if isinstance(obj, float):
        return None if not math.isfinite(obj) else obj
    if isinstance(obj, dict):
        return {k: sanitize_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize_json(v) for v in obj]
    return obj


def dump_strict_json(payload: Any, *, compact: bool = False) -> str:
    clean = sanitize_json(payload)
    if compact:
        return json.dumps(clean, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return json.dumps(clean, ensure_ascii=False, indent=2, allow_nan=False)


def atomic_write_text(path: Path, text: str) -> None:
    """Atomically write UTF-8 text via a sibling temporary file + os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise
