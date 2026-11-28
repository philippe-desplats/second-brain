# Getting started: your first week

`/sb-init` gives you a configured workspace. This guide turns it into a habit. It reads the same in any agent harness (Claude Code, Codex, Gemini CLI, Copilot, Cursor and the others listed in [docs/harnesses.md](docs/harnesses.md)): where you see a slash command, use your harness's own way to run a skill, or ask for the same thing in plain words (the skills are markdown instructions in `.claude/skills/`, for example "read `.claude/skills/capture/SKILL.md` and file this email"). One rule above all: feed the wedge flow you named in your charter before anything else.

## Day 1: file three real things

Take the last three meaningful artifacts of your work (an email you sent, meeting notes, a document you produced) and file them:

Open the folder in your agent (for example `claude`, `codex` or `gemini`), then:

```
> /capture   (paste the content, it finds the right place)
```

Or ask directly: "file this email from Globex about the website project". Watch where things land and how they are named. The conventions do the work; you just feed them.

Not sure what a well-filed workspace looks like? Explore the fictional demo client under `sources/clients/globex/` (if you kept it during `/sb-init`): a context file, a project, filed emails, meeting minutes, and the knowledge note distilled from them.

## Day 2-3: give your entities a face

For each client or partner you touched this week, make sure a context file exists:

```
> create the context file for my client Globex
```

The agent interviews you briefly (tone, addressing, language, constraints) and writes `sources/clients/globex/AGENTS.md`. This is the highest-leverage file in the system: every email and deliverable generated for that entity reads it first.

## Day 4-5: work normally, capture as you go

Use the production skills on real work: `/write-email` for a reply you actually need to send, `/to-minutes` after a real call. When something arrives that you cannot classify in ten seconds, drop it in `inbox/` and move on. That is what it is for.

## Day 6: close a session, then reopen it

At the end of a real working session, before you close the session:

```
> /wrap-up
```

It writes what got done, what comes next and what is blocking into the project, as a dated note in its `sessions/` folder. The next day, open the same project and watch the agent start from that note instead of asking you where you left off. That round trip is the whole point; you only feel it on the second day.

The daily journal is the lighter version of the same idea. If you use Obsidian, the calendar icon writes today's entry into `sources/personal/journal/` with the right frontmatter already in place. A title, a dash, and room to write: that is all it asks.

## Day 7: first weekly review

```
> /weekly-review
```

It runs in 3 phases. Get Clear empties the inbox, Get Current puts back in front of you what you are waiting for, who to get back to and which decisions are due, Get Creative shows what your second brain learned and the ideas you parked. It asks you at most 4 questions. With one week of data most sections are empty: that is fine. You are installing the ritual, not harvesting yet. Short on time, `/weekly-review -q` keeps only next week and the digest.

Once a month, `/review-knowledge -w 30` proposes what to distill, archive or map, and checks your knowledge notes for contradictions. Approve or reject each suggestion.

If you know you will forget, automate the reminder: `/sb-init` (step 6) can schedule `basic-memory/scripts/curation_reminder.py` weekly on macOS, Linux, or Windows. It drops a note in `inbox/` and fires a system notification. You then open an agent session and run `/weekly-review`.

## Week 2 and beyond

- The third time you explain or do the same thing, `/to-knowledge` it into `knowledge/`.
- Start the day with `/today`: it writes a morning briefing into your journal entry (open next steps, what others owe you, people to get back to, decisions due).
- When `inbox/` items are 7 days old, `/weekly-review` will nag you. Listen to it.
- Check `/sb-doctor` once a month: it reports orphan notes, broken conventions, and frontmatter drift.
- When a topic accumulates 10+ notes, `/to-map` gives it a map.
- Read what your second brain learned: `/weekly-review` opens on it, `/to-reading` shows any note in your format, and `/mark-read` records that you read it and takes your corrections. Agents may distill without you, reading is what keeps the knowledge yours.
- Re-read `sources/internal/second-brain-charter.md` whenever the system starts feeling like homework. If the wedge flow is not saving you time, fix that before adding anything new.

## The three questions, one more time

1. Raw artifact (email, meeting, deliverable, research)? → `sources/`
2. Distilled reusable knowledge? → `knowledge/`
3. Map, index, or referenceable entity? → `atlas/`

Everything else: `inbox/`, seven days maximum.
