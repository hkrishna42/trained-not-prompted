"""T4.2d (4): what the runner writes before the change, after its first step and now, for every arm that runs today. What must
be equal is in docs/review_responses/T4.2d-expected.md. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/compare_t42d.py BEFORE STEP1

BEFORE is the last commit without the change. In STEP1 the arm has a process of its own, and its seed is still the evaluation
seed. This checkout has the seed rule too. All three play the same episodes: each arm on two worlds in a run of kind official,
and llm-A with the scripted double of experiments/llm_smoke.py. The two older runners play from BEFORE's files in temporary
folders, so an arm that changed after STEP1 does not look like a change of the runner. Both have this checkout's src: the
simulator is not what is compared, and an official run refuses a storegym that is not its src. The worlds are built in code and
describe no store, and none of these is a run of the lab: each plays as a test (compare_t33b.py). The script writes result.json,
which names what differs and holds no profit. It fails if step 1 changes more than it adds, or if the seed rule changes any arm
but pto and random, or not both of them."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from compare_t33b import ARMS, ROOT, K, ev, git, play, rows, sha

TIMES = ("ts", "latency_s")  # of a line in the call log
DRAWS = {"pto", "random"}  # the arms that use their seed (protocol 10.10, T4.2d)


def make_worlds(folder):
    """compare_t33b's two, a cost shift and a variant, but longer than the 28 days that profit_before_tail leaves out."""
    for i, more in enumerate(({"shift": {"factor": "s_c", "value": 3 / 7}}, {"variants": [{"param": "P32", "value": 0.5}]})):
        w = K.make_world(n=3, t=35, params_seed=i, sku={"shelf_life": [0, 3, 10]}, lost_sale_penalty=0.2, disposal_rate=0.08,
                         terminal_value=0.6, family="dev", world_id=f"dev-t42d-{i}", **more)
        file = folder / f"w{i}.json"
        file.write_text(json.dumps(w))
        yield file


def differences(old, new, *, fields=(), files=()):
    """What differs between the folders of one run under two runners. fields and files: what only the newer one writes."""
    names = [{f.relative_to(d).as_posix() for f in d.rglob("*") if f.is_file()} for d in (old, new)]
    bad = [f"the file {f}" for f in sorted(names[0] ^ names[1] ^ set(files))]
    for name in sorted((names[0] & names[1]) - {"arm_process.jsonl"}):  # which has the paths of its own episode
        a, b = old / name, new / name
        if name.endswith(".npz"):
            with np.load(a) as x, np.load(b) as y:
                if x.files != y.files or any(x[k].dtype != y[k].dtype or not np.array_equal(x[k], y[k]) for k in x.files):
                    bad.append(name)
        elif name.endswith(".jsonl"):
            for i, (x, y) in enumerate(zip(rows(a), rows(b), strict=True)):
                bad += [f"{name} {i}: no {k}" for k in fields if name == "episodes.jsonl" and y[k] is None and y["days_run"] > ev.TAIL]
                x, y = ({k: v for k, v in r.items() if k not in (*TIMES, *fields)} for r in (x, y))
                if json.dumps(x) != json.dumps(y):               # as text: every digit, and the order of the fields
                    bad.append(f"{name} {i}: " + (", ".join(k for k in {**x, **y} if x.get(k, "absent") != y.get(k, "absent")) or "the order"))
        elif a.read_bytes() != b.read_bytes() and not (name == "result.json" and (new / "llm_calls.jsonl").exists()):  # it has times
            bad.append(name)
    return bad


def main():
    commits = {name: git("rev-parse", f"{c}^{{commit}}").decode().strip() for name, c in zip(("before", "step1"), sys.argv[1:], strict=True)}
    table = {}
    with tempfile.TemporaryDirectory(prefix="t42d-") as tmp:
        tmp = Path(tmp).resolve()
        trees = {name: tmp / name for name in commits} | {"now": ROOT}
        for name, commit in commits.items():
            shutil.copytree(ROOT / "src", trees[name] / "src")
            subprocess.run(["tar", "-x", "-C", str(trees[name])], check=True,
                           input=git("archive", commits["before"], "experiments", "tests/sim", "configs", "prompts", "tools", "h"))
            (trees[name] / "experiments" / "evaluate.py").write_bytes(git("show", f"{commit}:experiments/evaluate.py"))
        worlds = [str(w) for w in make_worlds(tmp)]
        for arm in (*ARMS, "llm-A"):
            kind, command = ("smoke", ["experiments.llm_smoke"]) if arm == "llm-A" else (
                "official", ["experiments.evaluate", "--arm", arm, "--world", *worlds, "--seeds", "0"])
            ran = {name: tmp / f"{arm}-{name}" for name in trees}
            for name, tree in trees.items():
                play(tree, ran[name], kind, command)
            table[arm] = {"episodes": len(rows(ran["now"] / "episodes.jsonl")),
                          "step1": differences(ran["before"], ran["step1"], fields=("profit_before_tail",),
                                               files=() if arm in ev.PRIVILEGED else ("arm_process.jsonl",)),
                          "seed_rule": differences(ran["step1"], ran["now"])}
            print(arm, table[arm], flush=True)
        runner = {name: sha(tree / "experiments" / "evaluate.py") for name, tree in trees.items()}
    found, changed = sum(len(x["step1"]) for x in table.values()), sorted(arm for arm, x in table.items() if x["seed_rule"])
    (Path(os.environ["HARNESS_RUN_DIR"]) / "result.json").write_text(json.dumps({
        "metrics": {"arms": len(table), "episodes": sum(x["episodes"] for x in table.values()), "differences_of_step1": found,
                    "arms_changed_by_the_seed_rule": len(changed)},
        "changed_by_the_seed_rule": changed, "commits": commits, "runner_sha256": runner, "arms": table}, indent=1) + "\n")
    sys.exit(found > 0 or set(changed) != DRAWS)


if __name__ == "__main__":
    main()
