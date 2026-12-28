"""T3.3b: the runner broken one way at a time, in copies of a tree; each break must turn at least one test red.

    python breaks_t33b.py TREE        TREE holds the merged tree with the final documents. It is only read.

Writes result.json and a copy of itself in $HARNESS_RUN_DIR."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

E, L = "experiments/tests/test_evaluate.py", "tests/runner/test_runner.py"
WRITE = '''                if "by_sku" in d:                                # first, so a run that dies leaves no record without it
                    with open(run_dir / "by_sku.jsonl", "a") as f:
                        f.write(json.dumps(d["by_sku"], allow_nan=False) + "\\n")
'''
UNFLUSHED = '''                if "by_sku" in d:
                    KEPT.append(open(run_dir / "by_sku.jsonl", "a"))
                    KEPT[-1].write(json.dumps(d["by_sku"], allow_nan=False) + "\\n")
'''
RECORD = '''                out.write(json.dumps(e, allow_nan=False) + "\\n")
                out.flush()
'''
ADDS = '''    assert _close(float(profit.sum()), summary["profit"]), "the profits by SKU do not add up to the episode's (protocol 5.1)"
'''
SHA = "world_sha256=hashlib.sha256(raw).hexdigest()"
BOUND = '''        "hindsight_bound": float(report["bound"])'''
BREAKS = {  # name: ([(old, new), ...], file, -k)
    "none": ([], E, "5_1s or by_sku or static or reference_arms or world_sha256 or without_a_score"),
    "the line comes after the record": ([(WRITE + RECORD, RECORD + WRITE)], E, "no_record_is_on_disk"),
    "the line is not flushed": ([(WRITE, UNFLUSHED)], E, "no_record_is_on_disk"),
    "only dev runs write the file": ([("    if arm in BY_SKU:\n", '    if arm in BY_SKU and kind == "dev":\n')], E, "five_arms and naive"),
    "heuristic does not write it": ([('BY_SKU = ("naive", "heuristic", *PRIVILEGED)', 'BY_SKU = ("naive", *PRIVILEGED)')], E, "five_arms and heuristic"),
    "every arm writes it": ([("    if arm in BY_SKU:\n", "    if True:\n")], E, "without_a_score"),
    "a cost is left out": ([(' - of["terminal_adjustment"]', "")], E, "five_arms and naive"),
    "a cost is left out, and the sum is not checked": ([(' - of["terminal_adjustment"]', ""), (ADDS, "")], E, "each_skus_own_profit"),
    "the SKUs are in another order": ([("profit.tolist()", "profit[::-1].tolist()")], E, "each_skus_own_profit"),
    "the report stays in the record too": ([(BOUND, '        "reference_report": plain(report),\n' + BOUND)], E, "reference_arms"),
    "the report is lost": ([('"reference_report": plain(report)', '"reference_report": None')], E, "reference_arms"),
    "the bound leaves the record": ([(BOUND + ' if arm == "hindsight" else None,\n', "")], E, "reference_arms"),
    "static_profit in every kind": ([(' and kind == "official":         # D-0103, D-0308', ":  # D-0103, D-0308")], E, "static"),
    "static_profit for every arm": ([('summary["arm"] == "naive" and kind == "official":', 'kind == "official":')], E, "static"),
    "static_profit null in the record too": ([(BOUND, '        "static_profit": None,\n' + BOUND)], E, "static"),
    "the same, against the runner's own test": ([(BOUND, '        "static_profit": None,\n' + BOUND)], L, "static and dev-random"),
    "the hash is of the file's name": ([(SHA, "world_sha256=hashlib.sha256(str(a.world[0]).encode()).hexdigest()")], E, "world_sha256"),
    "the file is read a second time": ([(SHA, "world_sha256=hashlib.sha256(a.world[0].read_bytes()).hexdigest()")], E, "world_sha256"),
    "the hash is of the parsed world": ([(SHA, "world_sha256=hashlib.sha256(json.dumps(json.loads(raw)).encode()).hexdigest()")], E, "world_sha256"),
    "the hash is in the record only": ([('"train_seed", "world_sha256", "privileged")', '"train_seed", "privileged")')], E, "world_sha256"),
    "the line lacks an identity field": ([('IDENTITY = ("arm", "run_id", ', 'IDENTITY = ("arm", ')], E, "5_1s"),
}


def main():
    tree, table = Path(sys.argv[1]).resolve(), {}
    with tempfile.TemporaryDirectory(prefix="breaks-") as tmp:
        copy = Path(tmp).resolve() / "tree"
        shutil.copytree(tree, copy, ignore=shutil.ignore_patterns("__pycache__", ".git", "review_responses"))
        runner, source = copy / "experiments" / "evaluate.py", (tree / "experiments" / "evaluate.py").read_text()
        for name, (pairs, file, chosen) in BREAKS.items():
            text = source.replace("\nBY_SKU = ", "\nKEPT = []\nBY_SKU = ")
            for old, new in pairs:
                assert text.count(old) == 1, (name, text.count(old), old)
                text = text.replace(old, new)
            runner.write_text(text)
            env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
            out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", file, "-k", chosen], cwd=copy,
                                 env=env, capture_output=True, text=True, check=False).stdout
            table[name] = {"tests": f"{file} -k '{chosen}'", "red": re.findall(r"^FAILED \S+::(\S+)", out, re.MULTILINE),
                           "last": out.splitlines()[-1]}
            assert " error" not in table[name]["last"], (name, out)
            print(name, "|", table[name]["last"], "|", ", ".join(table[name]["red"]), flush=True)
    good = table["none"]["red"] == [] and " passed" in table["none"]["last"]
    missed = [k for k, v in table.items() if k != "none" and not v["red"]]
    run_dir = Path(os.environ["HARNESS_RUN_DIR"])
    (run_dir / "result.json").write_text(json.dumps({"metrics": {"breaks": len(table) - 1, "caught": len(table) - 1 - len(missed)},
                                                     "unbroken_passes": good, "missed": missed, "table": table}, indent=1) + "\n")
    shutil.copy(__file__, run_dir)
    sys.exit(bool(missed) or not good)


if __name__ == "__main__":
    main()
