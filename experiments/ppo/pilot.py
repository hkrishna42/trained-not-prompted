"""What T3.5 works out from the files of finished training runs (T3.5c; protocol 4.2, 4.3 and 7.1, event 3542).

    ./h run exec --kind analysis --inputs R-,... -- env ... uv run --locked --no-editable python -m experiments.ppo.pilot budget|read --index FILE
    ./h run exec --kind analysis --inputs R-,R- -- env ... uv run --locked --no-editable python -m experiments.ppo.pilot same

budget   E, "the largest budget for which one training run of PPO's attempt-0 configuration finishes within 8 hours", rounded down to
         10,000 store-days. Inputs: three timed runs of experiments/ppo/run.py from one configuration, with the training seeds 0, 1 and
         2 (D-0514), which show no score. The seconds of a whole run are the harness's own. What is not training, the curve above all,
         takes as long at any budget, and the training takes as long as its store-days say. The slowest run decides, and all of them have
         to have gone on at one moment, as the pilot's trainings will (D-0417). Writes pilot.json too, the configuration of the pilot's
         trainings: that of the timed runs with E in it and the scores kept. --hours shows the whole chain on constructed stores in minutes
read     the pilot. Inputs: the run that gave E, the trainings with seeds 0, 1 and 2 from its pilot.json, and the runs of naive and
         oracle on the same pairs. NS at a checkpoint is the mean over the pairs, and at the last one it is the seed's dev score (4.2).
         A curve is flat, rising or falling by Delta_flat at delta / 2. If one of them rises, E is doubled once, without a further
         check. 4.2's term for the training noise is 2 s^2, with s^2 the variance (n - 1) of the three dev scores. The input shares are
         those of the last checkpoints' episodes, pooled, by training seed and by field; those of every checkpoint stand beside its
         score. No profit and no score of a single pair is given
same     whether two runs with one training seed wrote the same files, but for times, paths and the runs' own IDs (7.1). The exit status
         is 1 if they did not

FILE is the index.json of T2.6's set of worlds, of which `family` and `sha256` of each entry of `worlds` are read. budget and read stop
unless the runs trained on all its train worlds and played the curve on all its dev worlds, each once and by content, with the dev
evaluator's seeds 1000 to 1004 (4.2 and 6). Constructed stores have an index of their own and the same rule.

A run that did not end well, or that is not what the rule reads, stops the analysis. Each writes $HARNESS_RUN_DIR/result.json.
"""
import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from experiments import evaluate as ev
from experiments.ppo.crosscheck import flatness

HOURS, STEP, SEEDS, CHECKPOINTS = 8.0, 10_000, [0, 1, 2], range(1, 21)  # protocol 4.3 and 6
DEV_SEEDS = [1000, 1001, 1002, 1003, 1004]                              # the dev evaluator's (4.2 and 6)
TRAIN = "experiments/ppo/train.py"                                      # attempt 0's file


def need(yes, why):
    if not yes:
        sys.exit(why)


def lines(run, name):
    return [json.loads(x) for x in (run.folder / name).read_text().splitlines()]


def finished(run_id, results):
    """A run with its record in the ledger, its folder and its result.json."""
    filed, folder = ev.ledger_record(run_id), results / run_id
    need(filed.get("exit") == 0, f"{run_id} did not end ok, so nothing of it is used (7.1)")
    return SimpleNamespace(id=run_id, filed=filed, folder=folder, result=json.loads((folder / "result.json").read_text()))


def on_the_studys_worlds(run, index):
    """Stops unless this run trained on every train world of the index and played its curve on every dev world, each once and by its
    content, with the dev evaluator's seeds."""
    config, files = run.result["config"], run.result["files"]
    for key, family in (("train_worlds", "train"), ("curve_worlds", "dev")):
        need(sorted(files[w] for w in config[key]) == sorted(w["sha256"] for w in index["worlds"] if w["family"] == family),
             f"{run.id}: its {key} are not all the {family} worlds of the index, each once")
    need(config["curve_seeds"] == DEV_SEEDS, f"{run.id}: its curve does not have the dev evaluator's seeds 1000 to 1004")


