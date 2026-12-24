# Grading Blocks (paste at the end of a mock)

Interviewer personas append one of these blocks when a mock ends. Grade from the **transcript and the repo**, not from memory. Verify the code independently (run it; differential or property checks) before crediting correctness.

---

## Coding (AI-assisted or classic)

### 📊 Final Grade: Topic <ID> (mock, <N> min active)
**Overall: <Strong hire / Leaning hire / Borderline / Leaning no hire> at the <level> bar.** <one sentence: what decided it>

| Pillar (from `Module_1_Coding/1.0_Round_Format_and_Rubric.md`) | Grade | Why (evidence from the transcript) |
| :--- | :--- | :--- |
| <e.g. AI tool usage> | | |
| <e.g. Reasoning & validation> | | |
| <e.g. Incremental problem solving> | | |
| <e.g. Communication> | | |

**Transcript checklist (AI-assisted; `Library/AI_Coding/1.6_AI_Fluency_Playbook.md` §7):** plan before the first prompt · prompts named structures/constraints · user stated expected values · rejected/redirected output with a reason · diagnosed failures before asking for a fix · no "what next?" · typed no code · earlier tests still pass · asked the interviewer about ≥1 ambiguity per milestone.

**Pacing vs the 2x mock budget:** <phase: actual vs budget>

**Top 3 fixes before the next rep:**
1.
2.
3.

---

## System Design

### 📊 Final Grade: Topic <ID>
**Overall: <...> at the <level> bar.** <one sentence>

| Pillar (from `Module_2_System_Design/2.0_Round_Format_and_Rubric.md`) | Grade | Why |
| :--- | :--- | :--- |
| 1. Problem Decomposition | | |
| 2. Data Modeling & APIs | | |
| 3. Tradeoffs & Edge Cases | | |
| 4. Scalability & Reliability | | |
| 5. Communication Under Uncertainty | | |

**`2.0a` scorecard: <n> / 20** *(previous mock: <n>/20; target ≥16)*
| Item | Score (0 missed · 1 prompted · 2 unprompted) | Note |
| :--- | :--- | :--- |
| Asked scale + scoped before drawing | | |
| Estimates drove a decision | | |
| API + data model with keys/access patterns | | |
| V0 end to end, walked a request | | |
| Deep dive on the hard part | | |
| Scalability pass | | |
| Reliability pass | | |
| Security pass | | |
| ≥2 options before ≥3 key choices | | |
| Wrap | | |

**Progress vs the last mock:** <what improved, with evidence>

**Top 3 misses:** (each with a concrete drill)
1.
2.
3.

**Next steps:** read the reference Part B and compare with the last diagram; write your 3 biggest misses at the bottom of the topic file.

---

## Behavioral (per answer)

| Value demonstrated | Score 1–5 | Evidence / what's missing |
| :--- | :--- | :--- |
| | | |

Flags: missing number · "we" not "I" · softened failure · no Box beat · over 2.5 min · never-say hit · unconfirmed fact.

---

## After any grade
1. Add or update rows in `Context/Candidate_Profile.md` → Weak-Spot Ledger (spot, evidence with file + date, drill, status).
2. `bin/prep status <ID> --set C` (or `--set IP` if it continues), then `bin/prep progress --write`.
3. One row in `ACTIVITY_LOG.md` with start, end, active duration (the last stamp's total), grade, and top misses.
