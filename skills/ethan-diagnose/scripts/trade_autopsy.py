"""ethan-diagnose CLI (trade_autopsy.py): Quantitative trade loss forensics (pure Python 3.11+ stdlib).

Subcommands:
    inspect   Probe tabular inputs & emit locked draft without guessing economic/time semantics
    run       Execute diagnostics from --config, confirmed --draft, or strict zero-TOML CLI args
    show      Query an existing 3-tier run bundle without rerunning the engine
    explain   Query versioned metric formulas, citations, and limitations from references/metrics.json

Legacy direct invocation (`trade_autopsy.py --config ... --json ... --markdown ...`) routes to `run`.
"""

from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path
from typing import Any

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from ethan_diagnose.config_schema import (  # noqa: E402, F401
    ConfigError,
    PreconditionError,
    _ANALYSIS_DEFAULTS,
    _RECON_DEFAULTS,
    _REPORT_DEFAULTS,
    _THRESHOLD_DEFAULTS,
    load_and_validate_config,
)
from ethan_diagnose.contract import (  # noqa: E402
    EXIT_CONFIG_ERROR,
    EXIT_OK,
    EXIT_PRECONDITION_ERROR,
    EXIT_RUNTIME_ERROR,
    explain_metric,
    format_cli_error,
    show_run_artifact,
    write_run_bundle,
)
from ethan_diagnose.evidence_v2 import assemble_v2_envelope  # noqa: E402
from ethan_diagnose.intake import build_zero_toml_config, inspect_inputs, resolve_draft_config  # noqa: E402
from ethan_diagnose.io_loaders import load_features, load_ohlcv, load_trades  # noqa: E402
from ethan_diagnose.module_meta import run_meta_labeling  # noqa: E402
from ethan_diagnose.modules_accounting import (  # noqa: E402
    run_economics_breakdown,
    run_hygiene_filter,
    run_reference_reconciliation,
)
from ethan_diagnose.modules_price import right_tail_decomposition, run_edge_ratio, run_mae_mfe_taxonomy, run_wick_sweep_audit  # noqa: E402
from ethan_diagnose.modules_regime import derive_standard_features, run_regime_and_period_attribution  # noqa: E402
from ethan_diagnose.modules_sequence import run_loss_clustering, run_whipsaw_attribution  # noqa: E402
from ethan_diagnose.records import LoaderError, atomic_write_text, dump_strict_json  # noqa: E402
from ethan_diagnose.reporting import EmbedError, embed_json_in_html, prepare_embedded_html, render_markdown  # noqa: E402, F401
from ethan_diagnose.reporting_defs import (  # noqa: E402
    build_definition_metadata,
    build_definitions,
    build_definitions_snapshot,
    get_catalog_path,
)
from ethan_diagnose.windows import build_bar_indices, compute_atr_series  # noqa: E402

_SUBCOMMANDS = frozenset({"inspect", "run", "show", "explain"})


def _read_version() -> str:
    version_file = _SCRIPT_DIR.parent / "VERSION"
    if not version_file.is_file():
        raise RuntimeError(f"Missing VERSION file: {version_file}")
    version = version_file.read_text(encoding="utf-8").strip()
    if not version:
        raise RuntimeError(f"Empty VERSION file: {version_file}")
    return version


