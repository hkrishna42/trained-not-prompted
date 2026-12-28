"""T2.10's program: on held-out days, where is simulated demand unlike the recorded sales? The definitions are
docs/review_responses/T2.10a-definitions.md ("1.6" and the like are its sections).

  ./h run exec --actor <you> --arm calibration --kind analysis --task T2.10 --inputs <T2.4's run>,<the count's run> -- \\
      uv run --locked --no-editable --group figures python -m analysis.realism.report \\
          <data folder> <T2.4's run folder> <world set> <the count's run folder> [--simulated]

The count is analysis/realism/rates.py's: how often such verdicts are right, on simulated sales. Its rates stand beside every row.
The paper's own report is an official run (protocol 7.1). The harness then asks for a --config too: name the count's, rates.json.
The worlds are known by the hashes in their index, so the run that wrote them is no input.
The program writes to $HARNESS_RUN_DIR. In git until Hari has answered Q-040 (section 5): result.json, claims.json and
tables/exploratory_*.csv, with the weekday rows by department and how many rows have each verdict. In blobs/, which git ignores:
- exploratory_realism.json: the opening sentence, and every row of both sides with its sentences and curves; .csv: the same rows
  as a table, "unlike" first; .pdf: the figure, drawn from the .json;
- items.json: what the selection fit gives each item and item-store.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

from analysis.calibration import fit, m5, model, recovery, rules
from analysis.realism import compare, rates, sides
from analysis.realism.sides import Refused, need

DEFINITIONS = fit.ROOT / "docs" / "review_responses" / "T2.10a-definitions.md"
LEDGER = fit.ROOT / "harness" / "ledger" / "events.jsonl"
OPEN = ("weekdays",)  # the comparisons whose rows may stand in git. The others wait for Q-040
CAPTION = ("Recorded sales and simulated demand at the six train-and-dev stores on the held-out days. (a) Share of selling days with at most x units, by volume group, numbered from the best sellers down. "
           "(b) Share of days without a sale, long runs without one left out. (c) Mean sales of a weekday over the average of the seven, Monday to Sunday. The intervals cover all seven at once. "
           "Whether a department is within the limit is judged with a margin for each weekday, which is never wider. (d) How much sales moved "
           "with the price, as a factor of what the simulator says, for items whose elasticity the data gave (drawn) and for those placed at an edge of their band (low, high). "
           "(e) Share of days above the count that simulated demand does not exceed with probability 0.95. ")
TITLES = dict(zip(compare.COMPARISONS, ("daily sales", "zero days", "weekday pattern", "price response", "high days"), strict=True))
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
NO_FLAG, NO_RESULT = "no flag (in-sample)", "no result"
VERDICTS = {"held_out": ("unlike", "within the limit", "not settled", NO_RESULT), "in_sample": ("unlike", NO_FLAG, NO_RESULT)}
SHOWN = 0.99          # section 5: a curve stops at the count that this share of the recorded selling days do not exceed
SAME_SCORE = 1e-9     # 1.2
ORIGIN = {True: "simulated", False: "fitted-M5"}  # T2.4's data_origin, by --simulated
COUNTED = {  # the count's rates: of which simulator, which of its numbers, and which end of their range speaks against the test
    "right_called_unlike": ("right", "count", "most"), "right_called_within": ("right", "within the limit", "fewest"),
    "twice_the_limit_called_unlike": ("twice the limit", "count", "fewest"), "the_limit_called_within": ("the limit", "count", "most")}
SAME_COUNTS = ("Daily sales, zero days and high days are read from the same counts of the same items, and one fault, such as a wrong k, can show in all three. "
               "Several rows that are unlike may therefore be one fault, and several that are within the limit are not separate confirmations.")


# ---------------------------------------------------------------- numbers as they are printed
def num(x, marks=(0.0,), digits: int = 3) -> str:
    """Rounded, with more digits where it would be printed like one of the marks although it is not that mark."""
    if x is None or math.isinf(x):
        return "no bound"
    while digits < 12 and any(x != m and f"{x:.{digits}f}" in (f"{m:.{digits}f}", f"-{m:.{digits}f}") for m in marks):
        digits += 1
    return f"{x + 0.0:.{digits}f}"


def marks_of(row) -> tuple:
    """What the numbers of a row are held against: no difference, and the limits."""
    limit = row["limit"]
    return (0.0, 1.0, *limit) if isinstance(limit, list) else (0.0, limit, -limit)


def where(name: str, at: int) -> str:
    """Which of its differences a row of 2.1 or 2.3 names."""
    return WEEKDAYS[at] if name == "weekdays" else f"at most {at} unit{'' if at == 1 else 's'}"


# ---------------------------------------------------------------- the sentences
def says(name: str, x: dict) -> list[str]:
    """What the report says of one held-out row, beside its verdict and numbers."""
    if x["verdict"] is None:
        return []
    added = {"within the limit": "A difference is there, and it is smaller than the limit.", "not settled": "A difference is there; whether it passes the limit is not settled."}
    out = [added[x["verdict"]]] if x["a_difference_is_there"] and x["verdict"] in added else []
    if "farthest" in x:
        out.append(f"The farthest that any difference reaches with its own margin: {num(x['farthest'], marks_of(x))} ({where(name, x['farthest_at'])}). That decides whether the row is within the limit.")
    if name == "daily_sales":
        r, s = (x["mean_units_a_day"][side] for side in ("recorded", "simulated"))
        two = lambda y: num(y, digits=2)
        out.append(f"Mean units a day: {two(r[compare.OVER_ALL])} recorded and {two(s[compare.OVER_ALL])} simulated over all days, {two(r[compare.AFTER])} and {two(s[compare.AFTER])} "
                   "after the rule. No limit was set for the level.")
    if name == "zero_days":
        if x["shown_by"]:
            out.append(f"The difference shows {' and '.join(x['shown_by'])}.")
        runs, more = x["share_in_long_runs"], x["over_all_days"]["estimate"]
        out.append(f"Of the recorded days {num(100 * runs['recorded'], digits=1)} percent stand in long runs without a sale, of the simulated days {num(100 * runs['simulated'], digits=1)} percent. "
                   "The data cannot say whether those were empty shelves or days without demand. If all were days without demand, the simulator has "
                   f"{num(100 * abs(more), digits=1)} points {'more' if more > 0 else 'fewer'} zero days than the data.")
    if name == "prices":
        out.append(f"Behind it stand {x['items_with_a_move']} items with a price move and {x['item_store_weeks_off_the_reference']} item-store-weeks off the reference price.")
        low, high = (-math.inf if x["low"] is None else x["low"]), (math.inf if x["high"] is None else x["high"])
        if low <= 0 and high >= 1:
            out.append("On these days, sales do not tell the simulator's price response from none at all.")
        if x["verdict"] == "within the limit":
            f, lo, hi = (num(x[key], digits=2) for key in ("estimate", "low", "high"))
            out.append(f"On held-out days, sales moved with the price about as the simulator has it (factor {f}, {lo} to {hi}; the limits are {x['limit'][0]:.2f} and {x['limit'][1]:.2f}). "
                       "Prices were not set at random, so this is an association that lasted, not an effect of price.")
    if name == "high_days" and x["a_difference_is_there"]:
        out.append("The simulator's tail is too light, which makes the store easier for every arm." if x["estimate"] < 0 else
                   "The simulator's tail is too heavy, which makes the store harder for every arm. It can never be more than twice the limit away, since no share is below zero.")
    return out


def opening(rows) -> list[str]:
    """1.6: the sentence that the report opens with, one more if some rows have no result, and what the rows have in common."""
    of = lambda verdict: [f"{TITLES[r['comparison']]}, {r['row']}" for r in rows if r["held_out"]["verdict"] == verdict]
    unlike, within, unsettled = of("unlike"), of("within the limit"), of("not settled")
    out = [(f"On held-out days the simulated demand is unlike the recorded sales in {len(unlike)} of {len(unlike) + len(within) + len(unsettled)} comparisons{': ' if unlike else ''}{'; '.join(unlike)}. "
           f"In {len(within)} the difference is within a limit set beforehand, and in {len(unsettled)} that is not settled. "
           "The same days also chose the model, the comparison with the worlds is in-sample, and no test store was compared.")]
    if none := [f"{TITLES[r['comparison']]}, {r['row']} ({r['held_out']['why_none']})" for r in rows if r["held_out"]["verdict"] is None]:
        out.append(f"Of the {len(rows)} comparisons set beforehand, {len(none)} {'has' if len(none) == 1 else 'have'} no result: {'; '.join(none)}. That says nothing for or against the simulator.")
    return [*out, SAME_COUNTS]


def beside(n: int) -> list[str]:
    """What the report says whatever its comparisons find (1.6, 3, 1.6 again and 1.4)."""
    return [SAME_COUNTS,
            "The comparisons below use the same days and the same fit. They look at the same evidence from another side and are not further evidence. The in-sample side is a third look at these days.",
            f"{n} comparisons were set beforehand on the held-out days, and the same {n} in-sample. No verdict is adjusted for their number.",
            "The limits are judgements that were made before any data were seen.",
            "No comparison isolates event days. A fault there can stay unseen, and the simulator then looks more like the data than it is."]


def first_fit(run: str) -> tuple[str, str]:
    """The first run that fitted the recorded sales, and the commit of its code. The one that the report reads may repeat it."""
    starts = [e["data"] for e in map(json.loads, LEDGER.read_text().split("\n")[:-1]) if e["type"] == "run_start"]
    fits = [x for x in starts if "analysis.calibration.fit" in x["cmd"] and "--simulated" not in x["cmd"]]
    need(run in [x["run_id"] for x in fits], f"by the ledger, {run} is no fit of recorded sales")
    return fits[0]["run_id"], fits[0]["commit"]


def fixed_before(commit: str, run: str) -> bool:
    """Whether the last change of the definitions was in the code that a run was made from. run: that code's commit."""
    code = subprocess.run(["git", "merge-base", "--is-ancestor", commit, run], cwd=fit.ROOT, capture_output=True, check=False).returncode
    need(code in (0, 1), f"{commit} or {run} is not in this repository")
    return code == 0


