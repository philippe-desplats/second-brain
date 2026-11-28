#!/usr/bin/env python3
"""Keep `last_contact` on each person note in step with the emails and meetings that name them.

A person note is only useful for a relationship if it says when you last dealt
with them, and nobody types that date by hand after every email. The evidence
already sits in the corpus: an email note carries `from`, `to` and `cc` as full
names, a meeting note carries `participants`. This pass reads that evidence and
writes the latest date back on the person.

Matching is on the whole full name and nothing shorter. A person is known by
their `name`, their `title` and every entry of `aliases`, compared with case
and accents folded, so "Hélène Dupont" in a mail header reaches the person
titled "Helene DUPONT". A partial match ("Hélène", "Dupont") is never made,
since 2 colleagues share a first name far more often than a full name.

The fields written:

    last_contact: YYYY-MM-DD            a bare date, never quoted
    last_contact_source: email|meeting  where the date came from

Two guards protect the owner's own judgement. A date never moves backwards,
whatever the corpus says. And `last_contact_source: manual` marks a date the
owner typed: it is kept whenever it is newer than or equal to what the corpus
proves, and replaced only by a strictly newer date from an email or a meeting.

Notes under `inbox/` and `archives/inbox/` are ignored, on both sides: an unclassified note is neither
evidence of a contact nor a person to update. A name in a header may carry an
address (`Jane Doe <jane@example.com>`), which is dropped before matching.

A person with a `cadence` (an integer from 1 to 520, in weeks) can be reviewed
with `--due`: it lists whoever is overdue, most overdue first, then whoever has
a cadence and has never been contacted. An out of range cadence is reported as
invalid and skipped. `--due` reads the dates as
they would stand after the update, so it is right even before `--apply`, and
it writes nothing.

Dry-run by default. `--apply` writes.

Usage:
    python3 basic-memory/scripts/update_last_contact.py
    python3 basic-memory/scripts/update_last_contact.py --apply
    python3 basic-memory/scripts/update_last_contact.py --due
    python3 basic-memory/scripts/update_last_contact.py --due --today 2026-12-01
"""

from __future__ import annotations

import argparse
import datetime
import os
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import corpus  # noqa: E402
import frontmatter as F  # noqa: E402
from check_helpers import as_list, scalar  # noqa: E402

DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
# `[[Jane Doe]]` and `[[Jane Doe|Jane]]` in a header read as the person.
LINK_RE = re.compile(r"^\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]$")
QUOTED_DATE_LINE_RE = re.compile(r'^(last_contact:\s*)"(\d{4}-\d{2}-\d{2})"\s*$')

CADENCE_MAX = 520
# `Jane Doe <jane@example.com>`: the address closing a header name.
ADDRESS_RE = re.compile(r"\s*<[^<>]*>\s*$")

# Preference when an email and a meeting share the latest date.
SOURCE_RANK = {"email": 2, "meeting": 1}


def fold(name: str) -> str:
    """A name reduced to its comparison form: no accents, lower case, single spaces."""
    name = name.strip()
    link = LINK_RE.match(name)
    if link:
        name = link.group(1)
    else:
        name = ADDRESS_RE.sub("", name)
    decomposed = unicodedata.normalize("NFKD", name)
    bare = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(bare.casefold().split())


def valid_date(text: str) -> bool:
    if not DATE_RE.fullmatch(text):
        return False
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return False
    return True


def person_names(fm: F.Frontmatter) -> set[str]:
    """Every folded name a person note answers to."""
    names = {fold(scalar(fm, "name")), fold(scalar(fm, "title"))}
    names.update(fold(a) for a in as_list(fm, "aliases"))
    names.discard("")
    return names


def newer(a: tuple[str, str], b: tuple[str, str] | None) -> bool:
    """Is evidence `a` ahead of `b`: later date first, then the source preference."""
    return b is None or (a[0], SOURCE_RANK[a[1]]) > (b[0], SOURCE_RANK[b[1]])


# An exchange that did not happen is not a contact: a draft or a cancelled
# email, a meeting still scheduled or cancelled.
SKIPPED_STATUS = {"email": {"draft", "cancelled"}, "meeting": {"scheduled", "cancelled"}}


def in_inbox(rel: str) -> bool:
    return rel.startswith(("inbox/", "archives/inbox/"))


def collect_contacts(root: Path, today: datetime.date | None = None) -> dict[str, tuple[str, str]]:
    """Map each folded full name to its latest (date, source) in emails and meetings.

    Notes whose status says the exchange did not happen are left out, and so is
    any date after `today`: a date never moves backwards, so a future one would
    stay frozen and hide the person from `--due` until it passes.
    """
    today_iso = (today or datetime.date.today()).isoformat()
    seen: dict[str, tuple[str, str]] = {}
    for path, rel in corpus.iter_corpus_notes(root):
        if in_inbox(rel):
            continue
        _, fm = F.read_file(path)
        if fm is None:
            continue
        ntype = scalar(fm, "type")
        if ntype == "email":
            people = as_list(fm, "from") + as_list(fm, "to") + as_list(fm, "cc")
        elif ntype == "meeting":
            people = as_list(fm, "participants")
        else:
            continue
        if scalar(fm, "status") in SKIPPED_STATUS[ntype]:
            continue
        date = scalar(fm, "date")
        if not valid_date(date) or date > today_iso:
            continue
        for person in people:
            key = fold(person)
            if key and newer((date, ntype), seen.get(key)):
                seen[key] = (date, ntype)
    return seen


def latest_for(names: set[str], contacts: dict[str, tuple[str, str]]) -> tuple[str, str] | None:
    best = None
    for name in names:
        hit = contacts.get(name)
        if hit and newer(hit, best):
            best = hit
    return best


