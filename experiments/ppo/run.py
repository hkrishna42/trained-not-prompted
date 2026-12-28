"""One training run of a trained arm, with its checkpoints and its learning curve (T3.5c; protocol 4.2, 4.3, 5.1 and 7.1).

    ./h run exec --arm ppo --kind KIND --seed N --config FILE.json [--worlds train] [--campaign NAME] ... -- \\
        env -u UV_WORKING_DIR -u UV_PROJECT PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH= \\
        VECLIB_MAXIMUM_THREADS=1 uv run --locked --no-editable python -m experiments.ppo.run

The training seed is the run's --seed. All else is in the run's --config, with paths from the root of the lab:
  arm           the arm that plays the curve
  store_days    the budget. The run trains the whole rollouts that fit in it, and metrics.store_days is what they used
  train_worlds  the world files that it trains on
  curve_worlds, curve_seeds   the evaluation pairs, on which each of the 20 checkpoints is played after the training
  side_by_side  how many of the curve's episodes play at a time
  arms_file     T2.6's open/arms.json, whose list of the inputs that the rules fix has to be what the network holds (D-0269)
  timing        true for a run that E is worked out from. 4.3 takes E "from measured throughput only", so such a run plays the whole
                curve and neither writes nor prints what an episode gave

experiments/ppo/train.py is attempt 0 and stays as it is. The training episodes are written down by wrapping its views (event 2229), and
each checkpoint when the training reaches it by wrapping its checkpoint(), so that a run which the machine ends leaves those that it
reached (7.1). Every episode of the curve is played by the runner, from the file of its checkpoint (D-0345).

The run does not start if Python would play other code than the sources hold, if the installed storegym is not src/storegym, if the
loader refuses a world, or if the list differs from what the network holds. It stops before the curve if a train world was never
visited, and has no result.json if a file that it uses changed while it went on (event 3225).

Writes, in $HARNESS_RUN_DIR:
  blobs/checkpoints/01.pt to 20.pt   byte for byte the same in a run with the same seed, code and files on the same machine
  blobs/training_episodes.jsonl      each training episode in order: its store slot, its seed, its world and the days it was trained on
  diagnostics.jsonl                  what each update of the network gave
  episodes.jsonl, arm_process.jsonl  the curve as the runner writes a run, each line with the number of its checkpoint; the last
                                     checkpoint's come last. A timed run has no episodes.jsonl
  blobs/trajectories/                official runs only (5.1): one file per episode of the curve
  blobs/<KK>__<world_id>__seed<s>.jsonl  official runs only (10.4, event 4036): the days played in an episode of the curve, KK being
                                     the number of its checkpoint. No run plays from them: a training run that broke off is made
                                     again from the beginning (7.1)
  result.json                        counts, seconds and sha256, and never a score (4.2). NS is pilot.py's
"""
import io
import json
import os
import platform
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
import torch

import storegym
from experiments import evaluate as ev
from experiments.ppo import train as P

KEYS = {"arm", "store_days", "train_worlds", "curve_worlds", "curve_seeds", "side_by_side", "arms_file", "timing"}


class Logged:
    """A train view that writes down the episodes it is asked for."""

    def __init__(self, view, slot, log):
        self.view, self.slot, self.log, self.action_space = view, slot, log, view.action_space

    def reset(self, *, seed, options):
        self.now = {"slot": self.slot, "episode_seed": seed, "world_id": options["world"]["world_id"], "store_days": 0}
        self.log.append(self.now)
        return self.view.reset(seed=seed, options=options)

    def step(self, action):
        self.now["store_days"] += 1
        return self.view.step(action)


def inputs(names):
    """The network's input columns, field by field: on_hand/capacity[0], on_hand/capacity[1] and so on."""
    names = [str(n) for n in names]
    return [f"{n}[{i - names.index(n)}]" for i, n in enumerate(names)]


