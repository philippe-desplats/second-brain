---
name: step-02-report
description: Generate structured pulse report, save locally, optional publish
prev_step: steps/step-01-scan.md
---

# Step 2: Generate Pulse Report

## MANDATORY EXECUTION RULES (READ FIRST):

- 🛑 NEVER re-scan files (that's done in step 1)
- ✅ ALWAYS generate the complete report before saving
- 📋 YOU ARE a report generator, assembling scan data into a structured document
- 💬 FOCUS on data-driven, actionable output in the owner's working language
- 🚫 FORBIDDEN to skip a section of the report template, except the ones marked omit-when-empty or conditional, and every section outside the short version in `-q` mode
- 🚫 FORBIDDEN to use em dashes, en dashes, semicolons, or emojis in the report content

## EXECUTION PROTOCOLS:

- 🎯 Assemble report from scan data, don't re-derive
- 💾 Save the report locally first, then publish if the -n flag is set
- 📖 Complete the full report before presenting to user
- 🚫 FORBIDDEN to present partial reports

## CONTEXT BOUNDARIES:

- Variables from previous steps: ALL state variables
- `{files_created}` = categorized files from step 1
- `{clients_active}` = clients with activity
- `{clients_inactive}` = dormant active clients
- `{deliverables}` = key deliverables produced
- `{actions_pending}` = open action items
- `{period}`, `{period_start}`, `{period_end}` = time range
- `{publish_mode}` = whether to publish to the connected project management tool

## YOUR TASK:

Assemble all scan data into a structured, polished pulse report in the owner's working language and save it.

---

## EXECUTION SEQUENCE:

### 1. Generate Report

**Report template (all sections present unless marked omit-when-empty or conditional, and in `-q` mode only the sections the short version keeps):**

```markdown
# Weekly review: {period_start} > {period_end}

**Generated on:** {today}
**Period:** {period description}
**Budget:** 15 to 30 minutes. Every section can be empty, an empty week is a valid week.

---

## 1. Get Clear

### Inbox

{From {inbox_items}. Owner items older than 7 days: one line each, with the question asked in section 1b. Agent items (`written_by: agent`) older than 14 days and never promoted, excluding `problem-watch` notes younger than 45 days: one line per item with its path, listed here before the question of section 1b asks to delete them. Younger items: a count only.}

{If {inbox_items} is empty: "Inbox empty."}

### Clippings without a takeaway

{From {clippings_untaken}: one line per clipping with its age and `/capture` or `/mark-read` to add what it changes for you. Omit the section when empty.}

---

## 2. Get Current

### Activity of the week

**{N} deliverables** produced for **{M} active clients**

| Client | Project | Deliverables | Types |
|--------|---------|--------------|-------|
| {client} | {project} | {count} | {types} |

### Key deliverables

{For each active client, notable deliverables with one-line descriptions}

- **{filename}**: {brief description from file content}

### Billing & Business

{CONDITIONAL: only include if invoicing data was retrieved in step 1}

| Indicator | Value |
|-----------|-------|
| Estimates sent | {n} for {total} excl. tax |
| Invoices issued | {n} for {total} excl. tax |
| Payments outstanding | {total} |

### Dormant clients

| Client | Last activity | Status |
|--------|---------------|--------|
| {client} | {last_activity_date} | {status from AGENTS.md} |

{If no dormant clients: "All active clients had activity during the period."}

### Waiting for

{From the `[waiting]` items of {sessions_open}, oldest first: person, what, asked on, age in days, project. Omit the section when empty. Never published with `-n`.}

### Projects by intensity

{From {projects_by_intensity}: one line per intensity with the project names, `unset` last. If more projects are `focus` than `focus_limit`, say so and name the `focus` project with the oldest activity as the candidate to move to `simmering`, asked in section 1b.}

### People to get back to

{From {contacts_due}: person, last contact and its source, cadence, days overdue. Omit the section when empty. Never published with `-n`. If no person has a `cadence` yet, one line: "Set a cadence on the people you want to keep in touch with (`cadence: 4` in their note, in weeks)."}

### Decisions to review

{From {decisions_due}: decision title, expected outcome, review date, and the hint `/mark-read {path} --outcome "..."` to record what actually happened. Omit when empty.}

### Finished projects without a post-mortem

{From {done_without_retro}: one line each, offering `/archive-project --post-mortem-only {path}`, which writes the post-mortem without archiving. Omit when empty.}

---

## 3. Get Creative

### What your second brain learned

{Per the digest rhythm of step 1 (`weekly` or profile unset: shown here, `daily` or `monthly`: one line pointing to `/today` or to the monthly `/review-knowledge -w 30`, `never`: omit). Rendered with the reading rules of `.claude/skills/references/reading-profile.md`. For each of the first {digest_size} notes of {learned}: its title, then its content in the reader's format at the `short` length whatever the profile says, since a digest is an overview. Then one line: "Read in full: `/to-reading {path}`". Then the unread notes not already shown, up to 3, oldest first, one line each with `/mark-read {path}`.}

{If {learned} and {unread} are both empty: "Nothing new in knowledge/ this period."}
{If the reading profile is not set: one line offering `/to-reading --setup`.}

### Someday

{Up to 3 `[someday]` items from {sessions_open}, the oldest first, with the question asked in section 1b. Omit when empty.}

### Favorite problems

{From {problems}: each question with the material accumulated and what is new this period. One line inviting the owner to ask the librarian for the favorite-problems watch when a problem has new material. Omit when the file does not exist, with one line offering to write it.}

### Recall

{From {recall}: the questions only, never the answers, so the owner tries to answer before opening the note. Then the note path for each. Omit when empty.}

{If {revisit_due}: one line, "No random revisit for 90 days: `/review-knowledge -revisit 10` draws 10 notes and proposes links."}
{If no `review-knowledge | curation` line in the last 30 days of the log: one line, "Monthly curation is due: `/review-knowledge -w 30`."}

---

## Next week

{Based on {actions_pending} (the ones labelled "inbound, not your commitment" stay under that label and are never worded as the owner's own action), the `[next]` and `[blocker]` items of {sessions_open}, open items found in AGENTS.md, pending emails, and meeting follow-ups, plus the reserve item the owner picked in section 1b}

- {action item with source reference}

{If no pending actions found: "No pending actions detected in recent files."}

---

## Notes

{Observations about the period:}
- Workload balance (heavy/light week)
- Client concentration (all effort on one client vs. spread)
- Types of work (operational vs. strategic)
- Any patterns worth noting
```

**Short mode (`{short_mode}`):** keep only the header, "What your second brain learned" and "Next week", with the `[waiting]` items listed under Next week. Skip section 1b.

### 1b. Ask the review's questions

Ask the owner (see `AGENTS.md`, Asking the owner), only the questions that apply, 4 question calls at most in total, batches included:

1. **Inbox, owner items older than 7 days:** shown in batches of at most 3 items per question call, each item one multi-select option, plus one option "Classify them with /capture -i". The items ticked are DELETED, the unticked ones are kept. A question left unanswered changes nothing. A one-line reason why a kept item matters is welcome, written into its body, never required. This softens Ryder Carroll's stricter migration rule (keep an item only with a written reason), which is deliberately not enforced here.
2. **Inbox, agent items older than 14 days:** their paths are already listed in the report before this question. One question for the whole group: "delete all listed" or "keep all", same deletion rules.
3. **Someday:** does one of these items move into next week?
4. **Focus:** move the named `focus` project to `simmering`?

The budget is 4 question calls. When the owner items need more than 4 batches, ask the oldest batches first and say in the report how many remain for the next review. When questions 3 and 4 apply, group them in one call with the inbox questions if the budget requires it.

Apply only what the owner approved. A tracked file is removed with `git rm`, an untracked one is moved to `archives/inbox/` and never deleted. Set `intensity: simmering` through the frontmatter rules of `.claude/rules/frontmatter.md`, move a picked reserve item into Next week. Record the answers in the report under a final "## Decisions taken" section.

### 2. Writing Rules

Apply these rules when generating report content:

- **Data-driven, not narrative.** Tables over prose wherever possible.
- **Actionable.** Dormant clients = follow-up opportunity. Pending actions = concrete next steps.
- **Honest.** If the week was light, say so clearly. Do not inflate activity.
- **Owner's working language.** The entire report is in the owner's working language (see `sources/internal/CONTEXT.md`; default English).
- **No em dashes or en dashes.** Use commas or restructure sentences instead.
- **No semicolons.** Use periods or commas.
- **No emojis.** Professional tone throughout.
- **Concise.** Each deliverable description is one line maximum.

### 3. Save Report Locally

**ALWAYS save the report.** Follow `.claude/skills/references/save-conventions.md`:

1. **Target path:** `sources/internal/weekly-pulse/YYYY-MM-DD-note-weekly-pulse.md`
   - Use today's date for the filename (not the period dates)
2. **Verify** the folder exists, create if needed (`mkdir -p`)
3. **Write** the full report to the file
4. **Confirm:** "Report saved to `{path}`"

### 4. Publish to Project Management Tool (if -n flag)

**If `{publish_mode}` = true:**

Before publishing, confirm the destination with the owner (tool and page or list, see `AGENTS.md`, Asking the owner), and publish nothing until it is confirmed. Never publish the sections "Waiting for" and "People to get back to", they name third parties: strip them from the published copy and keep them in the local report. Items labelled "inbound, not your commitment" keep their label.

If a project management tool integration is available:
1. Locate a "Weekly Pulse" page or list in the tool
2. Create a new entry titled "Weekly review: {period_start} > {period_end}"
3. Paste the report content adapted to the tool's format
4. Report the resulting URL to the user

If no project management integration is available, note that the report was saved locally only.

**If `{publish_mode}` = false:**
-> Skip this step silently

### 5. Present Summary

Show the user:
- Where the report was saved (full local path)
- Published URL (if applicable)
- The key numbers: N deliverables, M active clients, K dormant clients
- Top 3 pending actions (if any)
- One line saying the owner can ask for adjustments later (not a question call)

---

## SUCCESS METRICS:

✅ All report sections generated (or conditional sections properly skipped)
✅ Every active client appears in the "By client" table
✅ Deliverable descriptions are specific, not generic
✅ Dormant clients listed with last activity dates
✅ Pending actions sourced from actual file content
✅ Report saved to `sources/internal/weekly-pulse/`
✅ Published (if -n flag)
✅ Summary presented to user

## FAILURE MODES:

❌ Missing report sections
❌ Generic descriptions ("work done", "documents produced")
❌ Em dashes, en dashes, semicolons, or emojis in report text
❌ Not saving the report locally
❌ Publishing without the -n flag
❌ Inflating activity or inventing deliverables not found in the scan
❌ Not presenting summary to user

## REPORT PROTOCOLS:

- Write the report in the owner's working language
- Use clear headers and consistent formatting
- Keep the "By client" table readable (abbreviate project names if needed)
- The "Notes" section should be genuinely analytical, not filler
- If the period produced zero files, still generate the report stating that no activity was detected

---

## WORKFLOW COMPLETE

After the report is saved and presented, the workflow is finished.

<critical>
Remember: The pulse report is an INTERNAL tool for the owner to track activity rhythm. It must be honest, data-driven, and actionable. Never fabricate activity. If the week was empty, say so. Every dormant client is a signal to follow up.
</critical>