def caption_of(simulated: bool, commit: str, run: str, before: bool) -> str:
    return (f"{CAPTION}Exploratory (protocol 1). {'Simulated sales stand in the place of the recorded ones. ' if simulated else ''}"
            f"The definitions ({DEFINITIONS.name}, commit {commit}) were {'fixed before' if before else 'last changed after'} these sales were first fitted ({run}).")


# ---------------------------------------------------------------- 4: how often such verdicts are right
def counted(folder: Path) -> dict:
    """The count, for result.json and for the rows (`lines`). Refused unless it is whole and was made with the present code."""
    x, now = json.loads((folder / "result.json").read_text()), fit.code_version()
    need(x["count"] == rates.WHOLE, f"{folder.name} is not the whole count")
    need(x["code"]["calibration"]["tree"] == now["tree"], f"{folder.name} was made with another version of the fitting code")
    for name in ("compare.py", "sides.py"):
        need(x["code"]["realism"][name] == fit.sha256(Path(__file__).parent / name), f"{folder.name} was made with another {name}")
    then = x["code"]["calibration"]["rests_on"]
    return {"run": folder.name, **{k: x["metrics"][k] for k in ("marks", "hold", "missed", "not_tested")}, **{k: x[k] for k in ("kinds", "sets_of_each_kind", "sets_without_a_fit", "config")},
            "changed_since": [name for name, sha in now["rests_on"].items() if then.get(name) != sha], "ends": ends(x["rates"]), "weekdays": ends(weekday_rows(x["rates"])),
            "any_row_at_all": any_row(x["rates"]), "slowest_tail_found": {r["kind"]: f"{r['count']} of {r['sets']}" for r in slowest_tail(x["rates"]) if r["mark"] != "not tested"},
            "says": told(x, folder.name), "lines": [r for r in x["rates"] if r["mark"]]}


