# 00 · Bootstrap a New Company Prep

**When:** you have a recruiter conversation scheduled or a loop invite. **Time:** ~10 min.

## Steps
1. **Create the repo from the template** (private): on GitHub, *Use this template* → `<Company>InterviewPrep`, private. Or, with the GitHub CLI: `gh repo create <Company>InterviewPrep --private --template asclkose/InterviewPrepTemplate --clone`.
2. **Initialize:** `bin/prep init --company "<Company>" --role "<Role>" --level "<Level>" --target <YYYY-MM-DD>` (target can be added later with `--force`).
3. **Carry over your personal assets** from the last prep (they're not in the template because they're yours, not generic):
   - `Context/Candidate_Profile.md`: copy §1 Background, §2 Strengths, §5 How You Like to Learn, and the **open** rows of the weak-spot ledger.
   - Your last `00_SUPER_FILE.md` → `Module_3_Behavioral/Stories/raw/previous_super_file.md`, listed as trust rank 1 in `Stories/INDEX.md`.
4. **Log it:** first row in `ACTIVITY_LOG.md` ("Bootstrap (agent-built)").
5. **Commit and push.** From here on, commit after every session.

**Done when:** `.agents/prep.json` exists, `00_Roadmap.md` and `.agents/AGENTS.md` name the company, and the repo is pushed. (`Library/`, `templates/`, `playbooks/`, `README.md`, and `PLAYBOOK.md` keep their `{{PLACEHOLDERS}}` on purpose: they stay generic so improvements can be harvested back.)

**Next:** `01_intake.md`.
