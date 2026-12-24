# 05 · Deep Dive on a Gap (Universal Learning Loop)

**When:** the user says "I don't know X," or a mock shows a gap that's bigger than a one-line fix (last time: thread safety mid-coding-mock; GPU admission control and quota implementation after a design mock).

## Steps
1. **Pause the parent mock** (stamp it, note "paused, spawned <id>") rather than teaching inside it.
2. `bin/prep new-topic --module <n> --id <parent>.1 --name <Gap_Name> --type deep-dive --parent <parent id>` (puts it in the parent's folder and indents it under the parent in the roadmap). Then `bin/prep stamp <file> --start`.
3. Run the loop in the file, in order:
   1. **Diagnostic quiz** → a written baseline (known / misconceptions / gaps).
   2. **Foundations**, only what the quiz showed is missing, tied to tech the user knows, then a checkpoint.
   3. **Hands-on execution:** the user produces the evidence (a failing stress test, a measured number, a worked design).
   4. **Iterative quiz**, interview-style.
4. End with 3 "interview lines" the user can say in the room.
5. Update the weak-spot ledger row (improving / closed), `ACTIVITY_LOG.md`, `bin/prep progress --write`, commit. Resume the parent mock with `--resume`.

**Done when:** the user answers the iterative quiz without notes, and the parent topic can continue.
