"""T3.5a: the training seed and the checkpoint change nothing for any other arm. Not a test module. Run from the repository root, under
./h run exec:

    uv run --locked --no-editable python experiments/tests/compare_t35a.py BEFORE

BEFORE is the last commit without the change. Its runner plays from its own files in a temporary folder, and this checkout's from this
folder: each arm on compare_t42d.py's two simulated stores in a run of kind official, and llm-A with the scripted double. Every record,
line by SKU, trajectory and log has to be equal, and so has what each arm's process was given: its command line and its parent's, the
names of its variables, its files and the first morning's line. The script writes result.json, which names what differs and holds no
profit, and it fails if anything does."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import compare_t42d as kit


def given(rd):
    """What arm_process.jsonl says of each episode, without the values of the variables, two of which are paths of the episode's own."""
    file = rd / "arm_process.jsonl"
    return [p | {"environment": sorted(p["environment"])} for p in kit.rows(file)] if file.exists() else None


def main():
    [commit] = [kit.git("rev-parse", f"{c}^{{commit}}").decode().strip() for c in sys.argv[1:]]
    table = {}
    with tempfile.TemporaryDirectory(prefix="t35a-") as tmp:
        tmp = Path(tmp).resolve()
        shutil.copytree(kit.ROOT / "src", tmp / "tree" / "src")
        subprocess.run(["tar", "-x", "-C", str(tmp / "tree")], check=True,
                       input=kit.git("archive", commit, "experiments", "tests/sim", "configs", "prompts", "tools", "h"))
        worlds = [str(w) for w in kit.make_worlds(tmp)]
        for arm in (*kit.ARMS, "llm-A"):
            kind, command = ("smoke", ["experiments.llm_smoke"]) if arm == "llm-A" else (
                "official", ["experiments.evaluate", "--arm", arm, "--world", *worlds, "--seeds", "0"])
            old, new = tmp / f"{arm}-before", tmp / f"{arm}-now"
            kit.play(tmp / "tree", old, kind, command)
            kit.play(kit.ROOT, new, kind, command)
            table[arm] = {"episodes": len(kit.rows(new / "episodes.jsonl")),
                          "differences": kit.differences(old, new) + ["arm_process.jsonl"] * (given(old) != given(new))}
            print(arm, table[arm], flush=True)
        runner = {name: kit.sha(tree / "experiments" / "evaluate.py") for name, tree in (("before", tmp / "tree"), ("now", kit.ROOT))}
    found = sum(len(x["differences"]) for x in table.values())
    Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps({
        "metrics": {"arms": len(table), "episodes": sum(x["episodes"] for x in table.values()), "differences": found},
        "before": commit, "runner_sha256": runner, "arms": table}, indent=1) + "\n")
    sys.exit(found > 0)


if __name__ == "__main__":
    main()
