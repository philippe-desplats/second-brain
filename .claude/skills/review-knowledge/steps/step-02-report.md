---
name: step-02-report
description: Present the grouped report and allow per-candidate validation
prev_step: steps/step-01-scan.md
next_step: steps/step-03-execute.md
---

# Step 2, Report and Validate

## MANDATORY EXECUTION RULES:

- 🛑 NEVER auto-validate a candidate (except `{auto_mode}` = true)
- ✅ ALWAYS present the score and the reason for each candidate
- ✅ ALWAYS allow an explicit "skip" (pass this candidate)

## EXECUTION SEQUENCE:

### 1. Present the global report

```
╔══════════════════════════════════════════════════════════╗
║              CURATION REVIEW, {YYYY-MM-DD}              ║
╚══════════════════════════════════════════════════════════╝

📚 DISTILL ({N1} candidates)
┌──────────────────────────────────────────────────────────
│ {score}/10  {topic}
│ {source_count} occurrences, suggested kind: {kind}
│ -> {suggested_command}
└──────────────────────────────────────────────────────────

🗄  ARCHIVE ({N2} candidates)
┌──────────────────────────────────────────────────────────
│ {months_inactive} months  {path}
│ {incoming_refs} incoming refs
│ -> {suggested_command}
└──────────────────────────────────────────────────────────

🗺  MOC ({N3} candidates)
┌──────────────────────────────────────────────────────────
│ {note_count} notes  {topic} (new)
│ -> {suggested_command}
│
│ {new_notes_since} new  {topic} (update)
│ -> {suggested_command}
└──────────────────────────────────────────────────────────

🧹 PRUNE ({N4} candidates)
┌──────────────────────────────────────────────────────────
│ {age_days}d  {path}
│ untouched and unlinked since {last_modified}
│ -> delete, or link it into the workspace
└──────────────────────────────────────────────────────────

Total: {N1 + N2 + N3 + N4} suggested actions
```

**The prune group is reported, never executed.** There is no `/prune` skill, and
this one does not delete: `SKILL.md` states it orchestrates and never writes
into the workspace, and a deletion is the most destructive write there is.

So prune candidates never enter `{validated_actions}` and never reach step-03.
They are listed with, for each line, the command the owner can run themselves:

```
git rm {path}      # recoverable from history, unlike a plain rm
```

Say plainly that wiring the note in is the other outcome, and usually the better
one: an unlinked note is often not worthless, just never connected. Offer that
first. The owner deletes, or does not; this skill's job ends at showing the list.

### 2. Report mode, write and stop

**If `{report_mode}` = true**:

Write the full report above (plain markdown, no box-drawing characters) to `atlas/reviews/{YYYY-MM-DD}-review.md` with frontmatter `type: note`, `note_type: summary`, `title: Curation review {YYYY-MM-DD}`, plus a closing line: "Report generated in scheduled mode. Run /review-knowledge -w {window_days} to review and execute these suggestions." Then print the file path and STOP; steps 3 and 03 do not run. If a report already exists for today, overwrite it (same-day reruns supersede).

### 2bis. Auto mode, direct execution

**If `{auto_mode}` = true**:

All distill, archive and MOC actions are automatically added to `{validated_actions}`.
Move to step-03 without asking.

**Prune candidates are never added, in any mode.** They are not executable by this
skill, so auto mode cannot delete anything: the group stays a printed list. This is
what makes `-a` safe to run unattended, and it must stay true if a `/prune` skill is
ever written.

### 3. Interactive mode, per-candidate validation

**For each candidate** in the order `candidates_distill` -> `candidates_archive` -> `candidates_moc`. Prune candidates are not part of this loop: they carry no score, no reason and no suggested command, and they are not executed here.

Ask the owner (see `AGENTS.md`, Asking the owner):

```yaml
questions:
  - header: "{TYPE} suggestion ({i}/{total})"
    question: "{topic or path}, score {score}. {reason} What to do?"
    options:
      - label: "Run now"
        description: "Delegate to `{suggested_command}` in step-03"
      - label: "Skip"
        description: "Ignore for this review, keep as is"
      - label: "Skip and note"
        description: "Skip but add to the review log with a reason"
      - label: "Edit the command"
        description: "Adjust the slug, kind, scope before running"
    multiSelect: false
```

**If "Run"**: add to `{validated_actions}` with `{suggested_command}` as is.
**If "Skip"**: note in `{skipped_actions}` (not in the log).
**If "Skip and note"**: ask for the reason, add to the review log.
**If "Edit"**: open a free-text question to adjust, validate the new command, add to `{validated_actions}`.

### 4. Batch mode (volume > 10 candidates)

**Pruning candidates are outside batch mode**, and outside the threshold that triggers it: they are never executed, so a vault whose only candidates are prunable must not raise a batch prompt over a set with nothing batchable in it. Count `N1 + N2 + N3` when deciding whether to batch.


If total candidates > 10, offer a batch shortcut before individual validation:

```yaml
questions:
  - header: "High volume"
    question: "{N} candidates detected. How do you want to proceed?"
    options:
      - label: "All top {N_top} (score >= {threshold})"
        description: "Batch-run the most obvious actions, skip the rest"
      - label: "Individual validation"
        description: "Review each candidate one by one (may be long)"
      - label: "Only distill"
        description: "Filter to {N1} distill candidates and validate individually"
      - label: "Only archive"
        description: "Filter to {N2} archive candidates and validate individually"
    multiSelect: false
```

If "top N" is selected: automatically add the top N to `{validated_actions}`, skip the rest with a note.

### 5. Final confirmation

Present the list of validated actions:

```
Actions to execute ({N validated}):

DISTILL:
- /to-knowledge accessibility-audit --kind playbook
- /to-knowledge api-retry-pattern --kind pattern

ARCHIVE:
- /archive-project sources/clients/globex/

MOC:
- /to-map ai-agents

Skipped: {N skipped}

OK to run in step-03?
```

Ask the owner (except in `{auto_mode}`):

```yaml
options:
  - label: "Confirm and run"
    description: "Execute the {N} actions sequentially"
  - label: "Edit the list"
    description: "Remove or adjust some actions"
  - label: "Cancel everything"
    description: "Exit without executing anything, just the review log"
```

### 6. Prepare the review log (optional)

If the user wants traceability, offer to create a log:

```
atlas/reviews/{YYYY-MM-DD}-review.md
```

Content:

```markdown
---
title: Curation Review, {YYYY-MM-DD}
type: note
note_type: summary
schema_version: 1
date: {YYYY-MM-DD}
status: archived
---

# Curation Review, {YYYY-MM-DD}

## Context
{Weekly|Monthly} review via `/review-knowledge`. Scope: {scope}. Thresholds: {min_inactive_months}mo / 3+ occurrences / 10+ notes.

## Validated actions
- Distill: {N validated} ({list})
- Archive: {N validated} ({list})
- MOC: {N validated} ({list})

## Skipped actions
- {topic|path}, reason: {reason if provided}

## Learnings
{Free text, add manually after the review}

## Relations
- about [[Workspace Methodology]]
```

Ask the owner to validate. If yes, create in step-03. If no, do not create.

---

## SUCCESS METRICS:

✅ All candidates reviewed (except an explicit top N batch)
✅ `{validated_actions}` contains at least one action OR a recorded decision to skip everything
✅ Review log prepared (created in step-03 if requested)

## FAILURE MODES:

❌ Auto-validating without user confirmation (except auto_mode)
❌ Forcing a skipped action
❌ Skipping the global final validation

---

## NEXT STEP:

Load `./step-03-execute.md`
