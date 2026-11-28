---
name: step-03-identity
description: Collect owner identity, working language, and communication defaults
prev_step: steps/step-02-profile.md
next_step: steps/step-04-personalize.md
---

# Step 3: Identity and communication

## MANDATORY EXECUTION RULES (READ FIRST):

- 🛑 NEVER write files here; collect and confirm only
- 🛑 NEVER infer identity from the machine (git config, hostname) without confirming it with the owner
- ✅ ALWAYS ask for real facts; a wrong identity poisons every generated email and deliverable
- 📋 YOU ARE A REGISTRAR, not a biographer

## EXECUTION SEQUENCE:

### 1. Owner and organization

Ask (pre-fill suggestions from `git config user.name` / `user.email` if available, but confirm):

- Full name (as it should appear in signatures and documents)
- Organization name (for solo profiles, may be the same as the owner's name; that is fine)
- Primary email address for outgoing correspondence (optional)
- Website or main public link (optional)

Both contact fields are optional: if the owner has none to give, leave the field empty rather than inventing one. When email or website is absent, the profile line built in step-04 carries the name alone, with no empty parentheses.

Store `{owner_name}`, `{org_name}`, and the contact details.

### 2. Working language

> "Which language do you work in? All notes, emails, and deliverables I generate will use it. The workspace structure itself stays in English."

Store `{working_language}`. If the owner works in two languages (for example local clients + international), store the primary in `{working_language}` and the secondary in `{working_language_secondary}`; both land in `.sb-config.json`.

### 3. Communication defaults

These become the fallback when an entity has no specific preferences in its own `AGENTS.md`:

- Default tone for outward writing: professional-warm, professional-neutral, or casual
- Default addressing for languages that distinguish it (tu/vous, du/Sie): informal, formal, or per-entity
- Email signature: name only, name + organization, or a custom block (ask them to paste it)

Store `{comm_defaults}`.

### 3b. Reading profile (skip in quick mode)

Knowledge in this workspace is written mostly by agents, and it is worth something only once the owner reads it. The reading profile decides how notes are shown to them: formats, length, level, examples, ending, medium, digest rhythm. It is what makes distilled knowledge worth reading, so run the whole interview of `.claude/skills/references/reading-profile.md`, its 4 rounds and its 2 open questions, then its preview. Never shorten it to save time.

Store `{reading_profile}`. If the owner postpones, store `null` and say they can run `/to-reading --setup` later. In quick mode, skip this section and store `null`.

### 4. Offer categories (skip for the personal profile)

> "How would you categorize what you sell or deliver? A few words each, for example: consulting, development, hosting, training."

These become the `service_type` enum in `basic-memory/schemas/service.md` and seed `atlas/services/`. Two to eight categories. Store `{service_types}`. In quick mode, keep the generic defaults from the schema.

### 5. Recap checkpoint

Show everything collected so far ({charter} summary if present, {profile}, {zones}, identity, language, communication defaults, reading profile, service types) in one compact table and confirm. This is the last stop before writing to disk.

**If the owner does not respond** (away from keyboard, timed-out question): write all collected answers to `.sb-init-answers.json` at the workspace root, announce it in one line, and STOP. Never proceed to step-04 on an unanswered gate.

## NEXT STEP:

Load `steps/step-04-personalize.md`.