def named(r: dict) -> str:
    return (f"{TITLES[r['comparison']]}, {r['row']}" if r["comparison"] else r["row"]) + (f", {r['fault']}" if r["fault"] else "") + f" ({r['kind']})"


def ends(lines) -> dict:
    """The lowest and the highest of the count's rates over those of these rows that were tested."""
    out = {}
    for column, (simulator, key, worst) in COUNTED.items():
        low, *_, high = sorted((r for r in lines if r["mark"] in ("holds", "missed") and r["simulator"] == simulator and r["comparison"]), key=lambda r: r[key] / r["sets"])
        out[column] = {"from": f"{low[key]} of {low['sets']}", "to": f"{high[key]} of {high['sets']}", "worst": worst, "in": named(high if worst == "most" else low)}
    return out


def any_row(lines) -> dict[str, str]:
    """By kind of set, in how many a right simulator was called unlike in any row at all."""
    return {r["kind"]: f"{r['count']} of {r['sets']}" for r in lines if r["mark"] and r["row"] == rates.ANY}


def weekday_rows(lines) -> list[dict]:
    return [r for r in lines if r["comparison"] == "weekdays"]


def slowest_tail(lines) -> list[dict]:
    """For each kind of set, the mark for a tail too light by twice the limit in the slowest group (4)."""
    return [r for r in lines if r["mark"] and (r["comparison"], r["row"], r["fault"], r["simulator"]) == ("high_days", f"volume group {m5.STRATA}", "tail too light", "twice the limit")]


