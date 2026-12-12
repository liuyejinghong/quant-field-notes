"""Shared v2 evidence contract, provenance, handoff, brief, and bundle I/O.

Single source of truth: tools/skill_core/contract.py
Synced into skills/ethan-audit/scripts/ethan_audit/contract.py and
skills/ethan-diagnose/scripts/ethan_diagnose/contract.py via tools/sync_skill_core.py.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .records import atomic_write_text, dump_strict_json, sanitize_json

SCHEMA_VERSION = 2
HANDOFF_VERSION = 1
DRAFT_VERSION = 1

EXIT_OK = 0
EXIT_CONFIG_ERROR = 2
EXIT_PRECONDITION_ERROR = 3
EXIT_RUNTIME_ERROR = 4

VALID_SIGNALS = ("supports", "contradicts", "inconclusive", None)
VALID_COVERAGE_STATES = ("full", "partial", "unavailable")
VALID_EVIDENCE_LEVELS = ("none", "descriptive", "exploratory", "confirmatory")
VALID_HANDOFF_STATES = ("ready", "needs_data", "needs_external_backtest", "blocked")
VALID_HOLDOUT_STATUSES = ("untouched", "touched", "unknown")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical_json_str(payload: Any) -> str:
    return json.dumps(
        sanitize_json(payload),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )


def sha256_payload(payload: Any) -> str:
    digest = hashlib.sha256(canonical_json_str(payload).encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return f"sha256:{h.hexdigest()}"


def build_dataset_hash(inputs: list[dict[str, Any]]) -> str:
    """Directory-path-independent dataset hash computed from (role, sha256) pairs."""
    norm = sorted((str(item["role"]), str(item["sha256"])) for item in inputs if item.get("sha256"))
    return sha256_payload(norm)


def generate_run_id(seed_payload: Any, *, generated_at_utc: str | None = None) -> str:
    ts = (generated_at_utc or utc_now_iso())[:10].replace("-", "")
    short = hashlib.sha256(canonical_json_str(seed_payload).encode("utf-8")).hexdigest()[:8]
    return f"{ts}-{short}"


def make_coverage(
    state: str,
    *,
    used: int | None = None,
    eligible: int | None = None,
    unit: str = "items",
) -> dict[str, Any]:
    if state not in VALID_COVERAGE_STATES:
        raise ValueError(f"Invalid coverage state {state!r}; expected {VALID_COVERAGE_STATES}")
    return {
        "state": state,
        "used": used,
        "eligible": eligible,
        "unit": unit,
    }


def make_check(
    *,
    claim: str,
    signal: str | None,
    coverage: dict[str, Any],
    evidence: str,
    estimate: dict[str, Any] | None = None,
    reason_codes: list[str] | None = None,
    definition_ref: str | None = None,
    detail_ref: str | None = None,
    action: str | None = None,
    parameters: dict[str, Any] | None = None,
    finding: str | None = None,
) -> dict[str, Any]:
    """Construct a validated atomic v2 check enforcing global contract invariants."""
    if signal not in VALID_SIGNALS:
        raise ValueError(f"Invalid signal {signal!r}; expected {VALID_SIGNALS}")
    if evidence not in VALID_EVIDENCE_LEVELS:
        raise ValueError(f"Invalid evidence level {evidence!r}; expected {VALID_EVIDENCE_LEVELS}")
    cov_state = coverage.get("state")
    if cov_state not in VALID_COVERAGE_STATES:
        raise ValueError(f"Invalid coverage.state {cov_state!r}")
    if cov_state == "unavailable":
        if signal is not None:
            raise ValueError("Invariant violated: coverage.state=='unavailable' requires signal=None")
        if evidence != "none":
            raise ValueError("Invariant violated: coverage.state=='unavailable' requires evidence='none'")
    if evidence == "none" and signal is not None:
        raise ValueError("Invariant violated: evidence=='none' requires signal=None")

    node: dict[str, Any] = {
        "claim": claim,
        "status": {"signal": signal, "evidence": evidence},
        "coverage": coverage,
        "estimate": sanitize_json(estimate or {}),
        "reason_codes": list(reason_codes or []),
    }
    if definition_ref is not None:
        node["definition_ref"] = definition_ref
    if parameters:
        node["parameters"] = sanitize_json(parameters)
    if detail_ref is not None:
        node["detail_ref"] = detail_ref
    if action is not None:
        node["action"] = action
    if finding is not None:
        node["finding"] = finding
    return node


def build_provenance(
    *,
    run_id: str,
    tool: str,
    tool_version: str,
    method_version: str,
    dataset_hash: str,
    config_hash: str,
    definitions_hash: str,
    profile: str,
    seed: int | None,
    inputs: list[dict[str, Any]],
    assumptions: dict[str, Any],
    strategy_version: str | None = None,
    parent_run_id: str | None = None,
    generated_at_utc: str | None = None,
) -> dict[str, Any]:
    return sanitize_json({
        "run_id": run_id,
        "parent_run_id": parent_run_id,
        "tool": tool,
        "tool_version": tool_version,
        "strategy_version": strategy_version,
        "dataset_hash": dataset_hash,
        "config_hash": config_hash,
        "method_version": method_version,
        "definitions_hash": definitions_hash,
        "profile": profile,
        "seed": seed,
        "generated_at_utc": generated_at_utc or utc_now_iso(),
        "inputs": inputs,
        "assumptions": assumptions,
    })


def build_handoff(
    *,
    source: str,
    target: str | None,
    state: str,
    run_id: str,
    strategy_version: str | None = None,
    dataset_hash: str | None = None,
    candidate: str | None = None,
    baseline: str | None = None,
    return_unit: str | None = None,
    time_basis: str | None = None,
    trial_count: int | None = None,
    holdout_status: str = "unknown",
    hypotheses: list[dict[str, Any]] | None = None,
    available_artifacts: dict[str, str] | None = None,
    required_artifacts: list[str] | None = None,
    blockers: list[str] | None = None,
) -> dict[str, Any]:
    if state not in VALID_HANDOFF_STATES:
        raise ValueError(f"Invalid handoff state {state!r}; expected {VALID_HANDOFF_STATES}")
    if holdout_status not in VALID_HOLDOUT_STATUSES:
        raise ValueError(f"Invalid holdout_status {holdout_status!r}; expected {VALID_HOLDOUT_STATUSES}")
    return sanitize_json({
        "handoff_version": HANDOFF_VERSION,
        "source": source,
        "target": target,
        "state": state,
        "run_id": run_id,
        "strategy_version": strategy_version,
        "dataset_hash": dataset_hash,
        "candidate": candidate,
        "baseline": baseline,
        "return_unit": return_unit,
        "time_basis": time_basis,
        "trial_count": trial_count,
        "holdout_status": holdout_status,
        "hypotheses": list(hypotheses or []),
        "available_artifacts": dict(available_artifacts or {}),
        "required_artifacts": list(required_artifacts or []),
        "blockers": list(blockers or []),
    })


def build_brief(
    *,
    tool: str,
    run_id: str,
    profile: str,
    checks: dict[str, dict[str, Any]],
    exception_groups: list[dict[str, Any]] | None = None,
    next_actions: list[str] | None = None,
    handoff: dict[str, Any] | None = None,
    more_count: int = 0,
    more_cursor: str | None = None,
) -> dict[str, Any]:
    """Build compact Agent-first decision brief (columnar checks + grouped exceptions, zero silent drops)."""
    rows: list[list[Any]] = []
    for cid, chk in checks.items():
        cov = chk["coverage"]
        cov_state = cov["state"]
        used, elig = cov.get("used"), cov.get("eligible")
        finding = chk.get("finding")
        if not finding:
            rc = chk.get("reason_codes") or []
            finding = rc[0] if rc else chk.get("claim", "")
        if cov_state == "partial" and used is not None and elig is not None:
            finding = f"{finding} ({used}/{elig})" if finding else f"{used}/{elig}"
        rows.append([
            cid,
            chk["status"]["signal"],
            cov_state,
            chk["status"]["evidence"],
            finding,
        ])

    groups = list(exception_groups or [])
    brief_handoff = None
    if handoff is not None:
        brief_handoff = {
            "state": handoff["state"],
            "target": handoff["target"],
            "blockers": handoff.get("blockers", []),
        }
    return sanitize_json({
        "v": SCHEMA_VERSION,
        "tool": tool,
        "run": run_id,
        "profile": profile,
        "columns": ["id", "signal", "coverage", "evidence", "finding"],
        "checks": rows,
        "exception_groups": groups,
        "next": list(next_actions or []),
        "handoff": brief_handoff,
        "more": {"count": int(more_count), "cursor": more_cursor},
    })


def format_cli_error(
    code: str,
    message: str,
    *,
    field: str | None = None,
    allowed: list[Any] | None = None,
    retryable: bool = False,
) -> dict[str, Any]:
    err: dict[str, Any] = {"code": code, "message": message, "retryable": bool(retryable)}
    if field is not None:
        err["field"] = field
    if allowed is not None:
        err["allowed"] = list(allowed)
    return {"error": err}


def build_inspect_draft(
    *,
    tool: str,
    resolved: dict[str, Any],
    unresolved: list[str],
    inputs_summary: dict[str, Any],
    capabilities: dict[str, Any],
    input_fingerprint: str,
) -> dict[str, Any]:
    return sanitize_json({
        "draft_version": DRAFT_VERSION,
        "tool": tool,
        "ready": len(unresolved) == 0,
        "resolved": resolved,
        "unresolved": list(unresolved),
        "inputs": inputs_summary,
        "capabilities": capabilities,
        "input_fingerprint": input_fingerprint,
    })


def load_metrics_catalog(catalog_path: Path) -> dict[str, Any]:
    if not catalog_path.is_file():
        raise FileNotFoundError(f"Metrics catalog not found: {catalog_path}")
    return json.loads(catalog_path.read_text(encoding="utf-8"))


def explain_metric(catalog_path: Path, metric_id: str) -> dict[str, Any]:
    catalog = load_metrics_catalog(catalog_path)
    metrics = catalog.get("metrics", {})
    if metric_id in metrics:
        return {"metric_id": metric_id, "catalog_version": catalog.get("catalog_version"), **metrics[metric_id]}
    matches = [k for k in sorted(metrics) if metric_id.lower() in k.lower()]
    raise KeyError(f"Unknown metric {metric_id!r}. Available matches: {matches or sorted(metrics)[:12]}")


def write_run_bundle(
    out_dir: Path,
    *,
    brief: dict[str, Any],
    report: dict[str, Any],
    markdown: str,
    handoff: dict[str, Any],
    provenance: dict[str, Any],
    resolved_config: dict[str, Any],
    details: dict[str, Any],
    definitions_snapshot: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Prepare and atomically write the 3-tier artifact bundle under out_dir."""
    planned: list[tuple[Path, str]] = [
        (out_dir / "brief.json", dump_strict_json(brief, compact=True) + "\n"),
        (out_dir / "report.json", dump_strict_json(report, compact=True) + "\n"),
        (out_dir / "report.md", markdown),
        (out_dir / "handoff.json", dump_strict_json(handoff, compact=False) + "\n"),
        (out_dir / "provenance.json", dump_strict_json(provenance, compact=False) + "\n"),
        (out_dir / "resolved-config.json", dump_strict_json(resolved_config, compact=False) + "\n"),
    ]
    for name, payload in details.items():
        planned.append((out_dir / "details" / f"{name}.json", dump_strict_json(payload, compact=True) + "\n"))
    if definitions_snapshot is not None:
        planned.append((out_dir / "definitions.json", dump_strict_json(definitions_snapshot, compact=False) + "\n"))

    written: dict[str, str] = {}
    for target, text in planned:
        atomic_write_text(target, text)
        written[str(target.relative_to(out_dir))] = str(target)
    return written


