#!/usr/bin/env python3
"""Tests for `update_last_contact.py`, run on a throwaway workspace.

Run from the workspace root:

    python3 -I -m unittest discover -s basic-memory/scripts -p 'test_*.py'
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from test_check_helpers import WorkspaceCase, note  # noqa: E402

import frontmatter as F  # noqa: E402

PERSON = "atlas/people/jane-doe.md"


def person(extra="", name="Hélène Dupont", aliases="") -> str:
    return note(f"title: {name}\nname: {name}\ntype: person\n{aliases}{extra}", "# Person\n")


def email(day, **headers) -> str:
    lines = "".join(f"{k}: {v}\n" for k, v in headers.items())
    return note(f"title: Mail {day}\ntype: email\ndate: {day}\n{lines}", "Body\n")


def meeting(day, participants) -> str:
    return note(f"title: Meeting {day}\ntype: meeting\ndate: {day}\nparticipants: {participants}\n", "Body\n")


class UpdateLastContact(WorkspaceCase):
    def run_script(self, *args):
        out = self.ws.run("update_last_contact.py", *args)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def fields(self, rel=PERSON):
        _, fm = F.read_file(self.ws.root / rel)
        return fm.get("last_contact"), fm.get("last_contact_source")

    def text(self, rel=PERSON):
        return (self.ws.root / rel).read_text(encoding="utf-8")

    def mail(self, day, seq="01", **headers):
        self.ws.write(f"sources/clients/acme/web/emails/{day}-{seq}-in-x.md", email(day, **headers))

    def test_matches_through_alias_and_accents_and_writes_a_bare_date(self):
        self.ws.write(PERSON, person(aliases="aliases:\n- H. Dupont\n"))
        self.mail("2026-03-02", **{"from": "helene DUPONT"})
        self.mail("2026-04-10", seq="02", to="[Jane Roe, h. dupont]")
        out = self.run_script("--apply")
        self.assertIn("none -> 2026-04-10 (email)", out)
        self.assertEqual(self.fields(), ("2026-04-10", "email"))
        self.assertIn("\nlast_contact: 2026-04-10\n", self.text())
        self.assertNotIn('"2026-04-10"', self.text())

    def test_draft_and_cancelled_emails_do_not_count(self):
        self.ws.write(PERSON, person())
        self.mail("2026-05-05", **{"from": "Hélène Dupont", "status": "sent"})
        self.mail("2026-06-01", seq="02", to="[Hélène Dupont]", status="draft")
        self.mail("2026-06-02", seq="03", to="[Hélène Dupont]", status="cancelled")
        self.run_script("--apply", "--today", "2026-07-01")
        self.assertEqual(self.fields(), ("2026-05-05", "email"))

    def test_scheduled_meeting_and_future_date_do_not_count(self):
        self.ws.write(PERSON, person())
        self.ws.write("sources/clients/acme/web/meetings/2026-05-01-meeting-a.md", meeting("2026-05-01", "[Hélène Dupont]"))
        self.ws.write("sources/clients/acme/web/meetings/2026-06-15-meeting-b.md",
                      note("title: Meeting b\ntype: meeting\ndate: 2026-06-15\nstatus: scheduled\nparticipants: [Hélène Dupont]\n", "Body\n"))
        self.ws.write("sources/clients/acme/web/meetings/2027-01-15-meeting-c.md", meeting("2027-01-15", "[Hélène Dupont]"))
        self.run_script("--apply", "--today", "2026-07-01")
        self.assertEqual(self.fields(), ("2026-05-01", "meeting"))

    def test_shared_name_is_not_matched(self):
        self.ws.write(PERSON, person())
        self.ws.write("atlas/people/helene-dupont-2.md", person())
        self.mail("2026-05-05", **{"from": "Hélène Dupont"})
        out = self.run_script("--apply")
        self.assertIn("is shared with another person note", out)
        self.assertEqual(self.fields(), (None, None))

    def test_cc_counts(self):
        self.ws.write(PERSON, person())
        self.mail("2026-05-05", cc="[Hélène Dupont]")
        self.run_script("--apply")
        self.assertEqual(self.fields(), ("2026-05-05", "email"))

    def test_partial_name_does_not_match(self):
        self.ws.write(PERSON, person())
        self.mail("2026-05-05", **{"from": "Hélène", "to": "[Dupont]"})
        out = self.run_script("--apply")
        self.assertIn("no data", out)
        self.assertEqual(self.fields(), (None, None))

    def test_newer_meeting_beats_older_email(self):
        self.ws.write(PERSON, person())
        self.mail("2026-03-02", **{"from": "Hélène Dupont"})
        self.ws.write("sources/clients/acme/web/meetings/2026-06-01-meeting-sync.md",
                      meeting("2026-06-01", "[Hélène Dupont, Jane Roe]"))
        self.run_script("--apply")
        self.assertEqual(self.fields(), ("2026-06-01", "meeting"))

    def test_never_moves_backwards(self):
        self.ws.write(PERSON, person("last_contact: 2026-09-01\nlast_contact_source: email\n"))
        self.mail("2026-03-02", **{"from": "Hélène Dupont"})
        out = self.run_script("--apply")
        self.assertIn("0 updated", out)
        self.assertEqual(self.fields(), ("2026-09-01", "email"))

    def test_manual_newer_is_preserved(self):
        self.ws.write(PERSON, person("last_contact: 2026-09-01\nlast_contact_source: manual\n"))
        self.mail("2026-09-01", **{"from": "Hélène Dupont"})
        self.run_script("--apply")
        self.assertEqual(self.fields(), ("2026-09-01", "manual"))

    def test_manual_older_is_replaced(self):
        self.ws.write(PERSON, person("last_contact: 2026-01-01\nlast_contact_source: manual\n"))
        self.mail("2026-02-02", **{"from": "Hélène Dupont"})
        self.run_script("--apply")
        self.assertEqual(self.fields(), ("2026-02-02", "email"))
        self.assertEqual(self.text().count("last_contact_source"), 1)

    def test_dry_run_writes_nothing(self):
        path = self.ws.write(PERSON, person())
        before = path.read_text(encoding="utf-8")
        self.mail("2026-02-02", **{"from": "Hélène Dupont"})
        out = self.run_script()
        self.assertIn("none -> 2026-02-02 (email)", out)
        self.assertIn("1 would update", out)
        self.assertEqual(path.read_text(encoding="utf-8"), before)

    def test_person_never_seen_is_reported_and_untouched(self):
        path = self.ws.write(PERSON, person())
        before = path.read_text(encoding="utf-8")
        out = self.run_script("--apply")
        self.assertIn(f"{PERSON}: no data", out)
        self.assertEqual(path.read_text(encoding="utf-8"), before)

    def test_due_lists_most_overdue_first(self):
        self.ws.write("atlas/people/a.md", person("cadence: 4\n", name="Ann Able"))
        self.ws.write("atlas/people/b.md", person("cadence: 2\n", name="Bob Baker"))
        self.ws.write("atlas/people/c.md", person("cadence: 52\n", name="Cy Cole"))
        self.ws.write("atlas/people/d.md", person(name="Dee Dunn"))
        self.mail("2026-10-01", **{"from": "Ann Able", "to": "[Bob Baker, Cy Cole, Dee Dunn]"})
        self.mail("2026-09-01", seq="02", **{"from": "Bob Baker"})
        out = self.run_script("--due", "--today", "2026-11-28")
        lines = [line for line in out.splitlines() if line.startswith("atlas/")]
        self.assertEqual([line.split(":")[0] for line in lines], ["atlas/people/b.md", "atlas/people/a.md"])
        self.assertIn("2 due on 2026-11-28", out)

    def test_due_writes_nothing(self):
        path = self.ws.write("atlas/people/a.md", person("cadence: 1\n", name="Ann Able"))
        before = path.read_text(encoding="utf-8")
        self.mail("2026-01-01", **{"from": "Ann Able"})
        self.run_script("--due", "--today", "2026-11-28")
        self.assertEqual(path.read_text(encoding="utf-8"), before)

    def test_inbox_notes_are_ignored(self):
        self.ws.write(PERSON, person())
        self.ws.write("inbox/2026-05-05-note-pasted-mail.md", email("2026-05-05", **{"from": "Hélène Dupont"}))
        self.ws.write("inbox/ghost.md", person(name="Gus Ghost"))
        out = self.run_script("--apply")
        self.assertIn("no data", out)
        self.assertNotIn("inbox/ghost.md", out)
        self.assertEqual(self.fields(), (None, None))

    def test_archived_inbox_notes_are_ignored(self):
        self.ws.write(PERSON, person())
        self.ws.write("archives/inbox/2026-05-05-note-pasted-mail.md", email("2026-05-05", **{"from": "Hélène Dupont"}))
        self.ws.write("archives/inbox/ghost.md", person(name="Gus Ghost"))
        out = self.run_script("--apply")
        self.assertIn("no data", out)
        self.assertNotIn("archives/inbox/ghost.md", out)
        self.assertEqual(self.fields(), (None, None))

    def test_out_of_range_cadence_is_reported_and_skipped(self):
        self.ws.write("atlas/people/a.md", person("cadence: 0\n", name="Ann Able"))
        self.ws.write("atlas/people/b.md", person("cadence: 521\n", name="Bob Baker"))
        self.ws.write("atlas/people/c.md", person("cadence: " + "9" * 5000 + "\n", name="Cy Cole"))
        self.ws.write("atlas/people/d.md", person("cadence: 520\n", name="Dee Dunn"))
        self.mail("2000-01-01", **{"from": "Ann Able", "to": "[Bob Baker, Cy Cole, Dee Dunn]"})
        out = self.run_script("--due", "--today", "2026-11-28")
        for rel in ("a", "b", "c"):
            self.assertIn(f"atlas/people/{rel}.md: invalid cadence", out)
        self.assertNotIn("atlas/people/d.md: invalid", out)
        self.assertIn("1 due on 2026-11-28", out)

    def test_due_lists_never_contacted_after_overdue(self):
        self.ws.write("atlas/people/a.md", person("cadence: 1\n", name="Ann Able"))
        self.ws.write("atlas/people/b.md", person("cadence: 4\n", name="Bob Baker"))
        self.ws.write("atlas/people/c.md", person(name="Cy Cole"))
        self.mail("2026-01-01", **{"from": "Ann Able"})
        out = self.run_script("--due", "--today", "2026-11-28")
        lines = [line for line in out.splitlines() if line.startswith("atlas/")]
        self.assertEqual(len(lines), 2)
        self.assertIn("atlas/people/a.md: ", lines[0])
        self.assertIn("overdue", lines[0])
        self.assertEqual(lines[1], "atlas/people/b.md: never contacted (every 4 weeks)")
        self.assertIn("1 due on 2026-11-28, 1 never contacted", out)

    def test_address_after_name_is_stripped(self):
        self.ws.write(PERSON, person())
        self.mail("2026-05-05", **{"from": "Hélène Dupont <helene@example.com>"})
        self.mail("2026-06-06", seq="02", to="[Hélène Dupont<h@example.com>]")
        self.run_script("--apply")
        self.assertEqual(self.fields(), ("2026-06-06", "email"))


if __name__ == "__main__":
    unittest.main()
