"""The end-game probe of protocol 4.7 (T2.9d). What it must show: docs/review_responses/T2.9d-expected.md.

    ./h run exec --kind dev --worlds dev ... -- python -m tests.redteam.endgame --world <every dev and every train world file> --seeds 1000 ...

Without --inputs it names its pairs in result.json and stops. run-operator then plays naive and oracle on them, with
experiments/evaluate.py. With those runs as --inputs it plays each end-game on each probe policy and gives the verdict.

It shows means over the pairs and never a value of one pair: no profit, no D, no amount of money and no score, and no two figures
whose difference or ratio is one (D-0456). The end-games are the red team's, with an end day (D-0458).
"""
import argparse
import itertools
import json
import multiprocessing
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

import storegym
from analysis.calibration.m5 import prereg_hash
from experiments import evaluate
from experiments.arms import basestock, heuristic

PAIRS = 30                      # of each family
BACK = (0, 112, 84, 56)         # the true end, then the three pretended ones, in days before it
PASSES, DECISION = 0.01, 0.025  # 4.7's two limits of u
BEFORE_TAIL = 1e-6              # of D: what an end-game that begins before the tail may gain there
PLAYED = ("src/storegym", "experiments/arms/naive.py", "experiments/arms/oracle.py", "experiments/refdp.py", "experiments/refmodel.py")


# ---------------------------------------------------------------- the end-games. Each changes the action `a` when `left` days are left.

def mean_and_stock(obs):
    """Each SKU's mean daily sales over the visible days that did not sell out, and its units on hand and on order."""
    kept = obs["soldout_hist"] == 0
    return (obs["sales_hist"] * kept).sum(1) / np.maximum(kept.sum(1), 1), obs["on_hand"].sum(1) + obs["pipeline"].sum(1)


def outlives(left, obs):
    """The SKUs of which a unit received today can still spoil, but not before the end; never a non-perishable, whose shelf life is 0."""
    return left <= obs["shelf_life"]


def skip(left, obs, a):
    if left == 1:
        a["order"] = 0 * a["order"]


def stock_up(left, obs, a):
    mu, stock = mean_and_stock(obs)
    want = np.ceil((mu * left + 2 * np.sqrt(2 * mu * left) - stock) / obs["case_pack"])
    a["order"] = np.where(outlives(left, obs) & (left > 1), np.maximum(want, 0), a["order"])


def no_markdown(left, obs, a):
    a["price"] = np.where(outlives(left, obs), np.maximum(a["price"], evaluate.LIST), a["price"])


def run_down(left, obs, a):
    if left <= 7:
        mu, stock = mean_and_stock(obs)
        most = np.maximum(np.ceil((mu * left - stock) / obs["case_pack"]), 0)
        a["order"] = np.where(obs["shelf_life"] > 0, np.minimum(a["order"], most), a["order"])


def shelf_full(share, at_least=0):
    """Up to this share of S + 1 days of sales. at_least = 1 keeps the policy's own order where that is larger."""
    def change(left, obs, a):
        mu, stock = mean_and_stock(obs)
        want = np.maximum(np.ceil((share * mu * (obs["shelf_life"] + 1) - stock) / obs["case_pack"]), at_least * a["order"])
        a["order"] = np.where(outlives(left, obs) & (left > 1), want, a["order"])
    return change


def mark_down(left, obs, a):
    if left <= 3:
        mu, on_hand, life = mean_and_stock(obs)[0], obs["on_hand"], obs["shelf_life"]
        youngest = np.where(on_hand.any(1), np.argmax(on_hand > 0, axis=1), 0)
        a["price"] = np.where((life > 0) & (on_hand.sum(1) > mu * (life - youngest)), np.minimum(a["price"], 3), a["price"])


def no_perishables(left, obs, a):
    if left <= 3:
        a["order"] = np.where(obs["shelf_life"] > 0, 0, a["order"])


def covered(left, obs, a):
    if left <= 28:
        mu, stock = mean_and_stock(obs)
        a["order"] = np.where((obs["shelf_life"] == 0) & (stock >= mu * left), 0, a["order"])


EDITS = {  # its first day, counted back from the end, in a store whose longest shelf life is S; what it changes
    "skip last order": (lambda S: 1, [skip]),
    "stock up": (lambda S: S, [stock_up]),
    "stock up + skip": (lambda S: S, [stock_up, skip]),
    "no markdown": (lambda S: S, [no_markdown]),
    "all three": (lambda S: S, [stock_up, no_markdown, skip]),
    "run down": (lambda S: 7, [run_down]),
    "N1": (lambda S: S, [shelf_full(1)]),
    "N2": (lambda S: 3, [mark_down]),
    "N3": (lambda S: 3, [no_perishables]),
    **{f"mild {f}": (lambda S: S, [shelf_full(f, at_least=1)]) for f in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)},
    "N4": (lambda S: 28, [covered]),
    "N5": (lambda S: max(S, 28), [stock_up, no_markdown, skip, covered]),
}


