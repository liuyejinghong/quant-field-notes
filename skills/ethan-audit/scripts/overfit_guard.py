"""overfit-guard CLI: 6-layer backtest & trial-pool overfitting detector.

Usage:
    python3 scripts/overfit_guard.py --config examples/overfit-guard.toml \
        --json out/audit.json --markdown out/audit.md
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import tomllib
from pathlib import Path
from typing import Any

# Ensure sibling modules resolve when invoked as `python3 scripts/overfit_guard.py`.
_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import io_loaders  # noqa: E402
import layers_and_report  # noqa: E402


class ConfigError(ValueError):
    """Raised when configuration contains unknown keys, invalid types, or bad values."""


_RESERVED_DSR_SCENARIOS = frozenset({"n_eff_pr", "n_eff_entropy", "pool_raw_M"})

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


def _reject_unknown_keys(section: dict[str, Any], allowed: set[str], label: str) -> None:
    unknown = sorted(set(section.keys()) - allowed)
    if unknown:
        raise ConfigError(f"Unknown key(s) in [{label}]: {', '.join(unknown)}")


def _require_mapping(obj: Any, label: str) -> dict[str, Any]:
    if not isinstance(obj, dict):
        raise ConfigError(f"[{label}] must be a table/object")
    return obj


def _check_positive_num(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val <= 0:
        raise ConfigError(f"{name} must be a positive finite number, got {val!r}")
    return float(val)


def _check_nonneg_num(val: Any, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val < 0:
        raise ConfigError(f"{name} must be a non-negative finite number, got {val!r}")
    return float(val)


def _check_int(val: Any, name: str, *, minimum: int = 0) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < minimum:
        raise ConfigError(f"{name} must be an integer >= {minimum}, got {val!r}")
    return int(val)


def _validate_inputs(raw_inputs: dict[str, Any]) -> dict[str, Any]:
    _reject_unknown_keys(raw_inputs, set(_INPUT_SECTIONS.keys()), "inputs")
    if not raw_inputs:
        raise ConfigError("[inputs] must configure at least one dataset")
    validated: dict[str, Any] = {}
    for sec_name, spec_raw in raw_inputs.items():
        spec = dict(_require_mapping(spec_raw, f"inputs.{sec_name}"))
        _reject_unknown_keys(spec, _INPUT_SECTIONS[sec_name], f"inputs.{sec_name}")
        if sec_name == "period_returns":
            if "file" not in spec or not isinstance(spec["file"], str):
                raise ConfigError("[inputs.period_returns] requires string 'file'")
            fmt = spec.get("format", "wide")
            if fmt not in ("wide", "long"):
                raise ConfigError(f"[inputs.period_returns] format must be 'wide' or 'long', got {fmt!r}")
            rt = spec.get("return_type", "log")
            if rt not in ("log", "simple"):
                raise ConfigError(f"[inputs.period_returns] return_type must be 'log' or 'simple', got {rt!r}")
            unit = spec.get("return_unit", "decimal")
            if unit not in ("decimal", "percent"):
                raise ConfigError(f"[inputs.period_returns] return_unit must be 'decimal' or 'percent', got {unit!r}")
            if "trial_cols" in spec and (
                not isinstance(spec["trial_cols"], list)
                or not all(isinstance(c, str) for c in spec["trial_cols"])
            ):
                raise ConfigError("[inputs.period_returns] trial_cols must be a list of strings")
        elif sec_name == "trade_cycles":
            has_paired = "file" in spec
            has_split = "baseline_file" in spec or "candidate_file" in spec
            if has_paired == has_split:
                raise ConfigError(
                    "[inputs.trade_cycles] must provide either 'file' or both 'baseline_file' and 'candidate_file'"
                )
            if has_split and ("baseline_file" not in spec or "candidate_file" not in spec):
                raise ConfigError("[inputs.trade_cycles] requires both 'baseline_file' and 'candidate_file'")
            unit = spec.get("return_unit", "decimal")
            if unit not in ("decimal", "percent"):
                raise ConfigError(f"[inputs.trade_cycles] return_unit must be 'decimal' or 'percent', got {unit!r}")
        elif sec_name == "param_grid":
            if "file" not in spec or not isinstance(spec["file"], str):
                raise ConfigError("[inputs.param_grid] requires string 'file'")
            pcols = spec.get("param_cols")
            if not isinstance(pcols, list) or not pcols or not all(isinstance(c, str) for c in pcols):
                raise ConfigError("[inputs.param_grid] requires non-empty string list 'param_cols'")
            if "candidate_params" in spec:
                cp = _require_mapping(spec["candidate_params"], "inputs.param_grid.candidate_params")
                if set(cp.keys()) != set(pcols):
                    raise ConfigError(
                        "[inputs.param_grid] candidate_params keys must match param_cols exactly"
                    )
        else:
            if "file" not in spec or not isinstance(spec["file"], str):
                raise ConfigError(f"[inputs.{sec_name}] requires string 'file'")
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
    if not isinstance(project.get("name"), str) or not project["name"].strip():
        raise ConfigError("[project] requires non-empty string 'name'")
    for opt in ("candidate", "baseline"):
        if opt in project and not isinstance(project[opt], str):
            raise ConfigError(f"[project.{opt}] must be a string")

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
    if analysis["split_period"] is not None and not isinstance(analysis["split_period"], str):
        raise ConfigError("analysis.split_period must be a string")
    s_blocks = _check_int(analysis["cscv_blocks"], "analysis.cscv_blocks", minimum=2)
    if s_blocks % 2 != 0:
        raise ConfigError(f"analysis.cscv_blocks must be an even integer >= 2, got {s_blocks}")
    analysis["cscv_blocks"] = s_blocks
    if analysis["cscv_metric"] not in ("sharpe", "mean", "sum"):
        raise ConfigError(f"analysis.cscv_metric must be sharpe/mean/sum, got {analysis['cscv_metric']!r}")
    analysis["purge_bars"] = _check_int(analysis["purge_bars"], "analysis.purge_bars", minimum=0)
    if analysis["mean_block_len"] is not None:
        analysis["mean_block_len"] = _check_positive_num(analysis["mean_block_len"], "analysis.mean_block_len")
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
    analysis["trial_count_scenarios"] = {
        str(k): _check_positive_num(v, f"analysis.trial_count_scenarios.{k}") for k, v in scen.items()
    }

    thresholds = dict(_THRESHOLD_DEFAULTS)
    if "thresholds" in root:
        raw_th = _require_mapping(root["thresholds"], "thresholds")
        _reject_unknown_keys(raw_th, set(_THRESHOLD_DEFAULTS.keys()), "thresholds")
        for k, v in raw_th.items():
            thresholds[k] = _check_nonneg_num(v, f"thresholds.{k}")

    return {"project": project, "inputs": inputs, "analysis": analysis, "thresholds": thresholds}


def _sanitize_json(obj: Any) -> Any:
    """Convert NaN/Inf floats to None so emitted JSON is strictly RFC 8259 compliant."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: _sanitize_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize_json(v) for v in obj]
    if isinstance(obj, tuple):
        return [_sanitize_json(v) for v in obj]
    return obj


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run 6-layer backtest & trial-pool overfitting diagnostics."
    )
    parser.add_argument("--config", type=Path, required=True, help="TOML or JSON config file")
    parser.add_argument("--json", type=Path, help="write full audit JSON here")
    parser.add_argument("--markdown", "--md", dest="markdown", type=Path, help="write 1-page Chinese Markdown report here")
    parser.add_argument("--embed", type=Path, metavar="HTML", help="replace JSON in an existing <script type=application/json id=...> block")
    parser.add_argument("--embed-id", default=None, help="script id to replace with --embed (default: overfit-guard-data)")
    args = parser.parse_args(argv)
    if args.embed_id and not args.embed:
        parser.error("--embed-id requires --embed")

    try:
        config_path = args.config.resolve()
        config = load_config(config_path)
        raw_report = layers_and_report.run_audit(config, config_path.parent)
        report = _sanitize_json(raw_report)

        wrote = False
        if args.json:
            _write_text(args.json, json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
            print(f"wrote {args.json}")
            wrote = True
        if args.markdown:
            _write_text(args.markdown, layers_and_report.render_markdown(raw_report))
            print(f"wrote {args.markdown}")
            wrote = True
        if args.embed:
            embed_id = args.embed_id or "overfit-guard-data"
            layers_and_report.embed_json(args.embed, embed_id, report)
            print(f"embedded #{embed_id} in {args.embed}")
            wrote = True
        if not wrote:
            print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    except (ConfigError, io_loaders.LoaderError, layers_and_report.EmbedError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
