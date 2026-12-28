"""Deliberate breaks for T3.5b (test-engineer). Not a test module: pytest does not collect it. Run from the repository root, under
./h run exec, with PYTHONDONTWRITEBYTECODE=1 in the command (event 3692):

    env PYTHONDONTWRITEBYTECODE=1 uv run --locked --no-editable python tests/runner/breaks_t35b.py [WORD ...]

Each break is a list of exact text replacements in a copy of the checkout, whose texts must each occur exactly once there, and names
the tests that must turn red. A break is caught when every test it names passes on the unchanged copy and fails on the broken one.
With WORDs only the breaks run whose name holds one of them. Two at a time. Writes result.json into $HARNESS_RUN_DIR."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from hashlib import sha256
from multiprocessing.pool import ThreadPool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNNER, REFDP, REFMIP = "experiments/evaluate.py", "experiments/refdp.py", "experiments/refmip.py"
REPORTS = "tests/runner/test_reference_reports.py::test_"
SKU_KEYS = '("bound", "dual", "incumbent", "method", "status")}'
# name, [(file, text, what stands in its place)], [the tests that must turn red]
BREAKS = [
    # ---- what the reference planners report (T3.3b's review, m4 to m6)
    ("the count of re-plans stays 0", [(REFDP, "                self.replans += 1\n", "")],
     [f"{REPORTS}each_re_plan_is_counted_and_listed_with_its_sku_and_day[three days forgotten-{arm}]" for arm in ("oracle", "oracle-list")]),
    ("a re-plan's day is always 0", [(REFDP, '{"sku": i, "day": self.t, "method"', '{"sku": i, "day": 0, "method"')],
     [f"{REPORTS}each_re_plan_is_counted_and_listed_with_its_sku_and_day[three days forgotten-{arm}]" for arm in ("oracle", "oracle-list")]),
    ("hindsight's status is always 0", [(REFMIP, SKU_KEYS + " for r", SKU_KEYS + ' | {"status": 0} for r')],
     [f"{REPORTS}hindsights_status_is_the_solvers"]),
    ("hindsight's plan value is its bound", [(REFMIP, SKU_KEYS + " for r", SKU_KEYS + ' | {"incumbent": r["bound"]} for r')],
     [f"{REPORTS}hindsights_plan_value_is_what_its_plan_earns"]),
    ("main() drops the line by SKU in tune and analysis runs", [(RUNNER, 'if "by_sku" in d:', 'if "by_sku" in d and kind not in ("tune", "analysis"):')],
     [f"{REPORTS}a_reference_arms_run_of_every_kind_writes_its_line_by_sku[{kind}]" for kind in ("tune", "analysis")]),
    ("ppo and ppo-ref write lines by SKU too", [(RUNNER, "    if arm in BY_SKU:\n", "    if arm in (*BY_SKU, *TRAINED):\n")],
     [f"{REPORTS}an_arm_that_5_1_does_not_name_writes_no_line_by_sku[{arm}]" for arm in ("ppo", "ppo-ref")]),
    ("llm-B and llm-C write lines by SKU too", [(RUNNER, "    if arm in BY_SKU:\n", '    if arm in (*BY_SKU, "llm-B", "llm-C"):\n')],
     [f"{REPORTS}an_arm_that_5_1_does_not_name_writes_no_line_by_sku[{arm}]" for arm in ("llm-B", "llm-C")]),
]


def judge(edits, tests):
    """pytest's exit status and those of these tests that failed, in a copy of the checkout with these edits."""
    with tempfile.TemporaryDirectory(prefix="breaks_t35b_") as copy:
        for f in ("experiments", "src", "tests", "configs", "prompts", "tools", "docs", "harness"):
            shutil.copytree(ROOT / f, Path(copy, f), ignore=shutil.ignore_patterns("__pycache__", "sft", "ledger"))
        for f in ("h", "pyproject.toml", ".gitignore"):
            shutil.copy(ROOT / f, copy)
        for file, old, new in edits:
            text = Path(copy, file).read_text()
            if text.count(old) != 1:
                raise ValueError(f"{file}: {old!r} occurs {text.count(old)} times, not once")
            Path(copy, file).write_text(text.replace(old, new))
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", *tests], cwd=copy, capture_output=True,
                           text=True, timeout=1800, check=False)
    failed = [x.removeprefix("FAILED ").split(" - ")[0] for x in r.stdout.splitlines() if x.startswith("FAILED ")]
    return {"exit": r.returncode, "failed": failed, **({} if r.returncode in (0, 1) else {"said": (r.stdout + r.stderr)[-1500:]})}


def main():
    chosen = [b for b in BREAKS if not sys.argv[1:] or any(word in b[0] for word in sys.argv[1:])]
    whole = judge([], sorted({t for *_, tests in chosen for t in tests}))
    if whole["exit"]:
        raise SystemExit(f"the unchanged copy does not pass, so no break can be judged: {whole}")
    print("the unchanged copy passes", flush=True)
    res = []
    with ThreadPool(2) as pool:
        for (name, edits, tests), r in zip(chosen, pool.imap(lambda b: judge(*b[1:]), chosen), strict=True):
            green = [t for t in tests if t not in r["failed"]]
            res.append({"name": name, "edits": edits, "must_turn_red": tests, "stayed_green": green, **r,
                        "verdict": "error" if r["exit"] not in (0, 1) else "survived" if green else "caught"})
            print(res[-1]["verdict"], "|", name, "|", *green, r.get("said", ""), flush=True)
    count = {v: sum(r["verdict"] == v for r in res) for v in ("caught", "survived", "error")}
    files = sorted({f for _, edits, _ in chosen for f, *_ in edits} | {t.split("::")[0] for *_, tests in chosen for t in tests})
    Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps({
        "metrics": {"breaks": len(res), **count}, "sha256": {f: sha256((ROOT / f).read_bytes()).hexdigest() for f in files}, "breaks": res}, indent=1) + "\n")
    sys.exit(count["caught"] != len(res))


if __name__ == "__main__":
    main()
