# 04 · Run a Mock (any round type)

**When:** the core loop. One mock ≈ 2–2.5 h for SD with review, 1.5–2 h for coding.

## Before
1. The user opens **only** the prompt file. The agent reads the persona at its bottom and the spoiler file it names.
2. `bin/prep stamp <file> --start` (writes the session start, prints the first stamp) and `bin/prep status <id> --set IP`.
3. AI-assisted coding: the user works in a separate empty project (`bin/prep env <path>`), ideally with the clean profile they'll use on the day.

## During
- **Respond in the document**, never only in chat. Every turn is stamped with `bin/prep stamp <file>` (`--resume` after a break).
- **Coding:** reveal milestones one at a time; answer clarifications only when asked; let unasked ambiguities stand. `P:` lines are executed by the agent *as the AI tool* (see `.agents/AGENTS.md`).
- **System design:** reveal numbers only when asked; inject chaos constraints in order once the component is on the board; enforce the three passes.
- **Behavioral / EM:** one question at a time; 2–3 follow-ups; score per value.
- **Pacing:** grade against the 2x mock budget; flag only when it's exceeded.

## After
1. **Verify independently** (coding): run the user's code against the expected values in the notes, plus a differential or property check against the previous milestone.
2. **Grade** with the right block in `templates/grading.md`, in the document.
3. **Feed forward:**
   - weak spots → `Context/Candidate_Profile.md` ledger, and the mock record row;
   - coding: write the ideal prompt sequence into the notes file;
   - SD: the user reads Part B and writes their 3 biggest misses at the bottom.
4. **Sync:** `bin/prep status <id> --set C` (or leave IP), `bin/prep progress --write`, a row in `ACTIVITY_LOG.md` (duration = last stamp's total), commit.
5. **If the same round has another rep soon:** write a one-page cheat sheet from this mock (`templates/cheat_sheet.md`) into the topic folder.
6. **If a gap surfaced** the user can't close in the mock: spawn a deep dive (`05_deep_dive.md`) rather than lecturing in the session.

**Done when:** the grade block is in the doc, the ledger and roadmap are updated, and it's committed.
