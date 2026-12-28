"""The first pilot's programs beside the runner (T3.3e): what T3.3a reads off runs on development worlds, after protocol 10.1, 4.2, 4.10, 5.4, 5.6, 8.9 and 13.5.

`python -m analysis.pilot <mode>`, in a registered run of the kind that KINDS has for the mode. The commands stand in section 10 of
docs/review_responses/T3.3e-expected.md, with the expected answers before it; "P n" is a row of its section 11.

A run writes two files. result.json is open. blobs/closed.json, which git leaves out, has these tables in full, and what 10.1 keeps from the authors who tune: the
figures by SKU and the number of plans without a markdown. No figure is a claim (7.1, 13.2). Nothing is printed, and no message names an item or an amount,
because a run's output is committed.

The keep rule is analysis/keep.py's. Scores, shares, intervals and which run is which attempt are analysis/describe.py's. 5.4's lists, the bound of one SKU and the
rule for groups of items are analysis/products.py's. An episode is played by experiments/evaluate.py's own functions."""
import argparse
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

import storegym
from analysis import confirm as A
from analysis import describe, keep, products
from analysis import records as R
from analysis.products import CLOSED, DEV, OPEN, UNSEEN
from experiments import evaluate
from experiments.tests.plain_hstar import Plain

KINDS = {"first": "analysis", "versions": "analysis", "count": "dev", "move": "dev", "shifts": "analysis"}  # the kind of run that each mode is
REFERENCES, HEURISTIC, ATTEMPT_0 = ("naive", "oracle", "hindsight"), describe.KEPT, describe.ATTEMPT_0
SEED = 1000        # the evaluator's first seed (4.2), and the one of 8.9's check
AFTER_0 = 5        # the attempts of the pilot after attempt 0 (10.1)
FIVE = 5           # a number of days is open from so many items on (D-0329 as read in D-0409)
BLOCK = 30         # days (4.10)
LEAD_TIME = 4      # days: the outermost level of the lead time before 8.2's extension (8.9)
SETTINGS = ("PYTHONHASHSEED", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")  # what the runner sets for an arm's process, on which a figure can depend

SAYS = {
    "best": "the best of up to six versions on the pairs it was chosen on (10.1)",
    "ceiling": "it includes the value of perfect information, so it is no estimate of what the planner falls short by (10.1)",
    "crashes": "three attempts in a row crashed for the same reason, by what their files show; a person reads whether it was one error (4.2)",
    "still": "did not change the oracle's behaviour on dev worlds",  # 8.9
    "few items": "held back: the class has fewer than ten items, or the figure of such a class would follow from it",
    "few days": "held back: the days may be those of one to four items", "follows": "held back: the days of one to four items would follow from it by subtraction"}


# --------------------------------------------------------------------------------------------------- the inputs
def on_file(run, runs):
    """The run with its folder. Every file there that the ledger has is the one on record."""
    run.folder = Path(runs) / run.id
    if what := R.files_differ(run, []):
        raise R.Refused(f"{run.id}: {what}")
    return run


def opened(ledger, runs, inputs, run_id, config, constructed):
    """The ledger as this run found it when it started, with its inputs: the log that describe.py and products.py ask."""
    R.dev_records(ledger, runs, inputs, constructed, config.get("stale"))  # for its refusals; the records are read below, run by run
    events = R.lines(ledger, constructed)
    own = [i for i, e in enumerate(events) if e["type"] == "run_start" and e["data"]["run_id"] == run_id]
    if not own:
        raise R.Refused(f"the ledger holds no start of {run_id}, this run itself")
    events = events[:own[0] + 1]
    every = R.started(events)
    if late := [name for name in inputs if name not in every or not every[name].ok]:
        raise R.Refused(f"{late[0]} had not ended ok when this run started")
    # `models` has an arm that nobody freezes, so that products.lists holds back the number of plans without a markdown for good
    return R.Log(events, {name: on_file(every[name], runs) for name in inputs}, {"stale": {}} | config | {"models": {"no arm": None}}, {}, {}, {}, {}, (),
                 folder=Path(runs))


def named(log, arms, versions=None):
    """{input: the name under which its episodes are read}, its arm or the heuristic's version. versions: {name: its runs}. Each of these has to be an input,
    and an input that is none of them would be read by no table."""
    own = {run.id: run.arm for run in log.runs.values()}
    names = {name: arm for name, arm in own.items() if arm in arms} | {run.id: name for name, runs in (versions or {}).items() for run in runs}
    if gone := [arm for arm in arms if arm not in own.values()]:
        raise R.Refused(f"no input is a run of {gone[0]}")
    if gone := [f"{run} is {name}" for run, name in names.items() if run not in own]:
        raise R.Refused(f"{gone[0]}, and is no input")
    if odd := [f"{run} of {arm}" for run, arm in own.items() if run not in names]:
        raise R.Refused(f"{odd[0]} is an input, and no table of this program reads it")
    return names


def as_many_worlds(n, where):
    if n != describe.DEV_WORLDS:
        raise R.Refused(f"{where} {n} dev world{'' if n == 1 else 's'}, and the evaluator has {describe.DEV_WORLDS} (4.2)")


def gathered(log, names, constructed, shifted=False):
    """The inputs' episodes, each held against its world file and its line of by_sku.jsonl: (the checked records, {key: the profits by SKU, the line, the world and
    hindsight's bounds, as products.py takes them}, {name: its records}). A key has the name in the arm's place. shifted: whether shifted worlds are read too."""
    c, items, rows, files, played, size = R.Checked(log=log), {}, defaultdict(list), {}, {}, None
    for run in log.runs.values():
        paths, by_sku = {Path(w).stem: R.ROOT / w for w in R.split(run.start["cmd"])[1].get("--world", [])}, run.folder / "by_sku.jsonl"
        lines = {R.place(x): x for x in R.lines(by_sku, constructed)} if by_sku.is_file() else {}
        for r in R.lines(run.folder / "episodes.jsonl", constructed):
            what, file, line = R.show((run.arm, *R.place(r))), paths.get(r["world_id"]), lines.get(R.place(r))

            def need(ok, words, what=what, run=run):
                if not ok:
                    raise R.Refused(f"{what} of {run.id}: {words}")
            need(r["world_family"] == "dev" and (describe.as_drawn(r) or shifted and r["shift_family"]), "it is on no development world that this program reads")
            need(file and file.is_file(), "there is no world file at the path that its run played")
            if file not in files:
                files[file] = R.sha(file), R.evidence([json.loads(file.read_text())], file, constructed)[0]
            digest, world = files[file]
            need(digest == r["world_sha256"], "its world file has another sha256 than its record")
            before = played.setdefault(r["world_id"], (digest, what))
            need(before[0] == digest, f"it played another world file than {before[1]}")
            need(line, "it has no line in by_sku.jsonl")
            profit, report = np.array(line["profit_by_sku"], float), line["reference_report"]
            size = size or len(profit)
            need({len(profit), len(world["skus"]["shelf_life"]), len(report["skus"]) if report else size} == {size}, "its files have another number of SKUs")
            bound = np.array([x["bound"] for x in report["skus"]], float) if run.arm == "hindsight" else None
            need(products.close(profit.sum(), r["profit"]), "its profits by SKU do not add up to its profit")
            need(bound is None or products.close(bound.sum(), r["hindsight_bound"]), "the bounds of its SKUs do not add up to its bound")
            key = names[run.id], *R.place(r)
            rows[key[0]].append(r)
            c.records[key], items[key] = r, {"profit": profit, "line": line, "world": world, "bound": bound}
    return c, items, rows


def on_the_pairs(rows):
    """The evaluator's pairs (10.1), and each name's records in their order: exactly these, each once."""
    worlds = sorted({r["world_id"] for own in rows.values() for r in own})
    as_many_worlds(len(worlds), "the inputs have")
    pairs = [(w, s) for w in worlds for s in range(SEED, SEED + describe.DEV_SEEDS)]
    return pairs, {name: keep.placed(name, own, pairs) for name, own in rows.items()}


def with_the_references(page, f, log, names, constructed):
    """What `first` and `versions` read. No episode, and no SKU of one, may have earned more than its hindsight bound (D-0345)."""
    c, items, rows = gathered(log, names, constructed)
    pairs, rows = on_the_pairs(rows)
    describe.hold(c, DEV, f)
    A.stop_above(sorted(f.above), {})
    over, row = products.above_a_bound(c, items)
    page.put("products_held_to_the_bound", {"on": DEV} | row, OPEN)
    try:
        A.stop_above(sorted(over), {})
    except R.Refused as e:
        raise R.Refused(products.MINE["by item"] + str(e)) from None
    return c, items, pairs, rows


def the_loop(log):
    """The heuristic's versions so far, {name: its runs}: attempt 0, and the pilot's attempts in the order in which they started."""
    found = describe.attempts_of(R.Checked(log=log), HEURISTIC)
    if found is None:
        raise R.Refused(describe.NO_ATTEMPT_0)
    later = sorted(found["attempts"].values(), key=lambda run: run.order)[:AFTER_0]
    return {ATTEMPT_0: [*found["attempt_0"].values()]} | {f"{HEURISTIC}, attempt {n}": [run] for n, run in enumerate(later, 1)}


# --------------------------------------------------------------------------------------------- what may be open
def behind(mask):
    """The items on a mask, whose last axis is the items."""
    return set(np.flatnonzero(mask.any(tuple(range(mask.ndim - 1)))).tolist())


def group(mask):
    """OPEN or CLOSED for a figure over some SKU-pairs of which the total can be known, by products.shown."""
    return OPEN if products.shown({"these": behind(mask), "the rest": behind(~mask)})["these"] else CLOSED


def closed_days(items, enough):
    """Why a number or a share of days may not stand in the open file, or "" (D-0329 as read in D-0409). items: how many items have such days, or at least have
    them. enough: whether the group is one of ten items or more."""
    return "" if not items else SAYS["few items"] if not enough else SAYS["few days"] if items < FIVE else ""


def classes_of(items):
    """Each item's shelf-life class in each world, worlds by items."""
    return np.array([evaluate.shelf_class(world["skus"]["shelf_life"]) for world in {k[1]: of["world"] for k, of in items.items()}.values()])


# ------------------------------------------------------------------------------------------ 10.1: the first runs
def first(page, f, log, constructed):
    """D and D_h / D by pair, the ceiling, the SKUs on which naive is ahead, D by SKU and what D is made of."""
    c, items, pairs, _ = with_the_references(page, f, log, named(log, REFERENCES), constructed)
    top = describe.read(c, "oracle", pairs, f.used)[:, 0]
    for p, d, d_h, j in zip(pairs, describe.gaps(c, pairs, f.used), describe.gaps(c, pairs, f.used, "hindsight"), top, strict=True):
        page.put("gap_by_pair", {"on": DEV, "pair": "/".join(map(str, p)), "D": A.num(d, 1), "D_h_over_D": float(d_h / d) if d > 0 else None,
                                 "D_over_J_oracle": float(d / j) if d > 0 and j else None}, OPEN)
    describe.both_lists_of_gaps(c, pairs, f, DEV)
    products.lists(page, c, items, DEV, pairs, len(pairs))

    naive, oracle, bound = (np.array([items[arm, *p, None][what] for p in pairs]) for arm, what in (("naive", "profit"), ("oracle", "profit"), ("hindsight", "bound")))
    plans = products.plans_of("oracle", {p: items["oracle", *p, None]["line"] for p in pairs})
    gap, kind = oracle - naive, np.vectorize(products.kind_of, otypes=[object])(plans)
    total, life = gap.sum(), classes_of(items)

    def over_D(money):
        return float(money.sum() / total) if total > 0 else None
    if total > 0:  # over all pairs (P2)
        inexact = [k for k in products.KINDS if k != "exact"]
        five, four = (products.shown({k: behind(kind == k) for k in some}) for some in (products.KINDS, inexact))
        for name, at, may in ("all that are not exact", kind != "exact", group(kind != "exact")), *((k, kind == k, OPEN if five[k] and four[k] else CLOSED) for k in inexact):
            page.put("ceiling", {"on": DEV, "kind": name, "items": len(behind(at)), "sku_pairs": int(at.sum()), "over_D": over_D((bound - oracle)[at])}, may, note=SAYS["ceiling"])
    ahead = np.array([[A.above(n, o) for n, o in zip(*both, strict=True)] for both in zip(naive, oracle, strict=True)])  # P4
    page.put("naive_ahead", {"on": DEV, "items": len(behind(ahead)), "sku_pairs": int(ahead.sum()), "over_D": over_D((naive - oracle)[ahead])}, group(ahead))

    for i, d in enumerate(gap.sum(0)):
        page.put("gap_by_sku", {"on": DEV, "item": i, "class": " or ".join(dict.fromkeys(life[:, i].tolist())), "D": float(d), "share_of_gap": over_D(d)}, UNSEEN)
    for (at, i), plan in np.ndenumerate(plans):
        where = {"on": DEV, "pair": "/".join(map(str, pairs[at])), "item": i}
        page.put("sku_pairs", where | {"J_naive": float(naive[at, i]), "J_oracle": float(oracle[at, i]), "bound": float(bound[at, i]), "plan": str(plan)}, UNSEEN)
        if ahead[at, i]:
            page.put("naive_ahead_by_sku", where | {"amount": float(naive[at, i] - oracle[at, i]), "plan": str(plan)}, UNSEEN)


# ----------------------------------------------------------------------------- 4.2 and 10.1: the heuristic's loop so far
def versions(page, f, log, constructed):
    """The keep rule's verdict on each attempt, and what the pilot gives for each version."""
    tried = the_loop(log)
    names = named(log, (*REFERENCES, "oracle-list"), {name: runs for name, runs in tried.items() if name == ATTEMPT_0 or runs[0].ok})
    c, items, pairs, rows = with_the_references(page, f, log, names, constructed)
    kept, crashes = None, []
    for name, runs in tried.items():
        row = {"on": DEV, "arm": name, "run": ", ".join(run.id for run in runs)}
        if name in rows:
            v = keep.judge(rows[name], rows.get(kept), **{arm: rows[arm] for arm in REFERENCES}, pairs=pairs, c=keep.PAIRED)
            kept = name if v["kept"] else kept
            crashes.append(None)
            row |= {"ended": "scored", "m": v["m"], "c": v["c"], "mean_e": v["mean_e"], "kept": "yes" if v["kept"] else "no", "refused_by": ", ".join(v["refused_by"]),
                    "audit": ", ".join(v["stops"])}
        else:
            run = on_file(runs[0], log.folder)
            run.result = json.loads(told.read_text()) if (told := run.folder / "result.json").is_file() else None
            crashes.append(R.shows(run))  # P5
            row |= {"ended": crashes[-1], **dict.fromkeys(("m", "c", "mean_e", "kept", "refused_by", "audit"), "")}
        page.put("attempts", row, OPEN, digits=6)
    n = len(tried) - 1
    page.put("loop", {"on": DEV, "attempts": n, "left_of_30": describe.BUDGET[HEURISTIC] - n, "kept_version": kept,
                      "stop": SAYS["crashes"] if keep.crashed_out(crashes) else ""}, OPEN)

    played = [name for name in tried if name in rows]
    f.put("scores", [r | {"note": SAYS["best"] if r["arm"] == kept else ""} for r in describe.per_arm(c, (*REFERENCES, "oracle-list", *played), pairs, f.used, dev=True)], on=DEV)
    describe.both_lists_of_gaps(c, pairs, f, DEV)
    some, warned = describe.with_a_gap(c, pairs, f.used), describe.warning(pairs, True)
    s = describe.summary(describe.pricing_share(c, some, f.used), some)
    page.put("pricing_share", {"on": DEV, **{k: s[k] for k in ("mean", "mean_95", "iqm", "iqm_95", "pairs")}, "warning": warned}, OPEN)
    products.lists(page, c, items, DEV, pairs, len(pairs))
    products.beside_the_triggers(page, c, items | {(HEURISTIC, *k[1:]): of for k, of in items.items() if k[0] == kept}, pairs)

    life = classes_of(items)
    own = {k: behind(life == k) for k in evaluate.CLASSES}
    may = products.shown(own)

    def put(figure, arm, k, value, days=None):
        """value: a ratio of sums and its interval. days: of a share of days, a function that gives an episode's number of them. By the records alone, so many days of
        an episode are those of at least one item for each of its lengths that they fill."""
        least = 0 if days is None else int(describe.read(c, arm, pairs, f.used, lambda r: math.ceil(days(r) / r["days_run"])).max())
        why = closed_days(least, k in may and may[k])
        page.put("store", {"on": DEV, "figure": figure, "arm": arm, "group": k, "items": len(own.get(k, life[0])), "value": value[0], "value_95": value[1], "warning": warned},
                 OPEN if days or may.get(k, True) else CLOSED, hide=("value", "value_95") if why else (), note=why)
    for arm in (*played, "naive", "oracle"):
        of = describe.realism(c, arm, pairs, f.used)
        for k in describe.PERISHABLE:
            put("unstocked", arm, k, of[f"unstocked_{k}"], lambda r, k=k: r["unstocked_sku_days_by_class"][k])
        if arm not in played[1:]:  # 13.5 reads attempt 0, beside the two reference policies
            put("realised gross margin", arm, products.WHOLE, of["RGM"])
            for k in describe.PERISHABLE:
                put("written off", arm, k, of[f"written_off_{k}"])
        for k in evaluate.CLASSES if arm in played else ():  # 4.10
            clipped, of_all = (describe.read(c, arm, pairs, f.used, lambda r, k=k, x=x: r["order_clips_by_class"][k][x])[:, 0] for x in ("clipped", "sku_days"))
            put("clipped at capacity", arm, k, describe.ratio(clipped, of_all, pairs), lambda r, k=k: r["order_clips_by_class"][k]["clipped"])


# -------------------------------------------------------------------- 13.5 and 4.10: attempt 0's episodes played again
def again(mod, world, seed):
    """One episode of the heuristic as evaluate.play() has it, but in this process, since its estimate can be read nowhere else. The plain second version plays
    beside it. {rec: the episode's record; differ, earns, rate: days by SKUs, where the two do not ask for the same, what one case earns at that morning's estimate
    and the arm's estimate of daily sales at list price; slow: which perishables sold less than one a day over the history that the first morning shows (P9)}."""
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    act, second, q_max = mod.make(view.observation_space, view.action_space, evaluate.arm_seed(world, seed)), Plain(mod.THETA), int(view.action_space["order"].nvec[0]) - 1
    estimate, out, slow, over = act.__closure__[act.__code__.co_freevars.index("rate")], defaultdict(list), None, False
    obs, _ = view.reset(seed=seed)
    while not over:
        o = {k: np.array(v, dtype=np.float64) for k, v in obs.items()}  # as the arm's own process reads it
        a, (price, cases) = act(o), second(o)
        slow = (o["shelf_life"] > 0) & (o["sales_hist"].mean(1) < 1) if slow is None else slow
        out["differ"].append((np.array(price) != a["price"]) | (np.minimum(cases, q_max) != a["order"]))
        out["earns"].append([second.case(o, i, second.sku[i]["rate"])[1] for i in range(len(price))])  # None, so NaN, for one that never spoils
        out["rate"].append(estimate.cell_contents.copy())
        obs, _, _, over, _ = view.step(a)
    return {"rec": env.episode_record(), "slow": slow} | {k: np.array(v, bool if k == "differ" else float) for k, v in out.items()}


def tally(bare, earns, classes):
    """e_c's parts for each perishable class. bare: which SKU-days are unstocked, episodes by days by items. earns: what one case was expected to earn then, NaN where
    there is no such rule. classes: the items' classes, in each episode or in all."""
    out, classes = {}, np.broadcast_to(classes, (len(bare), bare.shape[2]))[:, None]
    for k in describe.PERISHABLE:
        empty, pays = bare & (classes == k), np.nan_to_num(earns) > 0
        out[k] = {"items": len(behind(classes == k)), "unstocked_sku_days": int(empty.sum()), "unstocked_items": len(behind(empty)),
                  "a_case_expected": int((empty & pays).sum()), "expected_items": len(behind(empty & pays)), "other_items": len(behind(empty & ~pays))}
    return out


def put_count(page, tallied):
    """The count as the open file may have it, and {class: e_c} where it is open: the harness copies a run's metrics into the ledger, which is public."""
    out = {}
    for k, x in tallied.items():
        enough = x["items"] >= products.TEN
        why = {"unstocked_sku_days": closed_days(x["unstocked_items"], enough), "a_case_expected": closed_days(x["expected_items"], enough)}
        if x["a_case_expected"] and not why["a_case_expected"] and closed_days(x["other_items"], enough):
            why["a_case_expected"] = SAYS["follows"]
        page.put("unstocked", {"on": DEV, "group": k} | x, OPEN, hide=tuple(name for name, w in why.items() if w), note="; ".join(f"{name} {w}" for name, w in why.items() if w))
        if not why["a_case_expected"]:
            out[k] = x["a_case_expected"]
    return out


def put_estimates(page, estimates, slow, classes, pairs):
    """4.10's estimate by 30-day block over that of the first block: the mean over the slow perishables' SKU-episodes of each one's ratio (P7, P8). estimates: of each
    pair, days by items. slow: of each pair, which items count."""
    classes, slow = np.broadcast_to(classes, np.shape(slow)), np.array(slow)
    blocks = np.array([[e[at:at + BLOCK].mean(0) for at in range(0, len(e), BLOCK)] for e in estimates])
    over_first, days = blocks / blocks[:, :1], len(estimates[0])
    groups = {k: slow & (classes == k) for k in describe.PERISHABLE}
    may = products.shown({k: behind(at) for k, at in groups.items()})
    groups["short and medium"] = slow
    may["short and medium"] = not slow.any() or len(behind(slow)) >= products.TEN
    for k, at in groups.items():
        for j in range(blocks.shape[1]):
            value, ends = describe.ratio(np.where(at, over_first[:, j], 0).sum(1), at.sum(1), pairs)
            page.put("estimate_by_block", {"on": DEV, "group": k, "level": f"days {j * BLOCK} to {min((j + 1) * BLOCK, days) - 1}", "items": len(behind(at)), "ratio": value,
                                           "ratio_95": ends, "warning": describe.warning(pairs, True)}, OPEN if may[k] else CLOSED)


def count(page, f, log, constructed):
    """e_c and the estimate by block, from attempt 0's episodes played again. Nothing of it is reported if a row, or what the two versions ask for, differs."""
    runner = evaluate.arm_start(HEURISTIC, "")[1]
    if odd := [f"{x}={runner[x]}" for x in SETTINGS if os.environ.get(x) != runner[x]]:
        raise R.Refused(f"the runner starts an arm with {', '.join(odd)}, and this process was not (env_spec 14.5)")
    _, items, rows = gathered(log, named(log, (), {ATTEMPT_0: the_loop(log)[ATTEMPT_0]}), constructed)
    pairs, rows = on_the_pairs(rows)
    for run in log.runs.values():
        for file, digest in {x for process in R.lines(run.folder / "arm_process.jsonl", constructed) for x in process["files"].items()}:
            here = evaluate.ROOT / file
            if file.startswith("experiments/") and not (here.is_file() and R.sha(here) == digest):
                raise R.Refused(f"{file} is not the file that {run.id} played, so the arm here is not attempt 0")

    mod, found, own, same = evaluate.load_arm(HEURISTIC), [], [], True
    for p, r in zip(pairs, rows[ATTEMPT_0], strict=True):
        world = items[ATTEMPT_0, *p, None]["world"]
        x = again(mod, world, p[1])
        own.append(evaluate.plain(evaluate.summarize(x["rec"], world, arm=HEURISTIC, kind="dev", run_id=os.environ["HARNESS_RUN_ID"], campaign=r["campaign"],
                                                     world_sha256=r["world_sha256"])))
        found.append(x | {"bare": evaluate.unstocked(x["rec"], storegym.load_world(world).true)})
        fields = [k for k in dict.fromkeys((*r, *own[-1])) if k != "run_id" and (k in r, r.get(k)) != (k in own[-1], own[-1].get(k))]
        if fields or x["differ"].any():
            same, pair, who = False, "/".join(map(str, p)), behind(x["differ"])
            why = closed_days(len(who), True)  # of the whole store
            page.put("differences", {"on": DEV, "pair": pair, "fields": ", ".join(fields), "items": len(who), "sku_days": int(x["differ"].sum())}, OPEN,
                     hide=("sku_days",) if why else (), note=why)
            for day, i in np.argwhere(x["differ"]).tolist():
                page.put("different_sku_days", {"on": DEV, "pair": pair, "day": day, "item": i}, UNSEEN)
    metrics = {"episodes": len(own), "store_days": sum(r["days_run"] for r in own)}
    if same:
        lives = np.array([evaluate.shelf_class(items[ATTEMPT_0, *p, None]["world"]["skus"]["shelf_life"]) for p in pairs])
        metrics["e_c"] = put_count(page, tally(*(np.array([x[k] for x in found]) for k in ("bare", "earns")), lives))
        put_estimates(page, [x["rate"] for x in found], [x["slow"] for x in found], lives, pairs)
    return {"metrics": metrics}, {"episodes.jsonl": "".join(json.dumps(r, allow_nan=False) + "\n" for r in own)}


# ------------------------------------------------------------------------------- 8.9: whether a shift moves the planner
def move(f, index):
    """The development worlds at each family-direction's outermost level, and at lead time +4."""
    told, levels = json.loads(index.read_text()), []
    base = [w for w in told["worlds"] if w["family"] == "dev"]
    as_many_worlds(len(base), "the index has")
    for family, way in A.DIRECTIONS:
        own = [x for x in told["levels"] if (x["factor"], x["direction"]) == (family, way)]
        if not own:
            raise R.Refused(f"the index has no level of {family} {way}")
        levels.append(max(own, key=lambda x: x["level"]))
        if family == "d_L" and levels[-1]["value"] != LEAD_TIME:
            levels += [x for x in own if x["value"] == LEAD_TIME] or [None]
    if None in levels:
        raise R.Refused(f"the index has no level of the lead time at +{LEAD_TIME}")
    files = {}
    for w in base:
        file = index.parent / w["path"]
        if R.sha(file) != w["sha256"]:
            raise R.Refused(f"{w['world_id']}: its file has another sha256 than the index")
        world = json.loads(file.read_text())
        for x in levels:
            made = storegym.world.moved(world, x["name"], shift={"factor": x["factor"], "value": x["value"]})
            storegym.load_world(made)  # it refuses a world that breaks a rule
            text = files[f"blobs/{made['world_id']}.json"] = json.dumps(made) + "\n"
            f.put("shifted_worlds", [{"world_id": made["world_id"], "base_world_id": w["world_id"], "base_sha256": w["sha256"], "factor": x["factor"], "value": x["value"],
                                      "level": x["level"], "sha256": evaluate.sha256(text.encode())}])  # 8.8
    return {}, files


def behaviour(played, masks):
    """The planner's mean price over list and its two mean order quantities (P10), in units a SKU-day and units an order, over the SKUs on each world's mask."""
    price, units = (np.concatenate([x[k][:, m] for x, m in zip(played, masks, strict=True)], axis=None) for k in ("price", "units"))
    return np.array([price.mean(), units.mean(), units.sum() / max((units > 0).sum(), 1)]) if price.size else np.full(3, np.nan)


def shifts(page, f, log, constructed):
    """The oracle's mean price and mean order quantities on each shifted world over those on the same world and seed without a shift."""
    _, items, rows = gathered(log, named(log, ("oracle",)), constructed, shifted=True)
    played, read = {}, set()  # {(curve, level), or None without a shift: {base world: its days}}
    for r in rows["oracle"]:
        key, what = ("oracle", *R.place(r)), f"{R.show(('oracle', *R.place(r)))} of {r['run_id']}"
        if describe.as_drawn(r) and r["eval_seed"] != SEED:
            continue
        if r["eval_seed"] != SEED:
            raise R.Refused(f"{what} is on a shifted world with another seed than {SEED} (8.9)")
        at = None if describe.as_drawn(r) else (f"{r['shift_family']} {A.shift_size(r['shift_family'], r['shift_level'])[0]}", r["shift_level"])
        there, base = played.setdefault(at, {}), r["base_world_id"] or r["world_id"]
        if base in there:
            raise R.Refused(f"{what}: another run has {'that world' if at else 'this episode'} too")
        days, of = R.trajectory(log.runs[r["run_id"]], key), items[key]
        if not {"price_index", "order_placed"} <= days.keys():
            raise R.Refused(f"{what} has no recorded days, which the runner keeps in official runs alone (5.1)")
        there[base] = {"price": np.array(storegym.world.GRID)[days["price_index"]], "units": days["order_placed"] * np.array(of["world"]["skus"]["case_pack"]),
                       "kind": np.array([products.kind_of(plan) for plan in products.plans_of("oracle", {key[1:3]: of["line"]})[0]])}
        read.add(r["run_id"])
    if odd := sorted(log.runs.keys() - read):
        raise R.Refused(f"{odd[0]} is an input, and no table of this program reads it")
    worlds, plain = sorted(set().union(*played.values())), played.pop(None, {})
    as_many_worlds(len(worlds), "the inputs have")
    curves = {f"{family} {way}": sorted(at[1] for at in played if at[0] == f"{family} {way}") for family, way in A.DIRECTIONS}
    for curve, levels in curves.items():
        if not levels:
            raise R.Refused(f"no input is on a world with the shift {curve}")
        if curve == "d_L up" and LEAD_TIME not in levels:
            raise R.Refused(f"no input is on a world with the lead time at +{LEAD_TIME} (8.9)")
        if set(levels) - ({LEAD_TIME} if curve == "d_L up" else set()) - {max(levels, key=lambda x: A.shift_size(curve.split()[0], x)[1])}:
            raise R.Refused(f"the inputs have more levels of {curve} than its outermost one" + (f" and +{LEAD_TIME}" if curve == "d_L up" else "") + " (8.9)")
    for name, there in ("without a shift", plain), *((f"with the shift {curve} at {x}", played[curve, x]) for curve, levels in curves.items() for x in levels):
        if gone := [w for w in worlds if w not in there]:
            raise R.Refused(f"no input is an episode {name} on {gone[0]} with the seed {SEED}")

    old, every = [plain[w] for w in worlds], np.ones((len(worlds), len(plain[worlds[0]]["kind"])), bool)
    kinds = np.array([x["kind"] for x in old])
    for curve, x in ((curve, x) for curve, levels in curves.items() for x in levels):
        new, where = [played[curve, x][w] for w in worlds], {"curve": curve, "level": x}
        now = np.array([of["kind"] for of in new])

        def over_nominal(masks, some=slice(None), new=new):
            """The three figures over their own without a shift; None where there are none."""
            with np.errstate(invalid="ignore", divide="ignore"):
                ratios = behaviour(new[some], masks[some]) / behaviour(old[some], masks[some])
            return dict(zip(("mean_price", "units_per_sku_day", "units_per_order"), (float(v) if np.isfinite(v) else None for v in ratios), strict=True))
        whole, by_world = over_nominal(every), [over_nominal(every, slice(i, i + 1))["mean_price"] for i in range(len(worlds))]
        still = all(v is not None and abs(v - 1) <= A.TIE for v in whole.values())  # P11
        page.put("shifts", where | whole | {"mean_price_range": (min(by_world), max(by_world)), "mean_price_by_world": by_world}, OPEN, hide=("mean_price_by_world",),
                 note=SAYS["still"] if still else "")
        exact, changed = (kinds == "exact") & (now == "exact"), kinds != now  # P3
        page.put("shifts_exact_at_both", where | {"items": len(behind(exact)), "sku_pairs": int(exact.sum())} | over_nominal(exact), group(exact))
        page.put("shifts_kind_changed", where | {"items": len(behind(changed)), "sku_pairs": int(changed.sum())}, group(changed))


# ------------------------------------------------------------------------------------------------- command line
def main(argv=None, constructed=False):
    """constructed: a test's own call on constructed files. What it writes is marked by its name."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("mode", choices=KINDS)
    p.add_argument("--ledger", type=Path, help="for every mode but move")
    p.add_argument("--runs", type=Path, help="for every mode but move")
    p.add_argument("--index", type=Path, help="for move: the index of the set of worlds")
    a = p.parse_args(argv)
    env = {k: os.environ.get(f"HARNESS_{k}", "") for k in ("RUN_KIND", "RUN_DIR", "RUN_ID", "CONFIG", "INPUTS")}
    if env["RUN_KIND"] != KINDS[a.mode]:
        raise R.Refused(f"{a.mode} is a run of kind {KINDS[a.mode]}, and this is one of kind {env['RUN_KIND'] or 'none'}")
    if gone := [x for x in (("index",) if a.mode == "move" else ("ledger", "runs")) if not getattr(a, x)]:
        p.error(f"{a.mode} needs --{gone[0]}")
    inputs, out = sorted(x for x in env["INPUTS"].split(",") if x), Path(env["RUN_DIR"])
    page = products.Page(A.Results(first=True))  # so the small groups that Q-042 lets out stay closed, until Hari's signed event is on file (event 3506)
    f = describe.Found(page.res.used)
    if a.mode == "move":
        told, (more, files) = {"made_from": f"the development worlds of {a.index}"}, move(f, a.index)
    else:
        config = R.evidence([json.loads(Path(env["CONFIG"]).read_text())], env["CONFIG"], constructed)[0]
        if odd := sorted(config.keys() - {"stale", "attempts", "constructed"}):
            raise R.Refused(f"the configuration has {odd[0]}, which this program does not read")
        log = opened(a.ledger, a.runs, inputs, env["RUN_ID"], config, constructed)
        more, files = {"first": first, "versions": versions, "count": count, "shifts": shifts}[a.mode](page, f, log, constructed) or ({}, {})
        kinds = A.join(sorted({run.start["kind"] for run in log.runs.values()}))
        told = {"made_from": f"runs of kind {kinds} on development worlds; no figure here is a claim (7.1, 13.2)", "last_event": log.last}
    (out / "blobs").mkdir()
    for name, text in files.items():
        (out / name).write_text(text)
    for name, what in ("result.json", {"mode": a.mode} | told | more | {"inputs": inputs, "tables": page.res.tables | f.tables}), ("blobs/closed.json", page.res.closed):
        A.marked(out / name, constructed).write_text(A.as_json(what))


if __name__ == "__main__":
    try:
        main()
    except R.Refused as e:
        sys.exit(f"refused: {e}")
