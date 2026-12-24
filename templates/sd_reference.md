# Topic {{ID}} Reference: {{TITLE}}

> ⚠️ **SPOILERS.** Attempt `{{ID}}_{{NAME}}.md` and self-grade first.
> Mark any fact you're not sure of with **(verify)**; hedge it in the room ("I believe…, I'd check").

---

## Part A: Interviewer-Only Notes

### Answers to clarifying questions (reveal only when asked)
| Question | Answer |
| :--- | :--- |
| Scale? | <DAU / QPS / data volume> |
| Read:write ratio? | <ratio> |
| Latency? | <p99 target per path> |
| Availability? | <per path; why> |
| Consistency? | <per data type> |
| <problem-specific scope question> | <answer> |

### Chaos constraints (inject in order)
1. **<scale twist>:** <scenario>. *Looking for:* <the move>.
2. **<failure twist>:** <scenario>. *Looking for:* <the move>.
3. **<security / abuse twist>:** <scenario>. *Looking for:* <the move>.
4. **<consistency / region twist>:** <scenario>. *Looking for:* <the move>.

### Immediate challenges (push back as soon as you hear these)
- "<a vague or wrong claim candidates make>" → "<the challenge to ask>"

### Grading signals
- **Strong:** <asks scale first; names the core tradeoff with numbers; runs all three passes unprompted; …>
- **Weak:** <the classic wrong design; synchronous work on the hot path; no abuse story; …>

---

## Part B: Gold-Standard Walkthrough

### 1. Requirements
- **Functional:** <3–5>
- **Non-functional:** <with numbers>
- **Out of scope:** <list>

### 2. Estimates
- <reads/s, writes/s, storage/yr> ⇒ **<the conclusion the numbers force>**

### 3. API
```
<METHOD /path>  { request }  → response   (Idempotency-Key on any create a retry would duplicate)
```

### 4. Data Model
**`<table>`** (<store>, partition key `<k>`, sort key `<s>`): <columns>. Serves: <read pattern>.

### 5. High-Level Design
<boxes left to right; walk one request>

### 6. Deep Dive: <the problem's actual hard part>
<2–3 options with tradeoffs → commit>

### 7. Scalability Pass
### 8. Reliability Pass
### 9. Security Pass
### 10. Tradeoffs Summary
| Decision | Chose | Over | Because |
| :--- | :--- | :--- | :--- |

### 11. Wrap Script
> "<top risks, what I'd build next, the main tradeoff>"

### 12. Common Traps
- <trap → fix>

---

## Part C: Follow-Up Q&A (optional)
- **Q:** <likely probe> **A:** <answer>

## Part D: How {{COMPANY}} Actually Does It (optional; cite sources)
- <only facts from the company's public docs/blog, each with a link; mark inference as inference>