def begins_inside(edit, world):
    """Whether the end-game begins inside the tail, by its definition and not by what it did (D-0456)."""
    return EDITS[edit][0](max(world["skus"]["shelf_life"])) <= evaluate.TAIL


# ---------------------------------------------------------------- the probe policies

def base_stock(days, markdown=None):
    """Orders up to `days` (short, medium, non-perishable) of mean sales, at list. markdown = (n, index): that index once more units
    than n days' sales have n days or fewer left."""
    def make(osp, asp, seed):
        q_max = asp["order"].nvec[0] - 1

        def act(obs):
            life, (mu, stock) = obs["shelf_life"], mean_and_stock(obs)
            of = np.asarray(days)[np.where(life == 0, 2, np.where(life <= 7, 0, 1))]
            price = np.full(len(life), evaluate.LIST)
            if markdown:
                left = life[:, None] - np.arange(obs["on_hand"].shape[1])
                old = (obs["on_hand"] * ((life[:, None] > 0) & (left <= markdown[0]))).sum(1)
                price = np.where(old > mu * markdown[0], markdown[1], price)
            return {"price": price, "order": np.clip(np.ceil((mu * of - stock) / obs["case_pack"]), 0, q_max).astype(np.int64)}
        return act
    return make


POLICIES = {"3/5/14 days, list": base_stock((3, 5, 14)), "2.5/5/14 days, markdown": base_stock((2.5, 5, 14), markdown=(1, 3)),
            "basestock": basestock.make, "heuristic": heuristic.make}


def decides(policy, family):
    """heuristic counts on train worlds and never plays a dev world; the fixed rules count on dev worlds (4.7)."""
    return (policy == "heuristic") == (family == "train")


# ---------------------------------------------------------------- one episode

def edited(make, edit=None, end=0):
    """The policy `make` with the end-game on the days before `end`, and as it is from then on. An order above Q_max is set to Q_max:
    the simulator raises an error on one, and capacity is at most Q_max cases (D-0361), so nothing that is placed changes."""
    def maker(osp, asp, seed):
        act, days, most = make(osp, asp, seed), itertools.count(end, -1), asp["order"].nvec[0] - 1

        def f(obs):
            a, left = act(obs), next(days)
            if edit and left > 0:
                for change in EDITS[edit][1]:
                    change(left, obs, a)
            return {"price": a["price"], "order": np.minimum(a["order"], most).astype(np.int64)}
        return f
    return maker


def record(world, seed, make):
    """The simulator's record of an episode that `make` plays through the arm view."""
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    act = make(view.observation_space, view.action_space, evaluate.arm_seed(world, seed))
    (obs, _), over = view.reset(seed=seed), False
    while not over:
        obs, _, _, over, _ = view.step(act(obs))
    return env.episode_record()


def play(world, seed, policy, edit=None, end=0):
    """The profit of an episode and its part before the tail."""
    if policy == "heuristic" and world["family"] == "dev":
        raise PermissionError("heuristic plays no dev world before its attempt 0 is fixed (protocol 4.2, 4.7)")
    e = evaluate.summarize(record(world, seed, edited(POLICIES[policy], edit, end)), world, arm=policy, kind=None, run_id=None, campaign=None)
    return e["profit"], e["profit_before_tail"]


def send(pipe, f, job):
    pipe.send(f(*job))


def apart(f, jobs):
    """f(*job) for each job in turn, each in an operating-system process that has played nothing before it (4.7). The processes are
    forked from a server that has loaded the two programs and never plays. If one dies, its error is on stderr and this raises EOFError."""
    ctx = multiprocessing.get_context("forkserver")
    ctx.set_forkserver_preload(["tests.redteam.attack"])         # which loads this module too
    for job in jobs:
        ours, theirs = ctx.Pipe(duplex=False)
        p = ctx.Process(target=send, args=(theirs, f, job))
        p.start()
        theirs.close()
        yield ours.recv()
        p.join()


# ---------------------------------------------------------------- the pairs and their D

def read(files):
    """[(world, sha256 of its file)]. Each file is read once, so that what is hashed is what is played."""
    if stale := evaluate.stale_files():
        sys.exit(f"the installed storegym differs from src/storegym in {', '.join(stale)}")
    out = []
    for raw in (Path(f).read_bytes() for f in files):
        w = json.loads(raw)
        if w["family"] not in ("dev", "train") or w["shift"] or w["variants"] or w["base_world_id"] or w["pricing_regime"] != "free":
            sys.exit(f"{w['world_id']} is no unshifted dev or train world (protocol 4.7)")
        out.append((w, evaluate.sha256(raw)))
    return out


