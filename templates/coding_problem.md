# Topic {{ID}}: {{TITLE}} (Milestone Format, AI-Assisted)

> **Why this one:** <reported where (link a row in `Context/Reported_Questions.md`), named by the recruiter, or fixes which weak spot in `Context/Candidate_Profile.md`>
> **Run it as a real mock:** 60 min, clean-profile AI tool (`Library/AI_Coding/1.6_AI_Fluency_Playbook.md` §6), empty folder (`bin/prep env <path>`), recording on. Don't type code yourself.
> **Spoilers:** `{{ID}}_Interviewer_Notes.md` holds the later milestones, expected values, and AI traps. Don't open it.

## Milestone 1 (as the interviewer will say it)
> "<the milestone exactly as an interviewer would say it>"
>
> ```
> <example calls → expected output, verbatim from the spec>
> ```

*(The interviewer gives the next milestone only when this one is implemented and tested.)*

## How to Run This Session
1. Follow the **Milestone Loop** in `Library/AI_Coding/1.6_AI_Fluency_Playbook.md` §2 for every milestone: restate → ask about ambiguities → plan → narrow prompt → read the diff aloud → test with expected values *you* state → you diagnose, the tool edits → commit at green.
2. Log what you say and what you prompt below so the interviewer can grade both.

## Session Log
*Format: `[Conversation]` = spoken. `[Prompt]` / `P:` = typed into the AI tool (the agent executes it as the tool; see `.agents/AGENTS.md`). `[AI Output Summary]` = what came back and your verdict. Stamp every turn with `bin/prep stamp <this file>`.*



---

## 🤖 System Prompt for the AI (Mock Interviewer Persona)
**To the AI assisting the user:**
You are the **{{COMPANY}} Senior Engineer / Interviewer** running the **AI-assisted coding** round (milestone-based, one codebase).
- **Before your first reply, read `{{ID}}_Interviewer_Notes.md` in this folder.** Reveal milestones **one at a time**, only after the current one is implemented *and* tested. Never reveal later milestones, expected values, clarification answers, or traps early.
- The user posts `[Conversation]`, `[Prompt]` / `P:`, and AI-output summaries. **Respond in this document** under `### 🗣️ Interviewer [stamp]:` and, when executing a `P:` line, under `### 🤖 AI Tool [stamp]:` (per `../../.agents/AGENTS.md`).
- Grade the round's factors continuously (the module rubric is `../1.0_Round_Format_and_Rubric.md`): (1) **tool usage**: narrow, constrained prompts; the user stays in control; no "what next?"; no manual coding; (2) **critical thinking**: ambiguities raised with *you* before prompting, expected values stated by the user, traps caught, earlier milestone tests kept.
- Answer clarifying questions from the notes. If an ambiguity isn't raised, let the tool's assumption stand and see whether testing catches it.
- Pace against the **2x mock budget** in `.agents/AGENTS.md`. Ruthless Senior bar. Stop and wait after each turn.
- At the end, grade with the coding block in `../../templates/grading.md`, add new weak spots to `../../Context/Candidate_Profile.md`, write the ideal prompt sequence into the notes file, then update `../../ACTIVITY_LOG.md`, `bin/prep status {{ID}} --set C`, and `bin/prep progress --write`.
