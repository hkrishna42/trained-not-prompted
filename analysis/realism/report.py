"""T2.10's program: on held-out days, where is simulated demand unlike the recorded sales? The definitions are
docs/review_responses/T2.10a-definitions.md ("1.6" and the like are its sections).

  ./h run exec --actor <you> --arm calibration --kind analysis --task T2.10 --inputs <T2.4's run>,<the count's run> -- \\
      env -u UV_WORKING_DIR -u UV_PROJECT PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH= \\
          uv run --locked --no-editable --group figures python -m analysis.realism.report \\
          <data folder> <T2.4's run folder> <world set> <the count's run folder> [--simulated]

With that empty folder no compiled file of older code can be in force (D-0382). With the two empty names, and without the two that
would send uv to another folder, nothing that the shell sets puts other code in the place of ours (D-0407, D-0414).
The count is analysis/realism/rates.py's: how often such verdicts are right, on simulated sales. Its rates stand beside every row.
The paper's own report is an official run (protocol 7.1). The harness then asks for a --config too: name the count's, rates.json.
Both runs have to be in the ledger, with the files that it has. The worlds are known by the hashes in their index, so the run that
wrote them is no input. The program prints nothing and writes to $HARNESS_RUN_DIR (section 5):
- open: result.json, claims.json, tables/exploratory_realism.csv, tables/exploratory_verdicts.csv and
  figures/exploratory_realism.pdf, drawn from result.json. They have the rows with at least ten items behind them and the weekday
  rows, with the digits that are printed and without the numbers that rest on days of fewer than five items. Those of a run on
  recorded sales reach git only after Hari's signature (event 3533);
- closed, in blobs/, which git ignores: exploratory_realism.json has every row of both sides with all its digits and whole curves,
  and items.json what the selection fit gives each item and item-store.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

from analysis.calibration import fit, m5, model, recovery, rules
from analysis.realism import compare, rates, sides
from analysis.realism.sides import Refused, need

DEFINITIONS = fit.ROOT / "docs" / "review_responses" / "T2.10a-definitions.md"
LEDGER = fit.ROOT / "harness" / "ledger" / "events.jsonl"
FIT, COUNT = "analysis.calibration.fit", "analysis.realism.rates"  # the programs behind the two runs that are read
TEN = 10              # 5: the items that a row needs behind it to be printed, but for the weekday rows
CAPTION = ("Recorded sales and simulated demand at the six train-and-dev stores on the held-out days. (a) Share of selling days with at most x units, by volume group, numbered from the best sellers down. "
           "A curve has a step only at counts so far apart that at least five items have a day with a sale between two of them. "
           "(b) Share of days without a sale, long runs without one left out. (c) Mean sales of a weekday over the average of the seven, Monday to Sunday. The intervals cover all seven at once. "
           "Whether a department is within the limit is judged with a margin for each weekday, which is never wider. (d) How much sales moved "
           "with the price, as a factor of what the simulator says, for items whose elasticity the data gave (drawn) and for those placed at an edge of their band (low, high). In-sample only its verdict is given, so it has no marker. "
           "(e) Share of days above the count that the held-out side's demand does not exceed with probability 0.95. "
           "Rows by volume group and by source with fewer than ten items behind them are not printed, and neither are numbers that rest on days of fewer than five items. ")
TITLES = dict(zip(compare.COMPARISONS, ("daily sales", "zero days", "weekday pattern", "price response", "high days"), strict=True))
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
NO_FLAG, NO_RESULT, NOT_PRINTED, WITHHELD = "no flag (in-sample)", "no result", "not printed", "withheld"
VERDICTS = {"held_out": ("unlike", "within the limit", "not settled", NO_RESULT), "in_sample": ("unlike", NO_FLAG, NO_RESULT)}
SHOWN = 0.99          # section 5: a curve stops at the count that this share of the recorded selling days do not exceed
SAME_SCORE = 1e-9     # 1.2
NAMED_FROM = 0.1      # 4: from this own error on, in limits, the calibration is named as a cause
RUN, LONE, SALE = "a day in a long run without a sale", "a zero day outside long runs", "a day with a sale"
RESTS_ON = {  # 5: the kinds of day that a row's own recorded numbers count. compare.FEW items must have a day of each, or the numbers are withheld
    "daily_sales": (SALE,), "zero_days": (LONE, SALE), "weekdays": ("a day with a sale on one of the weekdays",), "high_days": ("a high day", "a day that is not high"), "prices": ()}
NUMBERS, LOOK, MEAN, MEANS = "the numbers of this row", "the look over all days", "the mean units over all days", "the mean units a day"  # 5: what can be withheld
ANOTHER = "another group's days in long runs could be worked out with this group's"
LOST = "the days that fewer than five items lose to their price could be worked out with this group's"
DECIDES = {"held_out": "The withheld look decides this verdict.", "in_sample": "In-sample the withheld look decides the verdict."}  # 5: where the printed look alone would give another
ORIGIN = {True: "simulated", False: "fitted-M5"}  # T2.4's data_origin, by --simulated
EDGES = ("set at the low edge", "set at the high edge")  # 1.6: rows of 2.4 in which the right simulator is off by design
COUNTED = {  # the count's rates: of which simulator, with which values, what is counted, and which end of their range speaks against the test
    "right_fitted_called_unlike": ("right", "fitted", "unlike", "most"), "right_fitted_called_within": ("right", "fitted", "within the limit", "fewest"),
    "right_fitted_not_settled": ("right", "fitted", "not settled", "most"), "right_fitted_shows_a_difference": ("right", "fitted", rates.THERE, "most"),
    "right_true_values_shows_a_difference": ("right", "true", rates.THERE, "most"), "right_fitted_weeks_hang_together": ("right", "fitted", rates.LINKED, "most"),
    "twice_the_limit_fitted_called_unlike": ("twice the limit", "fitted", "unlike", "fewest"), "the_limit_true_values_called_within": ("the limit", "true", "within the limit", "most"),
    "the_limit_fitted_called_within": ("the limit", "fitted", "within the limit", "most"), "the_limit_fitted_not_settled": ("the limit", "fitted", "not settled", "most"),
    "the_limit_fitted_called_unlike": ("the limit", "fitted", "unlike", "fewest")}
CONFIRMED = ("right_fitted_called_within", "right_fitted_not_settled", "right_fitted_called_unlike", "the_limit_fitted_called_within", "the_limit_fitted_not_settled", "the_limit_fitted_called_unlike",
             "twice_the_limit_fitted_called_unlike")  # 2.3: those in the sentence with the weekday rows
SAME_COUNTS = ("Daily sales, zero days and high days are read from the same counts of the same items, and one fault, such as a wrong k, can show in all three. "
               "Several rows that are unlike may therefore be one fault, and several that are within the limit are not separate confirmations.")
LEANS = [dict(zip(("rate", "if sales hang together from week to week", "because the model was chosen on these days"), x, strict=True)) for x in (  # 4: for which sales the rates hold
    ("right simulator: unlike, in a row or in any; a difference is there", "higher than counted", "lower than counted"), ("right simulator: within the limit", "lower", "higher"),
    ("wrong by twice the limit: unlike", "lower", "lower"), ("wrong by exactly the limit: within the limit", "higher", "higher"))]
ON_RECORDED_SALES = (
    "On recorded sales these rates may lie elsewhere. If sales hang together from week to week: a right simulator is unlike or shows a difference more often, and is within the limit less often; a wrong one is found less often and passes more often. "
    "Because the model was chosen on these days: a right one is unlike or shows a difference less often, and is within the limit more often; a wrong one is found less often and passes more often.")
STOPPED = "An earlier count, R-20261228-094231-6176fa, stopped on an error of its program before the first fit, so it has no rate. This one has new seeds (D-0405)."
LEAN = (
    ("The simulated days are independent, no shock is common to a store, and the fit was given the true form of the model. Recorded sales may hang together from week to week, which resampling single weeks does not carry, "
     "and their model was chosen among 24 on these same days."),
    ON_RECORDED_SALES,
    ("In the price response the first of the two matters less, since the margin over items carries the links within an item. For recorded sales none of the 24 may have the true form, and nobody can say which way that moves the rates. "
     "How large any of this is, nobody knows either."),
    "These are rates of the held-out side. None were counted for the in-sample side. No planted fault is a tail that is too heavy, so nothing counted says how often one would be found.")


# ---------------------------------------------------------------- numbers as they are printed
def num(x, marks=(0.0,), digits: int = 3) -> str:
    """Rounded, with more digits where it would be printed like one of the marks although it is not that mark."""
    if x is None or math.isinf(x):
        return "no bound"
    first = digits  # a mark is printed with these
    while digits < 12 and any(x != m and float(f"{x:.{digits}f}") in (float(f"{m:.{digits}f}"), float(f"{m:.{first}f}")) for m in marks):
        digits += 1
    return f"{x + 0.0:.{digits}f}"


def short(x, marks=(0.0,), digits: int = 3) -> float | None:
    """The number as it is printed. The open files have no other digits (5)."""
    return None if x is None else float(num(x, marks, digits))


def padded(x) -> str:
    """An open number as text again."""
    text = "no bound" if x is None else f"{Decimal(repr(x)):f}"
    return f"{x:.3f}" if x is not None and len(text.split(".")[1]) < 3 else text


def marks_of(row) -> tuple:
    """What the numbers of a row are held against: no difference, and the limits."""
    limit = row["limit"]
    return (0.0, 1.0, *limit) if isinstance(limit, list) else (0.0, limit, -limit)


def where(name: str, at: int) -> str:
    """Which of its differences a row of 2.1 or 2.3 names."""
    return WEEKDAYS[at] if name == "weekdays" else f"at most {at} unit{'' if at == 1 else 's'}"


# ---------------------------------------------------------------- the sentences
def the_withheld_look_decides(x: dict) -> bool:
    """Whether the look that one side of a zero-day row prints would alone give another verdict than both looks do (5). In-sample
    only "unlike" is a verdict."""
    if LOOK not in x["withheld"]:
        return False
    look, limit = x["after_the_rule"], x["limit"]
    alone, _ = compare.judge(look["estimate"], look["margin"], (-limit, limit))
    return x["verdict"] not in (alone, NO_FLAG)


def says(name: str, x: dict) -> list[str]:
    """What the report says of one held-out row, beside its verdict and numbers. x["withheld"]: withheld()'s, none of which it says."""
    if x["verdict"] is None:
        return []
    gone = x["withheld"]
    added = {"within the limit": "A difference is there, and it is smaller than the limit.", "not settled": "A difference is there; whether it passes the limit is not settled."}
    out = [added[x["verdict"]]] if x["a_difference_is_there"] and x["verdict"] in added else []
    if "farthest" in x and NUMBERS not in gone:
        out.append(f"The farthest that any difference reaches with its own margin: {num(x['farthest'], marks_of(x))} ({where(name, x['farthest_at'])}). That decides whether the row is within the limit.")
    if name == "daily_sales" and not gone.keys() & {NUMBERS, MEANS}:
        r, s = (x["mean_units_a_day"][side] for side in ("recorded", "simulated"))
        two = lambda y: num(y, digits=2)
        out.append((f"Mean units a day after the rule: {two(r[compare.AFTER])} recorded and {two(s[compare.AFTER])} simulated." if MEAN in gone else
                    f"Mean units a day: {two(r[compare.OVER_ALL])} recorded and {two(s[compare.OVER_ALL])} simulated over all days, {two(r[compare.AFTER])} and {two(s[compare.AFTER])} after the rule.")
                   + " No limit was set for the level.")
    if name == "zero_days" and x["shown_by"]:
        out.append(f"The difference shows {' and '.join(x['shown_by'])}.")
    if name == "zero_days" and not gone:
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
    for what, why in gone.items():
        out.append(f"{what[0].upper()}{what[1:]} {'is' if what == LOOK else 'are'} withheld, because {why}." + " The verdict rests on both looks all the same." * (what == LOOK))
    return out + [DECIDES["held_out"]] * the_withheld_look_decides(x)


