"""Tests for bin/prep. Each test runs the CLI against a fresh copy of the template.

Run: python3 -m unittest discover -s tests
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
KNOWN = {"ID", "NAME", "TITLE", "COMPANY", "ROLE", "LEVEL", "START_DATE", "TARGET_DATE"}
INIT_KEYS = {"COMPANY", "ROLE", "LEVEL", "START_DATE", "TARGET_DATE"}
PLACEHOLDER = re.compile(r"\{\{([A-Z_]+)\}\}")


def library_problems():
    out = []
    for area in ("System_Design", "AI_Coding"):
        base = os.path.join(REPO, "Library", area, "Problems")
        out += ["%s/Problems/%s" % (area, d) for d in sorted(os.listdir(base))]
    return out


class PrepTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="prep-test-")
        self.root = os.path.join(self.tmp, "repo")
        shutil.copytree(REPO, self.root, ignore=shutil.ignore_patterns(".git", "__pycache__", ".DS_Store"))
        os.remove(os.path.join(self.root, ".agents", "prep.json")) if os.path.exists(
            os.path.join(self.root, ".agents", "prep.json")) else None

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def prep(self, *args, exe=None):
        cmd = [sys.executable, exe or os.path.join(self.root, "bin", "prep")] + list(args)
        return subprocess.run(cmd, capture_output=True, text=True, cwd=self.root)

    def ok(self, *args):
        r = self.prep(*args)
        self.assertEqual(r.returncode, 0, "prep %s failed:\n%s%s" % (" ".join(args), r.stdout, r.stderr))
        return r.stdout

    def init(self):
        self.ok("init", "--company", "Acme", "--role", "Senior Engineer", "--level", "L5", "--target", "2026-12-01")

    def path(self, *parts):
        return os.path.join(self.root, *parts)

    def read(self, *parts):
        with open(self.path(*parts), encoding="utf-8") as f:
            return f.read()

    def all_text(self, skip=("Library", "templates", "playbooks", ".git", "tests", "bin")):
        for d, dirs, files in os.walk(self.root):
            dirs[:] = [x for x in dirs if x not in skip]
            for name in files:
                if name.endswith((".md", ".txt", ".json", ".py")):
                    p = os.path.join(d, name)
                    with open(p, encoding="utf-8") as f:
                        yield p, f.read()

    def topic_dir(self, module, topic_id):
        mdir = self.path(module)
        hits = [d for d in os.listdir(mdir) if re.match(r"^\d{2}-(?:(IP|C)-)?%s_" % re.escape(topic_id), d)]
        self.assertEqual(len(hits), 1, hits)
        return os.path.join(mdir, hits[0])


class TemplateIntegrity(unittest.TestCase):
    """Property: no placeholder can survive an import, because every placeholder is one prep knows."""

    def test_every_placeholder_is_known(self):
        # Only files prep fills; the docs (README, PLAYBOOK, playbooks/) mention placeholders by name.
        for d, dirs, files in os.walk(REPO):
            dirs[:] = [x for x in dirs if x not in (".git", "playbooks", "tests", "bin")]
            for name in files:
                if d == REPO and name in ("README.md", "PLAYBOOK.md"):
                    continue
                if name.endswith(".md"):
                    with open(os.path.join(d, name), encoding="utf-8") as f:
                        unknown = set(PLACEHOLDER.findall(f.read())) - KNOWN
                    self.assertFalse(unknown, "%s uses unknown placeholders %s" % (os.path.join(d, name), unknown))

    def test_every_markdown_file_starts_with_a_heading(self):
        # Catches stray keystrokes carried over from source material (it happened once).
        for d, dirs, files in os.walk(REPO):
            dirs[:] = [x for x in dirs if x != ".git"]
            for name in files:
                if name.endswith(".md") and name != "CLAUDE.md":
                    with open(os.path.join(d, name), encoding="utf-8") as f:
                        first = f.readline()
                    self.assertTrue(first.startswith("# "), "%s starts with %r" % (os.path.join(d, name), first[:40]))

    def test_library_has_no_source_company_branding(self):
        for d, _, files in os.walk(os.path.join(REPO, "Library")):
            for name in files:
                with open(os.path.join(d, name), encoding="utf-8") as f:
                    text = f.read()
                self.assertNotRegex(text, r"(?i)\bplaid\b", os.path.join(d, name))


class Init(PrepTestCase):
    def test_init_fills_prep_scope_and_keeps_shared_dirs_generic(self):
        self.init()
        for path, text in self.all_text():
            if os.path.relpath(path, self.root) in ("README.md", "PLAYBOOK.md"):
                continue
            left = set(PLACEHOLDER.findall(text)) & INIT_KEYS
            self.assertFalse(left, "%s still has %s" % (path, left))
        self.assertIn("Acme", self.read(".agents", "AGENTS.md"))
        self.assertIn("{{COMPANY}}", self.read("templates", "sd_problem.md"))
        self.assertIn("{{COMPANY}}", self.read("Library", "System_Design", "Problems", "URL_Shortener", "Prompt.md"))
        self.assertIn("{{COMPANY}}", self.read("playbooks", "09_debrief_and_harvest.md"))

    def test_reinit_conflicts_unless_forced(self):
        self.init()
        self.assertEqual(self.prep("init", "--company", "B", "--role", "R").returncode, 4)
        self.ok("init", "--company", "B", "--role", "R", "--force")


class NewTopic(PrepTestCase):
    def setUp(self):
        super().setUp()
        self.init()

    def assert_self_consistent(self, folder):
        """Every created file is fully instantiated, and every sibling file a persona names exists."""
        names = os.listdir(folder)
        for name in names:
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                text = f.read()
            self.assertNotIn("{{", text, "%s/%s has an unfilled placeholder" % (folder, name))
            for ref in re.findall(r"`([\w.]+_(?:Reference|Interviewer_Notes)\.md)`", text):
                self.assertIn(ref, names, "%s/%s refers to missing %s" % (folder, name, ref))

    def test_every_library_problem_imports_cleanly(self):
        for i, lib in enumerate(library_problems()):
            module = "2" if lib.startswith("System_Design") else "1"
            topic_id = "%s.%d" % (module, 50 + i)
            name = lib.rsplit("/", 1)[1]
            self.ok("new-topic", "--module", module, "--id", topic_id, "--name", name, "--from-library", lib)
            folder = self.topic_dir("Module_%s_%s" % (module, "System_Design" if module == "2" else "Coding"), topic_id)
            self.assertTrue(os.path.exists(os.path.join(folder, "%s_%s.md" % (topic_id, name))))
            self.assert_self_consistent(folder)
            self.assertIn("Topic %s:" % topic_id, self.read("00_Roadmap.md"))

    def test_every_template_type(self):
        cases = [("1", "1.20", "Coding_Thing", "coding"), ("1", "1.21", "Dsa_Thing", "coding-dsa"),
                 ("2", "2.20", "Sd_Thing", "sd"), ("2", "2.21", "Multi_Thing", "sd-multipart")]
        for module, tid, name, typ in cases:
            self.ok("new-topic", "--module", module, "--id", tid, "--name", name, "--type", typ)
            mod = "Module_1_Coding" if module == "1" else "Module_2_System_Design"
            self.assert_self_consistent(self.topic_dir(mod, tid))
        self.ok("new-topic", "--module", "3", "--id", "3.5", "--name", "Conflict", "--type", "behavioral")
        flat = self.read("Module_3_Behavioral", "3.5_Conflict.md")
        self.assertNotIn("{{", flat)
        self.ok("new-topic", "--module", "2", "--id", "2.20.1", "--name", "Gap", "--type", "deep-dive", "--parent", "2.20")
        parent = self.topic_dir("Module_2_System_Design", "2.20")
        self.assertTrue(os.path.exists(os.path.join(parent, "2.20.1_Gap.md")))
        self.assertIn("  - [ ] ⚪ Topic 2.20.1: Gap", self.read("00_Roadmap.md"))

    def test_ranks_increment_and_duplicates_conflict(self):
        self.ok("new-topic", "--module", "2", "--id", "2.6", "--name", "A", "--type", "sd")
        self.ok("new-topic", "--module", "2", "--id", "2.7", "--name", "B", "--type", "sd")
        self.assertTrue(os.path.basename(self.topic_dir("Module_2_System_Design", "2.7")).startswith("02-"))
        self.assertEqual(self.prep("new-topic", "--module", "2", "--id", "2.6", "--name", "A", "--type", "sd").returncode, 4)

    def test_input_validation(self):
        self.assertEqual(self.prep("new-topic", "--module", "2", "--id", "../x", "--name", "A", "--type", "sd").returncode, 2)
        self.assertEqual(self.prep("new-topic", "--module", "2", "--id", "2.6", "--name", "a/b", "--type", "sd").returncode, 2)
        self.assertEqual(self.prep("new-topic", "--module", "9", "--id", "9.1", "--name", "A", "--type", "sd").returncode, 3)

    def test_paths_cannot_escape_the_repo(self):
        os.makedirs(os.path.join(self.tmp, "outside"))
        r = self.prep("new-topic", "--module", "../outside", "--id", "2.6", "--name", "A", "--type", "sd")
        self.assertEqual(r.returncode, 2)
        r = self.prep("new-topic", "--module", "2", "--id", "2.6", "--name", "A", "--from-library", "../templates")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(os.listdir(os.path.join(self.tmp, "outside")), [])

    def test_conflict_leaves_no_partial_topic(self):
        self.ok("new-topic", "--module", "2", "--id", "2.20", "--name", "Parent", "--type", "sd")
        parent = self.topic_dir("Module_2_System_Design", "2.20")
        before = sorted(os.listdir(parent))
        # The third output collides; the first two must not be written either.
        with open(os.path.join(parent, "2.21.1_Rate_Limits_and_Quotas_Deep_Dive.md"), "w") as f:
            f.write("# mine\n")
        r = self.prep("new-topic", "--module", "2", "--id", "2.21", "--name", "Chat", "--parent", "2.20",
                      "--from-library", "System_Design/Problems/ChatGPT_Conversational_AI")
        self.assertEqual(r.returncode, 4, r.stderr)
        self.assertEqual(sorted(os.listdir(parent)), sorted(before + ["2.21.1_Rate_Limits_and_Quotas_Deep_Dive.md"]))
        self.assertNotIn("Topic 2.21:", self.read("00_Roadmap.md"))

    def test_module_1_is_not_module_10(self):
        os.makedirs(self.path("Module_10_Extra"))
        text = self.read("00_Roadmap.md").replace("## Module 1: Coding", "## Module 10: Extra\n- [ ] ⚪ Topic 10.1: X\n\n---\n\n## Module 1: Coding", 1)
        with open(self.path("00_Roadmap.md"), "w", encoding="utf-8") as f:
            f.write(text)
        self.ok("new-topic", "--module", "1", "--id", "1.20", "--name", "A", "--type", "coding")
        lines = self.read("00_Roadmap.md").split("\n")
        at = next(i for i, l in enumerate(lines) if "Topic 1.20:" in l)
        heading = [l for l in lines[:at] if l.startswith("## ")][-1]
        self.assertTrue(heading.startswith("## Module 1:"), heading)


class Status(PrepTestCase):
    def setUp(self):
        super().setUp()
        self.init()
        self.ok("new-topic", "--module", "2", "--id", "2.6", "--name", "URL_Shortener",
                "--from-library", "System_Design/Problems/URL_Shortener")
        old = os.path.basename(self.topic_dir("Module_2_System_Design", "2.6"))
        with open(self.path("ACTIVITY_LOG.md"), "a", encoding="utf-8") as f:
            f.write("| 2026-10-21 | Topic 2.6 | Started | | | | see `Module_2_System_Design/%s/` |\n" % old)
        self.old = old

    def no_dangling(self):
        existing = set()
        for mod in os.listdir(self.root):
            if mod.startswith("Module_"):
                existing |= set(os.listdir(self.path(mod)))
        for path, text in self.all_text(skip=(".git",)):
            for ref in re.findall(r"\b\d{2}-(?:(?:IP|C)-)?\d+(?:\.\d+)*_[A-Za-z0-9_]+(?=/)", text):
                self.assertIn(ref, existing, "%s points at missing folder %s" % (path, ref))

    def test_in_progress_then_complete_renames_and_syncs(self):
        self.ok("status", "2.6", "--set", "IP")
        folder = os.path.basename(self.topic_dir("Module_2_System_Design", "2.6"))
        self.assertTrue(folder.startswith("01-IP-2.6_"), folder)
        self.assertIn(folder, self.read("ACTIVITY_LOG.md"))
        self.assertNotIn(self.old + "/", self.read("ACTIVITY_LOG.md"))
        self.assertRegex(self.read("00_Roadmap.md"), r"- \[ \] \*\*#1\*\* 🟡 Topic 2\.6:")
        self.no_dangling()
        self.ok("status", "2.6", "--set", "C", "--rank", "5")
        folder = os.path.basename(self.topic_dir("Module_2_System_Design", "2.6"))
        self.assertTrue(folder.startswith("05-C-2.6_"), folder)
        self.assertRegex(self.read("00_Roadmap.md"), r"- \[x\] \*\*#5\*\* ✅ Topic 2\.6:")
        self.no_dangling()

    def test_rank_only_updates_roadmap_rank(self):
        self.ok("status", "2.6", "--rank", "3")
        self.assertRegex(self.read("00_Roadmap.md"), r"- \[ \] \*\*#3\*\* ⚪ Topic 2\.6:")

    def test_nothing_to_do_is_usage_error(self):
        self.assertEqual(self.prep("status", "2.6").returncode, 2)


class Progress(PrepTestCase):
    def setUp(self):
        super().setUp()
        self.init()

    def test_counts_match_checkboxes_and_write_is_idempotent(self):
        for tid, name in (("2.6", "A"), ("2.7", "B"), ("2.8", "C")):
            self.ok("new-topic", "--module", "2", "--id", tid, "--name", name, "--type", "sd")
        self.ok("status", "2.6", "--set", "C")
        self.ok("status", "2.7", "--set", "IP")
        out = self.ok("progress")
        # Trackable = non-📖 checkboxes: 3.0, 3.1 (module 3) + 2.6, 2.7, 2.8 = 5; done = 1; in progress = 1.
        self.assertIn("**Overall**: 1 of 5 done (~20%), 1 in progress", out)
        self.assertIn("- Module 2: 1 of 3 done (~33%), 1 in progress", out)
        self.ok("progress", "--write")
        first = self.read("00_Roadmap.md")
        self.ok("progress", "--write")
        self.assertEqual(first, self.read("00_Roadmap.md"))
        self.assertIn("1 of 5 done", first)

    def test_missing_markers_is_not_found(self):
        text = self.read("00_Roadmap.md").replace("<!-- progress:start -->", "")
        with open(self.path("00_Roadmap.md"), "w", encoding="utf-8") as f:
            f.write(text)
        self.assertEqual(self.prep("progress", "--write").returncode, 3)


class Stamp(PrepTestCase):
    def setUp(self):
        super().setUp()
        self.init()
        self.ok("new-topic", "--module", "2", "--id", "2.6", "--name", "URL_Shortener",
                "--from-library", "System_Design/Problems/URL_Shortener")
        self.doc = os.path.join(self.topic_dir("Module_2_System_Design", "2.6"), "2.6_URL_Shortener.md")

    def turn(self, *args):
        stamp = self.ok("stamp", self.doc, *args).strip()
        with open(self.doc, "a", encoding="utf-8") as f:
            f.write("\n### 🗣️ Interviewer %s:\nok\n" % stamp)
        return stamp

    def test_deltas_totals_and_breaks(self):
        self.assertEqual(self.turn("--start", "--now", "2:00 PM"), "[2:00 PM · +0m · 0m total]")
        text = self.read(self.doc)
        self.assertLess(text.index("## Session Log (started"), text.index("## 🤖"), "log must sit above the persona")
        self.assertEqual(self.turn("--now", "2:15 PM"), "[2:15 PM · +15m · 15m total]")
        self.assertEqual(self.turn("--resume", "--now", "3:00 PM"), "[3:00 PM · +0m · 15m total]")
        self.assertEqual(self.turn("--now", "3:10 PM"), "[3:10 PM · +10m · 25m total]")
        self.assertEqual(self.prep("stamp", self.doc, "--start").returncode, 4)

    def test_crosses_midnight(self):
        self.turn("--start", "--now", "11:50 PM")
        self.assertEqual(self.turn("--now", "12:05 AM"), "[12:05 AM · +15m · 15m total]")

    def test_requires_start(self):
        self.assertEqual(self.prep("stamp", self.doc).returncode, 3)


class Invocation(PrepTestCase):
    def test_symlinked_prep_operates_on_its_repo(self):
        elsewhere = os.path.join(self.tmp, "elsewhere")
        os.makedirs(elsewhere)
        link = os.path.join(elsewhere, "prep")
        os.symlink(os.path.join(self.root, "bin", "prep"), link)
        r = subprocess.run([sys.executable, link, "init", "--company", "Acme", "--role", "R"],
                           capture_output=True, text=True, cwd=elsewhere)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(self.path(".agents", "prep.json")))
        self.assertFalse(os.path.exists(os.path.join(self.tmp, ".agents")))

    def test_new_topic_before_init_is_precondition_error(self):
        self.assertEqual(self.prep("new-topic", "--module", "2", "--id", "2.6", "--name", "A", "--type", "sd").returncode, 3)


class Env(PrepTestCase):
    def test_env_creates_project_that_git_sees_as_empty(self):
        target = os.path.join(self.tmp, "interview")
        self.ok("env", target, "--no-install")
        self.assertTrue(os.path.exists(os.path.join(target, ".venv", "bin", "python")))
        st = subprocess.run(["git", "status", "--porcelain"], cwd=target, capture_output=True, text=True)
        self.assertEqual(st.stdout, "", "interview project must have nothing for git to track")
        self.assertEqual(self.prep("env", target, "--no-install").returncode, 4)


if __name__ == "__main__":
    unittest.main()
