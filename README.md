# Interview Prep Template

A repo template for preparing for one company's software-engineering interview loop with an AI agent as interviewer, tutor, and researcher. Make one private repo per company from it.

**Read `PLAYBOOK.md` first.** It covers the process, what's manual vs automated, and the lessons behind each rule.

## Quickstart
```bash
# 1. Create <Company>InterviewPrep from this template (GitHub "Use this template", private), then clone it.
gh repo create StripeInterviewPrep --private --template asclkose/InterviewPrepTemplate --clone
cd StripeInterviewPrep

# 2. Fill the company placeholders.
bin/prep init --company "Stripe" --role "Senior Software Engineer" --level L5 --target 2026-12-01

# 3. Paste the recruiter email into Context/Interview_Guide.md (or Context/raw/), then tell your agent:
#    "Run playbooks/01_intake.md, then 02_research.md, then 03_roadmap.md."
```
Then work the roadmap's Tier 1, one mock per session: *"Start Topic 2.6"*. The persona at the bottom of each topic file tells the agent how to behave.

## Layout
```
.agents/AGENTS.md     Rules every agent follows (CLAUDE.md imports it). prep.json is written by `prep init`.
00_Roadmap.md         Ranked topics per module (tiers, status emoji, progress block)
ACTIVITY_LOG.md       One row per session: start, end, duration, notes
PLAYBOOK.md           The process, manual vs automated, lessons
Context/              Intake: interview guide, recruiter notes, research, reported questions, candidate profile, raw/
Module_1_Coding/      1.0 round rubric + coding topics       (folders: <rank>-<status>-<id>_<Name>/)
Module_2_System_Design/ 2.0 round rubric + design topics
Module_3_Behavioral/  3.0 values matrix, 3.1 HM chat, drills, Stories/ (INDEX, super file, raw sources)
Debriefs/             One file per real round, written within the hour
Library/              Company-agnostic foundations + 12 importable problems (see Library/README.md)
templates/            Topic, grading, context-pack, cheat-sheet, debrief, story-analysis templates
playbooks/            Agent runbooks 00–09, one per phase
bin/prep              CLI for the chores (below)
tests/                `python3 -m unittest discover -s tests`
```

## `bin/prep` (Python 3.9+, stdlib only)
| Command | Does |
| :--- | :--- |
| `prep init --company C --role R [--level L] [--target DATE]` | Writes `.agents/prep.json`, fills `{{COMPANY}}`-style placeholders outside `Library/`, `templates/`, `playbooks/` |
| `prep new-topic --module 2 --id 2.6 --name URL_Shortener --from-library System_Design/Problems/URL_Shortener` | Imports a Library problem as `Module_2_System_Design/NN-2.6_URL_Shortener/` and adds it to the roadmap |
| `prep new-topic --module 1 --id 1.3 --name Rule_Engine --type coding` | Creates a topic from a template (`coding`, `coding-dsa`, `sd`, `sd-multipart`, `behavioral`, `deep-dive`; `--parent <id>` nests a deep dive) |
| `prep status 2.6 --set IP\|C\|none [--rank NN]` | Renames the folder (`NN-IP-2.6_…`), repoints every reference, syncs the roadmap checkbox and emoji |
| `prep progress [--write]` | Counts roadmap topics overall / per module / per tier; `--write` updates the progress block |
| `prep stamp <file> [--start\|--resume] [--now "2:07 PM"]` | Prints the next turn stamp `[2:07 PM · +15m · 15m total]` |
| `prep env <path> [--no-install]` | Creates the empty interview-day project: git repo + `.venv` (+ pytest), ignores in `.git/info/exclude` |

Exit codes: `0` ok, `2` usage, `3` not found / precondition missing, `4` conflict.

## Conventions
- `{{UPPER}}` placeholders are filled by `bin/prep`; `<description>` placeholders are filled by you or the agent.
- Prompt files are spoiler-free; `_Reference.md` / `_Interviewer_Notes.md` are for the agent.
- Status: ✅ done · 🟡 in progress · ⚪ not started · 📖 reference (not counted in progress).
- `Library/`, `templates/`, `playbooks/` stay company-agnostic inside a prep repo, so improvements can be harvested back (`playbooks/09_debrief_and_harvest.md`).
