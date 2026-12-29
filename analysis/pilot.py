"""The first pilot's programs beside the runner (T3.3e): what T3.3a reads off runs on development worlds, after protocol 10.1, 4.2, 4.10, 5.4, 5.6, 8.9 and 13.5;
and `loop`, 4.2's verdict on each attempt of T3.6's three loops (T3.6a), whose page is docs/review_responses/T3.6a-expected.md.

`python -m analysis.pilot <mode>`, in a registered run of a kind that KINDS has for the mode. The commands stand in section 10 of
docs/review_responses/T3.3e-expected.md, with the expected answers before it; "P n" is a row of its section 11.

A run writes result.json, which is open, and blobs/closed.json, which git leaves out. That one has these tables in full, and what 10.1 keeps from the authors who
tune: the figures by SKU and the number of plans without a markdown. `count` also writes its rows, and `move` its worlds. No figure is a claim (7.1, 13.2). Nothing
is printed, and no message names an item or an amount, because a run's output is committed.

The keep rule is analysis/keep.py's. Scores, shares, intervals and which run is which attempt are analysis/describe.py's. 5.4's lists, the bound of one SKU and the
rule for groups of items are analysis/products.py's. An episode is played by experiments/evaluate.py's own functions."""
import argparse
import itertools
import json
import os
import re
import sys
from collections import defaultdict
from dataclasses import replace
from pathlib import Path

import numpy as np

import storegym
from analysis import confirm as A
from analysis import describe, keep, products
from analysis import records as R
from analysis.products import CLOSED, DEV, OPEN, UNSEEN
from experiments import evaluate
from experiments.ppo import pilot as ppo_pilot
from experiments.tests.plain_hstar import Plain

KINDS = {"first": ("analysis",), "versions": ("analysis",), "count": ("dev", "official"), "move": ("dev",), "shifts": ("analysis",),
         "loop": ("analysis",)}  # that a run of the mode may have
