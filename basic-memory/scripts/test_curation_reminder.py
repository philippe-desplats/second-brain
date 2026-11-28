#!/usr/bin/env python3
"""Tests for `curation_reminder.py`. The OS notification is replaced by a counter.

Run from the workspace root:

    python3 -I -m unittest discover -s basic-memory/scripts -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import check_helpers as H  # noqa: E402
import curation_reminder as R  # noqa: E402
import frontmatter as F  # noqa: E402

try:
    import yaml
except ImportError:  # the stdlib-only interpreter
    yaml = None


class Reminder(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.inbox = self.root / "inbox"
        self.inbox.mkdir()
        self.calls = 0

        def fake_notify(*args):
            self.calls += 1

        for name, value in (("INBOX", self.inbox), ("WORKSPACE", self.root), ("notify", fake_notify)):
            original = getattr(R, name)
            setattr(R, name, value)
            self.addCleanup(setattr, R, name, original)

    def run_main(self, *argv):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            R.main(list(argv))
        return out.getvalue()

    def run_main_err(self, *argv):
        """Run main expecting a refusal: exit code 1 and a message on stderr."""
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
            code = R.main(list(argv))
        self.assertEqual(code, 1)
        self.assertTrue(err.getvalue().startswith("curation_reminder: "))
        return err.getvalue()

    def test_notifies_once_per_day(self):
        self.run_main()
        second = self.run_main()
        self.assertEqual(self.calls, 1)
        self.assertEqual(len(list(self.inbox.glob("*.md"))), 1)
        self.assertIn("nothing written", second)

    def test_no_inbox_no_notification(self):
        self.inbox.rmdir()
        self.run_main()
        self.assertEqual(self.calls, 0)

    def test_note_validates_against_the_note_schema(self):
        self.run_main()
        path = next(self.inbox.glob("*.md"))
        _, fm = F.read_file(path)
        self.assertEqual(fm.get("type"), "note")
        self.assertEqual(fm.get("schema_version"), "1")
        declared = H.load_schemas(HERE.parent / "schemas")["note"]
        required = {k for k, req in declared.items() if req}
        self.assertLessEqual(required, set(fm.keys()))
        self.assertLessEqual(set(fm.keys()) - {"type", "schema_version"}, set(declared))
        self.assertEqual(fm.get("note_type"), "reminder")
        if yaml is not None:
            data = yaml.safe_load(F.split(path.read_text(encoding="utf-8")).block)
            self.assertEqual(data["schema_version"], 1)

    def test_message_points_at_the_weekly_review(self):
        self.assertEqual(R.MESSAGE, "Review time: open your agent and run /weekly-review")
        self.run_main()
        text = next(self.inbox.glob("*.md")).read_text(encoding="utf-8")
        self.assertIn("/weekly-review", text)
        self.assertNotIn("review-knowledge -w 7", text)


class ProblemsWatch(Reminder):
    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def problems_file(self, *lines):
        self.write("sources/internal/favorite-problems.md",
                   "---\ntitle: Problems\ntype: note\n---\n\n" + "\n".join(lines) + "\n")

    def watch(self):
        return list(self.inbox.glob("*-note-problems-watch.md"))

    def test_no_file_writes_nothing(self):
        self.run_main("--problems")
        self.assertEqual(self.watch(), [])
        self.assertEqual(self.calls, 0)

    def test_file_without_problem_writes_nothing(self):
        self.problems_file("- [idea] something: not a problem")
        self.run_main("--problems")
        self.assertEqual(self.watch(), [])

    def test_lists_each_problem_with_its_count(self):
        self.problems_file("- [problem] sleep: How do I sleep better?",
                           "- [problem] focus: What breaks my focus?")
        for i, tags in enumerate(("[problem/sleep]", "[problem/sleep, x]", "[other]")):
            self.write(f"sources/internal/p/2026-07-0{i + 1}-note-a.md",
                       f"---\ntitle: A{i}\ntype: note\ntags: {tags}\n---\n\nbody\n")
        self.run_main("--problems")
        (path,) = self.watch()
        text = path.read_text(encoding="utf-8")
        self.assertRegex(path.name, r"^\d{4}-\d{2}-01-note-problems-watch\.md$")
        self.assertIn("sleep: How do I sleep better? (2 notes tagged problem/sleep)", text)
        self.assertIn("focus: What breaks my focus? (0 notes tagged problem/focus)", text)
        self.assertIn("Ask your agent: run the favorite-problems watch with the librarian skill.", text)
        self.assertEqual(self.calls, 1)

    def test_one_per_month(self):
        self.problems_file("- [problem] sleep: How do I sleep better?")
        self.run_main("--problems")
        second = self.run_main("--problems")
        self.assertEqual(len(self.watch()), 1)
        self.assertEqual(self.calls, 1)
        self.assertIn("nothing written", second)

    def test_note_validates_against_the_note_schema(self):
        self.problems_file("- [problem] sleep: How do I sleep better?")
        self.run_main("--problems")
        _, fm = F.read_file(self.watch()[0])
        declared = H.load_schemas(HERE.parent / "schemas")["note"]
        self.assertLessEqual({k for k, req in declared.items() if req}, set(fm.keys()))
        self.assertLessEqual(set(fm.keys()) - {"type", "schema_version"}, set(declared))
        self.assertEqual(fm.get("written_by"), "agent")

    def test_watch_note_is_dated_on_the_first_and_tagged(self):
        self.problems_file("- [problem] sleep: How do I sleep better?")
        self.run_main("--problems")
        path = self.watch()[0]
        _, fm = F.read_file(path)
        self.assertEqual(fm.get("date"), path.name[:7] + "-01")
        self.assertEqual(fm.get("tags"), ["problem-watch"])

    def test_agent_written_capture_is_counted_and_watch_note_is_not(self):
        self.problems_file("- [problem] sleep: How do I sleep better?")
        self.write("sources/internal/p/2026-07-01-note-a.md",
                   "---\ntitle: A\ntype: note\nwritten_by: agent\ntags: [problem/sleep]\n---\n\nbody\n")
        self.write("inbox/2026-07-01-note-watch-sleep.md",
                   "---\ntitle: W\ntype: note\nwritten_by: agent\ntags: [problem/sleep, problem-watch]\n---\n\nbody\n")
        self.run_main("--problems")
        text = self.watch()[0].read_text(encoding="utf-8")
        self.assertIn("(1 note tagged problem/sleep)", text)

    def test_symlinked_target_is_refused_for_the_problems_note(self):
        self.problems_file("- [problem] sleep: How do I sleep better?")
        outside = self.root / "elsewhere.md"
        outside.write_text("keep", encoding="utf-8")
        month = R.datetime.date.today().isoformat()[:7]
        (self.inbox / f"{month}-01-note-problems-watch.md").symlink_to(outside)
        self.run_main_err("--problems")
        self.assertEqual(outside.read_text(encoding="utf-8"), "keep")
        self.assertEqual(self.calls, 0)

    def test_inbox_symlink_outside_workspace_is_refused(self):
        self.problems_file("- [problem] sleep: How do I sleep better?")
        with tempfile.TemporaryDirectory() as elsewhere:
            self.inbox.rmdir()
            self.inbox.symlink_to(elsewhere)
            self.run_main_err("--problems")
            self.run_main_err()
            self.assertEqual(list(Path(elsewhere).iterdir()), [])
        self.assertEqual(self.calls, 0)


class SymlinkRefusal(Reminder):
    def test_weekly_reminder_refuses_a_dangling_symlink(self):
        target = self.root / "elsewhere.md"
        today = R.datetime.date.today().isoformat()
        (self.inbox / f"{today}-note-curation-reminder.md").symlink_to(target)
        self.run_main_err()
        self.assertFalse(target.exists())
        self.assertEqual(self.calls, 0)


if __name__ == "__main__":
    unittest.main()
