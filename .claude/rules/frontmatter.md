# Frontmatter, Basic Memory manifesto

This file is the **single entry point** for everything related to the YAML frontmatter of the workspace's markdown files. It points to the 17 Picoschema schemas that are the **canonical source** of truth for each note type.

## Fundamental rule

**Every new markdown file must have YAML frontmatter conforming to one of the 17 schemas in `basic-memory/schemas/`.**

Inside a schema, the frontmatter contract lives in its `settings.frontmatter:` block, while the top-level `schema:` block describes the note body.

## The 17 canonical types

### Context schemas (2, strict validation)

| Type | Schema | Location | Key observations |
|---|---|---|---|
| client-context | [client-context.md](../../basic-memory/schemas/client-context.md) | `sources/clients/{X}/AGENTS.md` | `[preference]`, `[contact]`, `[contract]`, `[milestone]`, `[risk]`, `[stack]` |
| partner-context | [partner-context.md](../../basic-memory/schemas/partner-context.md) | `sources/partners/{X}/AGENTS.md` | `[active-track]`, `[business-referral]`, `[contact]`, `[preference]`, `[risk]` |

### Project schema (1, strict validation)

| Type | Schema | Location |
|---|---|---|
| project-brief | [project-brief.md](../../basic-memory/schemas/project-brief.md) | `{project}/README.md` or `AGENTS.md` |

### Cross-cutting schemas (3, strict validation)

| Type | Schema | Location |
|---|---|---|
| person | [person.md](../../basic-memory/schemas/person.md) | `atlas/people/{slug}.md` |
| topic | [topic.md](../../basic-memory/schemas/topic.md) | `atlas/topics/{slug}.md` |
| service | [service.md](../../basic-memory/schemas/service.md) | `atlas/services/{slug}.md` |

### Operational schemas (11, warn validation)

| Type | Schema | Location | Key observations |
|---|---|---|---|
| meeting | [meeting.md](../../basic-memory/schemas/meeting.md) | `{entity}/{project}/meetings/` | `[decision]`, `[action]`, `[risk]`, `[milestone]`, `[question]` |
| transcript | [transcript.md](../../basic-memory/schemas/transcript.md) | `{entity}/{project}/transcripts/` | Raw meeting or recording transcript |
| email | [email.md](../../basic-memory/schemas/email.md) | `{entity}/{project}/emails/` | `[decision]`, `[action]`, `[commitment]`, `[question]` |
| clipping | [clipping.md](../../basic-memory/schemas/clipping.md) | `{entity}/{project}/clippings/` | `[quote]`, `[takeaway]`, `[question]`, `rating` |
| research | [research.md](../../basic-memory/schemas/research.md) | Project root | `[finding]`, `[source]`, `[question]`, `[hypothesis]`, `[recommendation]` |
| brainstorm | [brainstorm.md](../../basic-memory/schemas/brainstorm.md) | Project root | `[idea]`, `[question]`, `[pro]`, `[con]`, `[decision]` |
| strategy | [strategy.md](../../basic-memory/schemas/strategy.md) | Project root | `[goal]`, `[milestone]`, `[decision]`, `[risk]`, `[kpi]`, `[problem]` |
| writing | [writing.md](../../basic-memory/schemas/writing.md) | Project root | `[claim]`, `[proof]`, `[cta]` |
| note | [note.md](../../basic-memory/schemas/note.md) | Project root or `notes/` | free categories, among them `[lesson]`, `[outcome]`, `[prompt]`, `[feedback]` |
| session | [session.md](../../basic-memory/schemas/session.md) | `{entity}/{project}/sessions/` | `[done]`, `[next]`, `[blocker]`, `[decision]`, `[open-question]`, `[waiting]`, `[someday]` |
| deliverable | [deliverable.md](../../basic-memory/schemas/deliverable.md) | `{entity}/{project}/deliverables/` | `[commitment]`, `[clause]`, `[item]`, `[risk]`, `reusable` |

## Decision matrix, which type to choose?

| Guiding question | If yes, choose |
|---|---|
| Is it a client's `AGENTS.md`? | `client-context` |
| Is it a partner's `AGENTS.md`? | `partner-context` |
| Is it a project's `README.md` or `AGENTS.md`? | `project-brief` |
| Is it a real person (contact, decision-maker)? | `person` |
| Is it a recurring subject (technology, concept, domain)? | `topic` |
| Is it a service or offer you provide? | `service` |
| Is it a structured meeting report? | `meeting` |
| Is it a raw transcript (recording, call)? | `transcript` |
| Is it an email sent or received? | `email` |
| Is it a web page or article captured from outside? | `clipping` |
| Is it sourced research (audit, benchmark, monitoring)? | `research` |
| Is it an ideation session? | `brainstorm` |
| Is it an action plan, roadmap, or strategy? | `strategy` |
| Is it content being drafted? | `writing` |
| Is it the memory of a working session, what got done and what is next? | `session` |
| Is it a finalized deliverable (signed contract, sent quote, invoice)? | `deliverable` |
| None of the above types fit? | `note` (catch-all) |

