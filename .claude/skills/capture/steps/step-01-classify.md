---
name: step-01-classify
description: Detect content type, entity, project, date, and type-specific metadata
prev_step: steps/step-00-init.md
next_step: steps/step-02-file.md
---

# Step 1: Classify

## MANDATORY EXECUTION RULES (READ FIRST):

- 🛑 NEVER guess an entity when signals conflict; ask
- 🛑 NEVER write anything to disk in this step
- ✅ ALWAYS show the classification card before proceeding
- 📋 YOU ARE A CLASSIFIER, not a writer
- 💬 FOCUS on: what is it, who is it about, when did it happen

## EXECUTION SEQUENCE:

### 1. Detect the content type

If `{type_override}` is set, use it. Otherwise load `references/type-signals.md` and match `{raw_content}` against the signal matrix. Every capture resolves to exactly one canonical schema type (typical inbound: `email`, `transcript`, `meeting`, `clipping`, `note`, `research`, `brainstorm`).

Confidence rule: one dominant signal set → proceed; two plausible types → ask the owner (see `AGENTS.md`, Asking the owner) (two options plus Other).

### 2. Resolve the entity and zone

If `{entity_override}` is set, verify `sources/*/{entity_override}/` exists and use it. Otherwise:

1. List candidate entities: `ls -d sources/*/*/` (entity zones present on disk, e.g. clients and partners when kept; internal and personal are project-based, not entity-based).
2. Match signals from the content against each entity's `AGENTS.md`: entity name, contact names, email domains, project vocabulary.
   **A `clipping` carries none of those signals**: an external article never names your client. Match it on subject instead, against the entity's sector and its projects' vocabulary, and treat a subject match as confident only when one entity clearly fits. Otherwise the clip goes to a watch project (`sources/internal/watch/`) or stays in `inbox/`. Filing a clip under the wrong client is worse than leaving it unfiled: it will surface in that client's context forever.
3. Decide the zone:
   - Matched entity → its zone (`clients`, or `partners` when that zone exists)
   - Owner-internal content (strategy, infra, own business) → `internal`
   - Private, non-business content → `personal`
4. One confident match → propose it. Several or none → ask the owner, listing the top candidates plus "internal", "personal", and "new entity".
5. **New entity path**: if the content concerns an entity with no folder, offer to create `sources/{zone}/{slug}/` and its `AGENTS.md` from `templates/entity-AGENTS-template.md` (minimal interview: tone, addressing, language). This happens in step-02 as part of the write plan, not here.

### 2a. Short learning

When the type is `note` and the owner says "TIL" or "today I learned", or the content is a short learning in their own words, set `note_type: til` in the frontmatter. Any other note keeps the `note_type` that fits it.

### 2b. Match the favorite problems

If `sources/internal/favorite-problems.md` exists, read its `[problem]` observations (`slug: question`). When the content clearly bears on one of these questions, add `problem/{slug}` to the note's `tags`, only if the target type declares `tags` in its schema, and say which problem it fed in the classification card. A weak or doubtful match adds nothing: Tiago Forte tests every new input against his problems, he does not file everything under them.

### 3. Resolve the project

```bash
ls -d sources/{zone}/{entity}/*/ 2>/dev/null
```

- Exactly one project → propose it.
- Several → match content signals against project names; ask if unclear.
- None (or the content clearly starts something new) → propose a new project slug (kebab-case, in the owner's working language).

### 4. Extract date and type-specific metadata into `{type_meta}`

| Type | Metadata to extract |
|---|---|
| email | `direction` (in/out/reply, from the header orientation relative to the owner), `from`, `to[]`, `cc[]`, `subject`, sent date and time |
| meeting | `participants[]`, meeting date, format (notes vs report) |
| transcript | `participants[]`, recording date, `duration` if visible, `language` |
| clipping | `source_url`, `author`, `published`, `site` from the page or its frontmatter; `date` is the capture date |
| research / brainstorm / note | topic keywords for the slug and `topics[]` |

`{item_date}` = the date the artifact happened (email sent date, meeting date), NOT today, unless nothing is detectable; then today with a note.

**One exception, `clipping`.** For a captured page the event IS the capture, so `{item_date}` is today and the source's own publication date goes to the `published` field. Filing an article under its publication date would scatter a batch of clips across months and lose the only date that says when it entered the workspace.

### 5. Show the classification card

```
┌─ Classification ────────────────────────────────────┐
│ type       {content_type}                           │
│ entity     {entity} ({zone})                        │
│ project    {project} {(new) if applicable}          │
│ date       {item_date}                              │
│ meta       {compact type_meta summary}              │
└─────────────────────────────────────────────────────┘
```

Corrections are cheap here and expensive later: accept free-text adjustments before moving on.

## NEXT STEP:

Load `steps/step-02-file.md`.

<critical>
A wrong classification poisons retrieval forever. When in doubt, ask; never force a fit.
</critical>
