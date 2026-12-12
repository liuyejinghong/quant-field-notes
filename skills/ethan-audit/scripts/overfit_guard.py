"""ethan-audit CLI: 6-layer backtest & trial-pool overfitting detector.

Usage:
    python3 scripts/overfit_guard.py --config examples/overfit-guard.toml \
        --json out/audit.json --markdown out/audit.md
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

# Ensure sibling package `ethan_audit` resolves when invoked as `python3 scripts/overfit_guard.py`.
_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

from ethan_audit import io_loaders, layers_and_report  # noqa: E402
from ethan_audit.config import ConfigError, load_config  # noqa: E402
from ethan_audit.records import atomic_write_text, dump_strict_json, sanitize_json  # noqa: E402

_sanitize_json = sanitize_json

__all__ = ["ConfigError", "load_config", "main", "_sanitize_json"]


def _validate_output_paths(
    config_path: Path,
    *,
    json_path: Path | None,
    markdown_path: Path | None,
    embed_path: Path | None,
) -> None:
    """Reject colliding output targets or overwriting the input config file before writing."""
    resolved_config = config_path.resolve()
    targets: list[tuple[str, Path]] = []
    if json_path is not None:
        targets.append(("--json", json_path.resolve()))
    if markdown_path is not None:
        targets.append(("--markdown", markdown_path.resolve()))
    if embed_path is not None:
        targets.append(("--embed", embed_path.resolve()))

    seen: dict[Path, str] = {}
    for flag, target in targets:
        if target == resolved_config:
            raise ConfigError(f"{flag} output path cannot overwrite --config file: {target}")
        if target in seen:
            raise ConfigError(f"{seen[target]} and {flag} resolve to the same output path: {target}")
        seen[target] = flag


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="ethan-audit: run 6-layer backtest & trial-pool overfitting diagnostics."
    )
    parser.add_argument("--config", type=Path, required=True, help="TOML or JSON config file")
    parser.add_argument("--json", type=Path, help="write full audit JSON here")
    parser.add_argument(
        "--markdown",
        "--md",
        dest="markdown",
        type=Path,
        help="write 1-page Chinese Markdown report here",
    )
    parser.add_argument(
        "--embed",
        type=Path,
        metavar="HTML",
        help="replace JSON in an existing <script type=application/json id=...> block",
    )
    parser.add_argument(
        "--embed-id",
        default=None,
        help="script id to replace with --embed (default: overfit-guard-data)",
    )
    args = parser.parse_args(argv)
    if args.embed_id and not args.embed:
        parser.error("--embed-id requires --embed")

    try:
        config_path = args.config.resolve()
        _validate_output_paths(
            config_path,
            json_path=args.json,
            markdown_path=args.markdown,
            embed_path=args.embed,
        )
        config = load_config(config_path)
        raw_report = layers_and_report.run_audit(config, config_path.parent)
        report: Any = sanitize_json(raw_report)

        # Prepare ALL outputs in memory before touching disk so a late error leaves zero partial files.
        json_text = dump_strict_json(report) + "\n" if args.json else None
        md_text = layers_and_report.render_markdown(raw_report) if args.markdown else None
        embed_id = args.embed_id or "overfit-guard-data"
        embed_text = (
            layers_and_report.prepare_embed_html(args.embed, embed_id, report)
            if args.embed
            else None
        )

        wrote = False
        if args.json and json_text is not None:
            atomic_write_text(args.json, json_text)
            print(f"wrote {args.json}")
            wrote = True
        if args.markdown and md_text is not None:
            atomic_write_text(args.markdown, md_text)
            print(f"wrote {args.markdown}")
            wrote = True
        if args.embed and embed_text is not None:
            atomic_write_text(args.embed, embed_text)
            print(f"embedded #{embed_id} in {args.embed}")
            wrote = True
        if not wrote:
            print(dump_strict_json(report))
    except (ConfigError, io_loaders.LoaderError, layers_and_report.EmbedError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
