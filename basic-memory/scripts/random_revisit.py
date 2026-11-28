#!/usr/bin/env python3
"""Print a few random notes to reread, so old material resurfaces on purpose.

A second brain that is only searched, never browsed, forgets what it holds.
Drawing a handful of notes at random brings back things no query would think
to ask for. Each line gives the path, the title and how many wiki-links leave
the note, a quick hint of how connected it is.

Draws are limited to `knowledge/` and `atlas/`: a revisit writes links into the
drawn note, and the raw artifacts under `sources/` (emails, meetings) are records
that are never edited, where a proposed link could also join 2 clients. `inbox/`
and `archives/` fall outside for the same reason.

Left out inside those zones, since rereading them teaches nothing: every
`README.md` at any depth, journal notes (`note_type: journal`), generated indexes (`*-static.md`) and the
`AGENTS.md` context file of an entity. `.base` views are not notes and never
appear. Links inside a fenced code block are examples and are not counted.

Read-only.

Usage:
    python3 basic-memory/scripts/random_revisit.py
    python3 basic-memory/scripts/random_revisit.py -n 5 --seed 42
    python3 basic-memory/scripts/random_revisit.py --json
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import corpus  # noqa: E402
import frontmatter as F  # noqa: E402
from check_consistency import strip_fences  # noqa: E402
from check_helpers import link_targets, scalar  # noqa: E402


def excluded(rel: str, fm: F.Frontmatter | None) -> bool:
    name = rel.rsplit("/", 1)[-1]
    # Only distilled knowledge and the atlas: a revisit writes links, and raw
    # artifacts under sources/ (emails, meetings) are records, never edited,
    # where a proposed link could also join 2 clients.
    if not rel.startswith(("knowledge/", "atlas/")):
        return True
    return (name.endswith("-static.md") or name == "AGENTS.md" or name == "README.md"
            or scalar(fm, "note_type") == "journal")


def candidates(root: Path) -> list[dict]:
    """Every note that may be drawn, sorted by path, with its title and link count."""
    out = []
    for path, rel in corpus.iter_corpus_notes(root):
        try:
            doc, fm = F.read_file(path)
            body = doc.body if doc is not None else path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if excluded(rel, fm):
            continue
        title = scalar(fm, "title") or scalar(fm, "subject") or rel.rsplit("/", 1)[-1][:-3]
        links = sum(1 for _ in link_targets(strip_fences(body)))
        out.append({"path": rel, "title": title, "outbound_links": links})
    return out


def draw(root: Path, count: int, seed: int | None) -> list[dict]:
    pool = candidates(root)
    return random.Random(seed).sample(pool, min(count, len(pool)))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-n", type=int, default=10, help="how many notes to draw (default 10)")
    ap.add_argument("--seed", type=int, help="makes the draw deterministic")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args(argv)

    picked = draw(corpus.WORKSPACE, max(args.n, 0), args.seed)
    if args.json:
        print(json.dumps(picked, indent=2, ensure_ascii=False))
        return 0
    for item in picked:
        n = item["outbound_links"]
        print(f"{item['path']}  {item['title']}  ({n} outbound link{'s' if n != 1 else ''})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
