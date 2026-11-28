---
name: step-01-scan
description: Detect distill / archive / moc candidates with numeric criteria
prev_step: steps/step-00-init.md
next_step: steps/step-02-report.md
---

# Step 1, Scan Candidates

## MANDATORY EXECUTION RULES:

- 🛑 NEVER invent a candidate without numeric data (count, date, ratio)
- ✅ ALWAYS produce a score and a reason for each candidate
- ✅ ALWAYS respect `{only_filter}`, scan only the requested types

## EXECUTION SEQUENCE:

### 1. Scan `/to-knowledge` candidates (recurring patterns not yet distilled)

**Criterion**: a topic or slug appears in 3+ source notes but 0 or 1 time in `knowledge/`.

**Lessons first**: the `[lesson]` observations of `note_type: retrospective` notes are read before anything else, in `sources/` AND `archives/`, since a project archived after its post-mortem keeps its lesson there:

```bash
grep -rl "^note_type: retrospective" --include="*.md" sources/ archives/ 2>/dev/null
```

 A lesson that recurs across 2 retrospectives or more is a candidate even below the 3-note threshold, since each one is already a distilled judgement of the owner.

```bash
# Most represented topics in sources/
grep -rh "^topics:" --include="*.md" sources/ 2>/dev/null \
  | sed 's/^topics: *//; s/\[//; s/\]//' \
  | tr ',' '\n' \
  | sed 's/^ *//; s/ *$//' \
  | sort | uniq -c | sort -rn | head -30
```

For each topic with >= 3 occurrences:

```bash
# Check the presence in knowledge/
grep -rln "topics:.*{topic}\|- {topic}$" --include="*.md" knowledge/ 2>/dev/null | wc -l
```

If `knowledge_count` < 1 (or < 2 for very dense topics, > 10 sources):

Add to `{candidates_distill}`:

```json
{
  "topic": "accessibility-audit",
  "source_count": 7,
  "knowledge_count": 0,
  "score": 7,
  "reason": "7 occurrences in sources/, 0 in knowledge/. Recurring pattern not yet distilled.",
  "suggested_kind": "playbook",
  "suggested_command": "/to-knowledge accessibility-audit --kind playbook"
}
```

**Suggested kind heuristic**:
- If the sources are mostly `subtype: meeting` -> `playbook` (process)
- If mostly `subtype: research` -> `guide` (synthesis)
- If lots of `subtype: strategy` -> `decision` (ADR)
- If lots of technical tags (n8n, k8s, code) -> `pattern`
- If lots of operational `subtype: deliverable` -> `runbook`
- Default -> `pattern`

### 2. Scan `/archive-project` candidates (dormant entities)

**Criterion**: `last_updated` of the `AGENTS.md` or the last modified file > `{min_inactive_months}` months.

```bash
# For each client and partner
for dir in sources/clients/*/ sources/partners/*/ sources/internal/*/; do
  test -d "$dir" || continue
  last=$(find "$dir" -type f -name "*.md" -exec stat -f "%m" {} \; 2>/dev/null | sort -rn | head -1)
  now=$(date +%s)
  if [ -n "$last" ]; then
    months=$(echo "($now - $last) / (30 * 86400)" | bc)
    echo "$months $dir"
  fi
done | sort -rn
```

For each entity with `months >= {min_inactive_months}`:

Check that it is not already in `archives/` (by convention it is not, since we scan sources/).

Check incoming references:

```bash
# How many external notes still reference this entity?
slug=$(basename {dir})
grep -rln "\[\[{slug}\]\]\|{dir}" --include="*.md" sources/ atlas/ knowledge/ 2>/dev/null \
  | grep -v "^{dir}" | wc -l
```

Add to `{candidates_archive}`:

```json
{
  "path": "sources/clients/globex/",
  "slug": "globex",
  "months_inactive": 14,
  "incoming_refs": 2,
  "score": 14,
  "reason": "14 months without activity, 2 historical incoming refs (2024 meeting minutes).",
  "suggested_command": "/archive-project sources/clients/globex/ --reason \"14 months inactive\""
}
```

**Additional filter**: if the entity has a `status: active` in its frontmatter, lower the score by 50% (explicit intent to keep it active).

**Intensity** (project briefs): a project with `intensity: focus` or `ongoing` is never an archive candidate, whatever its inactivity, since the owner says it is in use. A project with `intensity: sleeping` gets its score raised by 50%, since the owner already parked it.

### 3. Scan `/to-map` candidates (dense topics without a MOC)

**Criterion**: a topic present in 10+ notes but without `atlas/maps/MOC-{slug}.md`.

```bash
# Most represented topics (reuse the command from step 1)
# For each topic with >= 10 occurrences:
test -f atlas/maps/MOC-{slug}.md && echo "MOC EXISTS" || echo "MOC MISSING"
ls atlas/maps/ | grep -i {slug} | head -5
```

If the MOC is missing and `note_count >= 10`:

Add to `{candidates_moc}`:

```json
{
  "topic": "ai-agents",
  "slug": "ai-agents",
  "note_count": 14,
  "moc_exists": false,
  "score": 14,
  "reason": "14 notes on the topic, no MOC. Dense enough to deserve a navigation hub.",
  "suggested_command": "/to-map ai-agents"
}
```

