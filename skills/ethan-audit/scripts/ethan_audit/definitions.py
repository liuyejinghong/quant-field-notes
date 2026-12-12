"""Versioned static metric definitions loader (backed by references/metrics.json)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .contract import load_metrics_catalog as _load_catalog, sha256_file

_SKILL_ROOT = Path(__file__).resolve().parents[2]
METRICS_CATALOG_PATH = _SKILL_ROOT / "references" / "metrics.json"
VERSION_PATH = _SKILL_ROOT / "VERSION"


def get_tool_version() -> str:
    if VERSION_PATH.is_file():
        text = VERSION_PATH.read_text(encoding="utf-8").strip()
        if text:
            return text
    return "0.3.0"


def load_metrics_catalog() -> dict[str, Any]:
    """Load the versioned static metrics catalog from references/metrics.json."""
    return _load_catalog(METRICS_CATALOG_PATH)


def definitions_catalog_hash() -> str:
    """Return SHA-256 hash of references/metrics.json for provenance tracking."""
    return sha256_file(METRICS_CATALOG_PATH)


def build_definitions(config: dict[str, Any]) -> dict[str, str]:
    """Build on-demand Chinese definitions dict (only emitted with --include-definitions)."""
    catalog = load_metrics_catalog()
    metrics = catalog.get("metrics", {})
    out: dict[str, str] = {}
    for key, entry in metrics.items():
        desc = str(entry.get("description", ""))
        formula = str(entry.get("formula", ""))
        out[key] = f"{desc} 公式：{formula}" if formula else desc
    # Backward-compatible legacy alias keys for callers using --include-definitions
    alias_map = {
        "layer1.compounding_vs_additive": "L1.compounding_edge",
        "layer2.discovery_holdout_split": "L2.era_split",
        "layer2.rolling_subperiods": "L2.rolling_subperiods",
        "layer3.ex_top_k": "L3.outlier_jackknife",
        "layer3.lopo_jackknife": "L3.outlier_jackknife",
        "layer4.n_eff": "L4.n_eff",
        "layer4.psr_dsr": "L4.dsr",
        "layer4.lo2002_sharpe": "L4.lo2002_sharpe",
        "layer4.cscv_pbo": "L4.cscv_pbo",
        "layer4.stationary_bootstrap": "L4.maxt_joint",
        "layer4.hansen_spa": "L4.spa",
        "layer5.parameter_plateau": "L5.parameter_plateau",
        "layer6.friction_stress": "L6.friction_stress",
        "layer6.cross_domain_transfer": "L6.cross_domain_transfer",
    }
    for legacy_key, canon_key in alias_map.items():
        if canon_key in out:
            out[legacy_key] = out[canon_key]
    return out


def build_definition_metadata(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Build on-demand literature provenance & limitations metadata."""
    catalog = load_metrics_catalog()
    metrics = catalog.get("metrics", {})
    out: dict[str, dict[str, Any]] = {}
    for key, entry in metrics.items():
        out[key] = {
            "layer": entry.get("layer"),
            "display_name": entry.get("display_name"),
            "source_type": entry.get("source_type"),
            "source_url": entry.get("source_url", ""),
            "citation": entry.get("citation", ""),
            "threshold_status": entry.get("threshold_status"),
            "limitations": entry.get("limitations", ""),
            "version": entry.get("version", "2"),
        }
    return out


def build_definitions_snapshot(config: dict[str, Any]) -> dict[str, Any]:
    """Build complete offline-portable definitions snapshot for definitions.json."""
    catalog = load_metrics_catalog()
    return {
        "catalog_version": catalog.get("catalog_version"),
        "definitions_hash": definitions_catalog_hash(),
        "tool": "ethan-audit",
        "metrics": catalog.get("metrics", {}),
        "effective_analysis": dict(config.get("analysis", {})),
        "effective_thresholds": dict(config.get("thresholds", {})),
    }


# Re-export reporting adapters for backward compatibility
from .report import EmbedError, embed_json, prepare_embed_html, render_markdown  # noqa: E402, F401
