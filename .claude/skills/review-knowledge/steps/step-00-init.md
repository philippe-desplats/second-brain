---
name: step-00-init
description: Parse flags, validate scope, normalize windows
next_step: steps/step-01-scan.md
---

# Step 0, Initialize Curation Review

## MANDATORY EXECUTION RULES:

- 🛑 NEVER run in auto mode without explicitly warning the user
- ✅ ALWAYS validate that the delegated skills exist (`/to-knowledge`, `/archive-project`, `/to-map`)
- 📋 YOU ARE a flag parser, not a scanner

## EXECUTION SEQUENCE:

### 1. Parse arguments

- **Flag `-s`**: `full`, any zone listed in the `zones` array of `.sb-config.json`, `knowledge`, or `topics` -> `{scope}` (default `full`). A zone absent from that array was pruned at init and is not a valid scope.
- **Flag `-w`**: integer -> `{window_days}` (default 30, used to qualify "recent")
- **Flag `-min`**: integer -> `{min_inactive_months}` (default 6, threshold for archive)
- **Flag `-only`**: `distill,archive,moc,prune,lint` (combination) -> `{only_filter}` (default `distill,archive,moc,prune`, plus `lint` when `{window_days}` >= 30). `prune` and `lint` are reported only, never executed.
- **Flag `-revisit`**: integer, default 5 -> `{revisit_n}`. When set, skip every other scan and go to section 7 of step-01. A revisit writes links into notes, so it is refused with `-r` (report-only never writes into notes) and with `-a` (every link is the owner's choice): if `-revisit` is combined with either, explain that and stop.
- **Flag `-a`**: boolean -> `{auto_mode}`
- **Flag `-r`**: boolean -> `{report_mode}` (report-only: scan and write the report to `atlas/reviews/`, no questions, no delegation; designed for scheduled headless runs)

`-r` and `-a` are mutually exclusive; if both are set, abort with an explanation (`-r` never executes actions, `-a` executes them all).

### 2. Validate the delegated skills

```bash
test -f .claude/skills/to-knowledge/SKILL.md && echo "DISTILL OK" || echo "DISTILL MISSING"
test -f .claude/skills/archive-project/SKILL.md && echo "ARCHIVE OK" || echo "ARCHIVE MISSING"
test -f .claude/skills/to-map/SKILL.md && echo "MOC-NEW OK" || echo "MOC-NEW MISSING"
```

If a skill is missing AND it is part of `{only_filter}`, alert the user and exit. Otherwise remove the affected type from `{only_filter}` and continue with a warning.

### 3. Auto-mode warning

**If `{auto_mode}` = true**:

Warn one last time by asking the owner:

```yaml
questions:
  - header: "Auto mode"
    question: "Auto mode will trigger ALL skills (`/to-knowledge`, `/archive-project`, `/to-map`) on ALL detected candidates, without individual validation. Confirm?"
    options:
      - label: "Cancel, I want the interactive review"
        description: "Switch back to per-candidate validation"
      - label: "Confirm, I know what I am doing"
        description: "Continue in auto mode, everything will be processed"
    multiSelect: false
```

If "Cancel", set `{auto_mode}` = false.

### 3bis. Report mode

**If `{report_mode}` = true**: skip the auto-mode warning and the plan confirmation entirely (there is nothing to confirm, the run is read-only plus one report file). Proceed straight to step-01.

### 4. Present the plan

```
Planned curation review:
- Scope: {scope}
- Time window: {window_days} days (sense of "recent")
- Dormant threshold: {min_inactive_months} months
- Action filters: {only_filter}
- Mode: {interactive | auto}

Upcoming detection:
- Recurring patterns not yet distilled (toward `/to-knowledge`)
- Dormant entities (toward `/archive-project`)
- Dense topics without a MOC (toward `/to-map`)
```

Ask the owner to confirm (except in `{auto_mode}`).

---

## SUCCESS METRICS:

✅ Flags parsed and defaults applied
✅ Delegated skills verified as available
✅ Plan validated by the user

## FAILURE MODES:

❌ Auto mode without an explicit warning
❌ Missing delegated skill not detected

---

## NEXT STEP:

Load `./step-01-scan.md`
