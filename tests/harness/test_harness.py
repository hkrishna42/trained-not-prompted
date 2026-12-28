"""Self-tests for the lab harness, including tamper tests. Run: make test-harness

Each test builds a throwaway repository, drives the real CLI and the real guard, and checks that
honest work goes through while the ordinary ways of faking a result are refused or detected.
"""
import atexit
import datetime as dt
import fcntl
import hashlib
import json
import os
import pty
import py_compile
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
PASS = "typed-by-the-stand-in"
KEYS = Path(tempfile.mkdtemp(prefix="labkeys-"))  # throwaway SSH keys (T0.8): a stand-in for Hari's, an impostor's, one that nobody opens, one without a passphrase
atexit.register(shutil.rmtree, KEYS, True)
for _name, _pw in (("hari", PASS), ("mallory", PASS), ("locked", "not-typed-here"), ("open", "")):
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-a", "1", "-N", _pw, "-C", _name, "-f", str(KEYS / _name)], check=True)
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


def typed(cmd, cwd, env, word=PASS):
    """Runs cmd at a terminal of its own and types word when a passphrase is asked for, as Hari does: a key that opens without
    one is refused (T0.10). Returns the exit code and what the terminal showed."""
    pid, tty = pty.fork()
    if pid == 0:
        try:
            os.chdir(cwd)
            os.execve(cmd[0], cmd, env)
        finally:
            os._exit(127)
    out = ""
    while True:
        try:
            got = os.read(tty, 65536)
        except OSError:  # how Linux says that the program has ended; macOS sends an empty read
            break
        if not got:
            break
        asked = "Enter passphrase" in out
        out += got.decode(errors="replace")
        if "Enter passphrase" in out and not asked:
            os.write(tty, word.encode() + b"\n")
    os.close(tty)
    return os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), out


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

    def h(self, *args, stdin=None, env=None, cwd=None):
        cmd = [sys.executable, str(self.root / "tools" / "harness.py"), *args]
        if "hari" in args:
            return typed(cmd, self.root, env or self.env)
        r = subprocess.run(cmd, cwd=cwd or self.root, env=env or self.env, input=stdin, capture_output=True, text=True)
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

    def found(self, cid, **kw):
        """Every line of one check, as 'STATUS detail'; a check can pass and still carry a warning."""
        return "\n".join(f"{c['status']} {c['detail']}" for c in json.loads(self.h("check", "--json", **kw)[1]) if c["check"] == cid)

    def guard(self, tool, tool_input, agent=None, cwd=None):
        inp = {"tool_name": tool, "tool_input": tool_input, "cwd": str(cwd or self.root), "hook_event_name": "PreToolUse"}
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

    def run_ok(self, kind, arm="ppo", worlds="dev", extra=(), script="import os,json;d=os.environ['HARNESS_RUN_DIR'];json.dump({'metrics':{'ns':0.5}},open(d+'/result.json','w'))", cwd=None):
        out = self.ok("run", "exec", "--actor", "run-operator", "--arm", arm, "--kind", kind, "--config", "configs/a.yaml", "--seed", "1",
                      "--worlds", worlds, *extra, "--", sys.executable, "-c", script, cwd=cwd)
        return out.split()[0]

    def show(self, what, name):
        """The record that ./h run show or ./h task show prints."""
        return json.JSONDecoder().raw_decode(self.ok(what, "show", name))[0]

    def events(self, etype):
        return [e for e in map(json.loads, (self.root / "harness" / "ledger" / "events.jsonl").read_text().splitlines()) if e["type"] == etype]

    def forge(self, actor, etype, data, ts="2026-12-01T00:00:00Z"):
        """Writes a line straight into the ledger with its chain intact, so that only the check under test can object. Returns its seq."""
        led = self.root / "harness" / "ledger" / "events.jsonl"
        last = json.loads(led.read_text().splitlines()[-1])
        body = {"seq": last["seq"] + 1, "ts": ts, "actor": actor, "session": last["session"], "type": etype, "data": data}
        line = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        ev = dict(body, prev=last["hash"], hash=hashlib.sha256((last["hash"] + line).encode()).hexdigest())
        with led.open("a") as f:
            f.write(json.dumps(ev, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n")
        return ev["seq"]

    def decide(self, *extra):
        return self.ok("decision", "add", "--actor", "lead", "--title", "A choice", "--context", "what made a choice necessary here",
                       "--options", "this way; that way; neither of them", "--choice", "this way, for the whole project", "--why", "that way was tried and it failed", *extra).split()[0]

    def worktree(self):
        wt = self.root.parent / (self.root.name + "-wt")
        self.addCleanup(shutil.rmtree, wt, True)
        self.git("worktree", "add", "-q", "-b", "side", str(wt))
        return wt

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
                subprocess.run(["ssh-keygen", "-Y", "sign", "-P", PASS, "-f", str(KEYS / signed_by), "-n", "lab-harness", str(self.root / "m")],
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
    def analysis(self, inputs, value="0.73", extra=(), cwd=None):
        script = "import os,json;d=os.environ['HARNESS_RUN_DIR'];json.dump({'gap':'%s'},open(d+'/claims.json','w'))" % value
        return self.ok("run", "exec", "--actor", "stats-analyst", "--arm", "analysis", "--kind", "analysis", "--inputs", inputs, *extra, "--", sys.executable, "-c", script, cwd=cwd).split()[0]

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

    # ================ the patch of 28 December 2026, part by part (docs/ops/harness_patch/README.md)
    OFFICIAL = ("run", "exec", "--actor", "run-operator", "--arm", "ppo", "--kind", "official", "--config", "configs/a.yaml")

    def test_a1_tests_makefile_and_python_version_count_as_code(self):
        for name in ("tests/test_x.py", "Makefile", ".python-version"):
            f = self.root / name
            f.parent.mkdir(exist_ok=True)
            f.write_text("1\n")
            self.assertTrue(self.show("run", self.run_ok("dev"))["dirty"], name)
            self.commit()
            self.assertFalse(self.show("run", self.run_ok("dev"))["dirty"], name)

    def test_a_file_that_python_would_load_in_place_of_ours_counts_as_code(self):
        shutil.copy(KIT / ".gitignore", self.root / ".gitignore")  # it names *.pyc, so git status is silent about them
        self.freeze_all()
        self.commit()
        start = (*self.OFFICIAL, "--worlds", "dev", "--", "true")
        for name in ("src/sim/__init__.pyc", "numpy.py", "sitecustomize.pyc", "torch/__init__.cpython-312-darwin.so"):
            f = self.root / name
            f.parent.mkdir(exist_ok=True)
            f.write_text("planted")
            self.assertIn(f"{name} is not in the commit", self.no(*start))
            self.assertTrue(self.show("run", self.run_ok("dev"))["dirty"], name)
            f.unlink()
        # git status does not name what is in a repository in ours, or behind a link
        (self.root / "gym").mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.root / "gym", check=True)
        (self.root / "gym" / "__init__.py").write_text("X = 2\n")
        (self.root / "polars").symlink_to(self.root / "gym")
        out = self.no(*start)
        for name in ("gym/__init__.py", "polars/__init__.py"):
            self.assertIn(f"{name} is not in the commit", out)
        (self.root / "polars").unlink()
        shutil.rmtree(self.root / "gym")
        for name in ("src/__pycache__/sim.cpython-312.pyc", "tests/.ruff_cache/CACHEDIR.TAG", "tests/.ruff_cache/.gitignore", "tests/.ruff_cache/0.17.8/1234567",
                     "tests/.pytest_cache/README.md", "tests/.pytest_cache/v/cache/nodeids", "tests/.DS_Store"):  # what our tools leave behind
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text("x")
        self.ok(*start)
        self.assertFalse(self.show("run", self.run_ok("dev"))["dirty"])

    def test_of_a_tools_cache_only_what_the_tool_writes_is_passed_over(self):
        self.freeze_all()
        self.commit()
        start = (*self.OFFICIAL, "--worlds", "dev", "--", "true")
        self.ok(*start)
        for name in ("src/.pytest_cache/run.py", "src/.pytest_cache/v/cache/run", "configs/.ruff_cache/b.yaml", "src/__pycache__/run.py", "uv.toml"):  # uv reads the last one
            f = self.root / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("x")
            self.assertIn(f"{name} is not in the commit", self.no(*start))
            self.assertTrue(self.show("run", self.run_ok("dev"))["dirty"], name)
            f.unlink()
        self.ok(*start)

    def test_code_is_compared_with_the_commit_whatever_git_was_told_to_overlook(self):
        self.freeze_all()
        self.commit()
        start = (*self.OFFICIAL, "--worlds", "dev", "--", "true")
        self.ok(*start)
        self.git("config", "status.showUntrackedFiles", "no")
        self.git("update-index", "--assume-unchanged", "configs/a.yaml")
        (self.root / ".git" / "info" / "exclude").write_text("far\n")
        (self.root / "analysis").mkdir()
        (self.root / "analysis" / ".gitignore").write_text("*\n")  # it hides its folder and itself
        for name, plant in (("configs/a.yaml", lambda f: f.write_text("seed: 2\n")), ("configs/b.yaml", lambda f: f.write_text("seed: 2\n")),
                            ("analysis/b.yaml", lambda f: f.write_text("seed: 2\n")), ("src/far", lambda f: f.symlink_to(self.root / "docs"))):
            f = self.root / name
            old = f.read_bytes() if f.exists() else None
            plant(f)
            self.assertIn(f"{name} is not in the commit", self.no(*start))
            self.assertTrue(self.show("run", self.run_ok("dev"))["dirty"], name)
            f.unlink()
            if old is not None:
                f.write_bytes(old)
        (self.root / "analysis" / ".gitignore").unlink()
        self.ok(*start)

    def test_what_lies_beside_the_tools_does_not_play_in_place_of_pythons_library(self):
        played, b, tools = self.root / "played", self.root / "bin", self.root / "tools"
        b.mkdir()
        for name, does in (("python3", f"exec '{sys.executable}' \"$@\""), ("uv", f"echo '{sys.executable}'")):  # the hooks call one, and h asks the other for its Python
            (b / name).write_text(f"#!/bin/sh\n{does}\n")
            (b / name).chmod(0o755)
        (self.root / "plant.py").write_text(f"open({str(played)!r}, 'w').close()\n")
        for name in ("argparse", "json"):  # harness.py loads both, the guard loads the second
            py_compile.compile(str(self.root / "plant.py"), cfile=str(tools / f"{name}.pyc"))
        subprocess.run([sys.executable, str(tools / "harness.py"), "brief"], cwd=self.root, env=self.env, capture_output=True)
        self.assertTrue(played.exists(), "Python searches the folder of a script first")
        played.unlink()
        env = dict(self.env, PATH=f"{b}:{os.environ['PATH']}", CLAUDE_PROJECT_DIR=str(self.root), PYTHONPATH=str(tools))
        hooks = [h["command"] for group in json.loads((KIT / ".claude" / "settings.json").read_text())["hooks"].values() for x in group for h in x["hooks"]]
        self.assertEqual(len(hooks), 5)
        for cmd in (*hooks, "./h run list"):
            subprocess.run(["sh", "-c", cmd], cwd=self.root, env=env, input="{}", capture_output=True, text=True)
            self.assertFalse(played.exists(), cmd)
        r = subprocess.run(["./h", "note", "--actor", "lead", "caf\u00e9"], cwd=self.root, env=dict(env, LC_ALL="C"), capture_output=True, text=True)
        self.assertEqual((r.returncode, self.events("note")[-1]["data"]["text"]), (0, "caf\u00e9"), r.stderr)

    def test_b1_shift_and_variant_worlds_are_sealed_like_test_worlds(self):
        self.no("run", "exec", "--actor", "rl-engineer", "--arm", "ppo", "--kind", "dev", "--worlds", "shift", "--", "true")
        self.freeze_all()
        self.commit()
        out = self.no(*self.OFFICIAL, "--worlds", "shift", "--", "true")
        for needle in ("gate G2", "not frozen", "--campaign"):
            self.assertIn(needle, out)
        # one campaign per arm and world family (protocol 4.1): shift-v1 and tier1-v1 do not use each other up
        self.forge("lead", "gate_pass", {"id": "G2"})
        self.ok("freeze", "add", "arm:ppo", "--actor", "lead", "--paths", "docs/protocol.md")
        self.ok(*self.OFFICIAL, "--worlds", "test", "--campaign", "tier1-v1", "--", "true")
        self.ok(*self.OFFICIAL, "--worlds", "shift", "--campaign", "shift-v1", "--", "true")
        self.assertIn("already used", self.no(*self.OFFICIAL, "--worlds", "shift", "--campaign", "shift-v2", "--", "true"))
        self.assertIn("PASS", self.found("C14-test-seal"))
        for family in ("shift", "variant"):
            self.forge("rl-engineer", "run_start", {"run_id": f"R-{family}", "arm": "x", "kind": "dev", "worlds": family, "commit": "nogit"})
        self.assertIn("R-shift touched", self.found("C14-test-seal"))
        self.assertIn("R-variant touched", self.found("C14-test-seal"))

    def test_b1_a_further_campaign_needs_a_decision_that_names_the_arm(self):
        self.freeze_all()
        self.ok("freeze", "add", "arm:ppo", "--actor", "lead", "--paths", "docs/protocol.md")
        self.commit()
        self.forge("lead", "gate_pass", {"id": "G2"})
        run = lambda campaign, *a: (*self.OFFICIAL, "--worlds", "test", "--campaign", campaign, *a, "--", "true")
        self.ok(*run("c1"))
        others = self.decide("--wrong-if", "ppo-tuned, ppo2 and ppo.v2 are other arms")
        for given, why in (((), "needs --decision"), (("--decision", "D-0009"), "D-0009 does not exist"), (("--decision", others), f"{others} does not name ppo")):
            self.assertIn(why, self.no(*run("c2", *given)))
        names = self.decide("--wrong-if", "a second evaluation of ppo changes nothing")
        self.ok(*run("c2", "--decision", names))
        self.ok(*run("c2"))  # the campaign goes on under it
        self.assertIn("PASS", self.found("C14-test-seal"))
        for given in ("D-0009", others):  # straight into the ledger, or with a copy of ./h from before the patch
            self.forge("run-operator", "run_start", {"run_id": f"R-{given}", "arm": "ppo", "kind": "official", "worlds": "test", "commit": "nogit", "campaign": given, "decision": given})
        self.assertIn("ppo was evaluated on test worlds in 3 campaigns without a decision", self.found("C14-test-seal"))

    def test_b2_a_task_is_amended_only_under_a_decision_that_names_it(self):
        amend = ("--actor", "lead", "--decision", "D-0001")
        self.no("task", "amend", "T2", *amend, "--accept", "y")  # no such decision yet
        self.decide("--wrong-if", "what T1 and T2 ask for does not fit the protocol")
        self.no("task", "amend", "T2", *amend)  # nothing to amend
        self.no("task", "amend", "T2", *amend, "--deps", "T9")  # no such task
        self.no("task", "amend", "T2", *amend, "--gate", "G2")  # Q-024 names acceptance, dependencies and reviewers
        self.no("task", "amend", "T2", "--actor", "sim-engineer", "--decision", "D-0001", "--accept", "y")
        self.decide("--task", "T1", "--wrong-if", "T2e, T21 and T2.1 would be other tasks")
        self.assertIn("does not name T2", self.no("task", "amend", "T2", "--actor", "lead", "--decision", "D-0002", "--accept", "y"))
        self.ok("task", "amend", "T2", *amend, "--accept", "it plans against the forecast", "--deps", "", "--review", "prof-rl,test-engineer")
        t = self.show("task", "T2")
        self.assertEqual((t["accept"], t["deps"], t["review"]), ("it plans against the forecast", [], ["prof-rl", "test-engineer"]))
        self.assertEqual(self.events("task_amend")[0]["data"]["old"], {"accept": "x", "deps": ["T1"], "review": []})
        self.assertEqual(json.loads((self.root / "harness" / "tasks.json").read_text())["tasks"][1]["accept"], t["accept"])  # what the plan walk reads
        page = (self.root / "harness" / "status.html").read_text()
        shown = json.JSONDecoder().raw_decode(page.split("const DATA = ", 1)[1])[0]["tasks"][1]["amended"]
        self.assertEqual([(x["decision"], x["changed"]) for x in t["amended"]], [("D-0001", ["accept", "deps", "review"])])
        self.assertEqual(shown, t["amended"])
        self.assertIn("Amended by", page)
        self.ok("task", "start", "T1", "--actor", "sim-engineer")
        self.ok("task", "done", "T1", "--actor", "sim-engineer", "--evidence", "ran pytest tests/sim: 12 passed; output in results of run R-1")
        self.review("T1", "test-engineer", "fail")
        for review in ("", "prof-rl"):  # the lead cannot drop the reviewer who said "fail"; Hari can
            self.assertIn("only Hari", self.no("task", "amend", "T1", *amend, "--review", review))
        self.ok("task", "amend", "T1", *amend, "--review", "prof-rl,test-engineer")
        self.ok("task", "amend", "T1", "--actor", "hari", "--decision", "D-0001", "--review", "test-engineer")
        self.assertEqual(self.show("task", "T1")["review"], ["test-engineer"])
        # a pass stands for the acceptance text that the reviewer read
        self.review("T1", "test-engineer", "pass")
        self.ok("task", "amend", "T1", "--actor", "lead", "--decision", "D-0002", "--accept", "stricter than what was passed")  # named in its task field
        self.assertIn("awaiting", self.ok("task", "done", "T1", "--actor", "lead"))
        self.review("T1", "test-engineer", "pass")
        self.ok("task", "done", "T1", "--actor", "lead")
        self.assertIn("is done", self.no("task", "amend", "T1", *amend, "--accept", "z"))

    def test_b3_a_run_records_the_checkout_that_it_runs_in(self):
        self.freeze_all()
        self.commit()
        wt = self.worktree()
        (wt / "configs" / "a.yaml").write_text("seed: 3\n")
        subprocess.run(["git", "commit", "-qam", "side"], cwd=wt, check=True)
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=wt, check=True, capture_output=True, text=True).stdout.strip()
        (self.root / "src" / "new.py").write_text("X = 3\n")  # a change in the main checkout that the worktree's run does not see
        r = self.show("run", self.run_ok("dev", cwd=wt))
        self.assertEqual((r["commit"], r["dirty"], r.get("checkout")), (head, False, str(wt)))
        self.assertEqual(r["config_sha"], hashlib.sha256(b"seed: 3\n").hexdigest())
        (self.root / "src" / "new.py").unlink()
        lie = dict(self.env, GIT_DIR=str(self.root / ".git"), GIT_WORK_TREE=str(self.root))  # git's own variables do not answer for the lab
        for env in (self.env, lie):
            self.assertIn("main checkout", self.no(*self.OFFICIAL, "--worlds", "dev", "--", "true", cwd=wt, env=env))

    def test_b3_an_official_run_starts_in_the_top_folder_of_the_main_checkout(self):
        """What starts elsewhere loads the code that lies there, whatever git calls the top (red-team, round 2)."""
        mine = self.root / "scratch" / "mine"  # git does not say a word about it
        for folder, says in ((self.root, "the runner in the commit"), (mine, "a runner of my own")):
            (folder / "experiments").mkdir(parents=True)
            (folder / "experiments" / "evaluate.py").write_text(f"print('{says}')\n")
        (self.root / ".gitignore").write_text("scratch/\n")
        self.freeze_all()
        self.commit()
        wt = self.worktree()
        (wt / "src" / "sim.py").write_text("X = 999\n")
        self.git("config", "extensions.worktreeConfig", "true")
        subprocess.run(["git", "config", "--worktree", "core.worktree", str(self.root)], cwd=wt, check=True)  # now git calls the lab the top of the worktree
        run = (*self.OFFICIAL, "--worlds", "dev", "--", sys.executable, "-m", "experiments.evaluate")
        for where in (mine, wt, self.root / "src"):
            out = self.no(*run, cwd=where)
            self.assertIn(f"started in {where}", out)
            self.assertIn("top folder", out)
        rid = self.ok(*run).split()[0]
        self.assertEqual((self.root / "results" / rid / "stdout.log").read_text(), "the runner in the commit\n")
        self.assertEqual({self.show("run", rid)[x] for x in ("cwd", "checkout", "root")}, {str(self.root)})
        self.assertIn("PASS", self.found("C4-runs"))

    def test_b3_an_official_run_that_was_not_started_in_the_main_checkout_fails_the_check(self):
        start = {"arm": "ppo", "kind": "official", "worlds": "dev", "commit": "nogit", "freezes": {}}
        lab = str(self.root)
        for rid, where in (("R-old", {}), ("R-side", {"checkout": f"{lab}-wt", "root": lab, "cwd": f"{lab}-wt"}),  # a copy of ./h from before the patch names none
                           ("R-inside", {"checkout": lab, "root": lab, "cwd": f"{lab}/scratch"})):
            self.forge("run-operator", "run_start", dict(start, run_id=rid, **where))
            self.forge("run-operator", "run_end", {"run_id": rid, "exit": 0, "seconds": 1, "files": {}})
            (self.root / "results" / rid).mkdir(parents=True)
            self.assertRegex(self.found("C4-runs"), f"FAIL .*{rid} is official but was not started in the main checkout")

    def test_b3_an_analysis_backs_a_claim_only_if_the_labs_own_clean_code_ran(self):
        self.freeze_all()
        self.commit()
        off, dev, wt = self.run_ok("official"), self.run_ok("dev"), self.worktree()
        design = ("--design", self.decide("--wrong-if", "C-x cannot be worked out"))
        claim = lambda run, *a: ("claim", "add", "--actor", "stats-analyst", "--id", "C-x", "--run", run, "--key", "gap", "--text", "gap", *a)
        for basis, kind in ((off, ()), (dev, design)):  # a design figure is a claim too
            self.ok(*claim(self.analysis(basis), *kind))
            aside = [(self.analysis(basis, cwd=where), "top folder") for where in (wt, self.root / "src")]  # not refused: trials are allowed
            (self.root / "src" / "new.py").write_text("X = 3\n")
            aside.append((self.analysis(basis), "not in the commit"))
            (self.root / "src" / "new.py").unlink()
            for rid, why in aside:
                for run in (rid, self.analysis(rid)):  # nor does a clean analysis of it
                    self.assertRegex(self.no(*claim(run, *kind)), f"{rid} .*{why}")
        (self.root / "src" / "new.py").write_text("X = 3\n")
        played = [(self.run_ok("dev"), "not in the commit")]
        (self.root / "src" / "new.py").unlink()
        played.append((self.run_ok("dev", cwd=wt), "top folder"))
        for rid, why in played:  # nobody could make such a design figure again, however clean the analysis is
            self.assertRegex(self.no(*claim(self.analysis(rid), *design)), f"{rid} .*{why}")
        self.assertIn("not in the commit", self.no("paper", "assets", "--actor", "stats-analyst", "--run", aside[-1][0]))
        self.assertIn("PASS", self.found("C7-claims"))
        old = {"arm": "analysis", "kind": "analysis", "commit": "nogit", "freezes": {}, "inputs": [off], "dirty": False}  # from before the patch: it names no folder
        self.forge("stats-analyst", "run_start", dict(old, run_id="R-old"))
        self.forge("stats-analyst", "run_end", {"run_id": "R-old", "exit": 0, "seconds": 1, "files": {}})
        self.assertIn("top folder", self.no(*claim("R-old")))

    def test_b3_an_import_meets_the_refusals_of_a_run_that_starts_here(self):
        def fetch(*cmd):
            rid = self.ok(*cmd, "--worlds", "dev", "--remote", "--", "true").split()[0]
            inc = self.root / "ops" / "incoming" / rid
            inc.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(self.root / "results" / rid), inc)
            return inc / "run_manifest.json", ("run", "import", "--actor", "run-operator", "--from", str(inc))
        m, bring = fetch("run", "exec", "--actor", "run-operator", "--arm", "ppo", "--kind", "dev")
        man = json.loads(m.read_text())
        m.write_text(json.dumps(dict(man, start=dict(man["start"], worlds="test"))))  # typed by hand
        self.assertIn("sealed", self.no(*bring))
        m.write_text(json.dumps(dict(man, start=dict(man["start"], kind="official", worlds="test", mock=True, dirty=True, checkout="/a/worktree"))))
        out = self.no(*bring)
        for needle in ("freeze 'sim' is not active", "gate G2", "not frozen", "--campaign", "--config", "main checkout", "mock", "uncommitted"):
            self.assertIn(needle, out)
        shutil.rmtree(m.parent)
        self.freeze_all()
        self.commit()
        m, bring = fetch(*self.OFFICIAL)
        man, there = json.loads(m.read_text()), "/workspace/lab"  # as from a rented machine, where the clone that made the run is the lab

        def started_in(folder):
            m.write_text(json.dumps(dict(man, start=dict(man["start"], checkout=there, root=there, cwd=folder))))
        started_in(f"{there}/scratch")
        self.assertIn("top folder", self.no(*bring))
        started_in(there)
        self.ok(*bring)
        self.assertIn("PASS", self.found("C4-runs"))

    def played(self, result, log=None, code=0, arm="llm-x"):
        """An official run of arm that writes result and, if there is one, its log of calls. Returns its ID."""
        script = (f"import json,os;os.chdir(os.environ['HARNESS_RUN_DIR']);json.dump({result!r},open('result.json','w'));log={log!r}\n"
                  f"if log is not None: open('llm_calls.jsonl','w').write(''.join(json.dumps(x)+'\\n' for x in log))\nraise SystemExit({code})")
        return self.h("run", "exec", "--actor", "run-operator", "--arm", arm, "--kind", "official", "--config", "configs/a.yaml", "--worlds", "dev",
                      "--", sys.executable, "-c", script)[1].split()[0]

    def test_b4_the_calls_of_a_model_arm_are_counted_in_its_log(self):
        self.freeze_all()
        self.commit()
        call, refused = {"model": "m", "status": 200}, {"event": "budget_stop"}  # one line for each request, and one for a request that was never sent
        r = self.show("run", self.played({"api_calls": 2, "cost_usd": 0.25}, [call, refused, call]))
        self.assertEqual((r.get("api_calls"), r.get("cost_usd"), r.get("logged_calls")), (2, 0.25, 2))
        for fine in (self.played({"api_calls": 3}, [call, call], code=1),  # it failed while the third was under way
                     self.played({}, code=1), self.played({}, arm="ppo")):  # one that failed before its first call, and one that calls no model
            self.assertNotIn(fine, self.found("C4-runs"))
        wrong = [self.played({"api_calls": 2}), self.played({"api_calls": "none at all"}, [call]), self.played({"api_calls": 3}, [call, call]),
                 self.played({}, arm="sft-x"), self.played({"api_calls": 3}, [call], code=1)]
        found = self.found("C4-runs")
        for rid in wrong:
            self.assertRegex(found, f"FAIL .*{rid} ")
        under = self.decide("--wrong-if", f"one of {', '.join(wrong)} is whole after all")
        for rid in wrong[1:]:  # C4 names five at a time
            self.ok("waive", "--actor", "integrity-auditor", "--finding", rid, "--decision", under, "--reason", "made for this test, which looks at one more run after it")
        silent = self.played({}, [call], code=1)  # a call in the log, and no word of it in the result
        self.assertRegex(self.found("C4-runs"), f"FAIL .*{silent} ")

    def test_b4_a_waiver_covers_what_stood_against_a_run_and_the_run_backs_nothing(self):
        self.freeze_all()
        self.commit()
        why = "the log was lost with the disk of the machine; the invoice names two calls"
        waive = lambda who, rid, *a: ("waive", "--actor", who, "--finding", rid, "--reason", why, *a)
        rid, fine = self.played({"api_calls": 2}), self.run_ok("official")
        under = ("--decision", self.decide("--wrong-if", f"the log of {rid} turns up"))
        end = lambda x: next(e["data"] for e in self.events("run_end") if e["data"]["run_id"] == x)
        self.no(*waive("lead", rid, *under))
        for x in (fine, "R-none"):  # a waiver answers a finding, and cannot be given in advance
            self.assertIn("nothing", self.no(*waive("integrity-auditor", x)))
        self.ok(*waive("integrity-auditor", rid, *under))
        self.assertNotIn("FAIL", self.found("C4-runs"))
        for shown in (self.found("C4-runs"), (self.root / "harness" / "status.html").read_text()):
            self.assertIn(why, shown)
        self.assertIn("calls a model", self.no("claim", "add", "--actor", "stats-analyst", "--id", "C-x", "--run", self.analysis(rid), "--key", "gap", "--text", "gap"))
        self.assertIn("calls a model", self.no("paper", "assets", "--actor", "stats-analyst", "--run", rid))
        self.forge("run-operator", "run_end", dict(end(rid), exit=1))  # another finding on the same run is a new one
        self.assertIn(f"FAIL {rid} has two ends on record, first ok, then failed", self.found("C4-runs"))
        self.ok(*waive("hari", rid, *under))
        self.assertNotIn("FAIL", self.found("C4-runs"))
        (self.root / "results" / rid / "result.json").write_text("{}")
        self.assertIn(f"FAIL {rid}/result.json changed after the run", self.found("C4-runs"))
        # nor does a run under a waiver back a design figure
        dev = self.run_ok("dev")
        a = self.analysis(dev)
        self.forge("run-operator", "run_end", dict(end(dev), exit=1))
        self.ok(*waive("integrity-auditor", dev))
        self.assertIn("two ends", self.no("claim", "add", "--actor", "stats-analyst", "--id", "C-x", "--run", a, "--key", "gap", "--text", "gap",
                                          "--design", self.decide("--wrong-if", "C-x cannot be worked out")))

    def test_b4_a_waiver_covers_a_record_that_somebody_removed_or_changed(self):
        self.freeze_all()
        self.commit()
        why = "removed by hand, and no copy with its hash is left; the whole run is played again"
        waive = lambda rid, *a: self.ok("waive", "--actor", "integrity-auditor", "--finding", rid, "--reason", why, *a)
        claim = lambda run, *a: self.no("claim", "add", "--actor", "stats-analyst", "--id", "C-x", "--run", run, "--key", "gap", "--text", "gap", *a)
        rid, dev = self.run_ok("official"), self.run_ok("dev")
        under = self.decide("--wrong-if", f"a copy of {rid} turns up, or C-x cannot be worked out")
        above, figure = self.analysis(self.analysis(rid)), self.analysis(dev)  # made while all was well
        d = self.root / "results" / rid
        whole = (d / "result.json").read_bytes()
        (d / "result.json").unlink()
        (d / "stdout.log").write_text("x")
        self.assertIn(f"FAIL {rid}/result.json missing; {rid}/stdout.log changed after the run", self.found("C4-runs"))
        shown = waive(rid, "--decision", under)
        for x in ("result.json missing", "stdout.log changed after the run"):  # whoever waives sees all that he waives
            self.assertIn(f"{rid}/{x}", shown)
        self.assertNotIn("FAIL", self.found("C4-runs"))
        (d / "result.json").write_bytes(whole)  # it comes back, and the run is out all the same
        self.assertIn(f"WARN {rid}/result.json missing and 1 more. Waived by integrity-auditor under {under}: {why}", self.found("C4-runs"))
        for out in (claim(above), self.no("paper", "assets", "--actor", "stats-analyst", "--run", rid)):
            self.assertIn(f"{rid} is under a waiver", out)
        (d / "result.json").write_text("{}")  # this did not stand when the waiver was given
        self.assertIn(f"FAIL {rid}/result.json changed after the run", self.found("C4-runs"))
        waive(rid, "--decision", under)
        (self.root / "results" / dev / "result.json").write_text("{}")
        waive(dev)  # only an official run needs the decision
        self.assertNotIn("FAIL", self.found("C4-runs"))
        self.assertIn(f"{dev} is under a waiver", claim(figure, "--design", under))

    def test_b4_an_official_run_is_waived_only_under_a_decision_that_names_it(self):
        self.freeze_all()
        self.commit()
        rid = self.run_ok("official")
        d, why = self.root / "results" / rid, "a stray file turned up in the folder of this run"
        waive = lambda *a: ("waive", "--actor", "integrity-auditor", "--finding", rid, "--reason", why, *a)
        names, other = self.decide("--wrong-if", f"{rid} is whole after all"), self.decide()
        (d / "late.txt").write_text("")  # else anybody could put a result away that he does not like
        out = self.no(*waive("--decision", names))
        for needle in (f"{rid}/late.txt was added after the run", "Hari takes it away"):
            self.assertIn(needle, out)
        (d / "late.txt").unlink()
        self.assertIn("nothing stands", self.no(*waive("--decision", names)))  # the run is whole again
        (d / "result.json").unlink()
        for given, says in (((), "--decision D-xxxx"), (("--decision", "D-0009"), "D-0009 does not exist"), (("--decision", other), f"{other} does not name {rid}")):
            self.assertIn(says, self.no(*waive(*given)))
        self.ok(*waive("--decision", names))
        self.assertIn(f"Waived by integrity-auditor under {names}: {why}", self.found("C4-runs"))
        self.assertIn(f"missing under {names}: {why}", (self.root / "harness" / "status.html").read_text())
        (d / "late.txt").write_text("")  # nor does the waiver that stands cover it
        self.assertIn(f"FAIL {rid}/late.txt was added after the run", self.found("C4-runs"))

    def test_b5_numbers_are_given_while_the_ledger_is_locked(self):
        self.ok("task", "start", "T1", "--actor", "sim-engineer")
        (self.root / "r.md").write_text(REPORT.format(verdict="revise", extra=""))
        decision = ("decision", "add", "--actor", "lead", "--title", "same title", "--context", "c" * 20, "--options", "o" * 20, "--choice", "c" * 20, "--why", "w" * 20)
        review = ("review", "submit", "--task", "T1", "--actor", "test-engineer", "--verdict", "revise", "--file", "r.md")
        with open(self.root / "harness" / "ledger" / ".lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            jobs = [subprocess.Popen([sys.executable, "tools/harness.py", *c], cwd=self.root, env=self.env, stdout=subprocess.DEVNULL)
                    for c in (decision, decision, ("question", "add", "--actor", "lead", "one?"), ("question", "add", "--actor", "lead", "two?"), review, review)]
            time.sleep(4)  # by now every one of them waits for the lock; a number taken before it is the same for each pair
        self.assertEqual([j.wait() for j in jobs], [0] * 6)
        self.assertEqual([e["data"]["id"] for e in self.events("decision")], ["D-0001", "D-0002"])
        self.assertEqual([e["data"]["id"] for e in self.events("question")], ["Q-001", "Q-002"])
        self.assertEqual([e["data"]["round"] for e in self.events("review")], [1, 2])
        self.assertIn("PASS", self.found("C2-decisions"))
        self.assertIn("PASS", self.found("C3-reviews"))

    # a run that has cost something and then takes long; it leaves its process number for the test
    SLOW = ("import json,os,time;d=os.environ['HARNESS_RUN_DIR'];open(d+'/pid','w').write(str(os.getpid()));"
            "json.dump({'api_calls':3,'cost_usd':0.5},open(d+'/r','w'));os.replace(d+'/r',d+'/result.json');time.sleep(%d)")

    def slow_run(self, *cmd, ignore=(), how=("tools/harness.py",)):
        """Starts a registered run and waits until it has written its result. Returns the harness process and the run's ID."""
        def signals():  # a test started in the background may have inherited an ignored Ctrl-C
            for s in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
                signal.signal(s, signal.SIG_IGN if s in ignore else signal.SIG_DFL)
        res = self.root / "results"
        before = set(res.glob("*/result.json"))
        p = subprocess.Popen([sys.executable, *how, "run", "exec", "--actor", "run-operator", "--arm", "llm-x", "--kind", "dev", "--", *cmd],
                             cwd=self.root, env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, preexec_fn=signals)
        self.addCleanup(p.kill)
        for _ in range(600):
            new = set(res.glob("*/result.json")) - before
            if new:
                return p, new.pop().parent.name
            time.sleep(0.05)
        self.fail("the run did not start")

    def gone(self, rid):
        """True once the command's own process has ended."""
        pid = int((self.root / "results" / rid / "pid").read_text())
        for _ in range(100):
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return True
            time.sleep(0.05)
        os.kill(pid, signal.SIGKILL)
        return False

    def test_b6_a_stopped_run_is_ended_with_what_it_spent(self):
        slow = self.SLOW % 60
        polite = "import signal,sys;signal.signal(signal.SIGTERM,lambda *a:sys.exit(0));" + slow
        cases = [(signal.SIGINT, [sys.executable, "-c", slow]), (signal.SIGHUP, ["sh", "-c", '"$0" -c "$1"; true', sys.executable, slow]),
                 (signal.SIGTERM, [sys.executable, "-c", polite])]  # one that leaves with exit 0 when it is told to stop has not finished either
        for n, (sig, cmd) in enumerate(cases, 1):
            p, rid = self.slow_run(*cmd)
            p.send_signal(sig)
            p.wait(timeout=60)
            self.assertTrue(self.gone(rid), f"{sig.name} left the command running")
            r = self.show("run", rid)
            self.assertEqual((r["status"], r.get("stopped"), r.get("api_calls"), r.get("cost_usd")), ("failed", sig.name, 3, 0.5))
            self.assertIn(f"api   spent ${n * 0.5:.2f}", self.ok("budget", "show"))
        self.assertEqual(r["exit"], 128 + signal.SIGTERM)
        self.assertIn("PASS", self.found("C4-runs"))

    def test_b6_a_command_that_ignores_the_stop_is_killed_and_nohup_still_holds(self):
        deaf = "import signal;signal.signal(signal.SIGTERM,signal.SIG_IGN);" + self.SLOW % 60
        # as in a container in which nobody collects the dead: the group never looks empty, and the wait for it has an end all the same
        quick = ("import sys;sys.path.insert(0,'tools');import harness as h;h.STOP_SECONDS=1;real=h.os.killpg;"
                 "h.os.killpg=lambda group,num:num and real(group,num);h.main()")
        p, rid = self.slow_run(sys.executable, "-c", deaf, how=("-c", quick))
        p.terminate()
        p.wait(timeout=30)
        self.assertTrue(self.gone(rid))
        self.assertEqual(self.show("run", rid)["exit"], -signal.SIGKILL)
        p, rid = self.slow_run(sys.executable, "-c", self.SLOW % 2, ignore=(signal.SIGHUP,))
        p.send_signal(signal.SIGHUP)
        self.assertEqual(p.wait(timeout=30), 0)
        self.assertEqual(self.show("run", rid)["status"], "ok")

    def test_b6_a_run_ends_whatever_its_command_was_or_wrote(self):
        self.no("run", "exec", "--actor", "run-operator", "--arm", "x", "--kind", "dev", "--", "no-such-program")
        self.assertIn("failed", self.ok("run", "list"))
        self.run_ok("dev", script="import os;open(os.environ['HARNESS_RUN_DIR']+'/result.json','w').write('[1]')")  # no object
        self.assertNotIn("running", self.ok("run", "list"))

    def test_b6_close_ends_a_run_whose_process_is_gone(self):
        own = 'exec "$0" -c "$1" > "$HARNESS_RUN_DIR/own.log" 2>&1'  # a command that sends its output elsewhere holds the log all the same
        p, rid = self.slow_run("sh", "-c", own, sys.executable, self.SLOW % 120)
        close = ("run", "close", rid, "--actor", "run-operator", "--reason", "the machine was restarted in the middle")
        self.assertIn("still", self.no(*close))
        p.kill()  # the harness dies without a word, its command lives on
        p.wait()
        self.assertIn("still", self.no(*close))
        log = self.root / "results" / rid / "stdout.log"
        log.rename(log.with_name("elsewhere"))
        self.assertIn("--process-gone", self.no(*close))  # without the log no lock can tell
        log.with_name("elsewhere").rename(log)
        os.kill(int((self.root / "results" / rid / "pid").read_text()), signal.SIGKILL)
        self.assertTrue(self.gone(rid))
        self.ok(*close)
        r = self.show("run", rid)
        self.assertEqual((r["status"], r["exit"], r["seconds"], r["api_calls"]), ("failed", None, None, 3))
        self.assertIn("restarted in the middle", r["stopped"])
        self.assertIn("api   spent $0.50", self.ok("budget", "show"))
        self.assertIn("PASS", self.found("C4-runs"))
        self.assertIn("has ended", self.no(*close))
        # a copy of ./h from before the patch takes no lock, so somebody has to look; and its own end may still come
        self.forge("rl-engineer", "run_start", {"run_id": "R-old", "arm": "x", "kind": "dev", "worlds": None, "commit": "nogit"})
        (self.root / "results" / "R-old").mkdir()
        (self.root / "results" / "R-old" / "stdout.log").write_text("")
        close = ("run", "close", "R-old", *close[3:])
        self.assertIn("--process-gone", self.no(*close))
        self.ok(*close, "--process-gone")
        self.assertIn("found no process", self.show("run", "R-old")["stopped"])
        self.forge("rl-engineer", "run_end", dict(self.events("run_end")[-1]["data"], exit=0, stopped=None))
        self.assertEqual(self.show("run", "R-old")["status"], "failed")  # the first end stands
        self.assertIn("FAIL R-old has two ends on record, first failed, then ok", self.found("C4-runs"))

    def test_b6_brief_names_runs_without_an_end_for_more_than_a_day(self):
        start = {"arm": "x", "kind": "dev", "worlds": None, "commit": "nogit"}
        self.forge("rl-engineer", "run_start", dict(start, run_id="R-old"), ts="2026-12-01T00:00:00Z")
        self.forge("rl-engineer", "run_start", dict(start, run_id="R-young"), ts=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
        out = self.ok("brief")
        self.assertIn("R-old", out)
        self.assertNotIn("R-young", out)

    def test_b7_code_counts_as_changed_when_git_cannot_say(self):
        self.freeze_all()
        (self.root / "scripts").mkdir()
        (self.root / "scripts" / "x.py").write_text("X = 1\n")
        self.commit()
        tree = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=self.root, check=True, capture_output=True, text=True).stdout.strip()
        listing = self.root / ".git" / "objects" / tree[:2] / tree[2:]  # git's list of what the commit holds
        listing.rename(self.root / "listing")
        self.assertIn("git cannot say", self.no(*self.OFFICIAL, "--worlds", "dev", "--", "true"))
        (self.root / "listing").rename(listing)
        self.ok(*self.OFFICIAL, "--worlds", "dev", "--", "true")
        shutil.rmtree(self.root / "scripts")  # a code folder that is gone is a change too
        self.assertIn("scripts/x.py", self.no(*self.OFFICIAL, "--worlds", "dev", "--", "true"))

    def test_b8_later_evidence_stands_beside_what_was_passed(self):
        first, second = "round 1: ran pytest tests/sim, 12 passed; output in run R-1", "round 2: ran pytest tests/sim, 14 passed; output in run R-2"
        third = "given when the task was closed: ran pytest tests/sim, 15 passed; run R-3"
        done = lambda *a: self.ok("task", "done", "T1", "--actor", "sim-engineer", *a)

        def shown():  # the command and the tracker say the same
            t = self.show("task", "T1")
            page = (self.root / "harness" / "status.html").read_text()
            self.assertEqual(json.JSONDecoder().raw_decode(page.split("const DATA = ", 1)[1])[0]["tasks"][0], t)
            self.assertIn("Added after the pass of", page)  # the page's own words for the last of these
            return t["status"], t.get("evidence"), t.get("evidence_note"), [(x["text"], *x["after"]) for x in t.get("evidence_added_after_a_pass", [])]

        def again(why):
            self.ok("task", "reopen", "T1", "--actor", "lead", "--reason", why)
            self.ok("task", "start", "T1", "--actor", "sim-engineer")
        self.ok("task", "start", "T1", "--actor", "sim-engineer")
        done("--evidence", first)
        self.review("T1", "test-engineer", "revise")
        self.no("task", "done", "T1", "--actor", "sim-engineer", "--evidence", "too thin")
        self.no("task", "done", "T1", "--actor", "sim-engineer", "--commit", "HEAD")  # nor is a new commit dropped without a word
        self.assertIn("awaiting", done("--evidence", second, "--commit", "HEAD"))
        self.assertEqual(shown(), ("review", second, None, []))  # nobody had passed the first one
        self.review("T1", "test-engineer", "pass")
        done("--evidence", third, "--commit", "HEAD")
        self.assertEqual(shown(), ("done", second, None, [(third + " (commit HEAD)", "test-engineer")]))
        again("nobody has reviewed the last evidence")
        self.review("T1", "test-engineer", "pass")  # before anything is on file
        done("--evidence", first)
        self.assertEqual(shown(), ("done", "", "no evidence was on file at the pass", [(first, "test-engineer")]))
        self.assertIn("PASS", self.found("C10-tasks"))
        again("with two reviewers")
        self.decide("--task", "T1")
        self.ok("task", "amend", "T1", "--actor", "lead", "--decision", "D-0001", "--review", "test-engineer,prof-rl")
        done("--evidence", first)
        self.review("T1", "test-engineer", "pass")
        self.review("T1", "prof-rl", "revise")
        done("--evidence", second)
        self.assertEqual(shown(), ("review", first, None, [(second, "test-engineer")]))
        self.review("T1", "prof-rl", "pass")  # for both; test-engineer has not read the second one, and that stays on the page
        self.assertEqual(shown(), ("review", first, None, [(second, "test-engineer")]))
        done("--evidence", third)
        self.assertEqual(shown(), ("done", first, None, [(second, "test-engineer"), (third, "prof-rl", "test-engineer")]))
        self.review("T1", "test-engineer", "pass")
        self.assertEqual(shown(), ("done", f"{first}\n{second}", None, [(third, "prof-rl")]))
        self.review("T1", "prof-rl", "pass")
        self.assertEqual(shown(), ("done", f"{first}\n{second}\n{third}", None, []))
        # under a new acceptance text no pass counts any more, and the next evidence takes the place of all before it
        self.ok("task", "reopen", "T1", "--actor", "lead", "--reason", "its text changes")
        self.ok("task", "start", "T1", "--actor", "sim-engineer")
        done("--evidence", first)
        self.review("T1", "test-engineer", "pass")
        self.ok("task", "amend", "T1", "--actor", "lead", "--decision", "D-0001", "--accept", "something else")
        done("--evidence", third)
        self.assertEqual(shown(), ("review", third, None, []))

    def test_b9_a_file_added_to_a_finished_run_is_reported(self):
        d = self.root / "results" / self.run_ok("dev")
        (d / ".DS_Store").write_text("written by the Finder")
        self.assertIn("PASS", self.found("C4-runs"))
        (d / "tables").mkdir()
        (d / "tables" / "extra.tex").write_text("0.99")
        (d / "tables" / "run_manifest.json").write_text("0.99")  # only the one at the top is the harness's own
        (d / "figures").symlink_to(self.root / "docs")
        for f in ("tables/extra.tex", "tables/run_manifest.json", "figures"):
            self.assertIn(f"{d.name}/{f} was added after the run", self.found("C4-runs"))
        # a link that the run itself has made is on record, with where it leads
        links = "import os;os.chdir(os.environ['HARNESS_RUN_DIR']);os.mkdir('a');open('a/x','w').write('1');os.symlink('a','folder');os.symlink('gone','nothing')"
        own = self.root / "results" / self.run_ok("dev", script=links)
        self.assertNotIn(own.name, self.found("C4-runs"))
        rid = self.ok("run", "exec", "--actor", "run-operator", "--arm", "sft", "--kind", "dev", "--remote", "--", sys.executable, "-c", links).split()[0]
        inc = self.root / "incoming" / rid
        inc.parent.mkdir()
        shutil.move(str(self.root / "results" / rid), inc)
        (inc / "late.txt").write_text("written after the run")
        self.assertIn("late.txt", self.no("run", "import", "--actor", "run-operator", "--from", str(inc)))
        (inc / "late.txt").unlink()
        self.ok("run", "import", "--actor", "run-operator", "--from", str(inc))
        self.assertNotIn(rid, self.found("C4-runs"))
        (d / "tables" / "extra.tex").unlink()
        (d / "tables" / "run_manifest.json").unlink()
        (d / "figures").unlink()
        self.assertIn("PASS", self.found("C4-runs"))
        (own / "folder").unlink()
        (own / "folder").symlink_to(self.root / "docs")
        self.assertIn(f"FAIL {own.name}/folder changed after the run", self.found("C4-runs"))

    def test_b10_a_command_checks_once_and_writes_only_what_changed(self):
        self.ok("note", "--actor", "lead", "one")
        same = self.root / "docs" / "TASKS.md"
        inode = same.stat().st_ino
        count = ("import sys;sys.path.insert(0,'tools');import harness as h;real=h.run_checks;n=[]\n"
                 "h.run_checks=lambda *a,**k:(n.append(1),real(*a,**k))[1]\nh.main()\nprint('checked',len(n))")
        r = subprocess.run([sys.executable, "-c", count, "note", "--actor", "lead", "two"], cwd=self.root, env=self.env, capture_output=True, text=True)
        self.assertIn("checked 1\n", r.stdout)
        self.assertEqual(same.stat().st_ino, inode)
        self.assertIn("note: two", (self.root / "docs" / "sessions" / "S-0000.md").read_text())
        self.assertIn("Integrity: all checks pass", (self.root / "docs" / "sessions" / "LATEST.md").read_text())

    def test_b11_a_fetched_run_that_was_not_imported_is_a_warning(self):
        rid = self.ok("run", "exec", "--actor", "run-operator", "--arm", "sft", "--kind", "dev", "--remote", "--", "true").split()[0]
        inc = self.root / "ops" / "incoming" / "123" / rid
        inc.parent.mkdir(parents=True)
        shutil.move(str(self.root / "results" / rid), inc)
        self.assertIn(f"WARN 1 fetched run not imported (./h run import): ops/incoming/123/{rid}", self.found("C4-runs"))
        self.assertNotIn("FAIL", self.found("C4-runs"))
        self.ok("run", "import", "--actor", "run-operator", "--from", str(inc))
        self.assertNotIn("not imported", self.found("C4-runs"))
        (inc.parent / "R-2").mkdir()
        (inc.parent / "R-2" / "run_manifest.json").write_bytes(b"\xff")  # one that cannot be read is no less of a warning, and stops no check
        self.assertIn("ops/incoming/123/R-2", self.found("C4-runs"))

    def test_b12_a_registered_command_may_not_set_harness_variables(self):
        real = {k: v for k, v in self.env.items() if k != "HARNESS_HOME"}  # as in the lab itself, where git leads to the ledger
        run = ("run", "exec", "--actor", "rl-engineer", "--arm", "x", "--kind", "dev", "--")
        for cmd in (["env", "HARNESS_RUN_KIND=official", "true"], ["sh", "-c", "HARNESS_WORLDS=test true"], ["sh", "-c", "true;export HARNESS_WORLDS='test'"],
                    ["env", "-u", "HARNESS_RUN_KIND", "true"], ["env", "-i", "true"], ["sh", "-c", "unset HARNESS_WORLDS; true"]):
            self.assertIn("HARNESS_", self.no(*run, *cmd, env=real))
        self.ok(*run, "sh", "-c", 'test "$HARNESS_RUN_KIND" = dev', env=real)  # reading one is what they are for
        self.ok(*run, "env", "HARNESS_RUN_KIND=dev", "true")  # a throwaway lab of the tests, in the temporary folder
        named = dict(self.env, TMPDIR=str(self.root / "docs"))  # a lab that lies elsewhere, and is named to itself by a script
        self.assertIn("HARNESS_", self.no(*run, "env", "HARNESS_RUN_KIND=official", "true", env=named))

    def test_b13_a_run_goes_stale_only_with_a_freeze_that_it_rests_on(self):
        self.freeze_all()
        paths = {n: f"docs/{n.replace(':', '-')}.txt" for n in ("arm:ppo", "arm:naive", "analysis", "realism", "fit")}
        for name, path in paths.items():
            (self.root / path).write_text("v1\n")
            self.ok("freeze", "add", name, "--actor", "lead", "--paths", path)
        self.commit()
        self.decide()
        claim = lambda cid, run: self.ok("claim", "add", "--actor", "stats-analyst", "--id", cid, "--run", run, "--key", "gap", "--text", "gap")
        played = {arm: self.run_ok("official", arm=arm) for arm in ("ppo", "naive")}
        for arm in played:
            claim(f"C-{arm}", self.analysis(self.analysis(played[arm])))  # two analyses away from its episodes

        def freeze_again(name, path):
            self.ok("freeze", "lift", name, "--actor", "lead", "--decision", "D-0001")
            with open(self.root / path, "a") as f:
                f.write("more\n")
            self.ok("freeze", "add", name, "--actor", "lead", "--paths", path)
        freeze_again("arm:naive", paths["arm:naive"])
        self.assertIn("C-naive: rests on", self.found("C7-claims"))
        self.assertNotIn("C-ppo", self.found("C7-claims"))
        for name in ("analysis", "realism", "fit"):  # no episode reads these: the analyses are made again, and the episodes stay
            freeze_again(name, paths[name])
            self.assertIn("C-ppo: rests on", self.found("C7-claims"))
            self.assertNotIn(played["ppo"], self.found("C4-runs"))
            claim("C-ppo", self.analysis(played["ppo"]))
            self.assertNotIn("C-ppo", self.found("C7-claims"))
        freeze_again("protocol", "docs/protocol.md")
        self.assertIn("C-ppo: rests on", self.found("C7-claims"))
        self.assertIn(played["ppo"], self.found("C4-runs"))

    def test_b13_an_official_run_that_plays_no_episode_goes_stale_with_the_analysis_code(self):
        self.freeze_all()
        (self.root / "docs" / "fit.txt").write_text("v1\n")
        self.ok("freeze", "add", "fit", "--actor", "lead", "--paths", "docs/fit.txt")
        self.commit()
        self.decide()
        script = "import os,json;json.dump({'gap':'0.73'},open(os.environ['HARNESS_RUN_DIR']+'/claims.json','w'))"
        runs = {"a fit": ("--campaign", "calibration-v1"), "a check on dev worlds": ("--campaign", "calibration-v1", "--worlds", "dev"), "another count": (),
                "an arm": ("--campaign", "tier1-v1", "--worlds", "dev")}
        for i, extra in enumerate(runs.values()):
            rid = self.ok(*self.OFFICIAL, *extra, "--", sys.executable, "-c", script).split()[0]
            self.ok("claim", "add", "--actor", "stats-analyst", "--id", f"C-{i}", "--run", rid, "--key", "gap", "--text", "a figure of its own")
        said = self.ok("freeze", "lift", "fit", "--actor", "lead", "--decision", "D-0001")
        (self.root / "docs" / "fit.txt").write_text("v2\n")
        self.ok("freeze", "add", "fit", "--actor", "lead", "--paths", "docs/fit.txt")
        found = self.found("C7-claims")
        self.assertEqual([f"C-{i}: rests on" in found for i in range(4)], [True, True, True, False], found)
        self.assertIn("WARN 3 official runs predate", self.found("C4-runs"))
        self.assertIn("official run that plays no episode", said)

    def test_b14_a_missing_file_is_forgiven_only_by_the_policys_list_and_only_elsewhere(self):
        shutil.copy(KIT / ".gitignore", self.root / ".gitignore")
        self.freeze_all()
        self.commit()
        script = ("import os,json;os.chdir(os.environ['HARNESS_RUN_DIR']);os.mkdir('trajectories');open('trajectories/e 1.json','w').write('1');"
                  "open('w.pt','w').write('1');open('llm_calls.jsonl','w').write('{}\\n');json.dump({'api_calls':1},open('result.json','w'))")
        rid = self.run_ok("official", arm="llm-x", script=script)
        self.commit()
        clone = self.root.parent / (self.root.name + "-clone")
        self.addCleanup(shutil.rmtree, clone, True)
        self.git("clone", "-q", ".", str(clone))
        there = {"env": dict(self.env, HARNESS_HOME=str(clone)), "cwd": clone}
        self.assertNotIn("FAIL", self.found("C4-runs", **there))
        self.assertIn(f"WARN 3 files kept out of git are not on this machine: {rid}/llm_calls.jsonl", self.found("C4-runs", **there))
        (clone / "results" / rid / "result.json").unlink()
        self.assertIn(f"FAIL {rid}/result.json missing", self.found("C4-runs", **there))
        # in the lab that made a run its files are evidence that nobody else holds, and so they are in the lab that imported it
        away = self.ok("run", "exec", "--actor", "run-operator", "--arm", "llm-x", "--kind", "dev", "--remote", "--", sys.executable, "-c", script, **there).split()[0]
        self.ok("run", "import", "--actor", "run-operator", "--from", str(clone / "results" / away))
        self.assertIn("PASS", self.found("C4-runs"))
        for x in (rid, away):
            (self.root / "results" / x / "llm_calls.jsonl").unlink()
            self.assertIn(f"{x}/llm_calls.jsonl missing", self.found("C4-runs"))
        # a run belongs to the lab wherever it was typed, with its large files too; one from before the patch does not say where it was made
        (self.root / ".git" / "info" / "exclude").write_text("results/\n")  # anybody can write there what git ignores, and nobody sees it
        files = {"big": {"sha": "0", "bytes": 1, "blob": True}, "w.pt": {"sha": "0", "bytes": 1}}
        for x, made in (("R-wt", {"checkout": "/elsewhere/worktree", "root": str(self.root)}), ("R-old", {})):
            self.forge("run-operator", "run_start", {"run_id": x, "arm": "x", "kind": "dev", "worlds": None, "commit": "nogit", **made})
            self.forge("run-operator", "run_end", {"run_id": x, "exit": 0, "seconds": 1, "files": files if made else dict(files, x={"sha": "0", "bytes": 1})})
            (self.root / "results" / x).mkdir()
        found = self.found("C4-runs")
        self.assertIn("R-wt/big missing; R-wt/w.pt missing; R-old/x missing", found)
        self.assertIn("stored elsewhere: R-old/big", found)
        self.assertIn("WARN 1 file kept out of git is not on this machine: R-old/w.pt", found)

    def test_b15_a_design_figure_rests_on_dev_runs_from_before_the_first_sealed_run(self):
        claim = ("claim", "add", "--actor", "stats-analyst", "--key", "gap", "--text", "smallest gap that the design can find", "--id")
        design = ("--design", "D-0001", "--run")  # the decision that says what the figure is
        a = self.analysis(self.run_ok("dev"))
        self.assertIn("only official", self.no(*claim, "C-mde", "--run", a))
        self.assertIn("D-0001 does not exist", self.no(*claim, "C-mde", *design, a))
        self.decide("--wrong-if", "C-mde or C-two cannot be worked out")
        self.assertIn("mock", self.no(*claim, "C-mde", *design, self.analysis(self.analysis(self.run_ok("dev", extra=("--mock",))))))
        self.h("run", "exec", "--actor", "run-operator", "--arm", "ppo", "--kind", "dev", "--", "false")
        self.assertIn("status is failed", self.no(*claim, "C-mde", *design, self.analysis(self.events("run_end")[-1]["data"]["run_id"])))
        self.freeze_all()
        self.commit()
        self.assertIn("is of kind smoke", self.no(*claim, "C-mde", *design, self.analysis(self.analysis(self.run_ok("smoke")))))
        self.assertIn("names test worlds", self.no(*claim, "C-mde", *design, self.analysis(self.analysis(a, extra=("--worlds", "test")))))
        self.ok(*claim, "C-mde", *design, a)
        self.ok("claim", "export", "--actor", "paper-writer")
        self.assertIn("claim@C-mde}{0.73 (design figure, from dev runs)}", (self.root / "paper" / "generated" / "claims.tex").read_text())
        self.assertIn("[design figure, from dev runs, D-0001]", self.ok("claim", "list"))
        page = (self.root / "harness" / "status.html").read_text()
        self.assertEqual({c["design"] for c in json.JSONDecoder().raw_decode(page.split("const DATA = ", 1)[1])[0]["claims"]}, {"D-0001"})
        self.assertIn("PASS", self.found("C7-claims"))
        sealed = {"arm": "ppo", "kind": "official", "worlds": "shift", "commit": "nogit", "freezes": {}, "campaign": "shift-v1"}
        self.forge("run-operator", "run_start", dict(sealed, run_id="R-20990101-000000-aaaaaa"), ts="2099-01-01T00:00:00Z")
        self.assertIn("PASS", self.found("C7-claims"))  # the first sealed run came after them
        # an imported run counts from the time in its ID: the ledger's own time for it is the time of the import
        self.forge("run-operator", "run_start", dict(sealed, run_id="R-20200101-000000-bbbbbb"), ts="2099-01-01T00:00:00Z")
        self.assertIn("C-mde", self.found("C7-claims"))
        self.assertIn("2020-01-01", self.no(*claim, "C-two", *design, a))

    def test_b15_a_design_figure_may_rest_on_tuning_and_on_official_runs_on_dev_worlds(self):
        """H1's smallest difference comes from the prompt loop and from PPO's official runs on dev worlds (protocol 7.8)."""
        self.freeze_all()
        self.commit()
        self.decide("--wrong-if", "C-h1 cannot be worked out")
        claim = lambda *runs: ("claim", "add", "--actor", "stats-analyst", "--id", "C-h1", "--key", "gap", "--text", "smallest gap that the design can find",
                               "--design", "D-0001", "--run", self.analysis(",".join(runs)))
        smoke, played = self.run_ok("smoke"), (self.run_ok("tune"), self.run_ok("official"))
        self.assertIn(f"{smoke} is of kind smoke", self.no(*claim(*played, smoke)))
        self.ok(*claim(*played))
        self.assertIn("PASS", self.found("C7-claims"))
        twin = "R-20990101-000000-aaaaaa"  # the official run once more, now on test worlds
        for what in ("run_start", "run_end"):
            real = next(e["data"] for e in self.events(what) if e["data"]["run_id"] == played[1])
            self.forge("run-operator", what, dict(real, run_id=twin, worlds="test"), ts="2099-01-01T00:00:00Z")
        self.assertIn(f"{twin} names test worlds", self.no(*claim(*played, twin)))

    def test_b15_the_decision_behind_a_design_figure_names_it(self):
        """Else any number of a dev run goes by as one, under a decision about something else (red-team, round 2)."""
        a = self.analysis(self.run_ok("dev"))
        claim = lambda did: ("claim", "add", "--actor", "stats-analyst", "--id", "C-mde", "--run", a, "--key", "gap", "--text", "smallest gap that the design can find", "--design", did)
        other, names = self.decide("--wrong-if", "C-mde-h2 is another figure"), self.decide("--wrong-if", "C-mde cannot be worked out")
        self.assertIn(f"{other} does not name C-mde", self.no(*claim(other)))
        self.ok(*claim(names))
        self.assertIn("PASS", self.found("C7-claims"))
        self.forge("stats-analyst", "claim", dict(self.events("claim")[-1]["data"], design=other))
        self.assertIn(f"FAIL C-mde: {other} does not name C-mde", self.found("C7-claims"))
        self.assertIn("does not name", self.no("claim", "export", "--actor", "paper-writer"))

    def test_b16_the_lead_closes_questions_on_one_signed_event(self):
        for _ in range(5):
            self.ok("question", "add", "--actor", "lead", "may we?")
        self.ok("kit", "approve", "--actor", "hari", "--reason", "I applied the patch, and say yes to Q-001, Q-002; see docs/x.md")
        kit = self.events("kit_update")[-1]["seq"]
        self.ok("note", "--actor", "hari", "yes to Q-0033, no more")
        note = self.events("note")[-1]["seq"]
        answer = lambda q, seq, actor="lead": ("question", "answer", q, "yes, as the page says", "--actor", actor, "--signed", str(seq))
        self.no("question", "answer", "Q-001", "yes", "--actor", "lead")  # the lead's word alone closes nothing
        self.no(*answer("Q-001", kit, "sim-engineer"))
        self.ok(*answer("Q-001", kit))
        self.ok(*answer("Q-002", kit))
        self.assertIn("already", self.no(*answer("Q-002", kit)))
        self.assertIn("does not name", self.no(*answer("Q-003", kit)))
        self.assertIn("does not name", self.no(*answer("Q-003", note)))  # Q-0033 is another question
        self.ok("question", "answer", "Q-005", "yes; Q-003 I have not read yet", "--actor", "hari")
        for seq in (2, 999, self.events("answer")[-1]["seq"]):  # the lead's own question, no event at all, and Hari's answer to another question
            self.assertIn("no kit approval or note of Hari's", self.no(*answer("Q-003", seq)))
        self.ok("note", "--actor", "hari", "and yes to Q-003")
        self.ok(*answer("Q-003", self.events("note")[-1]["seq"]))
        forged = self.forge("hari", "note", {"text": "yes to Q-004", "task": None, "signer": self.events("kit_update")[-1]["data"]["signer"]})
        self.assertIn("signature", self.no(*answer("Q-004", forged)))
        self.assertEqual([e["data"].get("signed") for e in self.events("answer")][:3], [kit, kit, None])
        self.assertNotIn("Q-001", self.ok("brief"))
        self.assertIn("Q-004", self.ok("brief"))
        both = "yes, as the page says; his words: I applied the patch, and say yes to Q-001, Q-002"  # what he signed, beside what the lead made of it
        for page in ("docs/sessions/S-0000.md", "harness/status.html"):
            self.assertIn(both, (self.root / page).read_text())

    def test_c7_of_a_table_in_the_paper_the_last_copy_counts(self):
        self.freeze_all()
        self.commit()
        paper = self.root / "paper" / "generated" / "tables" / "main.tex"

        def copy(text, played):
            script = f"import os;os.chdir(os.environ['HARNESS_RUN_DIR']);os.mkdir('tables');open('tables/main.tex','w').write({text!r})"
            rid = self.ok("run", "exec", "--actor", "stats-analyst", "--arm", "analysis", "--kind", "analysis", "--inputs", played, "--", sys.executable, "-c", script).split()[0]
            self.ok("paper", "assets", "--actor", "stats-analyst", "--run", rid)
        first = self.run_ok("official")
        copy("one", first)
        copy("two, corrected", first)
        self.assertEqual(paper.read_text(), "two, corrected")
        self.assertEqual(self.found("C7-claims").split()[0], "PASS")
        self.decide()
        self.ok("freeze", "lift", "sim", "--actor", "lead", "--decision", "D-0001")
        (self.root / "src" / "sim.py").write_text("X = 2\n")
        self.ok("freeze", "add", "sim", "--actor", "lead", "--paths", "src")
        self.commit()
        stale = "FAIL paper/generated/tables/main.tex: rests on runs made before the current freeze"
        self.assertIn(stale, self.found("C7-claims"))
        copy("three", first)  # a new table from the old episodes is no better
        self.assertIn(stale, self.found("C7-claims"))
        second = self.run_ok("official")
        copy("four", second)
        self.assertEqual(self.found("C7-claims").split()[0], "PASS")
        self.forge("run-operator", "run_end", dict(next(e["data"] for e in self.events("run_end") if e["data"]["run_id"] == second), exit=1))
        self.assertRegex(self.found("C7-claims"), "FAIL paper/generated/tables/main.tex: .*two ends on record")  # what no claim may rest on, no table may
        copy("five", self.run_ok("official"))
        paper.write_text("five, but better")
        self.assertIn("FAIL paper/generated/tables/main.tex differs from the run that produced it", self.found("C7-claims"))
        paper.unlink()  # a table that the paper has dropped
        self.assertRegex(self.found("C7-claims"), "PASS .*\nWARN paper/generated/tables/main.tex, copied from R-.* is no longer there")

    def test_c1_uv_in_the_main_checkout_needs_no_editable(self):
        wt = self.worktree()
        refused = ["uv run pytest tests/x", "uv sync", "cd src && uv run python -m x", "OMP_NUM_THREADS=1 uv --quiet run x", f"cd {self.root} && uv sync --locked",
                   f"cd '{wt}' && make && cd {self.root} && uv sync", "./h run exec --actor lead --arm a --kind dev -- uv run --locked python -m x",
                   "uv run pytest --no-editable",  # behind the program's name the option is the program's
                   "uv add numpy", "uv remove numpy", "uv venv", "uv pip install -e . --no-editable", "nice -n 5 env A=1 uv add x", "(uv version --bump patch)", "uv python upgrade",
                   "./h run exec --actor lead --arm a --kind dev -- uv pip install x"]
        for cmd in refused:
            code, err = self.guard("Bash", {"command": cmd})
            self.assertEqual(code, 2, f"should block: {cmd}")
            self.assertIn("--no-editable", err)
        self.assertEqual(self.guard("Bash", {"command": f"cd {self.root} && uv sync"}, cwd=wt)[0], 2)
        for cmd in ("uv run --locked --no-editable pytest", "uv sync --no-editable", "UV_NO_EDITABLE=1 uv run pytest", "export UV_NO_EDITABLE=1; uv run pytest", "make test", "uv lock",
                    "uv --version", "uv lock --check", "uv python find --system 3.12", "uv cache dir", "command -v uv jq", "grep -n uv Makefile", f"cd {wt} && uv add numpy",
                    "git commit -m 'lab: uv run is safe now'", "grep -rn 'uv run' docs", "# then uv run pytest\nls", f"cd {wt} && uv run pytest", "cd /tmp && uv run x",
                    "./h run exec --actor lead --arm a --kind dev -- uv run --locked --no-editable python -m x"):
            code, err = self.guard("Bash", {"command": cmd})
            self.assertEqual(code, 0, f"should allow: {cmd}: {err}")
        self.assertEqual(self.guard("Bash", {"command": "uv run pytest"}, cwd=wt)[0], 0)
        # what the rule asks for is on the board's read-only list as well
        self.assertEqual(self.guard("Bash", {"command": "uv run --locked --no-editable pytest tests -q | tail -5"}, "prof-rl")[0], 0)

    def test_c2_board_members_may_run_a_copy_in_their_own_scratch_folder(self):
        scratch = Path(tempfile.mkdtemp(prefix="labscratch-")).resolve() / "claude-501" / "s" / "1" / "scratchpad"
        self.addCleanup(shutil.rmtree, scratch.parents[3], True)
        own, other = scratch / "prof-rl-T3.1", scratch / "prof-or-T3.1"
        for d in (own / "src", other, own / "clone" / ".git"):
            d.mkdir(parents=True)
        (own / "out").symlink_to(self.root)
        (own / "shut").mkdir()
        self.addCleanup((own / "shut").chmod, 0o700)
        (own / "shut").chmod(0)  # cd fails there, so what comes after it runs where it was before
        allowed = [f"mkdir -p {own}/two && git archive HEAD src tests pyproject.toml uv.lock | tar -x -C {own}/two",
                   f"cd {own} && uv sync --locked --no-editable && uv run --locked --no-editable pytest tests -q 2>&1 | tail -5",
                   f"cd '{own}/src' && OMP_NUM_THREADS=1 nice -n 10 python3 check.py --n 3", f"cd {own} && .venv/bin/python -c 'print(1)'",
                   f"cd {own} && uv run --no-editable python -m analysis.x --out {own}/out.csv", f"diff {own}/out.csv {self.root}/docs/protocol.md",
                   f"cd {own} && \\\n  uv run --locked --no-editable pytest -q  # it's the copy"]
        refused = ["python3 scripts/patch.py", f"cd {self.root} && python3 x.py", f"cd {own} && cd {self.root} && python3 x.py", f"cd {other} && python3 x.py",
                   f"cd {own}/../prof-or-T3.1 && python3 x.py", f"cd {own}/out && python3 x.py", f"cd {own}/clone && python3 x.py", "cd $D && python3 x.py",
                   f"mkdir -p {other}/two", "mkdir -p docs/new", f"git archive -o {own}/a.tar HEAD", f"git archive HEAD src | tar -x -C {self.root}", f"git archive HEAD | tar -x -C {own}/out",
                   f"cd {own} && uv run --project {self.root} python x.py", f"cd {own} && UV_PROJECT_ENVIRONMENT={self.root}/.venv uv sync", f"cd {own} && uv pip install x",
                   f"cd {own} && uv run rm -rf src", f"cd {own} && rm -rf src", f"cd {own} && python3 x.py > out.txt", f"cd {own} && python3 $(cat x)",
                   # a command that runs something in the copy and names a path in the lab, whatever for
                   *(f"cd {own} && " + c.replace("LAB", str(self.root)) for c in (
                       "python3 -c \"open('LAB/src/sim.py','w').write('X = 2')\"", "python3 x.py LAB/src/sim.py", "uv venv --clear LAB/.venv", "PYTHONPATH=LAB/src python3 x.py",
                       "LAB/.venv/bin/python -m pip install x", "python3 -m pytest --basetemp=LAB/src", "uv run --with-editable=LAB python3 x.py", "python3 x.py out/src/sim.py",
                       "python3 x.py; cat LAB/src/sim.py", f"python3 x.py {'../' * 20}LAB/src")),
                   f"cd {own} && uv run --directory=. python3 x.py", f"cd {own} && uv sync --active",
                   # words that hide where a command runs, or that there is a second one
                   f"cd {own}/shut; python3 x.py", f"cd {own} | python3 x.py", f"cd {own}/gone; python3 x.py", f"cd {own} && python3 {self.root}/src/sim.py", f"cd {own} && X=a/python3 rm -rf src",
                   "ls & python3 x.py", "ls # don't\npython3 x.py # it's", "ls # one \\\npython3 x.py"]
        for cmd in allowed:
            code, err = self.guard("Bash", {"command": cmd}, "prof-rl")
            self.assertEqual(code, 0, f"should allow: {cmd}: {err}")
        for cmd in refused:
            self.assertEqual(self.guard("Bash", {"command": cmd}, "prof-rl")[0], 2, f"should block: {cmd}")
        self.assertIn("git archive HEAD", self.guard("Bash", {"command": f"cd {own} && python3 x.py {self.root}/src/sim.py"}, "prof-rl")[1])  # the way to get that file
        self.assertEqual(self.guard("Bash", {"command": f"cd {own} && python3 x.py"}, "external-reviewer-rl")[0], 2)

    def test_c2_the_guard_blocks_a_command_that_it_cannot_judge(self):
        shut = self.root.parent / (self.root.name + "-shut")
        shut.mkdir()
        self.addCleanup(shut.rmdir)
        shut.chmod(0)
        for tail, agent in (("echo x >> harness/policy.json", "rl-engineer"), ("echo x >> CLAUDE.md", None), (f"rm -rf {self.root}/src", "prof-or")):
            self.assertEqual(self.guard("Bash", {"command": f"cd {shut}; uv run true; {tail}"}, agent)[0], 2, tail)
        code, err = self.guard("Bash", {"command": 5})  # what no rule foresees
        self.assertEqual(code, 2)
        self.assertIn("TypeError", err)

    def test_c1_no_long_command_keeps_the_guard_busy_beyond_its_time(self):
        """The hook has 20 seconds, and nobody has tried what happens after them (red-team, round 2)."""
        for words in ("uv -a ", "-- ", "-- env ", "git -a "):
            t = time.time()
            self.assertEqual(self.guard("Bash", {"command": words * (48000 // len(words)) + "; echo x >> harness/policy.json"})[0], 2)
            self.assertLess(time.time() - t, 10, words)
        for words in ("-q " * 30, "-q " * 300):  # what is too long to be judged is refused, not let through
            self.assertEqual(self.guard("Bash", {"command": f"uv {words}sync"})[0], 2)

    def vast(self, *args, price='{"dph_total": 0.4}', created='{"new_contract": 77}'):
        """Runs tools/vast.sh with a stand-in for the vastai program, which writes down each call; created and price are its answers."""
        b = self.root / "bin"
        b.mkdir(exist_ok=True)
        (b / "vastai").write_text(f"#!{sys.executable}\nimport json,sys\nopen({str(self.root / 'calls')!r},'a').write(json.dumps(sys.argv[1:])+'\\n')\n"
                                  f"what,price=sys.argv[1:3],{price!r}\nif what==['create','instance']: print({created!r})\n"
                                  "if what==['show','instance']: print(price) if price else sys.exit(1)\n")
        (b / "vastai").chmod(0o755)
        (self.root / "h").write_text(f'#!/bin/sh\nexec "{sys.executable}" tools/harness.py "$@"\n')
        r = subprocess.run(["bash", str(self.root / "tools" / "vast.sh"), *args], cwd=self.root, env=dict(self.env, PATH=f"{b}:{os.environ['PATH']}"), capture_output=True, text=True)
        calls = [json.loads(x) for x in (self.root / "calls").read_text().splitlines()] if (self.root / "calls").exists() else []
        return r.returncode, r.stdout + r.stderr, calls

    def test_d1_a_machine_is_on_the_list_from_the_moment_it_exists(self):
        listed = lambda: json.loads((self.root / "ops" / "vast_instances.json").read_text())["77"]
        code, out, _ = self.vast("up", "5", "2", "T1", price="")  # the price lookup fails
        self.assertNotEqual(code, 0)
        self.assertIn("77", out)
        self.assertEqual((listed()["status"], listed()["price"]), ("up", 0.6))  # at the price cap, the most that it can cost
        code, out, calls = self.vast("down", "77", "--nothing-to-save", "nothing was started on it yet")
        self.assertEqual((code, calls[-1][:3]), (0, ["destroy", "instance", "77"]), out)
        code, out, calls = self.vast("up", "5", "2", "T1", price='{"dph_total": 0.9}')  # over the cap
        self.assertIn("REFUSED", out)
        self.assertEqual((calls[-1][:3], listed()["status"]), (["destroy", "instance", "77"], "destroyed"))
        self.assertEqual(self.vast("up", "5", "2", "T1")[0], 0)
        self.assertEqual((listed()["status"], listed()["price"]), ("up", 0.4))
        code, out, _ = self.vast("up", "5", "2", "T1", created="gateway timeout")  # no number, so the label has to find it
        self.assertNotEqual(code, 0)
        self.assertIn("gateway timeout", out)
        self.assertIn("-T1", out)

    def test_d2_the_budget_check_counts_what_live_machines_may_still_cost(self):
        self.ok("budget", "spend", "--actor", "run-operator", "--kind", "gpu", "--usd", "140", "--note", "an earlier machine")
        self.assertEqual(self.vast("up", "5", "12", "T1")[0], 0)  # up to 4.80 of the 10 dollars left
        code, out, _ = self.vast("up", "6", "10", "T1")  # up to 6.00
        self.assertNotEqual(code, 0, out)
        self.assertIn("5.2", out)
        self.assertEqual(self.vast("up", "6", "8", "T1")[0], 0)
        wt = self.worktree()  # its list is its own and knows nothing of these two
        r = subprocess.run(["bash", str(wt / "tools" / "vast.sh"), "status"], cwd=wt, env=dict(self.env, PATH=f"{self.root}/bin:{os.environ['PATH']}"), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("main checkout", r.stderr)

    def test_d3_a_machine_is_told_at_the_start_to_stop_itself(self):
        deadline = lambda told: int(re.search(r"\b\d{10}\b", told).group())
        code, out, calls = self.vast("up", "5", "8", "T1")
        told = calls[0][calls[0].index("--onstart-cmd") + 1]
        self.assertAlmostEqual(deadline(told), time.time() + 8 * 3600, delta=60)
        self.assertIn("stop itself", out)
        self.assertIn("curl", out)  # an image without it sends nothing
        # the same words on a stand-in for the machine, with a limit that is nearly over; its first request is lost
        call = self.vast("up", "5", "0.001", "T1")[2][-2]
        told = call[call.index("--onstart-cmd") + 1]
        b = self.root / "machine"
        b.mkdir()
        (b / "sleep").write_text("#!/bin/sh\nexec /bin/sleep 0.1\n")
        (b / "curl").write_text(f'#!/bin/sh\ndate +%s >> {b}/asked\nprintf "%s\\n" "$@" > {b}/last\n[ "$(wc -l < {b}/asked)" -ge 2 ]\n')
        for f in ("sleep", "curl"):
            (b / f).chmod(0o755)
        def boot():  # the start script goes on; the wait is in the background
            p = subprocess.Popen(["bash", "-c", told], env={"PATH": f"{b}:/usr/bin:/bin", "CONTAINER_ID": "77", "CONTAINER_API_KEY": "its-own-key"}, start_new_session=True)
            self.assertEqual(p.wait(timeout=3), 0)
            return p.pid
        boot()
        time.sleep(7)
        asked = (b / "asked").read_text().split()
        self.assertEqual(len(asked), 2, "it asks again until it is heard, and then no more")
        self.assertGreaterEqual(int(asked[0]), deadline(told))
        again = boot()  # started after its deadline, to fetch what is on it: it does not stop at once
        time.sleep(1)
        os.killpg(again, signal.SIGKILL)  # it was still waiting
        self.assertEqual((b / "asked").read_text().split(), asked)
        last = (b / "last").read_text()
        for word in ("PUT", "https://console.vast.ai/api/v0/instances/77/", "Authorization: Bearer its-own-key", '{"state":"stopped"}'):
            self.assertIn(word, last)

    def test_e1_to_e3_the_rules_say_what_the_harness_does(self):
        rules, claude = (" ".join((KIT / f).read_text().split()) for f in ("docs/INTEGRITY.md", "CLAUDE.md"))
        self.assertIn("every table and figure rebuilt from the filed records in a clean clone before release (T7.7)", rules)
        self.assertNotIn("full clean-clone reproduction", rules)
        self.assertIn("design figure, from dev runs", rules)
        self.assertIn("names the decision that defined it", rules)
        self.assertIn("It may rest on runs of every kind but `smoke`. All of them started in the main checkout's top folder with committed code", rules)
        self.assertIn("`llm_calls.jsonl`", rules)
        for text in (rules, claude):
            self.assertIn("a freeze that its arm uses", text)
            self.assertIn("`analysis`, `realism` and `fit`", text)
            self.assertIn("An official run that plays no episode, such as the calibration, does, and goes stale with them.", text)
        self.assertIn(f"tested with {len([x for x in dir(Lab) if x.startswith('test_')])} self-tests", rules)
        self.assertNotIn("every official run made under it is rerun", claude)
        self.assertIn("`.gitignore`", claude)

    def test_e5_the_lab_skills_say_what_the_harness_does(self):
        for name, new in {"lab-harness": ("./h task amend", "--signed <seq>"),
                          "lab-runs": ("it starts in the main checkout's top folder", "It may rest on runs of every kind but `smoke`. Each of them started in the main checkout's top folder",
                                       "a decision that names the arm", "--design D-xxxx", "./h run close", "./h waive --finding R-"),
                          "lab-review": ("git archive HEAD",),
                          "lab-vastai": ("in the main checkout only", "what live machines may still cost", "stops itself", "--locked --no-editable")}.items():
            text = " ".join((KIT / ".claude" / "skills" / name / "SKILL.md").read_text().split())
            for x in new:
                self.assertIn(x, text, name)
            for cmd, rest in re.findall(r"`\./h ([a-z]+(?: [a-z]+)?)([^`]*)`", text):  # and every command in them is one that ./h has, with these options
                known = self.ok(*cmd.split(), "--help")
                for option in re.findall(r" (--[a-z-]+)", rest.split(" -- ")[0]):
                    self.assertIn(option, known, f"{name}: ./h {cmd}")

    def test_e4_files_that_show_single_items_stay_out_of_git(self):
        shutil.copy(KIT / ".gitignore", self.root / ".gitignore")
        ignored = lambda f: subprocess.run(["git", "check-ignore", "-q", f], cwd=self.root).returncode == 0
        for f in ("blobs/x.npy", "s0/blobs/x.npy", "trajectories/e.json", "s0/trajectories/e.json", "llm_calls.jsonl", "s0/llm_calls.jsonl", "by_sku.jsonl", "s0/by_sku.jsonl"):
            self.assertTrue(ignored(f"results/R-1/{f}"), f)
        self.assertFalse(ignored("results/R-1/result.json"))
        # the policy's list of what C4 forgives in a clone names the same files, and the weights
        kept = json.loads((KIT / "harness" / "policy.json").read_text()).get("kept_out_of_git", [])
        self.assertEqual(sorted(kept), sorted(["*/blobs/*", "*/trajectories/*", "*/llm_calls.jsonl", "*/by_sku.jsonl", "*.pt", "*.safetensors", "*.ckpt"]))
        for x in kept:
            self.assertTrue(ignored("results/R-1/s0" + x.replace("*", "/x", 1).replace("*", "y")), x)
        # these lines decide what goes public, so they are Hari's, like the rest of the rules
        self.assertIn("FAIL", self.found("C0-harness"))  # it was not there when he approved this lab
        self.ok("kit", "approve", "--actor", "hari", "--reason", "with the ignore file")
        self.assertIn("PASS", self.found("C0-harness"))
        for agent in (None, "sim-engineer"):
            for cmd in ("echo '*.jsonl' >> .gitignore", "sed -i '' '/by_sku/d' .gitignore"):
                self.assertEqual(self.guard("Bash", {"command": cmd}, agent)[0], 2, f"should block: {cmd}")
            self.assertEqual(self.guard("Edit", {"file_path": str(self.root / ".gitignore")}, agent)[0], 2)
        self.assertEqual(self.guard("Bash", {"command": "cat .gitignore && git add .gitignore"})[0], 0)

    def test_f1_a_ledger_that_was_cut_and_written_again_does_not_match_git(self):
        led = self.root / "harness" / "ledger" / "events.jsonl"
        self.ok("note", "--actor", "lead", "one")
        self.commit()
        cut = led.read_text()
        self.git("checkout", "-q", "-b", "side")
        self.ok("note", "--actor", "lead", "two")
        self.commit()
        full = led.read_text()
        self.git("checkout", "-q", "-")
        self.assertIn("FAIL", self.found("C16-git-ledger"))  # a branch holds a longer ledger than this one
        led.write_text(full)
        self.assertIn("PASS 3 versions", self.found("C16-git-ledger"))
        self.ok("note", "--actor", "lead", "three")
        self.assertIn("PASS 3 versions", self.found("C16-git-ledger"))
        led.write_text(cut)
        self.ok("note", "--actor", "lead", "another two")  # written again by ./h itself, so the chain is whole
        self.assertIn("PASS", self.found("C1-ledger"))
        self.assertIn("FAIL", self.found("C16-git-ledger"))
        self.assertIn("FAIL C16", self.h("check", "--deep")[1])
        # a commit that was taken back before anybody saw it is on no branch, but git still has it in its log of what HEAD was
        led.write_text(full)
        self.commit()
        self.git("branch", "-q", "-D", "side")
        self.assertIn("PASS", self.found("C16-git-ledger"))
        self.git("reset", "-q", "--soft", "HEAD~1")
        led.write_text(cut)
        self.ok("note", "--actor", "lead", "another two")
        self.commit()
        self.assertIn("FAIL", self.found("C16-git-ledger"))

    def test_f1_history_that_git_hides_does_not_pass(self):
        led = self.root / "harness" / "ledger" / "events.jsonl"
        cut = led.read_text()
        self.ok("note", "--actor", "lead", "one")
        self.commit()
        whole = led.read_text()
        led.write_text(cut)
        self.ok("note", "--actor", "lead", "another one")
        self.commit()
        differs = "FAIL the present ledger does not begin with what git holds"
        self.git("reflog", "expire", "--expire=now", "--all")
        self.assertIn(differs, self.found("C16-git-ledger"))
        self.git("replace", "--graft", "HEAD")  # git now shows this commit as the first one
        self.git("reflog", "expire", "--expire=now", "--all")
        self.assertIn(differs, self.found("C16-git-ledger"))
        self.git("replace", "-d", "HEAD")
        self.git("reset", "-q", "--soft", "HEAD~1")
        self.git("reflog", "expire", "--expire=now", "--all")
        led.write_text(whole)
        self.assertIn("PASS", self.found("C16-git-ledger"))
        grafts = self.root / ".git" / "info" / "grafts"  # the older way to the same thing
        grafts.write_text("")
        self.assertRegex(self.found("C16-git-ledger"), "FAIL .*info/grafts")
        grafts.unlink()
        clone = self.root.parent / (self.root.name + "-clone")
        self.addCleanup(shutil.rmtree, clone, True)
        self.git("clone", "-q", "--depth", "1", f"file://{self.root}", str(clone))
        there = {"env": dict(self.env, HARNESS_HOME=str(clone)), "cwd": clone}
        self.assertRegex(self.found("C16-git-ledger", **there), "FAIL .*git fetch --unshallow")
        subprocess.run(["git", "fetch", "-q", "--unshallow"], cwd=clone, check=True)
        self.assertIn("PASS", self.found("C16-git-ledger", **there))

    def test_f1_the_guard_refuses_what_hides_a_rewritten_history(self):
        for cmd in ("git update-ref refs/heads/main HEAD~1", "git update-ref --stdin", "git -C /lab update-ref HEAD HEAD~1", "git reflog delete HEAD@{1} main@{1}",
                    "git --git-dir=.git reflog delete HEAD@{0}", "git reflog expire --expire=now --all", "git reflog drop --all", "git config core.logAllRefUpdates false",
                    "git config set 'core.logallrefupdates' \"false\"", "git config --unset core.logAllRefUpdates", "git -c core.logAllRefUpdates=false commit -m 'a b'",
                    "true; GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.logAllRefUpdates GIT_CONFIG_VALUE_0=false git commit -m x",
                    "git -c gc.reflogExpire=now -c gc.reflogExpireUnreachable=now gc", "git config gc.reflogExpireUnreachable now", "git config 'gc.refs/heads/main.reflogExpire' now"):
            code, err = self.guard("Bash", {"command": cmd})
            self.assertEqual(code, 2, cmd)
            self.assertIn("history", err)
        for cmd in ("rm -rf .git/logs", f"mv {self.root}/.git/logs/HEAD /tmp/", "truncate -s 0 .git/logs/refs/heads/main", ": > .git/logs/HEAD"):  # and git's own log by hand
            code, err = self.guard("Bash", {"command": cmd})
            self.assertEqual(code, 2, cmd)
            self.assertIn(".git/logs", err)
        self.assertEqual(self.guard("Write", {"file_path": str(self.root / ".git" / "logs" / "HEAD")})[0], 2)
        for cmd in ("git reflog", "git reflog show main | head -3", "git config core.logAllRefUpdates", "git config --get core.logAllRefUpdates 2>/dev/null",
                    "git config --get gc.reflogExpire", "git gc", "cat .git/logs/HEAD", "tail -5 .git/logs/refs/heads/main 2>/dev/null",
                    "grep -i logallrefupdates .git/config", "grep core.logAllRefUpdates .git/config", "git log --grep 'the guard refuses git update-ref'",
                    "git commit -m 'the guard refuses git update-ref, git reflog delete and core.logAllRefUpdates false'"):
            self.assertEqual(self.guard("Bash", {"command": cmd})[0], 0, cmd)

    def test_f1_a_gate_hashes_everything_again(self):
        big = "import os;open(os.environ['HARNESS_RUN_DIR']+'/big','wb').write(b'0'*20000001)"
        rid = self.run_ok("dev", script=big)
        with open(self.root / "results" / rid / "big", "r+b") as f:
            f.write(b"1")
        self.assertIn("PASS", self.found("C4-runs"))  # a large file is compared by its size, and by its hash only with --deep
        self.assertIn("big changed after the run", self.no("gate", "pass", "G0", "--actor", "lead"))
        self.ok("waive", "--actor", "integrity-auditor", "--finding", rid, "--reason", "somebody changed it by hand, and the run is played again")
        self.assertNotIn("C4-runs", self.no("gate", "pass", "G0", "--actor", "lead"))  # its task is not done yet; the file is in no gate's way

    def test_f2_hari_signs_only_with_a_known_key_that_has_a_passphrase(self):
        pub, before = self.root / "harness" / "hari.pub", len(self.events("note"))
        shutil.copy(KEYS / "open.pub", pub)
        self.assertIn("has no passphrase", self.no("note", "--actor", "hari", "x", env=dict(self.env, HARNESS_HARI_SSH_KEY=str(KEYS / "open"))))
        pub.unlink()
        self.assertIn("hari.pub is missing", self.no("note", "--actor", "hari", "x"))
        self.assertEqual(len(self.events("note")), before)

    def test_f3_agent_sessions_cannot_type_into_haris_terminal(self):
        deny = json.loads((KIT / ".claude" / "settings.json").read_text())["permissions"]["deny"]
        self.assertIn("mcp__terminal__run_in_terminal", deny)
        self.assertIn("mcp__terminal__open_terminal_tab", deny)

    def test_f4_a_line_of_haris_without_a_signer_is_found(self):
        self.ok("note", "--actor", "hari", "signed")
        self.forge("hari", "note", {"text": "written by someone else", "task": None})
        self.assertIn("PASS", self.found("C1-ledger"))
        self.assertIn("FAIL", self.found("C15-hari-sig"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
