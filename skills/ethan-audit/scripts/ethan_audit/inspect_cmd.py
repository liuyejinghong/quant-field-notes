"""Input inspection, unresolved-locked draft generation, and draft/CLI config resolution."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import ConfigError, PreconditionError, validate_config_dict
from .contract import (
    DRAFT_VERSION,
    build_dataset_hash,
    build_inspect_draft,
    sha256_file,
)
from .records import atomic_write_text, dump_strict_json, iter_records, read_headers, resolve_data_path

_META_COLS = frozenset({"period", "block", "group", "year", "return_type", "return_unit"})


def _inspect_tabular_file(raw_path: Path, role: str) -> tuple[dict[str, Any], dict[str, Any]]:
    resolved = resolve_data_path(str(raw_path), Path.cwd())
    headers = read_headers(resolved)
    row_count = 0
    first_period: str | None = None
    last_period: str | None = None
    has_period_col = "period" in headers
    for row in iter_records(resolved):
        row_count += 1
        if has_period_col:
            p = str(row.get("period", "")).strip()
            if p:
                if first_period is None:
                    first_period = p
                last_period = p
    digest = sha256_file(resolved)
    summary: dict[str, Any] = {
        "file": str(resolved),
        "column_count": len(headers),
        "headers": headers[:30],
        "row_count": row_count,
        "sha256": digest,
    }
    if len(headers) > 30:
        summary["headers_truncated"] = len(headers) - 30
    if first_period is not None:
        summary["period_range"] = [first_period, last_period]
    if role == "period_returns":
        is_long = "variant" in headers and "return" in headers
        summary["detected_layout"] = "long" if is_long else "wide"
        if not is_long:
            candidates = [h for h in headers if h not in _META_COLS]
            summary["observed_series_columns"] = candidates[:25]
            summary["observed_series_count"] = len(candidates)
    return summary, {"role": role, "path": str(resolved), "sha256": digest}


def inspect_inputs(
    *,
    returns_file: Path | None = None,
    trades_file: Path | None = None,
    param_grid_file: Path | None = None,
    friction_file: Path | None = None,
    transfer_file: Path | None = None,
    draft_out: Path | None = None,
) -> dict[str, Any]:
    """Inspect exported data tables without guessing economic semantics; emit locked draft."""
    file_map = {
        "period_returns": returns_file,
        "trade_cycles": trades_file,
        "param_grid": param_grid_file,
        "friction_stress": friction_file,
        "cross_domain_transfer": transfer_file,
    }
    provided = {k: v for k, v in file_map.items() if v is not None}
    if not provided:
        raise ConfigError(
            "inspect requires at least one input file (--returns, --trades, --param-grid, --friction, or --transfer)",
            code="NO_INPUTS_PROVIDED",
        )

    inputs_summary: dict[str, Any] = {}
    hash_entries: list[dict[str, Any]] = []
    resolved: dict[str, Any] = {"project": {"name": "audit-draft"}, "inputs": {}, "analysis": {}, "provenance": {}}
    unresolved: list[str] = []

    for role, fpath in provided.items():
        summary, h_entry = _inspect_tabular_file(fpath, role)
        inputs_summary[role] = summary
        hash_entries.append(h_entry)
        hdrs = summary["headers"]

        if role == "period_returns":
            layout = summary.get("detected_layout", "wide")
            pr_res: dict[str, Any] = {"file": summary["file"], "format": layout}
            if "period" in hdrs:
                pr_res["period_col"] = "period"
            resolved["inputs"]["period_returns"] = pr_res
            unresolved.extend([
                "project.candidate",
                "project.baseline",
                "inputs.period_returns.return_type",
                "inputs.period_returns.return_unit",
                "analysis.periods_per_year",
                "provenance.holdout_status",
                "provenance.trial_count",
            ])
        elif role == "trade_cycles":
            tc_res: dict[str, Any] = {"file": summary["file"]}
            if "trade_id" in hdrs:
                tc_res["id_col"] = "trade_id"
            if "baseline_ret" in hdrs:
                tc_res["baseline_col"] = "baseline_ret"
            if "candidate_ret" in hdrs:
                tc_res["candidate_col"] = "candidate_ret"
            resolved["inputs"]["trade_cycles"] = tc_res
            unresolved.append("inputs.trade_cycles.return_unit")
        elif role == "param_grid":
            resolved["inputs"]["param_grid"] = {"file": summary["file"]}
            unresolved.extend([
                "inputs.param_grid.param_cols",
                "inputs.param_grid.metric_col",
            ])
        elif role == "friction_stress":
            fr_res: dict[str, Any] = {"file": summary["file"]}
            if "multiplier" in hdrs:
                fr_res["multiplier_col"] = "multiplier"
            if "metric" in hdrs:
                fr_res["metric_col"] = "metric"
            resolved["inputs"]["friction_stress"] = fr_res
            if "multiplier" not in hdrs:
                unresolved.append("inputs.friction_stress.multiplier_col")
            if "metric" not in hdrs:
                unresolved.append("inputs.friction_stress.metric_col")
        elif role == "cross_domain_transfer":
            tr_res: dict[str, Any] = {"file": summary["file"]}
            if "domain" in hdrs:
                tr_res["domain_col"] = "domain"
            if "untouched" in hdrs:
                tr_res["untouched_col"] = "untouched"
            resolved["inputs"]["cross_domain_transfer"] = tr_res
            unresolved.append("inputs.cross_domain_transfer.source_domain")
            if "untouched" not in hdrs:
                unresolved.append("inputs.cross_domain_transfer.untouched_col")

    unresolved = list(dict.fromkeys(unresolved))
    conditional: list[str] = []
    missing: dict[str, str] = {}
    if "period_returns" in provided:
        conditional.extend(["L1", "L2", "L3", "L4"])
    elif "trade_cycles" in provided:
        conditional.extend(["L1", "L3"])
        missing["L2"] = "period_returns"
        missing["L4"] = "period_returns"
    else:
        missing["L1"] = "period_returns_or_trade_cycles"
        missing["L2"] = "period_returns"
        missing["L3"] = "period_returns_or_trade_cycles"
        missing["L4"] = "period_returns"

    if "param_grid" in provided:
        conditional.append("L5")
    else:
        missing["L5"] = "param_grid"

    if "friction_stress" in provided:
        conditional.append("L6.friction")
    else:
        missing["L6.friction"] = "friction_stress"

    if "cross_domain_transfer" in provided:
        conditional.append("L6.transfer")
    else:
        missing["L6.transfer"] = "cross_domain_transfer"

    capabilities = {
        "conditional": list(dict.fromkeys(conditional)),
        "missing": missing,
    }
    fingerprint = build_dataset_hash(hash_entries)
    draft = build_inspect_draft(
        tool="ethan-audit",
        resolved=resolved,
        unresolved=unresolved,
        inputs_summary=inputs_summary,
        capabilities=capabilities,
        input_fingerprint=fingerprint,
    )

    if draft_out is not None:
        atomic_write_text(draft_out, dump_strict_json(draft, compact=False) + "\n")

    response: dict[str, Any] = {
        "ready": len(unresolved) == 0,
        "inputs": inputs_summary,
        "required_answers": unresolved,
        "capabilities": capabilities,
        "input_fingerprint": fingerprint,
    }
    if draft_out is not None:
        response["draft"] = str(draft_out)
    return response


def _set_dotted(root: dict[str, Any], dotted_key: str, value: Any) -> None:
    parts = dotted_key.split(".")
    cur = root
    for part in parts[:-1]:
        if part not in cur or not isinstance(cur[part], dict):
            cur[part] = {}
        cur = cur[part]
    cur[parts[-1]] = value


def resolve_draft_to_config(draft_path: Path) -> tuple[dict[str, Any], Path]:
    """Load a confirmed draft JSON, enforce unresolved-lock & fingerprint, and validate."""
    if not draft_path.is_file():
        raise ConfigError(f"Draft file not found: {draft_path}", code="DRAFT_NOT_FOUND", field="draft")
    try:
        draft = json.loads(draft_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid draft JSON in {draft_path}: {exc}", code="DRAFT_PARSE_ERROR") from exc

    if not isinstance(draft, dict) or draft.get("draft_version") != DRAFT_VERSION:
        raise ConfigError(
            f"Unsupported draft format in {draft_path}; expected draft_version={DRAFT_VERSION}",
            code="INVALID_DRAFT_VERSION",
        )
    if draft.get("tool") != "ethan-audit":
        raise ConfigError(
            f"Draft tool mismatch: expected 'ethan-audit', got {draft.get('tool')!r}",
            code="DRAFT_TOOL_MISMATCH",
        )

    unresolved = draft.get("unresolved")
    if not isinstance(unresolved, list):
        raise ConfigError("Draft 'unresolved' must be a list", code="INVALID_DRAFT")
    if len(unresolved) > 0:
        raise PreconditionError(
            f"Draft has {len(unresolved)} unresolved semantic field(s): {', '.join(str(x) for x in unresolved)}",
            code="DRAFT_UNRESOLVED",
            field="unresolved",
            allowed=[],
        )

    resolved_raw = draft.get("resolved")
    if not isinstance(resolved_raw, dict):
        raise ConfigError("Draft 'resolved' must be an object", code="INVALID_DRAFT")

    cfg_raw: dict[str, Any] = {}
    for k, v in resolved_raw.items():
        if "." in k:
            _set_dotted(cfg_raw, k, v)
        elif isinstance(v, dict) and isinstance(cfg_raw.get(k), dict):
            cfg_raw[k].update(v)
        else:
            cfg_raw[k] = v

    if "project" not in cfg_raw:
        cfg_raw["project"] = {"name": "audit-draft"}
    elif "name" not in cfg_raw["project"]:
        cfg_raw["project"]["name"] = "audit-draft"

    # Recompute dataset fingerprint before accepting draft
    base_dir = draft_path.resolve().parent
    inputs_section = cfg_raw.get("inputs") or {}
    hash_entries: list[dict[str, Any]] = []
    if isinstance(inputs_section, dict):
        for role, spec in inputs_section.items():
            if isinstance(spec, dict) and spec.get("file"):
                fpath = resolve_data_path(spec["file"], base_dir)
                hash_entries.append({"role": role, "sha256": sha256_file(fpath)})
            elif isinstance(spec, dict) and spec.get("baseline_file") and spec.get("candidate_file"):
                bpath = resolve_data_path(spec["baseline_file"], base_dir)
                cpath = resolve_data_path(spec["candidate_file"], base_dir)
                hash_entries.append({"role": f"{role}_baseline", "sha256": sha256_file(bpath)})
                hash_entries.append({"role": f"{role}_candidate", "sha256": sha256_file(cpath)})

    expected_fp = draft.get("input_fingerprint")
    actual_fp = build_dataset_hash(hash_entries)
    if expected_fp and actual_fp != expected_fp:
        raise PreconditionError(
            f"Input files changed since inspect: expected {expected_fp}, got {actual_fp}",
            code="INPUT_FINGERPRINT_DRIFT",
            field="input_fingerprint",
        )

    return validate_config_dict(cfg_raw), base_dir


def resolve_zero_toml_to_config(
    *,
    returns_file: Path,
    schema: str,
    candidate: str | None,
    baseline: str | None,
    trials_prefix: str | None,
    standalone: bool = False,
    trial_ledger: Path | None = None,
    return_type: str | None,
    return_unit: str | None,
    periods_per_year: float | None,
    project_name: str | None = None,
    trades_file: Path | None = None,
    trade_return_unit: str | None = None,
    param_grid_file: Path | None = None,
    friction_file: Path | None = None,
    transfer_file: Path | None = None,
    trial_count: int | None = None,
    holdout_status: str = "unknown",
    strategy_version: str | None = None,
    parent_run_id: str | None = None,
    cscv_blocks: int | None = None,
    purge_bars: int | None = None,
    bootstrap_samples: int | None = None,
    seed: int | None = None,
    profile: str = "core",
) -> tuple[dict[str, Any], Path, dict[str, Any]]:
    """Build and strictly validate a canonical config from zero-TOML CLI arguments."""
    if schema not in ("wide-returns-v1", "long-returns-v1"):
        raise ConfigError(
            f"Unsupported --schema {schema!r}",
            code="INVALID_SCHEMA",
            field="schema",
            allowed=["wide-returns-v1", "long-returns-v1"],
        )
    if not return_type:
        raise ConfigError(
            "Zero-TOML mode requires explicit --return-type (never guessed)",
            code="MISSING_RETURN_TYPE",
            field="inputs.period_returns.return_type",
            allowed=["log", "simple"],
        )
    if not return_unit:
        raise ConfigError(
            "Zero-TOML mode requires explicit --return-unit (never guessed)",
            code="MISSING_RETURN_UNIT",
            field="inputs.period_returns.return_unit",
            allowed=["decimal", "percent"],
        )
    if periods_per_year is None:
        raise ConfigError(
            "Zero-TOML mode requires explicit --periods-per-year (never guessed)",
            code="MISSING_PERIODS_PER_YEAR",
            field="analysis.periods_per_year",
        )
    if not baseline and not standalone:
        raise ConfigError(
            "Zero-TOML mode requires explicit --baseline column/variant name",
            code="MISSING_BASELINE",
            field="project.baseline",
        )

    fmt = "wide" if schema == "wide-returns-v1" else "long"
    ret_path = resolve_data_path(str(returns_file), Path.cwd())
    pr_spec: dict[str, Any] = {
        "file": str(ret_path),
        "format": fmt,
        "return_type": return_type,
        "return_unit": return_unit,
        "baseline_col": baseline,
    }

    extra_assumptions: dict[str, Any] = {"schema": schema}
    if standalone:
        if baseline:
            raise ConfigError("--standalone conflicts with --baseline")
        del pr_spec["baseline_col"]
        pr_spec["standalone"] = True
    if trials_prefix is not None:
        if fmt != "wide":
            raise ConfigError(
                "--trials-prefix is only supported with --schema wide-returns-v1",
                code="INVALID_TRIALS_PREFIX",
                field="trials_prefix",
            )
        headers = read_headers(ret_path)
        meta = {"period", baseline, "return_type", "return_unit"}
        matched = [h for h in headers if h.startswith(trials_prefix) and h not in meta]
        excluded = [h for h in headers if h not in matched and h not in meta]
        if not matched:
            raise ConfigError(
                f"No columns matched --trials-prefix {trials_prefix!r} in {ret_path}",
                code="EMPTY_TRIALS_PREFIX",
                field="trials_prefix",
            )
        pr_spec["trial_cols"] = matched
        extra_assumptions["trials_selection"] = {
            "mode": "prefix",
            "prefix": trials_prefix,
            "included_count": len(matched),
            "excluded_columns": excluded,
            "pool_completeness": "prefix_filtered_unverified",
        }

    inputs: dict[str, Any] = {"period_returns": pr_spec}
    if trial_ledger is not None:
        inputs["trial_ledger"] = {"file": str(trial_ledger.resolve())}
    if trades_file is not None:
        t_unit = trade_return_unit or return_unit
        inputs["trade_cycles"] = {
            "file": str(resolve_data_path(str(trades_file), Path.cwd())),
            "return_unit": t_unit,
        }
    if friction_file is not None:
        inputs["friction_stress"] = {
            "file": str(resolve_data_path(str(friction_file), Path.cwd()))
        }
    if transfer_file is not None:
        inputs["cross_domain_transfer"] = {
            "file": str(resolve_data_path(str(transfer_file), Path.cwd()))
        }
    if param_grid_file is not None:
        raise ConfigError(
            "--param-grid requires param_cols; use --config or inspect -> --draft for param_grid",
            code="PARAM_GRID_REQUIRES_CONFIG",
        )

    project: dict[str, Any] = {
        "name": project_name or ret_path.stem,
        "baseline": baseline,
    }
    if candidate:
        project["candidate"] = candidate

    analysis: dict[str, Any] = {
        "profile": profile,
        "periods_per_year": periods_per_year,
    }
    if cscv_blocks is not None:
        analysis["cscv_blocks"] = cscv_blocks
    if purge_bars is not None:
        analysis["purge_bars"] = purge_bars
    if bootstrap_samples is not None:
        analysis["bootstrap_samples"] = bootstrap_samples
    if seed is not None:
        analysis["seed"] = seed

    provenance: dict[str, Any] = {"holdout_status": holdout_status}
    if trial_count is not None:
        provenance["trial_count"] = trial_count
    if strategy_version is not None:
        provenance["strategy_version"] = strategy_version
    if parent_run_id is not None:
        provenance["parent_run_id"] = parent_run_id

    cfg = validate_config_dict({
        "project": project,
        "inputs": inputs,
        "analysis": analysis,
        "provenance": provenance,
    })
    return cfg, Path.cwd(), extra_assumptions
