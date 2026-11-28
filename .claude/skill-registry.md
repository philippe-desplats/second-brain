# Skill Registry

Central router for the workspace skills (19 skills). Consult this table before invoking any skill, to match the right skill to the actual request.

Skills live in `.claude/skills/{name}/SKILL.md` and follow the Agent Skills standard. They are also exposed at `.agents/skills` (a link to the same folder) for the harnesses that read that location. Loading a skill by name is described in `AGENTS.md`, Invoking a skill.

## Quick routing

| If the owner wants to... | Skill |
|---|---|
| Initialize or reconfigure this workspace | `/sb-init` |
| Upgrade the workspace to a newer boilerplate release | `/sb-update` (`--plan` to preview) |
| File inbound content (email, transcript, notes) or process the inbox | `/capture` (`-i` for inbox) |
| Check the workspace health (orphans, conventions, frontmatter) | `/sb-doctor` |
| Run the weekly review (inbox, waiting-for, contacts, decisions, what was learned) | `/weekly-review` (`-q` short, `--year` annual) |
| Run the monthly curation (distill, archive, map, lint, random revisit) | `/review-knowledge -w 30` (`-revisit 10`) |
| Get the morning briefing in today's journal entry | `/today` |
| Maintain the knowledge base end to end (review, then distill, map, archive with approval) | `librarian` |
| Promote a recurring pattern into reusable knowledge | `/to-knowledge` |
| Create a Map of Content for a dense topic | `/to-map` |
| Archive a dead project | `/archive-project` |
| Summarize raw content (transcript, notes, article) | `/summarize` |
| Write a professional email (new or reply) | `/write-email` |
| Turn notes or a transcript into meeting minutes | `/to-minutes` |
| Draft a commercial proposal | `/write-proposal` |
| Start a new project or work session with proper structure | `/start-project` |
| Close a working session and record where it stopped | `/wrap-up` |
| Read a note, a folder, or the week's new knowledge in my format | `/to-reading` (`--setup` for the reading profile) |
| Say I read a note, give feedback or a correction | `/mark-read` |

## Maintenance cycle

`/review-knowledge` is the orchestrator: it scans and proposes; `/to-knowledge`, `/to-map`, and `/archive-project` execute, each with human validation. The `librarian` skill (`.claude/skills/librarian/SKILL.md`) can drive the whole cycle. Claude Code also offers it as a `librarian` subagent (`.claude/agents/librarian.md`), a thin wrapper that preloads the skill. Recommended rituals: `/weekly-review` once a week, which clears the inbox, lists what is pending and shows what the second brain learned, and `/review-knowledge -w 30` once a month for curation.

## Full registry

