"""Fail-closed TOML/JSON configuration loader and semantic validator for ethan-audit."""

from __future__ import annotations

import json
import math
import tomllib
from pathlib import Path
from typing import Any


class ConfigError(ValueError):
    """Raised when configuration contains unknown keys, invalid types, or bad values."""


_RESERVED_DSR_SCENARIOS = frozenset({"n_eff_pr", "n_eff_entropy", "pool_raw_M"})
_CONVENTION_COLS = frozenset({"return_type", "return_unit"})

_TOP_KEYS = {"project", "inputs", "analysis", "thresholds"}
_PROJECT_KEYS = {"name", "candidate", "baseline"}
_INPUT_SECTIONS = {
    "period_returns": {
        "file",
        "format",
        "return_type",
        "return_unit",
        "period_col",
        "baseline_col",
        "trial_cols",
        "variant_col",
        "return_col",
        "block_col",
        "group_col",
    },
    "trade_cycles": {
        "file",
        "baseline_file",
        "candidate_file",
        "pairing_policy",
        "id_col",
        "baseline_col",
        "candidate_col",
        "baseline_equity_col",
        "candidate_equity_col",
        "return_col",
        "equity_return_col",
        "period_col",
        "return_unit",
    },
    "param_grid": {
        "file",
        "param_cols",
        "metric_col",
        "baseline_metric",
        "candidate_params",
    },
    "friction_stress": {
        "file",
        "multiplier_col",
        "metric_col",
        "baseline_metric_col",
        "extra_bps_col",
        "label_col",
    },
    "cross_domain_transfer": {
        "file",
        "domain_col",
        "candidate_col",
        "baseline_col",
        "is_source_col",
        "untouched_col",
        "source_domain",
    },
}

_ANALYSIS_DEFAULTS: dict[str, Any] = {
    "periods_per_year": 252.0,
    "noise_deadband": 0.0001,
    "split_period": None,
    "split_policy": "exact",
    "discovery_ratio": 0.70,
    "cscv_blocks": 8,
    "cscv_metric": "sharpe",
    "purge_bars": 0,
    "mean_block_len": None,
    "bootstrap_samples": 2000,
    "seed": 42,
    "ex_top_k": [1, 3, 5],
    "plateau_neighborhood_pct": 0.20,
    "trial_count_scenarios": {},
}

_THRESHOLD_DEFAULTS: dict[str, float] = {
    "dsr_clear": 0.95,
    "dsr_warning": 0.80,
    "pbo_clear": 0.20,
    "pbo_warning": 0.50,
    "spa_clear": 0.05,
    "spa_warning": 0.20,
    "hlz_t_hurdle": 3.0,
    "max_single_period_share": 0.55,
    "plateau_prr_min": 0.70,
    "cliff_drop_max": 0.50,
    "friction_2x_retention_min": 0.50,
    "transfer_tr_min": 0.25,
}

_PROBABILITY_THRESHOLDS = frozenset(
    {
        "dsr_clear",
        "dsr_warning",
        "pbo_clear",
        "pbo_warning",
        "spa_clear",
        "spa_warning",
        "max_single_period_share",
    }
)


def _reject_unknown_keys(section: dict[str, Any], allowed: set[str], label: str) -> None:
    unknown = sorted(set(section.keys()) - allowed)
    if unknown:
        raise ConfigError(f"Unknown key(s) in [{label}]: {', '.join(unknown)}")


def _require_mapping(obj: Any, label: str) -> dict[str, Any]:
    if not isinstance(obj, dict):
        raise ConfigError(f"[{label}] must be a table/object")
    return obj


def _check_nonempty_str(val: Any, name: str) -> str:
    if not isinstance(val, str) or not val.strip():
        raise ConfigError(f"{name} must be a non-empty string, got {val!r}")
    return val


