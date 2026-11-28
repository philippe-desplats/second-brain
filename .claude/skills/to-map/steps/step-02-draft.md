---
name: step-02-draft
description: Pre-fill the MOC template with structured wiki-links per context
prev_step: steps/step-01-scan.md
next_step: steps/step-03-publish.md
---

# Step 2, Draft MOC

## MANDATORY EXECUTION RULES:

- 🛑 NEVER list a note without briefly commenting it (a MOC explains, it does not just link)
- ✅ ALWAYS use wiki-links `[[Exact Title]]` (resolved against the `name:` or `title:` frontmatter)
- ✅ ALWAYS respect the strict frontmatter `type: note` + `subtype: moc` (or `subtype: index` if `-t index`)
- 📋 YOU ARE a navigation-hub writer: structure AND annotate

## EXECUTION SEQUENCE:

### 1. Load the canonical template

Read `templates/atlas-moc-template.md` as the base.

For specific patterns (by topic type), consult `.claude/skills/to-map/references/moc-patterns.md`.

### 2. Base skeleton

```markdown
---
title: MOC, {Capitalized topic}
type: note
subtype: {moc | index}
schema_version: 1
date: {YYYY-MM-DD}
status: active
topics: [{topic}, {related_1}, {related_2}]
---

# MOC, {Capitalized topic}

_Map of Content, the entry point to navigate the subject **{topic}** across the workspace._

## Overview

{2-3 sentences that frame the subject, its strategic value for the organization, and why it deserves a MOC.}

## Linked entities

{Wiki-links to the relevant atlas/topics/, atlas/services/, atlas/people/}

{Following sections depending on {structure_mode}}

## Distilled knowledge

{Links to knowledge/}

## Decisions and learnings

{Links to decisions/notes over time}

## External sources

{URLs, references, books}

## Relations

- about [[{Main topic}]]
- contains [[{sub-topic 1}]]
- contains [[{sub-topic 2}]]
```

### 3. Fill by `{structure_mode}`

#### Mode "By client/partner"

```markdown
## Clients involved

### [[Globex]]

- [[2026-03-12-meeting-accessibility-audit-globex]], minutes of the audit kickoff
- [[2026-03-15-research-form-validation-accessibility]], analysis of form patterns
- [[deliverables/2026-03-20-accessibility-audit-globex-report]], final report

### [[Initech]]

- [[2026-04-02-research-accessibility-audit-initech]], scoping of the audit
- [[2026-04-10-deliverable-accessibility-proposal-initech]], quote sent

## Partners involved

### [[Hooli]]

- [[2026-02-15-meeting-hooli-co-delivery-accessibility]], discussion on co-delivery

## Internal

- [[internal/projects/methodology/accessibility-audit-process]], internal methodology
```

#### Mode "By note type"

```markdown
## Minutes and meetings

- [[2026-03-12-meeting-accessibility-audit-globex]] ({client Globex}), audit kickoff
- [[2026-04-02-meeting-hooli-co-delivery]] ({partner Hooli}), co-delivery

## Research

- [[2026-03-15-research-form-validation-accessibility]], form patterns
- [[2026-03-22-research-accessibility-benchmark-tooling]], market tools

## Decisions

- [[2026-03-18-decision-stack-axe-react-accessibility]], why axe-core in React

## Deliverables

- [[deliverables/2026-03-20-accessibility-audit-globex-report]] (Globex, signed)
- [[deliverables/2026-04-15-accessibility-audit-initech-report]] (Initech, in progress)
```

#### Mode "By sub-theme"

```markdown
## Theme 1, Images

- [[2026-03-15-research-alt-text-patterns]], alt-text patterns in e-commerce
- [[knowledge/ops/pattern-decorative-images]], distilled

## Theme 3, Colors

- [[2026-03-20-research-contrast-tooling]], contrast measurement tools

## Theme 11, Forms

- [[2026-03-15-research-form-validation-accessibility]], big chunk
- [[knowledge/ops/playbook-accessible-form]], distilled
```

#### Mode "AI decides"

Choose based on the observed density:

- **Several clients, few patterns** -> by client/partner
- **Few clients, many types** -> by note type
- **Structured technical topic** (accessibility, technical SEO, etc.) -> by sub-theme
- **Mix** -> hybrid: by client at the top, by sub-theme at the bottom

### 4. "Ongoing projects" section (Bases, optional)

If Obsidian is used and `{map_type}` = MOC. Bases is a core plugin, so this needs no installation:

```base
filters:
  and:
    - file.inFolder("sources")
    - note.topics.contains("{topic-slug}")
    - note.status == "active"
views:
  - type: table
    name: Ongoing projects
    limit: 20
    order:
      - title
      - status
      - last_updated
      - file.folder
    sort:
      - property: last_updated
        direction: DESC
```

Outside Obsidian this block is inert text. When the workspace needs a snapshot readable by any editor, point to the generated static index instead:

```markdown
See also, [[atlas/maps/clients-active-static]] (non-Obsidian snapshot).
```

### 5. "Distilled knowledge" section

Point to `knowledge/`:

```markdown
## Distilled knowledge

- [[knowledge/ops/playbook-accessibility-audit-complete]], the canonical playbook
- [[knowledge/ops/pattern-decorative-images]], alt-text pattern
- [[knowledge/ops/runbook-report-delivery]], delivery runbook
```

If there is nothing in `knowledge/`, indicate it with a TODO:

```markdown
## Distilled knowledge

_No distillation yet. Run `/to-knowledge {topic}` when 3+ recurring occurrences appear._
```

### 6. "Linked entities" section (atlas/)

Depending on what exists in `atlas/`:

```markdown
## Linked entities

- Topic, [[{Main topic}]] (`atlas/topics/{slug}.md`)
- Service, [[Accessibility Audit]] (`atlas/services/accessibility-audit.md`)
- Key people, [[Jane Doe]], [[John Smith]]
- Adjacent topics, [[Accessibility]], [[Web Standards]]
```

### 7. Bottom-of-page Relations (Basic Memory)

```markdown
## Relations

- about [[{Main topic}]]
- contains [[{sub-topic 1}]]
- contains [[{sub-topic 2}]]
- related_to [[{adjacent topic}]]
```

### 8. Self-review

Before presenting to the user, verify:

```
[ ] Complete frontmatter (title, type, subtype, status, date, topics)
[ ] subtype: moc (or index if -t index)
[ ] Overview present and > 1 sentence
[ ] Each section has at least one referenced note (otherwise remove the section)
[ ] Each wiki-link has an annotation (1 contextual sentence)
[ ] No duplicate links across sections
[ ] Relations section consistent with topics:
[ ] Naming convention: atlas/maps/MOC-{slug}.md
```

If a check fails, fix it before step-03.

Store the content in `{draft_content}`.

---

## SUCCESS METRICS:

✅ `{draft_content}` complete and passed self-review
✅ Strict frontmatter (type + subtype)
✅ All scanned notes referenced with a wiki-link + annotation
✅ Chosen structure respected

## FAILURE MODES:

❌ Raw dump of links without annotation
❌ Incomplete frontmatter
❌ Empty sections left in place
❌ Broken wiki-links (nonexistent titles)

---

## NEXT STEP:

Load `./step-03-publish.md`
