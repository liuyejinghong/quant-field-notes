"""Externalized metric definitions loader and optional snapshot builder for ethan-diagnose."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .contract import load_metrics_catalog, sha256_payload

_SKILL_ROOT = Path(__file__).resolve().parents[2]
_CATALOG_PATH = _SKILL_ROOT / "references" / "metrics.json"

# Mapping from legacy v0.2 keys to canonical v3 catalog metric IDs
_LEGACY_TO_CANONICAL: dict[str, str] = {
    "accounting.hygiene": "M0a.hygiene",
    "accounting.economics": "M0b.economics",
    "accounting.reconciliation": "M0c.reconciliation",
    "module1.mae_mfe_taxonomy": "M1.mae_mfe",
    "module2.edge_ratio": "M2.edge_ratio",
    "module3.wick_sweep_audit": "M3.wick_sweep",
    "module4.loss_clustering": "M4.loss_clustering",
    "module5.whipsaw_attribution": "M5.whipsaw",
    "module6.meta_labeling": "M6.meta_labeling",
    "regime_and_periods": "M7.worst_periods",
}


def get_catalog_path() -> Path:
    return _CATALOG_PATH


def get_metrics_catalog() -> dict[str, Any]:
    return load_metrics_catalog(_CATALOG_PATH)


def get_definitions_hash() -> str:
    return sha256_payload(get_metrics_catalog())


def build_definitions(config: dict[str, Any]) -> dict[str, str]:
    """Return human-readable summary strings keyed by canonical and legacy keys from references/metrics.json."""
    cat = get_metrics_catalog()
    metrics = cat.get("metrics", {})
    out: dict[str, str] = {}
    for legacy_key, canon_id in _LEGACY_TO_CANONICAL.items():
        entry = metrics.get(canon_id, {})
        out[legacy_key] = f"{entry.get('title', canon_id)}: {entry.get('summary', '')} [{entry.get('formula', '')}]"
    return out


def build_definition_metadata(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Return provenance metadata keyed by legacy keys, sourced directly from references/metrics.json."""
    cat = get_metrics_catalog()
    metrics = cat.get("metrics", {})
    out: dict[str, dict[str, Any]] = {}
    for legacy_key, canon_id in _LEGACY_TO_CANONICAL.items():
        entry = metrics.get(canon_id, {})
        out[legacy_key] = {
            "definition_ref": f"{canon_id}@{cat.get('catalog_version', 'v3')}",
            "module": entry.get("module"),
            "title": entry.get("title"),
            "evidence_type": entry.get("evidence_type"),
            "source_url": entry.get("source_url"),
            "source_citation": entry.get("source_citation"),
            "threshold_status": entry.get("threshold_status"),
            "limitations": entry.get("limitations"),
            "counterfactual_limit": entry.get("counterfactual_limit"),
        }
    return out


def build_definitions_snapshot(config: dict[str, Any]) -> dict[str, Any]:
    """Full offline-handover definitions archive written only when --include-definitions is requested."""
    cat = get_metrics_catalog()
    return {
        "catalog_version": cat.get("catalog_version"),
        "definitions_hash": sha256_payload(cat),
        "tool": "ethan-diagnose",
        "metrics": cat.get("metrics", {}),
        "active_parameters": {
            "analysis": config.get("analysis", {}),
            "thresholds": config.get("thresholds", {}),
            "reconciliation": config.get("reconciliation", {}),
            "report": config.get("report", {}),
        },
    }
