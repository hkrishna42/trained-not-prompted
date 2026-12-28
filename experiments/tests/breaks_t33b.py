"""Deliberate breaks of by_sku.jsonl and of world_sha256 (T3.3b), before and after T4.2d's change of the runner. Not a test module:
pytest does not collect it. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/breaks_t33b.py

Each break is an exact text replacement in a copy of the checkout; its text must occur exactly once in the three files of CODE. The
tests named beside it run on that copy, and first on an unchanged copy, which must pass. A break is caught when a test fails; a
fixture's or an import's error is not a catch. Two are tried at a time. Writes result.json, with what each failed test said, into
$HARNESS_RUN_DIR."""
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
CODE = {f: (ROOT / f).read_text() for f in ("experiments/evaluate.py", "experiments/refdp.py", "experiments/refmip.py")}
E, L, N = "experiments/tests/test_evaluate.py", "tests/runner/test_runner.py", "experiments/tests/test_by_sku_values.py"

ARMS = 'BY_SKU = ("naive", "heuristic", *PRIVILEGED)'
IF = "    if arm in BY_SKU:\n"
LINE = '''                    with open(run_dir / "by_sku.jsonl", "a") as f:
                        f.write(json.dumps(d["by_sku"], allow_nan=False) + "\\n")
'''
UNFLUSHED = '''                    globals().setdefault("KEPT", []).append(open(run_dir / "by_sku.jsonl", "a"))
                    KEPT[-1].write(json.dumps(d["by_sku"], allow_nan=False) + "\\n")
'''
RECORD = '''                out.write(json.dumps(e, allow_nan=False) + "\\n")
                out.flush()
'''
COST = ' - of["terminal_adjustment"]'
ADDS = '''    assert _close(float(profit.sum()), summary["profit"]), "the profits by SKU do not add up to the episode's (protocol 5.1)"\n'''
REPORT = '"reference_report": plain(report),\n'
BOUND = '        "hindsight_bound": float(report["bound"])'
NAIVE = 'summary["arm"] == "naive" and kind == "official":'
SHARED = "    out = {**{k: summary[k] for k in IDENTITY}, "
HASH = "world_sha256=hashlib.sha256(raw)"
if HASH not in CODE["experiments/evaluate.py"]:
    HASH = "json.loads(raw), sha256(raw)"  # after T4.2d


def arms(*more):
    return ARMS[:-1] + "".join(f', "{a}"' for a in more) + ")"


def hashed(what):
    return HASH.replace("sha256(raw)", f"sha256({what})")


BREAKS = [  # what is broken, old text, new text, test file, the names of the tests that should notice
    # which arms write the file, in which runs, and when
    ("ppo and ppo-ref write it too", ARMS, arms("ppo", "ppo-ref"), N, "five_that_5_1_names"),
    ("pto writes it too", ARMS, arms("pto"), N, "five_that_5_1_names"),
    ("basestock writes it too", ARMS, arms("basestock"), N, "five_that_5_1_names"),
    ("llm-A writes it too", ARMS, arms("llm-A"), N, "five_that_5_1_names"),
    ("llm-B and llm-C write it too", ARMS, arms("llm-B", "llm-C"), N, "five_that_5_1_names"),
    ("every arm writes it", IF, "    if True:\n", E, "without_a_score"),
    ("heuristic does not write it", ARMS, ARMS.replace('"heuristic", ', ""), E, "five_arms and heuristic"),
    ("only dev runs write it", IF, '    if arm in BY_SKU and kind == "dev":\n', E, "five_arms and naive"),
    ("the reference arms write it in dev and official runs only", IF,
     '    if arm in BY_SKU and (arm not in PRIVILEGED or kind in ("dev", "official")):\n', N, "a_run_of_any_kind"),
    ("the line comes after the record", LINE + RECORD,
     "                    pass\n" + RECORD + '                if "by_sku" in d:\n' + LINE, E, "no_record_is_on_disk"),
    ("the line is not flushed", LINE, UNFLUSHED, E, "no_record_is_on_disk"),
    # the identity fields
    ("the line lacks run_id", 'IDENTITY = ("arm", "run_id", ', 'IDENTITY = ("arm", ', N, "5_1s_identity_row"),
    ("a changed world's line names no change", SHARED, SHARED.replace(
        "summary[k]", 'None if k in ("shift_family", "shift_level", "variant", "base_world_id") else summary[k]'),
     N, "the_shift_or_the_variant"),
    # the profits
    ("a cost is left out", COST, "", E, "five_arms and naive"),
    ("a cost is left out, and the sum is not checked", COST + ")\n" + ADDS, ")\n", E, "each_skus_own_profit"),
    ("the sum is not checked", ADDS, "", N, "do_not_add_up"),
    ("the profits' SKUs in reverse order", "profit.tolist()", "profit[::-1].tolist()", E, "each_skus_own_profit"),
    # the reference planners' reports
    ("the report stays in the record too", BOUND, "        " + REPORT + BOUND, E, "reference_arms_report"),
    ("the report is lost", REPORT, '"reference_report": None,\n', E, "reference_arms_report"),
    ("hindsight's bound leaves the record", BOUND + ' if arm == "hindsight" else None,\n', "", E, "reference_arms_report"),
    ("the report's SKUs in reverse order", REPORT,
     '"reference_report": plain(report and {**report, "skus": report["skus"][::-1]}),\n', N, "bound_for_it or oracles_report"),
    ("the oracles' values without their error", '"value": c.value, "se": c.se,', '"value": c.value,', N, "oracles_report"),
    ("hindsight's SKUs without the solver's status", '"incumbent", "method", "status")', '"incumbent", "method")', N, "solvers_status"),
    # static_profit
    ("static_profit in runs of every kind", NAIVE, 'summary["arm"] == "naive":', E, "static_profit"),
    ("static_profit for every arm", NAIVE, 'kind == "official":', E, "static_profit"),
    ("static_profit null in the record too", BOUND, '        "static_profit": None,\n' + BOUND, E, "static_profit"),
    ("static_profit null in the record too, for tests/runner", BOUND, '        "static_profit": None,\n' + BOUND,
     L, "static_profit and dev-random"),
    ("static_profit's SKUs in reverse order", 'for row in rec["static_profit"]]', 'for row in rec["static_profit"][::-1]]',
     N, "static_profit_is_the_simulators"),
    ("static_profit's prices in reverse order", "for v in row]", "for v in row[::-1]]", N, "static_profit_is_the_simulators"),
    ("static_profit doubled", "None if np.isnan(v) else float(v)", "None if np.isnan(v) else 2 * float(v)",
     N, "static_profit_is_the_simulators"),
    # world_sha256
    ("world_sha256 is of the file's name", HASH, hashed("str(a.world[0]).encode()"), E, "world_sha256"),
    ("world_sha256 is of the parsed world", HASH, hashed("json.dumps(json.loads(raw)).encode()"), E, "world_sha256"),
    ("the world file is read a second time for its hash", HASH, hashed("a.world[0].read_bytes()"), E, "world_sha256"),
    ("world_sha256 is in the record only", '"train_seed", "world_sha256", "privileged")', '"train_seed", "privileged")',
     E, "world_sha256"),
    ("a language-model arm's record has no world_sha256", '"world_sha256": world_sha256,',
     '"world_sha256": None if arm in MODEL_ARMS else world_sha256,', N, "language_model_arms"),
]