OF_A_LOOP = {"attempt_0", "decision", "hash", "stale", "no_attempt", "numbers", "crashes", "closed", "same_scores"}
LOOPS = {"heuristic": OF_A_LOOP | {"fits"}, "pto": OF_A_LOOP | {"fits"}, "ppo": OF_A_LOOP | {"pilot"}}  # T3.6's, and what the configuration says of each
OWN = {"heuristic": "experiments/arms/heuristic.py", "pto": "experiments/arms/pto.py", "ppo": ppo_pilot.TRAIN}  # the one file that an attempt may change (4.2)
BROKEN_OFF = ("no end on record", "a signal")  # R.shows()'s words for a loss of the machine or the process (10.4)
LAST = ppo_pilot.CHECKPOINTS[-1]  # the checkpoint that is scored (4.3)
CAMPAIGN = "pilot-v1"  # of the pilot's official runs (7.1)
REFERENCES, HEURISTIC, ATTEMPT_0 = ("naive", "oracle", "hindsight"), describe.KEPT, describe.ATTEMPT_0
SEED = 1000        # the evaluator's first seed (4.2), and the one of 8.9's check
AFTER_0 = 5        # the attempts of the pilot after attempt 0 (10.1)
BLOCK = 30         # days (4.10)
LEAD_TIME = 4      # days: the outermost level of the lead time before 8.2's extension (8.9)
SETTINGS = ("PYTHONHASHSEED", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")  # what the runner sets for an arm's process, on which a figure can depend

SAYS = {
    "best": "the best of up to six versions on the pairs it was chosen on (10.1)",
    "ceiling": "it includes the value of perfect information, so it is no estimate of what the planner falls short by (10.1)",
    "crashes": "three attempts in a row crashed for the same reason, by what their files show; a person reads whether it was one error (4.2)",
    "three": "three attempts in a row crashed, and their files show it differently; a person reads the messages, since one cause can show in two ways (4.2)",
    "audit": "4.2 asks for an audit of {}, and the loop waits until it has closed",
    "broken": "{} ({}) was broken off, which is no crash (4.2): the loop waits until it is run again or a decision calls it a crash",
    "again": "attempt {} waits to be run again under its number (4.2)",
    "first": "no version had a score before it, so it is kept whatever its score (4.2)",
    "place": "attempt 0 crashed, so this version takes its place and is kept whatever its score (4.2)",
    "chosen": "kept out of {} versions on these same pairs, so it is no estimate of what the version earns on new ones (4.2)",
    "fits": "the frozen version fitted with three fitting seeds; the three scores decide nothing (4.2)",
    "blocks": "a ratio to a noisy first block can read above 1 without any drift, and most for slow items",  # P7
    "still": "did not change the oracle's behaviour on dev worlds",  # 8.9
    "empty": "the mean price moved only through the SKU-days that open with nothing on hand, on which a price has no effect (8.6)"}


# --------------------------------------------------------------------------------------------------- the inputs
def on_file(run, runs):
    """The run with its folder. Every file there that the ledger has is the one on record."""
    run.folder = Path(runs) / run.id
    if what := R.files_differ(run, []):
        raise R.Refused(f"{run.id}: {what}")
    return run


def apart(ledger, inputs, config, constructed):
    """{input: the kinds that it may have} for those of ppo's loop that R.dev_records cannot take: a training plays each pair 20 times, which it would call second
    looks, and the run that read the pilot has no episode."""
    every, read = R.started(R.lines(ledger, constructed)), config.get("attempts", {}).get("ppo", {}).get("pilot")
    return {x: ("analysis",) if x == read else ("official", "tune", "dev") for x in inputs if x == read or x in every and every[x].arm == "ppo"}


def opened(ledger, runs, inputs, run_id, config, constructed, beside=()):
    """The ledger as this run found it when it started, with its inputs: the log that describe.py and products.py ask. beside: apart()'s."""
    R.dev_records(ledger, runs, [x for x in inputs if x not in beside], constructed, config.get("stale"))  # for its refusals; the records are read below, run by run
    events = R.lines(ledger, constructed)
    own = [i for i, e in enumerate(events) if e["type"] == "run_start" and e["data"]["run_id"] == run_id]
    if not own:
        raise R.Refused(f"the ledger holds no start of {run_id}, this run itself")
    events = events[:own[0] + 1]
    every = R.started(events)
    if late := [name for name in inputs if name not in every or not every[name].ok]:
        raise R.Refused(f"{late[0]} had not ended ok when this run started")
    for name in beside:
        if (kind := every[name].start["kind"]) not in beside[name]:
            raise R.Refused(f"{name} is a run of kind {kind}, and what it is read as is of kind {' or '.join(beside[name])}")
        if name in config.get("stale", {}):
            raise R.Refused(f"{name} is an input, and is stale by {config['stale'][name]} (7.1)")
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


def result_of(run, constructed):
    file = run.folder / "result.json"
    return R.evidence([json.loads(file.read_text())], file, constructed)[0]


def curve_of(run, constructed):
    """The episodes of a training of ppo, 20 checkpoints on each pair, by experiments/ppo/pilot.py's own check, which ends the process where it fails."""
    run.result = result_of(run, constructed)
    try:
        ppo_pilot.curve_records(run)
    except SystemExit as e:
        raise R.Refused(e) from None
    return R.lines(run.folder / "episodes.jsonl", constructed)


def gathered(log, names, constructed, shifted=False):
    """The inputs' episodes, each held against its world file and its line of by_sku.jsonl: (the checked records, {key: the profits by SKU, the line, the world and
    hindsight's bounds, as products.py takes them}, {name: its records}). A key has the name in the arm's place. shifted: whether shifted worlds are read too.
    pto and ppo write no line by SKU (5.1), so none of their episodes is in the second. Of a training of ppo it has the last checkpoint's alone (4.3)."""
    c, items, rows, files, played, size = R.Checked(log=log), {}, defaultdict(list), {}, {}, None
    for run in log.runs.values():
        by_sku, ppo = run.folder / "by_sku.jsonl", run.arm == "ppo"
        lines = {R.place(x): x for x in R.lines(by_sku, constructed)} if by_sku.is_file() else {}
        episodes = [r for r in curve_of(run, constructed) if r["checkpoint"] == LAST] if ppo else R.lines(run.folder / "episodes.jsonl", constructed)
        paths = {Path(w).stem: R.ROOT / w for w in (run.result["config"]["curve_worlds"] if ppo else R.split(run.start["cmd"])[1].get("--world", []))}
        for r in episodes:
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
            need(line or run.arm not in products.FIVE, "it has no line in by_sku.jsonl")
            key = names[run.id], *R.place(r)[:2], None  # a tuning attempt of ppo has the training seed 0 (4.3), and keep.py asks for it
            rows[key[0]].append(r)
            c.records[key] = r
            if not line:
                continue
            profit, report = np.array(line["profit_by_sku"], float), line["reference_report"]
            size = size or len(profit)
            need({len(profit), len(world["skus"]["shelf_life"]), len(report["skus"]) if report else size} == {size}, "its files have another number of SKUs")
            bound = np.array([x["bound"] for x in report["skus"]], float) if run.arm == "hindsight" else None
            need(products.close(profit.sum(), r["profit"]), "its profits by SKU do not add up to its profit")
            need(bound is None or products.close(bound.sum(), r["hindsight_bound"]), "the bounds of its SKUs do not add up to its bound")
            items[key] = {"profit": profit, "line": line, "world": world, "bound": bound}
    return c, items, rows


def by_the_rule(function, *args, **more):
    """A call of analysis/keep.py, whose refusals are ValueErrors."""
    try:
        return function(*args, **more)
    except ValueError as e:
        raise R.Refused(e) from None


def on_the_pairs(rows):
    """The evaluator's pairs (10.1), and each name's records in their order: exactly these, each once."""
    worlds = sorted({r["world_id"] for own in rows.values() for r in own})
    as_many_worlds(len(worlds), "the inputs have")
    pairs = [(w, s) for w in worlds for s in range(SEED, SEED + describe.DEV_SEEDS)]
    return pairs, {name: by_the_rule(keep.placed, name, own, pairs) for name, own in rows.items()}


def with_the_references(page, f, log, names, constructed):
    """What `first`, `versions` and `loop` read. No episode, and no SKU of one, may have earned more than its hindsight bound (D-0345)."""
    c, items, rows = gathered(log, names, constructed)
    pairs, rows = on_the_pairs(rows)
    describe.hold(c, DEV, f)
    A.stop_above(sorted(f.above), {})
    over, row = products.above_a_bound(replace(c, records={k: r for k, r in c.records.items() if k in items}), items)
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


def classes_of(items):
    """Each item's shelf-life class in each world, worlds by items."""
    return np.array([evaluate.shelf_class(world["skus"]["shelf_life"]) for world in {k[1]: of["world"] for k, of in items.items()}.values()])


def by_class(life):
    """({class: its items}, {class: OPEN or CLOSED}) for the figures by shelf-life class, whose days may be those of few of its items (D-0442)."""
    own = {k: behind(life == k) for k in evaluate.CLASSES}
    return own, {k: OPEN if may else CLOSED for k, may in products.shown(own).items()}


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
def verdicts(page, log, tried, rows, pairs, c, own=None, waits=()):
    """Writes the keep rule's verdict on each version of a loop and what the loop waits for, and gives the version kept. tried: {name: its runs}, in the order in which
    they ran. rows: the records by name, of the reference arms and of each version that was scored. c: the threshold, as keep.py takes it. own: what the configuration
    says of a loop of T3.6, in which a run that was broken off is no crash, and what the loop waits for stays until a decision has closed it. waits: what it waits for before."""
    as_one_run = {name: [r | {"run_id": runs[0].id} for r in rows[name]] for name, runs in tried.items() if name in rows}  # attempt 0 may have several runs
    kept, crashes, waits, fell = None, [], [*waits], False  # fell: attempt 0 is a crash
    closed, called = ({**(own or {}).get(x, {})} for x in ("closed", "crashes"))
    for name, runs in tried.items():
        row, asks, zero = {"on": DEV, "arm": name, "run": ", ".join(run.id for run in runs)}, [], name.endswith(", attempt 0")
        if name in rows:
            v = by_the_rule(keep.judge, as_one_run[name], as_one_run.get(kept), **{arm: rows[arm] for arm in REFERENCES}, pairs=pairs, c=c)
            note = SAYS["place" if fell else "first"] if kept is None and not zero else ""
            crashes.append(None)
            row |= {"ended": "scored", "pairs": len(pairs) - len(v["undefined"]), "m": v["m"], "c": v["c"], "mean_e": v["mean_e"],
                    "kept": "yes" if v["kept"] else "no", "refused_by": ", ".join(v["refused_by"]), "audit": ", ".join(v["stops"])}
            kept = name if v["kept"] else kept
            asks += [SAYS["audit"].format(name)] if v["stops"] else []
        else:
            failed = [run for run in runs if not run.ok]
            shown = [(run, R.shows(on_file(run, log.folder))) for run in (failed if own is not None else failed[:1])]  # P5. A cause in result.json is one of an arm that calls a model
            run, how = next((x for x in shown if own is None or x[0].id in called or not x[1].startswith(BROKEN_OFF)), shown[0])
            broken = own is not None and how.startswith(BROKEN_OFF) and run.id not in called
            crashes.append(None if broken else how)
            waits += [SAYS["broken"].format(name, run.id)] if broken else []
            fell, note = fell or zero and not broken, f"a crash by {called[run.id]}" if run.id in called else ""
            row |= {"ended": how, **dict.fromkeys(("pairs", "m", "c", "mean_e", "kept", "refused_by", "audit"), "")}
        if len(crashes) > 2 and None not in crashes[-3:] and (own is not None or len(crashes) == len(tried)):  # the pilot's mode asks after its last attempt alone
            asks.append(SAYS["crashes" if keep.crashed_out(crashes) else "three"] + (f": {runs[0].id}" if own is not None else ""))
        if asks and (done := next((closed.pop(run.id) for run in runs if run.id in closed), None)):
            asks, note = [], "; ".join(x for x in (note, f"what the loop waited for after it was closed by {done}") if x)
        waits = [*waits, *asks]
        page.put("attempts", row, OPEN, digits=6, note=note)
    if closed:
        raise R.Refused(f"`closed` names {min(closed)}, after which the loop waits for nothing that a decision closes")
    n = len(tried) - 1
    page.put("loop", {"on": DEV, "attempts": n, "left_of_30": describe.BUDGET[HEURISTIC] - n, "kept_version": kept, "stop": "; ".join(dict.fromkeys(waits))}, OPEN)
    return kept


def versions(page, f, log, constructed):
    """The keep rule's verdict on each attempt, and what the pilot gives for each version."""
    tried = the_loop(log)
    names = named(log, (*REFERENCES, "oracle-list"), {name: runs for name, runs in tried.items() if name == ATTEMPT_0 or runs[0].ok})
    c, items, pairs, rows = with_the_references(page, f, log, names, constructed)
    kept = verdicts(page, log, tried, rows, pairs, keep.PAIRED)

    played = [name for name in tried if name in rows]
    f.put("scores", [r | {"note": SAYS["best"] if r["arm"] == kept else ""} for r in describe.per_arm(c, (*REFERENCES, "oracle-list", *played), pairs, f.used, dev=True)], on=DEV)
    describe.both_lists_of_gaps(c, pairs, f, DEV)
    some, warned = describe.with_a_gap(c, pairs, f.used), describe.warning(pairs, True)
    s = describe.summary(describe.pricing_share(c, some, f.used), some)
    page.put("pricing_share", {"on": DEV, **{k: s[k] for k in ("mean", "mean_95", "iqm", "iqm_95", "pairs")}, "warning": warned}, OPEN, null="0")  # section 14
    products.lists(page, c, items, DEV, pairs, len(pairs))
    products.beside_the_triggers(page, c, items | {(HEURISTIC, *k[1:]): of for k, of in items.items() if k[0] == kept}, pairs)

    life = classes_of(items)
    own, may = by_class(life)

    def put(figure, arm, k, value):
        """value: a ratio of sums and its interval."""
        page.put("store", {"on": DEV, "figure": figure, "arm": arm, "group": k, "items": len(own.get(k, life[0])), "value": value[0], "value_95": value[1], "warning": warned},
                 may.get(k, OPEN))
    for arm in (*played, "naive", "oracle"):
        of = describe.realism(c, arm, pairs, f.used)
        for k in describe.PERISHABLE:
            put("unstocked", arm, k, of[f"unstocked_{k}"])
        if arm not in played[1:]:  # 13.5 reads attempt 0, beside the two reference policies
            put("realised gross margin", arm, products.WHOLE, of["RGM"])
            for k in describe.PERISHABLE:
                put("written off", arm, k, of[f"written_off_{k}"])
        for k in evaluate.CLASSES if arm in played else ():  # 4.10
            clipped, of_all = (describe.read(c, arm, pairs, f.used, lambda r, k=k, x=x: r["order_clips_by_class"][k][x])[:, 0] for x in ("clipped", "sku_days"))
            put("clipped at capacity", arm, k, describe.ratio(clipped, of_all, pairs))


# --------------------------------------------------------------------------------------------- 4.2 and 4.3: T3.6's loops
def named_by(log, arm, run, name):
    """The decision that the configuration gives for this run. It has to name the run, and either the arm or, by its task, what the run was made for."""
    decision = log.decision(name)
    d = decision["data"]
    if run.id not in (text := f"{d['title']} {d['choice']}"):
        raise R.Refused(f"{name} does not name {run.id}, for which the configuration gives it")
    if not re.search(rf"\b{arm}\b", text) and (not d["task"] or d["task"] != run.start.get("task")):
        raise R.Refused(f"{name} names neither {arm} nor belongs to the task of {run.id}, for which the configuration gives it")
    return decision


def numbered(log, arm, own):
    """The versions of a loop in the order in which their runs started, {name: its runs}, attempt 0 among them, and what the loop waits for. An attempt has the number
    that `numbers` gives its run, since one that is run again after a fault of the lab's own keeps its number (4.2), or else the next one that `numbers` does not have."""
    found = describe.attempts_of(R.Checked(log=log), arm)
    if found is None:
        raise R.Refused(describe.NO_ATTEMPT_0)
    given, aside, zero = own.get("numbers", {}), found["no_attempt"] | found["stale"], sorted(found["attempt_0"].values(), key=lambda run: run.order)
    for run in aside.values():
        named_by(log, arm, run, (own.get("no_attempt", {}) | own.get("stale", {}))[run.id])

    def may(run, n):
        return type(n) is int and (n == 0 if run in found["attempt_0"] else n >= 1 if run in found["attempts"] else run in aside and n >= 0)
    if odd := [run for run, n in given.items() if not may(run, n)]:
        raise R.Refused(f"`numbers` gives {odd[0]} the number {given[odd[0]]!r}: it has a whole number, 0 for a run of attempt 0, from 1 on for an attempt of {arm}, and "
                        "either for a run under `no_attempt` or `stale`")
    later, free = sorted(found["attempts"].values(), key=lambda run: run.order), (n for n in itertools.count(1) if n not in given.values())
    if between := [run.id for run in later if zero[0].order < run.order < zero[-1].order]:
        raise R.Refused(f"{between[0]} started between two runs of attempt 0, and 4.2 does not say which version was kept by then")
    tried, freezes = {}, [e for e in log.events if e["type"] in ("freeze", "freeze_lift") and e["data"]["name"] == f"arm:{arm}"]
    for n, runs in sorted([(0, zero), *((given.get(run.id) or next(free), [run]) for run in later)], key=lambda x: x[1][0].order):
        if n > describe.BUDGET[arm]:
            raise R.Refused(f"{runs[0].id} is attempt {n} of {arm}, and its loop has {describe.BUDGET[arm]} (4.1)")
        if n in tried:
            raise R.Refused(f"{tried[n][0].id} and {runs[0].id} are both {arm}, attempt {n}")
        higher = next((m for m in tried if m > n), None)
        if higher is not None and not any(given.get(x) == n and run.order < tried[higher][0].order for x, run in aside.items()):
            raise R.Refused(f"{runs[0].id} is attempt {n} and started after attempt {higher}, and no run under `no_attempt` or `stale` that started before that one has "
                            f"the number {n} in `numbers`, so it is no repeat (4.2)")
        if frozen := [run.id for run in runs if [e["type"] for e in freezes if run.follows(e)][-1:] == ["freeze"]]:
            raise R.Refused(f"{frozen[0]} is attempt {n}, and started while {arm} was frozen (4.2)")
        tried[n] = runs
    if arm == "ppo" and next(iter(tried)):
        raise R.Refused(f"{zero[0].id} is attempt 0 of ppo, run again after a later attempt, and 4.3 does not say whose three scores and which E hold then")
    waiting = sorted({given[x] for x in aside if x in given} - tried.keys())
    if gone := sorted(set(range(max(tried))) - tried.keys() - set(waiting)):
        raise R.Refused(f"there is no attempt {gone[0]} of {arm}, and there is an attempt {max(tried)} (4.2)")
    return {f"{arm}, attempt {n}": runs for n, runs in tried.items()}, [SAYS["again"].format(n) for n in waiting]


def decided(log, arm, tried, own):
    """Refuses what `crashes` and `closed` may not say: the first names a run that was broken off, the second a decision from after the run's end."""
    every = {run.id: run for runs in tried.values() for run in runs}
    for what in ("crashes", "closed"):
        for name, decision in own.get(what, {}).items():
            run = every.get(name)
            if not run or what == "crashes" and (run.ok or not R.shows(on_file(run, log.folder)).startswith(BROKEN_OFF)):
                raise R.Refused(f"`{what}` names {name}, which is no run of the loop" + (" that was broken off" if what == "crashes" else ""))
            d = named_by(log, arm, run, decision)
            if what == "closed" and not (run.end and run.ended_before(d)):
                raise R.Refused(f"`closed` gives {name} {decision}, which was filed before that run had ended")


def files_of(run, constructed):
    """The files that a run recorded with their sha256, one dictionary for each time it did: a training of ppo once, another arm for each episode's process."""
    return [result_of(run, constructed)["files"]] if run.arm == "ppo" else [x["files"] for x in R.lines(run.folder / "arm_process.jsonl", constructed)]


def same_code(log, arm, own, constructed):
    """4.2: an attempt changes the arm's one file and never the evaluator. Every other file that the runs of the arm recorded is that of the first of them, and each run
    started under one freeze of the simulator, unless a decision that holds the new hash stands under `same_scores`."""
    excused = own.get("same_scores", {})
    for digest, name in excused.items():
        if digest not in "{title} {choice}".format(**log.decision(name)["data"]):
            raise R.Refused(f"{name} does not hold {digest}, for which `same_scores` gives it")

    def shared(run):  # ppo's configuration file is compared by its values, in threshold()
        return {x for of in files_of(run, constructed) for x in of.items() if x[0] not in (OWN[arm], run.start.get("config"))}
    every = sorted((run for run in log.runs.values() if run.arm in (arm, *REFERENCES)), key=lambda run: run.order)
    for runs, code in (every, lambda run: {("the freeze sim", run.start["freezes"].get("sim"))}), ([run for run in every if run.arm == arm], shared):
        first = code(runs[0]) if runs else set()
        for run in runs[1:]:
            if odd := sorted((name, str(digest)) for name, digest in code(run) - first if digest not in excused):
                raise R.Refused(f"{run.id} has for {odd[0][0]} the sha256 {odd[0][1]}, which {runs[0].id} has not. An attempt changes the arm's one file alone (4.2), "
                                "so a decision under `same_scores` has to hold that sha256 and say that no score changes")


def setup(result):
    """What a training was made with and no attempt may change (4.2). Its files are held by same_code(), and its budget on its own."""
    return {k: v for k, v in result["config"].items() if k not in ("store_days", "side_by_side")}


def threshold(page, log, own, scored, constructed):
    """ppo's three dev scores, from the run under `pilot` that read its pilot (4.2, 4.3; event 3497), and whether the versions were trained as the pilot was. That run
    leaves the log, and so do the pilot's trainings that are no version of the loop, which stand beside the scores: no episode of these is judged."""
    if (read := own.get("pilot")) not in log.runs:
        raise R.Refused(f"{read} is the run that read ppo's pilot, and is no input" if read else
                        "`attempts.ppo` names no `pilot`, the run that read ppo's pilot, and without its three scores no attempt is judged (4.3)")
    told = result_of(log.runs.pop(read), constructed)
    if "sigma2_train" not in told["metrics"]:
        raise R.Refused(f"{read} is no run of experiments.ppo.pilot read")
    if odd := [run.id for run in log.runs.values() if run.arm in ("naive", "oracle") and run.id not in told["inputs"]]:
        raise R.Refused(f"{odd[0]} is not the run of its arm that {read} read, so the pilot's scores are on another scale")
    if odd := [name for name in told["inputs"] if name in log.config["stale"] | own.get("stale", {})]:
        raise R.Refused(f"{odd[0]} is stale, and {read} read it, so its three scores make no threshold (7.1)")
    trained, doubled, E = [told["seeds"][str(k)]["run_id"] for k in ppo_pilot.SEEDS], told["metrics"]["doubled"], told["metrics"]["E_from_now_on"]
    if odd := [f"{name} is the pilot's training with seed {k}" for k, name in enumerate(trained) if name not in log.runs]:
        raise R.Refused(f"{odd[0]}, and is no input")
    first = trained[0]
    pilot, start = result_of(log.runs[first], constructed), next((runs[0].id for runs in scored.values()), None)
    if start and (start == first) == doubled:
        raise R.Refused(f"{start} is the first version, and by 4.3 that is " + ("a new training, since E was doubled" if doubled else f"{first}, the pilot's own with seed 0"))
    beside = [log.runs.pop(name) for name in trained[0 if doubled else 1:]]
    for run in (run for run in log.runs.values() if run.arm == "ppo"):
        made = result_of(run, constructed)
        if run.id == start and made["files"][ppo_pilot.TRAIN] != pilot["files"][ppo_pilot.TRAIN]:
            raise R.Refused(f"{run.id} trained another {ppo_pilot.TRAIN} than the pilot, and the first version is the pilot's file (4.3)")
        if made["config"]["store_days"] != E:
            raise R.Refused(f"{run.id} was trained for {made['config']['store_days']} store-days, and E is {E} (4.3)")
        if (used := made["metrics"]["store_days"]) > E:
            raise R.Refused(f"{run.id} used {used} store-days, and E is {E} (4.3)")
        ours, theirs = setup(made), setup(pilot)
        if odd := sorted(k for k in ours.keys() | theirs.keys() if ours.get(k) != theirs.get(k)):
            raise R.Refused(f"{run.id} was trained with another {odd[0]} than the pilot, and an attempt changes the arm's one file alone (4.2)")
    scores = {f"dev_score_seed_{k}": told["metrics"][f"dev_score_seed_{k}"] for k in ppo_pilot.SEEDS}
    page.put("threshold", {"on": DEV, "pilot": read} | scores | {"training_noise_term": told["metrics"]["training_noise_term"]}, OPEN, digits=6)
    return [*scores.values()], beside


def hold_the_curves(f, log, c, beside, constructed):
    """4.5 for the episodes of ppo that no verdict reads: each was played as ppo, and an arm above the bound on any pair is a fault. They are the checkpoints before the
    last and, of the pilot's trainings beside the loop, all: behind the threshold a score above the bound would make c larger."""
    over, n = [], 0
    for run in (*(run for run in log.runs.values() if run.arm == "ppo"), *beside):
        for r in R.lines(run.folder / "episodes.jsonl", constructed):
            if r["checkpoint"] == LAST and run not in beside:
                continue
            top, what = c.records["hindsight", *R.place(r)[:2], None], f"{R.show(('ppo', *R.place(r)))} at checkpoint {r['checkpoint']} of {run.id}"
            if r["world_sha256"] != top["world_sha256"]:
                raise R.Refused(f"{what}: its world file has another sha256 than hindsight's")
            n += 1
            over += [what] if A.above(r["profit"], top["hindsight_bound"]) else []
    f.put("dev_held_to_the_bound", [{"on": f"{DEV}, ppo's episodes that no verdict reads", "compared": n, "without_a_bound": 0, "above": len(over)}])
    A.stop_above(sorted(over), {})


def left_out(page, log, arm, own, tried, beside):
    """Every run of the arm in the ledger that is no row of `attempts`, with the reason and the decision that gives it."""
    used, why = {run.id for runs in tried.values() for run in runs}, {}
    why |= {name: "no attempt" for name in own.get("no_attempt", {})} | {name: "stale" for name in own.get("stale", {})}
    why |= {run.id: f"the pilot's training with seed {run.start['seed']}, behind the threshold" for run in beside}
    why |= {name: f"the frozen version with fitting seed {k}" for k, name in own.get("fits", {}).items()}
    by = log.config["stale"] | own.get("no_attempt", {}) | own.get("stale", {})
    for run in sorted((run for run in R.started(log.events).values() if run.arm == arm and run.id not in used), key=lambda run: run.order):
        kind = run.start["kind"]
        page.put("runs_left_out", {"run": run.id, "kind": kind, "worlds": run.start["worlds"], "ended": run.status, "decision": by.get(run.id, ""),
                                   "reason": why.get(run.id) or f"of kind {kind}, and an attempt is of kind tune (4.2)"}, OPEN)


def refits(log, arm, fits):
    """4.2: the frozen version fitted twice more after the freeze, with the fitting seeds 1 and 2: {its name: its run}."""
    if fits and (fits.keys() != {"1", "2"} or fits["1"] == fits["2"]):
        raise R.Refused("`fits` has one run for the fitting seed 1 and another for 2, since the version kept is the fit with seed 0 (4.2)")
    freeze = [e for e in log.events if e["type"] == "freeze" and e["data"]["name"] == f"arm:{arm}"][-1:]
    for run in (log.runs[name] for name in fits.values() if name in log.runs):
        if run.arm != arm or run.start["kind"] != "dev":
            raise R.Refused(f"{run.id} is named under `fits`, and is a run of {run.arm} of kind {run.start['kind']} and not one of {arm} of kind dev (4.2)")
        if not freeze or not run.follows(freeze[0]):
            raise R.Refused(f"{run.id} is named under `fits`, and started before {arm} was frozen (4.2)")
    if gone := [name for name in fits.values() if name not in log.runs]:
        raise R.Refused(f"{gone[0]} is named under `fits`, and is no input")
    return {f"{arm}, fitting seed {k}": [log.runs[name]] for k, name in sorted(fits.items())}


def loop(page, f, log, constructed, arm):
    """The keep rule's verdict on each attempt so far of one of T3.6's loops."""
    own = log.config.get("attempts", {}).get(arm, {})
    if odd := sorted(own.keys() - LOOPS[arm]):
        raise R.Refused(f"`attempts.{arm}` has {odd[0]}, which this program does not read for {arm}")
    tried, waits = numbered(log, arm, own)
    decided(log, arm, tried, own)
    scored, fits = {name: runs for name, runs in tried.items() if all(run.ok for run in runs)}, refits(log, arm, own.get("fits", {}))
    same_code(log, arm, own, constructed)
    c_of, beside = threshold(page, log, own, scored, constructed) if arm == "ppo" and (scored or own.get("pilot")) else (keep.PAIRED, [])
    c, _, pairs, rows = with_the_references(page, f, log, named(log, REFERENCES, scored | fits), constructed)
    if beside:
        hold_the_curves(f, log, c, beside, constructed)
    kept = verdicts(page, log, tried, rows, pairs, c_of, own, waits)
    left_out(page, log, arm, own, tried, beside)
    chosen = SAYS["chosen"].format(len(scored))
    f.put("scores", [r | {"note": chosen if r["arm"] == kept else ""} for r in describe.per_arm(c, (*REFERENCES, *scored), pairs, f.used, dev=True)], on=DEV)
    describe.both_lists_of_gaps(c, pairs, f, DEV)
    if fits:
        f.put("three_fits", [{"fitting_seed": k, "run": (run := log.runs[(scored | fits)[r["arm"]][0].id]).id, "file": ", ".join(sorted({x[OWN[arm]] for x in files_of(run, constructed)}))} | {x: r[x] for x in ("arm", "mean", "mean_95", "warning")} | {"note": SAYS["fits"]}
                             for k, r in enumerate(describe.per_arm(c, (kept, *fits), pairs, f.used, dev=True))], on=DEV)
    return {"arm": arm}, {}


# -------------------------------------------------------------------- 13.5 and 4.10: attempt 0's episodes played again
def again(mod, world, seed):
    """One episode of the heuristic as evaluate.play() has it, but in this process, since its estimate can be read nowhere else. The plain second version plays
    beside it. {rec: the episode's record; differ, earns, rate: days by SKUs, where the two do not ask for the same, what one case earns at that morning's estimate
    and the arm's estimate of daily sales at list price; sold: each item's mean daily sales over the history that the first morning shows (P9)}."""
    env = storegym.StoreEnv(world=world)
    view = storegym.ArmView(env)
    act, second, q_max = mod.make(view.observation_space, view.action_space, evaluate.arm_seed(world, seed)), Plain(mod.THETA), int(view.action_space["order"].nvec[0]) - 1
    estimate, out, over = act.__closure__[act.__code__.co_freevars.index("rate")], defaultdict(list), False
    obs, _ = view.reset(seed=seed)
    sold = np.array(obs["sales_hist"], dtype=np.float64).mean(1)
    while not over:
        o = {k: np.array(v, dtype=np.float64) for k, v in obs.items()}  # as the arm's own process reads it
        a, (price, cases) = act(o), second(o)
        out["differ"].append((np.array(price) != a["price"]) | (np.minimum(cases, q_max) != a["order"]))
        out["earns"].append([second.case(o, i, second.sku[i]["rate"])[1] for i in range(len(price))])  # None, so NaN, for one that never spoils
        out["rate"].append(estimate.cell_contents.copy())
        obs, _, _, over, _ = view.step(a)
    return {"rec": env.episode_record(), "sold": sold} | {k: np.array(v, bool if k == "differ" else float) for k, v in out.items()}


def tally(bare, earns, classes):
    """e_c's parts for each perishable class. bare: which SKU-days are unstocked, episodes by days by items. earns: what one case was expected to earn then, NaN where
    there is no such rule. classes: the items' classes, in each episode or in all."""
    out, classes = {}, np.broadcast_to(classes, (len(bare), bare.shape[2]))[:, None]
    for k in describe.PERISHABLE:
        empty, pays = bare & (classes == k), np.nan_to_num(earns) > 0
        out[k] = {"items": len(behind(classes == k)), "unstocked_sku_days": int(empty.sum()), "unstocked_items": len(behind(empty)),
                  "a_case_expected": int((empty & pays).sum()), "expected_items": len(behind(empty & pays))}
    return out


def put_count(page, tallied, may):
    """The count by class, and {class: e_c} where it is open: the harness copies a run's metrics into the ledger, which is public."""
    for k, x in tallied.items():
        page.put("unstocked", {"on": DEV, "group": k} | x, may[k])
    return {k: x["a_case_expected"] for k, x in tallied.items() if may[k] == OPEN}


def put_estimates(page, estimates, sold, classes, pairs):
    """4.10's estimate by 30-day block over that of the first block, for the slow perishables: the mean over the SKU-episodes of each one's ratio, and the ratio of the
    mean estimates (P7, P8). estimates: of each pair, days by items. sold: of each pair, the items' mean daily sales before it."""
    classes = np.broadcast_to(classes, np.shape(sold))
    slow = (np.array(sold) < 1) & np.isin(classes, describe.PERISHABLE)
    blocks = np.array([[e[at:at + BLOCK].mean(0) for at in range(0, len(e), BLOCK)] for e in estimates])
    over_first, days = blocks / blocks[:, :1], len(estimates[0])
    groups = {k: slow & (classes == k) for k in describe.PERISHABLE}
    may = products.shown({k: behind(at) for k, at in groups.items()})
    groups["short and medium"] = slow
    may["short and medium"] = not slow.any() or len(behind(slow)) >= products.TEN
    for k, at in groups.items():
        for j in range(blocks.shape[1]):
            row = {"on": DEV, "group": k, "level": f"days {j * BLOCK} to {min((j + 1) * BLOCK, days) - 1}", "items": len(behind(at))}
            for name, top, under in ("ratio", over_first[:, j], np.ones(at.shape)), ("ratio_of_means", blocks[:, j], blocks[:, 0]):
                row[name], row[f"{name}_95"] = describe.ratio(*(np.where(at, x, 0).sum(1) for x in (top, under)), pairs)
            page.put("estimate_by_block", row | {"warning": describe.warning(pairs, True)}, OPEN if may[k] else CLOSED, note=SAYS["blocks"])


def like_attempt_0(log):
    """By the ledger, the count and attempt 0's runs are dev runs of one campaign, normally of none, or official runs of pilot-v1 (7.1, 10.1; event 4159). They declare
    the same worlds, which stand in each row."""
    def what(start):
        return "official" if start["kind"] == "official" else "dev or tune", start["campaign"], start["worlds"]
    own = log.events[-1]["data"]  # the start of this run
    if own["kind"] == "official" and own["campaign"] != CAMPAIGN:
        raise R.Refused(f"an official count is a run of campaign {CAMPAIGN}, and this one is of campaign {own['campaign']} (7.1)")
    if own["kind"] == "official" and own["arm"] != "analysis":
        raise R.Refused(f"this official run has the label {own['arm']}, so describe.official would read it as a run of that arm; its label has to be analysis")
    for run in log.runs.values():
        if what(run.start) != what(own):
            raise R.Refused(f"this run and {run.id} differ in their kind, campaign or declared worlds: {what(own)} and {what(run.start)} (7.1, 10.1)")


def count(page, f, log, constructed):
    """e_c and the estimate by block, from attempt 0's episodes played again. Nothing of it is reported if a row, or what the two versions ask for, differs. Its rows
    stand in played_again.jsonl: in an episodes.jsonl they would be second looks at a campaign's episodes (7.1; P15)."""
    like_attempt_0(log)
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
        own.append(evaluate.plain(evaluate.summarize(x["rec"], world, arm=HEURISTIC, kind=log.runs[r["run_id"]].start["kind"], run_id=os.environ["HARNESS_RUN_ID"],
                                                     campaign=r["campaign"], world_sha256=r["world_sha256"])))
        found.append(x | {"bare": evaluate.unstocked(x["rec"], storegym.load_world(world).true)})
        fields = [k for k in dict.fromkeys((*r, *own[-1])) if k != "run_id" and (k in r, r.get(k)) != (k in own[-1], own[-1].get(k))]
        if fields or x["differ"].any():
            same, pair, who = False, "/".join(map(str, p)), behind(x["differ"])
            page.put("differences", {"on": DEV, "pair": pair, "fields": ", ".join(fields), "items": len(who), "sku_days": int(x["differ"].sum())}, OPEN)
            for day, i in np.argwhere(x["differ"]).tolist():
                page.put("different_sku_days", {"on": DEV, "pair": pair, "day": day, "item": i}, UNSEEN)
    metrics = {"episodes": len(own), "store_days": sum(r["days_run"] for r in own)}
    if same:
        lives = np.array([evaluate.shelf_class(items[ATTEMPT_0, *p, None]["world"]["skus"]["shelf_life"]) for p in pairs])
        metrics["e_c"] = put_count(page, tally(*(np.array([x[k] for x in found]) for k in ("bare", "earns")), lives), by_class(lives)[1])
        put_estimates(page, [x["rate"] for x in found], [x["sold"] for x in found], lives, pairs)
    return {"metrics": metrics}, {"played_again.jsonl": "".join(json.dumps(r, allow_nan=False) + "\n" for r in own)}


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


STOCK = ("sales", "spoiled", "on_hand_end")  # all 0 on a SKU-day that opens with nothing on hand (8.6)
MEANS = ("mean_price", "units_per_sku_day", "units_per_order", "mean_price_with_stock")  # the first three are 8.9's


def behaviour(played, masks):
    """What the planner did over the SKUs on each world's mask: its mean price over list, its two mean order quantities (P10), in units a SKU-day and units an order,
    its mean price on the SKU-days that open with stock, and the share of SKU-days that open without (8.6; P13)."""
    price, units, there = (np.concatenate([x[k][:, m] for x, m in zip(played, masks, strict=True)], axis=None) for k in ("price", "units", "there"))
    if not price.size:
        return np.full(5, np.nan)
    return np.array([price.mean(), units.mean(), units.sum() / max((units > 0).sum(), 1), price[there].mean() if there.any() else np.nan, 1 - there.mean()])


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
        if not {"price_index", "order_placed", *STOCK} <= days.keys():
            raise R.Refused(f"{what} has no recorded days, which the runner keeps in official runs alone (5.1)")
        there[base] = {"price": np.array(storegym.world.GRID)[days["price_index"]], "units": days["order_placed"] * np.array(of["world"]["skus"]["case_pack"]),
                       "there": sum(days[k] for k in STOCK) > 0,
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
    kinds, thin = np.array([x["kind"] for x in old]), f"one evaluation seed for each of {len(worlds)} development worlds, and no interval (8.9)"
    for curve, x in ((curve, x) for curve, levels in curves.items() for x in levels):
        new, where = [played[curve, x][w] for w in worlds], {"curve": curve, "level": x}
        now = np.array([of["kind"] for of in new])

        def over_nominal(masks, some=slice(None), new=new):
            """The figures over their own without a shift, and the two shares; None where there are none."""
            now, before = (behaviour(x[some], masks[some]) for x in (new, old))
            with np.errstate(invalid="ignore", divide="ignore"):
                of = dict(zip(MEANS, now[:-1] / before[:-1], strict=True)) | {"share_without_stock_nominal": before[-1], "share_without_stock": now[-1]}
            return {k: float(v) if np.isfinite(v) else None for k, v in of.items()}
        whole, worldly = over_nominal(every), [over_nominal(every, slice(i, i + 1)) for i in range(len(worlds))]
        by_world = {k: [own[k] for own in worldly] for k in MEANS}
        same = {k: whole[k] is not None and abs(whole[k] - 1) <= A.TIE for k in MEANS}
        note = "still" if all(same[k] for k in MEANS[:3]) else "empty" if same["mean_price_with_stock"] and not same["mean_price"] else None  # P11, P13
        page.put("shifts", where | whole | {f"{k}_range": None if None in own else (min(own), max(own)) for k, own in by_world.items()} | {"warning": thin} | {
            f"{k}_by_world": own for k, own in by_world.items()}, OPEN, hide=[f"{k}_by_world" for k in MEANS], note=SAYS[note] if note else "")
        exact, changed = (kinds == "exact") & (now == "exact"), kinds != now  # P3
        why = "" if group(exact) == OPEN else products.MINE["held back"]  # the two numbers of SKU-pairs stand (D-0442)
        figures = over_nominal(exact)
        page.put("shifts_exact_at_both", where | {"items": len(behind(exact)), "sku_pairs": int(exact.sum())} | figures | {"warning": thin}, OPEN, hide=figures if why else (), note=why)
        page.put("shifts_kind_changed", where | {"items": len(behind(changed)), "sku_pairs": int(changed.sum())}, OPEN)


# ------------------------------------------------------------------------------------------------- command line
def main(argv=None, constructed=False):
    """constructed: a test's own call on constructed files. What it writes is marked by its name."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("mode", choices=KINDS)
    p.add_argument("--ledger", type=Path, help="for every mode but move")
    p.add_argument("--runs", type=Path, help="for every mode but move")
    p.add_argument("--index", type=Path, help="for move: the index of the set of worlds")
    p.add_argument("--arm", choices=LOOPS, help="for loop: whose attempts")
    a = p.parse_args(argv)
    env = {k: os.environ.get(f"HARNESS_{k}", "") for k in ("RUN_KIND", "RUN_DIR", "RUN_ID", "CONFIG", "INPUTS")}
    if env["RUN_KIND"] not in KINDS[a.mode]:
        raise R.Refused(f"{a.mode} is a run of kind {' or '.join(KINDS[a.mode])}, and this is one of kind {env['RUN_KIND'] or 'none'}")
    if gone := [x for x in (("index",) if a.mode == "move" else ("ledger", "runs")) if not getattr(a, x)]:
        p.error(f"{a.mode} needs --{gone[0]}")
    if (a.mode == "loop") != bool(a.arm):
        p.error("loop needs --arm, and no other mode has it")
    inputs, out = sorted(x for x in env["INPUTS"].split(",") if x), Path(env["RUN_DIR"])
    page = products.Page(A.Results(first=True))  # so the small groups that Q-042 lets out stay closed, until Hari's signed event is on file (event 3506)
    f = describe.Found(page.res.used)
    if a.mode == "move":
        told, (more, files) = {"made_from": f"the development worlds of {a.index}"}, move(f, a.index)
    else:
        config = R.evidence([json.loads(Path(env["CONFIG"]).read_text())], env["CONFIG"], constructed)[0]
        if odd := sorted(config.keys() - {"stale", "attempts", "constructed"}):
            raise R.Refused(f"the configuration has {odd[0]}, which this program does not read")
        log = opened(a.ledger, a.runs, inputs, env["RUN_ID"], config, constructed, apart(a.ledger, inputs, config, constructed) if a.arm == "ppo" else ())
        mode, own = {"first": first, "versions": versions, "count": count, "shifts": shifts, "loop": loop}[a.mode], (a.arm,) if a.arm else ()
        more, files = mode(page, f, log, constructed, *own) or ({}, {})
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