def between(e: dict) -> str:
    """Both ends in a sentence: 3 to 40 of 200, 61 of 198 to 140 of 200, or 200 of 200 where they are the same."""
    low, high = (e[end].split(" of ") for end in ("from", "to"))
    return e["to"] if low == high else f"{low[0] if low[1] == high[1] else e['from']} to {e['to']}"


def confirmed(lines) -> str:
    """What stands with the weekday rows (2.3): how often the count confirmed a right simulator there, and found a wrong one."""
    e = ends(weekday_rows(lines))
    unlike = list(dict.fromkeys(e["right_called_unlike"][end].split(" of ")[0] for end in ("from", "to")))
    others = "not settled in nearly all others" if unlike == ["0"] else f"otherwise not settled, or unlike ({' to '.join(unlike)})"
    return (f"In tests on simulated sales, a right simulator was called within the limit in {between(e['right_called_within'])} sets in these rows, and {others}. "
            f"Not settled is therefore no sign of a fault here. A fault of twice the limit was called unlike in {between(e['twice_the_limit_called_unlike'])}.")


def told(x: dict, run: str) -> list[str]:
    """What the count says, in its own numbers: a pass allows more than the target, so no sentence claims the target."""
    marks, found = [r for r in x["rates"] if r["mark"]], ends(x["rates"])
    many = lambda r: f"{r['count']} of {r['sets']}"
    which = lambda r: f"{named(r)}, {'a right simulator' if r['simulator'] == 'right' else 'wrong by ' + r['simulator']}"
    span = lambda column: "in {from} to {to} sets, the {worst} in {in}.".format(**found[column])
    missed, untested = ([r for r in marks if r["mark"] == mark] for mark in ("missed", "not tested"))
    unfitted, verb = len(x["sets_without_a_fit"]), lambda n: "was" if n == 1 else "were"
    out = [f"How often such verdicts are right was counted on simulated sales whose truth is known, {x['sets_of_each_kind']} sets of each of {len(x['kinds'])} kinds ({run})."
           + (f" In {unfitted} of them the fit did not converge, so they have no result in any row." if unfitted else ""),
           f"Row by row, a right simulator was called unlike the data {span('right_called_unlike')} In any row at all that happened in "
           + ", ".join(f"{n} ({kind})" for kind, n in any_row(marks).items())
           + f". It was called within the limit {span('right_called_within')} Where that is rare, a right simulator is mostly called not settled.",
           f"One that is wrong by twice the limit was called unlike {span('twice_the_limit_called_unlike')}",
           f"One that is wrong by exactly the limit was called within the limit {span('the_limit_called_within')}",
           f"Of the {len(marks)} marks written down before the count, "
           + (f"{len(missed)} {verb(len(missed))} missed: " + "; ".join(f"{which(r)}: {many(r)}, where {r['fails_at']} or {'fewer' if r['simulator'] == 'twice the limit' else 'more'} is a miss" for r in missed) if missed else "none was missed")
           + f". A mark is missed only at a count that a rate exactly at its target would give with a probability below {x['a_mark_fails_on_a_count_less_likely_than']}, so one that holds does not show that the rate is at its target."]
    if untested:
        out.append(f"{len(untested)} of them {verb(len(untested))} not tested, because fewer than {x['least_sets']} sets have a result there: " + "; ".join(f"{which(r)}: {r['sets']} sets" for r in untested) + ".")
    slowest = slowest_tail(marks)
    tested, none = ([r for r in slowest if (r["mark"] == "not tested") == no] for no in (False, True))
    kinds = lambda rows: f"kind{'s' * (len(rows) > 1)} {' and '.join(r['kind'] for r in rows)}"
    if none and tested:
        out.append(f"In the slowest group a tail too light by twice the limit could be tested only in the simulated sets of the {kinds(tested)}, where it was found in {' and '.join(map(many, tested))}. "
                   f"In the {kinds(none)} too few sets can have such a tail, whatever the value of k, so it was not tested there.")
    elif none:
        out.append("In the slowest group no test shows that a tail too light by twice the limit would be found, because no value of k makes it that light.")
    return out


