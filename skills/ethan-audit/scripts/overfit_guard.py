"""ethan-audit CLI v0.3: 6-layer backtest & trial-pool overfitting detector.

Subcommands:
    inspect   Probe exported datasets, detect required economic answers, emit locked draft.
    run       Run 6-layer audit from --config, confirmed --draft, or zero-TOML flags.
    show      Query an existing 3-tier run bundle without rerunning the engine.
    explain   Query versioned metric formulas, citations, and limitations.

Legacy direct invocation (`overfit_guard.py --config ... --json ... --markdown ...`)
is automatically routed to `run` for 100% backward compatibility.
"""

from __future__ import annotations

import argparse
import sys
import traceback
from pathlib import Path
from typing import Any

# Ensure sibling package `ethan_audit` resolves when invoked as `python3 scripts/overfit_guard.py`.
_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from ethan_audit import definitions, inspect_cmd, io_loaders, layers_and_report, report as report_mod  # noqa: E402
from ethan_audit.config import ConfigError, PreconditionError, load_config  # noqa: E402
from ethan_audit.contract import (  # noqa: E402
    EXIT_CONFIG_ERROR,
    EXIT_OK,
    EXIT_PRECONDITION_ERROR,
    EXIT_RUNTIME_ERROR,
    explain_metric,
    format_cli_error,
    show_run_artifact,
    write_run_bundle,
)
from ethan_audit.records import atomic_write_text, dump_strict_json, sanitize_json  # noqa: E402

_sanitize_json = sanitize_json
_SUBCOMMANDS = frozenset({"inspect", "run", "show", "explain"})

__all__ = ["ConfigError", "PreconditionError", "load_config", "main", "_sanitize_json"]