def run_autopsy(
    config: dict[str, Any],
    base_dir: Path,
    *,
    profile: str = "core",
    include_definitions: bool = False,
    return_bundle: bool = False,
) -> Any:
    inputs = config["inputs"]
    analysis = config["analysis"]
    thresholds = config["thresholds"]
    hygiene_cfg = config.get("hygiene", {"missing_policy": "keep", "exclude_if": []})
    recon_cfg = config.get("reconciliation", dict(_RECON_DEFAULTS))
    report_cfg = dict(config.get("report", dict(_REPORT_DEFAULTS)))
    if profile == "extended":
        report_cfg["include_regime_slices"] = True
        if report_cfg.get("top_periods_n", 0) == 0:
            report_cfg["top_periods_n"] = 5
        if report_cfg.get("top_losers_n", 0) == 0:
            report_cfg["top_losers_n"] = 10

    raw_trades = load_trades(inputs["trades"], base_dir, "inputs.trades")
    ref_trades = (
        load_trades(inputs["reference_trades"], base_dir, "inputs.reference_trades")
        if "reference_trades" in inputs
        else None
    )
    # Finish ledger-only bootstrap before materializing the OHLCV and derived series.
    trades, hygiene_out = run_hygiene_filter(raw_trades, hygiene_cfg)
    m4 = run_loss_clustering(trades, analysis, thresholds)
    fine_bars = load_ohlcv(inputs["ohlcv_fine"], base_dir, "inputs.ohlcv_fine") if "ohlcv_fine" in inputs else None
    anchor_bars = load_ohlcv(inputs["ohlcv_anchor"], base_dir, "inputs.ohlcv_anchor") if "ohlcv_anchor" in inputs else None

    # Build BarIndex and anchor ATR ONCE and share across M1/M2/M3/M5/M7
    fine_idx = build_bar_indices(fine_bars)
    anchor_idx = build_bar_indices(anchor_bars)
    atr_period = int(analysis["atr_period"])
    anchor_atr_by_domain = {dom: compute_atr_series(bidx, atr_period) for dom, bidx in anchor_idx.items()}

    # M0: Hygiene -> Economics -> Reference Reconciliation
    economics_out = run_economics_breakdown(trades, analysis)
    recon_out, _ = run_reference_reconciliation(trades, ref_trades, recon_cfg)

    # Optional standard_v1 strictly causal derived features (reusing shared anchor_idx & ATR)
    df_cfg = analysis.get("derived_features") or {}
    derived_table, derived_meta = (
        derive_standard_features(trades, anchor_idx, analysis, atr_by_domain=anchor_atr_by_domain)
        if df_cfg.get("enabled")
        else (None, {"available": False, "reason": "analysis.derived_features.enabled is false"})
    )

    user_features = load_features(inputs["features"], base_dir, trades) if "features" in inputs else None
    meta_features = user_features if user_features is not None else (derived_table if df_cfg.get("feed_meta") else None)

    m3, reclaimed_ids = run_wick_sweep_audit(trades, anchor_idx, fine_idx, analysis, thresholds, return_domain_keys=True)
    m1 = run_mae_mfe_taxonomy(trades, fine_idx, reclaimed_ids, analysis, thresholds, derived=derived_table)
    m1["right_tail"] = right_tail_decomposition(trades, ref_trades)
    m2 = run_edge_ratio(trades, fine_idx, anchor_idx, analysis, thresholds, atr_by_domain=anchor_atr_by_domain)
    m5 = run_whipsaw_attribution(trades, fine_idx, analysis, thresholds)
    m6 = run_meta_labeling(trades, meta_features, analysis, thresholds, return_all_features=True)
    m7 = run_regime_and_period_attribution(trades, anchor_idx, derived_table, derived_meta, analysis, report_cfg)

    deadband = float(analysis["loss_deadband"])
    losers = [t for t in trades if t.ret < -deadband]
    version = _read_version()

    input_rows: dict[str, int | None] = {
        "trades": len(raw_trades),
        "reference_trades": len(ref_trades) if ref_trades is not None else None,
        "ohlcv_fine": sum(len(b.ts) for b in fine_bars.values()) if fine_bars else None,
        "ohlcv_anchor": sum(len(b.ts) for b in anchor_bars.values()) if anchor_bars else None,
        "features": int(user_features.audit.get("feature_rows", 0)) if user_features is not None else None,
    }
    project_summary = {
        "name": config["project"]["name"],
        "description": config["project"]["description"],
        "raw_trades": len(raw_trades),
        "excluded_trades": hygiene_out["excluded_trade_count"],
        "total_trades": len(trades),
        "losing_trades": len(losers),
        "net_ret_pct": round(sum(t.ret for t in trades) * 100.0, 2),
        "gross_loss_pct": round(sum(t.ret for t in losers) * 100.0, 2),
        "domains": sorted({t.domain for t in trades}),
    }

    report, brief, details = assemble_v2_envelope(
        config=config,
        base_dir=base_dir,
        version=version,
        profile=profile,
        input_rows=input_rows,
        hyg=hygiene_out,
        eco=economics_out,
        rec=recon_out,
        m1=m1,
        m2=m2,
        m3=m3,
        m4=m4,
        m5=m5,
        m6=m6,
        m7=m7,
        project_summary=project_summary,
    )

    if include_definitions:
        report["definitions"] = build_definitions(config)
        report["definition_metadata"] = build_definition_metadata(config)

    if return_bundle:
        return report, brief, details
    return report


