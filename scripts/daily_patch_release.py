#!/usr/bin/env python3
"""Daily aggregated patch release helper (vX.Y.Z -> vX.Y.(Z+1)).

Inspects commits between the latest semver tag (vX.Y.Z) and HEAD. When
substantive knowledge-base or tooling files changed, computes the next patch
version, builds release notes from the LOG.md diff and commit log, and either
prints a dry-run preview or creates an annotated tag + GitHub Release.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

SEMVER_TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
SUBSTANTIVE_PREFIXES = (
    "kb/",
    "skills/",
    "scripts/",
    "templates/",
    "sources/",
)
SUBSTANTIVE_FILES = {
    "SCHEMA.md",
    "README.md",
}
EXCLUDED_PATHS = {
    "scripts/daily_patch_release.py",
}


def run(cmd: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, text=True, capture_output=True, check=check)


def find_latest_semver_tag() -> tuple[str, tuple[int, int, int]]:
    out = run(["git", "tag", "--list", "v*"]).stdout.splitlines()
    parsed: list[tuple[tuple[int, int, int], str]] = []
    for raw in out:
        tag = raw.strip()
        m = SEMVER_TAG_RE.match(tag)
        if m:
            parsed.append(((int(m.group(1)), int(m.group(2)), int(m.group(3))), tag))
    if not parsed:
        raise RuntimeError("No existing vX.Y.Z semver tag found in repository.")
    parsed.sort()
    ver, tag = parsed[-1]
    return tag, ver


def tag_exists(tag: str) -> bool:
    res = run(["git", "rev-parse", "-q", "--verify", f"refs/tags/{tag}"], check=False)
    return res.returncode == 0


def load_card_count(rev: str | None = None) -> int | None:
    try:
        if rev is None:
            raw = pathlib.Path("index.json").read_text(encoding="utf-8")
        else:
            raw = run(["git", "show", f"{rev}:index.json"]).stdout
        data = json.loads(raw)
        cards = data.get("cards") if isinstance(data, dict) else data
        return len(cards) if isinstance(cards, list) else None
    except Exception:
        return None


def is_substantive(path: str) -> bool:
    if path in EXCLUDED_PATHS:
        return False
    if path in SUBSTANTIVE_FILES:
        return True
    return any(path.startswith(prefix) for prefix in SUBSTANTIVE_PREFIXES)


def extract_added_log_lines(base_tag: str, head: str) -> list[str]:
    diff = run(
        ["git", "diff", "-U0", f"{base_tag}..{head}", "--", "LOG.md"], check=False
    ).stdout
    entries: list[str] = []
    for line in diff.splitlines():
        if line.startswith("+++") or not line.startswith("+"):
            continue
        content = line[1:]
        if content.startswith("- **") or content.startswith("  - "):
            entries.append(content)
    return entries


def build_release_notes(
    base_tag: str,
    next_tag: str,
    head: str,
    prev_cards: int | None,
    curr_cards: int | None,
    log_entries: list[str],
    commits: list[str],
    repo: str,
) -> str:
    if prev_cards is not None and curr_cards is not None:
        if curr_cards == prev_cards:
            card_summary = f"全库保持 **{curr_cards} 篇**"
        else:
            card_summary = f"全库 `{prev_cards} → {curr_cards} 篇`（`{curr_cards - prev_cards:+d}`）"
    elif curr_cards is not None:
        card_summary = f"全库 **{curr_cards} 篇**"
    else:
        card_summary = "增量更新"

    lines = [f"## 日常增量汇总（{card_summary} · 自 `{base_tag}` 起聚合）", ""]
    if log_entries:
        lines.append("### 知识库增量日志（`LOG.md`）")
        lines.extend(log_entries)
        lines.append("")

    if commits:
        lines.append("### 包含提交")
        lines.extend(commits)
        lines.append("")

    if repo:
        lines.append(
            f"**Full Changelog**: https://github.com/{repo}/compare/{base_tag}...{next_tag}"
        )
    return "\n".join(lines).strip() + "\n"


def write_step_summary(text: str) -> None:
    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-tag", default=None, help="Override base semver tag")
    parser.add_argument("--head", default="HEAD", help="Target git revision")
    parser.add_argument(
        "--dry-run", action="store_true", help="Preview without tagging or releasing"
    )
    parser.add_argument(
        "--include-non-kb",
        action="store_true",
        help="Release even if only non-KB files (e.g. CI workflows) changed",
    )
    args = parser.parse_args()

    if args.base_tag:
        m = SEMVER_TAG_RE.match(args.base_tag)
        if not m:
            print(f"ERROR: invalid --base-tag '{args.base_tag}'", file=sys.stderr)
            return 1
        base_tag = args.base_tag
        ver = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
    else:
        base_tag, ver = find_latest_semver_tag()

    commit_count = int(
        run(["git", "rev-list", f"{base_tag}..{args.head}", "--count"]).stdout.strip()
    )
    if commit_count == 0:
        msg = f"Skip: no new commits between {base_tag} and {args.head}."
        print(msg)
        write_step_summary(f"### Daily Patch Release\n\n{msg}")
        return 0

    changed_files = [
        p.strip()
        for p in run(
            ["git", "diff", "--name-only", f"{base_tag}..{args.head}"]
        ).stdout.splitlines()
        if p.strip()
    ]
    substantive = [p for p in changed_files if is_substantive(p)]
    if not substantive and not args.include_non_kb:
        msg = (
            f"Skip: {commit_count} commit(s) since {base_tag} contain no substantive "
            f"KB/skills/scripts changes ({len(changed_files)} file(s) changed)."
        )
        print(msg)
        write_step_summary(f"### Daily Patch Release\n\n{msg}")
        return 0

    next_tag = f"v{ver[0]}.{ver[1]}.{ver[2] + 1}"
    if not args.dry_run and tag_exists(next_tag):
        print(f"ERROR: target tag {next_tag} already exists.", file=sys.stderr)
        return 1

    cst_today = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y-%m-%d")
    prev_cards = load_card_count(base_tag)
    curr_cards = load_card_count(None if args.head == "HEAD" else args.head)
    card_label = f" · {curr_cards} 篇" if curr_cards is not None else ""
    title = f"{next_tag} — 日常增量更新（{cst_today}{card_label}）"

    log_entries = extract_added_log_lines(base_tag, args.head)
    commits = [
        line.strip()
        for line in run(
            [
                "git",
                "log",
                "--no-merges",
                "--pretty=format:- `%h` %s",
                f"{base_tag}..{args.head}",
            ]
        ).stdout.splitlines()
        if line.strip()
    ]
    repo = os.environ.get("GITHUB_REPOSITORY", "liuyejinghong/quant-field-notes")
    notes = build_release_notes(
        base_tag, next_tag, args.head, prev_cards, curr_cards, log_entries, commits, repo
    )

    print(f"Base tag : {base_tag}")
    print(f"Next tag : {next_tag}")
    print(f"Title    : {title}")
    print(f"Commits  : {commit_count} (substantive files: {len(substantive)})")
    print("--- RELEASE NOTES ---")
    print(notes)

    if args.dry_run:
        write_step_summary(
            f"### Daily Patch Release (Dry Run)\n\n"
            f"- **Target tag**: `{next_tag}` (from `{base_tag}`)\n"
            f"- **Title**: {title}\n\n{notes}"
        )
        return 0

    if os.environ.get("GITHUB_ACTIONS") == "true":
        run(["git", "config", "user.name", "github-actions[bot]"])
        run(
            [
                "git",
                "config",
                "user.email",
                "41898282+github-actions[bot]@users.noreply.github.com",
            ]
        )
    run(["git", "tag", "-a", next_tag, args.head, "-m", title])
    run(["git", "push", "origin", f"refs/tags/{next_tag}"])

    with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as tf:
        tf.write(notes)
        notes_path = tf.name
    try:
        res = run(
            [
                "gh",
                "release",
                "create",
                next_tag,
                "--title",
                title,
                "--notes-file",
                notes_path,
            ]
        )
        release_url = res.stdout.strip()
        print(f"Published: {release_url}")
        write_step_summary(
            f"### Daily Patch Release Published\n\n"
            f"- **Release**: [{next_tag}]({release_url})\n"
            f"- **Title**: {title}\n"
        )
    finally:
        pathlib.Path(notes_path).unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
