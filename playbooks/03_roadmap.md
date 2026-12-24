# 03 · Build (or Re-Rank) the Roadmap

**When:** after research; again whenever a mock exposes a gap, the recruiter changes something, or a week before the loop. **Time:** 30–90 min agent work (writing references is the bulk).

## Inputs
`X.0` rubric files · `Context/Reported_Questions.md` §2 frequency · `Context/Candidate_Profile.md` weak spots · `Library/README.md` index · the schedule.

## Steps
1. **List candidate topics per module:**
   - (a) problems reported at this company, by frequency;
   - (b) classics the recruiter or guide names ("e.g. design Twitter");
   - (c) foundations: Library `2.0a–2.0e` and `1.6` (📖 reference, or exercises if a mock showed the gap);
   - (d) deep dives for known gaps;
   - (e) behavioral drills: one per company value cluster, plus "how do you use AI" and the HM chat.
2. **Create each topic, Library first:**
   - Library match: `bin/prep new-topic --module 2 --id 2.6 --name URL_Shortener --from-library System_Design/Problems/URL_Shortener`
   - Otherwise: `bin/prep new-topic --module 1 --id 1.3 --name Rule_Engine --type coding` (types: `coding`, `coding-dsa`, `sd`, `sd-multipart`, `behavioral`, `deep-dive`)
3. **Write new problem content** into the created files:
   - **Prompt files stay spoiler-free** ("as the interviewer will say it"). Clarifications, expected values, chaos constraints, traps, and the gold-standard walkthrough go in `_Interviewer_Notes.md` / `_Reference.md`.
   - **Verify every expected value by running code** (write a throwaway reference implementation in the scratchpad). Verify numeric claims (collision math, QPS, storage) by computation.
   - For reported problems, quote the report's escalation (the milestone order) exactly.
4. **Rank into tiers** per module using the rule in `.agents/AGENTS.md` (gap > reported/named > transfer) and the capacity check. Write the one-line *Recommended Order* per module. Use `bin/prep status <id> --rank NN` to renumber folders.
5. `bin/prep progress --write`, a row in `ACTIVITY_LOG.md`, commit.

## Rules
- Prefer importing and adapting a Library problem over writing a new one; if you write a new generic one, mark it for harvest (`09_debrief_and_harvest.md`).
- When a recruiter call changes the round, revise superseded docs (mark them "superseded by X") instead of silently leaving both.

**Done when:** every Tier 1 topic exists with a spoiler-free prompt and a verified spoiler file, and the progress block is current.

**Next:** `04_mock.md` (Tier 1, in order).