def _check_finite_num(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
        raise ConfigError(f"{name} must be a finite number, got {val!r}")
    return float(val)


def _check_positive_num(val: Any, name: str) -> float:
    num = _check_finite_num(val, name)
    if num <= 0.0:
        raise ConfigError(f"{name} must be a positive finite number, got {val!r}")
    return num


def _check_nonneg_num(val: Any, name: str) -> float:
    num = _check_finite_num(val, name)
    if num < 0.0:
        raise ConfigError(f"{name} must be a non-negative finite number, got {val!r}")
    return num


def _check_int(val: Any, name: str, *, minimum: int = 0) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < minimum:
        raise ConfigError(f"{name} must be an integer >= {minimum}, got {val!r}")
    return int(val)


def _validate_optional_str_fields(spec: dict[str, Any], fields: tuple[str, ...], section: str) -> None:
    for field in fields:
        if field in spec:
            _check_nonempty_str(spec[field], f"[{section}].{field}")


def _validate_inputs(raw_inputs: dict[str, Any]) -> dict[str, Any]:
    _reject_unknown_keys(raw_inputs, set(_INPUT_SECTIONS.keys()), "inputs")
    if not raw_inputs:
        raise ConfigError("[inputs] must configure at least one dataset")
    validated: dict[str, Any] = {}
    for sec_name, spec_raw in raw_inputs.items():
        spec = dict(_require_mapping(spec_raw, f"inputs.{sec_name}"))
        _reject_unknown_keys(spec, _INPUT_SECTIONS[sec_name], f"inputs.{sec_name}")
        if sec_name == "period_returns":
            _check_nonempty_str(spec.get("file"), "[inputs.period_returns].file")
            fmt = spec.get("format", "wide")
            if fmt not in ("wide", "long"):
                raise ConfigError(f"[inputs.period_returns] format must be 'wide' or 'long', got {fmt!r}")
            rt = spec.get("return_type", "log")
            if rt not in ("log", "simple"):
                raise ConfigError(f"[inputs.period_returns] return_type must be 'log' or 'simple', got {rt!r}")
            unit = spec.get("return_unit", "decimal")
            if unit not in ("decimal", "percent"):
                raise ConfigError(f"[inputs.period_returns] return_unit must be 'decimal' or 'percent', got {unit!r}")
            _validate_optional_str_fields(
                spec,
                ("period_col", "baseline_col", "variant_col", "return_col", "block_col", "group_col"),
                "inputs.period_returns",
            )
            if "trial_cols" in spec:
                tcols = spec["trial_cols"]
                if not isinstance(tcols, list) or not tcols:
                    raise ConfigError("[inputs.period_returns] trial_cols must be a non-empty list of strings")
                seen_t: set[str] = set()
                base_col = spec.get("baseline_col", "baseline")
                meta_cols = {
                    spec.get("period_col", "period"),
                    base_col,
                    *_CONVENTION_COLS,
                }
                for opt_meta in ("block_col", "group_col", "variant_col", "return_col"):
                    if opt_meta in spec:
                        meta_cols.add(spec[opt_meta])
                for col in tcols:
                    _check_nonempty_str(col, "[inputs.period_returns].trial_cols[]")
                    if col in seen_t:
                        raise ConfigError(f"[inputs.period_returns] duplicate entry {col!r} in trial_cols")
                    if col == base_col:
                        raise ConfigError(
                            f"[inputs.period_returns] trial_cols cannot include baseline_col {base_col!r}"
                        )
                    if col in meta_cols:
                        raise ConfigError(
                            f"[inputs.period_returns] trial_cols cannot include metadata column {col!r}"
                        )
                    seen_t.add(col)
        elif sec_name == "trade_cycles":
            has_paired = "file" in spec
            has_split = "baseline_file" in spec or "candidate_file" in spec
            if has_paired == has_split:
                raise ConfigError(
                    "[inputs.trade_cycles] must provide either 'file' or both 'baseline_file' and 'candidate_file'"
                )
            if has_paired:
                _check_nonempty_str(spec["file"], "[inputs.trade_cycles].file")
                split_only = sorted(k for k in ("return_col", "equity_return_col") if k in spec)
                if split_only:
                    raise ConfigError(
                        f"[inputs.trade_cycles] single-file mode cannot use dual-file key(s): {', '.join(split_only)}"
                    )
            else:
                if "baseline_file" not in spec or "candidate_file" not in spec:
                    raise ConfigError("[inputs.trade_cycles] requires both 'baseline_file' and 'candidate_file'")
                _check_nonempty_str(spec["baseline_file"], "[inputs.trade_cycles].baseline_file")
                _check_nonempty_str(spec["candidate_file"], "[inputs.trade_cycles].candidate_file")
                paired_only = sorted(
                    k
                    for k in ("baseline_col", "candidate_col", "baseline_equity_col", "candidate_equity_col")
                    if k in spec
                )
                if paired_only:
                    raise ConfigError(
                        f"[inputs.trade_cycles] dual-file mode cannot use single-file key(s): {', '.join(paired_only)}"
                    )
            policy = spec.get("pairing_policy", "strict")
            if policy not in ("strict", "intersection", "opportunity_union_zero"):
                raise ConfigError(
                    f"[inputs.trade_cycles] pairing_policy must be 'strict', 'intersection', or "
                    f"'opportunity_union_zero', got {policy!r}"
                )
            unit = spec.get("return_unit", "decimal")
            if unit not in ("decimal", "percent"):
                raise ConfigError(f"[inputs.trade_cycles] return_unit must be 'decimal' or 'percent', got {unit!r}")
            _validate_optional_str_fields(
                spec,
                (
                    "id_col",
                    "baseline_col",
                    "candidate_col",
                    "baseline_equity_col",
                    "candidate_equity_col",
                    "return_col",
                    "equity_return_col",
                    "period_col",
                ),
                "inputs.trade_cycles",
            )
        elif sec_name == "param_grid":
            _check_nonempty_str(spec.get("file"), "[inputs.param_grid].file")
            pcols = spec.get("param_cols")
            if not isinstance(pcols, list) or not pcols:
                raise ConfigError("[inputs.param_grid] requires non-empty string list 'param_cols'")
            seen_p: set[str] = set()
            for col in pcols:
                _check_nonempty_str(col, "[inputs.param_grid].param_cols[]")
                if col in seen_p:
                    raise ConfigError(f"[inputs.param_grid] duplicate entry {col!r} in param_cols")
                seen_p.add(col)
            _validate_optional_str_fields(spec, ("metric_col",), "inputs.param_grid")
            if "baseline_metric" in spec:
                spec["baseline_metric"] = _check_finite_num(
                    spec["baseline_metric"], "[inputs.param_grid].baseline_metric"
                )
            if "candidate_params" in spec:
                cp = _require_mapping(spec["candidate_params"], "inputs.param_grid.candidate_params")
                if set(cp.keys()) != set(pcols):
                    raise ConfigError(
                        "[inputs.param_grid] candidate_params keys must match param_cols exactly"
                    )
                spec["candidate_params"] = {
                    k: _check_finite_num(v, f"[inputs.param_grid.candidate_params].{k}")
                    for k, v in cp.items()
                }
        elif sec_name == "friction_stress":
            _check_nonempty_str(spec.get("file"), "[inputs.friction_stress].file")
            _validate_optional_str_fields(
                spec,
                ("multiplier_col", "metric_col", "baseline_metric_col", "extra_bps_col", "label_col"),
                "inputs.friction_stress",
            )
        else:
            _check_nonempty_str(spec.get("file"), f"[inputs.{sec_name}].file")
            _validate_optional_str_fields(
                spec,
                ("domain_col", "candidate_col", "baseline_col", "is_source_col", "untouched_col", "source_domain"),
                f"inputs.{sec_name}",
            )
        validated[sec_name] = spec
    return validated


def load_config(config_path: str | Path) -> dict[str, Any]:
    """Load and fail-closed validate a TOML or JSON configuration file."""
    path = Path(config_path)
    if not path.is_file():
        raise ConfigError(f"Config file not found: {path}")
    suffix = path.suffix.lower()
    try:
        if suffix == ".toml":
            raw = tomllib.loads(path.read_text(encoding="utf-8"))
        elif suffix == ".json":
            raw = json.loads(path.read_text(encoding="utf-8"))
        else:
            raise ConfigError(f"Unsupported config extension {suffix!r}; expected .toml or .json")
    except (tomllib.TOMLDecodeError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Failed to parse {path}: {exc}") from exc

    root = _require_mapping(raw, "root")
    _reject_unknown_keys(root, _TOP_KEYS, "root")

    if "project" not in root:
        raise ConfigError("Missing required [project] section")
    project = dict(_require_mapping(root["project"], "project"))
    _reject_unknown_keys(project, _PROJECT_KEYS, "project")
    _check_nonempty_str(project.get("name"), "[project].name")
    for opt in ("candidate", "baseline"):
        if opt in project:
            _check_nonempty_str(project[opt], f"[project.{opt}]")

    if "inputs" not in root:
        raise ConfigError("Missing required [inputs] section")
    inputs = _validate_inputs(_require_mapping(root["inputs"], "inputs"))

    analysis = dict(_ANALYSIS_DEFAULTS)
    if "analysis" in root:
        raw_ana = _require_mapping(root["analysis"], "analysis")
        _reject_unknown_keys(raw_ana, set(_ANALYSIS_DEFAULTS.keys()), "analysis")
        analysis.update(raw_ana)

    analysis["periods_per_year"] = _check_positive_num(analysis["periods_per_year"], "analysis.periods_per_year")
    analysis["noise_deadband"] = _check_nonneg_num(analysis["noise_deadband"], "analysis.noise_deadband")
    dr = _check_positive_num(analysis["discovery_ratio"], "analysis.discovery_ratio")
    if dr >= 1.0:
        raise ConfigError(f"analysis.discovery_ratio must be in (0, 1), got {dr}")
    analysis["discovery_ratio"] = dr
    if analysis["split_period"] is not None:
        _check_nonempty_str(analysis["split_period"], "analysis.split_period")
    if analysis["split_policy"] not in ("exact", "next_available"):
        raise ConfigError(
            f"analysis.split_policy must be 'exact' or 'next_available', got {analysis['split_policy']!r}"
        )
    s_blocks = _check_int(analysis["cscv_blocks"], "analysis.cscv_blocks", minimum=2)
    if s_blocks % 2 != 0:
        raise ConfigError(f"analysis.cscv_blocks must be an even integer >= 2, got {s_blocks}")
    analysis["cscv_blocks"] = s_blocks
    if analysis["cscv_metric"] not in ("sharpe", "mean", "sum"):
        raise ConfigError(f"analysis.cscv_metric must be sharpe/mean/sum, got {analysis['cscv_metric']!r}")
    analysis["purge_bars"] = _check_int(analysis["purge_bars"], "analysis.purge_bars", minimum=0)
    if analysis["mean_block_len"] is not None:
        mbl = _check_positive_num(analysis["mean_block_len"], "analysis.mean_block_len")
        if mbl < 1.0:
            raise ConfigError(f"analysis.mean_block_len must be >= 1.0, got {mbl}")
        analysis["mean_block_len"] = mbl
    analysis["bootstrap_samples"] = _check_int(analysis["bootstrap_samples"], "analysis.bootstrap_samples", minimum=100)
    analysis["seed"] = _check_int(analysis["seed"], "analysis.seed", minimum=0)
    if (
        not isinstance(analysis["ex_top_k"], list)
        or not analysis["ex_top_k"]
        or not all(isinstance(k, int) and not isinstance(k, bool) and k >= 1 for k in analysis["ex_top_k"])
    ):
        raise ConfigError("analysis.ex_top_k must be a non-empty list of positive integers")
    analysis["plateau_neighborhood_pct"] = _check_positive_num(
        analysis["plateau_neighborhood_pct"], "analysis.plateau_neighborhood_pct"
    )
    scen = _require_mapping(analysis["trial_count_scenarios"], "analysis.trial_count_scenarios")
    collisions = sorted(str(k) for k in scen.keys() if str(k) in _RESERVED_DSR_SCENARIOS)
    if collisions:
        raise ConfigError(
            "analysis.trial_count_scenarios cannot use reserved built-in scenario name(s): "
            + ", ".join(collisions)
        )
    validated_scen: dict[str, float] = {}
    for k, v in scen.items():
        cnt = _check_positive_num(v, f"analysis.trial_count_scenarios.{k}")
        if cnt < 1.0:
            raise ConfigError(f"analysis.trial_count_scenarios.{k} must be >= 1, got {v!r}")
        validated_scen[str(k)] = cnt
    analysis["trial_count_scenarios"] = validated_scen

    thresholds = dict(_THRESHOLD_DEFAULTS)
    if "thresholds" in root:
        raw_th = _require_mapping(root["thresholds"], "thresholds")
        _reject_unknown_keys(raw_th, set(_THRESHOLD_DEFAULTS.keys()), "thresholds")
        for k, v in raw_th.items():
            val = _check_nonneg_num(v, f"thresholds.{k}")
            if k in _PROBABILITY_THRESHOLDS and val > 1.0:
                raise ConfigError(f"thresholds.{k} must be in [0, 1], got {val}")
            thresholds[k] = val

    if thresholds["dsr_warning"] > thresholds["dsr_clear"]:
        raise ConfigError(
            f"thresholds.dsr_warning ({thresholds['dsr_warning']}) cannot exceed "
            f"thresholds.dsr_clear ({thresholds['dsr_clear']})"
        )
    if thresholds["pbo_clear"] > thresholds["pbo_warning"]:
        raise ConfigError(
            f"thresholds.pbo_clear ({thresholds['pbo_clear']}) cannot exceed "
            f"thresholds.pbo_warning ({thresholds['pbo_warning']})"
        )
    if thresholds["spa_clear"] > thresholds["spa_warning"]:
        raise ConfigError(
            f"thresholds.spa_clear ({thresholds['spa_clear']}) cannot exceed "
            f"thresholds.spa_warning ({thresholds['spa_warning']})"
        )

    return {"project": project, "inputs": inputs, "analysis": analysis, "thresholds": thresholds}
