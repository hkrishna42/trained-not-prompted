"""Deliberate breaks for T3.5b (test-engineer). Not a test module: pytest does not collect it. Run from the repository root, under
./h run exec, with PYTHONDONTWRITEBYTECODE=1 in the command (event 3692):

    env PYTHONDONTWRITEBYTECODE=1 uv run --locked --no-editable python tests/runner/breaks_t35b.py [WORD ...]

Each break is a list of exact text replacements in a copy of the checkout, whose texts must each occur exactly once there, and names
the tests that must turn red. A text of None stands for the whole file: (file, None, "") makes it, (file, None, None) takes it away. A
break is caught when every test it names passes on the unchanged copy and fails on the broken one. With WORDs only the breaks run
whose name holds one of them. Two at a time. Writes result.json into $HARNESS_RUN_DIR.

BREAKS are for tests that were green before T3.5b's code existed. TO_COME are for that code: what it then does wrong and which tests
must say so. Its author puts the replacements in the place of None and changes neither the names nor the lists of tests; a break
that still has None waits, and the program ends with 1 as long as one waits or survives."""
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
REPORTS, CHECKPOINTS, COMPILED, COUNTS, DAYS, CALLS = (f"tests/runner/test_{name}.py::test_" for name in (
    "reference_reports", "checkpoints", "bytecode", "arm_process", "days_on_file", "calls_on_file"))
OLD_CHECK = 'if (x := SourceFileLoader("x", str(f))).get_code("x") != x.source_to_code(f.read_bytes(), str(f))]'
IN_ONE_THING = f"{COMPILED}a_run_is_refused_for_a_planted_file_that_differs_in_one_thing_alone"
OUR_OWN_COUNTS = f"{COUNTS}counts_that_are_no_whole_numbers_under_all_of_5_1s_names_fail_the_run"
AS_BEFORE = [f"{DAYS}a_dev_run_and_a_smoke_run_leave_what_they_left_before[{run}]" for run in ("naive-dev", "llm-A-smoke")]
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
    # ---- the checkpoints (T3.5a's review: Y1 and Y2; event 3773)
    ("only the first world's checkpoint has to be there", [(RUNNER, "for f in files.values() if not f.is_file()]", "for f in [*files.values()][:1] if not f.is_file()]")],
     [f"{CHECKPOINTS}a_run_on_two_levels_is_refused_if_only_the_first_ones_checkpoint[is there]"]),
    ("only the first world's checkpoint has to be frozen", [(RUNNER, "checkpoint_faults(a.arm, files.values(), lab)", "checkpoint_faults(a.arm, [*files.values()][:1], lab)")],
     [f"{CHECKPOINTS}a_run_on_two_levels_is_refused_if_only_the_first_ones_checkpoint[is frozen]"]),
    ("ppo too plays the file of a shift level's folder", [(RUNNER, 'if arm == "ppo-ref" and (shift := ', "if (shift := ")],
     [f"{CHECKPOINTS}ppo_plays_its_one_checkpoint_on_a_shifted_world_too"]),
    # ---- compiled files (T3.5a's review: Y3 to Y8, and D-0400's own sign of being wrong)
    ("of several files of an arm only the first is compared", [(RUNNER, "or other_code(files, sys", "or other_code(files[:1], sys")],
     [f"{COMPILED}a_run_is_refused_if_python_would_play_other_code_than_the_source_holds[the second module that it imports]"]),
    ("the episode's process does not compare its own files", [(RUNNER, "    if other := compiled_faults(a.arm): ", "    if not job and (other := compiled_faults(a.arm)): ")],
     [f"{COMPILED}an_episode_that_is_played_without_main_is_refused_too"]),
    ("of the installed storegym only access.py is compared", [(RUNNER, '*Path(storegym.__file__).parent.rglob("*.py")', '*Path(storegym.__file__).parent.rglob("access.py")')],
     [f"{COMPILED}the_refusal_names_every_file_of_the_runner_and_of_both_storegyms"]),
    ("of src/storegym only access.py is compared", [(RUNNER, '(ROOT / "src" / "storegym").rglob("*.py")]\n    return', '(ROOT / "src" / "storegym").rglob("access.py")]\n    return')],
     [f"{COMPILED}the_refusal_names_every_file_of_the_runner_and_of_both_storegyms"]),
    ("names and constants are compared, but no instruction", [(RUNNER, OLD_CHECK, ('if (x := SourceFileLoader("x", str(f))) and (flat := lambda c: (c.co_names, '
      '[flat(k) if hasattr(k, "co_code") else k for k in c.co_consts]))(x.get_code("x")) != flat(x.source_to_code(f.read_bytes(), str(f)))]'))],
     [f"{IN_ONE_THING}[another operator]"]),
    ("a reference arm's run is refused for a file that no process of it plays", [(RUNNER, "its = [] if arm in PRIVILEGED else [here", "its = [here")],
     [f"{COMPILED}a_reference_arms_run_stands_on_a_planted_file_that_no_process_of_it_plays"]),
    ("the bytes of the compiled file are compared, with the path where it was made and whether Python would take it or not", [(RUNNER, OLD_CHECK, (
      'if (c := Path(importlib.util.cache_from_source(f))).is_file() and c.read_bytes()[16:] != __import__("marshal").dumps('
      'SourceFileLoader("x", str(f)).source_to_code(f.read_bytes(), str(f)))]'))],
     [f"{COMPILED}a_run_stands_on_bytecode_that_changes_nothing_and_leaves_none_of_its_own[{what}]" for what in ("their own", "an older version's")]),
    # ---- counts that no test had with all the names beside them (event 3640), and runs that are not official
    ("a count may be a number of any kind", [(RUNNER, "return type(x) is int or ", "return isinstance(x, int | float) or ")],
     [f"{OUR_OWN_COUNTS}[{arm}-{what}]" for arm in ("ppo", "llm-A") for what in ("one half", "a truth value")]),
    ("result.json has an entry on the note in every run", [(RUNNER, '"harness_seed": os.environ.get("HARNESS_SEED") or None,', '"harness_seed": os.environ.get("HARNESS_SEED") or None, "note_seq": None,')], AS_BEFORE),
    ("every run keeps a file in blobs/", [(RUNNER, '                e = d["summary"]\n', ('                e = d["summary"]\n                (run_dir / "blobs").mkdir(exist_ok=True)\n'
      '                (run_dir / "blobs" / f"{w.stem}__seed{s}.jsonl").write_text("{}")\n'))], AS_BEFORE),
]


def judge(edits, tests):
    """pytest's exit status and those of these tests that failed, in a copy of the checkout with these edits."""
    with tempfile.TemporaryDirectory(prefix="breaks_t35b_") as copy:
        for f in ("experiments", "src", "tests", "configs", "prompts", "tools", "docs", "harness"):
            shutil.copytree(ROOT / f, Path(copy, f), ignore=shutil.ignore_patterns("__pycache__", "sft", "ledger"))
        for f in ("h", "pyproject.toml", ".gitignore"):
            shutil.copy(ROOT / f, copy)
        for file, old, new in edits:
            if new is None:
                Path(copy, file).unlink()
                continue
            text = Path(copy, file).read_text() if old is not None else ""
            if old is not None and text.count(old) != 1:
                raise ValueError(f"{file}: {old!r} occurs {text.count(old)} times, not once")
            Path(copy, file).write_text(text.replace(old, new) if old is not None else new)
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", *tests], cwd=copy, capture_output=True,
                           text=True, timeout=1800, check=False, env=os.environ | {"LAB_REPOSITORY": str(ROOT)})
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
