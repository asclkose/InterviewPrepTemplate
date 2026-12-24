# 01 · Intake: What the Company Says It Grades

**When:** right after bootstrap, and again after **every** recruiter call (the final-round call usually changes the plan). **Time:** 20–30 min of agent work.

## Inputs
| Input | Manual or automatable |
| :--- | :--- |
| Recruiter emails describing each round | **You paste** into `Context/raw/`. *Automatable:* if a mail connector is attached and you say so, the agent searches for the recruiter's emails and copies the round descriptions verbatim. |
| Recruiter call notes | **You** type them (verbatim beats tidy) into `Context/Recruiter_Notes.md`. |
| Calendar invites (times, interviewers) | **You paste**, or the agent reads them via a calendar connector with your OK. |
| Company prep material (guides, PDFs, videos) | **You** save it to `Context/raw/`. The agent reads it in full. |

## Steps
1. **`Context/Interview_Guide.md`:** one section per round, quoted verbatim, with source and date. Values/principles verbatim at the bottom.
2. **Decide the modules.** Default: 1 Coding, 2 System Design, 3 Behavioral (+ HM chat). Add `Module_4_<Name>/` for other round types (ML design, project presentation, debugging) and a `## Module 4: <Name>` section in the roadmap.
3. **Per module, write `X.0_Round_Format_and_Rubric.md`:** facts table (fact → source → implication), the rubric verbatim with pass/fail looks, recruiter emphasis → concrete behavior, domain traps. Compare against the Library examples (`Library/AI_Coding/1.0_…`, `Library/System_Design/2.0_…`) and keep what transfers.
4. **AI-assisted coding round?** Copy `Library/AI_Coding/1.6_AI_Fluency_Playbook.md` to `Module_1_Coding/1.6_AI_Fluency_Playbook.md` and rewrite §1 with this recruiter's exact words. Add the clean-profile dry run to Tier 1 if custom rules/skills/MCPs are banned.
5. **Roadmap:** fill *Round Focus* (one bullet per round: what's graded → which topics answer it) and the *Schedule* table.
6. **Recruiter Notes → "What changes":** for each note, the concrete change and the file it touches. List open questions (see `Context/README.md`), starting with **which team each interviewer leads**.
7. Log a row in `ACTIVITY_LOG.md` (agent-built) and commit.

**Done when:** every round has an `X.0` file, the roadmap's focus and schedule are filled, and the open recruiter questions are listed.

**Next:** `02_research.md`.
