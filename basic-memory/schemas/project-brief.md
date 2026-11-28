---
title: Project Brief
type: schema
entity: project-brief
version: 1
schema:
  goal?(array): string, "objective to reach"
  milestone?(array): string, "milestone reached or planned"
  decision?(array): string, "scope or architecture decision"
  rejection-reason?(array): string, "rejection reason if status is rejected"
  parent?: Entity, "parent entity"
  produces?(array): Deliverable, "deliverable produced"
  client?: ClientContext, "client involved if category=client"
  partner?: PartnerContext, "partner involved if category=partner"
  owner?: Person, "main owner"
  depends_on?: ProjectBrief, "project this project depends on"
settings:
  validation: strict
  frontmatter:
    aliases?(array): string, "the note's own title, written by add_title_aliases.py so Obsidian can resolve it"
    title: string, "project title"
    category?(enum):
    - internal
    - client
    - partner
    - personal
    client?: ClientContext, "client involved if category=client"
    partner?: PartnerContext, "partner involved if category=partner"
    created?: string, "creation date in YYYY-MM-DD format"
    last_updated?: string, "last meaningful update in YYYY-MM-DD format"
    topics?(array): string, "topic slugs this project belongs to, read by the MOC Bases views"
    status?(enum):
    - active
    - done
    - paused
    - rejected
    - cancelled
    - archived
    intensity?(enum):
    - focus
    - ongoing
    - simmering
    - sleeping
    owner?: Person, "main owner"
    depends_on?: ProjectBrief, "project this project depends on"
---

# Schema, Project Brief

A `README.md` or `AGENTS.md` file at the root of a project. Describes the objective, the context, the planned activities, the folder structure and the decisions. This schema covers both cases:

- **`README.md`**, human entry point, documentation-oriented
- **Project `AGENTS.md`** (e.g. `sources/internal/kubernetes-cluster/AGENTS.md`), agent instructions, loaded by most harnesses when a file in the folder is opened

When a project has both, the `AGENTS.md` takes priority for agent instructions, the `README.md` for human documentation.

## Location

`sources/{zone}/{entity}/{project}/README.md` or `AGENTS.md`

`{zone}` is a zone under `sources/` and `{entity}` a client or partner folder; entity-less zones such as `internal` and `personal` hold their projects directly under the zone.

## Recommended markdown sections

- `## Objective`, 1 to 3 lines
- `## Context`, 2 to 3 sentences
- `## Planned activities`, list or checklist
- `## Structure`, tree and conventions
- `## Decisions and notes`, chronological log

## Variants by project nature

- **Long-term strategic project** (internal-wiki), architecture, diagrams, deliverables
- **Community project** (community), metrics, onboarding, contacts
- **Lightweight operational project** (automation-workflows), minimal structure
- **Rejected project post mortem** (sunset-experiment), `status: rejected` + `[rejection-reason]` observation

## Status and intensity

`status` is the life cycle: `active`, `done`, `paused`, `rejected`, `cancelled`, `archived`. `intensity` says how much attention an active project gets this week, after Nick Milo's efforts:

- `focus`, in focus now. The value is not `on`, which YAML reads as a boolean
- `ongoing`, recurring work that never really ends
- `simmering`, at the back of the mind, a step now and then
- `sleeping`, parked, nothing expected

`/start-project` sets `focus`. When more projects are `focus` than `focus_limit` in `.sb-config.json` (5 by default), `/weekly-review` proposes moving one to `simmering`. `/review-knowledge` never proposes archiving a `focus` or `ongoing` project, and ranks a `sleeping` one higher.

## Expected observations

- `[goal]` objective to reach
- `[milestone]` milestone reached or planned
- `[decision]` scope or architecture decision
- `[rejection-reason]` rejection reason if `status: rejected`

## Typed relations in the frontmatter

- `client` or `partner`, parent entity
- `owner`, person who owns the project
- `depends_on`, other project this one depends on

## Additional relations in markdown

- `parent [[Entity]]`, parent entity as a text link
- `produces [[Deliverable]]`, deliverables produced

## Reference examples

- `sources/internal/internal-wiki/README.md` (long-term strategic)
- `sources/internal/community/README.md` (community)
- `sources/internal/automation-workflows/README.md` (lightweight operational)
- `sources/internal/sunset-experiment/README.md` (rejected post mortem)
- `sources/internal/kubernetes-cluster/AGENTS.md` (project with an instruction AGENTS.md)

## Minimal example

```yaml
---
title: Basic Memory, technology evaluation
type: project-brief
schema_version: 1
category: internal
created: 2026-04-15
status: active
owner: Jane Doe
---

# Basic Memory, technology evaluation

## Objective
Understand Basic Memory and evaluate its value for the workspace.

## Observations
- [goal] Deliver a research report and a POC plan
- [milestone] Phase 1 schema design, 2026-04-15

## Relations
- parent [[Acme]]
- produces [[Basic Memory exploration report]]
```