def judge(old, new, file, names):
    """pytest's exit status and what the failed tests said, in a copy of the checkout in which new stands for old."""
    with tempfile.TemporaryDirectory(prefix="breaks_t33b_") as copy:
        for f in ("experiments", "src", "tests", "configs", "prompts", "tools", "docs", "harness"):
            shutil.copytree(ROOT / f, Path(copy, f), ignore=shutil.ignore_patterns("__pycache__", "sft"))
        for f in ("h", "pyproject.toml"):
            shutil.copy(ROOT / f, copy)
        [(f, text)] = [(f, text) for f, text in CODE.items() if old in text]
        Path(copy, f).write_text(text.replace(old, new))
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", file, "-k", names], cwd=copy,
                           env={k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")} | {"COLUMNS": "400"},
                           capture_output=True, text=True, timeout=1800, check=False)
    failed = [x.partition("::")[2] for x in r.stdout.splitlines() if x.startswith("FAILED ")]
    verdict = "survived" if r.returncode == 0 else "caught" if r.returncode == 1 and failed else "error"
    return {"verdict": verdict, "failed": failed, **({"said": (r.stdout + r.stderr)[-600:]} if verdict == "error" else {})}


def main():
    if wrong := {b[0]: n for b in BREAKS if (n := sum(text.count(b[1]) for text in CODE.values())) != 1}:
        raise SystemExit(f"the text of these breaks does not occur exactly once: {wrong}")
    same = sorted({b[3:] for b in BREAKS})
    with ThreadPool(2) as pool:
        base = {" -k ".join(s): r for s, r in zip(same, pool.starmap(judge, [(ARMS, ARMS, *s) for s in same]), strict=True)}
        if any(r["verdict"] != "survived" for r in base.values()):
            raise SystemExit(f"the unchanged copy does not pass, so no break can be judged: {base}")
        print(f"the unchanged copy passes all {len(same)} selections", flush=True)
        res = []
        for (name, old, new, file, names), r in zip(BREAKS, pool.imap(lambda b: judge(*b[1:]), BREAKS), strict=True):
            res.append({"break": name, "old": old, "new": new, "tests": f"{file} -k {names}", **r})
            print(r["verdict"], "|", name, "|", *(x[:150] for x in r["failed"]), flush=True)
    count = {v: sum(r["verdict"] == v for r in res) for v in ("caught", "survived", "error")}
    Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps({
        "metrics": {"breaks": len(res), **count, "selections_passed_unchanged": len(same)},
        "sha256": {f: sha256((ROOT / f).read_bytes()).hexdigest() for f in (*CODE, E, L, N)}, "breaks": res}, indent=1) + "\n")
    sys.exit(count["caught"] != len(res))


if __name__ == "__main__":
    main()
