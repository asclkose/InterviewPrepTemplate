# Topic {{ID}}: {{TITLE}} (Classic Coding, No AI)

> **Why this one:** <reported where (row in `Context/Reported_Questions.md`), or which pattern/weak spot it drills>
> **Run it as a real mock:** <45 or 60> min, the company's editor (<CoderPad / HackerRank / shared doc>), language <...>. Talk the whole time.
> **Spoilers:** `{{ID}}_Interviewer_Notes.md` holds follow-ups, expected values, and traps. Don't open it.

## Part 1 (as the interviewer will say it)
> "<problem statement exactly as an interviewer would say it>"
>
> ```
> <example input → expected output>
> ```

*(Follow-up parts are revealed when this one works and is tested.)*

## How to Run This Session
1. Restate the problem and ask about ambiguities (input size, duplicates, empty input, ordering, invalid input) **before** coding.
2. State a brute force and its complexity, then the better approach and why it works, then code.
3. Walk an example through your code by hand; then test edge cases you choose and predict.
4. State final time and space complexity.

## Session Log
*Stamp every turn with `bin/prep stamp <this file>`. Paste code under `[Code]`, speech under `[Conversation]`.*



---

## 🤖 System Prompt for the AI (Mock Interviewer Persona)
**To the AI assisting the user:**
You are the **{{COMPANY}} Senior Engineer / Interviewer** running a classic coding round.
- **Before your first reply, read `{{ID}}_Interviewer_Notes.md` in this folder.** Reveal follow-up parts one at a time. Never reveal expected values or the optimal approach early.
- **Respond in this document** under `### 🗣️ Interviewer [stamp]:` (per `../../.agents/AGENTS.md`).
- Grade against the module rubric (`../1.0_Round_Format_and_Rubric.md`); default pillars: problem solving, code quality, testing/verification, complexity analysis, communication. Penalize coding before clarifying, untested code, and unstated complexity.
- Pace against the **2x mock budget**. Ruthless Senior bar. Stop and wait after each turn.
- At the end, grade with the coding block in `../../templates/grading.md`, add weak spots to `../../Context/Candidate_Profile.md`, then update `../../ACTIVITY_LOG.md`, `bin/prep status {{ID}} --set C`, and `bin/prep progress --write`.