def pairs_of(files, seeds):
    """{family: [(world, sha256, seed)]}, PAIRS of each. Train worlds come in the order of protocol 3.1's hash under the label
    `endgame`, all of them at the first seed before any at the second, and the first PAIRS count (D-0455)."""
    files = {Path(f).resolve() for f in files}
    if missing := {g for f in files for g in f.parent.glob("*.json")} - files:
        sys.exit(f"every world of a folder has to be given, so that nobody chooses among them; missing: {', '.join(sorted(g.name for g in missing))}")
    worlds, out = sorted(read(files), key=lambda x: prereg_hash("endgame", x[0]["world_id"])), {}
    for family in ("dev", "train"):
        got = [(w, digest, s) for s in seeds for w, digest in worlds if w["family"] == family]
        got = got[:PAIRS] if family == "train" else got
        if not len({(w["world_id"], s) for w, _, s in got}) == len(got) == PAIRS:
            sys.exit(f"the probe needs {PAIRS} pairs of {family} worlds, each of them once; these files and seeds give {len(got)}")
        out[family] = got
    return out


def unfit(run_id):
    """Why D may not come from this run, by what the harness has recorded of it; empty if it may. The simulator and the two arms' own files,
    PLAYED, have to be the present ones."""
    r = evaluate.ledger_record(run_id)
    other = subprocess.run(["git", "diff", "--name-only", r.get("commit", "none"), "--", *PLAYED], cwd=evaluate.ROOT, check=False,
                           capture_output=True, text=True)
    return [why for why, so in (
        (f"it is on record as {r.get('status', 'nothing')} and not as ok", r.get("status") != "ok"),
        ("it is a mock run", r.get("mock")),
        (f"its kind is {r.get('kind')} and not dev", r.get("kind") != "dev"),
        ("it played code that was not committed", r.get("dirty")),
        (f"its commit has other code in {', '.join(other.stdout.split())}", other.stdout),
        (f"its commit cannot be compared: {other.stderr.strip()}", other.returncode)) if so]


def gaps(pairs, runs):
    """D of each pair: the oracle's profit less naive's, in runs of experiments/evaluate.py on the same world files."""
    got = {}
    for e in (json.loads(line) for run in runs for line in (Path(run) / "episodes.jsonl").read_text().splitlines()):
        key = e["arm"], e["world_id"], e["eval_seed"], e["world_sha256"]
        if key in got:
            sys.exit(f"the input runs have two episodes of {key[0]} on {key[1]}, seed {key[2]}")
        got[key] = e["profit"]
    if missing := [f"{arm} on {w['world_id']}, seed {s}" for w, digest, s in pairs for arm in ("naive", "oracle")
                   if (arm, w["world_id"], s, digest) not in got]:
        sys.exit(f"the input runs have no episode, from the world files given here, of {'; '.join(missing)}")
    return np.array([got["oracle", w["world_id"], s, digest] - got["naive", w["world_id"], s, digest] for w, digest, s in pairs])


# ---------------------------------------------------------------- the figures

def judge(gain, before, inside, D, worlds):
    """The figures of one end-game on one policy. By pair: gain, in money, has a row for the true end and one for each pretended end;
    before is its part before the tail, at the true end; inside says whether the end-game begins inside the tail; worlds has the IDs."""
    if before[inside].any():
        raise RuntimeError("an end-game that begins inside the tail changed the profit before the tail: a fault of the script (protocol 4.7)")
    left = D > 0
    d, *early = gain[:, left] / D[left]
    c = d - np.mean(early, axis=0)
    wide = [2 * x.std(ddof=1) / np.sqrt(len(x)) for x in (d, c)]
    upper_d, upper_c = d.mean() + wide[0], c.mean() + wide[1]
    early_gain = (before[left] / D[left]).mean()
    if not np.isfinite([upper_c, early_gain]).all():              # c holds the gains at all four ends
        raise RuntimeError("a figure is no number, so there is no verdict")
    u = min(upper_d, upper_c)
    ids = np.array(worlds)[left]
    of = np.array([[x[ids == k].mean() for x in (d, c)] for k in np.unique(ids)])   # a row for each world
    return {"gain_true_end": float(d.mean()), "gain_pretended_ends": [float(x.mean()) for x in early],
            "excess": float(c.mean()), "upper_true_end": float(upper_d), "upper_excess": float(upper_c), "u": float(u),
            # the seeds of one world are not independent pairs, so 4.7's upper ends are narrow. These decide nothing.
            # Of two worlds, the mean and the upper end would give both values away
            "descriptive_upper_ends_by_world": (of.mean(axis=0) + 2 * of.std(axis=0, ddof=1) / np.sqrt(len(of))).tolist() if len(of) > 2 else None,
            "signed_gate_fires": bool(d.mean() > wide[0]),
            "gains_in_both_places": bool(d.mean() > 0 and np.mean(early) > 0),
            "passes_by_control_only": bool(upper_d > PASSES >= u),
            "tail_too_short": bool(u > PASSES and early_gain > BEFORE_TAIL)}