**Additional filter**: if a note `atlas/topics/{slug}.md` exists and already has a rich "Linked notes" section, lower the score (the topic entity already acts as a hub).

### 4. Optional scan, stale MOCs (update suggestion)

If the scope includes `topics` or `full`, also scan existing MOCs:

```bash
ls atlas/maps/MOC-*.md 2>/dev/null
```

For each MOC, check `last_updated` in the frontmatter (or the last git modification date):

```bash
git log -1 --format="%at" -- atlas/maps/MOC-{slug}.md 2>/dev/null
```

If > 3 months AND the topic gained > 3 new notes since:

Add to `{candidates_moc}` (category "update"):

```json
{
  "topic": "accessibility-audits",
  "moc_path": "atlas/maps/MOC-accessibility-audits.md",
  "moc_age_months": 5,
  "new_notes_since": 6,
  "score": 6,
  "reason": "MOC updated 5 months ago, 6 new notes on the topic since. Update recommended.",
  "suggested_command": "/to-map accessibility-audits (update mode)"
}
```

### 4b. Semantic lint (if `{only_filter}` includes `lint`)

Andrej Karpathy's "lint" pass for an LLM-maintained wiki, scoped to `knowledge/`. Group the notes of `knowledge/` by shared `topics:` slugs and read each group, at most 10 notes per group and 5 groups per run, the groups with the most recent changes first. Look for:

- **Contradictions:** 2 notes that state incompatible things about the same subject.
- **Superseded claims:** a claim that a more recent note or source in `sources/` contradicts or updates.
- **Concepts without a page:** a term used as a key idea in 3 notes or more with no note, topic or MOC of its own.

Each finding cites the 2 passages, file and line, verbatim. Store `{candidates_lint}`. This group is reported, never executed: fixing a contradiction is the owner's call, through `/mark-read` on the note to correct.

### 5. Sort by descending score

For each list, sort by descending `score`. The most "obvious" candidates rise to the top.

### 5b. Pruning candidates (if the maintenance scripts are present, and `{only_filter}` includes `prune`)

Accumulation is the failure mode this whole review exists to fight, and deletion is the only operation that reduces it. Collect the candidates, never act on them here:

```bash
python3 basic-memory/scripts/propose_pruning.py --days 180
```

A candidate is a note untouched for the period with no inbound and no outbound link. Add its rows to `{candidates_prune}`. Never act on them here: this group is a proposal the owner accepts line by line, exactly like the other three. An unlinked note is not automatically worthless; wiring it in is as valid an outcome as deleting it.

### 6. Synthesis

Store the 4 lists in the state variables:
- `{candidates_distill}`
- `{candidates_archive}`
- `{candidates_moc}`
- `{candidates_prune}`

Also store `{candidates_lint}` (section 4b) and count its findings in the synthesis, so a vault whose only findings are lint is not reported as clean.

Present a minimal summary in step-01 (the detail is in step-02):

```
Curation scan complete:
- {N1} distill candidates detected
- {N2} archive candidates detected
- {N3} MOC candidates detected (new or update)
- {N4} pruning candidates detected
- {N5} lint findings (reported, never executed)

Total: {N1 + N2 + N3 + N4 + N5} suggested actions or findings.
```

If total = 0 (all five counts, a vault full of pruning candidates or lint findings is not a clean vault):

```
Clean workspace, no curation action needed right now.
Keep enriching, I will come back at the next review.
```

Log the run (`python3 -I basic-memory/scripts/log_event.py --skill review-knowledge --action "curation, 0 actions validated"`), then exit without calling step-02.

---

## SUCCESS METRICS:

✅ Every candidate has a score and a numeric reason
✅ The distill, archive and MOC lists are sorted by relevance (prune rows carry no score, they are sorted by age)
✅ `{only_filter}` respected
✅ Summary presented

## FAILURE MODES:

❌ Inventing a candidate without data
❌ Including an already-processed candidate (entity already in archives/, MOC already existing and fresh)
❌ Ignoring the only filter

---

### 7. Random revisit (only with `-revisit`)

Steph Ango walks his vault at random every few months to create the links he missed. Run:

```bash
python3 -I basic-memory/scripts/random_revisit.py -n {revisit_n}
```

For each note drawn, read it, then ask the owner one question per drawn note (see `AGENTS.md`, Asking the owner), multi-select, with at most 3 link proposals plus the option "none". A proposal is a link from the drawn note to an existing note that it should cite, each with its reason. Targets are limited to notes under `knowledge/` and `atlas/topics/`.

Write only the links the owner keeps, and only into the drawn note, in its `## Relations` section, each with its reason, as:

```markdown
- {relation} [[{Target}]] ({reason})
```

`{relation}`, `{Target}` and `{reason}` are placeholders: replace each with the real relation word from the schema (`about`, `relates_to`, `distilled_from`), the exact `title:` of the target note and the one-line reason, never copy the braces or the words literally. Then log `--skill review-knowledge --action "revisit, {n} links kept"`, also when `{n}` is 0. Besides the links of a revisit, this skill writes nothing into notes itself. A revisit run ends here: do not load step-02.

## NEXT STEP:

Load `./step-02-report.md`, except after a revisit run (section 7), which ends in this step.
