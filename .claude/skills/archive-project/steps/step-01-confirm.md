---
name: step-01-confirm
description: Audit last activity, incoming refs, confirm the archive
prev_step: steps/step-00-init.md
next_step: steps/step-02-move.md
---

# Step 1, Confirm Archive

## MANDATORY EXECUTION RULES:

- 🛑 NEVER archive if the last activity is < 6 months (except `{force_mode}` = true)
- ✅ ALWAYS list the incoming references before moving
- ✅ ALWAYS ask for explicit user confirmation (except in `{auto_mode}`)

## EXECUTION SEQUENCE:

**If `{post_mortem_only}` = true**: skip sections 1 to 5 and 6, run only section 5b below, then stop. No inactivity check, no move, no later step. Section 5b stays in the normal archive flow as well.

### 1. Measure the last activity

```bash
# Last modified file in the source path
find {source_path} -type f -name "*.md" -exec stat -f "%m %N" {} \; 2>/dev/null | sort -rn | head -1
```

Compute `{last_activity_date}` and `{months_inactive}` (months between today and `{last_activity_date}`).

### 2. Check the 6-month threshold

**If `{months_inactive}` < 6 AND `{force_mode}` = false**:

Present to the user:

```
⚠ Recent activity detected on {source_path}
- Last modification: {last_activity_date} ({months_inactive} months)
- Recommended archive threshold: 6 months minimum

Are you sure you want to archive?
```

Ask the owner:
- Yes, archive anyway (equivalent to `-f`)
- No, abandon

### 3. List the incoming references

Look for all files that point to `{source_path}`:

```bash
# Textual paths
grep -rln "{source_path-without-trailing-slash}" --include="*.md" sources/ atlas/ knowledge/ 2>/dev/null

# Wiki-links to modeled entities (if we archive a whole entity)
grep -rln "\[\[{Entity Name}\]\]" --include="*.md" sources/ atlas/ knowledge/ 2>/dev/null
```

Build `{incoming_refs}` as a list of paths.

### 4. Alert if refs > 5

**If `len({incoming_refs})` > 5**:

```
⚠ {N} other notes point to {source_path}
- {path 1}
- {path 2}
- ...

These references will keep pointing to `sources/{type}/{slug}/` after archiving. Obsidian will re-point the wiki-links if renamed through Obsidian. In CLI, the textual paths will stay historical.

Do you still validate?
```

Ask the owner (except in `{auto_mode}`).

### 5. Check the frontmatter status

If the entity has an `AGENTS.md` with `status:` in the frontmatter:

- If `status: active`, alert: "The project is still marked active. Sure?"
- If `status: done` or `status: cancelled` for a long time, OK.

### 5b. Post-mortem before the move

For a project folder (not a whole entity), look for a note with `note_type: retrospective` in it. If there is none, offer to write one before archiving, since a finished project is where a lesson is cheapest to write and most often lost:

1. Compile the facts from the project's session notes, its brief and the operations log: goal, dates, what was delivered, what was dropped. Cite each source.
2. Ask the owner (see `AGENTS.md`, Asking the owner) for 3 things only, in their words: what worked, what did not, and the one lesson to keep.
3. Write `{project}/YYYY-MM-DD-note-post-mortem.md`:

```markdown
---
title: "Post-mortem, {Project}"
type: note
schema_version: 1
date: {YYYY-MM-DD}
note_type: retrospective
status: active
written_by: agent
---

# Post-mortem, {Project}

## Goals and outcome

{the compiled facts, with their sources}

## What worked

{the owner's answer, verbatim}

## What did not

{the owner's answer, verbatim}

## Lesson

- [lesson] {the owner's lesson, verbatim}
```

The lesson is the first candidate `/review-knowledge` looks at for distillation. The owner may skip: archiving never waits on a post-mortem. Log the write: `python3 -I basic-memory/scripts/log_event.py --skill archive-project --action "post-mortem" --path {note path}`. In `{auto_mode}`, skip this section, except with `--post-mortem-only`, where the section is the whole run. With `--post-mortem-only`, a project that already has a retrospective note is reported as such and the run stops.

### 6. Final summary before move

```
Planned archive:
- Source: {source_path}
- Target: {target_path}
- Last activity: {last_activity_date} ({months_inactive} months)
- Frontmatter status: {status}
- Incoming refs: {N}
- Mode: {actual | dry-run}
```

Final confirmation, asked to the owner (except in `{auto_mode}`).

---

## SUCCESS METRICS:

✅ `{last_activity_date}` and `{months_inactive}` computed
✅ `{incoming_refs}` populated
✅ User validated the final archive

## FAILURE MODES:

❌ Skipping the 6-month check without `-f`
❌ Skipping user confirmation except in `-a`

---

## NEXT STEP:

Load `./step-02-move.md`