def _check_output_path_conflicts(out_json: str | None, out_md: str | None, embed_html: str | None) -> None:
    targets: list[tuple[str, Path]] = []
    if out_json:
        targets.append(("--json", Path(out_json).resolve()))
    if out_md:
        targets.append(("--markdown", Path(out_md).resolve()))
    if embed_html:
        targets.append(("--embed", Path(embed_html).resolve()))
    seen: dict[Path, str] = {}
    for flag, resolved in targets:
        if resolved in seen:
            raise ConfigError(
                f"Output path conflict: {seen[resolved]} and {flag} resolve to the same file {resolved}",
                code="OUTPUT_PATH_CONFLICT",
                field=flag,
            )
        seen[resolved] = flag


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trade_autopsy.py",
        description="ethan-diagnose: quantitative trade loss forensics CLI (v0.3).",
    )
    sub = parser.add_subparsers(dest="subcommand")

    # inspect
    p_ins = sub.add_parser("inspect", help="Inspect tabular inputs & emit locked draft without guessing semantics.")
    p_ins.add_argument("--trades", required=True, help="Closed-trade ledger file (.csv/.json/.jsonl/.parquet).")
    p_ins.add_argument("--bars-fine", dest="bars_fine", help="Optional fine-grain OHLCV bars file.")
    p_ins.add_argument("--bars-anchor", dest="bars_anchor", help="Optional decision/anchor OHLCV bars file.")
    p_ins.add_argument("--ref", dest="ref_trades", help="Optional reference backtest trade ledger file.")
    p_ins.add_argument("--features", dest="features", help="Optional pre-entry feature table file.")
    p_ins.add_argument("--draft", dest="draft_out", help="Optional path to write locked draft JSON.")
    p_ins.add_argument("--debug", action="store_true", help="Print traceback on errors.")

    # run
    p_run = sub.add_parser("run", help="Run ethan-diagnose forensics from config, confirmed draft, or zero-TOML args.")
    p_run.add_argument("--config", help="Path to TOML or JSON config file.")
    p_run.add_argument("--draft", help="Path to confirmed inspect draft JSON (must have unresolved=[]).")
    p_run.add_argument("--trades", help="Zero-TOML mode: closed-trade ledger file.")
    p_run.add_argument("--schema", default="closed-trades-v1", help="Zero-TOML schema (default: closed-trades-v1).")
    p_run.add_argument("--return-unit", dest="return_unit", help="Zero-TOML: 'decimal' or 'percent'.")
    p_run.add_argument("--return-basis", dest="return_basis", help="Zero-TOML: 'net', 'notional_net', 'margin_net', or 'unknown'.")
    p_run.add_argument("--timestamp-format", dest="timestamp_format", help="Zero-TOML: 'iso8601-aware', 'unix-s', 'unix-ms', etc.")
    p_run.add_argument("--bars-fine", dest="bars_fine", help="Zero-TOML optional fine OHLCV file.")
    p_run.add_argument("--bars-anchor", dest="bars_anchor", help="Zero-TOML optional anchor OHLCV file.")
    p_run.add_argument("--ref", dest="ref_trades", help="Zero-TOML optional reference trades file.")
    p_run.add_argument("--features", dest="features", help="Zero-TOML optional features file.")
    p_run.add_argument("--ts-convention", dest="ts_convention", help="Zero-TOML OHLCV convention: 'bar_open' or 'bar_close'.")
    p_run.add_argument("--bar-seconds-fine", dest="bar_seconds_fine", type=float, help="Zero-TOML fine bar seconds.")
    p_run.add_argument("--bar-seconds-anchor", dest="bar_seconds_anchor", type=float, help="Zero-TOML anchor bar seconds.")
    p_run.add_argument("--project-name", dest="project_name", help="Zero-TOML optional project name.")
    p_run.add_argument("--out", dest="out_dir", help="Output directory for 3-tier bundle (brief/report/handoff/details).")
    p_run.add_argument("--online", action="store_true", help="Skip M6 below 150 trades")
    p_run.add_argument("--brief", action="store_true", help="Print compact brief.json to stdout.")
    p_run.add_argument("--profile", choices=["core", "extended"], default="core", help="Execution profile (default: core).")
    p_run.add_argument("--include-definitions", action="store_true", help="Write definitions.json and embed definitions in report.")
    p_run.add_argument("--validate-only", action="store_true", help="Validate config/draft and input files without running analysis.")
    p_run.add_argument("--json", dest="out_json", help="Path to write strict RFC 8259 JSON report.")
    p_run.add_argument("--markdown", dest="out_md", help="Path to write Markdown report.")
    p_run.add_argument("--lang", choices=["zh", "en"], default="zh", help="Markdown report language (default: zh).")
    p_run.add_argument("--embed", dest="embed_html", help="Existing HTML file whose JSON script block will be updated.")
    p_run.add_argument("--embed-id", default="trade-autopsy-data", help="Script element id for --embed.")
    p_run.add_argument("--debug", action="store_true", help="Print traceback on errors.")

    # show
    p_show = sub.add_parser("show", help="Query an existing 3-tier run bundle without rerunning the engine.")
    p_show.add_argument("run_dir", help="Path to run output directory created by --out.")
    p_show.add_argument("--check", dest="check_id", help="Check or module ID to inspect (e.g. M6, M0b.economics).")
    p_show.add_argument("--feature", help="Filter M6 detail rows to a single feature name.")
    p_show.add_argument("--exceptions", action="store_true", help="List grouped exceptions from brief.json.")
    p_show.add_argument("--limit", type=int, default=10, help="Maximum exception groups to return (default: 10).")
    p_show.add_argument("--debug", action="store_true", help="Print traceback on errors.")

    # explain
    p_exp = sub.add_parser("explain", help="Explain a metric formula, primary citation, and limitations.")
    p_exp.add_argument("metric_id", help="Canonical metric ID (e.g. M6.meta_labeling, M3.wick_sweep).")
    p_exp.add_argument("--debug", action="store_true", help="Print traceback on errors.")

    return parser


