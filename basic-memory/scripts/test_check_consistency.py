#!/usr/bin/env python3
"""Tests for `check_consistency.py`, run on a throwaway workspace.

Run from the workspace root:

    python3 -I -m unittest discover -s basic-memory/scripts -p 'test_*.py'
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from test_check_helpers import (FOLDED_TITLE_LINES, LONG_TITLE, TRUNCATED_TITLE,  # noqa: E402
                                WorkspaceCase, note)

import check_consistency  # noqa: E402

TOPIC = note("""
    title: Client Onboarding
    name: Client Onboarding
    type: topic
    schema_version: 1
    aliases:
    - onboarding
    """, "# Client Onboarding\n")


class Links(WorkspaceCase):
    def findings(self, only):
        out = self.ws.run("check_consistency.py", "--only", only, "--json")
        return out, json.loads(out.stdout)["findings"]

    def write_long(self):
        self.ws.write("sources/internal/redesign/2026-07-01-note-plan.md",
                      "---\n" + FOLDED_TITLE_LINES + "type: note\nschema_version: 1\n---\n\n# Plan\n")

    def test_link_to_a_folded_title_resolves(self):
        self.write_long()
        self.ws.write("sources/internal/redesign/2026-07-02-note-ref.md",
                      note("title: Ref\ntype: note\n", f"See [[{LONG_TITLE}]].\n"))
        out, findings = self.findings("links")
        self.assertEqual(findings, [], out.stdout)
        self.assertEqual(out.returncode, 0)

    def test_link_to_a_truncated_title_is_dead(self):
        self.write_long()
        self.ws.write("sources/internal/redesign/2026-07-02-note-ref.md",
                      note("title: Ref\ntype: note\n", f"See [[{TRUNCATED_TITLE}]].\n"))
        out, findings = self.findings("links")
        self.assertEqual(len(findings), 1, out.stdout)
        self.assertEqual(out.returncode, 1)

    def test_link_escaped_for_a_table_cell_resolves(self):
        self.write_long()
        self.ws.write("sources/internal/redesign/2026-07-02-note-ref.md",
                      note("title: Ref\ntype: note\n", f"| plan | [[{LONG_TITLE}\\|the plan]] |\n"))
        out, findings = self.findings("links")
        self.assertEqual(findings, [], out.stdout)

    def test_alias_in_block_list_resolves(self):
        self.ws.write("atlas/topics/client-onboarding.md", TOPIC)
        self.ws.write("sources/internal/ops/2026-07-02-note-ref.md",
                      note("title: Ref\ntype: note\n", "About [[onboarding|the onboarding]].\n"))
        _, findings = self.findings("links")
        self.assertEqual(findings, [])

    def test_identity_key_still_accepted(self):
        # Documented permissiveness: `client:` resolves in this check.
        self.ws.write("sources/clients/globex/CLAUDE.md",
                      note("title: Globex\nclient: Globex Corporation\ntype: client-context\n"))
        self.ws.write("sources/clients/globex/web/2026-07-02-note-ref.md",
                      note("title: Ref\ntype: note\n", "For [[Globex Corporation]].\n"))
        _, findings = self.findings("links")
        self.assertEqual(findings, [])


class Topics(WorkspaceCase):
    def findings(self):
        out = self.ws.run("check_consistency.py", "--only", "topics", "--json")
        return out, json.loads(out.stdout)["findings"]

    def setUp(self):
        super().setUp()
        self.ws.write("atlas/topics/client-onboarding.md", TOPIC)

    def test_bogus_slug_in_block_list_warns(self):
        self.ws.write("sources/internal/ops/README.md",
                      note("title: Ops\ntype: project-brief\ntopics:\n- client-onboarding\n- bogus-slug\n"))
        out, findings = self.findings()
        self.assertEqual([f["issue"].split("`")[3] for f in findings], ["bogus-slug"], out.stdout)
        self.assertEqual(findings[0]["severity"], "warning")
        self.assertEqual(out.returncode, 0)

    def test_bogus_slug_inline_warns_the_same(self):
        self.ws.write("sources/internal/ops/README.md",
                      note("title: Ops\ntype: project-brief\ntopics: [client-onboarding, bogus-slug]\n"))
        _, inline = self.findings()
        self.ws.write("sources/internal/ops/README.md",
                      note("title: Ops\ntype: project-brief\ntopics:\n  - client-onboarding\n  - bogus-slug\n"))
        _, block = self.findings()
        self.assertEqual(inline, block)
        self.assertEqual(len(inline), 1)

    def test_known_slugs_are_silent(self):
        self.ws.write("sources/internal/ops/README.md",
                      note("title: Ops\ntype: project-brief\ntopics:\n- client-onboarding\n"))
        _, findings = self.findings()
        self.assertEqual(findings, [])


class RelationReasons(WorkspaceCase):
    def findings(self):
        out = self.ws.run("check_consistency.py", "--only", "relations", "--json")
        return out, json.loads(out.stdout)["findings"]

    def knowledge(self, relations, rel="knowledge/ops/playbook-x.md"):
        self.ws.write(rel, note("title: X\ntype: note\nsubtype: playbook\n",
                                "Intro.\n\n## Relations\n\n" + relations))

    def test_line_without_reason_warns(self):
        self.knowledge("- distilled_from [[Globex Onboarding]]\n")
        out, findings = self.findings()
        self.assertEqual(len(findings), 1, out.stdout)
        self.assertEqual(findings[0]["severity"], "warning")
        self.assertEqual(findings[0]["check"], "relations")
        self.assertEqual(out.returncode, 0)

    def test_line_with_reason_is_silent(self):
        self.knowledge("- distilled_from [[Globex Onboarding]] (same kickoff failure)\n")
        _, findings = self.findings()
        self.assertEqual(findings, [])

    def test_empty_parentheses_do_not_count(self):
        self.knowledge("- about [[Topic]] ()\n")
        _, findings = self.findings()
        self.assertEqual(len(findings), 1)

    def test_several_links_share_one_reason(self):
        self.knowledge("- about [[A]], [[B]] (both cover kickoff)\n- about [[C]] , [[D]]\n")
        _, findings = self.findings()
        self.assertEqual(len(findings), 1)
        text = (self.ws.root / "knowledge/ops/playbook-x.md").read_text(encoding="utf-8").splitlines()
        self.assertIn("[[D]]", text[findings[0]["line"] - 1])

    def test_nested_parentheses_in_reason(self):
        self.knowledge("- about [[A]] (see the fix (v2) of 2026)\n- about [[B]] (unbalanced (oops)\n")
        _, findings = self.findings()
        self.assertEqual(len(findings), 1)
        text = (self.ws.root / "knowledge/ops/playbook-x.md").read_text(encoding="utf-8").splitlines()
        self.assertIn("[[B]]", text[findings[0]["line"] - 1])

    def test_verb_starting_with_a_non_ascii_letter_is_checked(self):
        self.knowledge("- étend [[X]]\n- étend [[Y]] (why)\n")
        _, findings = self.findings()
        self.assertEqual(len(findings), 1)

    def test_non_utf8_file_is_a_warning_not_a_crash(self):
        path = self.ws.root / "knowledge/ops/playbook-bad.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"---\ntitle: Bad\n---\n\n## Relations\n\n- about [[X]] \xff\xfe\n")
        out, findings = self.findings()
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["severity"], "warning")
        self.assertIn("UTF-8", findings[0]["issue"])

    def test_only_knowledge_is_scanned(self):
        self.ws.write("sources/internal/ops/2026-07-02-note-x.md",
                      note("title: Y\ntype: note\n", "## Relations\n\n- about [[Topic]]\n"))
        _, findings = self.findings()
        self.assertEqual(findings, [])

    def test_fenced_code_and_other_sections_are_ignored(self):
        self.ws.write("knowledge/ops/playbook-x.md", note(
            "title: X\ntype: note\n",
            "## Notes\n\n- about [[Topic]]\n\n## Relations\n\n```\n- about [[Topic]]\n```\n\n"
            "## Later\n\n- about [[Topic]]\n"))
        _, findings = self.findings()
        self.assertEqual(findings, [])

    def test_line_number_is_reported(self):
        self.knowledge("- about [[A]] (why)\n- about [[B]]\n")
        _, findings = self.findings()
        self.assertEqual([f["line"] for f in findings], [findings[0]["line"]])
        text = (self.ws.root / "knowledge/ops/playbook-x.md").read_text(encoding="utf-8").splitlines()
        self.assertIn("[[B]]", text[findings[0]["line"] - 1])


class Templates(WorkspaceCase):
    def findings(self):
        out = self.ws.run("check_consistency.py", "--only", "templates", "--json")
        return json.loads(out.stdout)["findings"]

    def skill(self, front):
        self.ws.write(".claude/skills/demo/SKILL.md",
                      "# Demo\n\n```markdown\n---\n" + front + "---\n\n# Body\n```\n")

    def test_placeholder_type_is_skipped(self):
        self.skill("title: {Name}\ntype: {note|meeting}\nschema_version: 1\n")
        self.assertEqual(self.findings(), [])

    def test_missing_schema_version_reported(self):
        self.skill("title: {Name}\ntype: note\ndate: 2026-07-02\n")
        issues = [f["issue"] for f in self.findings()]
        self.assertEqual(issues, ["`type: note` example omits `schema_version`"])

    def test_untyped_identity_example_reported(self):
        self.skill("title: {Name}\ndate: 2026-07-02\n")
        self.assertEqual(len(self.findings()), 1)

    def test_unknown_field_reported(self):
        self.skill("title: {Name}\ntype: note\nschema_version: 1\nbogus_field: x\n")
        issues = [f["issue"] for f in self.findings()]
        self.assertEqual(len(issues), 1)
        self.assertIn("bogus_field", issues[0])


class Docstring(unittest.TestCase):
    def test_counts_its_classes(self):
        doc = check_consistency.__doc__
        self.assertIn("Five defect classes", doc)
        self.assertIn("    5. ", doc)
        self.assertNotIn("    6. ", doc)


if __name__ == "__main__":
    unittest.main()