## Wikilink convention

### Resolution

Basic Memory resolves a wiki-link on the `title:` field only. It never looks at `client:`, `partner:` or `name:`. A note whose `title:` differs from the name used in links is unreachable through the graph: the link still renders, the note is still searchable, but the edge points to nothing and a context traversal stops there.

The rule that follows, for every entity note:

- `sources/clients/{X}/AGENTS.md`, set `title:` equal to `client:`
- `sources/partners/{X}/AGENTS.md`, set `title:` equal to `partner:`
- `atlas/{people,topics,services}/*.md`, set `title:` equal to `name:`
- descriptive wording (a suffix, a tagline) belongs in the H1 or in an observation, never in `title:`

Resolution is exact, case-sensitive and accent-sensitive. A link written with a surname in capitals does not reach a note titled in normal case.

Audit the corpus with `python3 basic-memory/scripts/align_entity_titles.py` (dry-run by default) and measure the damage with `python3 basic-memory/scripts/check_unresolved_relations.py`, which reads the indexed database, so reindex first.

### Obsidian resolution, `aliases:`

Obsidian resolves a wiki-link on the file basename only, case-insensitive. It reads neither `title:` nor `aliases:` for resolution, which is an intentional design decision rather than a gap. Every context file being `AGENTS.md` and every project brief being `README.md`, a link written for Basic Memory reaches nothing in Obsidian and the graph shows ghost nodes.

Two things close that gap, and both are needed.

- Every note that a wiki-link cites carries its own `title:` verbatim in `aliases:`, right after `title:`. The field is written by a pass, never by hand. `basic-memory/scripts/add_title_aliases.py` adds it, and the `.claude/hooks/title_aliases.py` hook reruns it after every write, so a newly cited note gets its alias in the same session. Basic Memory ignores the field, `title:` stays its only resolution key.
- Alias resolution itself comes from a community plugin. Install Alias Linker (`johannrichard/alias-linker`), which resolves a bare wiki-link written on an alias when the native lookup fails. Without it the aliases sit in the frontmatter and resolve nothing.

Two traps. The Backlinks pane is not proof that an alias resolves, it lists linked and unlinked mentions together and unlinked mentions do read `aliases:`. And a title shared by 2 notes gets no alias, the pass lists it as ambiguous and the fix is to retitle one of them, never to alias both.

Hand-written aliases stay. A topic that declares real synonyms keeps them, the pass prepends the title without dropping anything.

Audit with `python3 basic-memory/scripts/add_title_aliases.py`, a dry-run whose report of 0 to modify means no alias is missing.

Note on `check_consistency.py`: it accepts `client:`, `partner:`, `name:` and `subject:` as resolution keys on top of `title:` and `aliases:`. That is deliberately permissive, so it under-reports. A link reachable only through `client:` resolves in neither tool and that check will not flag it. Use `check_unresolved_relations.py` for the real count.

### Collision case

If two entities share the same name (for example a person who is also a partner), disambiguate in parentheses:
- `[[Jane Doe]]` (by default, points to the commercial entity, the partner)
- `[[Jane Doe (person)]]` (points to the person file)
- `[[First Last (Company)]]` for namesake people

### Creating cross wiki-links

Whenever a file mentions a modeled entity (client, partner, person, topic, service), use the `[[...]]` wikilink rather than plain text. This feeds the Obsidian graph and enables Basic Memory navigation.

## `subtype` and `note_type`, two axes on the same type

`note` is the catch-all, so it carries two classification fields that answer different questions. Both are optional and they do not compete.

- **`subtype`** names the *genre* of a structural note: `moc`, `index`, `pattern`, `playbook`, `guide`, `runbook`, `decision`. It is what `atlas/` and `knowledge/` sort on, and what the Bases views filter on.
- **`note_type`** names the *shape* of an ordinary note: `summary`, `context`, `cheatsheet`, `reading`, `journal`, `history`, `checkpoint`, `reminder`, `todo`, `til`, `retrospective`, `other`.

A note in `knowledge/` uses `subtype`. A daily journal entry uses `note_type`. Most notes use neither. Never set `subtype: note`, which says nothing; if no genre fits, leave the field out.

## One property name, one meaning, vault-wide

Obsidian assigns **a single type per property name across the entire vault**, not per note and not per schema. Two schemas using the same name for different things do not produce two local behaviours, they produce one global collision, and the Properties panel merges their suggested values into a single list.

