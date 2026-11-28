# Knowledge Rules

## When to use knowledge/

This zone is reserved for **distilled knowledge reusable outside a client/partner context**. If a piece of information is only useful for a client project, it stays in `sources/clients/{X}/`. If it can serve several missions, it gets distilled into `knowledge/`.

Three questions guide where it goes:

1. **Is it a raw artifact** (email, transcript, meeting notes, deliverable)? -> `sources/`
2. **Is it distilled, reusable knowledge** (pattern, playbook, guide, runbook, decision)? -> `knowledge/`
3. **Is it an index, a map, an entity**? -> `atlas/`

## Structure

- `knowledge/ops/`, operational processes (client onboarding, billing workflow, weekly review methodology, audit procedures)
- `knowledge/tech/`, technical patterns (deployment pipelines, infrastructure, frameworks, APIs, automation)
- `knowledge/business/`, strategy, pricing, commercial methodology, standard proposals

## Naming convention

`{short-subtype}-{slug}.md`, for example:

- `knowledge/ops/playbook-client-onboarding.md`
- `knowledge/tech/pattern-deployment-pipeline.md`
- `knowledge/business/guide-pricing-landing-page.md`
- `knowledge/tech/runbook-incident-recovery.md`
- `knowledge/business/decision-pricing-2026-q2.md`

## Frontmatter

The Basic Memory type is `note`, the subtype lives in the `subtype:` field:

```yaml
---
title: {Pattern or Guide name}
type: note
schema_version: 1
subtype: pattern | playbook | guide | runbook | decision
status: active | deprecated | draft
date: YYYY-MM-DD
topics: [topic1, topic2]
---
```

Allowed `subtype:` values in `knowledge/`:

- `pattern`, reusable technical motif (code, architecture, configuration)
- `playbook`, step-by-step operational process
- `guide`, long-form reference document
- `runbook`, intervention procedure for an incident or recurring operation
- `decision`, ADR-style, a documented decision with context/options/consequences

## Distillation

When a pattern emerges across several missions (for example "how to run a client onboarding"), it deserves to be distilled into `knowledge/ops/playbook-client-onboarding.md`. The trigger is the **3rd repetition**. Before 3 occurrences, keep it in the project context.

Ritualize it with a weekly review: "what did I learn this week that deserves a reusable note?"

## Relations

`knowledge/` notes must reference their sources via wiki-links, each with its reason in parentheses: a few words saying why the link exists. The Zettelkasten tradition asks to "always state explicitly why you made" a connection, and a reason is what lets a reader, or an agent, judge a link without opening both notes.

```markdown
## Relations

- distilled_from [[Globex Onboarding]] (the kickoff failed without a named contact)
- used_by [[Initech Onboarding]] (applied with the named-contact rule from day one)
- about [[Client Onboarding]] (the topic this playbook serves)
```

`check_consistency.py` warns on a relation line of `knowledge/` without a reason. It is a warning, never a failure. Notes outside `knowledge/` keep bare relations.

## Provenance line

Every distilled note carries a one-line provenance at the top of its body stating where it came from and when it was distilled, so the chain back to the raw source is never lost:

```markdown
_Distilled from Globex and Initech onboardings on 2026-07-02. See Relations for sources._
```

## Promotion, reading, and the quarantine rule

Knowledge is created by the agent so that nothing is lost for lack of time or energy, and read by the owner so that it stays knowledge. Three mechanisms hold that together.

**The gate:** `/to-knowledge` is the only skill that creates notes in `knowledge/`, and `/mark-read` is the only other skill that writes into them, limited to the owner's own acts on a note (read marks, ratings, confidence, outcomes, recall questions, approved corrections). By default `/to-knowledge` shows the draft for approval before saving. With `-a`, or when the owner asks it to proceed unattended, it publishes without approval. Either way the note carries `written_by: agent`, since approval is a review, not authorship. `archive-project` is forbidden from touching the zone, `to-map` writes only to `atlas/maps/`, and `review-knowledge` writes nowhere itself, except the links the owner picks during a random revisit (`-revisit`).

**The read:** A note the owner has gone through carries `owner_reviewed: YYYY-MM-DD`, set by `/mark-read`, which also takes the owner's corrections and their feedback on the format. `/to-reading` shows any note in the owner's reading profile (`.claude/skills/references/reading-profile.md`). `/weekly-review` lists the knowledge created since the last review and puts the unread notes forward.

**The quarantine:** `inbox/` is where machine-produced material lands while it waits to be classified. A note carrying `written_by: agent` is never moved straight into `knowledge/`, it goes through `/to-knowledge` like any other candidate, which means it must also clear the three-occurrence threshold.

The reason is the failure mode this zone exists to prevent. A distilled note is read months later as settled understanding. An agent-written note nobody has read can carry an error that looks established, so the provenance and the read stay visible on every note, and the weekly review keeps the unread ones in front of the owner.

## Forbidden rules

- No confidential client information in `knowledge/` (always anonymized or abstracted)
- No raw email, transcript, or meeting notes (these artifacts live in `sources/`)
- No untested or still-being-discovered pattern (they stay in the source project until validated)
