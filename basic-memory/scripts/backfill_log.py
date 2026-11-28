#!/usr/bin/env python3
"""Rebuild the operations log, `log/YYYY-MM.md`, from the git history.

A workspace older than 0.9.0 has no log, so its first weekly review has nothing
to read. This pass writes one line per commit, in the grammar of
`log_event.py`, into the month file of the commit's author date:

    - [2026-11-28 14:52] commit eedf7ef | chore: release 0.8.1 | CHANGELOG.md, .sb-config.json

It is deterministic and reads only `git log`, so it spends no model tokens.
Dry-run by default: it prints what it would add, month by month. `--apply`
writes. A commit already present in its month file, matched on its short hash,
is skipped, so a second run adds nothing. Existing lines are kept and the month
file is re-sorted by timestamp, which places the rebuilt history before the
events logged since. Run nothing else that writes to the workspace during
`--apply`: it rewrites each month file whole, so a line appended meanwhile
by `log_event.py` would be lost.

Usage, from the workspace root:

    python3 -I basic-memory/scripts/backfill_log.py            # dry-run
    python3 -I basic-memory/scripts/backfill_log.py --apply
    python3 -I basic-memory/scripts/backfill_log.py --stats    # counts only, as JSON
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import log_event as L  # noqa: E402

MAX_PATHS = 5
# A fixed hash length: git lengthens %h as a repository grows, which would
# defeat the duplicate check of a later run.
SHA_LEN = 12
RS, US = "\x1e", "\x1f"


def read_commits(root: Path, since: str | None = None) -> list[dict]:
    """Every commit, oldest first: hash, committer date in local time, subject, paths.

    The committer date is the one `--since` filters on, and local time is what
    `log_event.py` writes, so both land in the same month file and sort together.
    Paths keep their accents (`core.quotePath=false`).
    """
    cmd = ["git", "-c", "core.quotePath=false", "-C", str(root), "log", "--reverse", "--name-only",
           "--date=format-local:%Y-%m-%d %H:%M", "--pretty=format:" + RS + "%H" + US + "%cd" + US + "%s"]
    if since:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", since):
            since += " 00:00"  # git gives a bare date the current time of day
        cmd.append("--since=%s" % since)
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    commits = []
    for block in out.split(RS):
        block = block.strip("\n")
        if not block:
            continue
        head, _, rest = block.partition("\n")
        parts = head.split(US)
        if len(parts) != 3:
            continue
        sha, date, subject = parts
        paths = [p for p in rest.splitlines() if p.strip()]
        commits.append({"sha": sha[:SHA_LEN], "when": datetime.datetime.strptime(date, "%Y-%m-%d %H:%M"),
                        "subject": subject, "paths": paths})
    return commits


def commit_line(c: dict) -> str:
    """Every path under knowledge/ is kept, since the digest finds new knowledge by
    these paths, then other paths up to MAX_PATHS in total."""
    knowledge = [p for p in c["paths"] if p.startswith("knowledge/")]
    others = [p for p in c["paths"] if not p.startswith("knowledge/")]
    paths = knowledge + others[:max(0, MAX_PATHS - len(knowledge))]
    if len(c["paths"]) > len(paths):
        paths = paths + ["+%d more" % (len(c["paths"]) - len(paths))]
    return L.format_line(c["when"], "commit %s" % c["sha"], c["subject"], paths)


def plan(root: Path, commits: list[dict]) -> dict[str, list[str]]:
    """Month file name to the lines it lacks."""
    todo: dict[str, list[str]] = defaultdict(list)
    existing: dict[str, str] = {}
    for c in commits:
        target = L.month_file(root, c["when"])
        key = target.name
        if key not in existing:
            existing[key] = target.read_text(encoding="utf-8") if target.exists() else ""
        if ("] commit %s |" % c["sha"]) in existing[key]:
            continue
        todo[key].append(commit_line(c))
    return dict(todo)


def merge(text: str, new_lines: list[str], when: datetime.datetime) -> str:
    """Keep the header and every non-entry line, sort all entries by timestamp."""
    if not text:
        text = L.header(when)
    head, entries = [], []
    for line in text.splitlines():
        (entries if L.LINE_RE.match(line) else head).append(line)
    entries.extend(new_lines)
    entries.sort(key=lambda s: L.LINE_RE.match(s).group(1))
    while head and not head[-1].strip():
        head.pop()
    return "\n".join(head) + "\n\n" + "\n".join(entries) + "\n"


def write_atomic(target: Path, text: str) -> None:
    fd, tmp = tempfile.mkstemp(dir=target.parent, prefix=".log-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(text.encode("utf-8"))
        os.chmod(tmp, 0o644)
        os.replace(tmp, target)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def apply(root: Path, todo: dict[str, list[str]]) -> None:
    for name, lines in sorted(todo.items()):
        when = datetime.datetime.strptime(name[:-3], "%Y-%m")
        target = L.safe_target(root, root / L.LOG_DIR / name)
        target.parent.mkdir(parents=True, exist_ok=True)
        current = target.read_text(encoding="utf-8") if target.exists() else ""
        write_atomic(target, merge(current, lines, when))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--apply", action="store_true", help="write the missing lines")
    parser.add_argument("--stats", action="store_true", help="print counts as JSON and stop")
    parser.add_argument("--since", help="only commits after this date, YYYY-MM-DD")
    parser.add_argument("--root", default=str(L.WORKSPACE), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    root = Path(args.root)
    try:
        commits = read_commits(root, args.since)
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        print("backfill_log: cannot read the git history: %s" % exc, file=sys.stderr)
        return 1
    todo = plan(root, commits)
    missing = sum(len(v) for v in todo.values())
    if args.stats:
        print(json.dumps({"commits": len(commits), "missing_lines": missing,
                          "months": len(todo), "paths": sum(len(c["paths"]) for c in commits)}))
        return 0
    for name, lines in sorted(todo.items()):
        print("%s/%s: %d line(s) to add" % (L.LOG_DIR, name, len(lines)))
        for line in lines[:3]:
            print("  " + line)
        if len(lines) > 3:
            print("  ...")
    if not missing:
        print("nothing to add, the log already covers the history")
        return 0
    if not args.apply:
        print("dry-run: %d line(s) over %d month(s). Rerun with --apply to write." % (missing, len(todo)))
        return 0
    try:
        apply(root, todo)
    except ValueError as exc:
        print("backfill_log: %s" % exc, file=sys.stderr)
        return 1
    print("wrote %d line(s) over %d month(s)" % (missing, len(todo)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