This constrains every schema change:

- **Never reuse an existing name for a different meaning.** `author` already means "author of the captured source" in `clipping`; a field meaning "who wrote this note" must not be called `author`.
- **Check the name against every schema before adding it**, not only against the one you are editing.
- `rating` (note, clipping) and `reusable` (note, deliverable) are shared names with the same meaning on both types, so they stay as declared.
- Known deliberate overlaps, documented rather than fixed: `client` and `partner` are a required identity in the context schemas and an optional relation in eleven others; `about` targets a `Topic` in some schemas and a `ProjectBrief` in others; `implements` targets `Research` in `strategy` and `Strategy` in `deliverable`.

### Why `status` keeps fifteen different vocabularies

`status` is declared on fifteen schemas and almost every one gives it a different enum: `paid` on a deliverable, `unread` on a clipping, `scheduled` on a meeting, `prospect` on a client context. Obsidian merges them into one suggested-value list, so the dropdown on any note offers values that make no sense for it.

**This is deliberate and it stays.** Each vocabulary is the lifecycle of its own type, and every one of them is right: a deliverable really does go from draft to paid, a clipping really is unread or read. Renaming per domain, `deliverable_status` and `clipping_status`, would trade a correct field name for a cluttered one, break every vault already cloned from this template, and buy nothing but a tidier dropdown.

What follows for a contributor: do not "harmonize" these enums, and do not read a noisy `status` dropdown as a defect. If you add a schema, give `status` the vocabulary its type actually needs rather than borrowing one that nearly fits.

## Provenance of the writing hand

`written_by` records who actually wrote a note, with two values, `owner` and `agent`. It is optional everywhere and **absent means `owner`**, so no existing note becomes invalid.

It is declared on exactly two types, `session` and `note`. `note` is the catch-all, so it also covers everything under `knowledge/`.

It is deliberately **not** on `clipping`, `email`, `transcript` or `meeting`. On those, the type itself already tells you the text is not the owner's own writing, and a field that restates the type is the metadata over-engineering this workspace avoids. The field earns its place only where machine-written prose could be mistaken for the owner's thinking.

The point is not bookkeeping, it is the question you can ask six months later: *what in my distilled knowledge did I not write myself?* A second brain whose owner can no longer tell their own thinking from generated text has lost the thing that made it worth keeping.

Five rules follow from it:

1. **Mark it:** A note drafted or rewritten by an agent carries `written_by: agent`. Approving a draft does not change that value, since approval is a review, not authorship.
2. **Quarantine it:** `inbox/` is where generated material lands. A note carrying `written_by: agent` is never moved straight into `knowledge/`, it goes through `/to-knowledge`, which may publish with or without the owner's approval (see `.claude/rules/knowledge.md`).
3. **Owner sections in an agent note:** a note an agent compiled may hold sections that are the owner's verbatim words: the answers of a post-mortem (`What worked`, `What did not`, `Lesson`) and of an annual review. The note keeps `written_by: agent`, those sections are the owner's by construction, and no agent ever edits them.
4. **Track the read:** `owner_reviewed: YYYY-MM-DD`, set by `/mark-read`, records that the owner read the note. It is not authorship: the note keeps `written_by: agent`. An agent-written note without `owner_reviewed` is unread, and the weekly review surfaces it.
5. **Split the labour:** The agent files, tags, repairs links, distills and formats. The owner reads, corrects through `/mark-read`, and keeps every judgement call.

## Mandatory symmetric pairs

A relation declared on one side must be mirrored on the other side. Golden rule.

| Client side | Partner side | Meaning |
|---|---|---|
| `managed_by` | `manages` | Operational management |
| `owned_by` | `owns` | Commercial ownership |
| `referred_by` | `brings_lead` | Lead sourcing |
| `co_delivered_with` | `co_delivered_with` | Mixed delivery (auto-symmetric) |

Check via `python3 basic-memory/scripts/check_symmetric_relations.py --check`.

## Maintenance scripts

In `basic-memory/scripts/` (28 files, 24 scripts and the 4 modules they share):

