# Interview Prep Template

<div align="center">

**Turn your AI coding agent into a ruthless interviewer, a patient tutor and a careful researcher for one company's interview loop.**

Every mock, grade and lesson lives in files, so each session picks up where the last one left off, and so does your next job search.

[![Use this template](https://img.shields.io/badge/use%20this-template-2ea44f?logo=github)](https://github.com/asclkose/InterviewPrepTemplate/generate)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)
![No dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
![Works with Claude Code and Codex](https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20any%20AGENTS.md%20agent-6f42c1)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[Quick start](#quick-start) · [How it works](#how-it-works) · [What's inside](#whats-inside) · [The library](#the-library) · [The playbook](PLAYBOOK.md)

</div>

---

## Why this exists

Interview prep with an AI is usually a pile of chats. The good mock from Tuesday is gone by Friday, the feedback never turns into a plan, and the story you told so well last month has quietly picked up details that never happened.

This template makes the prep a **repo** instead:

| Without it | With it |
| :--- | :--- |
| A friendly chatbot that says "great answer" | A **Senior-bar interviewer** that attacks vague architecture ("a service handles it") and grades from the transcript, the code it ran and the git log |
| You peek at the answer by accident | **Spoiler-separated problems**: the prompt file is what an interviewer would say; the answer key only the agent reads |
| Forty topics and ten days | A **ranked roadmap** with a capacity check: fix the gaps mocks exposed first, then what this company actually asks, then what transfers |
| Behavioral stories that drift | **Fact-locked stories**: every sentence traces to your own words, anything else is marked `[CONFIRM]`, and there's a never-say list |
| Hand-renaming folders and guessing how long you studied | **`bin/prep`** does the chores, and every turn carries a real timestamp |
| Starting from zero at the next company | A **reusable library** of 12 problems and the foundations behind them, plus a harvest step that feeds lessons back in |

> [!NOTE]
> It was distilled from one complete final-round prep (system design, AI-assisted coding, behavioral and a hiring-manager chat), including the parts that went wrong. [PLAYBOOK.md](PLAYBOOK.md) lists what happened and which rule each mistake became.

## Quick start

```bash
# 1. Make your own private copy for one company, then clone it
gh repo create AcmeInterviewPrep --private --template asclkose/InterviewPrepTemplate --clone
cd AcmeInterviewPrep

# 2. Fill in the company, role, level and date of the final round
bin/prep init --company "Acme" --role "Senior Software Engineer" --level L5 --target 2026-12-01
```

3. Paste the recruiter's email into `Context/Interview_Guide.md`, then tell your agent:

   > Run `playbooks/01_intake.md`, then `02_research.md`, then `03_roadmap.md`.

4. Work the roadmap's Tier 1, one session at a time: *"Start Topic 2.6."* The persona at the bottom of each topic file tells the agent how to behave.

> [!TIP]
> Keep one private repo per company. Your stories and weak-spot ledger carry over; the company-specific material stays where it belongs.

## How it works

```mermaid
flowchart LR
    A[Intake<br/><sub>recruiter emails and calls</sub>] --> B[Research<br/><sub>reported questions, company docs</sub>]
    B --> C[Roadmap<br/><sub>ranked tiers, capacity check</sub>]
    C --> D[Mock<br/><sub>in the document, timestamped</sub>]
    D -->|gap found| E[Deep dive]
    E --> C
    D --> F[Final week<br/><sub>cheat sheets, clean environment</sub>]
    F --> G[Debrief<br/><sub>within the hour</sub>]
    G -->|harvest| H[(Library)]
    H --> C
```

Four loops around one repo:

1. **Intake and research** turn the company's own words and real candidate reports into a ranked roadmap.
2. **Mocks happen inside the topic file.** The agent writes its turns under headings like `### 🗣️ Interviewer`, stamps each one, and grades with the same blocks every time.
3. **Every gap becomes a deep dive**, and the gap goes to the top of the roadmap.
4. **Stories are mined once, fact-locked, and re-mapped** to each company's values.

Each phase has a runbook the agent follows, from `playbooks/00_bootstrap.md` to `09_debrief_and_harvest.md`.

## What's inside

```text
.agents/AGENTS.md        Rules every agent follows (CLAUDE.md imports it)
00_Roadmap.md            Ranked topics per module, tiers, progress
ACTIVITY_LOG.md          One row per session: start, end, duration, notes
PLAYBOOK.md              The process, what's manual vs automated, and the lessons behind each rule
Context/                 Interview guide, recruiter notes, research, reported questions, your profile
Module_1_Coding/         Round rubric and coding topics
Module_2_System_Design/  Round rubric and design topics
Module_3_Behavioral/     Values matrix, hiring-manager chat, story bank, fact-locked super file
Debriefs/                One file per real round
Library/                 Company-agnostic foundations and 12 importable problems
templates/               13 formats: problems, answer keys, grading, deep dives, debriefs, cheat sheets
playbooks/               Agent runbooks 00 to 09, one per phase
bin/prep                 The CLI for the chores
```

## The library

Material that carries from one company to the next. Import a problem with one command; it lands in the right module with its answer key beside it.

<details open>
<summary><b>System design</b>: 10 problems and 6 foundation docs</summary>

| Problem | Style |
| :--- | :--- |
| URL Shortener | Warm-up |
| Twitter / News Feed | Classic |
| Google Search | Classic |
| Chat / Messaging | Classic, real-time |
| File Storage and Sync | Classic |
| Ticket Booking | Scarce inventory |
| Distributed Job Scheduler | Infrastructure |
| Payment System and Ledger | Fintech classic |
| Credit Inquiry System | Three-part, interviewer-driven |
| ChatGPT (multi-turn conversational AI) | AI-era, with a rate-limits and quotas deep dive |

Foundations: a sample rubric, a 60-minute interview playbook with a /20 scorecard, a technology-choices guide ("why this, not that"), the scale → reliability → security passes, back-of-envelope estimation, and a one-screen cheat sheet.

</details>

<details>
<summary><b>AI-assisted coding</b>: 2 multi-milestone problems and a fluency playbook</summary>

- **Cost-based rate limiter with a queue**: four milestones, each one breaking a naive AI implementation.
- **Job pipeline and makespan**: phone-screen sized, in the milestone format.
- **AI fluency playbook**: prompt templates, the mistakes AI tools make most, and a checklist for rounds that ban custom setups.
- A sample rubric and a worked walkthrough of a strong session.

</details>

<details>
<summary><b>Behavioral</b>: formats, a question bank and a hiring-manager kit</summary>

- STAR plus the Box beat (*"The obvious move was X. I did Y instead, because Z."*), with a headline first and timings for each beat.
- A question bank mapped to universal value categories, so one story set re-maps to any company.
- A kit for the hiring-manager chat, which often runs half and half.
- Talking points for "how do you use AI?"

</details>

## `bin/prep`

Python 3.9+, standard library only.

| Command | What it does |
| :--- | :--- |
| `prep init --company C --role R [--level L] [--target DATE]` | Fills the company placeholders and writes `.agents/prep.json` |
| `prep new-topic --module 2 --id 2.6 --name URL_Shortener --from-library System_Design/Problems/URL_Shortener` | Imports a library problem and adds it to the roadmap |
| `prep new-topic --module 1 --id 1.3 --name Rule_Engine --type coding` | Creates a topic from a template (`coding`, `coding-dsa`, `sd`, `sd-multipart`, `behavioral`, `deep-dive`) |
| `prep status 2.6 --set IP\|C\|none [--rank NN]` | Renames the folder, repoints every reference, ticks the roadmap |
| `prep progress [--write]` | Counts progress overall, per module and per tier |
| `prep stamp <file> [--start\|--resume]` | Prints the next turn stamp, e.g. `[2:07 PM · +15m · 15m total]` |
| `prep env <path>` | Creates the empty interview-day project (git and a venv) that AI-assisted rounds require |

Exit codes: `0` ok, `2` usage, `3` not found, `4` conflict. Tests: `python3 -m unittest discover -s tests`.

## Conventions

- Placeholders in double braces are filled by `bin/prep`; `<description>` placeholders are filled by you or the agent.
- Prompt files are spoiler-free. `*_Reference.md` and `*_Interviewer_Notes.md` are for the agent.
- Status: ✅ done · 🟡 in progress · ⚪ not started · 📖 reference.
- `Library/`, `templates/` and `playbooks/` stay company-agnostic inside a prep repo, so improvements can be harvested back.

> [!IMPORTANT]
> If a real round bans custom rules, skills or MCP servers, never load this repo or its rules into the interview tool. `bin/prep env` and the clean-profile checklist in `Library/AI_Coding/1.6_AI_Fluency_Playbook.md` §6 set up a clean environment.

## License

[MIT](LICENSE).
