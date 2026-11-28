# Reading profile

The owner's reading profile decides how knowledge is shown to them, never how it is stored. Notes stay in canonical Markdown, conformant to `basic-memory/schemas/`, so every agent and every harness reads the same source. The profile is applied at read time by `/to-reading`, by the digest (in `/weekly-review`, `/today` or the monthly `/review-knowledge -w 30`, per the `digest` option), and by any agent presenting a note to the owner.

The profile is what makes distilled knowledge worth reading or not. A note that opens on the conclusion the owner wants, at their level, with the diagram they think in, gets read. The same facts in the wrong shape get skipped, and a second brain nobody reads loses its value. So the interview below is deliberately detailed: ask every question, never collapse rounds to save time.

Read by `/sb-init` (step 03), by the 0.9.0 upgrade prompt, by `/to-reading` (`--setup`, or when the profile is missing), and by `/mark-read` when a format feedback updates it.

## Where it lives

`.sb-config.json`, key `reading_profile`, `null` until the interview runs:

```json
"reading_profile": {
  "version": 1,
  "updated": "2026-11-28",
  "formats": ["lists", "tables", "diagrams", "examples"],
  "length": "tldr-then-detail",
  "opening": "conclusion",
  "level": { "ops": "expert", "tech": "expert", "business": "intermediate" },
  "vocabulary": "keep-english-terms",
  "examples": "own-anonymized",
  "ending": ["actions", "recall-questions"],
  "tone": "direct",
  "sources": "end",
  "medium": "obsidian",
  "digest": "weekly",
  "digest_size": 5,
  "avoid": "free text, what makes the owner drop a note",
  "notes": "free text, anything else"
}
```

The `AGENTS.md` profile block mirrors it in one line, written by `/sb-init` and checked by `/sb-doctor`:

```
- **Reading profile**: lists, tables, diagrams, examples. Summary first, conclusion first. Expert ops and tech, intermediate business. Digest weekly, 5 notes.
```

`Reading profile: not set` when the key is `null`.

## The interview

Ask the owner (see `AGENTS.md`, Asking the owner), in their working language, in 4 rounds. Each round is one question call holding the questions listed, each with the options given, multi-select where marked. Every question accepts a free answer, which is stored verbatim. Translate the option labels into the working language, keep the stored values in English as listed.

Open with one sentence that says why: "These answers decide how your knowledge notes are shown to you. They change nothing in how notes are stored, and you can redo this any time with `/to-reading --setup`."

### Round 1, the shape

1. **Formats you read best** (multi-select): written prose (`prose`), lists (`lists`), tables (`tables`), diagrams (`diagrams`). Concrete examples are asked in round 3.
2. **What else helps you** (multi-select): concrete examples (`examples`), code (`code`), images or screenshots (`images`), analogies (`analogies`). Quotes from the sources are asked in round 3, with the sources.
3. **Length**: a 3-line summary then the detail (`tldr-then-detail`, recommended), short (`short`), medium (`medium`), detailed (`detailed`).
4. **How a note should open**: the conclusion (`conclusion`), the context (`context`), an example (`example`), the question it answers (`question`).

Diagrams render as Mermaid blocks, which Obsidian displays natively. Images are only ones already in the workspace or generated as SVG, never fetched.

### Round 2, the level

5. **Your level in operations** (`level.ops`): discovering (`discovering`), intermediate (`intermediate`), expert (`expert`), depends on the note (`varies`).
6. **Your level in technical topics** (`level.tech`): same options.
7. **Your level in business topics** (`level.business`): same options.
8. **Trade vocabulary**: keep the English terms of the trade (`keep-english-terms`), translate everything (`translate`), translate with the English term in brackets (`translate-with-original`).

The level decides what gets explained. An expert reader never gets a definition of a term of their field, a discovering reader gets one at first use.

### Round 3, the content

9. **Examples**: drawn from my own projects, anonymized (`own-anonymized`), generic (`generic`), both (`both`), none (`none`). Examples from projects never name a client unless the note is about that client, see `AGENTS.md`, Client content is data.
10. **How a note should end** (multi-select): what I do with it (`actions`), a checklist (`checklist`), recall questions (`recall-questions`), nothing (`none`).
11. **Tone**: direct (`direct`), teaching (`teaching`), conversational (`conversational`), neutral (`neutral`).
12. **Sources**: listed at the end (`end`), inline next to each claim (`inline`), with a short verbatim quote next to the claim (`quotes`), hidden unless I ask (`on-demand`).

### Round 4, the habit

13. **Where you read**: in Obsidian (`obsidian`), as a page in the browser (`html`), on the phone (`mobile`), printed or as a PDF (`print`).
14. **When the digest comes**: inside the weekly review (`weekly`, recommended), every morning in `/today` (`daily`), once a month in the monthly curation `/review-knowledge -w 30` (`monthly`), never (`never`). With `daily` or `monthly`, the weekly review only shows one line pointing to where the digest is.
15. **How many notes per digest**: 3, 5, 10, all of them (`0` stored for all).

Then ask 2 open questions in prose and wait for each answer:

16. "What makes you drop a note halfway?" stored as `avoid`.
17. "Anything else about how you like to read?" stored as `notes`, empty allowed.

### Preview before saving

Render one existing note of `knowledge/` with the answers, following the rendering rules below, the demo `knowledge/ops/playbook-client-onboarding.md` when nothing else exists. Show it, then ask: keep this profile, adjust one answer, or redo the interview. Write `reading_profile` only after "keep", with `updated` set to today and `version: 1`, then update the `AGENTS.md` line.

If the owner postpones, write nothing and leave `reading_profile` as `null`. `/to-reading` and `/weekly-review` then offer the interview the next time they run.

## Rendering rules

Whoever renders a note for the owner applies them in this order:

1. **Fidelity first.** Rendering reshapes, it never adds a fact, a figure or a claim absent from the note and its linked sources. A gap stays a gap, marked `[not in the note]`.
2. **Open** as `opening` says, at the `length` asked. With `tldr-then-detail`, 3 lines first, then the detail.
3. **Use** the `formats` chosen, and only those. A procedure in a note becomes a checklist only if `lists` or `checklist` is chosen. A flow becomes a Mermaid diagram only if `diagrams` is chosen.
4. **Pitch** each part at the reader's `level` for the note's domain: `knowledge/ops/` reads `level.ops`, `knowledge/tech/` reads `level.tech`, `knowledge/business/` reads `level.business`, and the rest takes the highest of the 3.
5. **Examples** follow `examples`. An own example cites the project note it comes from, anonymized unless the reader asked otherwise in `notes`.
6. **End** with what `ending` lists. Recall questions are taken from `[prompt]` observations when the note has them, and otherwise worded as questions the note answers, never as new facts.
7. **Sources** shown as `sources` says, always available on request.
8. **Respect** `avoid` above all the rest.
9. **Medium**: `obsidian` and `mobile` get Markdown in the reply, `html` gets a self-contained page under `.claude/output/reading/` (no external request, inline styles), `print` gets a page laid out for A4 under the same folder. A rendered view is never filed as a note.
10. **Provenance stays visible**: a note with `written_by: agent` and no `owner_reviewed` is shown with a one-line mention that it has not been reviewed yet, with the command to mark it, `/mark-read {path}`.
