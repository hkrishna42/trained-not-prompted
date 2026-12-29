"""The ten final learning curves of ppo: how many rise, are flat or fall, and the one sentence that protocol 4.3 allows (T3.14a; 5.4, 7.1, 13.2).

  ./h run exec --kind analysis --inputs R-...,R-... --config <file>.json ... -- \\
      env ... uv run --locked --no-editable python -m analysis.learning_curves --index worlds/index.json

The inputs are the ten completed official trainings of train-v1, the one run each of naive and oracle that the campaign's decision names, and the
runs of ppo in dev-v1 with the training seeds 100 to 109. The program finds them in the ledger by itself, and stops if the inputs are others.

The configuration is one JSON object, of which this program reads:
  campaign_decision  the decision on train-v1 (7.1). Its file names exactly one run of naive and one of oracle
  fallback, fallback_words  as analysis/records.py has them. Under 5.4's fallback the hindsight bound ends the gap, and the decision names a run of hindsight

Scores, windows and limits are those of experiments/ppo: finished(), curve_records(), scale(), shares() and flatness(). Every stop comes before the first
file is written. The expected answers of the tests, and what a person has to check beside this, are in docs/review_responses/T3.14a-expected.md.

Writes, in $HARNESS_RUN_DIR: claims.json with the sentence, result.json, and two tables: final_curves (one row for each seed) and final_curve_points.
"""
import argparse
import csv
import json
import os
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from analysis import confirm as A
from analysis import records as R
from experiments import evaluate as ev
from experiments.ppo import pilot as T
from experiments.ppo.crosscheck import DELTA, flatness

SEEDS, CAMPAIGN = R.PPO_SEEDS, "train-v1"
ON = "development worlds"  # 7.1: a learning curve carries the label of the worlds on which it is scored
# 4.3's two sentences, fixed before any curve existed. What follows "converged" is what 5.4 has the paper say beside that word
CONVERGED = (f"On {ON}, PPO converged: the learning curves of all ten final training seeds were flat. A larger gap between the naive rule and the reference planner makes "
             "every difference in score smaller, and so makes a flat curve, and with it this statement, easier to reach. Neither a stronger reference planner nor a weaker naive "
             "rule is conservative everywhere.")
COUNTED = f"On {ON}, the learning curves of PPO's ten final training seeds were rising for {{rising}}, flat for {{flat}} and falling for {{falling}}."


def shown(drift):
    """A drift with three digits, or with more if it would else be printed as 0 or on the other side of the limit."""
    return next(text for text in (f"{drift + 0.0:.{digits}f}" for digits in range(3, 30))
                if (abs(float(text)) < DELTA / 2) == (abs(drift) < DELTA / 2) and (float(text) == 0) == (drift == 0))


def decided(events, name, root):
    """A decision's event, and its text from the file that the ledger has."""
    event = next((e for e in events if e["type"] == "decision" and e["data"]["id"] == name), None)
    T.need(event, f"{name} is not a decision in the ledger")
    file = root / event["data"]["file"]
    T.need(file.is_file() and R.sha(file) == event["data"]["sha"], f"the file of {name} is not the one that the ledger has")
    return event, file.read_text()


def chosen(events, decision, root, top):
    """What is read, by the ledger alone: {training seed: its run}, {naive or the arm that ends the gap: its run}, the runs of dev-v1, and the starts of each
    seed (7.1), which are counted as records.report() counts them."""
    runs = R.started(events)
    trainings = [r for r in runs.values() if r.arm == "ppo" and "experiments.evaluate" not in r.start["cmd"] and r.start["seed"] in SEEDS]
    official, trained = [r for r in trainings if r.start["kind"] == "official"], {}
    for seed in SEEDS:
        done = [r for r in official if r.ok and r.start["seed"] == seed]
        T.need(len(done) == 1 and done[0].campaign == CAMPAIGN, f"training seed {seed} has {len(done)} completed official runs"
               f"{''.join(f', {r.id} of {r.campaign}' for r in done)}, and 4.3 reads exactly one, of {CAMPAIGN}")
        trained[seed] = done[0].id
    event, text = decided(events, decision, root)
    T.need(all(r.follows(event) for r in official), f"{decision} was filed after the first official training of a final seed, and 7.1 wants it before")
    named, anchors = [runs[x] for x in dict.fromkeys(re.findall(r"R-\d{8}-\d{6}-[0-9a-f]{6}", text)) if x in runs], {}
    for arm in ("naive", top):
        own = [r.id for r in named if r.arm == arm]
        T.need(len(own) == 1, f"{decision} names {len(own)} runs of {arm}, and the curves are scored against exactly one")
        anchors[arm] = own[0]
    dev = [r.id for r in runs.values() if r.start["kind"] == "official" and r.campaign == "dev-v1" and r.arm == "ppo" and r.ok
           and R.split(r.start["cmd"])[1].get(R.TRAIN_SEED, [""])[0] in map(str, SEEDS)]
    return trained, anchors, dev, Counter(r.start["seed"] for r in trainings)


