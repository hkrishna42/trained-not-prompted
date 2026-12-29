"""The ten final learning curves of ppo: how many rise, are flat or fall, and the one sentence that protocol 4.3 allows (T3.14a; 5.4, 7.1, 13.2).

  ./h run exec --kind analysis --inputs R-...,R-... --config <file>.json ... -- \\
      env ... uv run --locked --no-editable python -m analysis.learning_curves --index worlds/index.json

The inputs are the ten completed official trainings of train-v1, one run each of naive and of the arm that ends the gap, and the runs of ppo in dev-v1 with the
training seeds 100 to 109. The program finds them in the ledger by itself, and stops if the inputs are others.

Which anchors, which configuration of ppo, which index of worlds, and whether 5.4's fallback holds stand in the first line of the choice of the decision on train-v1
(LINES below). It has to be filed before the first training of one of these seeds, of any kind, under any arm's name and however it ended. Until then a decision that supersedes
its own can correct it, and nothing written later is read for it. The configuration of this run is {"stale": {run: the decision that made it stale}}, usually
empty, and can only stop the program. D-0608 has the whole rule, and what a repair may change here once a curve exists. The windows, the limit and the sentences
may not.

Scores, windows and limits are those of experiments/ppo: finished(), curve_records(), scale(), shares() and flatness(). Every stop comes before the first
file is written. The expected answers of the tests, and what a person has to check beside this, are in docs/review_responses/T3.14a-expected.md.

--check-line, before the first training: is that line right? The run's --config is then the configuration of the trainings, and its inputs are the two anchors. It says
"the line holds" or what is wrong, and writes no file.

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
# 4.3's two sentences, fixed before any curve existed, with what the words mean and, beside "converged", what 5.4 has the paper say there
MEANS = (f" A curve is called flat if the mean score of its last five checkpoints lies less than {DELTA / 2} from the mean score of the five before, rising if it lies {DELTA / 2} or "
         f"more above it and falling if it lies {DELTA / 2} or more below it. This describes the curve and is no test.")
CONVERGED = (f"On {ON}, PPO converged: the learning curves of all ten final training seeds were flat.{MEANS} If the gap between the naive rule and the reference planner were larger by "
             "the same factor on every pair of world and evaluation seed, every difference in score would shrink by that factor, and a flat curve, and with it this statement, would be "
             "easier to reach. So neither a stronger reference planner nor a weaker naive rule is conservative everywhere.")
COUNTED = f"On {ON}, the learning curves of PPO's ten final training seeds were rising for {{rising}}, flat for {{flat}} and falling for {{falling}}.{MEANS}"
UNDER_THE_BOUND = {"a stronger reference planner": "a looser hindsight bound", "reference planner": "hindsight bound"}  # 4.5: the words under 5.4's fallback

RULE = "D-0608"  # the line that carries every choice, and what may change once a run of train-v1 exists
SHA, RUN = "[0-9a-f]{64}", r"R-\d{8}-\d{6}-[0-9a-f]{6}"
LINES = {  # the first line of a decision's choice, by the words that it begins with
    "CURVES 4.3": rf"campaign={CAMPAIGN} \| config=(?P<config>{SHA}) \| index=(?P<index>{SHA}) \| naive=(?P<naive>{RUN}) \| (?P<top>oracle|hindsight)=(?P<run>{RUN})",
    "DIFFERS 7.1": rf"train=(?P<train>{RUN}) \| dev=(?P<dev>{RUN}) \| cause=(?P<cause>[^|]+)"}


def shown(drift):
    """A drift with three digits, or with more if it would else be printed as 0 or on the other side of the limit."""
    return next(text for text in (f"{drift + 0.0:.{digits}f}" for digits in range(3, 30))
                if (abs(float(text)) < DELTA / 2) == (abs(drift) < DELTA / 2) and (float(text) == 0) == (drift == 0))


def carried(events, mark):
    """[(event, fields of its line, the decision that superseded it or None)] for the decisions whose choice begins with this mark. The ledger's hash chain
    holds the first 400 characters of a choice, so no file is read."""
    decisions, out = [e for e in events if e["type"] == "decision"], []
    later = {e["data"].get("supersedes"): e["data"]["id"] for e in decisions}
    for e in decisions:
        if (first := e["data"]["choice"].partition("\n")[0]).startswith(mark):
            fields, gone = re.fullmatch(rf"{re.escape(mark)} \| {LINES[mark]}", first), later.get(e["data"]["id"])
            T.need(fields or gone, f"the first line of {e['data']['id']} is not of the form that {RULE} gives for {mark}")
            out.append((e, fields and fields.groupdict(), gone))
    return out


def final_seeds(run):
    """The seeds from 100 to 109 that this run trained: by the trainer in its command, whatever arm it is filed as, or filed as ppo and no evaluation. The seed is the
    record's. A command that names HARNESS_SEED may set another, so there every number from 100 to 109 counts too."""
    cmd, seeds = " ".join(run.start["cmd"]), {run.start["seed"]}
    if not (re.search(r"experiments(\.ppo\.run|/ppo/run\.py)\b", cmd) or run.arm == "ppo" and "experiments.evaluate" not in run.start["cmd"]):
        return set()
    if "HARNESS_SEED" in cmd:
        seeds |= {int(n) for n in re.findall(r"(?<!\d)10\d(?!\d)", cmd)}
    return seeds & set(SEEDS)