def opening(rows, days: str) -> list[str]:
    """1.6: the sentences that the report opens with. rows: all of them. Those that may not be printed are in the numbers and in no
    list. days: what 1.4 leaves out."""
    title, closed = lambda r: f"{TITLES[r['comparison']]}, {r['row']}", [r for r in rows if why_closed(r["comparison"], r["held_out"])]
    of = lambda verdict: [r for r in rows if r["held_out"]["verdict"] == verdict]
    unlike, within, unsettled, none = map(of, ("unlike", "within the limit", "not settled", None))
    listed = lambda names: f": {'; '.join(names)}" if names else ""
    out = [(f"On held-out days the simulated demand is unlike the recorded sales in {len(unlike)} of {len(rows) - len(none)} comparisons{listed([title(r) for r in unlike if r not in closed])}. "
            f"In {len(within)} the difference is within a limit set beforehand, and in {len(unsettled)} that is not settled. "
            "The same days also chose the model, the comparison with the worlds is in-sample, and no test store was compared."), days]
    if none:
        why = [f"{title(r)} ({r['held_out']['why_none']})" for r in none if r not in closed]
        out.append(f"Of the {len(rows)} comparisons set beforehand, {len(none)} {'has' if len(none) == 1 else 'have'} no result{listed(why)}. That says nothing for or against the simulator.")
    if closed:
        one, bad = len(closed) == 1, sum(r in unlike for r in closed)
        found = f"It is {'' if bad else 'not '}unlike" if one else f"{bad or 'None'} of them {'is' if bad < 2 else 'are'} unlike"
        out.append(f"{len(closed)} of the {len(rows)} rows {'is' if one else 'are'} not printed, because fewer than ten items stand behind {'it' if one else 'them'}. "
                   f"The numbers above count {'it' if one else 'them'}. {found} the data.")
    return [*out, SAME_COUNTS]


