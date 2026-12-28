"""T3.5b (6): the days on file change nothing in a dev or a smoke run, and in an official run they add what protocol 10.4 asks for and
nothing else. Not a test module. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/compare_t35b.py BEFORE

BEFORE is the last commit without the change. Its runner plays from its own files in a temporary folder, and this checkout's from this
folder: each arm on compare_t42d.py's two simulated stores, in one run of kind dev and one of kind official, and llm-A with the scripted
double in a smoke run. Every file of the run has to be equal, the times in the smoke run's log and result.json apart, and so has what each
arm's process was given. An official run alone has more now: for each episode the file of its days, with the actions that its trajectory
has, and two entries in result.json, which say that nothing came from file. None of these is a run of the lab: each plays as a test, without
a record. ppo is not among them, because its checkpoint would have to lie in this checkout; tests/runner plays it. The script writes
result.json, which names what differs and holds no profit, and it fails if anything does."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import compare_t42d as kit
import numpy as np
from compare_t35a import given


def more(old, new):
    """What an official run has more than before, as (the files of the days, what is wrong with them or with result.json)."""
    files, bad = [], []
    for e in kit.rows(new / "episodes.jsonl"):
        name = f"{e['world_id']}__seed{e['eval_seed']}"
        files.append(f"blobs/{name}.jsonl")
        with np.load(new / "trajectories" / f"{name}.npz") as t:
            played = [{"day": day, "action": {"price": price, "order": order}}
                      for day, (price, order) in enumerate(zip(t["action_price"].tolist(), t["action_order"].tolist(), strict=True))]
        if not (new / files[-1]).exists() or kit.rows(new / files[-1]) != played:
            bad.append(f"{files[-1]} against the trajectory")
    was, now = (json.loads((rd / "result.json").read_text()) for rd in (old, new))
    return files, bad + ["result.json"] * (now != was | {"note_seq": None, "from_file": []})


def timeless(rd):
    """The smoke run's result.json without the one time in it, as text. kit.differences() does not compare that file."""
    result = json.loads((rd / "result.json").read_text())
    del result["metrics"]["wall_seconds_per_day_without_the_model"]
    return json.dumps(result)


def main():
    before, table = kit.git("rev-parse", f"{sys.argv[1]}^{{commit}}").decode().strip(), {}
    with tempfile.TemporaryDirectory(prefix="t35b-") as tmp:
        tmp = Path(tmp).resolve()
        shutil.copytree(kit.ROOT / "src", tmp / "tree" / "src")
        subprocess.run(["tar", "-x", "-C", str(tmp / "tree")], check=True,
                       input=kit.git("archive", before, "experiments", "tests/sim", "configs", "prompts", "tools", "h"))
        worlds = [str(w) for w in kit.make_worlds(tmp)]
        runs = [(f"{arm}, {kind}", kind, ["experiments.evaluate", "--arm", arm, "--world", *worlds, "--seeds", "0"])
                for arm in kit.ARMS for kind in ("dev", "official")]
        for name, kind, command in [*runs, ("llm-A, smoke", "smoke", ["experiments.llm_smoke"])]:
            old, new = tmp / f"{len(table)}-before", tmp / f"{len(table)}-now"
            kit.play(tmp / "tree", old, kind, command)
            kit.play(kit.ROOT, new, kind, command)
            files, bad = more(old, new) if kind == "official" else ([], ["result.json"] * (kind == "smoke" and timeless(old) != timeless(new)))
            found = [x for x in kit.differences(old, new, files=files) if kind != "official" or x != "result.json"]  # more() has it there
            table[name] = {"episodes": len(kit.rows(new / "episodes.jsonl")),
                           "differences": found + bad + ["arm_process.jsonl"] * (given(old) != given(new))}
            print(name, table[name], flush=True)
        runner = {name: kit.sha(tree / "experiments" / "evaluate.py") for name, tree in (("before", tmp / "tree"), ("now", kit.ROOT))}
    found = sum(len(x["differences"]) for x in table.values())
    Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps({
        "metrics": {"runs": len(table), "episodes": sum(x["episodes"] for x in table.values()), "differences": found},
        "before": before, "runner_sha256": runner, "runs": table}, indent=1) + "\n")
    sys.exit(found > 0)


if __name__ == "__main__":
    main()