def final_trainings(runs):
    return [r for r in runs.values() if final_seeds(r)]


def in_force(events, runs):
    """The decision on train-v1, its line, {naive or the arm that ends the gap: its run}, and the lines that were replaced. The line is the one in force when the first
    training of a final seed started, of whatever kind: its curve is that of the official one. From then on nothing about these lines may change."""
    before = [e for e in events if all(r.follows(e) for r in final_trainings(runs))]
    now, found = carried(events, "CURVES 4.3"), carried(before, "CURVES 4.3")
    late = {e["data"]["id"]: gone for e, line, gone in now if (e, line, gone) not in found}
    names = [f"{name} superseded by {gone}" if gone else name for name, gone in late.items() if gone or name not in late.values()]
    T.need(not late, f"a line CURVES 4.3 was filed or superseded after the first training of a final seed, and it has to be before: {', '.join(names)}. {RULE} says what may change")
    held = [(e["data"]["id"], line) for e, line, gone in found if not gone]
    T.need(len(held) == 1, f"{len(held)} decisions with the line CURVES 4.3 are in force ({', '.join(name for name, _ in held)}), and the curves are read with exactly one. {RULE} says what "
           "may change")
    (decision, line), = held
    anchors = {"naive": line["naive"], line["top"]: line["run"]}
    for arm, run in anchors.items():
        T.need(run in runs and runs[run].arm == arm, f"{decision}: {run} is no run of {arm}")
    replaced = [{"decision": e["data"]["id"], "replaced_by": gone, "changed": changed(before, found, e["data"]["id"], gone)} for e, _, gone in found if gone]
    for x in replaced:
        print(f"{x['replaced_by']} replaced the line of {x['decision']} before the first training of a final seed: "
              + ("; ".join(f"{k}: {old or 'nothing'} -> {new or 'nothing'}" for k, (old, new) in x["changed"].items()) or "no field"))
    return decision, line, anchors, replaced


def changed(events, found, older, newer):
    """{field: [old, new]} between the lines of two decisions, or both first lines whole if one of them has no line that can be read."""
    lines = {e["data"]["id"]: line and {"config": line["config"], "index": line["index"], "naive": line["naive"], line["top"]: line["run"]} for e, line, _ in found}
    old, new = lines.get(older), lines.get(newer)
    if not (old and new):
        first = {e["data"]["id"]: e["data"]["choice"].partition("\n")[0] for e in events if e["type"] == "decision"}
        old, new = {"line": first[older]}, {"line": first[newer]}
    return {k: [old.get(k), new.get(k)] for k in old | new if old.get(k) != new.get(k)}


