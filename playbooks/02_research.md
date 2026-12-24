# 02 · Research: What the Company Actually Asks

**When:** after intake; refresh weekly while the loop is active. **Time:** 30–60 min agent work + your pasting.

Public forum reports of real loops are usually the most useful input: they show which design questions come up most, which coding problems recur, and how the milestones escalate. AI "deep research" summaries were useful leads but mixed verified details with invented ones.

## A. Reported Questions → `Context/Reported_Questions.md`
1. **You paste** what the agent can't reach: login-walled forums (1point3acres, Glassdoor, Blind), private Discords, friends' notes. One file per source in `Context/raw/`, keeping dates and round names. Mark ones you've already practiced as `ATTEMPTED`.
2. **The agent searches** public sources: LeetCode Discuss company tags, Reddit, public Glassdoor/Blind snippets, interview-question GitHub repos, YouTube mock walkthroughs, the company's own careers/engineering pages.
3. **AI research output** (Gemini/ChatGPT/Perplexity) goes to `raw/ai_research_<tool>_<date>.md`. Treat every claim without a first-hand source as **UNVERIFIED** in §4 Trust Notes.
4. **Normalize:** one row per question per loop (date, level, round, short problem, format notes, source with line ref). Recompute §2 frequency. Note process details (round order, tools, interviewer behavior) in §3.

## B. Company → `Context/Company_Research.md`
1. Products and what each implies technically; engineering blog, case studies, conference talks → stack and deploy path.
2. Values verbatim → universal categories (`Library/Behavioral/Question_Bank_and_Values_Crosswalk.md` §2).
3. Last 12 months of launches, regulation, and market shifts (each one a candidate EM question).
4. Team scope from job postings (once teams are known).
5. Domain traps for the coding round (§6), modeled on the fintech table in `Library/AI_Coding/1.0_…`.
6. **Every fact gets a link and a retrieval date.** Label inference as inference.

## Rules
- Never merge reports from different loops; frequency is the ranking signal.
- Never copy confidential material (internal docs, NDA'd questions someone shouldn't have shared) into the repo.

**Done when:** the question bank has every pasted report normalized with sources, the frequency table is current, and the research file has products, values crosswalk, news, and domain traps, all sourced.

**Next:** `03_roadmap.md`.