# ------------------------------------------------------------------ E
def largest_budget(store_days, training, whole, hours=HOURS):
    """E by one timed run, which trained store_days in `training` of its `whole` seconds."""
    return int((hours * 3600 - (whole - training)) * store_days / training // STEP * STEP)


def budget(runs, index, hours):
    need(sorted(r.result["train_seed"] for r in runs) == SEEDS,
         "E needs three timed runs with the training seeds 0, 1 and 2, each once: the slowest decides, and one left out could raise it (D-0514)")
    first = runs[0].result
    for r in runs:
        need(r.result["config"]["timing"] and not (r.folder / "episodes.jsonl").exists(),
             f"{r.id} shows a score, and E comes from measured time only (4.3)")
        need(r.result["files"] == first["files"], f"{r.id} and {runs[0].id} did not use the same files")
    on_the_studys_worlds(runs[0], index)
    need(max(r.filed["started"] for r in runs) < min(r.filed["ended"] for r in runs),
         "the timed runs did not all go on at one moment, and the pilot's trainings run side by side (D-0417)")
    by_run = {r.id: largest_budget(r.result["metrics"]["store_days"], r.result["seconds"]["training"], r.filed["seconds"], hours)
              for r in runs}
    need(min(by_run.values()) >= STEP, f"no budget fits in {hours} hours: {by_run}")
    return {"metrics": {"E": min(by_run.values()), "hours": hours}, "by_run": by_run, "train_py": first["files"][TRAIN],
            "curve_episodes": first["metrics"]["curve_episodes"], "curve_side_by_side": first["config"]["side_by_side"],
            "seconds": {r.id: {"whole": r.filed["seconds"], **r.result["seconds"]} for r in runs},
            "times": {r.id: {k: r.filed[k] for k in ("started", "ended")} for r in runs},
            "hosts": sorted({r.filed["host"] for r in runs})}


# ------------------------------------------------------------------ the pilot
def curve_records(run):
    """The records of a training run by checkpoint and pair, each of them played from the file of its checkpoint."""
    records, config = lines(run, "episodes.jsonl"), run.result["config"]
    played = {(e["checkpoint"], e["world_id"], e["eval_seed"]): e for e in records}
    pairs = {k[1:] for k in played}
    need(len(pairs) == len(config["curve_worlds"]) * len(config["curve_seeds"]) and len(records) == len(played)
         and played.keys() == {(k, *p) for k in CHECKPOINTS for p in pairs},
         f"{run.id} has not one of all the episodes that its 20 checkpoints play")
    sha = {c["checkpoint"]: c["sha256"] for c in run.result["checkpoints"]}
    need([(p["checkpoint"], p["world_id"], p["eval_seed"], p["files"]["checkpoint.pt"]) for p in lines(run, "arm_process.jsonl")]
         == [(*k, sha[k[0]]) for k in played], f"{run.id} played another file than that of the checkpoint")
    need(not any(e["held_input_days"] for e in records),
         f"in {run.id} an input that the network holds moved, which is a bug (4.3): no figure is given")
    return played


def scale(versions, naive, oracle):
    """5.4: what NS needs on each pair, (naive's profit, D), and the pairs on which NS is not defined, each with the reason."""
    rows = {arm: lines(r, "episodes.jsonl") for arm, r in (("naive", naive), ("oracle", oracle))}
    anchors = {arm: {(e["world_id"], e["eval_seed"]): e for e in x} for arm, x in rows.items()}
    need(all(len(anchors[arm]) == len(x) for arm, x in rows.items()), "the run of naive or of oracle has two episodes of one pair")
    of, without = {}, []
    for pair, version in sorted(versions.items()):
        there = {arm: x.get(pair) for arm, x in anchors.items()}
        need(all(e["world_sha256"] == version for e in there.values() if e), f"naive or oracle played another version of {pair[0]}")
        if missing := [arm for arm, e in there.items() if not e]:
            without.append([*pair, f"no episode of {' and '.join(missing)}"])
        elif (d := there["oracle"]["profit"] - there["naive"]["profit"]) <= 0:
            without.append([*pair, "D <= 0"])
        else:
            of[pair] = there["naive"]["profit"], d
    need(of, "NS is defined on no pair")
    return of, without


def shares(records):
    """4.3's shares of these episodes: the days with an untrained and with a clipped input over the days, and each field's clipped
    input-days over its input-days. A field of which every input is held or never varied has none."""
    days, by_field = sum(e["days_run"] for e in records), {f: Counter() for f in records[0]["clip_input_days_by_field"]}
    for e in records:
        for f, n in e["clip_input_days_by_field"].items():
            by_field[f].update(n)
    return {"days": days, "untrained": sum(e["untrained_input_days"] for e in records) / days,
            "clipped": sum(e["clip_input_days"] for e in records) / days,
            "clipped_by_field": {f: n["clipped"] / n["input_days"] for f, n in by_field.items() if n["input_days"]}}


def is_the_pilot(run, seed, given):
    """Stops unless this is the training with this seed from the pilot.json of the run that gave E, by the train.py that was timed."""
    files = run.result["files"]
    need(run.filed["seed"] == seed and files.get(run.filed["config"]) == run.filed["config_sha"],
         f"{run.id}: the ledger has another training seed or configuration than the run used")
    need(run.filed["config_sha"] == given.filed["files"]["pilot.json"]["sha"],
         f"{run.id} did not train from the pilot.json of {given.id}, but at another budget, on other worlds or with another curve. The rule "
         "reads the curves at E and doubles it once, without a further check (4.3)")
    need(files[TRAIN] == given.result["train_py"], f"{run.id} trained another train.py than the one that was timed for E")


def read(runs, index):
    given = [r for r in runs if "E" in r.result["metrics"]]
    trained = sorted((r for r in runs if "train_seed" in r.result), key=lambda r: r.result["train_seed"])
    others = {lines(r, "episodes.jsonl")[0]["arm"]: r for r in runs if r not in given and r not in trained}
    need(len(given) == 1, "the inputs need the one run that gave E")
    need([r.result["train_seed"] for r in trained] == SEEDS, "4.3's pilot has the training seeds 0, 1 and 2, each once")
    need(others.keys() == {"naive", "oracle"} and len(runs) == 6, "beside these the inputs are one run of naive and one of oracle")
    first, played = given[0].result, {}
    E = first["metrics"]["E"]
    for seed, r in enumerate(trained):
        is_the_pilot(r, seed, given[0])
        on_the_studys_worlds(r, index)
        need(r.result["files"] == trained[0].result["files"], f"{r.id} and {trained[0].id} did not use the same files")
        played[seed] = curve_records(r)
    everything = [e for x in played.values() for e in x.values()]
    versions, families = {}, sorted({e["world_family"] for e in everything})
    for e in everything:
        need(versions.setdefault((e["world_id"], e["eval_seed"]), e["world_sha256"]) == e["world_sha256"],
             "the curves were not played on one version of each world")
    need(first["metrics"]["hours"] == HOURS or families == ["small"], "E is for 8 hours (4.3), and other hours are for constructed stores")
    ns_of, without = scale(versions, others["naive"], others["oracle"])

    seeds, last = {}, {}
    for seed, r in enumerate(trained):
        curve = []
        for c in r.result["checkpoints"]:
            now = {k[1:]: e for k, e in played[seed].items() if k[0] == c["checkpoint"]}
            of = shares(list(now.values()))
            curve.append({"checkpoint": c["checkpoint"], "store_days": c["store_days"],
                          "ns": float(np.mean([(now[pair]["profit"] - low) / d for pair, (low, d) in ns_of.items()])),
                          "untrained": of["untrained"], "clipped": of["clipped"], "never_varied": len(c["never_varied"])})
        last[seed] = list(now.values())
        seeds[seed] = {"run_id": r.id, "host": r.filed["host"], "seconds": r.filed["seconds"], "dev_score": curve[-1]["ns"],
                       **flatness([x["ns"] for x in curve]), "curve": curve}
    doubled = any(s["reading"] == "rising" for s in seeds.values())
    variance = float(np.var([s["dev_score"] for s in seeds.values()], ddof=1))
    never = [set(r.result["checkpoints"][-1]["never_varied"]) for r in trained]
    pooled = shares([e for x in last.values() for e in x])
    return {
        "metrics": {"E": E, "doubled": doubled, "E_from_now_on": 2 * E if doubled else E,
                    "sigma2_train": variance, "training_noise_term": 2 * variance,
                    "pairs": len(versions), "pairs_without_ns": len(without),
                    "untrained_share": pooled["untrained"], "clipped_share": pooled["clipped"],
                    **{f"{k}_seed_{seed}": s[k] for seed, s in seeds.items() for k in ("dev_score", "delta_flat", "reading")}},
        "attempt_0": None if doubled else {k: seeds[0][k] for k in ("run_id", "dev_score")},
        "unstable_seeds": [seed for seed, s in seeds.items() if s["reading"] == "falling"],
        "seeds": seeds, "pairs_without_ns": without, "world_families": families,
        "input_shares": {"pooled": pooled, **{seed: shares(x) for seed, x in last.items()}},
        "never_varied": {"in_every_seed": sorted(set.intersection(*never)),
                         "in_some_seeds": sorted(set.union(*never) - set.intersection(*never))}}


# ------------------------------------------------------------------ a training made twice
def content(run):
    """What a repeat has to give again. The process records hold times and temporary paths, and stdout.log what uv says."""
    of = {name: f["sha"] for name, f in run.filed["files"].items() if name not in ("arm_process.jsonl", "stdout.log")}
    of["result.json"] = {k: v for k, v in run.result.items() if k != "seconds"}
    if "episodes.jsonl" in of:
        of["episodes.jsonl"] = [{k: v for k, v in e.items() if k not in ("run_id", "campaign")} for e in lines(run, "episodes.jsonl")]
    return of


def same(runs):
    need(len({r.id for r in runs}) == len(runs) == 2, "two different runs are compared")
    a, b = map(content, runs)
    differ = sorted(name for name in a.keys() | b.keys() if a.get(name) != b.get(name))
    return {"metrics": {"same": not differ, "files_compared": len(a.keys() | b.keys()), "files_that_differ": len(differ)}, "differ": differ}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("what", choices=("budget", "read", "same"))
    p.add_argument("--hours", type=float, default=HOURS)
    p.add_argument("--index", type=Path)
    a = p.parse_args(argv)
    run_dir = Path(os.environ.get("HARNESS_RUN_DIR") or sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec"))
    runs = [finished(x, run_dir.parent) for x in os.environ.get("HARNESS_INPUTS", "").split(",") if x]
    need(runs, "the runs to read are the run's --inputs")
    if a.what == "same":
        result = same(runs)
    else:
        text = (a.index or sys.exit("--index: budget and read need the index of the set of worlds")).read_bytes()
        index = json.loads(text)
        result = {**(budget(runs, index, a.hours) if a.what == "budget" else read(runs, index)),
                  "index": {"file": str(a.index), "sha256": ev.sha256(text)}}
    (run_dir / "result.json").write_text(json.dumps({**result, "inputs": [r.id for r in runs]}, indent=1) + "\n")
    if a.what == "budget":                                                # so that nobody types E
        config = {**runs[0].result["config"], "store_days": result["metrics"]["E"], "timing": False}
        (run_dir / "pilot.json").write_text(json.dumps(config, indent=1) + "\n")
    print(json.dumps(result["metrics"], indent=1))
    if a.what == "same" and result["differ"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
