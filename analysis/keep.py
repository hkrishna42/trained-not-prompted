"""Protocol 4.2's keep rule as one function, judge(), which every tuning loop calls (T3.3a, T3.6, T4.4 and T4.6a; ledger event 3970), and 4.2's stop on
crashes. tests/test_keep.py was written first, and the interface stands in full at its top.

9.5's guard, which holds the final prompt against attempt 0, is another function, and no caller takes judge() for it: the guard asks for a gain above 0 and
for nothing else, without the second condition (4.2) and without hindsight's episodes. Nor does judge() know a hindsight that cannot be repaired (4.5) or
5.4's fallback, in which the bound has the oracle's place: the decision that records either changes this file (event 3972)."""
import math
from collections import Counter

import numpy as np

from analysis.confirm import above

PAIRED, SCORES = "paired", "three scores"
FORMS = {"heuristic": (PAIRED, SCORES), "pto": (PAIRED, SCORES), "pac-A": (PAIRED,), "pac-B": (PAIRED,), "ppo": (SCORES,),
         "llm-A": (0,), "llm-B": (0,), "llm-C": (0,)}  # 4.2's table: the forms that the threshold of each arm can have


def form_of(c):
    """Which of the table's forms a threshold has, or None."""
    if isinstance(c, list | tuple):
        return SCORES if len(c) == 3 and all(isinstance(x, int | float) and math.isfinite(x) for x in c) else None
    return PAIRED if c == PAIRED else 0 if type(c) in (int, float) and c == 0 else None


def placed(name, rows, pairs):
    """These rows in the order of the evaluator's pairs. They have to be on exactly those, each once."""
    have, want = (Counter(x) for x in ([(r["world_id"], r["eval_seed"]) for r in rows], pairs))
    if odd := sorted(p for p in have | want if (have[p], want[p]) != (1, 1)):
        raise ValueError(f"{name} has {have[odd[0]]} rows on the pair {odd[0]}, and the evaluator has that pair {want[odd[0]]} times (4.2)")
    of = {(r["world_id"], r["eval_seed"]): r for r in rows}
    return [of[p] for p in pairs]


def numbers(name, rows, field):
    if odd := [r for r in rows if not isinstance(r[field], int | float) or not math.isfinite(r[field])]:
        raise ValueError(f"{name} has no {field} on the pair {(odd[0]['world_id'], odd[0]['eval_seed'])} (5.1)")
    return np.array([r[field] for r in rows], float)


def hold(rows, c):
    """What the rows and the threshold have to be, so that 4.2 can be read off them. rows: {the argument of judge(): its rows}."""
    versions = {name: rows[name] for name in ("attempt", "kept") if name in rows}
    for name, own in versions.items():
        if len(runs := {r["run_id"] for r in own}) > 1:
            raise ValueError(f"{name} has rows of the runs {', '.join(sorted(runs))}, and an attempt is one run (4.2)")
    for field in ("arm", "train_seed"):
        if len(found := {str(r[field]) for own in versions.values() for r in own}) > 1:
            raise ValueError(f"{' and '.join(versions)} have the {field} {' and '.join(sorted(found))}, and 4.2 compares two versions of one arm (4.3)")
    for name in ("naive", "oracle", "hindsight"):
        if odd := {r["arm"] for r in rows[name]} - {name}:
            raise ValueError(f"the rows given as {name} are of {', '.join(sorted(odd))}")
    files = {(r["world_id"], r["world_sha256"]) for own in rows.values() for r in own}
    if odd := [world for world, n in Counter(world for world, _ in files).items() if n > 1]:
        raise ValueError(f"the episodes on {min(odd)} did not all play one world file")
    first = rows["attempt"][0]
    if first["arm"] not in FORMS:
        raise ValueError(f"4.2's table has no row for {first['arm']}")
    if form_of(c) not in FORMS[first["arm"]]:
        raise ValueError(f"c is {c!r}, and 4.2's table has for {first['arm']}: {' or '.join(map(str, FORMS[first['arm']]))}")
    if first["arm"] == "ppo" and first["train_seed"] != 0:
        raise ValueError(f"the train_seed of ppo is {first['train_seed']}, and a tuning attempt has 0 (4.3)")


def judge(attempt, kept, *, naive, oracle, hindsight, pairs, c):
    """4.2's verdict on an attempt against the version kept so far, or None for the first one. attempt, kept, naive, oracle, hindsight: rows of episodes.jsonl
    (5.1) on the evaluator's pairs [(world_id, eval_seed)]. c: 0, "paired" or three dev scores, as 4.2's table has it for the arm. It returns what a loop
    writes into its run's result.json, and raises ValueError where it would have to guess. The stops change nothing in the verdict: they ask for an audit."""
    pairs = [tuple(p) for p in pairs]
    given = {"attempt": attempt, "kept": kept, "naive": naive, "oracle": oracle, "hindsight": hindsight}
    rows = {name: placed(name, own, pairs) for name, own in given.items() if own is not None}
    hold(rows, c)
    profit, before = ({name: numbers(name, rows[name], field) for name in names if name in rows} for field, names in (
        ("profit", ("attempt", "kept", "naive", "oracle")), ("profit_before_tail", ("attempt", "kept"))))
    bound = numbers("hindsight", rows["hindsight"], "hindsight_bound")

    def beaten(name):  # the pairs on which this arm earned more than the hindsight bound (4.5)
        return [p for p, x, b in zip(pairs, profit[name], bound, strict=True) if above(x, b)]
    for name in ("naive", "oracle"):
        if over := beaten(name):
            raise ValueError(f"{name} earned more than the hindsight bound on the pair {over[0]}, a validity failure (4.5)")

    low, gap, wide = profit["naive"], profit["oracle"] - profit["naive"], bound - profit["naive"]
    some, n = gap > 0, int((gap > 0).sum())
    if not n:
        raise ValueError("no pair has D above 0, so there is no score (5.4)")
    if n == 1 and c != 0:
        raise ValueError("a single pair has D above 0, and one difference has no standard deviation (4.2)")
    m = threshold = mean_e = None
    refused_by = []
    if kept is not None:
        d, e = (((of["attempt"] - of["kept"]) / np.where(some, gap, 1))[some] for of in (profit, before))
        m, mean_e = float(d.mean()), float(e.mean())
        threshold = 0 if c == 0 else 2 * math.sqrt(d.var(ddof=1) / n + (0 if c == PAIRED else 2 * np.var(c, ddof=1)))
        refused_by = [name for name, ok in (("c", m > threshold), ("tail", mean_e > 0)) if not ok]
    gain, has = profit["attempt"] - low, wide > 0
    stops = {"above the bound": beaten("attempt"), "score above 1": (gain[some] / gap[some]).mean() > 1, "gain above 0.25": m is not None and m > 0.25,
             "NS_h above 0.95": (gain[has] / wide[has] > 0.95).any()}
    return {"m": m, "c": threshold, "mean_e": mean_e, "kept": not refused_by, "refused_by": refused_by,
            "undefined": [list(p) for p, ok in zip(pairs, some, strict=True) if not ok], "stops": [name for name, there in stops.items() if there]}


def crashed_out(reasons):
    """4.2's first stop: whether the last three attempts crashed for the same reason. reasons: one entry for each attempt so far, None if it was scored."""
    last = reasons[-3:]
    return len(last) == 3 and last[0] is not None and last[0] == last[1] == last[2]
