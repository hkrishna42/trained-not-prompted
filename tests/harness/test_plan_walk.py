"""Walks the real task list and gates to the end in a throwaway repository.

It proves the plan has no dead ends: every task can start once its dependencies and gate are met,
every review can be filed by someone other than the author, and every gate can pass with the
signatures it requires. It says nothing about the research; evidence here is a stand-in string.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_harness import KEYS, typed

KIT = Path(__file__).resolve().parents[2]
REPORT = ("## Evidence checked\n- plan-walk test: no real evidence, this only exercises the task graph\n\n## Findings\n- [minor] none\n\n"
          "## Questions\n1. none\n\n## Verdict\npass. " + "This is a structural walk of the plan, not a review of any work. " * 10)


class PlanWalk(unittest.TestCase):
    def test_every_task_and_gate_can_be_completed(self):
        root = Path(tempfile.mkdtemp(prefix="labwalk-")).resolve()
        try:
            for d in ("tools", "harness"):
                shutil.copytree(KIT / d, root / d, ignore=shutil.ignore_patterns("ledger", "state.json", "status.html", ".*", "__pycache__"))
            (root / "harness" / "ledger").mkdir()
            shutil.copy(KEYS / "hari.pub", root / "harness" / "hari.pub")  # a stand-in for Hari's key (T0.8)
            env = dict(os.environ, HARNESS_HOME=str(root), HARNESS_KEY_FILE=str(root / "nokey"), HARNESS_HARI_SSH_KEY=str(KEYS / "hari"))

            def h(*a, stdin=None):
                cmd = [sys.executable, str(root / "tools" / "harness.py"), *a]
                if "hari" in a:
                    return typed(cmd, root, env)
                r = subprocess.run(cmd, cwd=root, env=env, input=stdin, capture_output=True, text=True)
                return r.returncode, r.stdout + r.stderr

            self.assertEqual(h("init", "--actor", "hari")[0], 0)
            tasks = {t["id"]: t for t in json.loads((root / "harness" / "tasks.json").read_text())["tasks"]}
            gates = json.loads((root / "harness" / "gates.json").read_text())["gates"]
            done, passed = set(), set()
            for _ in range(len(tasks) + len(gates) + 5):
                progressed = False
                for tid, t in tasks.items():
                    if tid in done or any(d not in done for d in t["deps"]) or (t.get("needs_gate") and t["needs_gate"] not in passed):
                        continue
                    code, out = h("task", "start", tid, "--actor", t["owner"])
                    self.assertEqual(code, 0, f"{tid} could not start: {out}")
                    code, out = h("task", "done", tid, "--actor", t["owner"], "--evidence", "plan-walk stand-in evidence, long enough to satisfy the length rule")
                    self.assertEqual(code, 0, out)
                    for who in t["review"]:
                        code, out = h("review", "submit", "--task", tid, "--actor", who, "--verdict", "pass", "--file", "-", stdin=REPORT)
                        self.assertEqual(code, 0, f"{who} could not review {tid}: {out}")
                    if t["review"]:
                        code, out = h("task", "done", tid, "--actor", "lead")
                        self.assertEqual(code, 0, out)
                    done.add(tid)
                    progressed = True
                for g in gates:
                    if g["id"] in passed or any(a not in passed for a in g["after"]):
                        continue
                    if any(t.get("gate") == g["id"] and tid not in done for tid, t in tasks.items()):
                        continue
                    for who in g["reviewers"]:
                        code, out = h("review", "submit", "--gate", g["id"], "--actor", who, "--verdict", "pass", "--file", "-", stdin=REPORT)
                        self.assertEqual(code, 0, f"{who} could not review {g['id']}: {out}")
                    signer = "hari" if g.get("human") else "lead"
                    if g.get("human"):
                        self.assertNotEqual(h("gate", "pass", g["id"], "--actor", "lead")[0], 0, f"{g['id']} must need Hari")
                    code, out = h("gate", "pass", g["id"], "--actor", signer)
                    self.assertEqual(code, 0, f"{g['id']} could not pass: {out}")
                    passed.add(g["id"])
                    progressed = True
                if not progressed:
                    break
            self.assertEqual(set(tasks) - done, set(), "tasks that can never start")
            self.assertEqual({g["id"] for g in gates} - passed, set(), "gates that can never pass")
            code, out = h("check")
            self.assertEqual(code, 0, out)
        finally:
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=1)