def show_run_artifact(
    run_dir: Path,
    *,
    check_id: str | None = None,
    feature: str | None = None,
    exceptions: bool = False,
    limit: int = 10,
) -> dict[str, Any]:
    """Query an existing 3-tier run bundle without rerunning the engine."""
    report_path = run_dir / "report.json"
    brief_path = run_dir / "brief.json"
    if not report_path.is_file():
        raise FileNotFoundError(f"Run report not found: {report_path}")
    report = json.loads(report_path.read_text(encoding="utf-8"))

    if exceptions:
        brief = json.loads(brief_path.read_text(encoding="utf-8")) if brief_path.is_file() else {}
        groups = brief.get("exception_groups", [])
        return {"run_dir": str(run_dir), "exception_groups": groups[: max(1, limit)], "total_groups": len(groups)}

    if check_id:
        checks = report.get("checks", {})
        matched = {k: v for k, v in checks.items() if k == check_id or k.startswith(f"{check_id}.")}
        detail_file = run_dir / "details" / f"{check_id.split('.')[0]}.json"
        detail = json.loads(detail_file.read_text(encoding="utf-8")) if detail_file.is_file() else None
        if feature and isinstance(detail, dict):
            rows = detail.get("single_feature_importance") or detail.get("features") or []
            if isinstance(rows, list):
                detail = {
                    "feature": feature,
                    "matches": [r for r in rows if isinstance(r, dict) and r.get("feature") == feature],
                }
        return {"run_dir": str(run_dir), "check_id": check_id, "checks": matched, "detail": detail}

    if brief_path.is_file():
        return json.loads(brief_path.read_text(encoding="utf-8"))
    return report