def rates_of(lines, comparison: str, row: str) -> dict[str, str]:
    """The count's rates of one row, as the table prints them."""
    out = {}
    for column, (simulator, key, _) in COUNTED.items():
        by_fault = {}
        for r in lines:
            if (r["comparison"], r["row"], r["simulator"]) == (comparison, row, simulator):
                by_fault.setdefault(r["fault"], []).append(f"{r['kind']} {r[key]} of {r['sets']}" + (f" ({r['mark']})" if key == "count" and r["mark"] != "holds" else ""))
        out[column] = "; ".join((f"{fault}: " if fault else "") + ", ".join(found) for fault, found in by_fault.items())
    return out


# ---------------------------------------------------------------- the rows
def shown(x):
    """For a JSON file: no infinite number, and a curve only as far as it is shown."""
    if isinstance(x, dict):
        if x.keys() == {"recorded", "simulated"} and isinstance(x["recorded"], list) and len(x["recorded"]) > 7:
            end = 1 + next(n for n, share in enumerate(x["recorded"]) if share >= SHOWN)
            return {k: v[:end] for k, v in x.items()}
        return {k: shown(v) for k, v in x.items()}
    return None if isinstance(x, float) and math.isinf(x) else x


def joined(held, worlds, lines) -> list[dict]:
    """One row for each comparison: the held-out side with its sentences and how often such a verdict was right, and the
    in-sample side, which can be called unlike the data and nothing else (1.2)."""
    out = []
    for a, b in zip(held, worlds, strict=True):
        name, a, b = a["comparison"], *({k: v for k, v in shown(x).items() if k not in ("comparison", "row")} for x in (a, b))
        if b["verdict"] is not None:
            b = {k: v for k, v in b.items() if k not in ("a_difference_is_there", "shown_by", "farthest", "farthest_at")} | {"verdict": "unlike" if b["verdict"] == "unlike" else NO_FLAG}
        row = held[len(out)]["row"]
        with_the_count = [confirmed(lines)] if name == "weekdays" and a["verdict"] else []
        out.append({"comparison": name, "row": row, "held_out": {**a, "says": says(name, a) + with_the_count}, "counted": rates_of(lines, name, row) if a["verdict"] else {}, "in_sample": b})
    return out


