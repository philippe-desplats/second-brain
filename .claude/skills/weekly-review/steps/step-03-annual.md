---
name: step-03-annual
description: Annual review, compile the year from what is already written, then ask the owner 3 questions
prev_step: steps/step-00-init.md
---

# Step 3: Annual review (`--year YYYY` only)

## MANDATORY EXECUTION RULES (READ FIRST):

- 🛑 NEVER answer the 3 questions for the owner: the agent compiles the evidence, the owner writes the answers
- 🛑 NEVER invent an event, a figure or a client: everything in the compilation cites the note it comes from
- ✅ ALWAYS work from material already written (sessions, retrospectives, decisions, the operations log, journal entries), never ask the owner to recall the year from scratch
- ✅ ALWAYS keep each client's material out of another client's lines

## Why

James Clear, Chris Guillebeau and Anne-Laure Le Cunff run their annual review on a few questions answered with evidence at hand. The workspace already holds the evidence. The agent's job is to put it in front of the owner, the owner's job is to say what it means.

## EXECUTION SEQUENCE:

### 1. Compile the year

Between `{period_start}` and `{period_end}`, collect, each item with its source path:

- **Projects:** briefs created, finished (`status: done`), cancelled or rejected, from their frontmatter and the operations log.
- **Retrospectives:** every `note_type: retrospective`, its lesson line.
- **Decisions:** notes with `subtype: decision` dated in the year, with `expected_outcome` and `outcome`.
- **Knowledge:** notes created in `knowledge/`, with `rating` when the owner gave one.
- **Key moments:** the `[decision]` and `[done]` observations of session notes that the owner marked as important, and the journal entries that say so. Read the operations log by month with `grep`, never whole.
- **Clients:** new, active and dormant clients, counted, never compared with each other in a way that leaks one client's data into another's line.

Keep it to one screen: 5 to 10 lines per heading, the most significant first.

### 2. Ask the 3 questions

Show the compilation, then ask, one at a time in prose, waiting for each answer (see `AGENTS.md`, Asking the owner):

1. What went well this year?
2. What did not go well this year?
3. What are you working toward?

The owner may answer in a few words. Do not rephrase their answers.

### 3. Save

Write `sources/internal/annual-review/{YYYY-MM-DD}-note-annual-review-{year}.md`, dated today, which follows the file naming convention:

```markdown
---
title: "Annual review, {year}"
type: note
schema_version: 1
date: {today}
note_type: history
category: internal
status: active
written_by: agent
---

# Annual review, {year}

## The year in evidence

{the compilation of section 1, with its source links}

## What went well

{the owner's answer, verbatim}

## What did not go well

{the owner's answer, verbatim}

## What I am working toward

{the owner's answer, verbatim}
```

The compilation is the agent's, so the note carries `written_by: agent`, and the 3 answer sections are the owner's verbatim words, which `.claude/rules/frontmatter.md` recognises as the owner's by construction. Then add one line to the operations log (`--skill weekly-review --action "annual review {year}"`).

### 4. Suggest

Offer, without doing it: rewrite `sources/internal/favorite-problems.md` with what the third answer says, and set `intensity` on the projects it names.

## NEXT STEP:

None. The annual review ends here.