def decide(fm: F.Frontmatter, found: tuple[str, str] | None) -> tuple[str, str] | None:
    """The (date, source) to write for one person, or None to leave them alone.

    A date never moves backwards. That covers a manual date at least as new as
    the evidence too, since it is simply a date the evidence does not beat.
    """
    if found is None:
        return None
    current = scalar(fm, "last_contact")
    if valid_date(current) and current >= found[0]:
        return None
    return found


def effective_last_contact(fm: F.Frontmatter, found: tuple[str, str] | None) -> str:
    """The date the person would hold after the update, "" when there is none."""
    decision = decide(fm, found)
    if decision:
        return decision[0]
    current = scalar(fm, "last_contact")
    return current if valid_date(current) else ""


def with_bare_date(fm: F.Frontmatter, key: str, date: str) -> F.Frontmatter:
    """Set `key` to a date written bare, which the shared writer would quote.

    `set_field` quotes anything YAML would read as a date, so the field is set
    first and its line is then rewritten bare, the same unquoted form every
    dated note in the workspace uses. Re-parsing keeps the field ranges true.
    """
    F.set_field(fm, key, date)
    field = fm.field(key)
    match = QUOTED_DATE_LINE_RE.match(fm.lines[field.start])
    if match:
        lines = list(fm.lines)
        lines[field.start] = match.group(1) + match.group(2)
        fresh = F.parse("".join(line + "\n" for line in lines))
        fm.lines, fm.fields = fresh.lines, fresh.fields
    return fm


def persons(root: Path):
    """Yield (path, rel, doc, fm) for every person note in the corpus."""
    for path, rel in corpus.iter_corpus_notes(root):
        if in_inbox(rel):
            continue
        doc, fm = F.read_file(path)
        if fm is not None and scalar(fm, "type") == "person":
            yield path, rel, doc, fm


def cadence_weeks(fm: F.Frontmatter) -> int | None:
    """The cadence in weeks, None when absent or outside 1 to CADENCE_MAX."""
    raw = scalar(fm, "cadence")
    if not re.fullmatch(r"\d{1,4}", raw):
        return None
    return int(raw) if 1 <= int(raw) <= CADENCE_MAX else None


def ambiguous_names(root: Path) -> set[str]:
    """Folded names that 2 person notes or more answer to.

    Two notes titled the same (the collision case of the frontmatter rules) must
    not both receive a date that belongs to one of them, so these names are
    left out of the matching and reported instead.
    """
    owners: dict[str, int] = {}
    for _path, _rel, _doc, fm in persons(root):
        for name in person_names(fm):
            owners[name] = owners.get(name, 0) + 1
    return {name for name, count in owners.items() if count > 1}


def run_update(root: Path, apply: bool, today: datetime.date | None = None) -> int:
    contacts = collect_contacts(root, today)
    shared = ambiguous_names(root)
    changes, unchanged, no_data = [], 0, []
    for path, rel, doc, fm in persons(root):
        names = person_names(fm)
        for name in sorted(names & shared):
            print(f"{rel}: name {name!r} is shared with another person note, not matched")
        found = latest_for(names - shared, contacts)
        if found is None:
            no_data.append(rel)
            continue
        decision = decide(fm, found)
        if decision is None:
            unchanged += 1
            continue
        date, source = decision
        changes.append((rel, scalar(fm, "last_contact") or "none", date, source))
        if apply:
            with_bare_date(fm, "last_contact", date)
            F.set_field(fm, "last_contact_source", source, after="last_contact")
            F.write_file(path, doc, fm, root=root)
    for rel, old, new, source in changes:
        print(f"{rel}: {old} -> {new} ({source})")
    for rel in no_data:
        print(f"{rel}: no data")
    verb = "updated" if apply else "would update"
    print(f"{len(changes)} {verb}, {unchanged} unchanged, {len(no_data)} with no data."
          + ("" if apply else " Dry-run, use --apply to write."))
    return 0


def run_due(root: Path, today: datetime.date) -> int:
    contacts = collect_contacts(root, today)
    shared = ambiguous_names(root)
    rows, never = [], []
    for _path, rel, _doc, fm in persons(root):
        weeks = cadence_weeks(fm)
        raw = scalar(fm, "cadence")
        if weeks is None:
            if raw:
                print(f"{rel}: invalid cadence {raw!r}, expected 1 to {CADENCE_MAX} weeks, skipped")
            continue
        last = effective_last_contact(fm, latest_for(person_names(fm) - shared, contacts))
        if not last:
            never.append((rel, weeks))
            continue
        due = datetime.date.fromisoformat(last) + datetime.timedelta(weeks=weeks)
        if due < today:
            rows.append(((today - due).days, rel, last, weeks))
    rows.sort(key=lambda r: (-r[0], r[1]))
    for days, rel, last, weeks in rows:
        print(f"{rel}: {days} days overdue (last contact {last}, every {weeks} weeks)")
    for rel, weeks in sorted(never):
        print(f"{rel}: never contacted (every {weeks} weeks)")
    print(f"{len(rows)} due on {today.isoformat()}, {len(never)} never contacted.")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true", help="write the changes, dry-run otherwise")
    ap.add_argument("--due", action="store_true",
                    help="list the persons whose cadence is overdue, most overdue first")
    ap.add_argument("--today", help="YYYY-MM-DD, overrides today's date")
    args = ap.parse_args(argv)
    if args.today and not valid_date(args.today):
        ap.error("--today expects YYYY-MM-DD")
    today = datetime.date.fromisoformat(args.today) if args.today else datetime.date.today()
    if args.due:
        return run_due(corpus.WORKSPACE, today)
    return run_update(corpus.WORKSPACE, args.apply, today)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
