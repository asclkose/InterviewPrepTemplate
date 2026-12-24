# Behavioral Answer Format: STAR + the Box (2–3 minutes)

> **Library doc.** Company-agnostic. Grading criteria change per company (their values); the answer mechanics don't. Map the company's values to stories in `Module_3_Behavioral/3.0_Story_Bank_and_Values_Matrix.md`.

## 1. The Shape of Every Answer

| Beat | Time | Content |
| :--- | :--- | :--- |
| **Headline** | ~5 s | One sentence that answers the question. For failure questions, the damage with a number. |
| **S**ituation | ~15 s | Team, system, why it mattered. One sentence of technical context. |
| **T**ask | ~15 s | What *you* owned and what was at stake, **with a number**. |
| **A**ction | ~60–90 s | Your decisions, in **"I"**, with the alternatives you considered. **Include the Box beat:** *"The obvious move was X. I did Y instead, because Z."* |
| **R**esult | ~15–20 s | Numbers: latency, revenue, incidents, hours saved, adoption. |
| **Reflection** | ~10 s | What you'd do differently, or the permanent change it caused. |

**Stop at ~2.5 minutes** and let them dig. Have **two layers of technical depth** ready for every claim. "We changed the model" is never enough; know what changed, why, and how you measured it.

## 2. The Box Beat ("Outside the Box," 6 steps)

Interviewers repeatedly say they look for "something where you thought outside the box." Drop this beat into any story:

1. **The conventional path:** what everyone expected you to do. *"The standard fix was to revert the release."*
2. **Why it wasn't good enough**, with evidence. *"The flag couldn't be removed without a full deploy cycle, and every hour cost us X."*
3. **The reframe:** the different question you asked. *"Instead of 'how do we remove the feature,' I asked 'how do we make it harmless right now?'"*
4. **How you de-risked it.** This separates creativity from recklessness. *"I validated on a sample of N first and had a rollback ready."*
5. **The outcome, with numbers.**
6. **What it changed afterward:** a pattern, tool, or process others adopted.

**Instant downgrades:**
- "Outside the box" that's really "worked harder" or "worked weekends."
- Novelty with no impact ("I used a cool new framework").
- A lone-genius story where you bypassed the team.
- No de-risking beat. That reads as reckless, not creative.

## 3. Failure Stories ("Embrace Reality")

- **State the damage plainly, with numbers, in the first sentence.** *"I shipped a migration script that corrupted 6% of records and caused 2 hours of downtime."*
- Don't soften it into "a learning experience." Interviewers penalize candidates who avoid naming the cost.
- Spend the rest on the **rapid fix** you engineered and the **structural change** that keeps it from recurring.
- Name the cost of your choices before they ask.

## 4. Feedback, Conflict, Mentorship: Strong vs Weak

| Question | Strong | Weak (downgrade) |
| :--- | :--- | :--- |
| **Feedback received** | Real feedback that stung, what you did with it, and **evidence you changed** (a later outcome, someone noticing) | A humblebrag ("I care too much"); feedback you ignored; no evidence of change |
| **Feedback given** | Specific, timely, private, about behavior and impact rather than personality; what *they* did next; the relationship afterward | Vague ("I told them to communicate better"); escalating to a manager before talking to the person |
| **Conflict** | A technical disagreement made objective with **data, a prototype, or explicit tradeoff criteria**; you could have been wrong; you committed once it was decided | "I convinced them I was right"; a personality clash with no resolution |
| **Mentorship** | A specific person, a start point → an end point, *your* mechanism (pairing, reviews, scoped ownership), their measurable growth | "I answer questions in Slack"; no named outcome |
| **Mistakes** | Concrete, owned, with the structural change you now apply | "In hindsight I'd have communicated more" |

**Structures:**
- **Feedback received:** the feedback (quote it) → your first reaction (be honest) → what you realized → what you changed → evidence it worked.
- **Feedback given:** what you observed (impact) → how you delivered it → their response → follow-up → outcome.
- **Conflict:** both positions, stated fairly → how you made it objective → the decision → disagree-and-commit if you lost → the result.
- **Mentorship:** who they were and where they started → the gap → your mechanism → milestones → where they are now.

## 5. Delivery Rules

1. **Headline first.** Never open with "Yeah, so…" or "That's a good question."
2. **"I" for your actions, "we" for team outcomes.** State credit boundaries ("a teammate owned the scoring step").
3. **One number per story, said the same way every time.** Lock it in the super file.
4. **Say the Box beat out loud.**
5. **Gloss internal jargon in three words** ("our internal Spark platform"). Save depth for follow-ups.
6. **End on the one-line reflection.** Don't trail off.

## 6. The Never-Say List (build one per person; categories carry over)

Every story bank needs an explicit never-say list. The categories that came up in practice:

| Category | Example of what goes here |
| :--- | :--- |
| **AI-invented claims** | Details an AI practice partner added that never happened |
| **Your own earlier misstatements** | Wrong numbers from old practice runs that are likely to slip out |
| **Confidential details** | People's names, account/change IDs, ARNs, URLs, internal system names, unreleased products |
| **Old, contradicted versions** | Superseded numbers or framings of the same story |
| **Privacy/compliance admissions** | Anything that sounds like mishandled customer data |
| **Attitude and internal process** | Dismissive remarks; internal approval chains |
| **Self-undermining openers** | "I'm pretty conflict-averse," "I don't claim to be better than…" |
| **Internal names presented as public** | Say what it *is* instead of its internal name |
| **Personal details** | Salary, unrelated personal matters |
| **Jokes from practice** | Anything that only works with a friend |
| **Consent-risky stories** | Stories where "was that OK to do?" has no clean answer |

## 7. Coverage Check (before any behavioral round)
- [ ] Every company value has **≥2** stories.
- [ ] Every story has a **headline number** (or an honest proxy: "cut review time from ~2 days to same-day").
- [ ] Every story has a written **Box beat**.
- [ ] At least **one failure story** that opens with the damage stated plainly.
- [ ] At least **one story where you changed your mind** (data beat your opinion).
- [ ] Each story told aloud in **≤ 2.5 min** (time it).
- [ ] For each story, you can go **two layers deeper** technically.
- [ ] Every sentence traces to your own words, notes, or answers; anything unconfirmed is marked `[CONFIRM]`.