def days_left_out(items: int, share: float, ours, wider) -> str:
    """1.4: the days at a price that a world cannot charge, how many items lose any, and how many verdicts would be others with them.
    share: of the days that would otherwise count. ours, wider: the held-out rows without and with these days. Nothing more of the wider ones may be open."""
    said = "Days at a price outside 0.50 to 1.20 of the list price that the worlds hold are not among these days. That takes days from "
    if not items:
        return said + "none of the items."
    other = [b["verdict"] for a, b in zip(ours, wider, strict=True) if a["verdict"] != b["verdict"]]
    return said + (f"{items} items, {num(100 * share, digits=1)} percent of the days that would otherwise count. " if items >= TEN else "fewer than ten items. ") + (
        f"With those days {len(other)} of the {len(ours)} rows would have another verdict, and {other.count('unlike') or 'none'} of these would be unlike." if other else "With those days no row would have another verdict.")


def links_of(rows) -> dict:
    """1.5: in how many of the held-out rows the weeks hang together, closed ones included, and whether section 4's later count is due."""
    have = [r for r in rows if r.get("link_between_weeks") is not None]
    above = sum(map(compare.linked, have))
    return {"rows_that_have_one": len(have), f"above_{compare.LINKED}": above, "a_later_count_is_due": 4 * above > len(have)}


def said_of_links(x: dict) -> str:
    return (f"It is above {compare.LINKED} in {x[f'above_{compare.LINKED}']} of the {x['rows_that_have_one']} rows that have one. "
            + ("That is more than a quarter of them, so a count on simulated sales whose weeks hang together is due (D-0374)." if x["a_later_count_is_due"] else
               "From more than a quarter of them on, a count on simulated sales whose weeks hang together would be due (D-0374)."))


def interval(lags: dict, run: str, links: dict) -> list[str]:
    """1.5: for whom an interval speaks, and what stands behind it. lags: T2.4's autocorrelation."""
    return [("Except for the price response, an interval speaks for these items, in weeks like these. The autocorrelation of the fit's residuals on these days is "
             f"{num(lags['7'])} at 7 days and {num(lags['28'])} at 28 days ({run}). That is the one of single days of single items at single stores, so a shock that a store's items share for weeks may hardly show in it."),
            ("So each of these rows has a link between its weeks: one price week at a time is left out, and the link is the autocorrelation of these differences from one week to the next. By chance alone it mostly stays within "
             f"about {compare.LINKED}, so it can show a strong link and cannot exclude a weak one. {said_of_links(links)}")]


def when(before: bool) -> str:
    return "fixed before" if before else "last changed after"


def beside(n: int, before: bool) -> list[str]:
    """What the report says whatever its comparisons find (1.6, 3, 1.6 again, 1.4 and 1.6). before: fixed_before()'s."""
    return [SAME_COUNTS,
            "The comparisons below use the same days and the same fit. They look at the same evidence from another side and are not further evidence. The in-sample side is a third look at these days.",
            f"{n} comparisons were set beforehand on the held-out days, and the same {n} in-sample. No verdict is adjusted for their number.",
            "The limits are judgements that were made before any data were seen.",
            "No comparison isolates event days. A fault there can stay unseen, and the simulator then looks more like the data than it is.",
            ("A world begins 28 days before the window. Where only longer runs without a sale are suspect, too few of the window's first days count as suspect in it. In-sample the worlds then seem to have too many zero days after "
             "the rule, which is against the simulator."),
            ("Two rules were changed in the simulator's favour before the count. The rule behind \"within the limit\" was changed for daily sales and weekdays, after thirty simulated sets had shown that a right simulator was rarely "
             "confirmed in the weekday rows. It can only turn \"not settled\" into \"within the limit\". And days at a price outside the span around the worlds' list price were left out after the first review, so that no item's sales "
             f"can be worked out from this report. The definitions were {when(before)} the recorded sales were first fitted.")]


# ---------------------------------------------------------------- 5: the ledger's runs
def ledger() -> list[dict]:
    return [json.loads(line) for line in LEDGER.read_text().split("\n")[:-1]]


def runs_of(start: dict, program: str) -> bool:
    """Whether a run's command starts this program, as a module or by its file's path, through a shell too. One that asks for
    --help only prints a program's options."""
    command = " ".join(start["cmd"])  # -h is not looked for: a shell line has it for other things too, and a fit must not be missed
    return "--help" not in command and bool(re.search(program.replace(".", "[./]") + r"(\.py)?(?![\w.])", command))


def registered(folder: Path, files, program: str) -> dict[str, str]:
    """The hashes of these files of a run. They have to be the ledger's, of a run of this program that ended without an error."""
    of = {e["type"]: e["data"] for e in ledger() if e["type"] in ("run_start", "run_end") and e["data"]["run_id"] == folder.name}
    need(len(of) == 2 and of["run_end"]["exit"] == 0, f"the ledger has no run {folder.name} that ended without an error")
    need(runs_of(of["run_start"], program), f"by the ledger, {folder.name} is no run of {program}")
    out = {name: fit.sha256(folder / name) for name in files}
    for name, sha in out.items():
        need(of["run_end"]["files"].get(name, {}).get("sha") == sha, f"{name} of {folder.name} is not the file that the ledger has")
    return out


def first_fit(run: str) -> tuple[str, str]:
    """The first run that fitted the recorded sales, and the commit of its code. The one that the report reads may repeat it."""
    fits = [e["data"] for e in ledger() if e["type"] == "run_start" and runs_of(e["data"], FIT) and "--simulated" not in " ".join(e["data"]["cmd"])]
    need(run in [x["run_id"] for x in fits], f"by the ledger, {run} is no fit of recorded sales")
    return fits[0]["run_id"], fits[0]["commit"]