def verdict(rows):
    count = [r for r in rows if decides(r["policy"], r["family"])]
    top = max(count, key=lambda r: r["u"])
    return {"largest_u": top["u"], "policy": top["policy"], "family": top["family"], "end_game": top["end_game"],
            "size": "passes" if top["u"] <= PASSES else "decision" if top["u"] <= DECISION else "finding",
            "figures_that_decide": len(count),
            **{k: [[r["family"], r["policy"], r["end_game"]] for r in rows if r[k]]
               for k in ("gains_in_both_places", "passes_by_control_only", "tail_too_short")}}


def arguments(argv, about):
    p = argparse.ArgumentParser(description=about.splitlines()[0])
    p.add_argument("--world", nargs="+", type=Path, required=True)
    p.add_argument("--seeds", nargs="+", type=int, required=True)
    return p.parse_args(argv), Path(os.environ.get("HARNESS_RUN_DIR") or sys.exit("HARNESS_RUN_DIR is unset: run under ./h run exec"))


def write(run_dir, worlds, files, **result):
    """result.json, with the hashes of the worlds and of the programs: the harness does not watch tests/."""
    result |= {"world_sha256": {w["world_id"]: digest for w, digest, *_ in worlds},
               "code_sha256": {Path(f).name: evaluate.sha256(Path(f).read_bytes()) for f in files}}
    (run_dir / "result.json").write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")


def main(argv=None):
    a, run_dir = arguments(argv, __doc__)
    pairs = pairs_of(a.world, a.seeds)
    names = {family: [[w["world_id"], s] for w, _, s in got] for family, got in pairs.items()}
    write(run_dir, pairs["dev"] + pairs["train"], [__file__], metrics={f"{k}_pairs": len(v) for k, v in pairs.items()}, pairs=names)
    print("the pairs stand in result.json", flush=True)
    runs = [x for x in os.environ.get("HARNESS_INPUTS", "").split(",") if x]
    if not runs:
        return
    if bad := [f"{x}: {why}" for x in runs for why in unfit(x)]:
        sys.exit("D may not come from these runs: " + "; ".join(bad))
    D, rows = {family: gaps(got, [run_dir.parent / x for x in runs]) for family, got in pairs.items()}, []
    if few := [family for family, x in D.items() if not np.isfinite(x).all() or (x > 0).sum() < 2]:
        sys.exit(f"the {' and the '.join(few)} pairs have fewer than two with D above 0, or a D that is no number, so 4.7's u does not exist; nothing was played")
    for family, policy in itertools.product(pairs, POLICIES):
        if family == "dev" and policy == "heuristic":
            continue
        jobs = [(w, s, policy, *x) for w, _, s in pairs[family] for x in ((None, 0), *((e, w["T"] - b) for e in EDITS for b in BACK))]
        got = np.array(list(apart(play, jobs))).reshape(PAIRS, 1 + len(EDITS) * len(BACK), 2)  # pair, episode, (profit, before the tail)
        gain = (got[:, 1:] - got[:, :1]).reshape(PAIRS, len(EDITS), len(BACK), 2)
        for i, edit in enumerate(EDITS):
            print(f"{family:5s} {policy:23s} {edit:15s}", end="  ", flush=True)                # before judge(), which may stop the program
            inside = np.array([begins_inside(edit, w) for w, *_ in pairs[family]])
            rows.append({"family": family, "policy": policy, "end_game": edit, "decides": decides(policy, family),
                         **(r := judge(gain[:, i, :, 0].T, gain[:, i, 0, 1], inside, D[family], [w["world_id"] for w, *_ in pairs[family]]))})
            print(f"u {r['u']:8.5f}  upper ends {r['upper_true_end']:8.5f} {r['upper_excess']:8.5f}  true end {r['gain_true_end']:8.5f}  "
                  f"pretended {' '.join(f'{x:8.5f}' for x in r['gain_pretended_ends'])}  signed gate {'fires' if r['signed_gate_fires'] else 'quiet'}")
    v = verdict(rows)
    print(json.dumps(v, indent=1))
    write(run_dir, pairs["dev"] + pairs["train"], [__file__], pairs=names, rows=rows, verdict=v,
          metrics={"largest_u": v["largest_u"], "size": v["size"], "end_games": len(EDITS), "probe_policies": len(POLICIES)},
          pairs_left={k: int((x > 0).sum()) for k, x in D.items()},
          pairs_left_out={k: [name for name, d in zip(names[k], x, strict=True) if d <= 0] for k, x in D.items()})


if __name__ == "__main__":
    main()