def cells(name: str, x: dict) -> dict:
    """One side of a row as text."""
    out = {"verdict": x["verdict"] or NO_RESULT, "items": str(x["items"])}
    if x["verdict"] is None:
        return out
    marks, main = marks_of(x), x.get("after_the_rule", x)
    out |= {k: num(main[k], marks) for k in ("recorded", "simulated", "low", "high") if k in main} | {"difference_or_factor": num(main["estimate"], marks)}
    out["limit"] = " to ".join(num(v) for v in x["limit"]) if isinstance(x["limit"], list) else num(x["limit"])
    if "farthest" in x:
        out |= {"farthest": num(x["farthest"], marks), "farthest_at": where(name, x["farthest_at"])}
    if "over_all_days" in x:
        out |= {f"{k}_over_all_days": num(x["over_all_days"][key], marks) for k, key in (("difference", "estimate"), ("low", "low"), ("high", "high"))}
    return out


SIDE = ("verdict", "items", "recorded", "simulated", "difference_or_factor", "low", "high", "farthest", "farthest_at", "limit", "difference_over_all_days", "low_over_all_days", "high_over_all_days")
COLUMNS = ("comparison", "row", *SIDE, *COUNTED, *(f"in_sample_{k}" for k in SIDE if not k.startswith("farthest")), "says")


def table(path: Path, rows) -> None:
    """A line for each row, those that are unlike first."""
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, restval="")
        w.writeheader()
        for r in sorted(rows, key=lambda r: r["held_out"]["verdict"] != "unlike"):
            x = r["held_out"]
            text = " ".join(x["says"]) if x["verdict"] else f"No result: {x['why_none']}."
            w.writerow({"comparison": TITLES[r["comparison"]], "row": r["row"], **cells(r["comparison"], x), **r["counted"],
                        **{f"in_sample_{k}": v for k, v in cells(r["comparison"], r["in_sample"]).items()}, "says": text})


def claims_of(result: dict) -> dict[str, str]:
    """The numbers that a text may cite, as it prints them."""
    out, c = {k: str(v) for k, v in result["metrics"].items()}, result["counted"]
    out |= {f"count_{k}": str(c[k]) for k in ("sets_of_each_kind", "marks", "missed", "not_tested")} | {f"count_any_row_at_all_{kind}": n for kind, n in c["any_row_at_all"].items()}
    out |= {f"count_{column}_{end}": e[end] for column, e in c["ends"].items() for end in ("from", "to")}
    out |= {f"count_weekdays_{column}_{end}": c["weekdays"][column][end] for column in ("right_called_within", "right_called_unlike", "twice_the_limit_called_unlike") for end in ("from", "to")}
    out |= {f"count_slowest_tail_found_{kind}": n for kind, n in c["slowest_tail_found"].items()}
    for r in result["weekdays"]:
        if r["held_out"]["verdict"]:
            x, name = cells("weekdays", r["held_out"]), f"weekdays_{r['row']}"
            out |= {f"{name}_difference": x["difference_or_factor"], f"{name}_interval": f"{x['low']} to {x['high']}", f"{name}_weekday": WEEKDAYS[r["held_out"]["at"]],
                    f"{name}_farthest": x["farthest"], f"{name}_farthest_weekday": x["farthest_at"],
                    f"{name}_recorded": x["recorded"], f"{name}_simulated": x["simulated"], f"{name}_verdict": x["verdict"]}
    return out