def fixed_before(commit: str, run: str) -> bool:
    """Whether the last change of the definitions was in the code that a run was made from. run: that code's commit."""
    code = subprocess.run(["git", "merge-base", "--is-ancestor", commit, run], cwd=fit.ROOT, capture_output=True, check=False).returncode
    need(code in (0, 1), f"{commit} or {run} is not in this repository")
    return code == 0


def caption_of(simulated: bool, commit: str, run: str, before: bool) -> str:
    return (f"{CAPTION}Exploratory (protocol 1). {'Simulated sales stand in the place of the recorded ones. ' if simulated else ''}"
            f"The definitions ({DEFINITIONS.name}, commit {commit}) were {when(before)} these sales were first fitted ({run}).")


# ---------------------------------------------------------------- 4: how often such verdicts are right
def counted(folder: Path) -> dict:
    """The count, for result.json and for the rows (`lines`). Refused unless it is whole and was made with the present code and config."""
    x, now = json.loads((folder / "result.json").read_text()), fit.code_version()
    need(x["count"] == rates.WHOLE, f"{folder.name} is not the whole count")
    need(x["code"]["calibration"]["tree"] == now["tree"], f"{folder.name} was made with another version of the fitting code")
    for name in ("compare.py", "sides.py", "rates.py"):
        need(x["code"]["realism"][name] == fit.sha256(Path(__file__).parent / name), f"{folder.name} was made with another {name}")
    need(x["config"]["sha256"] == fit.sha256(rates.CONFIG), f"{folder.name} was made with another {rates.CONFIG.name}")
    then, lines = x["code"]["calibration"]["rests_on"], lines_of(x)
    return {"run": folder.name, **{k: x["metrics"][k] for k in ("marks", "hold", "missed", "not_tested")}, **{k: x[k] for k in ("kinds", "sets_of_each_kind", "sets_without_a_fit", "config")},
            "changed_since": [name for name, sha in now["rests_on"].items() if then.get(name) != sha], "ends": ends(lines), "weekdays": {k: v for k, v in ends(weekday_rows(lines)).items() if k in CONFIRMED},
            "any_row_at_all": any_row(x["rates"]), "slowest_tail_found": {r["kind"]: f"{r['count']} of {r['sets']}" for r in slowest_tail(x["rates"]) if r["mark"] != "not tested"},
            "leans": LEANS, "says": told(x, folder.name), "lines": lines}


def lines_of(x: dict) -> list[dict]:
    """The count's lines of single rows, a fault's in its own comparison only (4), and whether enough sets have a result there."""
    return [{**r, "tested": r["sets"] >= x["least_sets"]} for r in x["rates"] if r["comparison"] and (r["fault"] is None or r["comparison"] == rates.FAULTS[r["fault"]].comparison)]


def named(r: dict) -> str:
    return (f"{TITLES[r['comparison']]}, {r['row']}" if r["comparison"] else r["row"]) + (f", {r['fault']}" if r["fault"] else "") + f" ({r['kind']})"


def ends(lines) -> dict:
    """The lowest and the highest of the count's rates over those of these rows that were tested. How often a right simulator with the
    true values shows a difference says nothing in 2.4's edge rows, where it is off by design (1.6)."""
    out = {}
    for column, (simulator, values, key, worst) in COUNTED.items():
        ranked = sorted((r for r in lines if r["tested"] and (r["simulator"], r["values"]) == (simulator, values) and r[key] is not None and not (values == "true" and key == rates.THERE and r["row"] in EDGES)),
                        key=lambda r: r[key] / r["sets"])
        if ranked:
            low, high = ranked[0], ranked[-1]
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
    """What stands with the weekday rows (2.3): how often the count confirmed a right simulator there, and found a wrong one. It draws
    no conclusion from "not settled"."""
    e = {column: between(x) for column, x in ends(weekday_rows(lines)).items()}
    return (f"In tests on simulated sales, a right simulator, fitted as here, was called within the limit in {e['right_fitted_called_within']} sets in these rows, not settled in {e['right_fitted_not_settled']} "
            f"and unlike in {e['right_fitted_called_unlike']}. One fitted in the same way and then made wrong by exactly the limit was called within the limit in {e['the_limit_fitted_called_within']}, "
            f"not settled in {e['the_limit_fitted_not_settled']} and unlike in {e['the_limit_fitted_called_unlike']}. One made wrong by twice the limit was called unlike in "
            f"{e['twice_the_limit_fitted_called_unlike']}. The columns beside each row give the three kinds of set apart.")


def shows_a_difference(lines, comparison: str, row: str) -> str:
    """What stands wherever a row claims a difference (1.6): how often a right simulator showed one there."""
    of = lambda values: ", ".join(f"{r[rates.THERE]} of {r['sets']} ({r['kind']}{'' if r['tested'] else ', not tested'})" for r in lines if (r["comparison"], r["row"], r["simulator"], r["values"]) == (comparison, row, "right", values))
    return (f"In tests on simulated sales a right simulator showed a difference in this row in {of('fitted')} sets fitted as here, and in {of('true')} with the set's true values."
            + (" In this row the right simulator is off by about a quarter of the limit by design, because it holds the elasticity at the band's edge. So the second is no rate of false claims." if row in EDGES else ""))


def hidden(lines, target: float, chance: float, least: int) -> list[str]:
    """4: the rows in which a fault of exactly the limit passes too often once it is fitted, that is from the count on at which the mark
    for the true values would be missed. The second sentence names a cause. It stands where the fitted right simulator is off against
    the fault by NAMED_FROM at least, and what it means that it is missing is said once, after the rows."""
    out, without = [], False
    for r in lines:
        if (r["simulator"], r["values"]) == ("the limit", "fitted") and r["sets"] >= least and r["within the limit"] >= rates.fails_at(r["sets"], {"at_most": target}, chance):
            off = r["right_fitted_is_off_by"]
            cause = off is not None and off <= -NAMED_FROM
            without |= not cause
            out.append(f"In {named(r)} a fitted simulator with a fault of exactly the limit was called within the limit in {r['within the limit']} of {r['sets']} sets."
                       + (f" The right one is itself off by {num(-off, digits=2)} limits there, in the other direction (medians over the sets), so the calibration's own error can hide a fault as large as the limit."
                          if cause else ""))
    if without:
        out.append("In the rows above without a word on the calibration's own error, that error is smaller than a tenth of the limit (median over the sets) or adds to the fault. "
                   "For a k too small and for weekdays late its size was counted and not its direction, so there the missing word means nothing.")
    return out


