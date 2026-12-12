#!/usr/bin/env python3
"""Sync or verify shared zero-dependency core modules copied into standalone skills."""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
CORE_DIR = REPO_ROOT / "tools" / "skill_core"
TARGETS = (
    REPO_ROOT / "skills" / "ethan-audit" / "scripts" / "ethan_audit",
    REPO_ROOT / "skills" / "ethan-diagnose" / "scripts" / "ethan_diagnose",
)
SYNC_FILES = ("records.py", "contract.py")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync or check tools/skill_core copies in skills/")
    parser.add_argument("--check", action="store_true", help="Verify copies match byte-for-byte without writing")
    args = parser.parse_args(argv)

    mismatches: list[str] = []
    for fname in SYNC_FILES:
        src = CORE_DIR / fname
        if not src.is_file():
            print(f"ERROR: missing source file {src}", file=sys.stderr)
            return 2
        src_bytes = src.read_bytes()
        src_hash = _sha256(src)
        for target_dir in TARGETS:
            dst = target_dir / fname
            if args.check:
                if not dst.is_file() or _sha256(dst) != src_hash:
                    mismatches.append(str(dst.relative_to(REPO_ROOT)))
            else:
                target_dir.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src_bytes)
                print(f"synced {dst.relative_to(REPO_ROOT)} ({src_hash[:12]})")

    if args.check:
        if mismatches:
            print("DRIFT detected in synced skill core files:", file=sys.stderr)
            for item in mismatches:
                print(f"  - {item}", file=sys.stderr)
            print("Run: python3 tools/sync_skill_core.py", file=sys.stderr)
            return 1
        print(f"OK: {len(SYNC_FILES) * len(TARGETS)} synced skill core files match tools/skill_core/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
