"""Strict fail-closed TOML/JSON configuration schema, provenance, and single validation funnel for ethan-diagnose."""

from __future__ import annotations

import json
import math
import tomllib
from pathlib import Path
from typing import Any

from .contract import VALID_HOLDOUT_STATUSES
from .io_loaders import (
    BUILTIN_FILTER_FIELDS,
    VALID_RETURN_BASES,
    VALID_TIMESTAMP_FORMATS,
    normalize_return_basis,
    validate_metadata_col_aliases,
)
from .records import LoaderError
from .time_utils import VALID_TIMESTAMP_UNITS, parse_timestamp_sec, resolve_naive_timezone

_BUILTIN_FILTER_FIELDS = set(BUILTIN_FILTER_FIELDS)


class ConfigError(ValueError):
    """Raised when configuration contains unknown keys, invalid types, or out-of-range values (exit 2)."""

    def __init__(
        self,
        message: str,
        *,
        code: str = "CONFIG_ERROR",
        field: str | None = None,
        allowed: list[Any] | None = None,
        retryable: bool = True,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.field = field
        self.allowed = allowed
        self.retryable = retryable


class PreconditionError(ValueError):
    """Raised when strict preconditions (e.g. unresolved draft) are not met (exit 3)."""

    def __init__(
        self,
        message: str,
        *,
        code: str = "PRECONDITION_ERROR",
        field: str | None = None,
        allowed: list[Any] | None = None,
        retryable: bool = True,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.field = field
        self.allowed = allowed
        self.retryable = retryable


_TOP_KEYS = {"project", "provenance", "inputs", "analysis", "thresholds", "hygiene", "reconciliation", "report"}
_PROJECT_KEYS = {"name", "description"}
_PROVENANCE_KEYS = {
    "run_id",
    "parent_run_id",
    "strategy_version",
    "dataset_hash",
    "candidate",
    "baseline",
    "trial_count",
    "holdout_status",
}

_TRADE_STR_COLS = {
    "id_col",
    "entry_ts_col",
    "exit_ts_col",
    "side_col",
    "entry_price_col",
    "return_col",
    "rule_col",
    "exit_reason_col",
    "tp_reached_col",
    "stop_price_col",
    "exit_price_col",
    "mae_col",
    "mfe_col",
    "domain_col",
    "default_domain",
    "gross_return_col",
    "fee_col",
    "funding_col",
    "pnl_amount_col",
    "gross_amount_col",
    "notional_col",
    "leverage_col",
    "currency_col",
    "pnl_currency",
}

_TRADE_INPUT_KEYS = _TRADE_STR_COLS | {
    "file",
    "return_unit",
    "return_basis",
    "fee_unit",
    "fee_sign",
    "funding_unit",
    "funding_sign",
    "metadata_cols",
    "timestamp_unit",
    "timestamp_format",
    "naive_timezone",
}

_OHLCV_STR_COLS = {
    "ts_col",
    "open_col",
    "high_col",
    "low_col",
    "close_col",
    "domain_col",
    "default_domain",
}

_OHLCV_INPUT_KEYS = _OHLCV_STR_COLS | {
    "file",
    "ts_convention",
    "bar_seconds",
    "timestamp_unit",
    "timestamp_format",
    "naive_timezone",
}

_FEATURE_STR_COLS = {
    "id_col",
    "feature_ts_col",
    "domain_col",
    "default_domain",
}

_INPUT_SECTIONS: dict[str, set[str]] = {
    "trades": _TRADE_INPUT_KEYS,
    "reference_trades": _TRADE_INPUT_KEYS,
    "ohlcv_fine": _OHLCV_INPUT_KEYS,
    "ohlcv_anchor": _OHLCV_INPUT_KEYS,
    "features": _FEATURE_STR_COLS
    | {
        "file",
        "feature_cols",
        "feature_groups",
        "allow_unverified_causality",
        "timestamp_unit",
        "timestamp_format",
        "naive_timezone",
    },
}

_DERIVED_FEATURE_DEFAULTS: dict[str, Any] = {
    "enabled": False,
    "feature_set": "standard_v1",
    "asof": "closed_at_or_before",
    "feed_meta": False,
    "volatility_bucket_mode": "expanding_asof",
}

_ANALYSIS_DEFAULTS: dict[str, Any] = {
    "loss_deadband": 0.0001,
    "breakeven_win_cap_pct": 0.0025,
    "instant_adverse_mfe_pct": 0.005,
    "tp1_threshold_pct": 0.011,
    "friction_loss_cap_pct": 0.004,
    "hard_stop_pct": 0.05,
    "post_exit_horizon_hours": 24.0,
    "post_exit_horizons_hours": [1.0, 4.0, 12.0],
    "post_exit_rebound_pct": 0.018,
    "edge_horizons_hours": [3.0, 6.0, 12.0, 24.0, 48.0, 72.0],
    "atr_period": 14,
    "min_rule_trades": 10,
    "anchor_stop_reasons": ["anchor_stop", "structural_stop"],
    "buffer_test_pcts": [0.0015, 0.003, 0.005],
    "rolling_loss_window_hours": 48.0,
    "m4_pool_domains": False,
    "reverse_exit_reasons": ["reverse_flat", "reverse_exit", "flip"],
    "whipsaw_max_gap_seconds": 3600.0,
    "cv_folds": 5,
    "embargo_pct": 0.01,
    "meta_l2_reg": 1.0,
    "meta_min_samples": 30,
    "meta_online_min_samples": 0,
    "meta_min_class_count": 8,
    "meta_min_slice_samples": 15,
    "meta_label_mode": "net_above_deadband",
    "discovery_ratio": 0.70,
    "split_ts": None,
    "mda_repeats": 3,
    "seed": 42,
    "derived_features": dict(_DERIVED_FEATURE_DEFAULTS),
}

_THRESHOLD_DEFAULTS: dict[str, float] = {
    "instant_adverse_caution": 0.45,
    "instant_adverse_warning": 0.65,
    "wick_loss_share_caution": 0.12,
    "wick_loss_share_warning": 0.25,
    "edge_ratio_warning": 1.0,
    "wick_reclaim_caution": 0.35,
    "wick_reclaim_warning": 0.50,
    "runs_p_warning": 0.05,
    "whipsaw_double_hit_caution": 0.25,
    "whipsaw_double_hit_warning": 0.35,
    "meta_auc_signal_min": 0.54,
}

_RECON_DEFAULTS: dict[str, Any] = {
    "entry_window_seconds": 3600.0,
    "exit_window_seconds": None,
    "price_tolerance_pct": None,
    "require_same_domain": True,
    "require_same_side": True,
    "ambiguous_match": "best_cost",
    "version_divergence_labeled": False,
}

_REPORT_DEFAULTS: dict[str, Any] = {
    "period": "month",
    "period_basis": "entry",
    "top_periods_n": 0,
    "top_losers_n": 0,
    "include_regime_slices": False,
}

_PROVENANCE_DEFAULTS: dict[str, Any] = {
    "run_id": None,
    "parent_run_id": None,
    "strategy_version": None,
    "dataset_hash": None,
    "candidate": None,
    "baseline": None,
    "trial_count": None,
    "holdout_status": "unknown",
}

_HYGIENE_OPS = {"eq", "neq", "in", "not_in", "exists", "missing"}
_HYGIENE_MISSING_POLICIES = ("keep", "exclude")
_VOL_BUCKET_MODES = ("expanding_asof", "retrospective_quantiles")
_PERIOD_BASES = ("entry", "exit")


def _reject_unknown_keys(section: dict[str, Any], allowed: set[str], label: str) -> None:
    unknown = sorted(set(section.keys()) - allowed)
    if unknown:
        raise ConfigError(
            f"Unknown key(s) in [{label}]: {', '.join(unknown)}",
            code="UNKNOWN_CONFIG_KEY",
            field=label,
        )


def _as_nonempty_str(val: Any, name: str) -> str:
    if not isinstance(val, str) or not val.strip():
        raise ConfigError(f"{name} must be a non-empty string, got {val!r}", field=name)
    return val.strip()


def _as_optional_str(val: Any, name: str) -> str | None:
    if val is None:
        return None
    return _as_nonempty_str(val, name)


def _as_pos_float(val: Any, name: str, allow_zero: bool = False) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(float(val)):
        raise ConfigError(f"{name} must be a finite number, got {val!r}", field=name)
    num = float(val)
    if (allow_zero and num < 0.0) or (not allow_zero and num <= 0.0):
        raise ConfigError(f"{name} must be {'non-negative' if allow_zero else 'positive'}, got {num}", field=name)
    return num


def _as_int(val: Any, name: str, min_val: int) -> int:
    if isinstance(val, bool) or not isinstance(val, int) or val < min_val:
        raise ConfigError(f"{name} must be an integer >= {min_val}, got {val!r}", field=name)
    return val


def _as_bool(val: Any, name: str) -> bool:
    if not isinstance(val, bool):
        raise ConfigError(f"{name} must be a boolean, got {val!r}", field=name)
    return val


def _as_str_list(val: Any, name: str) -> list[str]:
    if not isinstance(val, list) or not all(isinstance(x, str) for x in val):
        raise ConfigError(f"{name} must be a list of strings, got {val!r}", field=name)
    return [str(x) for x in val]


def _validate_time_options(sec_val: dict[str, Any], sec_name: str) -> None:
    if "timestamp_format" in sec_val:
        tf = sec_val["timestamp_format"]
        if not isinstance(tf, str) or tf not in VALID_TIMESTAMP_FORMATS:
            raise ConfigError(
                f"[inputs.{sec_name}].timestamp_format must be one of {VALID_TIMESTAMP_FORMATS}, got {tf!r}",
                code="INVALID_TIMESTAMP_FORMAT",
                field=f"inputs.{sec_name}.timestamp_format",
                allowed=list(VALID_TIMESTAMP_FORMATS),
            )
    if "timestamp_unit" in sec_val:
        tu = sec_val["timestamp_unit"]
        if not isinstance(tu, str) or tu not in VALID_TIMESTAMP_UNITS:
            raise ConfigError(
                f"[inputs.{sec_name}].timestamp_unit must be one of {VALID_TIMESTAMP_UNITS}, got {tu!r}",
                field=f"inputs.{sec_name}.timestamp_unit",
                allowed=list(VALID_TIMESTAMP_UNITS),
            )
    if "naive_timezone" in sec_val:
        ntz = sec_val["naive_timezone"]
        try:
            resolve_naive_timezone(ntz, f"inputs.{sec_name}.naive_timezone")
        except ValueError as exc:
            raise ConfigError(str(exc), field=f"inputs.{sec_name}.naive_timezone") from exc


def _validate_trade_input(sec_val: dict[str, Any], sec_name: str) -> dict[str, Any]:
    out = dict(sec_val)
    for col_key in _TRADE_STR_COLS:
        if col_key in out:
            out[col_key] = _as_nonempty_str(out[col_key], f"inputs.{sec_name}.{col_key}")
    unit = out.get("return_unit", "decimal")
    if unit not in ("decimal", "percent"):
        raise ConfigError(
            f"[inputs.{sec_name}].return_unit must be 'decimal' or 'percent', got {unit!r}",
            code="INVALID_RETURN_UNIT",
            field=f"inputs.{sec_name}.return_unit",
            allowed=["decimal", "percent"],
        )
    if "return_basis" in out:
        try:
            out["return_basis"] = normalize_return_basis(out["return_basis"], f"inputs.{sec_name}")
        except LoaderError as exc:
            raise ConfigError(
                str(exc),
                code="INVALID_RETURN_BASIS",
                field=f"inputs.{sec_name}.return_basis",
                allowed=list(VALID_RETURN_BASES) + ["net"],
            ) from exc
    for key in ("fee_unit", "funding_unit"):
        if key in out and out[key] not in ("amount", "decimal", "percent"):
            raise ConfigError(
                f"[inputs.{sec_name}].{key} must be 'amount', 'decimal', or 'percent'",
                field=f"inputs.{sec_name}.{key}",
                allowed=["amount", "decimal", "percent"],
            )
    for key in ("fee_sign", "funding_sign"):
        if key in out and out[key] not in ("cost_positive", "signed"):
            raise ConfigError(
                f"[inputs.{sec_name}].{key} must be 'cost_positive' or 'signed'",
                field=f"inputs.{sec_name}.{key}",
                allowed=["cost_positive", "signed"],
            )
    has_amt_context = any(k in out for k in ("pnl_amount_col", "gross_amount_col", "notional_col"))
    if "fee_col" in out and "fee_unit" not in out and has_amt_context:
        raise ConfigError(
            f"[inputs.{sec_name}].fee_col requires explicit fee_unit ('amount', 'decimal', or 'percent') "
            "when notional_col/pnl_amount_col/gross_amount_col is configured",
            code="MISSING_FEE_UNIT",
            field=f"inputs.{sec_name}.fee_unit",
            allowed=["amount", "decimal", "percent"],
        )
    if "funding_col" in out and "funding_unit" not in out and has_amt_context:
        raise ConfigError(
            f"[inputs.{sec_name}].funding_col requires explicit funding_unit ('amount', 'decimal', or 'percent') "
            "when notional_col/pnl_amount_col/gross_amount_col is configured",
            code="MISSING_FUNDING_UNIT",
            field=f"inputs.{sec_name}.funding_unit",
            allowed=["amount", "decimal", "percent"],
        )
    if "metadata_cols" in out:
        mc = out["metadata_cols"]
        if not isinstance(mc, dict) or not all(
            isinstance(k, str) and isinstance(v, str) and k.strip() and v.strip() for k, v in mc.items()
        ):
            raise ConfigError(
                f"[inputs.{sec_name}].metadata_cols must map non-empty strings to column names",
                field=f"inputs.{sec_name}.metadata_cols",
            )
        outcome_cols = {
            str(out.get(k))
            for k in ("return_col", "gross_return_col", "pnl_amount_col", "gross_amount_col", "mae_col", "mfe_col")
            if out.get(k)
        }
        try:
            validate_metadata_col_aliases(mc, outcome_cols, f"inputs.{sec_name}")
        except LoaderError as exc:
            raise ConfigError(str(exc), code="FORBIDDEN_METADATA_ALIAS", field=f"inputs.{sec_name}.metadata_cols") from exc
    _validate_time_options(out, sec_name)
    return out


def _validate_provenance(raw_prov: Any) -> dict[str, Any]:
    if raw_prov is None:
        return dict(_PROVENANCE_DEFAULTS)
    if not isinstance(raw_prov, dict):
        raise ConfigError("[provenance] must be a table/object", field="provenance")
    _reject_unknown_keys(raw_prov, _PROVENANCE_KEYS, "provenance")
    prov = {**_PROVENANCE_DEFAULTS, **raw_prov}
    for k in ("run_id", "parent_run_id", "strategy_version", "dataset_hash", "candidate", "baseline"):
        prov[k] = _as_optional_str(prov[k], f"provenance.{k}")
    if prov["trial_count"] is not None:
        prov["trial_count"] = _as_int(prov["trial_count"], "provenance.trial_count", 0)
    hs = prov["holdout_status"]
    if not isinstance(hs, str) or hs not in VALID_HOLDOUT_STATUSES:
        raise ConfigError(
            f"[provenance].holdout_status must be one of {VALID_HOLDOUT_STATUSES}, got {hs!r}",
            field="provenance.holdout_status",
            allowed=list(VALID_HOLDOUT_STATUSES),
        )
    return prov


def _is_scalar(val: Any) -> bool:
    return isinstance(val, (str, int, float, bool))


def _validate_hygiene(raw_hyg: Any, trades_cfg: dict[str, Any]) -> dict[str, Any]:
    if raw_hyg is None:
        return {"missing_policy": "keep", "exclude_if": []}
    if not isinstance(raw_hyg, dict):
        raise ConfigError("[hygiene] must be a table/object", field="hygiene")
    _reject_unknown_keys(raw_hyg, {"exclude_if", "missing_policy"}, "hygiene")
    mp = raw_hyg.get("missing_policy", "keep")
    if not isinstance(mp, str) or mp not in _HYGIENE_MISSING_POLICIES:
        raise ConfigError(
            f"[hygiene].missing_policy must be one of {_HYGIENE_MISSING_POLICIES}, got {mp!r}",
            field="hygiene.missing_policy",
            allowed=list(_HYGIENE_MISSING_POLICIES),
        )
    rules = raw_hyg.get("exclude_if", [])
    if not isinstance(rules, list):
        raise ConfigError("[hygiene].exclude_if must be a list of filter rule tables", field="hygiene.exclude_if")
    known_fields = set(_BUILTIN_FILTER_FIELDS) | set((trades_cfg.get("metadata_cols") or {}).keys())
    clean_rules: list[dict[str, Any]] = []
    for i, r in enumerate(rules, start=1):
        if not isinstance(r, dict):
            raise ConfigError(f"[hygiene].exclude_if[{i}] must be a table/object", field=f"hygiene.exclude_if[{i}]")
        _reject_unknown_keys(
            r,
            {"field", "op", "value", "values", "label", "missing_policy"},
            f"hygiene.exclude_if[{i}]",
        )
        fld, op = r.get("field"), r.get("op")
        if not isinstance(fld, str) or fld not in known_fields:
            raise ConfigError(
                f"[hygiene].exclude_if[{i}].field {fld!r} is unknown; expected one of {sorted(known_fields)}",
                field=f"hygiene.exclude_if[{i}].field",
                allowed=sorted(known_fields),
            )
        if not isinstance(op, str) or op not in _HYGIENE_OPS:
            raise ConfigError(
                f"[hygiene].exclude_if[{i}].op {op!r} must be one of {sorted(_HYGIENE_OPS)}",
                field=f"hygiene.exclude_if[{i}].op",
                allowed=sorted(_HYGIENE_OPS),
            )
        if "label" in r and (not isinstance(r["label"], str) or not r["label"].strip()):
            raise ConfigError(f"[hygiene].exclude_if[{i}].label must be a non-empty string")
        if "missing_policy" in r:
            rmp = r["missing_policy"]
            if not isinstance(rmp, str) or rmp not in _HYGIENE_MISSING_POLICIES:
                raise ConfigError(
                    f"[hygiene].exclude_if[{i}].missing_policy must be one of {_HYGIENE_MISSING_POLICIES}, got {rmp!r}",
                    allowed=list(_HYGIENE_MISSING_POLICIES),
                )
        if op in ("eq", "neq"):
            if "value" not in r or not _is_scalar(r["value"]):
                raise ConfigError(f"[hygiene].exclude_if[{i}] with op={op!r} requires scalar 'value'")
        if op in ("in", "not_in"):
            vals = r.get("values")
            if not isinstance(vals, list) or not vals or not all(_is_scalar(v) for v in vals):
                raise ConfigError(f"[hygiene].exclude_if[{i}] with op={op!r} requires non-empty scalar list 'values'")
        clean_rules.append(dict(r))
    return {"missing_policy": mp, "exclude_if": clean_rules}


def _validate_reconciliation(raw_rec: Any) -> dict[str, Any]:
    if raw_rec is None:
        return dict(_RECON_DEFAULTS)
    if not isinstance(raw_rec, dict):
        raise ConfigError("[reconciliation] must be a table/object", field="reconciliation")
    _reject_unknown_keys(raw_rec, set(_RECON_DEFAULTS.keys()), "reconciliation")
    rec = {**_RECON_DEFAULTS, **raw_rec}
    rec["entry_window_seconds"] = _as_pos_float(
        rec["entry_window_seconds"], "reconciliation.entry_window_seconds", allow_zero=True
    )
    if rec["exit_window_seconds"] is not None:
        rec["exit_window_seconds"] = _as_pos_float(
            rec["exit_window_seconds"], "reconciliation.exit_window_seconds", allow_zero=True
        )
    if rec["price_tolerance_pct"] is not None:
        rec["price_tolerance_pct"] = _as_pos_float(
            rec["price_tolerance_pct"], "reconciliation.price_tolerance_pct", allow_zero=True
        )
    rec["require_same_domain"] = _as_bool(rec["require_same_domain"], "reconciliation.require_same_domain")
    rec["require_same_side"] = _as_bool(rec["require_same_side"], "reconciliation.require_same_side")
    rec["version_divergence_labeled"] = _as_bool(
        rec["version_divergence_labeled"], "reconciliation.version_divergence_labeled"
    )
    if rec["ambiguous_match"] not in ("best_cost", "fail"):
        raise ConfigError("reconciliation.ambiguous_match must be 'best_cost' or 'fail'", allowed=["best_cost", "fail"])
    return rec


def _validate_report(raw_rep: Any) -> dict[str, Any]:
    if raw_rep is None:
        return dict(_REPORT_DEFAULTS)
    if not isinstance(raw_rep, dict):
        raise ConfigError("[report] must be a table/object", field="report")
    _reject_unknown_keys(raw_rep, set(_REPORT_DEFAULTS.keys()), "report")
    rep = {**_REPORT_DEFAULTS, **raw_rep}
    if rep["period"] not in ("month", "week", "quarter"):
        raise ConfigError("report.period must be 'month', 'week', or 'quarter'", allowed=["month", "week", "quarter"])
    if rep["period_basis"] not in _PERIOD_BASES:
        raise ConfigError(
            f"report.period_basis must be one of {_PERIOD_BASES}, got {rep['period_basis']!r}",
            field="report.period_basis",
            allowed=list(_PERIOD_BASES),
        )
    rep["top_periods_n"] = _as_int(rep["top_periods_n"], "report.top_periods_n", 0)
    rep["top_losers_n"] = _as_int(rep["top_losers_n"], "report.top_losers_n", 0)
    rep["include_regime_slices"] = _as_bool(rep["include_regime_slices"], "report.include_regime_slices")
    return rep


def _reject_duplicate_floats(vals: list[float], name: str) -> None:
    seen: set[float] = set()
    for v in vals:
        key = round(v, 12)
        if key in seen:
            raise ConfigError(f"{name} contains duplicate value {v!r}", field=name)
        seen.add(key)


def validate_config_dict(raw: Any) -> dict[str, Any]:
    """Single canonical fail-closed validator used by TOML, JSON, draft, and zero-TOML CLI modes."""
    if not isinstance(raw, dict):
        raise ConfigError("Top-level config must be a table/object")
    _reject_unknown_keys(raw, _TOP_KEYS, "root")

    proj = raw.get("project")
    if not isinstance(proj, dict) or not isinstance(proj.get("name"), str) or not proj["name"].strip():
        raise ConfigError("[project].name is required and must be a non-empty string", field="project.name")
    _reject_unknown_keys(proj, _PROJECT_KEYS, "project")
    if "description" in proj and not isinstance(proj["description"], str):
        raise ConfigError("[project].description must be a string", field="project.description")

    provenance = _validate_provenance(raw.get("provenance"))

    inputs = raw.get("inputs")
    if not isinstance(inputs, dict) or "trades" not in inputs:
        raise ConfigError("[inputs.trades] section is required", field="inputs.trades")
    _reject_unknown_keys(inputs, set(_INPUT_SECTIONS.keys()), "inputs")
    clean_inputs: dict[str, dict[str, Any]] = {}
    for sec_name, sec_val in inputs.items():
        if not isinstance(sec_val, dict):
            raise ConfigError(f"[inputs.{sec_name}] must be a table/object", field=f"inputs.{sec_name}")
        _reject_unknown_keys(sec_val, _INPUT_SECTIONS[sec_name], f"inputs.{sec_name}")
        _as_nonempty_str(sec_val.get("file"), f"inputs.{sec_name}.file")
        if sec_name in ("trades", "reference_trades"):
            clean_inputs[sec_name] = _validate_trade_input(sec_val, sec_name)
        elif sec_name in ("ohlcv_fine", "ohlcv_anchor"):
            sec_out = dict(sec_val)
            for col_key in _OHLCV_STR_COLS:
                if col_key in sec_out:
                    sec_out[col_key] = _as_nonempty_str(sec_out[col_key], f"inputs.{sec_name}.{col_key}")
            conv = sec_out.get("ts_convention", "bar_open")
            if conv not in ("bar_open", "bar_close"):
                raise ConfigError(
                    f"[inputs.{sec_name}].ts_convention must be 'bar_open' or 'bar_close', got {conv!r}",
                    field=f"inputs.{sec_name}.ts_convention",
                    allowed=["bar_open", "bar_close"],
                )
            if "bar_seconds" in sec_out:
                sec_out["bar_seconds"] = _as_pos_float(sec_out["bar_seconds"], f"inputs.{sec_name}.bar_seconds")
            _validate_time_options(sec_out, sec_name)
            clean_inputs[sec_name] = sec_out
        elif sec_name == "features":
            sec_out = dict(sec_val)
            for col_key in _FEATURE_STR_COLS:
                if col_key in sec_out:
                    sec_out[col_key] = _as_nonempty_str(sec_out[col_key], f"inputs.features.{col_key}")
            if "allow_unverified_causality" in sec_out:
                sec_out["allow_unverified_causality"] = _as_bool(
                    sec_out["allow_unverified_causality"], "inputs.features.allow_unverified_causality"
                )
            if "feature_cols" in sec_out:
                fcols = _as_str_list(sec_out["feature_cols"], "inputs.features.feature_cols")
                if not fcols or any(not c.strip() for c in fcols):
                    raise ConfigError("inputs.features.feature_cols must contain non-empty strings")
                sec_out["feature_cols"] = fcols
            if "feature_groups" in sec_out:
                fg = sec_out["feature_groups"]
                if not isinstance(fg, dict) or not all(isinstance(k, str) for k in fg.keys()):
                    raise ConfigError(
                        "inputs.features.feature_groups must be a table mapping group names to lists of feature names"
                    )
                for gk, gv in fg.items():
                    _as_str_list(gv, f"inputs.features.feature_groups.{gk}")
            _validate_time_options(sec_out, sec_name)
            clean_inputs[sec_name] = sec_out

    analysis_raw = raw.get("analysis", {})
    if not isinstance(analysis_raw, dict):
        raise ConfigError("[analysis] must be a table/object", field="analysis")
    _reject_unknown_keys(analysis_raw, set(_ANALYSIS_DEFAULTS.keys()), "analysis")
    analysis = {**_ANALYSIS_DEFAULTS, **analysis_raw}
    for k, allow_z in (
        ("loss_deadband", True),
        ("breakeven_win_cap_pct", True),
        ("instant_adverse_mfe_pct", True),
        ("tp1_threshold_pct", False),
        ("friction_loss_cap_pct", True),
        ("hard_stop_pct", False),
        ("post_exit_horizon_hours", False),
        ("post_exit_rebound_pct", False),
        ("rolling_loss_window_hours", False),
        ("whipsaw_max_gap_seconds", True),
        ("meta_l2_reg", False),
        ("embargo_pct", True),
        ("discovery_ratio", False),
    ):
        analysis[k] = _as_pos_float(analysis[k], f"analysis.{k}", allow_zero=allow_z)
    if analysis["breakeven_win_cap_pct"] < analysis["loss_deadband"]:
        raise ConfigError("analysis.breakeven_win_cap_pct must be >= analysis.loss_deadband")
    if analysis["embargo_pct"] >= 0.5:
        raise ConfigError("analysis.embargo_pct must be < 0.5")
    if not (0.1 <= analysis["discovery_ratio"] <= 0.9):
        raise ConfigError("analysis.discovery_ratio must be in [0.1, 0.9]")
    for k, mv in (
        ("cv_folds", 2),
        ("atr_period", 2),
        ("min_rule_trades", 1),
        ("mda_repeats", 1),
        ("meta_min_samples", 10),
        ("meta_online_min_samples", 0),
        ("meta_min_class_count", 2),
        ("meta_min_slice_samples", 10),
        ("seed", 0),
    ):
        analysis[k] = _as_int(analysis[k], f"analysis.{k}", mv)
    if not analysis["meta_online_min_samples"]:
        # Leave the default resolved config and its fingerprint unchanged.
        analysis.pop("meta_online_min_samples")
    analysis["anchor_stop_reasons"] = _as_str_list(analysis["anchor_stop_reasons"], "analysis.anchor_stop_reasons")
    analysis["reverse_exit_reasons"] = _as_str_list(analysis["reverse_exit_reasons"], "analysis.reverse_exit_reasons")
    analysis["m4_pool_domains"] = _as_bool(analysis["m4_pool_domains"], "analysis.m4_pool_domains")
    if analysis["meta_label_mode"] not in ("net_above_deadband", "substantive_win", "gross_above_deadband"):
        raise ConfigError(
            "analysis.meta_label_mode must be 'net_above_deadband', 'substantive_win', or 'gross_above_deadband'"
        )
    for list_k in ("edge_horizons_hours", "post_exit_horizons_hours"):
        if not isinstance(analysis[list_k], list) or not analysis[list_k]:
            raise ConfigError(f"analysis.{list_k} must be a non-empty list")
        vals = [_as_pos_float(h, f"analysis.{list_k}[]") for h in analysis[list_k]]
        _reject_duplicate_floats(vals, f"analysis.{list_k}")
        analysis[list_k] = vals
    if not isinstance(analysis["buffer_test_pcts"], list):
        raise ConfigError("analysis.buffer_test_pcts must be a list")
    buf_vals = [_as_pos_float(b, "analysis.buffer_test_pcts[]") for b in analysis["buffer_test_pcts"]]
    _reject_duplicate_floats(buf_vals, "analysis.buffer_test_pcts")
    analysis["buffer_test_pcts"] = buf_vals
    if analysis["split_ts"] is not None:
        try:
            analysis["split_ts"] = parse_timestamp_sec(analysis["split_ts"], "analysis.split_ts", 0)
        except LoaderError as exc:
            raise ConfigError(str(exc), field="analysis.split_ts") from exc

    df_raw = analysis_raw.get("derived_features", {})
    if not isinstance(df_raw, dict):
        raise ConfigError("[analysis.derived_features] must be a table/object")
    _reject_unknown_keys(df_raw, set(_DERIVED_FEATURE_DEFAULTS.keys()), "analysis.derived_features")
    df_clean = {**_DERIVED_FEATURE_DEFAULTS, **df_raw}
    df_clean["enabled"] = _as_bool(df_clean["enabled"], "analysis.derived_features.enabled")
    df_clean["feed_meta"] = _as_bool(df_clean["feed_meta"], "analysis.derived_features.feed_meta")
    if df_clean["feature_set"] != "standard_v1":
        raise ConfigError(f"Unsupported analysis.derived_features.feature_set: {df_clean['feature_set']!r}")
    if df_clean["asof"] not in ("closed_at_or_before", "strictly_before"):
        raise ConfigError("analysis.derived_features.asof must be 'closed_at_or_before' or 'strictly_before'")
    if df_clean["volatility_bucket_mode"] not in _VOL_BUCKET_MODES:
        raise ConfigError(
            f"analysis.derived_features.volatility_bucket_mode must be one of {_VOL_BUCKET_MODES}, "
            f"got {df_clean['volatility_bucket_mode']!r}",
            field="analysis.derived_features.volatility_bucket_mode",
            allowed=list(_VOL_BUCKET_MODES),
        )
    analysis["derived_features"] = df_clean

    thr_raw = raw.get("thresholds", {})
    if not isinstance(thr_raw, dict):
        raise ConfigError("[thresholds] must be a table/object")
    _reject_unknown_keys(thr_raw, set(_THRESHOLD_DEFAULTS.keys()), "thresholds")
    thresholds = {
        k: _as_pos_float(thr_raw.get(k, v), f"thresholds.{k}", allow_zero=True)
        for k, v in _THRESHOLD_DEFAULTS.items()
    }
    for rate_k in (
        "instant_adverse_caution",
        "instant_adverse_warning",
        "wick_loss_share_caution",
        "wick_loss_share_warning",
        "wick_reclaim_caution",
        "wick_reclaim_warning",
        "whipsaw_double_hit_caution",
        "whipsaw_double_hit_warning",
    ):
        if thresholds[rate_k] > 1.0:
            raise ConfigError(f"thresholds.{rate_k} must be in [0, 1], got {thresholds[rate_k]}")
    if not (0.0 < thresholds["runs_p_warning"] < 1.0):
        raise ConfigError(f"thresholds.runs_p_warning must be in (0, 1), got {thresholds['runs_p_warning']}")
    if not (0.5 <= thresholds["meta_auc_signal_min"] <= 1.0):
        raise ConfigError(
            f"thresholds.meta_auc_signal_min must be in [0.5, 1.0], got {thresholds['meta_auc_signal_min']}"
        )

    return {
        "project": {"name": proj["name"].strip(), "description": str(proj.get("description", "")).strip()},
        "provenance": provenance,
        "inputs": clean_inputs,
        "analysis": analysis,
        "thresholds": thresholds,
        "hygiene": _validate_hygiene(raw.get("hygiene"), clean_inputs["trades"]),
        "reconciliation": _validate_reconciliation(raw.get("reconciliation")),
        "report": _validate_report(raw.get("report")),
    }


def load_and_validate_config(config_path: Path) -> dict[str, Any]:
    if not config_path.is_file():
        raise ConfigError(f"Config file not found: {config_path}", code="CONFIG_NOT_FOUND", field="config")
    suffix = config_path.suffix.lower()
    raw_text = config_path.read_text(encoding="utf-8")
    if suffix == ".toml":
        try:
            raw = tomllib.loads(raw_text)
        except tomllib.TOMLDecodeError as exc:
            raise ConfigError(f"Invalid TOML syntax in {config_path}: {exc}", code="INVALID_TOML") from exc
    elif suffix == ".json":
        try:
            raw = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise ConfigError(f"Invalid JSON syntax in {config_path}: {exc}", code="INVALID_JSON") from exc
    else:
        raise ConfigError(
            f"Unsupported config format {suffix!r}; expected .toml or .json",
            code="UNSUPPORTED_CONFIG_FORMAT",
            allowed=[".toml", ".json"],
        )
    return validate_config_dict(raw)