def told(x: dict, run: str) -> list[str]:
    """What the count says, in its own numbers: a pass allows more than the target, so no sentence claims the target."""
    marks, lines, found = [r for r in x["rates"] if r["mark"]], lines_of(x), ends(lines_of(x))
    many = lambda r: f"{r['count']} of {r['sets']}"
    which = lambda r: f"{named(r)}, {'a right simulator' if r['simulator'] == 'right' else 'wrong by ' + r['simulator']}"
    span = lambda column: "in {from} to {to} sets".format(**found[column]) if found[column]["from"] != found[column]["to"] else "in {to} sets".format(**found[column])
    at_worst = lambda column: span(column) + (", the {worst} in {in}".format(**found[column]) if found[column]["from"] != found[column]["to"] else "")
    missed, untested = ([r for r in marks if r["mark"] == mark] for mark in ("missed", "not tested"))
    unfitted, verb = len(x["sets_without_a_fit"]), lambda n: "was" if n == 1 else "were"
    target = next(r["target"] for r in marks if (r["simulator"], r["values"]) == ("the limit", "true"))
    out = [f"How often such verdicts are right was counted on simulated sales whose truth is known, {x['sets_of_each_kind']} sets of each of {len(x['kinds'])} kinds ({run})."
           + (f" In {unfitted} of them the fit did not converge, so they have no result in any row." if unfitted else ""),
           STOPPED,
           f"Row by row, a right simulator, fitted as here, was called unlike the data {at_worst('right_fitted_called_unlike')}. In any row at all that happened in "
           + ", ".join(f"{n} ({kind})" for kind, n in any_row(marks).items())
           + f". It was called within the limit {at_worst('right_fitted_called_within')}, and not settled {at_worst('right_fitted_not_settled')}.",
           (f"It showed a difference {at_worst('right_fitted_shows_a_difference')}, and with the set's true values {span('right_true_values_shows_a_difference')}. "
            "The last number leaves out the two edge rows of the price response, where the right simulator is off by about a quarter of the limit by design."),
           f"One fitted in the same way and then made wrong by twice the limit was called unlike {at_worst('twice_the_limit_fitted_called_unlike')}.",
           (f"One with the set's true values, made wrong by exactly the limit, was called within the limit {at_worst('the_limit_true_values_called_within')}. "
            f"Fitted first, as here, it was called within the limit {at_worst('the_limit_fitted_called_within')}, not settled {span('the_limit_fitted_not_settled')} and unlike {span('the_limit_fitted_called_unlike')}."),
           *hidden(lines, target, x["a_mark_fails_on_a_count_less_likely_than"], x["least_sets"]),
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
    return [*out, *LEAN]


def rates_of(lines, comparison: str, row: str) -> dict[str, str]:
    """The count's rates of one row, as the table prints them."""
    out = {}
    for column, (simulator, values, key, _) in COUNTED.items():
        by_fault = {}
        for r in lines:
            if (r["comparison"], r["row"], r["simulator"], r["values"]) == (comparison, row, simulator, values) and r[key] is not None:
                note = "" if r["tested"] else " (not tested)"
                by_fault.setdefault(r["fault"], []).append(f"{r['kind']} {r[key]} of {r['sets']}{' (missed)' if (r['mark'], r['counted']) == ('missed', key) else note}")
        out[column] = "; ".join((f"{fault}: " if fault else "") + ", ".join(found) for fault, found in by_fault.items())
    return out


# ---------------------------------------------------------------- the rows
def shown(x):
    """For a JSON file: no infinite number."""
    if isinstance(x, dict | list):
        return {k: shown(v) for k, v in x.items()} if isinstance(x, dict) else [shown(v) for v in x]
    return None if isinstance(x, float) and math.isinf(x) else x


def one_recorded_side(held, worlds) -> None:
    """1.4 and 5: what was recorded has to be one number, whichever side it is held against, or an item's sales could come out by
    subtraction. The share at the x or weekday that a row names is left out, since each side names its own; their curves are not. The
    rows of 2.4 have other items on each side, and nothing of the in-sample one is printed but its verdict."""
    def of(x):
        curve = x.get("curve")
        own = [curve["recorded"], curve.get("printed_at")] if curve else x.get("recorded")
        return [x["items"], x.get("limit"), own, *(x.get(k, {}).get("recorded") for k in ("after_the_rule", "over_all_days", "share_in_long_runs", "mean_units_a_day"))]
    for a, b in zip(held, worlds, strict=True):
        need(a["comparison"] == "prices" or of(a) == of(b), f"{TITLES[a['comparison']]}, {a['row']}: the recorded sales or the limit are not the same on both sides")


def items_behind(pair: compare.Pair, groups: dict) -> dict[tuple[str, str], dict[str, int]]:
    """{(comparison, row): {a kind of day: how many items have one}}, of the days that count on both sides (1.4). For a volume group
    also the days in long runs, which the look over all days gives together with the one after the rule."""
    zero, runs, high = pair.seen.zero > 0, pair.seen.suspect > 0, pair.seen.above(pair.high) > 0
    have = lambda mine, days: len(set(pair.r.item[mine][(days[mine] & pair.on[mine]).any(axis=1)].tolist()))
    days = {"daily_sales": [~zero], "zero_days": [zero & ~runs, ~zero], "high_days": [high, ~high & ~runs], "prices": []}  # in RESTS_ON's order
    of_weekday = [~zero & ~pair.r.event & (pair.r.weekday == d) for d in range(7)]
    out = {}
    for name, rows in groups.items():
        for row, mine in rows.items():
            n = [min(have(mine, d) for d in of_weekday)] if name == "weekdays" else [have(mine, d) for d in days[name]]
            out[name, row] = dict(zip(RESTS_ON[name], n, strict=True)) | ({RUN: have(mine, runs)} if name == "zero_days" else {})
    return out


def items_that_lose_days(record: compare.Record, theirs: compare.Side, ours: compare.Side) -> int:
    """How many items lose a day of the window to its price (5): neither does T2.4 score it nor does it count here, in a long run.
    theirs, ours: the held-out side with T2.4's days, and with those that both sides have (1.4)."""
    scored, counts = (record.listed & side.inside for side in (theirs, ours))
    kept = (scored & ~record.suspect | counts)[:, -len(record.week):]
    return len(set(record.item[~kept.all(axis=1)].tolist()))


def withheld(rows, behind, losing: int) -> dict[tuple[str, str], dict[str, str]]:
    """{(comparison, row): {what the open files withhold of it: why}} (5). rows: compare.py's, of the held-out side. behind:
    items_behind()'s. losing: items_that_lose_days()'s. A closed row and one without a result have nothing left to withhold."""
    too_few = "fewer than five items have {}".format
    rows = {(r["comparison"], r["row"]): r for r in rows}
    out, is_open = {at: {} for at in rows}, [at for at, r in rows.items() if r["verdict"] is not None and not why_closed(at[0], r)]
    for at in is_open:
        if few := [kind for kind in RESTS_ON[at[0]] if behind[at][kind] < compare.FEW]:
            out[at] = {NUMBERS: too_few(few[0])}
        elif at[0] == "zero_days" and behind[at][RUN] < compare.FEW:
            out[at] = {LOOK: too_few(RUN)}
    # What T2.4's open number of scored days lacks of the whole window are days in long runs and days that an item loses to its price.
    # The groups that print both looks give their own long runs. What is left belongs to the others, so these need ten items between
    # them, five of them with such a day. If there are no others it is the lost days alone, which need five items too, or none
    both = [at for at in is_open if at[0] == "zero_days" and not out[at]]
    others = [at for at in rows if at[0] == "zero_days" and at not in both]
    few = sum(rows[at]["items"] for at in others) < TEN or sum(behind[at][RUN] for at in others) < compare.FEW
    if both and (few if others else 0 < losing < compare.FEW):
        out[min(both, key=lambda at: behind[at][RUN])] = {LOOK: ANOTHER if others else LOST}
    for at in is_open:  # a group's mean units tell with its curve what 2.2 withholds
        if at[0] == "daily_sales" and not out[at]:
            out[at] = {{NUMBERS: MEANS, LOOK: MEAN}[what]: why for what, why in out.get(("zero_days", at[1]), {}).items()}
    return out


def open_link(x: dict) -> float | None:
    """The link between weeks that a held-out row may print: with one look, that look's."""
    if NUMBERS in x["withheld"]:
        return None
    return (x["after_the_rule"] if LOOK in x["withheld"] else x)["link_between_weeks"]


def joined(held, worlds, lines, behind, losing: int) -> list[dict]:
    """One row for each comparison, whole: the held-out side with its sentences and how often such a verdict was right, and the
    in-sample side, which can be called unlike the data and nothing else (1.2); how many items stand behind it by kind of day, and
    what the open files withhold for that. behind, losing: items_behind()'s and items_that_lose_days()'s."""
    gone = withheld(held, behind, losing)
    out, theirs = [], ("a_difference_is_there", "shown_by", "farthest", "farthest_at", "link_between_weeks", "without_each_week")  # the held-out side's alone
    for a, b in zip(held, worlds, strict=True):
        name, row, a, b = a["comparison"], a["row"], *({k: v for k, v in shown(x).items() if k not in ("comparison", "row")} for x in (a, b))
        if b["verdict"] is not None:
            b = {k: {n: y for n, y in v.items() if n not in theirs} if isinstance(v, dict) else v for k, v in b.items() if k not in theirs} | {"verdict": "unlike" if b["verdict"] == "unlike" else NO_FLAG}
        a, b = a | {"withheld": gone[name, row]}, b | {"withheld": {k: why for k, why in gone[name, row].items() if k in (NUMBERS, LOOK)}}  # in-sample no mean units are open
        if the_withheld_look_decides(b):
            b["says"] = [DECIDES["in_sample"]]
        said, rates_beside = says(name, a), {}
        if a["verdict"]:
            rates_beside = {**rates_of(lines, name, row), "on_recorded_sales": ON_RECORDED_SALES}
            if a["a_difference_is_there"]:
                said.insert(a["verdict"] != "unlike", shows_a_difference(lines, name, row))  # after the claim, which is the verdict itself if that is "unlike"
            said += [confirmed(lines)] * (name == "weekdays")
            if compare.linked(a):
                link = open_link(a) or 0.0
                strong = f"{num(link, (0.0, compare.LINKED))} from one week to the next" if link > compare.LINKED else f"more than {compare.LINKED} from one week to the next (the number is withheld)"
                said.append(f"The weeks behind this row hang together: {strong}, where chance alone mostly stays within about {compare.LINKED}. "
                            "Its interval is probably too short, and rates counted on independent days do not describe it.")
        out.append({"comparison": name, "row": row, "items_behind": behind[name, row], "held_out": {**a, "says": said}, "counted": rates_beside, "in_sample": b})
    return out


# ---------------------------------------------------------------- 5: what is open
def why_closed(name: str, x: dict) -> str | None:
    """Why one side of a row may not be printed. The weekday rows are departments and may be, from five items on (event 701). With
    fewer than five there is no result to hide."""
    if name == "weekdays" or x["items"] < compare.FEW:
        return None
    if x["items"] < TEN:
        return "fewer than ten items"
    return "fewer than ten items with a price move" if name == "prices" and compare.FEW <= x["items_with_a_move"] < TEN else None


def opened(rows) -> list[dict]:
    """The rows as the open files have them. rows: joined()'s. The item-store-weeks of 2.4 add up over its rows, so they stand in all
    of them or in none (D-0329)."""
    whole = lambda x: x["verdict"] and not why_closed("prices", x)
    weeks, out = all(whole(r["held_out"]) for r in rows if r["comparison"] == "prices" and r["held_out"]["items"]), []
    for r in rows:
        held = open_side(r["comparison"], r["held_out"], weeks)
        out.append({"comparison": r["comparison"], "row": r["row"], "held_out": held, "counted": r["counted"] if held.get("verdict") else {}, "in_sample": open_side(r["comparison"], r["in_sample"])})
    return out


def open_side(name: str, x: dict, weeks: bool = False) -> dict:
    """One side of a row, with the digits that are printed. The in-sample side has no sentence but DECIDES, and of 2.4 its verdict
    alone. weeks: whether the item-store-weeks may be printed."""
    out, held = {k: x[k] for k in ("items", "items_with_a_move") if k in x}, "a_difference_is_there" in x
    if why := why_closed(name, x):
        return out | {"not_printed": why}
    if x["verdict"] is None:
        return out | {"verdict": None, "why_none": x["why_none"]}
    gone = x["withheld"]
    out |= {"withheld": gone} if gone else {}
    if NUMBERS in gone:
        return out | {k: x[k] for k in ("verdict", "a_difference_is_there", "shown_by", "says") if k in x}
    if name == "prices" and not held:
        return out | {"verdict": x["verdict"]} | ({"factor": f"{'above' if x['estimate'] > 1 else 'below'} 1"} if x["verdict"] == "unlike" else {})
    marks, limit = marks_of(x), x["limit"]
    numbers = lambda y: {k: short(y[k], marks) for k in ("estimate", "low", "high", "farthest") if k in y} | {k: short(y[k]) for k in ("recorded", "simulated") if k in y}
    out |= {k: x[k] for k in ("verdict", "a_difference_is_there", "shown_by", "at", "farthest_at") if k in x} | numbers(x) | {"limit": [*map(short, limit)] if isinstance(limit, list) else short(limit)}
    out |= {look: numbers(x[look]) for look in ("after_the_rule", "over_all_days") if look in x and not (look == "over_all_days" and LOOK in gone)}
    if name == "weekdays":
        out["curve"] = {side: [*map(short, x["curve"][side])] for side in (("recorded", "simulated") if held else ("simulated",))}
    if name == "daily_sales":
        curve = x["curve"]
        end = 1 + next(n for n, share in enumerate(curve["recorded"]) if share >= SHOWN)
        at = [n for n in curve["printed_at"] if n <= end]
        if x["at"] not in at:  # the two shares would be one more point of the curves
            del out["recorded"], out["simulated"]
        if held:
            out["curve"] = {"x": at, **{side: [short(curve[side][n - 1]) for n in at] for side in ("recorded", "simulated")}}
            means = {side: {k: short(v, digits=2) for k, v in of.items() if not (k == compare.OVER_ALL and MEAN in gone)} for side, of in x["mean_units_a_day"].items()}
            out |= {} if MEANS in gone else {"mean_units_a_day": means}
    if held:
        out |= {"share_in_long_runs": numbers(x["share_in_long_runs"])} if name == "zero_days" and not gone else {}
        out |= {"link_between_weeks": short(open_link(x), (0.0, compare.LINKED))} if name != "prices" else {}
        off = x.get("item_store_weeks_off_the_reference")
        out |= {"item_store_weeks_off_the_reference": off} if weeks and name == "prices" else {}
        out["says"] = x["says"] if weeks else [s.replace(f" and {off} item-store-weeks off the reference price", "") for s in x["says"]]
    elif "says" in x:
        out["says"] = x["says"]
    return out


def cells(name: str, x: dict) -> dict:
    """One open side of a row as text."""
    out = {"verdict": NOT_PRINTED if "not_printed" in x else x["verdict"] or NO_RESULT, "items": str(x["items"])}
    if not x.get("verdict"):
        return out
    gone = x.get("withheld", {})
    if NUMBERS in gone:
        return out | {"difference_or_factor": WITHHELD}
    if "limit" not in x:  # 2.4 in-sample
        return out | {"difference_or_factor": x.get("factor", "")}
    main, over = x.get("after_the_rule", x), x.get("over_all_days", {})
    out |= {k: padded(main[k]) for k in ("recorded", "simulated", "low", "high") if k in main} | {"difference_or_factor": padded(main["estimate"])}
    out["limit"] = " to ".join(map(padded, x["limit"])) if isinstance(x["limit"], list) else padded(x["limit"])
    if "at" in x:
        out["difference_at"] = where(name, x["at"])
    if "farthest" in x:
        out |= {"farthest": padded(x["farthest"]), "farthest_at": where(name, x["farthest_at"])}
    if x.get("link_between_weeks") is not None:
        out["link_between_weeks"] = padded(x["link_between_weeks"])
    return out | {f"{k}_over_all_days": padded(over[key]) if over else WITHHELD for k, key in (("difference", "estimate"), ("low", "low"), ("high", "high")) if over or LOOK in gone}


SIDE = ("verdict", "items", "recorded", "simulated", "difference_or_factor", "difference_at", "low", "high", "farthest", "farthest_at", "limit", "link_between_weeks", "difference_over_all_days", "low_over_all_days", "high_over_all_days")
COLUMNS = ("comparison", "row", *SIDE, *COUNTED, "on_recorded_sales", *(f"in_sample_{k}" for k in SIDE if not k.startswith(("farthest", "link"))), "says", "count_run")


def table(path: Path, rows, count_run: str) -> None:
    """A line for each open row, those that are unlike first. A row that is not printed stands where any other does, so that its place
    says nothing."""
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, restval="")
        w.writeheader()
        for r in sorted(rows, key=lambda r: r["held_out"].get("verdict") != "unlike"):
            x = r["held_out"]
            text = " ".join([*x["says"], *r["in_sample"].get("says", [])]) if x.get("verdict") else f"Not printed: {x['not_printed']}." if "not_printed" in x else f"No result: {x['why_none']}."
            w.writerow({"comparison": TITLES[r["comparison"]], "row": r["row"], **cells(r["comparison"], x), **r["counted"],
                        **{f"in_sample_{k}": v for k, v in cells(r["comparison"], r["in_sample"]).items()}, "says": text, "count_run": count_run})


