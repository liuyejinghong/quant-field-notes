"""Structured dataset loaders for overfit-guard layers (L1-L6)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from io_formats import (
    LoaderError,
    read_records,
    resolve_data_path,
    to_bool,
    to_float,
    to_log_return,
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
    "read_records",
    "resolve_data_path",
]


@dataclass(frozen=True)
class PeriodReturnMatrix:
    periods: list[str]
    baseline_name: str
    baseline_log: list[float]
    trials_log: dict[str, list[float]]
    return_type: str
    block_labels: list[str] | None
    group_labels: list[str] | None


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
    rows = read_records(path)
    if not rows:
        raise LoaderError(f"Period returns file is empty: {path}")

    fmt = spec.get("format", "wide")
    return_type = spec.get("return_type", "log")
    period_col = spec.get("period_col", "period")
    baseline_col = spec.get("baseline_col", "baseline")
    block_col = spec.get("block_col")
    group_col = spec.get("group_col")

    if fmt == "wide":
        headers = list(rows[0].keys())
        if period_col not in headers:
            raise LoaderError(f"Missing period_col {period_col!r} in {path}")
        if baseline_col not in headers:
            raise LoaderError(f"Missing baseline_col {baseline_col!r} in {path}")
        meta_cols = {period_col, baseline_col}
        if block_col:
            if block_col not in headers:
                raise LoaderError(f"Missing block_col {block_col!r} in {path}")
            meta_cols.add(block_col)
        if group_col:
            if group_col not in headers:
                raise LoaderError(f"Missing group_col {group_col!r} in {path}")
            meta_cols.add(group_col)

        trial_cols = spec.get("trial_cols") or [c for c in headers if c not in meta_cols]
        for col in trial_cols:
            if col not in headers:
                raise LoaderError(f"Missing trial column {col!r} in {path}")
        if not trial_cols:
            raise LoaderError(f"No trial columns found in {path}")

        periods: list[str] = []
        seen_periods: set[str] = set()
        base_log: list[float] = []
        trials_log: dict[str, list[float]] = {c: [] for c in trial_cols}
        blocks: list[str] | None = [] if block_col else None
        groups: list[str] | None = [] if group_col else None

        for idx, row in enumerate(rows):
            p = str(row[period_col])
            if p in seen_periods:
                raise LoaderError(f"Duplicate period {p!r} at row {idx} in {path}")
            seen_periods.add(p)
            periods.append(p)
            b_val = to_float(row[baseline_col], baseline_col, idx)
            base_log.append(to_log_return(b_val, return_type, f"{baseline_col}[{idx}]"))
            for col in trial_cols:
                t_val = to_float(row[col], col, idx)
                trials_log[col].append(to_log_return(t_val, return_type, f"{col}[{idx}]"))
            if blocks is not None and block_col:
                blocks.append(str(row[block_col]))
            if groups is not None and group_col:
                groups.append(str(row[group_col]))

        return PeriodReturnMatrix(
            periods=periods,
            baseline_name=baseline_col,
            baseline_log=base_log,
            trials_log=trials_log,
            return_type=return_type,
            block_labels=blocks,
            group_labels=groups,
        )

    if fmt == "long":
        variant_col = spec.get("variant_col", "variant")
        return_col = spec.get("return_col", "return")
        periods_order: list[str] = []
        period_seen: set[str] = set()
        variants_order: list[str] = []
        variant_seen: set[str] = set()
        grid: dict[tuple[str, str], float] = {}
        block_map: dict[str, str] = {}
        group_map: dict[str, str] = {}

        for idx, row in enumerate(rows):
            for req in (period_col, variant_col, return_col):
                if req not in row:
                    raise LoaderError(f"Missing column {req!r} at row {idx} in {path}")
            p = str(row[period_col])
            v = str(row[variant_col])
            val = to_log_return(to_float(row[return_col], return_col, idx), return_type, f"{v}@{p}")
            if p not in period_seen:
                period_seen.add(p)
                periods_order.append(p)
            if v not in variant_seen:
                variant_seen.add(v)
                variants_order.append(v)
            if (p, v) in grid:
                raise LoaderError(f"Duplicate (period, variant)=({p!r}, {v!r}) at row {idx} in {path}")
            grid[(p, v)] = val
            if block_col and block_col in row:
                block_map[p] = str(row[block_col])
            if group_col and group_col in row:
                group_map[p] = str(row[group_col])

        if baseline_col not in variant_seen:
            raise LoaderError(f"Baseline variant {baseline_col!r} not found in long table {path}")
        trial_names = spec.get("trial_cols") or [v for v in variants_order if v != baseline_col]
        if not trial_names:
            raise LoaderError(f"No non-baseline trial variants found in long table {path}")

        base_log = []
        trials_log = {t: [] for t in trial_names}
        for p in periods_order:
            if (p, baseline_col) not in grid:
                raise LoaderError(f"Missing baseline return for period {p!r} in {path}")
            base_log.append(grid[(p, baseline_col)])
            for t in trial_names:
                if (p, t) not in grid:
                    raise LoaderError(f"Missing return for variant {t!r} at period {p!r} in {path}")
                trials_log[t].append(grid[(p, t)])

        return PeriodReturnMatrix(
            periods=periods_order,
            baseline_name=baseline_col,
            baseline_log=base_log,
            trials_log=trials_log,
            return_type=return_type,
            block_labels=[block_map[p] for p in periods_order] if block_col else None,
            group_labels=[group_map[p] for p in periods_order] if group_col else None,
        )

    raise LoaderError(f"Unsupported period_returns format {fmt!r}; expected 'wide' or 'long'")


def load_trade_cycles(spec: dict[str, Any], base_dir: Path) -> TradeCycleTable:
    """Load per-trade cycle returns from a paired table or two per-variant files."""
    scale = 0.01 if spec.get("return_unit", "decimal") == "percent" else 1.0
    id_col = spec.get("id_col", "trade_id")
    period_col = spec.get("period_col")

    if "file" in spec:
        path = resolve_data_path(spec["file"], base_dir)
        rows = read_records(path)
        if not rows:
            raise LoaderError(f"Trade cycles file is empty: {path}")
        b_col = spec.get("baseline_col", "baseline_ret")
        c_col = spec.get("candidate_col", "candidate_ret")
        b_eq_col = spec.get("baseline_equity_col")
        c_eq_col = spec.get("candidate_equity_col")

        ids, b1x, c1x, beq, ceq = [], [], [], [], []
        seen_ids: set[str] = set()
        periods: list[str] | None = [] if period_col else None
        for idx, row in enumerate(rows):
            if id_col in row:
                tid = str(row[id_col])
                if tid in seen_ids:
                    raise LoaderError(f"Duplicate trade_id {tid!r} at row {idx} in {path}")
                seen_ids.add(tid)
            else:
                tid = str(idx)
            ids.append(tid)
            bv = to_float(row[b_col], b_col, idx) * scale
            cv = to_float(row[c_col], c_col, idx) * scale
            b1x.append(bv)
            c1x.append(cv)
            beq.append(to_float(row[b_eq_col], b_eq_col, idx) * scale if b_eq_col and b_eq_col in row else bv)
            ceq.append(to_float(row[c_eq_col], c_eq_col, idx) * scale if c_eq_col and c_eq_col in row else cv)
            if periods is not None and period_col:
                periods.append(str(row[period_col]))
        return TradeCycleTable(ids, b1x, c1x, beq, ceq, periods, len(ids), 0, 0)

    b_path = resolve_data_path(spec["baseline_file"], base_dir)
    c_path = resolve_data_path(spec["candidate_file"], base_dir)
    ret_col = spec.get("return_col", "return")
    eq_col = spec.get("equity_return_col")

    def _index_file(path: Path) -> tuple[dict[str, tuple[float, float]], dict[str, str]]:
        recs = read_records(path)
        out: dict[str, tuple[float, float]] = {}
        pmap: dict[str, str] = {}
        for idx, row in enumerate(recs):
            if id_col not in row:
                raise LoaderError(f"Missing id_col {id_col!r} at row {idx} in {path}")
            tid = str(row[id_col])
            if tid in out:
                raise LoaderError(f"Duplicate trade_id {tid!r} at row {idx} in {path}")
            r1 = to_float(row[ret_col], ret_col, idx) * scale
            re_val = to_float(row[eq_col], eq_col, idx) * scale if eq_col and eq_col in row else r1
            out[tid] = (r1, re_val)
            if period_col and period_col in row:
                pmap[tid] = str(row[period_col])
        return out, pmap

    b_map, b_pmap = _index_file(b_path)
    c_map, c_pmap = _index_file(c_path)
    all_ids = sorted(set(b_map) | set(c_map))
    if not all_ids:
        raise LoaderError("No trades found across baseline_file and candidate_file")
    b1x, c1x, beq, ceq = [], [], [], []
    periods_list: list[str] | None = [] if period_col else None
    for tid in all_ids:
        bv, bve = b_map.get(tid, (0.0, 0.0))
        cv, cve = c_map.get(tid, (0.0, 0.0))
        b1x.append(bv)
        c1x.append(cv)
        beq.append(bve)
        ceq.append(cve)
        if periods_list is not None:
            periods_list.append(c_pmap.get(tid, b_pmap.get(tid, "")))

    return TradeCycleTable(
        trade_ids=all_ids,
        baseline_1x=b1x,
        candidate_1x=c1x,
        baseline_eq=beq,
        candidate_eq=ceq,
        periods=periods_list,
        inner_shared=len(set(b_map) & set(c_map)),
        cand_only=len(set(c_map) - set(b_map)),
        base_only=len(set(b_map) - set(c_map)),
    )


def load_param_grid(spec: dict[str, Any], base_dir: Path) -> ParamGridData:
    """Load 1D/2D+ parameter grid table for Layer 5 plateau and cliff checks."""
    path = resolve_data_path(spec["file"], base_dir)
    rows = read_records(path)
    if not rows:
        raise LoaderError(f"Parameter grid file is empty: {path}")
    param_cols = list(spec["param_cols"])
    metric_col = spec.get("metric_col", "metric")
    parsed: list[dict[str, float]] = []
    for idx, row in enumerate(rows):
        entry: dict[str, float] = {}
        for col in param_cols:
            if col not in row:
                raise LoaderError(f"Missing parameter column {col!r} in {path}")
            entry[col] = to_float(row[col], col, idx)
        if metric_col not in row:
            raise LoaderError(f"Missing metric column {metric_col!r} in {path}")
        entry[metric_col] = to_float(row[metric_col], metric_col, idx)
        parsed.append(entry)
    cand_params = (
        {k: float(v) for k, v in spec["candidate_params"].items()}
        if spec.get("candidate_params") is not None
        else None
    )
    base_metric = float(spec["baseline_metric"]) if spec.get("baseline_metric") is not None else None
    return ParamGridData(param_cols, metric_col, parsed, base_metric, cand_params)


def load_friction_stress(spec: dict[str, Any], base_dir: Path) -> FrictionStressData:
    """Load execution friction / cost stress perturbation table."""
    path = resolve_data_path(spec["file"], base_dir)
    rows = read_records(path)
    if not rows:
        raise LoaderError(f"Friction stress file is empty: {path}")
    mult_col = spec.get("multiplier_col", "multiplier")
    metric_col = spec.get("metric_col", "metric")
    base_col = spec.get("baseline_metric_col")
    bps_col = spec.get("extra_bps_col")
    label_col = spec.get("label_col")
    parsed: list[dict[str, Any]] = []
    for idx, row in enumerate(rows):
        if mult_col not in row or metric_col not in row:
            raise LoaderError(f"Friction row {idx} missing {mult_col!r} or {metric_col!r}")
        item: dict[str, Any] = {
            "multiplier": to_float(row[mult_col], mult_col, idx),
            "metric": to_float(row[metric_col], metric_col, idx),
        }
        if base_col and base_col in row and row[base_col] != "":
            item["baseline_metric"] = to_float(row[base_col], base_col, idx)
        if bps_col and bps_col in row and row[bps_col] != "":
            item["extra_bps"] = to_float(row[bps_col], bps_col, idx)
        if label_col and label_col in row:
            item["label"] = str(row[label_col])
        parsed.append(item)
    parsed.sort(key=lambda r: r["multiplier"])
    return FrictionStressData(parsed)


def load_transfer_matrix(spec: dict[str, Any], base_dir: Path) -> TransferData:
    """Load untouched cross-domain / cross-asset transferability table."""
    path = resolve_data_path(spec["file"], base_dir)
    rows = read_records(path)
    if not rows:
        raise LoaderError(f"Transfer matrix file is empty: {path}")
    domain_col = spec.get("domain_col", "domain")
    cand_col = spec.get("candidate_col", "candidate_metric")
    base_col = spec.get("baseline_col")
    src_col = spec.get("is_source_col")
    untouched_col = spec.get("untouched_col")
    source_domain = spec.get("source_domain")

    parsed: list[dict[str, Any]] = []
    seen_domains: set[str] = set()
    for idx, row in enumerate(rows):
        if domain_col not in row or cand_col not in row:
            raise LoaderError(f"Transfer row {idx} missing {domain_col!r} or {cand_col!r}")
        domain = str(row[domain_col])
        if domain in seen_domains:
            raise LoaderError(f"Duplicate domain {domain!r} at row {idx} in {path}")
        seen_domains.add(domain)
        is_src = (
            (domain == source_domain)
            if source_domain is not None
            else (to_bool(row[src_col], False) if src_col and src_col in row else False)
        )
        if untouched_col is not None:
            raw_u = row.get(untouched_col)
            if untouched_col not in row or raw_u is None or str(raw_u).strip() == "":
                untouched: bool | None = None
            else:
                untouched = to_bool(raw_u)
        else:
            untouched = not is_src
        item: dict[str, Any] = {
            "domain": domain,
            "candidate_metric": to_float(row[cand_col], cand_col, idx),
            "is_source": is_src,
            "untouched": untouched,
        }
        if base_col and base_col in row and row[base_col] != "":
            item["baseline_metric"] = to_float(row[base_col], base_col, idx)
        parsed.append(item)
    return TransferData(parsed)
