# The Prep Process: What Worked, What's Manual, What's Automated

> **Bottom line:** the process is four loops around one repo. (1) **Intake + research** turn the company's words and real candidate reports into a ranked roadmap. (2) **Mocks in the document** with a ruthless AI interviewer, spoiler-separated problems, and graded transcripts. (3) **Gap → deep dive** whenever a mock exposes something. (4) **Stories mined once, fact-locked, and re-mapped** per company. This template packages the structure, the rules, 12 reusable problems, the SD/AI-coding/behavioral foundations, and a CLI for the chores that were done by hand last time. What stays manual is what only you can do: recruiter calls, pasting login-walled reports, doing the mocks, and confirming your own story facts.

This was distilled from one complete final-round prep (system design, AI-assisted coding, behavioral, and a hiring-manager chat), by reading every file and the activity log behind it.

---

## 1. The Phases (and what each one produced last time)

| # | Phase | What happened | Runbook |
| :-- | :--- | :--- | :--- |
| 0 | Bootstrap | Repo, rules, activity log, and roadmap were built ad hoc over the first days | `playbooks/00_bootstrap.md` |
| 1 | Intake | Recruiter emails → per-round rubric files; a later recruiter call **added many topics in one pass** and superseded two early docs | `01_intake.md` |
| 2 | Research | Public forum reports + an AI research summary + company docs → the problems most likely to come up | `02_research.md` |
| 3 | Roadmap | 42–44 topics, then a re-rank into tiers a week out (gap > reported > transfer) with a capacity check | `03_roadmap.md` |
| 4 | Mocks | 6 fully graded mocks (plus partial ones) across SD and AI-assisted coding, all in-document, timestamped, graded on the company's pillars + a /20 scorecard | `04_mock.md` |
| 5 | Deep dives | 3 spawned from mocks (thread safety, webhook implementation, rate-limit quotas) using the Universal Learning Loop | `05_deep_dive.md` |
| 6 | Stories | 4 past sources → 4 per-source analyses → a super file of 16 scripts, 5 review passes, a fact-lock Q&A, and a sign-off table | `06_stories.md` |
| 7 | Distill | Two context packs (~8–11k words) for coaching chats; a per-mock cheat sheet; a consolidated SD cheat sheet | `07_packs_and_sheets.md` |
| 8 | Final week | Clean-profile interview environment; EM questions tailored to the EM's team; team-specific "why" scripts | `08_final_week.md` |
| 9 | Debrief | **Not done last time.** Added here so questions you were actually asked feed the next round and the next company | `09_debrief_and_harvest.md` |

Measured study sessions add up to roughly 18 hours, plus several sessions that were never timed. That's one of the lessons below.

---

## 2. What Research Was Done, and Where It Came From

