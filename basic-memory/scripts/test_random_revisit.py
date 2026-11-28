#!/usr/bin/env python3
"""Tests for `random_revisit.py`, run on a throwaway workspace.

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

from test_check_helpers import WorkspaceCase, note  # noqa: E402

KEPT = [f"knowledge/ops/2026-07-{d:02d}-note-n{d}.md" for d in range(1, 9)]


class RandomRevisit(WorkspaceCase):
    def setUp(self):
        super().setUp()
        for i, rel in enumerate(KEPT):
            links = "[[A]] [[B|b]] " * (i % 3) + "\n```\n[[Example]]\n```\n"
            self.ws.write(rel, note(f"title: Note {i}\ntype: note\n", links))

    def draw(self, *args):
        out = self.ws.run("random_revisit.py", "--json", *args)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def paths(self, *args):
        return [item["path"] for item in self.draw(*args)]

    def test_same_seed_same_draw(self):
        self.assertEqual(self.paths("-n", "4", "--seed", "7"), self.paths("-n", "4", "--seed", "7"))
        self.assertEqual(len(self.paths("-n", "4", "--seed", "7")), 4)

    def test_default_count_is_ten_capped_by_corpus(self):
        self.assertEqual(len(self.paths()), len(KEPT))

    def test_n_larger_than_corpus_returns_all(self):
        self.assertEqual(sorted(self.paths("-n", "100")), sorted(KEPT))

    def test_exclusions_are_honoured(self):
        self.ws.write("sources/personal/journal/2026-07-01-note-journal.md",
                      note("title: Day\ntype: note\nnote_type: journal\n"))
        self.ws.write("atlas/maps/clients-active-static.md", note("title: Idx\ntype: note\nsubtype: index\n"))
        self.ws.write("atlas/maps/clients-active.base", "views: []\n")
        self.ws.write("sources/clients/acme/AGENTS.md", note("title: Acme\nclient: Acme\ntype: client-context\n"))
        self.ws.write("atlas/README.md", "# Atlas\n")
        self.ws.write("knowledge/ops/deep/README.md", "# Deep\n")
        self.ws.write("atlas/topics/sub/README.md", "# Sub\n")
        self.ws.write("sources/internal/ops/2026-07-01-note-raw.md", note("title: Raw source\ntype: note\n"))
        self.assertEqual(sorted(self.paths("-n", "100")), sorted(KEPT))

    def test_note_without_title_falls_back_to_subject(self):
        self.ws.write("atlas/topics/hello.md", note("type: topic\nsubject: Hello there\n"))
        titles = {item["title"] for item in self.draw("-n", "100")}
        self.assertIn("Hello there", titles)

    def test_link_count_ignores_fenced_code(self):
        by_path = {item["path"]: item for item in self.draw("-n", "100")}
        self.assertEqual(by_path[KEPT[0]]["outbound_links"], 0)
        self.assertEqual(by_path[KEPT[2]]["outbound_links"], 4)
        self.assertEqual(by_path[KEPT[1]]["title"], "Note 1")

    def test_text_output_has_path_title_and_links(self):
        out = self.ws.run("random_revisit.py", "-n", "100", "--seed", "1")
        self.assertIn(f"{KEPT[1]}  Note 1  (2 outbound links)", out.stdout)


if __name__ == "__main__":
    unittest.main()