def opened(name, results, constructed):
    """A finished run, if it is official and what is read of it is what the ledger has."""
    run = T.finished(name, results)
    T.need(run.filed["kind"] == "official", f"{name} is not official, so no figure of it enters the paper (7.1)")
    for file in ("result.json", "episodes.jsonl", "arm_process.jsonl"):
        T.need(file not in run.filed["files"] or R.sha(run.folder / file) == run.filed["files"][file]["sha"], f"{file} of {name} is not the one that the ledger has")
    R.evidence([run.result, *T.lines(run, "episodes.jsonl")], name, constructed)
    return run


def gap(versions, naive, top, fallback):
    """scale(), with the hindsight bound in the place of the profit of the arm that ends the gap under 5.4's fallback."""
    if not fallback:
        return T.scale(versions, naive, top)
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "episodes.jsonl").write_text("".join(json.dumps(A.as_planner(e)) + "\n" for e in T.lines(top, "episodes.jsonl")))
        return T.scale(versions, naive, SimpleNamespace(folder=Path(folder)))


def curves(trained, naive, top, index, fallback):
    """{training seed: its curve and its reading}, the profits of the last checkpoints by seed and pair, the pairs, and those without NS."""
    first, played, of_world, versions = trained[SEEDS[0]], {}, {}, {}
    for seed, r in trained.items():
        T.need(r.result["train_seed"] == seed and r.result["files"].get(r.filed["config"]) == r.filed["config_sha"],
               f"{r.id}: the ledger has another training seed or configuration than the run used")
        T.need(all(r.result[k] == first.result[k] for k in ("files", "config")), f"{r.id} and {first.id} did not use the same files and one configuration")
        T.on_the_studys_worlds(r, index)
        played[seed] = T.curve_records(r)
        for e in played[seed].values():
            T.need(of_world.setdefault(e["world_id"], e["world_sha256"]) == e["world_sha256"], f"the curves were not played on one version of {e['world_id']}")
            versions[e["world_id"], e["eval_seed"]] = e["world_sha256"]
    ns_of, without = gap(versions, naive, top, fallback)
    seeds, last = {}, {}
    for seed, r in trained.items():
        curve = []
        for c in r.result["checkpoints"]:
            now = {k[1:]: e for k, e in played[seed].items() if k[0] == c["checkpoint"]}
            of = T.shares(list(now.values()))
            curve.append({"checkpoint": c["checkpoint"], "store_days": c["store_days"], "ns": float(np.mean([(now[pair]["profit"] - low) / d for pair, (low, d) in ns_of.items()])),
                          "untrained": of["untrained"], "clipped": of["clipped"]})
        last |= {(seed, *pair): e["profit"] for pair, e in now.items()}
        seeds[seed] = {"run_id": r.id, **flatness([x["ns"] for x in curve]), "curve": curve}
    return seeds, last, versions, without


def same_in_dev(last, dev):
    """Event 3225, point b: the last checkpoint of each seed earns on each pair what it earns in dev-v1."""
    there = {}
    for e in (e for r in dev for e in T.lines(r, "episodes.jsonl")):
        there.setdefault((e["train_seed"], e["world_id"], e["eval_seed"]), []).append(e["profit"])
    for place, profit in last.items():
        T.need(set(there.get(place, [])) == {profit}, "training seed {} on {}/{}: ".format(*place) + (
            "dev-v1 has another profit than the last checkpoint of train-v1" if place in there else "dev-v1 has no completed episode of it"))