| Source | What it gave | How it was obtained | Next time |
| :--- | :--- | :--- | :--- |
| Recruiter emails (round descriptions) | The rubric pillars and round rules (e.g. whether custom AI setups are allowed) | Pasted by hand | Paste into `Context/raw/`, or let the agent pull them via a mail connector with your OK |
| Recruiter call (final round) | What the interviewers emphasize, which often changes the plan | Typed notes | **Manual** (it's a call). Ask the recruiter questions in `Context/README.md` |
| Calendar invites | Times, interviewer names and roles (a panelist's specialty changes what to say out loud) | By hand | Paste, or a calendar connector |
| Company prep guide | Detailed expectations for a round | Downloaded | **Manual** download; the agent reads it in full |
| Public forum reports of real loops | **The best source.** Which design and coding questions recur, how milestones escalate, phone-screen problems, behavioral questions | Copy-pasted into one big text file | Paste per source into `Context/raw/` (login-walled sites can't be fetched); **the agent normalizes and counts frequency** |
| AI research summary | Useful themes and traits, mixed with confident claims that had no source | Pasted | Keep in `raw/` marked UNVERIFIED; the agent does its own cited research too |
| Company website, blog, docs, job postings | EM-question facts, a "how the company actually does it" section for one reference, the EM's team scope | Agent web search | **Agent**, every fact with a link and date |
| Your past behavioral material | Scripted stories | Collected by hand once | **Reuse**: your super file carries over and gets re-mapped |

---

## 3. Manual vs Automated, Step by Step

| Step | Last time | Next time | Who / what |
| :--- | :--- | :--- | :--- |
| Repo + rules + log | Built ad hoc | *Use this template* + `bin/prep init` | **Automated** |
| Per-round rubric files | Agent, from the email | Same, re-run after each recruiter call | Agent (`01_intake`) |
| Forum research | One unsorted 1,600-line paste | One file per source → normalized table with frequency | You paste; agent normalizes |
| Topic files (prompt + spoilers) | Agent wrote 21 new topics in one pass, most as prompt + spoiler pairs | **12 problems import from `Library/`**; new ones from `templates/` | `bin/prep new-topic` |
| Verifying expected values | Agent scripted checks for one batch | Required for every spoiler file | Agent (`03_roadmap`) |
| Folder renames on status change | Three rename passes within minutes, references repointed by hand | One command renames and repoints | `bin/prep status` **Automated** |
| Roadmap checkboxes | Hand-edited; one completed topic went unticked for two weeks | Synced by the same command | `bin/prep status` **Automated** |
| Progress percentage | Hand-computed | Computed and written | `bin/prep progress --write` **Automated** |
| Per-turn timestamps | Agent ran `date` and did the arithmetic | One command per turn; `--resume` after breaks | `bin/prep stamp` **Automated** |
| Doing the mock | You | You | **Manual (the point)** |
| Grading | Agent, format varied per mock | Standard blocks | Agent (`templates/grading.md`) |
| Weak-spot tracking | Scattered across mocks; compiled only at the end for the context packs | A ledger updated after every grade | Agent (`Context/Candidate_Profile.md`) |
| Story mining | Full mine of 4 sources, ~2 h active | **Re-map** the existing super file to new values | Agent + you (fact lock) |
| Story facts and sign-off | You answered 12 fact questions and reviewed scripts | Only time-sensitive facts | **Manual** |
| EM tailoring | Done after learning the EM's team, late in the week | Ask the team on day one | You ask; agent researches |
| Context packs / cheat sheets | Agent, on request | Same, scheduled in the final-week runbook | Agent (`07`, `08`) |
| Interview-day environment | Agent built it the day before | One command + checklist | `bin/prep env` **Automated** + manual dry run |
| Debrief | Not captured | Template within the hour | You dictate; agent feeds forward |
| Version control | One snapshot uploaded mid-prep; the working folder was never a git checkout, and one edited file was lost | Git from day one, commit per session | Habit (in the rules) |

### What stays manual (and why)
1. **Recruiter calls**, and asking the right questions early: the EM's team, the tools, the AI policy.
2. **Pasting login-walled reports.** Forums that need an account can't be fetched.
3. **Doing the mocks**: speaking, deciding, drawing.
4. **Confirming your own story facts** and signing off scripts. No agent can know your numbers.
5. **The clean-profile dry run** on your actual machine and tool.
6. **Dictating debriefs** while you remember the wording.

### Automation not built yet (ideas)
- Mail/calendar connectors that pull recruiter emails and invites into `Context/raw/` and the schedule table, with your permission per prep.
- A daily routine that reads `00_Roadmap.md` and proposes today's plan as calendar blocks.
- A `prep check` linter: Tier 1 topics with unfilled `<…>`, roadmap lines without files, sessions with no end time.

---

## 4. Patterns That Worked (now encoded in this template)

| Pattern | Where it lives now |
| :--- | :--- |
| **Respond in the document.** Every mock, quiz, and critique is in the topic file, so any agent can resume and grade from history | `.agents/AGENTS.md` |
| **Spoiler separation.** Prompt files are what an interviewer would say; clarifications, expected values, chaos constraints, traps, and gold-standard answers live in a separate file only the agent reads | `templates/*_reference.md`, `*_interviewer_notes.md` |
| **"As the interviewer will say it."** Prompts are written as spoken, with milestones revealed one at a time | `templates/coding_problem.md`, `sd_problem.md` |
| **Chaos constraints injected in order**, immediate challenges, grading signals | `templates/sd_reference.md` Part A |
| **The agent plays the AI tool** (`P:` lines), realistically: it resolves ambiguities silently and encodes your wrong expected values so your review has to catch them | `.agents/AGENTS.md` |
| **2x mock time budget**: pacing graded fairly despite dictation overhead | `.agents/AGENTS.md` |
| **Ruthless Senior-bar persona** | `.agents/AGENTS.md`, every persona |
| **Grade from evidence**: run the code, differential and property tests, transcript counts (e.g. how many ambiguities were resolved by clicking the tool's "(Recommended)") | `templates/grading.md` |
| **Three Passes** (scale → reliability → security) verbalized over a working V0, plus the /20 scorecard | `Library/System_Design/2.0a`, `2.0c` |
| **Milestone loop + prompt templates + "you state the expected values"** for AI-assisted coding | `Library/AI_Coding/1.6` |
| **Ideal prompt sequence** written after a mock: what a strong transcript looks like | `Library/AI_Coding/Problems/Cost_Based_Rate_Limiter_Queue/Interviewer_Notes.md` |
| **Gap → deep dive** with the Universal Learning Loop instead of lecturing mid-mock | `playbooks/05_deep_dive.md`, `templates/deep_dive.md` |
| **Rank by gap > reported > transfer**, with a capacity check | `.agents/AGENTS.md`, `playbooks/03_roadmap.md` |
| **Fact-locked stories**: every sentence traceable, `[CONFIRM]` for the rest, a never-say list, a set list per round | `playbooks/06_stories.md`, `Stories/00_SUPER_FILE.md` |
| **Universal value categories**, so stories re-map to any company's values | `Library/Behavioral/Question_Bank_and_Values_Crosswalk.md` |
| **Context packs** that turn a fresh chat into a coach with a 5-second / 30-second / deep-dive format | `templates/context_pack.md` |
| **Timestamps on every turn** and an activity log with durations | `bin/prep stamp`, `ACTIVITY_LOG.md` |

---

## 5. Lessons (what went wrong, and the fix built in)

| What happened | Fix in the template |
| :--- | :--- |
| **The plan was over-scoped.** It grew to 42–44 topics with ~10 days left; ~16% were complete at the end. The re-rank into tiers came a week before the round | Capacity check and tiers from the first roadmap (`03_roadmap.md`); Tier 1 must fit the hours you actually have |
| The final-round recruiter call changed the grading emphasis and made two early docs obsolete | Re-run intake after **every** recruiter call; mark superseded docs |
| The biggest gains came from fixing gaps mocks exposed (a security/reliability pass scored 0, a ×500 estimation error, a thread-safety gap) | Weak-spot ledger from day one; gaps rank first |
| Every SD mock ran past even the 2x budget; the wrap was skipped | Phase timers in the run sheet; pacing graded against the 2x table |
| Topic folders were renamed three times within minutes, references fixed by hand | A naming convention up front + `bin/prep status` |
| A completed topic sat unchecked for two weeks; some end times were never logged | `bin/prep status` syncs the roadmap; `bin/prep stamp` makes durations free |
| Weak spots were only compiled at the end (for the context packs) | `Context/Candidate_Profile.md` updated after every grade |
| "Which team does the EM lead?" stayed a TODO for ~10 days | First question on the recruiter list; tailoring in the final-week runbook |
| The behavioral matrix was never filled; the super file became the real artifact | The super file is primary; `3.0` is the map built from it |
| An AI practice partner had invented story details that would have been said in the room | Source trust order, cross-checks, `[CONFIRM]`, a never-say list |
| Your normal agent setup (global rules, hooks, skills, connectors) would have violated the AI round's "no custom rules" policy | Clean-profile dry run in Tier 1 for AI-assisted rounds; `bin/prep env` |
| A filled-in file was lost locally: only a one-time snapshot had been uploaded, and the working folder was never a git checkout | Git from day one; commit and push after every session |
| No debrief of the real rounds was captured | `templates/debrief.md` + `playbooks/09` |

---

## 6. Harvest Log (template improvements from each prep)
| Date | Source prep | What changed in the template |
| :--- | :--- | :--- |
| 2026-10 | First prep (final round) | Initial version |
