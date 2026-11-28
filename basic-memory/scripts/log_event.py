#!/usr/bin/env python3
"""Append one line to the workspace operations log, `log/YYYY-MM.md`.

Every skill that writes into the workspace calls this once at the end of its run,
so the next agent, in any harness, can answer "what changed since the last
review?" with a `grep` on a date instead of reading the history. The log is
infrastructure, not a note: it carries no frontmatter, it is not part of the
note zones that `corpus.py` walks, and `/sb-init` excludes it from the
Basic Memory index.

One line per event, in a grammar `grep` and `backfill_log.py` both read:

    - [2026-11-28 14:52] capture | filed email from Globex | sources/clients/globex/website/emails/x.md

Usage, from the workspace root:

    python3 -I basic-memory/scripts/log_event.py --skill capture \\
        --action "filed email from Globex" --path sources/clients/globex/website/emails/x.md

Agents read the log by month and by date, never whole: `grep '^- \\[2026-11-2' log/2026-11.md`.
"""

from __future__ import annotations

import argparse
import datetime
import os
import re
import sys
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent.parent
LOG_DIR = "log"
# Binary mode on Windows, so a line ends with \n there too.
BINARY = getattr(os, "O_BINARY", 0)
LINE_RE = re.compile(r"^- \[(\d{4}-\d{2}-\d{2} \d{2}:\d{2})\] ")


def clean(text: str) -> str:
    """One field of a log line: no newline, no column separator."""
    return re.sub(r"\s+", " ", str(text).replace("|", "/")).strip()


def format_line(when: datetime.datetime, skill: str, action: str, paths) -> str:
    joined = ", ".join(clean(p) for p in paths if clean(p))
    return "- [%s] %s | %s | %s" % (when.strftime("%Y-%m-%d %H:%M"), clean(skill), clean(action), joined or "-")


def month_file(root: Path, when: datetime.datetime) -> Path:
    return root / LOG_DIR / ("%s.md" % when.strftime("%Y-%m"))


def header(when: datetime.datetime) -> str:
    return ("# Operations log, %s\n\n"
            "One line per write by a skill or an agent. Read it by date with grep, never whole.\n\n"
            % when.strftime("%Y-%m"))


def safe_target(root: Path, target: Path) -> Path:
    """Refuse a log path that is a symlink or resolves outside the workspace."""
    log_dir = root / LOG_DIR
    for candidate in (log_dir, target):
        if candidate.is_symlink():
            raise ValueError("refusing to write through a symlink: %s" % candidate)
    resolved_root = root.resolve()
    resolved = target.resolve()
    if resolved_root not in resolved.parents:
        raise ValueError("log path outside the workspace: %s" % target)
    return target


def append(root: Path, line: str, when: datetime.datetime) -> Path:
    """Append `line` to the month file, creating the file and its header if needed.

    The line is written with one `write` on a descriptor opened in append mode,
    which keeps concurrent appends from interleaving on a local file system.
    """
    target = safe_target(root, month_file(root, when))
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | BINARY
        try:
            fd = os.open(target, flags, 0o644)
            with os.fdopen(fd, "wb") as fh:
                fh.write(header(when).encode("utf-8"))
        except FileExistsError:
            pass
    data = (line.rstrip("\n") + "\n").encode("utf-8")
    fd = os.open(target, os.O_WRONLY | os.O_APPEND | BINARY)
    try:
        os.write(fd, data)
    finally:
        os.close(fd)
    return target


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--skill", required=True, help="skill or actor name, e.g. capture, to-knowledge, agent")
    parser.add_argument("--action", required=True, help="what was done, in a few words")
    parser.add_argument("--path", action="append", default=[], help="a path written, repeatable")
    parser.add_argument("--when", help="timestamp YYYY-MM-DD HH:MM, defaults to now")
    parser.add_argument("--root", default=str(WORKSPACE), help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    when = (datetime.datetime.strptime(args.when, "%Y-%m-%d %H:%M") if args.when
            else datetime.datetime.now().replace(second=0, microsecond=0))
    try:
        target = append(Path(args.root), format_line(when, args.skill, args.action, args.path), when)
    except ValueError as exc:
        print("log_event: %s" % exc, file=sys.stderr)
        return 1
    print(target.relative_to(Path(args.root)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