- `frontmatter.py`, not a pass: the one frontmatter reader and writer, imported by every script that reads or rewrites a frontmatter, so the grammar Basic Memory writes (column-0 lists, values folded at 80 columns) is implemented once
- `corpus.py`, not a pass: the shared definition of what counts as a note, and `iter_corpus_notes`, the one walk every pass uses
- `note_types.py`, not a pass: which note type a path implies, the one table both retyping passes read
- `check_helpers.py`, not a pass: the schema loader and the wiki-link resolution table shared by the read-only checks
- `check_double_frontmatter.py`, detects files with double frontmatter (Basic Memory bug to work around)
- `fix_double_frontmatter.py`, merges the blocks of a double frontmatter, dry-run by default, `--apply` to write
- `check_frontmatter_damage.py`, read-only, finds the damage the passes up to 0.6.0 could leave, one line per hit with its repair, `--include-excluded` to also scan the folders `corpus.py` excludes
- `retype_files.py`, reclassifies the `type:` based on the path and naming prefix
- `retype_fallback_notes.py`, retypes `note` fallback to a more specific type based on path
- `regen_titles.py`, regenerates the `title:` from the H1 when unusable
- `add_about_relations.py`, injects `about [[Project]]` into emails and meetings, the `title:` of their project folder's brief, corpus notes only, and lists the notes whose project has no brief
- `add_observations_from_frontmatter.py`, generates the markdown observations from frontmatter fields
- `auto_link_entities.py`, converts plain-text mentions of modeled entities into `[[wikilinks]]` in note bodies, never in a heading, and always as the bare `[[Target]]` inside a table row, so the link resolves in Basic Memory too
- `check_symmetric_relations.py`, audits symmetric pairs
- `check_orphans.py`, flags notes with no inbound or outbound relations
- `generate_indexes.py`, regenerates the `*-static.md` indexes in `atlas/maps/`
- `align_entity_titles.py`, sets the `title:` of entity notes to their identity field, dry-run by default
- `add_title_aliases.py`, copies a cited note's `title:` into its `aliases:`, also run by the `.claude/hooks/title_aliases.py` hook. Its read-only `--check` flag exits with code 1 when an alias is missing, and is what `.githooks/pre-commit` runs
- `log_event.py`, appends one line to the operations log `log/YYYY-MM.md`, called by every skill that writes (see `AGENTS.md`, Logging writes)
- `backfill_log.py`, rebuilds the operations log from the git history, one line per commit, dry-run by default, `--apply` to write, `--since` to start at a date
- `check_harness_compat.py`, read-only, verifies the workspace works in every agent harness: the skills against the Agent Skills spec, the `.agents/skills` and `.kiro/skills` links, no `CLAUDE.md` anywhere in the tree, `AGENTS.md` under 32 KiB, no tool name that exists in a single harness, and the hook configs being valid
- `check_unresolved_relations.py`, reports the wiki-links that resolve to nothing in the Basic Memory index
- `check_consistency.py`, validates skill frontmatter templates against the schemas, flags properties a Bases view reads but no schema declares, reports dead wiki-links, and warns on a relation of `knowledge/` without its reason
- `audit_field_usage.py`, measures the real fill rate of every declared schema field and surfaces fields used in notes but declared nowhere
- `propose_pruning.py`, proposes notes untouched and unlinked for a period, for human validation, never deletes
- `curation_reminder.py`, drops a reminder note in `inbox/` and fires a best effort OS notification, scheduled via launchd, cron, or Task Scheduler, idempotent at one reminder per day, and never runs the assistant itself. `--problems` is the monthly variant listing the favorite problems and the material gathered for each
- `update_last_contact.py`, computes `last_contact` on person notes from the emails and meetings filed, never moves a date backwards and never overrides a newer manual date, dry-run by default, `--apply` to write, `--due` to list the people overdue on their `cadence`
- `random_revisit.py`, draws N random notes of the corpus for a revisit, `--seed` for a reproducible draw

The scripts are tested, standard library only, against inputs shaped the way Basic Memory writes them. Run the suite from the workspace root:

```sh
python3 -I -m unittest discover -s basic-memory/scripts -p 'test_*.py'
```

Double frontmatter was a legacy Basic Memory sync bug. Before 1.0, the `disable_permalinks: true` setting applied by `/sb-init` prevented it. That setting is retired in 1.0, which writes a `permalink:` into every note's frontmatter on its first index, and no double frontmatter came out of that pass on the demo content. No routine run is needed: `/sb-doctor` includes the detection check, and `fix_double_frontmatter.py --apply` repairs the rare occurrence after its dry-run has been read.

## Observations and tags, convention

Observations in the markdown body follow the syntax:

```
- [category] free text #optional-tag
```

For the most common categories, see the type table above. The categories expected for a given type are declared in that type's `schema:` block in `basic-memory/schemas/`, which is the block validated against the note body. You can invent an ad hoc category when a case fits none of them, but keep it concise and reusable.

## References

- `basic-memory/schemas/README.md`, design manifest: the 17 schemas, relation vocabulary, symmetric pairs, design decisions
- `.claude/rules/emails.md`, `.claude/rules/entities.md`, specific process rules
- `.claude/rules/communication.md`, tone and writing rules
- Basic Memory documentation, https://docs.basicmemory.com