def chosen(events, runs):
    """The rest of what is read, by the ledger alone: {training seed: its run}, the runs of dev-v1, and the starts of each seed (7.1). records.report() counts
    those by the arm that a run is filed as, so it can give fewer."""
    trainings, trained = final_trainings(runs), {}
    for seed in SEEDS:
        done = [r for r in trainings if r.start["kind"] == "official" and r.ok and seed in final_seeds(r)]
        T.need(len(done) == 1 and done[0].campaign == CAMPAIGN and done[0].arm == "ppo", f"training seed {seed} has {len(done)} completed official runs"
               f"{''.join(f', {r.id} of {r.campaign}, filed as {r.arm}' for r in done)}, and 4.3 reads exactly one, of {CAMPAIGN}. For a training made again {RULE} says what may change")
        trained[seed] = done[0].id
    dev = [r.id for r in runs.values() if r.start["kind"] == "official" and r.campaign == "dev-v1" and r.arm == "ppo" and r.ok
           and R.split(r.start["cmd"])[1].get(R.TRAIN_SEED, [""])[0] in map(str, SEEDS)]
    return trained, dev, Counter(s for r in trainings for s in final_seeds(r))


def these_inputs(inputs, wanted):
    T.need(set(inputs) == wanted, f"the inputs are not the runs that are read; too many or too few: {', '.join(sorted(wanted ^ set(inputs)))}")


def on_these_worlds(decision, line, index):
    text = index.read_bytes()
    T.need(ev.sha256(text) == line["index"], f"{decision}: its line has another index of the worlds than {index}")
    return json.loads(text)


def check_line(decision, line, anchors, config, index, inputs, folder, constructed):
    """Whether the line would hold for trainings from this configuration. The index gives the path of each world, so no world file is opened."""
    T.need(R.sha(config) == line["config"], f"{decision}: its line has another configuration than {config}")
    worlds, study = on_these_worlds(decision, line, index), json.loads(config.read_text())
    gone = {"train_worlds", "curve_worlds", "curve_seeds"} - study.keys()
    T.need(not gone, f"{config} is no configuration of a training: it lacks {', '.join(sorted(gone))}")
    sha = {(index.parent / w["path"]).resolve(): w["sha256"] for w in worlds["worlds"]}
    files = {w: sha.get((ev.ROOT / w).resolve(), "not in the index") for w in (*study["train_worlds"], *study["curve_worlds"])}
    T.on_the_studys_worlds(SimpleNamespace(id=str(config), result={"config": study, "files": files}), worlds)
    pairs = {(w["sha256"], s) for w in worlds["worlds"] if w["family"] == "dev" for s in T.DEV_SEEDS}
    these_inputs(inputs, set(anchors.values()))
    for arm, name in anchors.items():
        run = opened(name, folder, constructed)
        gone = pairs - {(e["world_sha256"], e["eval_seed"]) for e in T.lines(run, "episodes.jsonl")}
        T.need(not gone, f"{decision}: {name} of {arm} lacks {len(gone)} of the {len(pairs)} dev pairs of the index")
        if arm == "hindsight":
            bounds(run)
    print(f"the line holds: {decision}, with {' and '.join(f'{run} of {arm}' for arm, run in anchors.items())}, the configuration {line['config']} and the index {line['index']}")


def opened(name, results, constructed):
    """A finished run, if it is official and what is read of it is what the ledger has."""
    run = T.finished(name, results)
    T.need(run.filed["kind"] == "official", f"{name} is not official, so no figure of it enters the paper (7.1)")
    for file in ("result.json", "episodes.jsonl", "arm_process.jsonl"):  # an anchor can be without the last
        there, filed = (run.folder / file).is_file(), run.filed["files"].get(file, {}).get("sha")
        T.need(R.sha(run.folder / file) == filed if there else file == "arm_process.jsonl" and not filed, f"{file} of {name} is not the one that the ledger has")
    R.evidence([run.result, *T.lines(run, "episodes.jsonl")], name, constructed)
    return run


def bounds(run):
    """The episodes of hindsight with the bound in the place of the profit. One without a proven bound is not reported as hindsight (4.5)."""
    rows = T.lines(run, "episodes.jsonl")
    gone = [f"{e['world_id']}/{e['eval_seed']}" for e in rows if e.get("hindsight_bound") is None]
    T.need(not gone, f"{run.id} of hindsight has no proven bound on {', '.join(gone)} (4.5)")
    return [A.as_planner(e) for e in rows]