| Skill | Triggers | Input | Output | Dependencies |
|---|---|---|---|---|
| `sb-init` | first run, "initialize", "set up my second brain", `-q` quick, `-r` reconfigure | interview answers | charter, CONTEXT.md, profile block, pruned zones, optional Basic Memory wiring | none (Basic Memory optional) |
| `sb-update` | "update my second brain", "upgrade the workspace", a new release is out, `--to vX.Y.Z`, `--plan` | `boilerplate_version` and the upstream release tags | each release's upgrade prompt from the CHANGELOG run in order, with its gates, one commit per release | git, upstream remote; Python 3.10+ |
| `capture` | "capture this", "file this email", "process my inbox", `-i` `-e {entity}` `-t {type}` | pasted content, @file, or inbox queue | artifact filed at the conventional path, schema frontmatter, verbatim body | none |
| `sb-doctor` | "check the workspace", "health check", monthly hygiene | none (scans the workspace) | health report: orphans, double frontmatter, broken conventions, stale indexes, aged inbox | Python 3 |
| `review-knowledge` | monthly curation, `-w {days}`, `-only lint`, `-revisit N`, `-r` report-only | window of recent activity | report of distill/archive/moc candidates and lint findings, delegation on approval (or report file in `atlas/reviews/` with `-r`), links kept from a random revisit | Basic Memory optional |
| `to-knowledge` | 3rd repetition of a topic, "distill X" | topic or slug, `-t {ops\|tech\|business}` `-k {kind}` | note in `knowledge/` with provenance line and back-links | Basic Memory optional |
| `to-map` | dense topic (10+ notes), "create a map for X" | topic slug | MOC in `atlas/maps/` (Bases view + curated list) | Obsidian, Bases is a core plugin |
| `archive-project` | project done/cancelled 6+ months, `--dry-run`, `--post-mortem-only` | project slug | `git mv` to `archives/`, reference fixes, reindex | git, Basic Memory optional |
| `librarian` | "maintain my second brain", "what needs curating", re-orientation after time away | intent (full review or one action) | prioritized plan with evidence, then delegation to `review-knowledge`, `to-knowledge`, `to-map`, `archive-project` on approval, never writes without validation | Basic Memory optional |
| `summarize` | "summarize this", transcript or article pasted | raw content | structured summary saved via save-conventions | none |
| `write-email` | "write an email to X", "reply to this", `-e {entity}` `-s` | purpose or pasted thread | draft calibrated on prior emails and entity preferences, saved with email frontmatter (draft, then sent) | none |
| `to-minutes` | "make minutes from this", notes or `@transcript`, `-e {entity}` `-i` internal | raw notes, transcript, or recap | client-facing or internal minutes in `meetings/` with meeting frontmatter | none |
| `write-proposal` | "proposal for X", `{entity} - {need}` | entity + scope interview | structured proposal (understanding, approach, deliverables, timeline, investment) with writing frontmatter; never invents pricing | none |
| `start-project` | "new project for X", session bootstrap | intent description | project folder + README/context files from schemas | none |
| `wrap-up` | "checkpoint", "close the session", "save where we are", `-p {project}` `-c` `-a` | the session itself | session memory in `{project}/sessions/` with done, next, blockers and decisions | none |
| `weekly-review` | "weekly review", "what happened this week", `-q`, `--year YYYY` | scan of the configured zones, open sessions, person and decision notes, operations log | 3-phase review in `sources/internal/weekly-pulse/` (Get Clear, Get Current, Get Creative), at most 4 questions, annual review in `sources/internal/annual-review/` | none |
| `today` | "today", "morning briefing", `--no-write` | open sessions, person and decision notes, inbox, reading profile | a Briefing section in today's journal entry | none |
| `to-reading` | "show me this note my way", "what did my second brain learn", `--new [days]`, `--setup` | a note, a folder, a topic | the notes rendered in the reading profile, Markdown or an HTML page in `.claude/output/reading/`, never changes a note | none |
| `mark-read` | "I read this", "this note is wrong about X", "too long", `-r 1-7`, "I decided X and it turned out Y" (`--outcome`) | a note path or `last`, feedback | `owner_reviewed` and optional `rating` set, correction applied after approval, reading profile adjusted | none |

## Former names

Skills were renamed in 0.9.0 so their name says what they do. An older note, session memory or habit may use a former name: route it to the new one.

| Former name | Current name |
|---|---|
| `curate` | `review-knowledge` |
| `distill` | `to-knowledge` |
| `moc-new` | `to-map` |
| `archive` | `archive-project` |
| `ops-resume` | `summarize` |
| `ops-email` | `write-email` |
| `ops-meeting-minutes` | `to-minutes` |
| `ops-proposal` | `write-proposal` |
| `ops-init-project` | `start-project` |
| `close-session` | `wrap-up` |
| `ops-weekly-pulse` | `weekly-review` |

## Conventions every skill follows

- Deliverables are saved according to `.claude/skills/references/save-conventions.md` (never at an entity root, always `YYYY-MM-DD-{type}-slug.md`).
- Generated content uses the owner's working language (see the profile block in `AGENTS.md`); skill structure stays in English.
- Every run that writes leaves one line in the operations log (`AGENTS.md`, Logging writes).
- Frontmatter conforms to `basic-memory/schemas/`; the decision matrix is `.claude/rules/frontmatter.md`.
- Outward-facing content follows `.claude/rules/communication.md` (no emoji, no em dashes, never mention AI assistance).

## Extending

Add new skills under `.claude/skills/{name}/` with a `SKILL.md` entry point whose frontmatter uses only the Agent Skills fields (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`), then register them here and update the skill count above. Keep one row per skill and update the quick-routing table only for the frequent cases.