def _validate_output_paths(
    source_path: Path | None,
    *,
    json_path: Path | None,
    markdown_path: Path | None,
    embed_path: Path | None,
) -> None:
    """Reject colliding output targets or overwriting the input config/draft before writing."""
    resolved_src = source_path.resolve() if source_path is not None else None
    targets: list[tuple[str, Path]] = []
    if json_path is not None:
        targets.append(("--json", json_path.resolve()))
    if markdown_path is not None:
        targets.append(("--markdown", markdown_path.resolve()))
    if embed_path is not None:
        targets.append(("--embed", embed_path.resolve()))

    seen: dict[Path, str] = {}
    for flag, target in targets:
        if resolved_src is not None and target == resolved_src:
            raise ConfigError(
                f"{flag} output path cannot overwrite input config file: {target}",
                code="OUTPUT_PATH_COLLISION",
            )
        if target in seen:
            raise ConfigError(
                f"{seen[target]} and {flag} resolve to the same output path: {target}",
                code="OUTPUT_PATH_COLLISION",
            )
        seen[target] = flag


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


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="overfit_guard.py",
        description="ethan-audit v0.3: 6-layer backtest & trial-pool overfitting detector.",
    )
    parser.add_argument("--debug", action="store_true", help="print Python tracebacks on errors")
    sub = parser.add_subparsers(dest="command", required=True)

    # inspect
    p_ins = sub.add_parser("inspect", help="probe input headers & generate unresolved-locked draft")
    p_ins.add_argument("--returns", type=Path, help="period returns table (.csv/.json/.jsonl/.parquet)")
    p_ins.add_argument("--trades", type=Path, help="paired trade cycles table")
    p_ins.add_argument("--param-grid", type=Path, dest="param_grid", help="parameter grid table")
    p_ins.add_argument("--friction", type=Path, help="friction stress table")
    p_ins.add_argument("--transfer", type=Path, help="cross-domain transfer table")
    p_ins.add_argument("--draft", type=Path, help="write unresolved-locked draft JSON here")
    p_ins.add_argument("--debug", action="store_true", help=argparse.SUPPRESS)

    # run
    p_run = sub.add_parser("run", help="run 6-layer overfitting audit")
    p_run.add_argument("--config", type=Path, help="TOML or JSON config file")
    p_run.add_argument("--draft", type=Path, help="confirmed draft JSON (unresolved must be empty)")
    p_run.add_argument("--returns", type=Path, help="zero-TOML period returns file")
    p_run.add_argument(
        "--schema",
        default="wide-returns-v1",
        help="zero-TOML schema: wide-returns-v1 | long-returns-v1",
    )
    p_run.add_argument("--candidate", help="candidate strategy name")
    p_run.add_argument("--standalone", action="store_true", help="Absolute returns only, no baseline")
    p_run.add_argument("--trial-ledger", type=Path, help="Aligned trial history JSONL")
    p_run.add_argument("--baseline", help="baseline column/variant name")
    p_run.add_argument("--trials-prefix", dest="trials_prefix", help="select wide trial columns by prefix")
    p_run.add_argument("--return-type", dest="return_type", help="explicit return type: log | simple")
    p_run.add_argument("--return-unit", dest="return_unit", help="explicit return unit: decimal | percent")
    p_run.add_argument(
        "--periods-per-year",
        dest="periods_per_year",
        type=float,
        help="explicit annualization periods per year (e.g. 252, 365)",
    )
    p_run.add_argument("--trades", type=Path, help="optional paired trade cycles file (zero-TOML)")
    p_run.add_argument("--friction", type=Path, help="optional friction stress file (zero-TOML)")
    p_run.add_argument("--transfer", type=Path, help="optional cross-domain transfer file (zero-TOML)")
    p_run.add_argument("--project-name", dest="project_name", help="optional project name (zero-TOML)")
    p_run.add_argument("--trial-count", dest="trial_count", type=int, help="declared cumulative trial count")
    p_run.add_argument(
        "--holdout-status",
        dest="holdout_status",
        default="unknown",
        help="holdout status: untouched | touched | unknown",
    )
    p_run.add_argument("--strategy-version", dest="strategy_version", help="optional strategy version/SHA")
    p_run.add_argument("--parent-run-id", dest="parent_run_id", help="optional upstream run_id")
    p_run.add_argument("--cscv-blocks", dest="cscv_blocks", type=int, help="override CSCV even blocks S")
    p_run.add_argument("--purge-bars", dest="purge_bars", type=int, help="override CSCV purge bars")
    p_run.add_argument("--bootstrap-samples", dest="bootstrap_samples", type=int, help="override bootstrap B")
    p_run.add_argument("--seed", type=int, help="override random seed")
    p_run.add_argument(
        "--profile",
        choices=["core", "extended"],
        default=None,
        help="compute profile: core (default) | extended",
    )
    p_run.add_argument(
        "--include-definitions",
        action="store_true",
        help="embed definitions/metadata in JSON and write definitions.json into --out",
    )
    p_run.add_argument(
        "--validate-only",
        action="store_true",
        help="validate config and input tables without running statistics",
    )
    p_run.add_argument("--out", type=Path, help="write 3-tier run bundle directory here")
    p_run.add_argument("--brief", action="store_true", help="print compact brief.json to stdout")
    p_run.add_argument("--json", type=Path, help="write v2 report JSON here")
    p_run.add_argument(
        "--markdown",
        "--md",
        dest="markdown",
        type=Path,
        help="write 1-page Chinese Markdown report here",
    )
    p_run.add_argument(
        "--embed",
        type=Path,
        metavar="HTML",
        help="replace JSON in an existing <script type=application/json id=...> block",
    )
    p_run.add_argument(
        "--embed-id",
        default=None,
        help="script id to replace with --embed (default: overfit-guard-data)",
    )
    p_run.add_argument("--lang", choices=["zh", "en"], default="zh", help="report language label")
    p_run.add_argument("--debug", action="store_true", help=argparse.SUPPRESS)

    # show
    p_show = sub.add_parser("show", help="query an existing 3-tier run directory without rerunning")
    p_show.add_argument("run_dir", type=Path, help="path to run bundle directory")
    p_show.add_argument("--check", dest="check_id", help="filter by check or layer prefix (e.g. L4, L4.dsr)")
    p_show.add_argument("--exceptions", action="store_true", help="show grouped exceptions")
    p_show.add_argument("--limit", type=int, default=10, help="max exception groups to return")
    p_show.add_argument("--debug", action="store_true", help=argparse.SUPPRESS)

    # explain
    p_exp = sub.add_parser("explain", help="query metric formula, citation, and limitations")
    p_exp.add_argument("metric_id", help="metric ID (e.g. L4.spa, L4.dsr, L4.maxt_joint)")
    p_exp.add_argument("--debug", action="store_true", help=argparse.SUPPRESS)

    return parser