def gap(versions, naive, top, fallback):
    """scale(), with the hindsight bound in the place of the profit of the arm that ends the gap under 5.4's fallback."""
    if not fallback:
        return T.scale(versions, naive, top)
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "episodes.jsonl").write_text("".join(json.dumps(e) + "\n" for e in bounds(top)))
        return T.scale(versions, naive, SimpleNamespace(folder=Path(folder)))


def curves(trained, naive, top, index, fallback):
    """{training seed: its curve and its reading}, the profits and world versions of the last checkpoints by seed and pair, the pairs, and those without NS."""
    first, played, of_world, versions = trained[SEEDS[0]], {}, {}, {}
    for seed, r in trained.items():
        T.need(r.result["train_seed"] == seed and r.result["files"].get(r.filed["config"]) == r.filed["config_sha"],
               f"{r.id}: the ledger has another training seed or configuration than the run used")
        T.need(all(r.result[k] == first.result[k] for k in ("files", "config")), f"{r.id} and {first.id} did not use the same files and one configuration")
        T.need([c["checkpoint"] for c in r.result["checkpoints"]] == list(T.CHECKPOINTS), f"the checkpoints of {r.id} are not 1 to 20 in order")
        T.on_the_studys_worlds(r, index)
        played[seed] = T.curve_records(r)
        for e in played[seed].values():
            T.need(of_world.setdefault(e["world_id"], e["world_sha256"]) == e["world_sha256"], f"the curves were not played on one version of {e['world_id']}")
            versions[e["world_id"], e["eval_seed"]] = e["world_sha256"]
    ns_of, without = gap(versions, naive, top, fallback)
    seeds, last = {}, {}
    for seed, r in trained.items():
        curve, by_pair = [], []
        for c in r.result["checkpoints"]:
            now = {k[1:]: e for k, e in played[seed].items() if k[0] == c["checkpoint"]}
            of = T.shares(list(now.values()))
            by_pair.append([(now[pair]["profit"] - low) / d for pair, (low, d) in ns_of.items()])
            curve.append({"checkpoint": c["checkpoint"], "store_days": c["store_days"], "ns": float(np.mean(by_pair[-1])), "untrained": of["untrained"], "clipped": of["clipped"]})
        last |= {(seed, *pair): (e["profit"], e["world_sha256"]) for pair, e in now.items()}
        drifts = np.mean(by_pair[-5:], axis=0) - np.mean(by_pair[-10:-5], axis=0)
        seeds[seed] = {"run_id": r.id, **flatness([x["ns"] for x in curve]), "sd_over_pairs": float(np.std(drifts, ddof=1)), "curve": curve}
    return seeds, last, versions, without


def beside_dev(last, trained, dev, explained):
    """Event 3225, point b: the last checkpoint of each seed earns on each pair what it earns in dev-v1. The differences of which a decision names the cause
    (7.1; explained: {(training run, run of dev-v1): (decision, cause)}); any other stops the program."""
    there, differ = {}, []
    for r in dev:
        for e in T.lines(r, "episodes.jsonl"):
            there.setdefault((e["train_seed"], e["world_id"], e["eval_seed"]), []).append((r.id, e["profit"], e["world_sha256"]))
    for (seed, world, s), (profit, version) in last.items():
        at = f"training seed {seed} on {world}/{s}: dev-v1 "
        T.need((seed, world, s) in there, f"{at}has no completed episode of it")
        for run, other, its in there[seed, world, s]:
            T.need(its == version, f"{at}played another version of the world")
            if other != profit:
                pair = trained[seed], run
                T.need(pair in explained, f"{at}has another profit than the last checkpoint of train-v1, and no decision names the cause (7.1; {RULE}, case 3)")
                differ.append({"training_seed": seed, "world_id": world, "eval_seed": s, "train_v1": profit, "dev_v1": other, "decision": explained[pair][0], "cause": explained[pair][1]})
    return differ


def compared(differ, seed):
    own = [x for x in differ if x["training_seed"] == seed]
    return f"differs on {len(own)} pair{'s' * (len(own) > 1)} ({', '.join(sorted({x['decision'] for x in own}))})" if own else "the same"