def _emit_error(
    code: str,
    message: str,
    *,
    field: str | None = None,
    allowed: list[Any] | None = None,
    retryable: bool = False,
    debug: bool = False,
) -> None:
    payload = format_cli_error(code, message, field=field, allowed=allowed, retryable=retryable)
    print(dump_strict_json(payload, compact=True), file=sys.stderr)
    if debug:
        traceback.print_exc(file=sys.stderr)


def _handle_inspect(args: argparse.Namespace) -> int:
    draft = inspect_inputs(
        trades_path=Path(args.trades),
        bars_fine_path=Path(args.bars_fine) if args.bars_fine else None,
        bars_anchor_path=Path(args.bars_anchor) if args.bars_anchor else None,
        ref_path=Path(args.ref_trades) if args.ref_trades else None,
        features_path=Path(args.features) if args.features else None,
    )
    summary: dict[str, Any] = {
        "ready": draft["ready"],
        "inputs": draft["inputs"],
        "required_answers": draft["unresolved"],
        "capabilities": draft["capabilities"],
        "input_fingerprint": draft["input_fingerprint"],
    }
    if args.draft_out:
        draft_path = Path(args.draft_out)
        atomic_write_text(draft_path, dump_strict_json(draft, compact=False) + "\n")
        summary["draft"] = str(draft_path)
    sys.stdout.write(dump_strict_json(summary, compact=False) + "\n")
    return EXIT_OK


