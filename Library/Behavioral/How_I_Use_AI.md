# "How Do You Use AI?": Answer Structure

> **Library doc.** A standard behavioral question in AI-era loops, and it primes how AI-assisted coding interviewers read you. Draft your own answer in a company topic file; this is the skeleton.

## What They're Probing
1. Do you use AI **seriously** (not dabbling)?
2. Do you stay **accountable for correctness** (verification, not trust)?
3. Do you know **where it fails** and **where not to use it**?
4. Can you **scale good practice** to a team?

## Answer Structure (~2 min, then they'll dig)
1. **Philosophy (1 sentence):** *"I treat AI like a fast junior engineer I'm directing. I own the design and the correctness; it does the typing and the first draft."*
2. **Concrete workflow:** spec/contract first → narrow, milestone-scoped prompts → tests with expected values I define → review every diff → I diagnose failures and direct the fix. (Mirrors `Library/AI_Coding/1.6_AI_Fluency_Playbook.md` §2.)
3. **A specific example with numbers:** one feature or fix where AI changed the speed or quality, and the bug you caught that the AI introduced.
4. **Guardrails you've built:** persistent context for agents, named workflows with verification gates, "reproduce before you fix," adversarial review in a fresh context. Specific mechanisms you built beat generic claims.
5. **Where you don't use it / risks:** security-sensitive code without line-by-line review; anything you can't verify; never pasting customer data, PII, or secrets into tools; licensing/provenance; regressions from "helpful" refactors.
6. **Team level (if applicable):** shared prompt patterns, required tests, review norms, measuring defect rates rather than just speed.

## Likely Follow-Ups (prepare 1–2 sentences each)
- "How do you verify AI-generated code?"
- "Give me an example where the AI was confidently wrong."
- "Has AI made you faster? By how much, and how do you know?"
- "How would you roll out AI tools across a team without quality dropping?"
- "What's the risk of engineers losing skills?"
- "What AI features have you *built* (not just used)? How did you evaluate them?" (offline vs online metrics, dataset sources, automation)
- "Is vector similarity search sufficient for retrieval, or do you need more?" (hybrid lexical + vector, re-ranking, metadata filters, evaluation sets)

## ⚠️ Don't Confuse the Rounds
Your custom agent setup is great **material** for this answer, but it's usually **banned in an AI-assisted coding round** (no custom rules, skills, MCPs, or plug-ins). See `Library/AI_Coding/1.6_AI_Fluency_Playbook.md` §6.
