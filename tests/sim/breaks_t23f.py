"""Deliberate breaks for T2.3f (test-engineer): a write-off a day early. Not a test module: pytest does not
collect it. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python tests/sim/breaks_t23f.py

env_spec 1.3.6 section 3 puts sales (step 6) before the write-off (step 8), and section 16 item 2 writes off
only at age S_true - 1. Two breaks take a selling day from a perishable:
  write-off-before-sales  step 8 runs before step 6, so units of age S - 1 are gone before their last sales;
  write-off-at-age-S-2    units are written off at age S - 2 (at age 0 when S = 1, as before), a day early.
Each is an exact text replacement in a copy of the checkout's src/storegym (breaks_t23b.py's helpers: the
copy refuses an edit whose text does not occur exactly once, and every run checks that storegym imports
from the copy). The whole of tests/sim runs against each copy and against an unchanged copy (the base),
with test_qmax.py's xfail markers in force. A break shows T2.3f's test when that test passes on the base
and fails on the break by assertion (an AssertionError, not a crash). Writes breaks.json and result.json
into $HARNESS_RUN_DIR (or the folder given as argv[1]), with the commit, the src and tests/sim trees, and
code_status (git status over the code paths and tests/).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from breaks_t23b import ROOT, _copy, _is, _pytest, _red

SELECT = ["tests/sim"]
CODE = ("src", "tests", "experiments", "analysis", "configs", "scripts", "pyproject.toml", "uv.lock")
E = "env.py"
NEW = "tests/sim/test_shelf_life.py::test_units_of_age_s_minus_1_are_sold_on_their_last_day_before_the_rest_is_written_off"
SALES = "        sellable = self._oh.sum(axis=1)\n"
WRITE_OFF = ("        rows = np.flatnonzero(tr.perish)\n        spoiled = np.zeros(N)\n"
             "        spoiled[rows] = oh[rows, tr.S[rows] - 1]\n        oh[rows, tr.S[rows] - 1] = 0.0\n")
EARLY = WRITE_OFF.replace("= oh[", "= self._oh[").replace("        oh[", "        self._oh[")
BREAKS = [  # (name, [(file, old, new)], tests that must turn red)
    ("write-off-before-sales", [(E, WRITE_OFF, ""), (E, SALES, EARLY + SALES)], [NEW]),
    ("write-off-at-age-S-2", [(E, WRITE_OFF, WRITE_OFF.replace("tr.S[rows] - 1", "np.maximum(tr.S[rows] - 2, 0)"))], [NEW]),
]


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def _by_assertion(message):
    return message.startswith(("AssertionError", "assert "))


def main():
    out = Path(os.environ.get("HARNESS_RUN_DIR") or sys.argv[1])
    work = Path(tempfile.mkdtemp(prefix="breaks_t23f_"))
    base = _pytest(_copy(work, "base", []), SELECT)
    print(json.dumps({"base": "checkout", **base}), flush=True)

    def one(spec):
        name, edits, tests = spec
        r = _pytest(_copy(work, name, edits), SELECT)
        new_red = [f for f in r["failed"] if f not in base["failed"]]
        named_red = [t for t in tests if _red(new_red, t)]
        return {"name": name, "must_turn_red": tests, "named_red": named_red,
                "named_not_red": [t for t in tests if t not in named_red or _red(base["failed"], t)],
                "named_red_by_assertion": [t for t in named_red if all(_by_assertion(r["messages"][f])
                                                                       for f in new_red if _is(f, t))],
                "extra_red": [f for f in new_red if not any(_is(f, t) for t in tests)], **r}

    with ThreadPoolExecutor(2) as ex:
        res = list(ex.map(one, BREAKS))
    for x in res:
        print(json.dumps(x), flush=True)
    status = _git("status", "--porcelain", "--", *[p for p in CODE if (ROOT / p).exists()])
    metrics = {"commit": _git("rev-parse", "HEAD"), "src_tree": _git("rev-parse", "HEAD:src"),
               "tests_sim_tree": _git("rev-parse", "HEAD:tests/sim"), "code_status": status.splitlines(),
               "base_failed": base["failed"], "base_summary": base["summary"], "new_case_red_on_base": _red(base["failed"], NEW),
               "breaks": len(res), "caught": sum(bool(x["named_red"]) for x in res),
               "caught_by_assertion": sum(x["named_red_by_assertion"] == x["must_turn_red"] for x in res),
               "named_not_red": {x["name"]: x["named_not_red"] for x in res if x["named_not_red"]},
               "red_by_break": {x["name"]: [f for f in x["failed"] if f not in base["failed"]] for x in res}}
    (out / "breaks.json").write_text(json.dumps([{"base": "checkout", **base}] + res, indent=1) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()