def claims_of(result: dict) -> dict[str, str]:
    """The numbers that a text may cite, as it prints them: of the open rows alone, and none that is withheld."""
    out, c, links = {k: str(v) for k, v in result["metrics"].items()}, result["counted"], result["links_between_weeks"]
    out |= {"rows_whose_weeks_hang_together": f"{links[f'above_{compare.LINKED}']} of {links['rows_that_have_one']}", "count_run": c["run"]}
    out |= {f"count_{k}": str(c[k]) for k in ("sets_of_each_kind", "marks", "missed", "not_tested")} | {f"count_any_row_at_all_{kind}": n for kind, n in c["any_row_at_all"].items()}
    out |= {f"count_{of}{column}_{end}": e[end] for of, found in (("", c["ends"]), ("weekdays_", c["weekdays"])) for column, e in found.items() for end in ("from", "to")}
    out |= {f"count_slowest_tail_found_{kind}": n for kind, n in c["slowest_tail_found"].items()}
    for r in result["rows"]:
        name, x = f"{r['comparison']}_{r['row'].replace(' ', '_')}", {k: v for k, v in cells(r["comparison"], r["held_out"]).items() if v != WITHHELD}
        if r["held_out"].get("verdict"):
            out |= {f"{name}_{k}": x[v] for k, v in (("verdict", "verdict"), ("difference", "difference_or_factor"), *((k, k) for k in ("difference_at", "recorded", "simulated", "farthest", "farthest_at", "link_between_weeks", "difference_over_all_days"))) if v in x}
            out |= {f"{name}_interval{of}": f"{x[f'low{of}']} to {x[f'high{of}']}" for of in ("", "_over_all_days") if f"low{of}" in x}
            out |= {f"{name}_in_sample_verdict": r["in_sample"].get("verdict") or NOT_PRINTED}
    return out


