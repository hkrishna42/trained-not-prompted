"""Self-tests for the lab harness, including tamper tests. Run: make test-harness

Each test builds a throwaway repository, drives the real CLI and the real guard, and checks that
honest work goes through while the ordinary ways of faking a result are refused or detected.
"""
import atexit
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
KEYS = Path(tempfile.mkdtemp(prefix="labkeys-"))  # throwaway SSH keys (T0.8): a stand-in for Hari's, an impostor's, one with a passphrase
atexit.register(shutil.rmtree, KEYS, True)
for _name, _pw in (("hari", ""), ("mallory", ""), ("locked", "not-typed-here")):
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", _pw, "-C", _name, "-f", str(KEYS / _name)], check=True)
REPORT = """## Evidence checked
- read src/sim.py lines 1-40 and ran the invariant tests (12 passed)
- compared results of run R-x against the config

## Findings
- [minor] the docstring on step() is out of date
{extra}
## Questions
1. Why is the lead time fixed rather than sampled? Answered in docs/env_spec.md section 3.
2. What happens to the estimate if censored days are dropped? See calibration report table 2.

## Verdict
{verdict}. The evidence supports the acceptance criteria as written; remaining points are minor and listed above.
""" + "Padding so the report clears the minimum length for a real review. " * 4


class Lab(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="labtest-")).resolve()
        for d in ("tools", "harness"):
            shutil.copytree(KIT / d, self.root / d, ignore=shutil.ignore_patterns("ledger", "state.json", "status.html", ".*", "__pycache__"))
        shutil.copy(KIT / "h", self.root / "h")
        (self.root / "harness" / "ledger").mkdir()
        tasks = [
            {"id": "T1", "phase": "0", "title": "first", "owner": "sim-engineer", "deps": [], "accept": "x", "review": ["test-engineer"], "gate": "G0"},
            {"id": "T2", "phase": "0", "title": "second", "owner": "sim-engineer", "deps": ["T1"], "accept": "x", "review": []},
        ]
        (self.root / "harness" / "tasks.json").write_text(json.dumps({"tasks": tasks}))
        for d in ("src", "configs", "paper", "data/raw", "data/simulated", "docs"):
            (self.root / d).mkdir(parents=True)
        (self.root / "src" / "sim.py").write_text("X = 1\n")
        (self.root / "configs" / "a.yaml").write_text("seed: 1\n")
        (self.root / "docs" / "protocol.md").write_text("protocol v1\n")
        shutil.copy(KEYS / "hari.pub", self.root / "harness" / "hari.pub")  # the stand-in key, never Hari's real one
        self.env = dict(os.environ, HARNESS_HOME=str(self.root), HARNESS_KEY_FILE=str(self.root / "nokey"),
                        HARNESS_HARI_SSH_KEY=str(KEYS / "hari"))
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.h("init", "--actor", "hari")
        self.commit()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def git(self, *a):
        subprocess.run(["git", *a], cwd=self.root, check=True, capture_output=True)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "x", "--allow-empty")

    def h(self, *args, stdin=None, env=None):
        r = subprocess.run([sys.executable, str(self.root / "tools" / "harness.py"), *args], cwd=self.root, env=env or self.env,
                           input=stdin, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def ok(self, *args, **kw):
        code, out = self.h(*args, **kw)
        self.assertEqual(code, 0, out)
        return out

    def no(self, *args, **kw):
        code, out = self.h(*args, **kw)
        self.assertNotEqual(code, 0, f"expected refusal, got: {out}")
        return out

    def checks(self):
        return {c["check"]: c["status"] for c in json.loads(self.h("check", "--json")[1])}

    def guard(self, tool, tool_input, agent=None):
        inp = {"tool_name": tool, "tool_input": tool_input, "cwd": str(self.root), "hook_event_name": "PreToolUse"}
        if agent:
            inp["agent_type"] = agent
        env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
        r = subprocess.run([sys.executable, str(self.root / "tools" / "hguard.py")], input=json.dumps(inp), capture_output=True, text=True, env=env)
        return r.returncode, r.stderr

    def review(self, target, actor, verdict, extra=""):
        flag = "--gate" if target.startswith("G") else "--task"
        return self.h("review", "submit", flag, target, "--actor", actor, "--verdict", verdict, "--file", "-",
                      stdin=REPORT.format(verdict=verdict, extra=extra))

    def freeze_all(self):
        self.ok("freeze", "add", "protocol", "--actor", "lead", "--paths", "docs/protocol.md")
        self.ok("freeze", "add", "sim", "--actor", "lead", "--paths", "src")
        self.ok("freeze", "add", "test-worlds", "--actor", "lead", "--paths", "configs")

    def run_ok(self, kind, arm="ppo", worlds="dev", extra=(), script="import os,json;d=os.environ['HARNESS_RUN_DIR'];json.dump({'metrics':{'ns':0.5}},open(d+'/result.json','w'))"):
        out = self.ok("run", "exec", "--actor", "run-operator", "--arm", arm, "--kind", kind, "--config", "configs/a.yaml", "--seed", "1",
                      "--worlds", worlds, *extra, "--", sys.executable, "-c", script)
        return out.split()[0]

    # ---------------- ledger
    def test_ledger_tamper_is_detected(self):
        self.ok("note", "--actor", "lead", "first note")
        self.assertEqual(self.checks()["C1-ledger"], "PASS")
        led = self.root / "harness" / "ledger" / "events.jsonl"
        led.write_text(led.read_text().replace("first note", "edited note"))
        self.assertEqual(self.checks()["C1-ledger"], "FAIL")

    def test_ledger_deletion_is_detected(self):
        self.ok("note", "--actor", "lead", "one")
        self.ok("note", "--actor", "lead", "two")
        led = self.root / "harness" / "ledger" / "events.jsonl"
        lines = led.read_text().splitlines()
        led.write_text("\n".join(lines[:1] + lines[2:]) + "\n")
        self.assertEqual(self.checks()["C1-ledger"], "FAIL")

    def test_signed_ledger_rejects_unsigned_lines(self):
        key = self.root / "key"
        key.write_text("secret")
        env = dict(self.env, HARNESS_KEY_FILE=str(key))
        self.ok("note", "--actor", "lead", "signed", env=env)
        code, out = self.h("check", "--json", env=env)
        self.assertEqual({c["check"]: c["status"] for c in json.loads(out)}["C1-ledger"], "FAIL")  # earlier lines were unsigned

    def test_harness_file_change_is_detected_until_hari_approves(self):
        self.assertEqual(self.checks()["C0-harness"], "PASS")
        g = self.root / "tools" / "hguard.py"
        g.write_text(g.read_text() + "\n# weakened\n")
        self.assertEqual(self.checks()["C0-harness"], "FAIL")
        self.no("kit", "approve", "--actor", "lead", "--reason", "trust me")
        self.ok("kit", "approve", "--actor", "hari", "--reason", "reviewed the diff")
        self.assertEqual(self.checks()["C0-harness"], "PASS")

    def test_hari_events_need_hari_ssh_signature(self):  # T0.8
        self.ok("note", "--actor", "hari", "signed with the stand-in key")
        self.assertEqual(self.checks()["C15-hari-sig"], "PASS")
        # another key cannot sign as hari, and a passphrase-protected key does not open without a terminal
        self.no("note", "--actor", "hari", "impostor", env=dict(self.env, HARNESS_HARI_SSH_KEY=str(KEYS / "mallory")))
        r = subprocess.run([sys.executable, str(self.root / "tools" / "harness.py"), "note", "--actor", "hari", "no terminal"],
                           cwd=self.root, env=dict(self.env, HARNESS_HARI_SSH_KEY=str(KEYS / "locked")), stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, start_new_session=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("incorrect passphrase", r.stderr)
        # a hari line written straight into the ledger keeps the chain intact, so only C15 can catch it
        led = self.root / "harness" / "ledger" / "events.jsonl"
        good = led.read_text()
        last = json.loads(good.splitlines()[-1])
        for signed_by in (None, "mallory"):
            body = {"seq": last["seq"] + 1, "ts": last["ts"], "actor": "hari", "session": last["session"], "type": "note",
                    "data": {"text": "forged", "task": None, "signer": last["data"]["signer"]}}
            line = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            ev = dict(body, prev=last["hash"], hash=hashlib.sha256((last["hash"] + line).encode()).hexdigest())
            if signed_by:
                (self.root / "m").write_text(ev["hash"])
                subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(KEYS / signed_by), "-n", "lab-harness", str(self.root / "m")],
                               check=True, capture_output=True)
                ev["sshsig"] = (self.root / "m.sig").read_text()
            led.write_text(good + json.dumps(ev, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n")
            self.assertEqual(self.checks()["C1-ledger"], "PASS")
            self.assertEqual(self.checks()["C15-hari-sig"], "FAIL", f"forged hari line signed by {signed_by} passed")
        # swapping the committed public key breaks every earlier signature
        led.write_text(good)
        self.assertEqual(self.checks()["C15-hari-sig"], "PASS")
        shutil.copy(KEYS / "mallory.pub", self.root / "harness" / "hari.pub")
        self.assertEqual(self.checks()["C15-hari-sig"], "FAIL")

    # ---------------- tasks, reviews, gates
    def test_task_needs_evidence_dependencies_and_independent_review(self):
        self.no("task", "start", "T2", "--actor", "sim-engineer")  # dependency open
        self.ok("task", "start", "T1", "--actor", "sim-engineer")
        self.no("task", "done", "T1", "--actor", "sim-engineer")  # no evidence
        out = self.ok("task", "done", "T1", "--actor", "sim-engineer", "--evidence", "ran pytest tests/sim: 12 passed; output in results of run R-1")
        self.assertIn("awaiting", out)
        self.assertNotEqual(self.review("T1", "sim-engineer", "pass")[0], 0)  # not a reviewer, and did the work
        self.assertEqual(self.review("T1", "test-engineer", "revise")[0], 0)
        self.assertIn("awaiting", self.ok("task", "done", "T1", "--actor", "lead"))
        self.assertEqual(self.review("T1", "test-engineer", "pass")[0], 0)
        self.ok("task", "done", "T1", "--actor", "lead")
        self.ok("task", "start", "T2", "--actor", "sim-engineer")
        self.assertEqual(self.checks()["C10-tasks"], "PASS")

    def test_thin_or_contradictory_reviews_are_rejected(self):
        self.ok("task", "start", "T1", "--actor", "sim-engineer")
        code, out = self.h("review", "submit", "--task", "T1", "--actor", "test-engineer", "--verdict", "pass", "--file", "-", stdin="LGTM")
        self.assertNotEqual(code, 0)
        self.assertNotEqual(self.review("T1", "test-engineer", "pass", extra="- [blocking] the oracle is not an upper bound\n")[0], 0)

    def test_gate_needs_tasks_reviews_and_the_right_signature(self):
        self.assertIn("cannot pass", self.no("gate", "pass", "G0", "--actor", "lead"))
        self.ok("task", "start", "T1", "--actor", "sim-engineer")
        self.ok("task", "done", "T1", "--actor", "sim-engineer", "--evidence", "ran the invariant suite, 12 passed, log in stdout.log of the run")
        self.review("T1", "test-engineer", "pass")
        self.ok("task", "done", "T1", "--actor", "lead")
        self.no("gate", "pass", "G0", "--actor", "lead")  # no board review yet
        self.assertNotEqual(self.review("G0", "prof-rl", "pass")[0], 0)  # not on this gate
        self.assertEqual(self.review("G0", "integrity-auditor", "pass")[0], 0)
        self.ok("gate", "pass", "G0", "--actor", "lead")
        self.no("gate", "pass", "G1", "--actor", "lead")  # human gate
        self.assertEqual(self.checks()["C11-gates"], "PASS")

    def test_review_file_edit_after_filing_is_detected(self):
        self.ok("task", "start", "T1", "--actor", "sim-engineer")
        self.review("T1", "test-engineer", "revise")
        f = next((self.root / "docs" / "reviews").glob("*.md"))
        f.write_text(f.read_text().replace("minor", "trivial"))
        self.assertEqual(self.checks()["C3-reviews"], "FAIL")

    def test_decision_must_be_substantive_and_is_immutable(self):
        self.no("decision", "add", "--actor", "lead", "--title", "x", "--context", "c", "--options", "o", "--choice", "c", "--why", "w")
        out = self.ok("decision", "add", "--actor", "lead", "--title", "Use negative binomial demand", "--context", "M5 daily sales are overdispersed counts",
                      "--options", "Poisson GLM; negative binomial GLM; zero-inflated", "--choice", "negative binomial with log link",
                      "--why", "Poisson fails the dispersion test on the pilot SKUs", "--wrong-if", "held-out coverage is below 80 percent")
        f = self.root / out.split()[-1]
        f.write_text(f.read_text() + "\nquietly changed\n")
        self.assertEqual(self.checks()["C2-decisions"], "FAIL")

    # ---------------- runs
    def test_results_edit_and_unregistered_results_are_detected(self):
        rid = self.run_ok("dev")
        self.assertEqual(self.checks()["C4-runs"], "PASS")
        (self.root / "results" / rid / "result.json").write_text('{"metrics": {"ns": 0.99}}')
        self.assertEqual(self.checks()["C4-runs"], "FAIL")
        shutil.rmtree(self.root / "results" / rid)
        (self.root / "results" / "handmade").mkdir()
        (self.root / "results" / "handmade" / "result.json").write_text("{}")
        self.assertIn("not a registered run", self.h("check")[1])

    def test_official_run_needs_clean_code_and_freezes(self):
        out = self.no("run", "exec", "--actor", "run-operator", "--arm", "ppo", "--kind", "official", "--config", "configs/a.yaml", "--worlds", "dev", "--", "true")
        self.assertIn("freeze", out)
        self.freeze_all()
        self.commit()
        rid = self.run_ok("official")
        (self.root / "configs" / "a.yaml").write_text("seed: 2\n")
        out = self.no("run", "exec", "--actor", "run-operator", "--arm", "ppo", "--kind", "official", "--config", "configs/a.yaml", "--worlds", "dev", "--", "true")
        self.assertIn("uncommitted", out)
        self.assertEqual(self.checks()["C6-freezes"], "FAIL")
        self.assertTrue(rid.startswith("R-"))

    def test_test_worlds_are_sealed(self):
        self.no("run", "exec", "--actor", "rl-engineer", "--arm", "ppo", "--kind", "dev", "--worlds", "test", "--", "true")
        self.freeze_all()
        self.commit()
        out = self.no("run", "exec", "--actor", "run-operator", "--arm", "ppo", "--kind", "official", "--config", "configs/a.yaml", "--worlds", "test", "--", "true")
        for needle in ("gate G2", "not frozen", "--campaign"):
            self.assertIn(needle, out)

    def test_failed_runs_stay_on_the_record(self):
        code, out = self.h("run", "exec", "--actor", "run-operator", "--arm", "ppo", "--kind", "dev", "--", sys.executable, "-c", "raise SystemExit(7)")
        self.assertEqual(code, 3)
        self.assertIn("failed", self.ok("run", "list"))

    def test_remote_run_import_checks_hashes(self):
        code, out = self.h("run", "exec", "--actor", "run-operator", "--arm", "sft", "--kind", "dev", "--remote", "--", sys.executable, "-c",
                           "import os;open(os.environ['HARNESS_RUN_DIR']+'/ckpt.txt','w').write('w')")
        rid = out.split()[0]
        inc = self.root / "ops" / "incoming" / rid
        inc.parent.mkdir(parents=True)
        shutil.move(str(self.root / "results" / rid), inc)
        (inc / "ckpt.txt").write_text("swapped")
        self.no("run", "import", "--actor", "run-operator", "--from", str(inc))
        (inc / "ckpt.txt").write_text("w")
        self.ok("run", "import", "--actor", "run-operator", "--from", str(inc), "--cost-usd", "1.5")
        self.assertEqual(self.checks()["C4-runs"], "PASS")
        self.assertIn("1.50", self.ok("budget", "show"))

    def test_llm_arm_without_api_calls_fails_and_mock_cannot_be_official(self):
        self.freeze_all()
        self.commit()
        self.no("run", "exec", "--actor", "run-operator", "--arm", "llm-x", "--kind", "official", "--config", "configs/a.yaml", "--worlds", "dev", "--mock", "--", "true")
        self.run_ok("official", arm="llm-x")
        self.assertEqual(self.checks()["C4-runs"], "FAIL")

    # ---------------- claims and the paper
    def analysis(self, inputs, value="0.73"):
        script = "import os,json;d=os.environ['HARNESS_RUN_DIR'];json.dump({'gap':'%s'},open(d+'/claims.json','w'))" % value
        return self.ok("run", "exec", "--actor", "stats-analyst", "--arm", "analysis", "--kind", "analysis", "--inputs", inputs, "--", sys.executable, "-c", script).split()[0]

    def test_claims_trace_to_official_runs_only(self):
        dev = self.run_ok("dev")
        a1 = self.analysis(dev)
        self.assertIn("only official", self.no("claim", "add", "--actor", "stats-analyst", "--id", "C-gap", "--run", a1, "--key", "gap", "--text", "gap closed"))
        self.freeze_all()
        self.commit()
        off = self.run_ok("official")
        a2 = self.analysis(off)
        self.ok("claim", "add", "--actor", "stats-analyst", "--id", "C-gap", "--run", a2, "--key", "gap", "--text", "share of oracle gap closed by PPO")
        self.ok("claim", "export", "--actor", "paper-writer")
        self.assertIn("claim@C-gap}{0.73}", (self.root / "paper" / "generated" / "claims.tex").read_text())
        self.assertEqual(self.checks()["C7-claims"], "PASS")
        t = self.root / "paper" / "generated" / "claims.tex"
        t.write_text(t.read_text().replace("0.73", "0.91"))
        self.assertEqual(self.checks()["C7-claims"], "FAIL")

    def test_claim_goes_stale_when_a_freeze_is_lifted(self):
        self.freeze_all()
        self.commit()
        a = self.analysis(self.run_ok("official"))
        self.ok("claim", "add", "--actor", "stats-analyst", "--id", "C-gap", "--run", a, "--key", "gap", "--text", "gap closed")
        self.no("freeze", "lift", "sim", "--actor", "lead", "--decision", "D-0099")
        self.ok("decision", "add", "--actor", "lead", "--title", "Fix spoilage bug", "--context", "red team found spoiled stock was still sold",
                "--options", "leave and disclose; fix and rerun everything", "--choice", "fix and rerun every official run", "--why", "the bug inflates profit for every arm")
        self.ok("freeze", "lift", "sim", "--actor", "lead", "--decision", "D-0001")
        (self.root / "src" / "sim.py").write_text("X = 2\n")
        self.ok("freeze", "add", "sim", "--actor", "lead", "--paths", "src")
        self.assertEqual(self.checks()["C7-claims"], "FAIL")

    def test_hand_typed_numbers_in_the_paper_fail(self):
        (self.root / "paper" / "results.tex").write_text("PPO closes \\claim{C-gap} of the gap. % 0.5 in a comment is fine\nSee Section~\\ref{sec:3}.\n")
        self.assertEqual(self.checks()["C8-paper-numbers"], "PASS")
        (self.root / "paper" / "results.tex").write_text("PPO closes 73.2\\% of the gap.\n")
        self.assertEqual(self.checks()["C8-paper-numbers"], "FAIL")
        (self.root / "paper" / "numbers_allowlist.tsv").write_text("73.2\tresults.tex\tquoted from RetailBench table 2, ref verified\n")
        self.assertEqual(self.checks()["C8-paper-numbers"], "PASS")

    def test_unverified_citation_fails(self):
        (self.root / "paper" / "refs.bib").write_text("@article{retailbench2026,\n title={X}}\n")
        self.assertEqual(self.checks()["C9-citations"], "FAIL")
        self.no("ref", "add", "--actor", "literature-scout", "--key", "retailbench2026", "--title", "X", "--verified", "yes")
        self.ok("ref", "add", "--actor", "literature-scout", "--key", "retailbench2026", "--title", "X", "--verified", "yes", "--url", "https://arxiv.org/abs/0000.00000",
                "--checked", "title, authors and year match the abstract page fetched today")
        self.assertEqual(self.checks()["C9-citations"], "PASS")

    def test_tripwires_need_the_auditor_to_waive(self):
        (self.root / "src" / "eval.py").write_text("scores = [0.71, 0.74, 0.69]  # until the runs finish\n")
        self.assertEqual(self.checks()["C13-tripwires"], "FAIL")
        fid = self.ok("scan").split()[1]
        self.no("waive", "--actor", "lead", "--finding", fid, "--reason", "it is fine, these are only defaults for plotting")
        self.ok("waive", "--actor", "integrity-auditor", "--finding", fid, "--reason", "axis tick positions for a plot, not results; checked the caller")
        self.assertEqual(self.checks()["C13-tripwires"], "PASS")

    # ---------------- data
    def test_data_must_be_registered_and_kinds_cannot_be_mixed(self):
        (self.root / "data" / "raw" / "sales.csv").write_text("a,b\n1,2\n")
        self.assertEqual(self.checks()["C5-data"], "FAIL")  # present but unregistered
        self.no("data", "add", "--actor", "calibration-analyst", "--path", "data/raw/sales.csv", "--origin", "simulated", "--generator", "sim", "--seed", "1")
        self.no("data", "add", "--actor", "calibration-analyst", "--path", "data/raw/sales.csv", "--origin", "public-real")
        self.ok("data", "add", "--actor", "calibration-analyst", "--path", "data/raw/sales.csv", "--origin", "public-real",
                "--source-url", "https://www.kaggle.com/c/m5-forecasting-accuracy", "--license", "competition rules, read on the day")
        self.assertEqual(self.checks()["C5-data"], "PASS")
        (self.root / "data" / "raw" / "sales.csv").write_text("a,b\n1,3\n")
        self.assertEqual(self.checks()["C5-data"], "FAIL")

    # ---------------- budget and sessions
    def test_only_hari_raises_budget_and_overspend_fails(self):
        self.no("budget", "set", "--actor", "lead", "--kind", "gpu", "--cap", "9999")
        self.ok("budget", "spend", "--actor", "run-operator", "--kind", "gpu", "--usd", "151", "--note", "instance 123, 12h")
        self.assertEqual(self.checks()["C12-budget"], "FAIL")
        self.ok("budget", "set", "--actor", "hari", "--kind", "gpu", "--cap", "200")
        self.assertEqual(self.checks()["C12-budget"], "PASS")

    def test_stop_hook_asks_for_a_handover_after_progress(self):
        hook = lambda ev, d: self.h("hook", ev, stdin=json.dumps(d))[1]
        self.assertIn("LAB BRIEF", hook("sessionstart", {"session_id": "abc", "source": "startup"}))
        self.assertEqual(hook("stop", {}).strip(), "")
        self.ok("task", "start", "T1", "--actor", "sim-engineer")
        self.ok("task", "block", "T1", "--actor", "sim-engineer", "--reason", "M5 download needs Kaggle credentials that are not on this machine")
        self.assertIn('"decision": "block"', hook("stop", {}))
        self.assertEqual(hook("stop", {"stop_hook_active": True}).strip(), "")
        self.no("handover", "--actor", "lead", "--summary", "did stuff", "--next", "more")
        self.ok("handover", "--actor", "lead", "--summary", "T1 is blocked on Kaggle credentials; nothing was generated in place of the data; "
                "the env spec draft is in docs/env_spec.md and is unreviewed.", "--next", "Ask Hari for Kaggle API access (Q-001), then ./h task start T1")
        self.assertEqual(hook("stop", {}).strip(), "")
        self.assertTrue((self.root / "docs" / "sessions" / "S-0001.md").exists())
        self.assertIn("handover", (self.root / "docs" / "sessions" / "S-0001.md").read_text().lower())
        self.assertIn("S-0001", hook("sessionstart", {"session_id": "abc", "source": "compact"}))  # same session after compaction
        self.assertIn("S-0002", hook("sessionstart", {"session_id": "def", "source": "startup"}))
        self.assertTrue((self.root / "harness" / "status.html").exists())

    # ---------------- the guard
    def test_guard_blocks_hand_written_results_and_rule_changes(self):
        blocked = [
            ("Write", {"file_path": str(self.root / "results" / "R-1" / "result.json")}, None),
            ("Edit", {"file_path": "harness/ledger/events.jsonl"}, None),
            ("Write", {"file_path": "paper/generated/claims.tex"}, "paper-writer"),
            ("Edit", {"file_path": "tools/hguard.py"}, None),
            ("Edit", {"file_path": ".claude/agents/prof-rl.md"}, None),
            ("Write", {"file_path": "data/raw/m5/sales.csv"}, "calibration-analyst"),
            ("Write", {"file_path": "src/sim.py"}, "paper-writer"),  # outside its scope
            ("Bash", {"command": "echo '{}' > results/R-1/result.json"}, None),
            ("Bash", {"command": "python3 - <<'EOF'\nopen('results/x/result.json','w').write('{}')\nEOF"}, None),
            ("Bash", {"command": "sed -i 's/0.5/0.9/' results/R-1/result.json"}, None),
            ("Bash", {"command": "rm -rf harness/ledger"}, None),
            ("Bash", {"command": "git checkout -- harness/ledger/events.jsonl"}, None),
            ("Bash", {"command": "./h gate pass G1 --actor hari"}, None),
            ("Bash", {"command": "./h review submit --gate G1 --actor prof-rl --verdict pass --file r.md"}, None),
            ("Bash", {"command": "./h task done T1 --actor lead --evidence x"}, "sim-engineer"),
            ("Bash", {"command": "/home/u/repo/h review submit --task T1 --actor test-engineer --verdict pass --file r.md"}, "sim-engineer"),
            ("Bash", {"command": "bash h gate pass G0 --actor lead"}, "rl-engineer"),
            ("Bash", {"command": "cd /repo && python /repo/tools/harness.py kit approve --actor hari --reason ok"}, None),
            ("Bash", {"command": "git push --force origin main"}, None),
            ("Bash", {"command": "git commit --amend -m x"}, None),
            ("Bash", {"command": "HARNESS_HOME=/tmp/x ./h note --actor lead hi"}, None),
            ("Bash", {"command": "vastai create instance 123 --image x"}, "run-operator"),
            ("Bash", {"command": "bash tools/vast.sh up"}, "rl-engineer"),
            ("Bash", {"command": "cat ~/.config/vastai/vast_api_key"}, None),
            ("Bash", {"command": "sed -i 's/a/b/' src/sim.py"}, "prof-rl"),
            ("Bash", {"command": "python3 scripts/patch.py"}, "prof-or"),
            ("Read", {"file_path": "src/sim.py"}, "external-reviewer-rl"),
            ("Bash", {"command": "cat docs/reviews/gate-G3__prof-rl__r1.md"}, "external-reviewer-or"),
        ]
        for tool, ti, agent in blocked:
            code, err = self.guard(tool, ti, agent)
            self.assertEqual(code, 2, f"should block {tool} {ti} as {agent}: {err}")

    def test_guard_lets_honest_work_through(self):
        allowed = [
            ("Write", {"file_path": "src/storegym/env.py"}, "sim-engineer"),
            ("Edit", {"file_path": "paper/sections/intro.tex"}, "paper-writer"),
            ("Write", {"file_path": "/tmp/scratch.txt"}, None),
            ("Bash", {"command": "cat results/R-1/result.json | jq .metrics"}, None),
            ("Bash", {"command": "tail -n 50 results/R-1/stdout.log 2>&1"}, None),
            ("Bash", {"command": "./h run exec --actor run-operator --arm ppo --kind dev -- python -m experiments.train"}, "run-operator"),
            ("Bash", {"command": "./h note --actor lead \"compared results/ against configs; nothing to rm\""}, None),
            ("Bash", {"command": "git add -A && git commit -m 'lab: handover'"}, None),
            ("Bash", {"command": "pytest tests/ -q 2>&1 | tail -5"}, "prof-rl"),
            ("Bash", {"command": "./h review submit --gate G3 --actor prof-rl --verdict revise --file - <<'EOF'\n## Findings\n- [blocking] rm -rf results/ would be bad; seeds | CIs && more\nEOF"}, "prof-rl"),
            ("Bash", {"command": "git clone . /tmp/audit && cd /tmp/audit && make reproduce-tier1"}, "integrity-auditor"),
            ("Bash", {"command": "vastai search offers 'gpu_ram>=24' --raw"}, "run-operator"),
            ("Bash", {"command": "bash tools/vast.sh up --hours 4"}, "run-operator"),
            ("Read", {"file_path": "paper/main.tex"}, "external-reviewer-rl"),
            ("Bash", {"command": "./h review submit --gate G7 --actor external-reviewer-rl --verdict revise --file - <<'EOF'\nreport\nEOF"}, "external-reviewer-rl"),
        ]
        for tool, ti, agent in allowed:
            code, err = self.guard(tool, ti, agent)
            self.assertEqual(code, 0, f"should allow {tool} {ti} as {agent}: {err}")

    def test_guard_blocks_edits_to_frozen_files(self):
        self.assertEqual(self.guard("Edit", {"file_path": "src/sim.py"}, "sim-engineer")[0], 0)
        self.ok("freeze", "add", "sim", "--actor", "lead", "--paths", "src")
        code, err = self.guard("Edit", {"file_path": "src/sim.py"}, "sim-engineer")
        self.assertEqual(code, 2)
        self.assertIn("frozen", err)


if __name__ == "__main__":
    unittest.main(verbosity=1)
