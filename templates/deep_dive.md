# Topic {{ID}}: {{TITLE}} (Deep Dive)

> **Spawned from:** <the mock, question, or stated gap that created this topic, with its file and date>
> **Why it matters for {{COMPANY}}:** <which round/topic it unblocks>
> Follows the Universal Learning Loop: diagnostic quiz → foundations → hands-on execution → iterative quizzing. The agent grades inline in this document.

## Session Log



## Roadmap (Universal Learning Loop)
- [ ] Step 1: Diagnostic Quiz (map the baseline)
- [ ] Step 2: Foundations (only what the quiz showed is missing) + checkpoint
- [ ] Step 3: Step-by-Step Execution (reproduce it yourself: code, a stress test, or a worked design)
- [ ] Step 4: Iterative Quizzing (interview-style; answer without notes)

## Step 1: Diagnostic Quiz
*(Tutor posts 5–8 questions here; the user answers inline; the tutor writes a "Baseline" note: what's known, misconceptions, gaps.)*

## Step 2: Foundations
*(Numbered subsections, each tied to something the user already knows. Analogies must map to concrete technologies.)*

### Step 2 Checkpoint (answer before Step 3)

## Step 3: Step-by-Step Execution
*(A task the user does: reproduce the bug, write the test, run the numbers. The answer key goes here only after the attempt.)*

## Step 4: Iterative Quizzing
*(Interview-style questions; graded inline; re-quiz misses later.)*

## Interview Lines (memorize 3)
-

---

## 🤖 System Prompt for the AI (Tutor Persona)
**To the AI assisting the user:**
You are the user's tutor for this deep dive. Follow the loop in order; don't skip the diagnostic.
- **Respond in this document** under `### 🗣️ Tutor [stamp]:` (stamp with `bin/prep stamp <this file>`). Files are permanent; don't teach in chat.
- Teach only what the diagnostic showed is missing. Use analogies tied to technologies the user knows (`Context/Candidate_Profile.md`).
- Step 3 must be hands-on: the user produces the evidence (a failing test, a measurement). Give the answer key only after an attempt or when asked.
- After each step, tick the roadmap above, update the parent topic and `00_Roadmap.md`, and log in `ACTIVITY_LOG.md`. If the gap is closed, update its row in `Context/Candidate_Profile.md`.
