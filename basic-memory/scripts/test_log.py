#!/usr/bin/env python3
"""Tests for `log_event.py` and `backfill_log.py`.

Run from the workspace root:

    python3 -I -m unittest discover -s basic-memory/scripts -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import datetime
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import backfill_log as B  # noqa: E402
import log_event as L  # noqa: E402

WHEN = datetime.datetime(2026, 11, 28, 14, 52)


class Workspace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def run_main(self, module, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = module.main([*argv, "--root", str(self.root)])
        return code, out.getvalue()


class LogEvent(Workspace):
    def test_format_cleans_separators_and_newlines(self):
        line = L.format_line(WHEN, "capture", "filed | an\nemail", ["a.md", "b|c.md"])
        self.assertEqual(line, "- [2026-11-28 14:52] capture | filed / an email | a.md, b/c.md")

    def test_format_without_path(self):
        self.assertTrue(L.format_line(WHEN, "agent", "note", []).endswith("| -"))

    def test_append_creates_month_file_with_header(self):
        code, out = self.run_main(L, "--skill", "capture", "--action", "filed", "--path", "x.md",
                                  "--when", "2026-11-28 14:52")
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), "log/2026-11.md")
        text = (self.root / "log" / "2026-11.md").read_text()
        self.assertTrue(text.startswith("# Operations log, 2026-11"))
        self.assertIn("- [2026-11-28 14:52] capture | filed | x.md\n", text)

    def test_append_keeps_previous_lines_and_splits_by_month(self):
        for when in ("2026-11-28 10:00", "2026-11-29 11:00", "2026-12-01 09:00"):
            self.run_main(L, "--skill", "s", "--action", "a", "--when", when)
        nov = (self.root / "log" / "2026-11.md").read_text()
        self.assertEqual(nov.count("\n- ["), 2)
        self.assertTrue((self.root / "log" / "2026-12.md").exists())
        self.assertEqual(nov.count("# Operations log"), 1)

    def test_refuses_symlinked_log_dir(self):
        elsewhere = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, elsewhere)
        os.symlink(elsewhere, self.root / "log")
        code, _ = self.run_main(L, "--skill", "s", "--action", "a", "--when", "2026-11-28 10:00")
        self.assertEqual(code, 1)
        self.assertEqual(os.listdir(elsewhere), [])


def git(root, *args, date=None):
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
    if date:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, env=env)


@unittest.skipUnless(shutil.which("git"), "git is not installed")
class Backfill(Workspace):
    def setUp(self):
        super().setUp()
        git(self.root, "init", "-q")
        for i, date in enumerate(["2026-10-30T09:00:00", "2026-11-02T10:30:00", "2026-11-05T16:45:00"]):
            (self.root / ("f%d.md" % i)).write_text("x")
            git(self.root, "add", ".")
            git(self.root, "commit", "-q", "-m", "commit %d | with pipe" % i, date=date)

    def test_dry_run_writes_nothing(self):
        code, out = self.run_main(B)
        self.assertEqual(code, 0)
        self.assertIn("log/2026-11.md: 2 line(s) to add", out)
        self.assertIn("dry-run: 3 line(s) over 2 month(s)", out)
        self.assertFalse((self.root / "log").exists())

    def test_apply_writes_one_line_per_commit_and_is_idempotent(self):
        self.run_main(B, "--apply")
        nov = (self.root / "log" / "2026-11.md").read_text()
        self.assertEqual(nov.count("] commit "), 2)
        self.assertIn("| commit 1 / with pipe | f1.md", nov)
        code, out = self.run_main(B, "--apply")
        self.assertIn("nothing to add", out)
        self.assertEqual((self.root / "log" / "2026-11.md").read_text(), nov)

    def test_merge_sorts_history_before_later_events(self):
        L.append(self.root, L.format_line(datetime.datetime(2026, 11, 28, 8, 0), "capture", "late", []),
                 datetime.datetime(2026, 11, 28, 8, 0))
        self.run_main(B, "--apply")
        entries = [l for l in (self.root / "log" / "2026-11.md").read_text().splitlines() if l.startswith("- [")]
        self.assertEqual([e[3:19] for e in entries], ["2026-11-02 10:30", "2026-11-05 16:45", "2026-11-28 08:00"])

    def test_stats_reports_counts(self):
        code, out = self.run_main(B, "--stats")
        self.assertEqual(code, 0)
        self.assertIn('"commits": 3', out)
        self.assertIn('"missing_lines": 3', out)

    def test_since_bare_date_keeps_that_whole_day(self):
        code, out = self.run_main(B, "--stats", "--since", "2026-11-05")
        self.assertIn('"commits": 1', out)

    def test_long_path_lists_are_truncated(self):
        c = {"sha": "abc1234", "when": WHEN, "subject": "s", "paths": ["p%d" % i for i in range(8)]}
        self.assertTrue(B.commit_line(c).endswith("p0, p1, p2, p3, p4, +3 more"))

    def test_knowledge_paths_survive_truncation(self):
        paths = ["p%d" % i for i in range(8)] + ["knowledge/ops/a.md"]
        line = B.commit_line({"sha": "abc1234", "when": WHEN, "subject": "s", "paths": paths})
        self.assertIn("knowledge/ops/a.md, p0, p1, p2, p3, +4 more", line)

    def test_hash_length_is_fixed_so_reruns_stay_idempotent(self):
        self.run_main(B, "--apply")
        git(self.root, "config", "core.abbrev", "16")
        code, out = self.run_main(B, "--stats")
        self.assertIn('"missing_lines": 0', out)

    def test_written_file_is_world_readable(self):
        self.run_main(B, "--apply")
        mode = (self.root / "log" / "2026-11.md").stat().st_mode & 0o777
        self.assertEqual(mode, 0o644)

    def test_accented_paths_are_kept_readable(self):
        (self.root / "é dir.md").write_text("x")
        git(self.root, "add", ".")
        git(self.root, "commit", "-q", "-m", "accent", date="2026-11-06T10:00:00")
        self.run_main(B, "--apply")
        self.assertIn("é dir.md", (self.root / "log" / "2026-11.md").read_text())


if __name__ == "__main__":
    unittest.main()