def _run_command(args: argparse.Namespace) -> int:
    if args.embed_id and not args.embed:
        raise ConfigError("--embed-id requires --embed", code="INVALID_FLAG", field="embed_id")

    sources = [bool(args.config), bool(args.draft), bool(args.returns)]
    if sum(sources) != 1:
        raise ConfigError(
            "run requires exactly one input source: --config, --draft, or --returns",
            code="AMBIGUOUS_OR_MISSING_SOURCE",
        )

    if (args.standalone or args.trial_ledger) and not args.returns:
        raise ConfigError("Set standalone/trial_ledger in the config or supply --returns")
    source_path: Path | None = None
    extra_assumptions: dict[str, Any] = {}
    if args.config:
        source_path = args.config.resolve()
        config = load_config(source_path)
        base_dir = source_path.parent
    elif args.draft:
        source_path = args.draft.resolve()
        config, base_dir = inspect_cmd.resolve_draft_to_config(source_path)
    else:
        config, base_dir, extra_assumptions = inspect_cmd.resolve_zero_toml_to_config(
            returns_file=args.returns,
            schema=args.schema,
            candidate=args.candidate,
            baseline=args.baseline,
            standalone=args.standalone,
            trial_ledger=args.trial_ledger,
            trials_prefix=args.trials_prefix,
            return_type=args.return_type,
            return_unit=args.return_unit,
            periods_per_year=args.periods_per_year,
            project_name=args.project_name,
            trades_file=args.trades,
            param_grid_file=None,
            friction_file=args.friction,
            transfer_file=args.transfer,
            trial_count=args.trial_count,
            holdout_status=args.holdout_status,
            strategy_version=args.strategy_version,
            parent_run_id=args.parent_run_id,
            cscv_blocks=args.cscv_blocks,
            purge_bars=args.purge_bars,
            bootstrap_samples=args.bootstrap_samples,
            seed=args.seed,
            profile=args.profile or "core",
        )

    _validate_output_paths(
        source_path,
        json_path=args.json,
        markdown_path=args.markdown,
        embed_path=args.embed,
    )

    if args.validate_only:
        loaded = layers_and_report.load_all_inputs(config, base_dir)
        out = {
            "valid": True,
            "tool": "ethan-audit",
            "candidate": loaded["candidate"],
            "baseline": loaded["baseline"],
            "inputs": sorted(config["inputs"].keys()),
        }
        print(dump_strict_json(out, compact=True))
        return EXIT_OK

    eff_profile = args.profile or config["analysis"].get("profile", "core")
    bundle = layers_and_report.run_audit_bundle(
        config,
        base_dir,
        profile=eff_profile,
        include_definitions=bool(args.include_definitions),
        extra_assumptions=extra_assumptions,
    )
    report = bundle["report"]
    brief = bundle["brief"]

    # Prepare ALL file outputs in memory before touching disk so a late error leaves zero partials.
    md_text = report_mod.render_markdown(report) if (args.markdown or args.out) else None
    json_text = dump_strict_json(report, compact=True) + "\n" if args.json else None
    embed_id = args.embed_id or "overfit-guard-data"
    embed_text = (
        report_mod.prepare_embed_html(args.embed, embed_id, report)
        if args.embed
        else None
    )

    wrote = False
    if args.out is not None and md_text is not None:
        write_run_bundle(
            args.out,
            brief=brief,
            report=report,
            markdown=md_text,
            handoff=bundle["handoff"],
            provenance=bundle["provenance"],
            resolved_config=bundle["resolved_config"],
            details=bundle["details"],
            definitions_snapshot=bundle["definitions_snapshot"],
        )
        wrote = True
    if args.json and json_text is not None:
        atomic_write_text(args.json, json_text)
        if not args.brief:
            print(f"wrote {args.json}")
        wrote = True
    if args.markdown and md_text is not None:
        atomic_write_text(args.markdown, md_text)
        if not args.brief:
            print(f"wrote {args.markdown}")
        wrote = True
    if args.embed and embed_text is not None:
        atomic_write_text(args.embed, embed_text)
        if not args.brief:
            print(f"embedded #{embed_id} in {args.embed}")
        wrote = True

    if args.brief:
        print(dump_strict_json(brief, compact=True))
    elif not wrote:
        print(dump_strict_json(report, compact=True))
    return EXIT_OK