def main(argv=None, constructed=False):
    """constructed: a test's own call on constructed files. What it writes is marked, so the harness finds no claim in it."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--index", type=Path, required=True, help="the index of the set of worlds")
    a = p.parse_args(argv)
    env = {k: os.environ.get(f"HARNESS_{k}", "") for k in ("RUN_KIND", "RUN_DIR", "RUN_ID", "CONFIG", "INPUTS")}
    T.need(env["RUN_KIND"] == "analysis", "official records are read only by a run of kind analysis (10.3)")
    out, inputs, harness = Path(env["RUN_DIR"]), sorted(x for x in env["INPUTS"].split(",") if x), ev.harness_names()
    config = R.evidence([json.loads(Path(env["CONFIG"]).read_text())], env["CONFIG"], constructed)[0]
    events = R.evidence(harness["read_events"](), "the ledger", constructed)
    events = events[:1 + next(i for i, e in enumerate(events) if e["type"] == "run_start" and e["data"]["run_id"] == env["RUN_ID"])]  # 7.1: up to its own start
    if config.get("fallback"):
        decided(events, config["fallback"], harness["ROOT"])
    top = "hindsight" if config.get("fallback") else "oracle"

    trained, anchors, dev, starts = chosen(events, config["campaign_decision"], harness["ROOT"], top)
    wanted = {*trained.values(), *anchors.values(), *dev}
    T.need(set(inputs) == wanted, f"the inputs are not the runs that are read; too many or too few: {', '.join(sorted(wanted ^ set(inputs)))}")
    runs = {name: opened(name, out.parent, constructed) for name in inputs}
    text = a.index.read_bytes()
    seeds, last, versions, without = curves({k: runs[x] for k, x in trained.items()}, runs[anchors["naive"]], runs[anchors[top]], json.loads(text), config.get("fallback"))
    same_in_dev(last, [runs[x] for x in dev])

    count = {k: sum(s["reading"] == k for s in seeds.values()) for k in ("rising", "flat", "falling")}
    sentence = A.reworded(CONVERGED if count["flat"] == len(SEEDS) else COUNTED.format(**count), config, ("4.3 (results)",))
    T.need(not A.NOT_AS_TYPED.search(sentence), "the sentence holds a sign that TeX would not print as it stands (13.2)")
    tables = {
        "final_curves": [{"on": ON, "training_seed": k, "run_id": s["run_id"], "starts": starts[k], "drift": shown(s["delta_flat"]), "reading": s["reading"],
                          "last_point": A.num(s["curve"][-1]["ns"])} for k, s in seeds.items()],
        "final_curve_points": [{"on": ON, "training_seed": k} | x | {n: A.num(x[n]) for n in ("ns", "untrained", "clipped")} for k, s in seeds.items() for x in s["curve"]]}
    result = {"metrics": {**count, "pairs": len(versions), "pairs_without_ns": len(without), **{f"starts_of_seed_{k}": starts[k] for k in SEEDS}}, "sentence": sentence,
              "scored_on": ON, "seeds": seeds, "pairs_without_ns": without, "anchors": anchors, "compared_with_dev_v1": len(last),
              "campaign_decision": config["campaign_decision"], "fallback": config.get("fallback"), "index": {"file": str(a.index), "sha256": ev.sha256(text)},
              "last_event": [events[-1]["seq"], events[-1]["hash"]], "inputs": inputs}
    (out / "tables").mkdir()
    for name, rows in tables.items():
        with open(A.marked(out / "tables" / f"{name}.csv", constructed), "w", newline="") as f:
            w = csv.DictWriter(f, list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    for name, what in ("result", result), ("claims", A.sentence_claims([{"place": "4.3", "where": "results", "text": sentence}])):
        A.marked(out / f"{name}.json", constructed).write_text(A.as_json(what))
    print(json.dumps(result["metrics"], indent=1))


if __name__ == "__main__":
    try:
        main()
    except R.Refused as e:
        sys.exit(f"refused: {e}")