# ---------------------------------------------------------------- the run
def run(folder: Path, fit_folder: Path, worlds: Path, count_folder: Path, out: Path, simulated: bool) -> None:
    code, bounds, commit, count = sides.code_version(), sides.bounds_on_k(), recovery.last_commit(DEFINITIONS), counted(count_folder)
    lines, parameters = count.pop("lines"), fit_folder / "blobs" / "parameters.json"
    theirs, table_of = (json.loads(f.read_text()) for f in (fit_folder / "result.json", parameters))
    need(theirs["data_origin"] == ORIGIN[simulated], f"the fit's data_origin is {theirs['data_origin']}, and --simulated {'is' if simulated else 'is not'} given")
    first_run, made_from = (fit_folder.name, theirs["code"]["commit"]) if simulated else first_fit(fit_folder.name)
    before = fixed_before(commit, made_from)
    files = m5.Files(folder, simulated)
    names = [m5.CALENDAR, m5.SALES, m5.PRICES] + [m5.NOTE] * simulated
    hashes = {name: fit.sha256(folder / name) for name in names}
    need(all(theirs["inputs"]["sha256"].get(name) == h for name, h in hashes.items()), "these are not the files that T2.4's run hashed")
    stores, win = m5.split_stores(files.states)["train_dev"], m5.windows(files.T)
    need(theirs["stores"]["train_dev"] == stores, "the train-and-dev stores are not those of T2.4's run")
    first, last = win["dev"]

    skus, rows_of = table_of["fitted"]["skus"], {r["id"]: r for r in table_of["parameters"]}
    cap = float(rows_of["P25"].get("default", rows_of["P25"].get("spec_default")))
    items, depts, volume = ([x[k] for x in skus] for k in ("item", "dept", "volume_group"))
    in_worlds = sides.read_worlds(worlds, parameters, stores, first)
    sales = sides.read(files, items, depts, stores, win["last_fit_day"], last)
    bands = {x["item"]: rules.band_of(x["shelf_class"], table_of["classification_band"]) for x in skus}
    held = sides.held_out(sales, model.Spec(**theirs["selected"]["spec"]), bands, cap)
    need(held.days == theirs["holdout_checks"]["days"] and abs(held.score - theirs["selected"]["score"]) <= SAME_SCORE,
         "the selection fit made again does not give T2.4's score on T2.4's number of days")

    record = sides.record(sales)
    rows = joined(*(compare.compare(record, side, sides.groups(volume, depts, sources, len(stores))) for side, sources in (
        (held.side, [x["source"] for x in held.items]), (sides.in_sample(sales, in_worlds, cap), [x["source"] for x in skus]))), lines)
    counts = {side: {v: Counter(r[side]["verdict"] or NO_RESULT for r in rows)[v] for v in verdicts} for side, verdicts in VERDICTS.items()}
    ours, lags = counts["held_out"], theirs["holdout_checks"]["residual_autocorrelation"]
    result = {
        "metrics": {"comparisons": len(rows) - ours[NO_RESULT], "unlike": ours["unlike"], "within_the_limit": ours["within the limit"], "not_settled": ours["not settled"], "no_result": ours[NO_RESULT],
                    "in_sample_unlike": counts["in_sample"]["unlike"], "in_sample_no_flag": counts["in_sample"][NO_FLAG], "in_sample_no_result": counts["in_sample"][NO_RESULT]},
        "data_origin": theirs["data_origin"],
        "note": "The input was simulated sales, so nothing here is a result about M5." if simulated else "The rows by volume group and by elasticity source are in blobs/ until Hari has answered Q-040.",
        "definitions": {"path": str(DEFINITIONS.relative_to(fit.ROOT)), "commit": commit, "sha256": fit.sha256(DEFINITIONS), "first_fit": first_run, "fixed_before_the_first_fit": before},
        "caption": caption_of(simulated, commit, first_run, before),
        "what_the_fit_had_already_shown_on_these_days": {"run": fit_folder.name, "holdout_checks": theirs["holdout_checks"], "item_stores_below_the_floor_on_k": theirs["dispersion_limits"]["holdout"]},
        "beside_the_comparisons": beside(len(rows)), "counted": count,
        "verdicts": counts, **{name: [r for r in rows if r["comparison"] == name] for name in OPEN},
        "interval": "Except for the price response, an interval speaks for these items, in weeks like these. The autocorrelation of the fit's residuals on these days is "
                    f"{num(lags['7'])} at 7 days and {num(lags['28'])} at 28 days ({fit_folder.name}).",
        "bounds_on_k": bounds, "cap_on_the_price_lift": cap, "days": [first, last], "selection_fit": {"days": held.days, "score": held.score},
        "inputs": {"folder": fit.shown(folder), "sha256": hashes, "fit": fit_folder.name, "count": count_folder.name, "parameters_sha256": fit.sha256(parameters), "worlds_index_sha256": fit.sha256(worlds / "index.json"),
                   "worlds": [w.raw["world_id"] for w in in_worlds]},
        "reads": [{k: r[k] for k in ("purpose", "table", "stores", "first_day", "last_day")} for r in files.reads],
        "code": code}

    closed, tables, n = out / "blobs", out / "tables", len(stores)
    for d in (closed, tables):
        d.mkdir(parents=True, exist_ok=True)
    write = lambda path, x: path.write_text(json.dumps(x, indent=1, allow_nan=False) + "\n")
    write(closed / "exploratory_realism.json", {"data_origin": theirs["data_origin"], "caption": result["caption"], "opens_with": opening(rows), "rows": rows})
    write(closed / "items.json", {"items": [{**x, "volume_group": g, "source_in_the_worlds": s["source"]} for x, g, s in zip(held.items, volume, skus, strict=True)],
                                  "item_stores": [{"item": i, "store": s, "k_hat": float(held.k_hat[a * n + b])} for a, i in enumerate(items) for b, s in enumerate(stores)]})
    table(closed / "exploratory_realism.csv", rows)
    for name in OPEN:
        table(tables / f"exploratory_{name}.csv", result[name])
    with open(tables / "exploratory_verdicts.csv", "w", newline="") as f:
        csv.writer(f).writerows([("side", "verdict", "rows"), *((side, v, c) for side, found in counts.items() for v, c in found.items())])
    write(out / "claims.json", claims_of(result))
    write(out / "result.json", result)


