#!/usr/bin/env python3
"""Weekly review reminder: drops a note in inbox/ and fires a best-effort OS notification.

Schedule this script (launchd on macOS, cron on Linux, Task Scheduler on Windows);
it never runs the assistant itself. The owner opens their agent and runs
/weekly-review when they see the reminder, the weekly ritual. The monthly one is
/review-knowledge -w 30. Idempotent: one reminder per day maximum, and the
notification fires only when that day's reminder is written, so a scheduler
running it hourly notifies once a day.

`--problems` is the monthly counterpart. It reads the favorite problems the
owner keeps in `sources/internal/favorite-problems.md`, one observation per
problem (`- [problem] {slug}: {question}`), counts for each the notes tagged
`problem/{slug}`, and drops `inbox/YYYY-MM-01-note-problems-watch.md`, dated on the first of the month in
both its name and its `date` field, at most one per calendar month. The note
is tagged `problem-watch`, and the count leaves out every note carrying that
tag, so a watch never inflates the count the next one reports. Nothing is written when the file is absent or lists no
problem. The watch itself is run by the agent with the librarian skill, this
script only reminds.

The note validates against the `note` schema: `type`, `schema_version`, the
required `title` and `date`, `note_type: reminder`, and `written_by: agent`
since no human wrote it. It lands in inbox/, the quarantine for generated
material. Neither note is written through a symlink or outside the workspace.
"""

import argparse
import datetime
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import corpus  # noqa: E402
import frontmatter as F  # noqa: E402
from check_helpers import as_list, scalar  # noqa: E402

WORKSPACE = Path(__file__).resolve().parent.parent.parent
INBOX = WORKSPACE / "inbox"

MESSAGE = "Review time: open your agent and run /weekly-review"
PROBLEMS_MESSAGE = "Problems watch: ask your agent to run the favorite-problems watch"
PROBLEMS_FILE = Path("sources") / "internal" / "favorite-problems.md"
WATCH_TAG = "problem-watch"
PROBLEM_RE = re.compile(r"^\s*-\s+\[problem\]\s+([^\s:]+)\s*:\s*(.+?)\s*$")


def safe_inbox_target(path):
    """Refuse an inbox path that is a symlink or resolves outside the workspace.

    Same guard as `log_event.safe_target`, applied to the inbox. A dangling
    symlink counts, since `exists()` is false on it and a write would follow it.
    """
    for candidate in (INBOX, path):
        if candidate.is_symlink():
            raise ValueError(f"refusing to write through a symlink: {candidate}")
    if WORKSPACE.resolve() not in path.resolve().parents:
        raise ValueError(f"path outside the workspace: {path}")
    return path


def write_reminder(today):
    if not INBOX.is_dir():
        return None
    path = safe_inbox_target(INBOX / f"{today}-note-curation-reminder.md")
    if path.exists():
        return None
    # Fixed values, so written as literal lines rather than through
    # frontmatter.py. `date` stays unquoted like every dated note in the
    # workspace, where the shared writer would quote it as a YAML date.
    lines = [
        "---",
        f"title: Curation reminder {today}",
        "type: note",
        "schema_version: 1",
        f"date: {today}",
        "note_type: reminder",
        "written_by: agent",
        "---",
        "",
        "# Curation reminder",
        "",
        f"{MESSAGE}.",
        "Delete this file once the review is done.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def read_problems():
    """The (slug, question) pairs of the favorite problems file, [] when absent."""
    path = WORKSPACE / PROBLEMS_FILE
    if not path.is_file():
        return []
    found = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = PROBLEM_RE.match(line)
        if match:
            found.append((match.group(1), match.group(2)))
    return found


def count_tagged(slugs):
    """Map each slug to the number of corpus notes tagged `problem/{slug}`.

    Notes tagged `problem-watch` are left out, so a watch never inflates the
    count the next one reports. A note an agent wrote on the owner's behalf
    (a capture tagged `problem/x`) is material and is counted.
    """
    wanted = {f"problem/{slug}": slug for slug in slugs}
    counts = {slug: 0 for slug in slugs}
    for path, _rel in corpus.iter_corpus_notes(WORKSPACE):
        try:
            _, fm = F.read_file(path)
        except (OSError, UnicodeDecodeError):
            continue
        tags = set(as_list(fm, "tags"))
        if WATCH_TAG in tags:
            continue
        for tag in tags:
            if tag in wanted:
                counts[wanted[tag]] += 1
    return counts


def write_problems_watch(today):
    month = today[:7]
    problems = read_problems()
    if not INBOX.is_dir() or not problems:
        return None
    path = safe_inbox_target(INBOX / f"{month}-01-note-problems-watch.md")
    if path.exists():
        return None
    counts = count_tagged([slug for slug, _ in problems])
    # Literal lines like the weekly reminder, so `date` stays unquoted.
    lines = [
        "---",
        f"title: Problems watch {month}",
        "type: note",
        "schema_version: 1",
        f"date: {month}-01",
        f"tags: [{WATCH_TAG}]",
        "note_type: reminder",
        "written_by: agent",
        "---",
        "",
        "# Problems watch",
        "",
    ]
    for slug, question in problems:
        n = counts[slug]
        lines.append(f"- {slug}: {question} ({n} note{'s' if n != 1 else ''} tagged problem/{slug})")
    lines += [
        "",
        "Ask your agent: run the favorite-problems watch with the librarian skill.",
        "Delete this file once the watch is done.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def notify(message=MESSAGE):
    system = platform.system()
    try:
        if system == "Darwin":
            script = f'display notification "{message}" with title "Second brain"'
            subprocess.run(["osascript", "-e", script],
                           check=False, capture_output=True, timeout=10)
        elif system == "Linux":
            subprocess.run(["notify-send", "Second brain", message],
                           check=False, capture_output=True, timeout=10)
        elif system == "Windows":
            popup = f"(New-Object -ComObject Wscript.Shell).Popup('{message}', 10, 'Second brain')"
            subprocess.run(["powershell", "-NoProfile", "-Command", popup],
                           check=False, capture_output=True, timeout=15)
    except Exception:
        pass  # notification is best-effort, the inbox note is the reliable channel


def main(argv=None):
    parser = argparse.ArgumentParser(description="Drop a review reminder note in inbox/.")
    parser.add_argument("--problems", action="store_true",
                        help="monthly favorite-problems watch instead of the weekly reminder")
    args = parser.parse_args(argv)
    today = datetime.date.today().isoformat()
    try:
        if args.problems:
            created = write_problems_watch(today)
            message = PROBLEMS_MESSAGE
        else:
            created = write_reminder(today)
            message = MESSAGE
    except ValueError as exc:
        print(f"curation_reminder: {exc}", file=sys.stderr)
        return 1
    if created:
        notify(message)
        print(f"Reminder written: {created}")
    else:
        print("Reminder already present, inbox/ missing or no problem listed, nothing written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