def _handle_run(args: argparse.Namespace) -> int:
    sources = sum(bool(x) for x in (args.config, args.draft, args.trades))
    if sources == 0:
        raise ConfigError(
            "Provide one of --config, --draft, or zero-TOML --trades",
            code="MISSING_INPUT_SOURCE",
        )
    if sources > 1:
        raise ConfigError(
            "Specify only one of --config, --draft, or zero-TOML --trades",
            code="CONFLICTING_INPUT_SOURCE",
        )

    _check_output_path_conflicts(args.out_json, args.out_md, args.embed_html)

    if args.config:
        cfg_path = Path(args.config).resolve()
        config = load_and_validate_config(cfg_path)
        base_dir = cfg_path.parent
    elif args.draft:
        config, base_dir = resolve_draft_config(Path(args.draft).resolve())
    else:
        config, base_dir = build_zero_toml_config(
            trades_path=Path(args.trades),
            schema=args.schema,
            return_unit=args.return_unit,
            return_basis=args.return_basis,
            timestamp_format=args.timestamp_format,
            project_name=args.project_name,
            bars_fine_path=Path(args.bars_fine) if args.bars_fine else None,
            bars_anchor_path=Path(args.bars_anchor) if args.bars_anchor else None,
            ref_path=Path(args.ref_trades) if args.ref_trades else None,
            features_path=Path(args.features) if args.features else None,
            ts_convention=args.ts_convention,
            bar_seconds_fine=args.bar_seconds_fine,
            bar_seconds_anchor=args.bar_seconds_anchor,
        )

    if args.online:
        config["analysis"]["meta_online_min_samples"] = max(150, config["analysis"].get("meta_online_min_samples", 0))
    if args.validate_only:
        # Validate trade/OHLCV/feature loading fail-closed without executing heavy statistics
        trades = load_trades(config["inputs"]["trades"], base_dir, "inputs.trades")
        if "reference_trades" in config["inputs"]:
            load_trades(config["inputs"]["reference_trades"], base_dir, "inputs.reference_trades")
        if "ohlcv_fine" in config["inputs"]:
            load_ohlcv(config["inputs"]["ohlcv_fine"], base_dir, "inputs.ohlcv_fine")
        if "ohlcv_anchor" in config["inputs"]:
            load_ohlcv(config["inputs"]["ohlcv_anchor"], base_dir, "inputs.ohlcv_anchor")
        if "features" in config["inputs"]:
            load_features(config["inputs"]["features"], base_dir, trades)
        sys.stdout.write(
            dump_strict_json({"valid": True, "project": config["project"]["name"], "trades_loaded": len(trades)}, compact=True)
            + "\n"
        )
        return EXIT_OK

    report, brief, details = run_autopsy(
        config,
        base_dir,
        profile=args.profile,
        include_definitions=bool(args.include_definitions),
        return_bundle=True,
    )

    json_text = dump_strict_json(report, compact=True) + "\n"
    md_text = render_markdown(report, lang=args.lang, report_cfg=config["report"]) if (args.out_md or args.out_dir) else None
    html_text = (
        prepare_embedded_html(Path(args.embed_html), report, element_id=args.embed_id)
        if args.embed_html
        else None
    )

    if args.out_dir:
        defs_snap = build_definitions_snapshot(config) if args.include_definitions else None
        assert md_text is not None
        write_run_bundle(
            Path(args.out_dir),
            brief=brief,
            report=report,
            markdown=md_text,
            handoff=report["handoff"],
            provenance=report["provenance"],
            resolved_config=config,
            details=details,
            definitions_snapshot=defs_snap,
        )
    if args.out_json:
        atomic_write_text(Path(args.out_json), json_text)
    if args.out_md and md_text is not None:
        atomic_write_text(Path(args.out_md), md_text)
    if args.embed_html and html_text is not None:
        atomic_write_text(Path(args.embed_html), html_text)

    if args.brief:
        sys.stdout.write(dump_strict_json(brief, compact=True) + "\n")
    elif not args.out_dir and not args.out_json and not args.out_md and not args.embed_html:
        sys.stdout.write(json_text)
    return EXIT_OK


def _handle_show(args: argparse.Namespace) -> int:
    result = show_run_artifact(
        Path(args.run_dir),
        check_id=args.check_id,
        feature=args.feature,
        exceptions=bool(args.exceptions),
        limit=int(args.limit),
    )
    sys.stdout.write(dump_strict_json(result, compact=False) + "\n")
    return EXIT_OK


def _handle_explain(args: argparse.Namespace) -> int:
    info = explain_metric(get_catalog_path(), args.metric_id)
    sys.stdout.write(dump_strict_json(info, compact=False) + "\n")
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    # Backward compatibility: route legacy direct flags (--config ...) to `run`
    if raw_argv and raw_argv[0] not in _SUBCOMMANDS and raw_argv[0] not in ("-h", "--help"):
        raw_argv = ["run", *raw_argv]

    parser = _build_parser()
    if not raw_argv:
        parser.print_help(sys.stderr)
        return EXIT_CONFIG_ERROR
    args = parser.parse_args(raw_argv)
    debug = bool(getattr(args, "debug", False))

    try:
        if args.subcommand == "inspect":
            return _handle_inspect(args)
        if args.subcommand == "run":
            return _handle_run(args)
        if args.subcommand == "show":
            return _handle_show(args)
        if args.subcommand == "explain":
            return _handle_explain(args)
        parser.print_help(sys.stderr)
        return EXIT_CONFIG_ERROR
    except PreconditionError as exc:
        _emit_error(exc.code, str(exc), field=exc.field, allowed=exc.allowed, retryable=exc.retryable, debug=debug)
        return EXIT_PRECONDITION_ERROR
    except ConfigError as exc:
        _emit_error(exc.code, str(exc), field=exc.field, allowed=exc.allowed, retryable=exc.retryable, debug=debug)
        return EXIT_CONFIG_ERROR
    except (LoaderError, EmbedError, FileNotFoundError, KeyError, json.JSONDecodeError) as exc:
        code = type(exc).__name__.upper()
        _emit_error(code, str(exc), retryable=True, debug=debug)
        return EXIT_CONFIG_ERROR
    except Exception as exc:
        _emit_error("RUNTIME_ERROR", str(exc), retryable=False, debug=debug)
        return EXIT_RUNTIME_ERROR


if __name__ == "__main__":
    raise SystemExit(main())