def main(argv=None, constructed=False):
    """constructed: a test's own call on constructed files. What it writes is marked, so the harness finds no claim in it."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--index", type=Path, required=True, help="the index of the set of worlds")
    p.add_argument("--check-line", action="store_true", help="only say whether the line of the decision on train-v1 holds")
    a = p.parse_args(argv)
    env = {k: os.environ.get(f"HARNESS_{k}", "") for k in ("RUN_KIND", "RUN_DIR", "RUN_ID", "CONFIG", "INPUTS")}
    T.need(env["RUN_KIND"] == "analysis", "official records are read only by a run of kind analysis (10.3)")
    out, inputs, harness = Path(env["RUN_DIR"]), sorted(x for x in env["INPUTS"].split(",") if x), ev.harness_names()
    config = None if a.check_line else R.evidence([json.loads(Path(env["CONFIG"]).read_text())], env["CONFIG"], constructed)[0]
    events = R.evidence(harness["read_events"](), "the ledger", constructed)
    events = events[:1 + next(i for i, e in enumerate(events) if e["type"] == "run_start" and e["data"]["run_id"] == env["RUN_ID"])]  # 7.1: up to its own start
    runs = R.started(events)
    if a.check_line:
        return check_line(*in_force(events, runs)[:3], Path(env["CONFIG"]), a.index, inputs, out.parent, constructed)
    T.need(config.keys() - {"constructed"} == {"stale"}, f"the configuration names the stale runs under `stale` and nothing else ({RULE})")

    trained, dev, starts = chosen(events, runs)
    decision, line, anchors, replaced = in_force(events, runs)
    fallback = line["top"] == "hindsight"
    wanted = {*trained.values(), *anchors.values(), *dev}
    if gone := sorted(wanted & config["stale"].keys()):
        sys.exit("; ".join(f"{x} is stale by {config['stale'][x]}" for x in gone) + f", so none of its figures is used (7.1). {RULE} says what may change")
    these_inputs(inputs, wanted)
    runs = {name: opened(name, out.parent, constructed) for name in inputs}
    index = on_these_worlds(decision, line, a.index)
    seeds, last, versions, without = curves({k: runs[x] for k, x in trained.items()}, runs[anchors["naive"]], runs[line["run"]], index, fallback)
    T.need({runs[x].filed["config_sha"] for x in trained.values()} == {line["config"]}, f"{decision}: its line has another configuration than the ten runs")
    explained = {(x["train"], x["dev"]): (e["data"]["id"], x["cause"]) for e, x, gone in carried(events, "DIFFERS 7.1") if not gone}
    differ = beside_dev(last, trained, [runs[x] for x in dev], explained)

    count = {k: sum(s["reading"] == k for s in seeds.values()) for k in ("rising", "flat", "falling")}
    sentence = CONVERGED if count["flat"] == len(SEEDS) else COUNTED.format(**count)
    for old, new in UNDER_THE_BOUND.items() if fallback else ():
        sentence = sentence.replace(old, new)
    tables = {
        "final_curves": [{"on": ON, "training_seed": k, "run_id": s["run_id"], "starts": starts[k], "drift": shown(s["delta_flat"]), "drift_sd_over_pairs": A.num(s["sd_over_pairs"]),
                          "reading": s["reading"], "last_point": A.num(s["curve"][-1]["ns"]), "highest_point": A.num(max(x["ns"] for x in s["curve"])),
                          "pairs_with_ns": len(versions) - len(without), "pairs_without_ns": len(without), "dev_v1": compared(differ, k)} for k, s in seeds.items()],
        "final_curve_points": [{"on": ON, "training_seed": k} | x | {n: A.num(x[n]) for n in ("ns", "untrained", "clipped")} for k, s in seeds.items() for x in s["curve"]]}
    result = {"metrics": {**count, "pairs": len(versions), "pairs_without_ns": len(without), **{f"starts_of_seed_{k}": starts[k] for k in SEEDS}}, "sentence": sentence,
              "scored_on": ON, "seeds": seeds, "pairs_without_ns": without, "anchors": anchors, "compared_with_dev_v1": len(last), "differs_from_dev_v1": differ,
              "campaign_decision": decision, "replaced_lines": replaced, "fallback": fallback, "index": {"file": str(a.index), "sha256": line["index"]},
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