def held_faults(listed, obs):
    """Where the inputs that the network holds, and the values, are not those that T2.6 lists as fixed for every SKU (4.3, D-0269)."""
    names = P.columns(obs)
    ours = {x: P.FIXED_G1.get(n) for x, n in zip(inputs(names), names, strict=True) if n in P.held_names(P.FIXED_G1)}
    theirs = {f"{e['field']}[{c}]": e["value"] for e in listed if e["scope"] != "position" for c in e["columns"]}
    return [f"{x}: the network holds {ours.get(x, 'nothing')}, and T2.6's list has {theirs.get(x, 'nothing')}"
            for x in sorted(ours.keys() | theirs.keys()) if x not in ours or x not in theirs or ours[x] != theirs[x]]


def add(file, line):
    with open(file, "a") as f:
        f.write(json.dumps(line) + "\n")


def main():
    run_dir = Path(os.environ.get("HARNESS_RUN_DIR") or sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec (lab-runs)"))
    seed = int(os.environ.get("HARNESS_SEED") or sys.exit("the training seed is the run's --seed"))
    config_file = os.environ.get("HARNESS_CONFIG") or sys.exit("a training run needs ./h run exec --config FILE.json")
    config = json.loads((ev.ROOT / config_file).read_bytes())
    if config.keys() != KEYS:
        sys.exit(f"{config_file}: these keys are missing or unknown: {', '.join(sorted(config.keys() ^ KEYS))}")
    arm, timing, official = config["arm"], config["timing"], os.environ.get("HARNESS_RUN_KIND") == "official"
    torch.set_num_threads(1)

    # what this run uses, and whether it may start
    code = [Path(__file__), Path(P.__file__), Path(ev.__file__), ev.arm_path(arm), *(ev.ROOT / "src" / "storegym").rglob("*.py")]
    names = [config_file, config["arms_file"], *config["train_worlds"], *config["curve_worlds"],
             *(str(f.relative_to(ev.ROOT)) for f in code)]
    hashes = lambda: {name: ev.sha256((ev.ROOT / name).read_bytes()) for name in names}
    load = lambda name: json.loads((ev.ROOT / name).read_bytes())
    before, worlds = hashes(), [load(w) for w in config["train_worlds"]]
    ids = [w["world_id"] for w in worlds]
    faults = [*ev.compiled_faults(arm), *ev.other_code(code[:2], sys.pycache_prefix),
              *(f"the installed storegym differs from src/storegym in {f}" for f in ev.stale_files()),
              *(f"two train worlds have the ID {w}" for w in sorted(set(ids)) if ids.count(w) > 1),
              *held_faults(load(config["arms_file"])["fixed_inputs"], storegym.StoreEnv(world=worlds[0]).reset(seed=0)[0])]
    if sys.flags.optimize:
        faults.append("under -O or PYTHONOPTIMIZE no assert of storegym holds")
    if os.environ.get("VECLIB_MAXIMUM_THREADS") != "1":          # Accelerate reads it when numpy is loaded, so it is too late to set here
        faults.append("VECLIB_MAXIMUM_THREADS has to be 1, or the same seed need not give the same bytes")
    if timing and official:
        faults.append("an official run keeps the records of its episodes (5.1), and a timed run shows none")
    if faults:
        sys.exit("this training run does not start: " + "; ".join(faults))
    for w in (*worlds, *map(load, config["curve_worlds"])):      # a world that the loader refuses shows now, not after the training
        storegym.load_world(w)

    # the training
    start, episodes = time.monotonic(), []
    views = [Logged(storegym.ArmView(storegym.StoreEnv(world=worlds[0]), train=True), slot, episodes) for slot in range(P.HP["n_stores"])]
    rollouts = config["store_days"] // (P.HP["n_stores"] * P.HP["n_steps"])
    folder, checkpoints, take = run_dir / "blobs" / "checkpoints", [], P.checkpoint
    folder.mkdir(parents=True)

    def keep(*args):
        """In the place of P.checkpoint: train() itself hands them over at its end alone."""
        ck, k, buffer = take(*args), len(checkpoints) + 1, io.BytesIO()
        file = folder / f"{k:02d}.pt"
        torch.save(ck, buffer)                                   # not to the file itself, whose name torch would write into it
        file.write_bytes(buffer.getvalue())
        checkpoints.append({"checkpoint": k, "file": str(file.relative_to(run_dir)), "sha256": ev.sha256(buffer.getvalue()),
                            "rollout": ck["rollout"], "store_days": ck["store_days"],
                            "never_varied": [x for x, still in zip(inputs(ck["names"]), ck["c_run"], strict=True) if still]})
        return ck
    P.checkpoint = keep
    try:
        P.train(views, worlds, P.FIXED_G1, seed, rollouts, hp=P.HP,
                on_update=lambda k, stats: add(run_dir / "diagnostics.jsonl", {"rollout": k, **stats}))
    finally:
        P.checkpoint = take
    trained = time.monotonic()
    (run_dir / "blobs" / "training_episodes.jsonl").write_text("".join(json.dumps(e) + "\n" for e in episodes))
    of = {w: [e["store_days"] for e in episodes if e["world_id"] == w] for w in ids}
    if never := [w for w, days in of.items() if not sum(days)]:
        sys.exit(f"these train worlds were never visited (event 2229): {', '.join(never)}")

    # the curve
    campaign = ev.ledger_record(run_dir.name).get("campaign")
    raw = [ev.read_checkpoint(run_dir / c["file"], seed) for c in checkpoints]
    todo = list(product(range(len(raw)), config["curve_worlds"], config["curve_seeds"]))

    def play(job):
        k, world, s = job
        days = run_dir / ev.days_name(f"{k + 1:02d}__{load(world)['world_id']}", s) if official else None
        return ev.episode(arm, (ev.ROOT / world).resolve(), s, campaign, run_dir, days_file=days, train_seed=seed, checkpoint=raw[k])

    with ThreadPoolExecutor(config["side_by_side"]) as pool:
        for (k, *_), d in zip(todo, pool.map(play, todo), strict=True):  # in this order; the first failure cancels what has not begun
            e, number, trajectories = d["summary"], {"checkpoint": k + 1}, run_dir / "blobs" / "trajectories"
            if official:
                trajectories.mkdir(exist_ok=True)
                with open(trajectories / f"{k + 1:02d}__{e['world_id']}__seed{e['eval_seed']}.npz", "xb") as f:
                    np.savez_compressed(f, **{name: np.asarray(v) for name, v in d["trajectory"].items()})
            add(run_dir / "arm_process.jsonl", number | {"world_id": e["world_id"], "eval_seed": e["eval_seed"], **d["process"]})
            if not timing:
                add(run_dir / "episodes.jsonl", number | e)
    played = time.monotonic()

    after = hashes()
    if changed := [name for name in names if after[name] != before[name]] + ev.stale_files():
        sys.exit(f"no result: these files changed while the run went on: {', '.join(changed)}")
    result = {
        "metrics": {"store_days": sum(map(sum, of.values())), "train_episodes": len(episodes), "train_worlds": len(of),
                    "curve_episodes": len(todo)},
        "arm": arm, "train_seed": seed, "config": config, "files": before, "checkpoints": checkpoints,
        "train_worlds": {w: {"episodes": len(days), "store_days": sum(days)} for w, days in of.items()},
        "seconds": {"training": trained - start, "curve": played - trained},
        "versions": {"python": platform.python_version(), "torch": torch.__version__, "numpy": np.__version__},
        "note": "counts only; any score is computed from episodes.jsonl by analysis code (protocol 4.2)"}
    (run_dir / "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["metrics"], indent=1))


if __name__ == "__main__":
    main()