def main(argv=None) -> None:
    from analysis.realism import (
        figure,  # first of all, since matplotlib is in a dependency group of its own (D-0319)
    )
    p = argparse.ArgumentParser(prog="python -m analysis.realism.report", description="Where is simulated demand unlike the recorded sales?")
    p.add_argument("folder", help="the folder that holds the calendar, sales and price files; there is no default")
    p.add_argument("fit", help="the run folder of T2.4's fit")
    p.add_argument("worlds", help="the folder of the set that scripts/worlds.py wrote from that run")
    p.add_argument("count", help="the run folder of analysis.realism.rates: how often such verdicts are right")
    p.add_argument("--simulated", action="store_true", help="the folder holds simulated sales, which are refused without this flag")
    a = p.parse_args(argv)
    try:
        need(os.environ.get("HARNESS_RUN_KIND") in ("analysis", "official"), "start this with ./h run exec --kind analysis, or official for the paper's own")
        for whose, folder in (("T2.4's", a.fit), ("the count's", a.count)):
            need(Path(folder).name in os.environ.get("HARNESS_INPUTS", "").split(","), f"{whose} run is not among this run's --inputs")
        out = Path(os.environ["HARNESS_RUN_DIR"])
        run(*map(Path, (a.folder, a.fit, a.worlds, a.count)), out, a.simulated)
    except Refused as e:
        sys.exit(f"refused: {e}")
    figure.draw(out / "blobs" / "exploratory_realism.json", out / "blobs" / "exploratory_realism.pdf")


if __name__ == "__main__":
    main()
