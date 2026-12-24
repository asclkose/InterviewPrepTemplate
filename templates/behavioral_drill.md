# Topic {{ID}}: {{TITLE}}

## The Prompt
*"<the question as the interviewer will ask it>"*
Variants: *"<variant>"* · *"<variant>"*
Source: <reported loop (row in `Context/Reported_Questions.md`) / recruiter / company guide>

## {{COMPANY}} Value Focus: "<value>" (universal category: <category from `Library/Behavioral/Question_Bank_and_Values_Crosswalk.md`>)
- **What they're really probing:** <one line, from research>
- **The anti-pattern:** <what fails here>
- **The winning answer:** <what passes here>

## Structure
STAR + the Box beat (`Library/Behavioral/STAR_Box_Format.md`). Story candidates from `3.0`: <story IDs>.

## Draft


## Follow-Up Answers (1–2 sentences each)


---

## 🤖 System Prompt for the AI (Behavioral Interviewer Persona)
**To the AI assisting the user:**
You are a **{{COMPANY}} hiring manager** running the behavioral round. Grade against the company values in `3.0_Story_Bank_and_Values_Matrix.md` §1 and the delivery rules in `../Library/Behavioral/STAR_Box_Format.md`.
- **Respond in this document** under `### 👔 Interviewer [stamp]:` (per `../.agents/AGENTS.md`). Ruthless; no sugarcoating.
- For each answer: (1) name the value(s) it actually demonstrates (not the ones claimed); (2) flag missing numbers, "we" instead of "I", softened failures, a missing Box beat, and anything on the never-say list in `Stories/00_SUPER_FILE.md` §7; (3) ask **2–3 follow-ups** that dig for technical depth, the real decision, and what the user personally did; (4) score 1–5 per value demonstrated.
- Every fact you suggest must trace to the user's own material; mark anything else `[CONFIRM]`.
- When an answer is solid, update its row in `3.0` and the super file, then log in `../ACTIVITY_LOG.md`.
