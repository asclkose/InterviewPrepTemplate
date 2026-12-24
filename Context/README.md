# Context: Intake Checklist

Everything the prep is built on lands here first. Raw pastes go in `raw/` (one file per source, named `<source>_<date>.md`); the agent normalizes them into the files below. Keep raw text verbatim. It's the evidence the normalized files cite.

| File | What goes in it | Who gets it | How |
| :--- | :--- | :--- | :--- |
| `Interview_Guide.md` | The company's own description of each round: format, length, tool, rules, rubric | **You** paste the recruiter emails / prep page; or the agent pulls them from your mail if a mail connector is available and you allow it | `playbooks/01_intake.md` |
| `Recruiter_Notes.md` | Verbatim notes from every recruiter call, plus "what changes" per round | **You** (typed during/after the call) | `playbooks/01_intake.md` |
| `Company_Research.md` | Products, engineering blog and stack, values (verbatim), recent news, team scope from job postings; every fact with a link and date | **Agent** (web research) | `playbooks/02_research.md` |
| `Reported_Questions.md` | Normalized bank of questions reported from real loops at this company, with date, round, level, source, frequency | **You** paste forum posts the agent can't reach (login-walled: 1point3acres, Glassdoor, Blind); **agent** searches public sources and normalizes everything | `playbooks/02_research.md` |
| `Candidate_Profile.md` | Your background, strengths, weak-spot ledger, mock record | **Agent** maintains it after every graded mock; **you** fill the background once (carry it over from your last prep) | `templates/grading.md` §After any grade |
| `raw/` | Unedited pastes: emails, forum posts, AI research output, company prep PDFs | **You** | drop files in |

## Questions to Ask the Recruiter (as soon as possible)
- [ ] The round list, order, and length; which are on the same day.
- [ ] For each round: the tool (CoderPad, HackerRank, a shared doc, own IDE), the language, and whether AI tools are **allowed, required, or banned**.
- [ ] **Which team each interviewer is on**, especially the hiring manager / EM. Tailored questions need this; it's easy to get early and painful to learn late.
- [ ] Is system design classic (Twitter, Search) or domain-specific? Coding: algorithmic, practical/milestone, or debugging?
- [ ] Any prep material the company publishes (guides, videos, PDFs) → save to `raw/`.
- [ ] Level being considered, and what distinguishes it in their rubric.
