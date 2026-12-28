#!/usr/bin/env python3
"""Tests for the guard and harness scripts. Standard library only: python3 -I tests/test_scripts.py"""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "scripts")
TEMPLATES = os.path.join(HERE, "..", "skills", "init", "templates")


def run(script, *args, stdin=None, cwd=None, env=None):
    e = dict(os.environ)
    e.pop("CLAUDE_PROJECT_DIR", None)
    e.update(env or {})
    p = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, script), *args], input=stdin, cwd=cwd,
                       env=e, capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout, p.stderr


def hook(script, root, tool, **tool_input):
    payload = json.dumps({"tool_name": tool, "tool_input": tool_input, "cwd": root})
    return run(script, stdin=payload, env={"CLAUDE_PROJECT_DIR": root})[0]


def write_jsonl(path, rows):
    with open(path, "w") as fh:
        fh.writelines(json.dumps(r) + "\n" for r in rows)


def write_text(path, text):
    with open(path, "w") as fh:
        fh.write(text)


def read_text(path):
    with open(path) as fh:
        return fh.read()


class Frozen(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, ".claude"))
        write_text(os.path.join(self.root, ".claude", "frozen.txt"), "# comment\nsrc/metrics.py\ndata/eval/*\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_edit_tools(self):
        self.assertEqual(hook("guard_frozen.py", self.root, "Edit", file_path="src/metrics.py"), 2)
        self.assertEqual(hook("guard_frozen.py", self.root, "Write", file_path=os.path.join(self.root, "data/eval/set.jsonl")), 2)
        self.assertEqual(hook("guard_frozen.py", self.root, "NotebookEdit", notebook_path="data/eval/a.ipynb"), 2)
        self.assertEqual(hook("guard_frozen.py", self.root, "Edit", file_path="src/other.py"), 0)
        self.assertEqual(hook("guard_frozen.py", self.root, "Edit", file_path="src/../src/metrics.py"), 2)

    def test_list_itself(self):
        self.assertEqual(hook("guard_frozen.py", self.root, "Write", file_path=".claude/frozen.txt"), 2)
        self.assertEqual(hook("guard_frozen.py", self.root, "Bash", command="echo x >> .claude/frozen.txt"), 2)

    def test_bash(self):
        for cmd in ("sed -i '' s/a/b/ src/metrics.py", "rm data/eval/set.jsonl", "echo 1 > src/metrics.py",
                    "git checkout -- src/metrics.py", "cp other.py src/metrics.py"):
            self.assertEqual(hook("guard_frozen.py", self.root, "Bash", command=cmd), 2, cmd)
        for cmd in ("cat src/metrics.py", "python3 src/metrics.py", "rm src/other.py", "grep x data/eval/set.jsonl"):
            self.assertEqual(hook("guard_frozen.py", self.root, "Bash", command=cmd), 0, cmd)

    def test_no_list_means_no_blocking(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(hook("guard_frozen.py", empty, "Edit", file_path="src/metrics.py"), 0)


class Secrets(unittest.TestCase):
    def test_patterns(self):
        # Fakes are assembled from parts so this file does not itself look like it holds a credential.
        fake = {"github": "gh" + "p_" + "a1B2" * 9, "aws": "AK" + "IA" + "ABCDEFGH12345678", "sk": "s" + "k-" + "x" * 30,
                "pem": "-----BEGIN RSA " + "PRIVATE " + "KEY-----", "url": "https://user:" + "p" * 12 + "@example.com/x"}
        with tempfile.TemporaryDirectory() as root:
            for name, value in fake.items():
                self.assertEqual(hook("scan_secrets.py", root, "Write", file_path="a.py", content=f"k = '{value}'"), 2, name)
                self.assertEqual(hook("scan_secrets.py", root, "Bash", command=f"export K={value}"), 2, name)
            self.assertEqual(hook("scan_secrets.py", root, "Write", file_path="a.py", content="k = os.environ['KEY']"), 0)
            self.assertEqual(hook("scan_secrets.py", root, "Bash", command="git commit -m 'no repository here'"), 0)

    def test_staged_env_file_blocks_commit(self):
        with tempfile.TemporaryDirectory() as root:
            def git(*a):
                subprocess.run(["git", *a], cwd=root, capture_output=True, text=True, check=True)
            git("init", "-q")
            write_text(os.path.join(root, "ok.txt"), "fine\n")
            git("add", "ok.txt")
            self.assertEqual(hook("scan_secrets.py", root, "Bash", command="git commit -m x"), 0)
            write_text(os.path.join(root, ".env"), "A=1\n")
            git("add", "-f", ".env")
            self.assertEqual(hook("scan_secrets.py", root, "Bash", command="git commit -m x"), 2)


class Compare(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ref = os.path.join(self.tmp.name, "ref.jsonl")
        self.cand = os.path.join(self.tmp.name, "cand.jsonl")
        self.rows = [{"clip": i, "mode": m, "pred": [[1.0, 0.5 * i], [0.0, 1.0]]} for i in range(5) for m in "ab"]
        write_jsonl(self.ref, self.rows)

    def tearDown(self):
        self.tmp.cleanup()

    def go(self, rows, *extra):
        write_jsonl(self.cand, rows)
        code, out, _ = run("compare_outputs.py", self.ref, self.cand, "--key", "clip,mode", "--field", "pred", *extra)
        return code, json.loads(out)

    def test_identical(self):
        code, out = self.go(list(reversed(self.rows)))
        self.assertEqual((code, out["identical"], out["different"]), (0, 10, 0))

    def test_tiny_difference_fails_without_tolerance(self):
        rows = json.loads(json.dumps(self.rows))
        rows[3]["pred"][0][1] += 1e-9
        code, out = self.go(rows)
        self.assertEqual((code, out["different"]), (1, 1))
        self.assertEqual(self.go(rows, "--tol", "1e-6")[0], 0)

    def test_missing_and_extra(self):
        code, out = self.go(self.rows[:-1])
        self.assertEqual((code, out["missing_from_candidate"]), (1, 1))
        code, out = self.go(self.rows + [{"clip": 99, "mode": "a", "pred": []}])
        self.assertEqual((code, out["extra_in_candidate"]), (1, 1))

    def test_shape_change_fails_even_with_tolerance(self):
        rows = json.loads(json.dumps(self.rows))
        rows[0]["pred"] = [[1.0, 0.0]]
        self.assertEqual(self.go(rows, "--tol", "10")[0], 1)


class Noise(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, name, correct, n=100, failed=0):
        path = os.path.join(self.tmp.name, name)
        rows = [{"id": i, "score": 1 if i < correct else 0} for i in range(n - failed)]
        rows += [{"id": i, "score": None} for i in range(n - failed, n)]
        write_jsonl(path, rows)
        return path

    def test_floor(self):
        code, out, _ = run("noise_floor.py", "floor", self.make("a", 80), self.make("b", 82), self.make("c", 78))
        o = json.loads(out)
        self.assertEqual(code, 0)
        self.assertAlmostEqual(o["noise_floor"], 0.02)
        self.assertAlmostEqual(o["range"], 0.04)
        self.assertTrue(o["note"])

    def test_compare(self):
        ref = [self.make("a", 80), self.make("b", 82), self.make("c", 78)]

        def go(cand, margin):
            return run("noise_floor.py", "compare", "--reference", *ref, "--candidate", cand, "--margin", margin)
        code, out, _ = go(self.make("ok", 79), "0.03")
        self.assertEqual(code, 0)
        self.assertIn("within the noise floor", out)
        self.assertEqual(go(self.make("bad", 70), "0.03")[0], 1)
        code, out, _ = go(self.make("ok2", 80), "0.01")
        self.assertIn("smaller than the noise floor", out)

    def test_failed_items_are_not_zero_and_block(self):
        ref = [self.make("a", 80), self.make("b", 80)]
        cand = self.make("f", 80, failed=5)
        code, out, _ = run("noise_floor.py", "compare", "--reference", *ref, "--candidate", cand, "--margin", "0.5")
        o = json.loads(out)
        self.assertEqual((code, o["candidate_failed_items"]), (1, [5]))
        self.assertAlmostEqual(o["candidate_mean"], 80 / 95)

    def test_different_items_fail(self):
        ref = [self.make("a", 80), self.make("b", 80)]
        code, _, _ = run("noise_floor.py", "compare", "--reference", *ref, "--candidate", self.make("s", 80, n=90), "--margin", "0.5")
        self.assertEqual(code, 1)


class Spend(unittest.TestCase):
    def test_cap(self):
        sys.path.insert(0, SCRIPTS)
        import spend_guard
        with tempfile.TemporaryDirectory() as d:
            ledger = os.path.join(d, "runs", "spend.jsonl")
            g = spend_guard.SpendGuard(ledger, cap_usd=0.01)
            g.check()
            g.add(input_tokens=1000, output_tokens=500, usd_per_million_input=3.0, usd_per_million_output=15.0)
            self.assertAlmostEqual(g.total, 0.0105)
            self.assertRaises(spend_guard.CapReached, g.check)
            self.assertRaises(spend_guard.CapReached, spend_guard.SpendGuard(ledger, cap_usd=0.01).check)  # survives a restart
            self.assertRaises(ValueError, g.add, input_tokens=5)
            self.assertEqual(run("spend_guard.py", "total", ledger, "--cap", "0.01")[0], 1)
            self.assertEqual(run("spend_guard.py", "total", ledger, "--cap", "1")[0], 0)


class Init(unittest.TestCase):
    def test_creates_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as d:
            write_text(os.path.join(d, "GOAL.md"), "mine\n")
            code, out, _ = run("init_project.py", TEMPLATES, d, "--project", "Demo", "--owner", "Sam")
            self.assertEqual(code, 0)
            self.assertEqual(read_text(os.path.join(d, "GOAL.md")), "mine\n")
            for f in ("CLAUDE.md", ".claude/frozen.txt", ".gitignore", "docs/LAB_LOG.md", "docs/SOURCES.md", "docs/HARNESS.md",
                      "docs/research/README.md", "docs/research/experiments/_TEMPLATE.md"):
                self.assertTrue(os.path.exists(os.path.join(d, f)), f)
            self.assertTrue(read_text(os.path.join(d, "CLAUDE.md")).startswith("# Demo"))
            self.assertIn("left untouched 1: GOAL.md", out)
            self.assertIn("created 0:", run("init_project.py", TEMPLATES, d)[1])


class Record(unittest.TestCase):
    PAGE = ("# EXP-001: demo\n\n**Status:** done\n**As of:** 2026-01-01 10:00\n\n## Question\nq\n## Design\nd\n## Runs\n`runs/cloud/run-1`\n"
            "## Against expectation\nNothing\n## Results\nsee `src/metrics.py`\n## Interpretation\ni\n"
            "## Limits and unverified\nseed not recorded\n## Reproduce\nr\n## Next\nn\n")
    FRONT = ("# Record\n## The question\n## State now\n## Against expectation\n## How to pick this up\n"
             "## How the solution works\n## Experiments\n"
             "| Id | Question | Status | Headline | Page |\n|---|---|---|---|---|\n"
             "| EXP-001 | q | done | r | [page](experiments/EXP-001-demo.md) |\n## Spend\n## Decisions\n## Terms\n## Open issues and unverified\n")

    def build(self, d, page=None, front=None):
        os.makedirs(os.path.join(d, "docs", "research", "experiments"))
        os.makedirs(os.path.join(d, "runs", "cloud", "run-1"))
        os.makedirs(os.path.join(d, "src"))
        write_text(os.path.join(d, "src", "metrics.py"), "x = 1\n")
        write_text(os.path.join(d, "docs", "research", "README.md"), front or self.FRONT)
        write_text(os.path.join(d, "docs", "research", "experiments", "EXP-001-demo.md"), page or self.PAGE)

    def check(self, d):
        code, out, _ = run("check_research_record.py", d)
        return code, json.loads(out)

    def test_good_record_passes(self):
        with tempfile.TemporaryDirectory() as d:
            self.build(d)
            code, out = self.check(d)
            self.assertEqual((code, out["problems"]), (0, []))
            self.assertEqual((out["run_records_covered"], out["not_recorded_gaps"]), (1, 1))

    def test_uncovered_run_and_missing_path_fail(self):
        with tempfile.TemporaryDirectory() as d:
            self.build(d, page=self.PAGE.replace("src/metrics.py", "src/gone.py"))
            os.makedirs(os.path.join(d, "runs", "cloud", "run-2"))
            code, out = self.check(d)
            self.assertEqual(code, 1)
            self.assertEqual(out["cited_paths_missing"], 1)
            self.assertTrue(any("run-2" in p for p in out["problems"]))

    def test_structure_failures(self):
        with tempfile.TemporaryDirectory() as d:
            self.build(d, page=self.PAGE.replace("## Against expectation\nNothing\n", "").replace("done", "finished").replace("**As of:**", "As of"),
                       front=self.FRONT.replace("| EXP-001 | q | done | r | [page](experiments/EXP-001-demo.md) |\n", ""))
            code, out = self.check(d)
            text = " ".join(out["problems"])
            self.assertEqual(code, 1)
            for needle in ("Against expectation", "status line", "experiment table", "As of"):
                self.assertIn(needle, text)

    def test_no_record_fails(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run("check_research_record.py", d)[0], 1)

    def test_fresh_template_passes(self):
        with tempfile.TemporaryDirectory() as d:
            run("init_project.py", TEMPLATES, d)
            code, out = self.check(d)
            self.assertEqual((code, out["experiment_pages"]), (0, 0))


class Guards(unittest.TestCase):
    def test_install_keeps_settings_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, ".claude"))
            path = os.path.join(root, ".claude", "settings.json")
            write_text(path, json.dumps({"permissions": {"deny": ["Read(./.env)"]},
                                         "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "true"}]}]}}))
            code, out, _ = run("install_guards.py", root)
            self.assertEqual(code, 0)
            self.assertIn("hook entries added: 4", out)
            first = json.loads(read_text(path))
            self.assertEqual(first["permissions"], {"deny": ["Read(./.env)"]})
            self.assertEqual(first["hooks"]["PreToolUse"][0]["hooks"][0]["command"], "true")
            self.assertIn("hook entries added: 0", run("install_guards.py", root)[1])
            self.assertEqual(json.loads(read_text(path)), first)
            # The installed copies work as hooks from the project's own folder.
            write_text(os.path.join(root, ".claude", "frozen.txt"), "src/metrics.py\n")
            payload = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": "src/metrics.py"}, "cwd": root})
            p = subprocess.run([sys.executable, "-I", os.path.join(root, ".claude", "hooks", "guard_frozen.py")], input=payload,
                               env={**os.environ, "CLAUDE_PROJECT_DIR": root}, capture_output=True, text=True, timeout=60)
            self.assertEqual(p.returncode, 2)

    def test_install_refuses_broken_settings(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, ".claude"))
            path = os.path.join(root, ".claude", "settings.json")
            write_text(path, "{not json")
            self.assertEqual(run("install_guards.py", root)[0], 1)
            self.assertEqual(read_text(path), "{not json")
            self.assertFalse(os.path.exists(os.path.join(root, ".claude", "hooks")))


class Standalone(unittest.TestCase):
    def test_built_skill_matches_plugin(self):
        tool = os.path.join(HERE, "..", "..", "..", "tools", "build_skill.py")
        p = subprocess.run([sys.executable, "-I", tool, "--check"], capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=1)
