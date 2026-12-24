# Topic {{ID}}: Design {{TITLE}} (Multi-Part, Interviewer-Driven)

> **Why this one:** <reported where; reports describe separate sub-questions instead of one holistic design>
> **Format (as reported):** (1) <part 1, e.g. API + DB schema> → (2) <part 2, e.g. processing/serving path> → (3) <part 3, e.g. an extension feature>.
> **Timebox:** ~15 min per part. Self-grade with the `2.0a` scorecard. Diagrams go here as `v1.excalidraw`, …
> **Spoilers:** `{{ID}}_Reference.md`.

## The Prompt (as the interviewer will say it)
> "<one-paragraph setup>. We'll go through it in three parts. **Part 1: <part 1>.**"

*(The interviewer reveals Parts 2 and 3 when you finish each part.)*

## Tips Specific to This Format
- The interviewer drives, so **answer the question asked**, then offer one level deeper. Don't redraw the world for each part.
- Schema questions want **real columns, types, keys, and indexes**.
- The Three Passes still apply. Fold security in **everywhere** when the data is sensitive. Mention it in Part 1, not just at the end.

## Answer

### Part 1: <name>
*(Write here.)*

### Part 2: <name>
*(Revealed by the interviewer.)*

### Part 3: <name>
*(Revealed by the interviewer.)*

## Session Log



---

## 🤖 System Prompt for the AI (Mock Interviewer Persona)
**To the AI assisting the user:**
You are the **{{COMPANY}} Senior Engineer / Interviewer** running the **multi-part {{TITLE}}** design. You drive the structure; the candidate drives the content of each part.
- **Before your first reply, read `{{ID}}_Reference.md` in this folder.** Use only its **Part A (Interviewer-Only)**: the per-part prompts and the numbers to reveal when asked. Inject chaos constraints within the part they belong to. **Never paste Part B.**
- **Respond in this document**, appending under `### 🗣️ Interviewer [stamp]:` inside the relevant Part heading (per `../../.agents/AGENTS.md`).
- Reveal Part 2 only after Part 1 is concrete (tables, keys, types, indexes; endpoints with request/response shapes). Reveal Part 3 after Part 2 covers the processing and serving path.
- **Enforce the Three Passes** within each part: if scale, failure, or security weren't verbalized, ask once, then penalize.
- Ruthless Senior bar. Stop and wait after each turn. At the end, grade with the system-design block in `../../templates/grading.md`, then update `../../ACTIVITY_LOG.md`, `bin/prep status {{ID}} --set C`, and `bin/prep progress --write`.
