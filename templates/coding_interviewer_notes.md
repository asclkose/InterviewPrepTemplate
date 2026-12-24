# Topic {{ID}} Interviewer Notes: {{TITLE}}

> ⚠️ **SPOILERS / INTERVIEWER ONLY.** Every expected value below must be verified by running code before a mock uses it.

---

## Milestone 1: <short name>
**Clarifications (answer only if asked):**
| Question | Answer |
| :--- | :--- |
| <ambiguity the example can't resolve> | **<answer>** *(why a user who doesn't ask won't learn it from the examples)* |
| <invalid input: zero / negative / too large / wrong type?> | <reject with which error> |

**Expected values:**
| Sequence / input | Output |
| :--- | :--- |
| <the spec example> | <given> |
| <boundary case> | <value> |
| <the trap case (fails on the likely AI bug)> | <value> |

**AI traps:** ⭐ <the most likely wrong behavior and the input that exposes it>; <second trap>.

---

## Milestone 2: <short name>
**Spec (as the interviewer will say it):** <text + example>

**Correct model:** <one paragraph>

**Property test the user should propose:** <e.g. with parameter = 1, M2 must behave exactly like M1 (differential test against the frozen M1 class on random inputs)>

**AI traps:** ⭐ <off-by-one / regression of M1 behavior / complexity blow-up>

---

## Milestone 3: <short name>
**Prompt to give:** "<production-pressure twist: memory, throughput, concurrency, bad data>"

**Clarify-able options (good answers name ≥2 and pick one with the interviewer):**
1. <option, tradeoff>
2. <option, tradeoff>

**Expected checks:** <counts / differential test vs the previous milestone>

**AI traps:** <the tool "optimizes" by silently changing semantics>

---

## Grading Signals
- **Tool usage:** milestone-scoped prompts; rules pinned in the prompt text; asked for a differential test; reverted bad diffs instead of piling fixes on top.
- **Critical thinking:** raised the ambiguity before prompting; computed expected values themselves; kept earlier implementations as oracles; reasoned about scale and failure.

---

## Ideal Prompt Sequence (write after the first mock)
*`C:` = say out loud. `P:` = type into the tool. About 4 prompts per milestone.*
- P: `<session conventions: language, files, never edit a test to make it pass, short replies, nothing beyond the named milestone>`
- C: "<restate + the clarifying questions>"
- P (plan mode): `<milestone spec + every pinned rule + 'propose N tests as a table; don't code'>`
- C: "<check 2 rows by hand>"
- P: `<implement with the agreed structure; tests; nothing beyond this milestone>`
- C: "<prediction>" → `! <run tests>` → `! git commit -am "M1: ..."`