def main(argv: list[str] | None = None) -> int:
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    debug_flag = "--debug" in raw_argv

    # Backward compatibility: route legacy `overfit_guard.py --config ...` directly to `run`
    if raw_argv and raw_argv[0] not in _SUBCOMMANDS and raw_argv[0] not in ("-h", "--help"):
        if raw_argv[0] == "--debug":
            rest = [a for a in raw_argv[1:]]
            if rest and rest[0] not in _SUBCOMMANDS and rest[0] not in ("-h", "--help"):
                raw_argv = ["run", *raw_argv]
        else:
            raw_argv = ["run", *raw_argv]

    parser = _build_parser()
    try:
        args = parser.parse_args(raw_argv)
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else EXIT_CONFIG_ERROR
        return code

    debug = bool(getattr(args, "debug", False) or debug_flag)
    try:
        if args.command == "inspect":
            res = inspect_cmd.inspect_inputs(
                returns_file=args.returns,
                trades_file=args.trades,
                param_grid_file=args.param_grid,
                friction_file=args.friction,
                transfer_file=args.transfer,
                draft_out=args.draft,
            )
            print(dump_strict_json(res, compact=True))
            return EXIT_OK

        if args.command == "run":
            return _run_command(args)

        if args.command == "show":
            res = show_run_artifact(
                args.run_dir,
                check_id=args.check_id,
                exceptions=bool(args.exceptions),
                limit=int(args.limit),
            )
            print(dump_strict_json(res, compact=True))
            return EXIT_OK

        if args.command == "explain":
            res = explain_metric(definitions.METRICS_CATALOG_PATH, args.metric_id)
            print(dump_strict_json(res, compact=False))
            return EXIT_OK

        raise ConfigError(f"Unknown command: {args.command}")
    except PreconditionError as exc:
        _emit_error(
            exc.code,
            str(exc),
            field=exc.field,
            allowed=exc.allowed,
            retryable=exc.retryable,
            debug=debug,
        )
        return EXIT_PRECONDITION_ERROR
    except ConfigError as exc:
        _emit_error(
            exc.code,
            str(exc),
            field=exc.field,
            allowed=exc.allowed,
            retryable=exc.retryable,
            debug=debug,
        )
        return EXIT_CONFIG_ERROR
    except (io_loaders.LoaderError, report_mod.EmbedError, FileNotFoundError, KeyError, ValueError) as exc:
        code = (
            "UNKNOWN_METRIC"
            if isinstance(exc, KeyError)
            else ("FILE_NOT_FOUND" if isinstance(exc, FileNotFoundError) else "INPUT_ERROR")
        )
        _emit_error(code, str(exc), retryable=True, debug=debug)
        return EXIT_CONFIG_ERROR
    except OSError as exc:
        _emit_error("IO_ERROR", str(exc), retryable=False, debug=debug)
        return EXIT_RUNTIME_ERROR
    except Exception as exc:  # pragma: no cover
        _emit_error("RUNTIME_ERROR", str(exc), retryable=False, debug=debug)
        return EXIT_RUNTIME_ERROR


if __name__ == "__main__":
    raise SystemExit(main())