# ---------------------------------------------------------------- the run
def run(folder: Path, fit_folder: Path, worlds: Path, count_folder: Path, out: Path, simulated: bool) -> None:
    code, bounds, commit = sides.code_version(), sides.bounds_on_k(), recovery.last_commit(DEFINITIONS)
    runs = {f.name: registered(f, files, program) for f, files, program in ((fit_folder, ("result.json", "blobs/parameters.json"), FIT), (count_folder, ("result.json",), COUNT))}
    count, parameters = counted(count_folder), fit_folder / "blobs" / "parameters.json"
    lines, (theirs, table_of) = count.pop("lines"), (json.loads(f.read_text()) for f in (fit_folder / "result.json", parameters))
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
    window = slice(-len(record.week), None)
    ours, of_worlds = sides.same_days(held.side, sides.in_sample(sales, in_worlds, cap), len(record.week))
    by_selection, by_refit = (sides.groups(volume, depts, [x["source"] for x in of], len(stores)) for of in (held.items, skus))
    found, in_sample = compare.compare(record, ours, by_selection), compare.compare(record, of_worlds, by_refit, standard=ours)
    one_recorded_side(found, in_sample)
    wider = compare.compare(record, held.side, by_selection)  # 1.4: with the days that the worlds' list price takes away
    all_days = record.listed[:, window] & held.side.inside[:, window]
    lost = all_days & ~ours.inside[:, window]
    losers = sorted({items[i] for i in record.item[lost.any(axis=1)]})

    losing = items_that_lose_days(record, held.side, ours)
    whole = joined(found, in_sample, lines, items_behind(compare.Pair(record, ours), by_selection), losing)
    rows, opens_with = opened(whole), opening(whole, days_left_out(len(losers), float(lost.sum() / all_days.sum()), found, wider))
    counts = {side: {v: Counter(r[side]["verdict"] or NO_RESULT for r in whole)[v] for v in verdicts} for side, verdicts in VERDICTS.items()}
    closed_of = {side: [r[side]["verdict"] for r in whole if why_closed(r["comparison"], r[side])] for side in VERDICTS}
    not_printed = {side: {"rows": len(of), "unlike": of.count("unlike")} for side, of in closed_of.items()}
    held_counts, links, lags = counts["held_out"], links_of(found), theirs["holdout_checks"]["residual_autocorrelation"]
    result = {
        "metrics": {"comparisons": len(rows) - held_counts[NO_RESULT], "unlike": held_counts["unlike"], "within_the_limit": held_counts["within the limit"], "not_settled": held_counts["not settled"], "no_result": held_counts[NO_RESULT],
                    "in_sample_unlike": counts["in_sample"]["unlike"], "in_sample_no_flag": counts["in_sample"][NO_FLAG], "in_sample_no_result": counts["in_sample"][NO_RESULT],
                    "not_printed": not_printed["held_out"]["rows"], "not_printed_unlike": not_printed["held_out"]["unlike"]},
        "data_origin": theirs["data_origin"],
        "note": "The input was simulated sales, so nothing here is a result about M5." if simulated else "Files of a run on recorded sales reach git only after Hari's signature (event 3533, point 1).",
        "opens_with": opens_with,
        "definitions": {"path": str(DEFINITIONS.relative_to(fit.ROOT)), "commit": commit, "sha256": fit.sha256(DEFINITIONS), "first_fit": first_run, "fixed_before_the_first_fit": before},
        "caption": caption_of(simulated, commit, first_run, before),
        "what_the_fit_had_already_shown_on_these_days": {"run": fit_folder.name, "holdout_checks": theirs["holdout_checks"], "item_stores_below_the_floor_on_k": theirs["dispersion_limits"]["holdout"]},
        "beside_the_comparisons": beside(len(rows), before), "verdicts": counts, "not_printed": not_printed, "interval": interval(lags, fit_folder.name, links), "links_between_weeks": links, "rows": rows, "counted": count,
        "bounds_on_k": bounds, "cap_on_the_price_lift": cap, "days": [first, last],
        "selection_fit": "made again from the same days; its number of scored days and its score are those of T2.4's run",
        "inputs": {"folder": fit.shown(folder), "sha256": hashes, "runs": runs, "fit": fit_folder.name, "count": count_folder.name, "parameters_sha256": fit.sha256(parameters), "worlds_index_sha256": fit.sha256(worlds / "index.json"),
                   "worlds": [w.raw["world_id"] for w in in_worlds]},
        "reads": [{k: r[k] for k in ("purpose", "table", "stores", "first_day", "last_day")} for r in files.reads],
        "code": code}

    closed, tables, n = out / "blobs", out / "tables", len(stores)
    for d in (closed, tables, out / "figures"):
        d.mkdir(parents=True, exist_ok=True)
    write = lambda path, x: path.write_text(json.dumps(x, indent=1, allow_nan=False) + "\n")
    write(closed / "exploratory_realism.json", {"data_origin": theirs["data_origin"], "caption": result["caption"], "opens_with": opens_with, "rows": whole,
                                                "held_out_with_the_days_that_1_4_leaves_out": shown(wider), "days_that_1_4_leaves_out": {"items": losers, "days": int(lost.sum())}, "items_that_lose_days_to_their_price": losing})
    write(closed / "items.json", {"items": [{**x, "volume_group": g, "source_in_the_worlds": s["source"]} for x, g, s in zip(held.items, volume, skus, strict=True)],
                                  "item_stores": [{"item": i, "store": s, "k_hat": float(held.k_hat[a * n + b])} for a, i in enumerate(items) for b, s in enumerate(stores)]})
    table(tables / "exploratory_realism.csv", rows, count_folder.name)
    with open(tables / "exploratory_verdicts.csv", "w", newline="") as f:
        csv.writer(f).writerows([("side", "verdict", "rows"), *((side, v, c) for side, of in counts.items() for v, c in [*of.items(), (NOT_PRINTED, not_printed[side]["rows"]), (f"{NOT_PRINTED}, unlike", not_printed[side]["unlike"])])])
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
    figure.draw(out / "result.json", out / "figures" / "exploratory_realism.pdf")


if __name__ == "__main__":
    main()
