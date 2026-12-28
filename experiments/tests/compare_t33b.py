"""T3.3b: what the runner writes before and after the change, for every arm that runs today. What must be equal is in
docs/review_responses/T3.3b-expected.md. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/compare_t33b.py BEFORE

BEFORE is the last commit without the change. Its files, unpacked in a temporary folder, play beside this checkout's: each
arm on two worlds, in one run of kind dev and one of kind official, and llm-A with the scripted double of
experiments/llm_smoke.py. The worlds are built in code and describe no store. None of these is a run of the lab: each
plays as a test, in a temporary folder. The script writes result.json, which names what differs and holds no profit, and
fails if anything differs."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests" / "sim")]
import simkit as K

from experiments import evaluate as ev  # noqa: F401 (compare_t42d.py takes it from here)

ARMS = ("naive", "random", "basestock", "heuristic", "pto", "oracle", "oracle-list", "hindsight")
MOVED = ("reference_report", "static_profit")  # from the record to by_sku.jsonl (protocol 5.1)
# 5.1's five arms and its identity row, typed here: a list of the runner's own could not show that the runner is wrong
BY_SKU = ("naive", "heuristic", "oracle", "oracle-list", "hindsight")
IDENTITY = ("arm", "run_id", "campaign", "world_id", "declared_worlds", "world_family", "base_world_id", "shift_family",
            "shift_level", "variant", "eval_seed", "train_seed", "world_sha256", "privileged")


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True).stdout


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def rows(file):
    return [json.loads(x) for x in file.read_text().splitlines()]


def make_worlds(folder):
    """Two worlds in which every cost term counts: one with a cost shift, one with a variant, so those fields are not null."""
    for i, more in enumerate(({"shift": {"factor": "s_c", "value": 3 / 7}}, {"variants": [{"param": "P32", "value": 0.5}]})):
        w = K.make_world(n=3, t=21, params_seed=i, sku={"shelf_life": [0, 3, 10]}, lost_sale_penalty=0.2, disposal_rate=0.08,
                         terminal_value=0.6, family="dev", world_id=f"dev-t33b-{i}", **more)
        file = folder / f"w{i}.json"
        file.write_text(json.dumps(w))
        yield file


def play(tree, run_dir, kind, command):
    run_dir.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")}
    env.update(HARNESS_RUN_KIND=kind, HARNESS_WORLDS="dev", HARNESS_RUN_DIR=str(run_dir), HARNESS_RUN_ID="R-t33b",
               HARNESS_MOCK="1", HARNESS_CONFIG="configs/llm/scripted.json")
    subprocess.run([sys.executable, "-m", *command], cwd=tree, env=env, check=True, stdout=subprocess.DEVNULL)


def differences(old, new, worlds):
    """What differs between the folders of one run before and after, the change itself aside. worlds: each episode's file."""
    was, now = rows(old / "episodes.jsonl"), rows(new / "episodes.jsonl")
    arm = now[0]["arm"]
    written = (new / "by_sku.jsonl").exists()
    skus = rows(new / "by_sku.jsonl") if written else [dict.fromkeys(MOVED)] * len(now)  # any other arm had nothing to move
    files = [{f.relative_to(d).as_posix() for f in d.rglob("*") if f.is_file()} for d in (old, new)]
    bad = [f"the file {f}" for f in sorted(files[0] ^ files[1] ^ ({"by_sku.jsonl"} if arm in BY_SKU else set()))]
    if arm != "llm-A" and (old / "result.json").read_bytes() != (new / "result.json").read_bytes():  # llm_smoke's has times
        bad.append("result.json")
    for i, (a, b, line, world) in enumerate(zip(was, now, skus, worlds, strict=True)):
        want = {k: v for k, v in a.items() if k not in MOVED}
        got = {k: v for k, v in b.items() if k != "world_sha256"}
        if json.dumps(want) != json.dumps(got):                  # as text: every digit, and the order of the fields
            named = [k for k in {**want, **got} if want.get(k, "absent") != got.get(k, "absent")]
            bad.append(f"record {i}: " + (", ".join(named) or "the order"))
        if b.get("world_sha256") != sha(world):
            bad.append(f"record {i}: world_sha256")
        bad += [f"by_sku.jsonl {i}: {k}" for k in MOVED if line[k] != a[k]]
        if written:
            bad += [f"by_sku.jsonl {i}: {k}" for k in IDENTITY if line.get(k, "absent") != b.get(k)]
            if abs(sum(line["profit_by_sku"]) - b["profit"]) > 1e-8 * max(1.0, abs(b["profit"])):
                bad.append(f"by_sku.jsonl {i}: the profits do not add up")
    for f in sorted((old / "trajectories").glob("*.npz")):
        with np.load(f) as a, np.load(new / "trajectories" / f.name) as b:
            if a.files != b.files or any(a[k].dtype != b[k].dtype or not np.array_equal(a[k], b[k]) for k in a.files):
                bad.append(f"trajectory {f.name}")
    return {"episodes": len(now), "differences": bad}


def main():
    before, table = git("rev-parse", f"{sys.argv[1]}^{{commit}}").decode().strip(), {}
    with tempfile.TemporaryDirectory(prefix="t33b-") as tmp:
        tmp = Path(tmp).resolve()
        tree = tmp / "tree"
        tree.mkdir()
        subprocess.run(["tar", "-x", "-C", str(tree)], check=True, input=git(
            "archive", before, "experiments", "src", "tests/sim", "configs", "prompts", "tools", "h"))
        worlds = list(make_worlds(tmp))
        runs = [(f"{arm}, {kind}", kind, ["experiments.evaluate", "--arm", arm, "--world", *map(str, worlds), "--seeds", "0"])
                for arm in ARMS for kind in ("dev", "official")]
        for name, kind, command in [*runs, ("llm-A, smoke", "smoke", ["experiments.llm_smoke"])]:
            old, new = tmp / f"{len(table)}-before", tmp / f"{len(table)}-after"
            play(tree, old, kind, command)
            play(ROOT, new, kind, command)
            table[name] = differences(old, new, [new / "world.json"] if "smoke" in name else worlds)
            print(name, table[name], flush=True)
        runner = {"before": sha(tree / "experiments" / "evaluate.py"), "after": sha(ROOT / "experiments" / "evaluate.py")}
    found = sum(len(x["differences"]) for x in table.values())
    (Path(os.environ["HARNESS_RUN_DIR"]) / "result.json").write_text(json.dumps({
        "metrics": {"runs": len(table), "episodes": sum(x["episodes"] for x in table.values()), "differences": found},
        "before": before, "runner_sha256": runner, "runs": table}, indent=1) + "\n")
    sys.exit(bool(found))


if __name__ == "__main__":
    main()
