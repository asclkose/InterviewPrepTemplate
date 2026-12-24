# 09 · Debrief After Each Round, Harvest After the Loop

## Debrief (within an hour of each round)
1. `cp templates/debrief.md Debriefs/<YYYY-MM-DD>_<Round>.md`; dictate the questions as close to verbatim as you can.
2. The agent feeds it forward:
   - each question → `Context/Reported_Questions.md` (source: "own loop, <date>");
   - surprises → the matching `X.0` file;
   - misses → the weak-spot ledger;
   - re-rank the roadmap for the remaining rounds.
3. Log and commit.

## Close the Loop (after the outcome)
- Final `ACTIVITY_LOG.md` row: outcome, total hours (sum of durations), what mattered most.
- Personal assets to carry to the next prep (`00_bootstrap.md` step 3): `Context/Candidate_Profile.md` and `Module_3_Behavioral/Stories/00_SUPER_FILE.md`.

## Harvest (make the template better)
The template improves only if generic lessons flow back into it. In a clone of `InterviewPrepTemplate`:
1. **Library docs you improved** (playbook, building blocks, cheat sheet, AI-fluency playbook): copy the improved version over the Library file, then strip company names, people, dates, and your personal mock evidence.
2. **New generic problems** you wrote (not company-confidential): add `Library/<Area>/Problems/<Name>/` with `Prompt.md` + `Reference.md` (or `Interviewer_Notes.md`), replacing the topic id with `{{ID}}`, the file stem with `{{NAME}}`, and the company with `{{COMPANY}}`. Check with `bin/prep new-topic --from-library` in a scratch copy that no `{{` remains after import.
3. **Process lessons** → `PLAYBOOK.md` §6 and the relevant playbook; rules → `.agents/AGENTS.md`.
4. **Leak check before committing:** `grep -rniE "<company>|<interviewer names>|<your employer>|<internal system names>" Library templates playbooks` must return nothing.
5. Commit to the template repo with a message naming the source prep.

### Harvest list (add items during the prep; empty this list when harvested)
-
