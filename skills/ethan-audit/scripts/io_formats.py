"""Low-level file format readers (CSV, JSON, JSONL, optional Parquet) & coercions."""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any


class LoaderError(ValueError):
    """Raised when an input dataset is missing, malformed, or incompatible."""


def resolve_data_path(raw_path: str, base_dir: Path) -> Path:
    path = Path(raw_path)
    if not path.is_absolute():
        path = (base_dir / path).resolve()
    if not path.is_file():
        raise LoaderError(f"Data file not found: {path}")
    return path


def _load_parquet_rows(path: Path) -> list[dict[str, Any]]:
    try:
        import pyarrow.parquet as pq  # type: ignore[import-not-found]
    except ImportError as exc:
        raise LoaderError(
            f"Parquet file {path.name!r} requested, but optional dependency "
            "'pyarrow' is not installed. Convert to CSV/JSON/JSONL or install pyarrow."
        ) from exc
    table = pq.read_table(path)
    return list(table.to_pylist())


def read_records(path: Path) -> list[dict[str, Any]]:
    """Read a tabular dataset from .csv, .json, .jsonl/.ndjson, or .parquet."""
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames:
                raise LoaderError(f"CSV file has no header row: {path}")
            return [dict(row) for row in reader]
    if suffix == ".json":
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, list):
            if not all(isinstance(item, dict) for item in raw):
                raise LoaderError(f"JSON list in {path} must contain objects")
            return raw
        if isinstance(raw, dict):
            for key in ("rows", "records", "data"):
                if isinstance(raw.get(key), list):
                    return raw[key]
            if raw and all(isinstance(v, list) for v in raw.values()):
                lengths = {len(v) for v in raw.values()}
                if len(lengths) != 1:
                    raise LoaderError(f"Column-oriented JSON in {path} has mismatched lengths")
                n = next(iter(lengths))
                keys = list(raw.keys())
                return [{k: raw[k][i] for k in keys} for i in range(n)]
        raise LoaderError(f"Unsupported JSON table structure in {path}")
    if suffix in (".jsonl", ".ndjson"):
        rows: list[dict[str, Any]] = []
        with path.open("r", encoding="utf-8") as handle:
            for lineno, line in enumerate(handle, start=1):
                text = line.strip()
                if not text:
                    continue
                obj = json.loads(text)
                if not isinstance(obj, dict):
                    raise LoaderError(f"JSONL line {lineno} in {path} is not an object")
                rows.append(obj)
        return rows
    if suffix == ".parquet":
        return _load_parquet_rows(path)
    raise LoaderError(
        f"Unsupported data format {suffix!r} for {path}; expected .csv, .json, .jsonl, or .parquet"
    )


def to_float(value: Any, field: str, row_idx: int) -> float:
    if value is None or value == "":
        raise LoaderError(f"Missing numeric value for {field!r} at row {row_idx}")
    try:
        num = float(value)
    except (TypeError, ValueError) as exc:
        raise LoaderError(f"Invalid float {value!r} for {field!r} at row {row_idx}") from exc
    if not math.isfinite(num):
        raise LoaderError(f"Non-finite float {value!r} for {field!r} at row {row_idx}")
    return num


def to_bool(value: Any, default: bool = False) -> bool:
    if value is None or value == "":
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    text = str(value).strip().lower()
    if text in ("1", "true", "yes", "y"):
        return True
    if text in ("0", "false", "no", "n"):
        return False
    raise LoaderError(f"Invalid boolean value: {value!r}")


def to_log_return(val: float, return_type: str, context: str) -> float:
    if return_type == "log":
        return val
    if val <= -1.0:
        raise LoaderError(f"Simple return <= -1.0 ({val}) cannot convert to log-return ({context})")
    return math.log1p(val)
