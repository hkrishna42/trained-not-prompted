"""The text of docs/calibration_report.md, with every figure taken by this program from a run's result.json (T2.4's acceptance: generated
figures only). What has to stand in it in each case is docs/review_responses/T2.4-expected.md, section 3. Both were written before any
recorded sale or price was read, but for what the report marks as "Added after the read" or "Added after the review" (sections 9, 12 and 13).

  ./h run exec --actor <you> --arm calibration --kind dev --task T2.4 --inputs <runs> -- \\
      uv run --locked --no-editable python -m analysis.calibration_report [--decision D-xxxx]

<runs>, each known by the program that the ledger gives for it (D-0443):
- fit.py; analysis/fitted_dispersions.py and analysis/source_counts.py on that fit; and, once the worlds exist, scripts/worlds.py and worldcheck.py, both or neither;
- on simulated sales: seldom_t24a repeated, the four recoveries, tests/calibration/sizes_t24.py, and after the first fit that of the set full-size.
--decision names the one that records the selected specification, which a fit of recorded sales needs.

It writes calibration_report.md and result.json into its run's folder, or nothing. The report on recorded sales is copied to docs/, and
cmp shows that it is the run's. One on simulated sales says so in its first line and stays where it is.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

from analysis.calibration import fit
from analysis.calibration.m5 import R_REF
from analysis.source_counts import PRECISE
from storegym.assign import CLASSES
from storegym.world import EDGE, SOURCES

REPORT = "calibration_report.md"
RECOVERIES = {"recovery-nb": "negative binomial, no stockout", "recovery-zinb": "extra zeros and stockouts", "recovery-changes": "as the first, with lasting price changes",
              "recovery-seldom": "as the first, with prices that seldom move"}
PROGRAMS = {"analysis.calibration.fit": "fit", "analysis.fitted_dispersions": "sizes", "tests.calibration.seldom_t24a": "study", "tests.calibration.sizes_t24": "trust", "analysis.source_counts": "counts",
            "scripts.worlds": "worlds", "analysis.calibration.worldcheck": "check",
            "analysis.open_check": "check", "analysis.corner_limits": "limits", "analysis.static_gain": "gain", "analysis.draw_spread": "spread"}
WHAT = {"fit": "the fit", "sizes": "how large the fitted dispersions are", "worlds": "the writing of the worlds", "check": "the check on the train and dev worlds",
        "limits": "what other draw limits would give (D-0534)", "gain": "the static gain of a whole store (D-0536)", "spread": "the spread of the draws that step 4 gives (D-0581)",
        "study": "how far the standard errors can be trusted, on 200 simulated sets", "trust": "how far a fitted size and a price response can be trusted, on nine simulated sets",
        "counts": "counts of SKUs by the source of their elasticity", "full-size": "the fit of the simulated set full-size, for its residuals",
        **{name: f"the fit against known values, on the simulated set {name}" for name in RECOVERIES}}
WORLDS = {"worlds", "check"}
FIRED = {"limits", "gain", "spread"}  # only beside a check that fired
VERY_ERRATIC = ("erratic", "erratic-stockouts")  # tests/calibration/erratic_sets_t24.json (D-0445, point 8)
WITH_GAPS = ("gaps-random", "gaps-low-price")  # tests/calibration/gap_sets_t24.json (D-0477)
HOW = {"dropped": "suspect days dropped", "kept": "suspect days kept"}
AFTER, NEEDED = "Added after the read: ", "Added after the read, but needed whatever the figures are: "
REVIEWED = "Added after the review: "  # section 12 of the page (D-0494)
COVERAGE, RMS_Z = 0.87, 1.7  # the study's criterion (da8bb41, before its first run)
CORRELATION, NEAR_THE_CAP = 0.1, 6.0  # the two signs' limits (D-0304, E3; D-0440)
QUANTILES = {"p10": 10, "p25": 25, "median": 50, "p75": 75, "p90": 90}
CLASS = dict(zip(CLASSES, ("Short life", "Medium life", "Not perishable"), strict=True))
NOT_SHOWN = "not shown"
SOURCE = {"data": "inside the band, and the log has a standard error of at most 0.5: as fitted, and drawn in each world", "weak": "inside the band, but less precise: as fitted, and drawn",
          "edge_inelastic": "weaker than the band allows: set at its inelastic edge, the same in every world", "edge_elastic": "stronger than the band allows: set at its elastic edge, the same in every world",
          "wrong_sign": "above zero: set at the inelastic edge, the same in every world"}
QUESTIONS = {  # fit.questions, in words: a name, and when it is asked
    "sources": ("SKUs without an elasticity from the data", "More than half of the SKUs are not `data`, over all, among the perishable or among the non-perishable ones (env_spec 5.2)."),
    "sources_counted_again": ("the same, counted again", "That test has another answer if the `data` SKUs that rest on their department count as not `data` (event 3349)."),
    "drawn_skus": ("the SKUs that are drawn", "More than half of the drawn SKUs rest on their department, or a department with a drawn SKU has its spread at its floor, or only one to four SKUs are drawn (events 3349 and 3361; D-0334). This table does not say which."),
    "dispersion": ("the floor of the dispersions", "More than 5% of the item-stores lie below the floor (env_spec 5.1)."),
    "markdowns": ("prices below list", "More than half of the perishable SKUs have no allowed price below list (env_spec 6).")}
ASKED = [  # what a closed place holds, and which text asks for it; the first pattern that fits counts. No text: None
    (r"deep_discounts\..*\.the_largest", "the largest lift's days, units sold and units expected", "env_spec 5.3, item 6"),
    (r"deep_discounts", "the median and the largest lift at such prices", "env_spec 5.3, item 6"),
    (r"days", "the share of suspect days and of days set aside, by shelf-life class", "env_spec 5.3, item 2"),
    (r"departments\..*\.lasting_share_at_level", "how much of an allowed price level rests on lasting price changes", "env_spec 6"),
    (r"departments\..*\.share_off_reference", "how many days were charged off the reference price", "env_spec 5.1"),
    (r"departments\..*\.price_variation", "how much a department's prices moved", "protocol 8.2"),
    (r"departments\.[^.]*\.drawn", "the spread of a department's draws", "env_spec 5.2, the check before G2"),
    (r"departments", "a department's elasticity, spreads, price range and price variation", "env_spec 5.1, 5.2 and 6; protocol 8.2 and 10.10"),
    (r"level_correlation", "the correlation of a department's level estimates", "env_spec 5.2, step 5"),
    (r"(candidates\.\[\]\.)?fits", "how a department's fit ended, and its weak estimates", "env_spec 5.3, items 6 and 7"),
    (r"source_counts", "the SKUs of each source, by shelf-life class", "env_spec 5.2; protocol 13.1"),
    (r"not_data_share", "the 50% test, by class or counted again", "env_spec 5.2; event 3349"),
    (r"perishables_without_a_markdown", "perishable SKUs with no price below list, by department", "env_spec 6"),
    (r"dispersion_limits", "the holdout score of the item-stores below the dispersions' floor", "env_spec 5.1"),
    (r"lift_above_8", "SKUs with a fitted lift above 8, by source", "env_spec 5.3, item 1"),
    (r"drawn_skus|envelope", "the drawn SKUs' envelope, or what they rest on", "protocol 8.2, which leaves it out itself"),
    (r"beta_tilde|corners|static_gain_over_list|truncated_mass|s$|loading$", "the check on the worlds, by class or by source", "env_spec 5.2, the check before G2"),
    (r"k\b|plain_size", "the fitted dispersions, by department, by class or by units a day", None),
    (r"ratio_of", "how far the two fits differ, by D-0445's groups", None)]


# ---------------------------------------------------------------- what is read
def need(true, what: str) -> None:
    if not true:
        raise ValueError(what)


def read(names: list[str], results: Path, events: list[dict]) -> dict[str, SimpleNamespace]:
    """The runs by what the report calls them. Each has to have ended well by the ledger, and its result.json to be the ledger's."""
    runs = {}
    for run in names:
        told = {e["type"]: e for e in events if e["type"] in ("run_start", "run_end") and e["data"]["run_id"] == run}
        need(len(told) == 2 and told["run_end"]["data"]["exit"] == 0, f"{run}: the ledger has no run of this name that ended with exit 0")
        cmd, files = told["run_start"]["data"]["cmd"], {name: x["sha"] for name, x in told["run_end"]["data"]["files"].items()}
        blob = (results / run / "result.json").read_bytes()
        need(hashlib.sha256(blob).hexdigest() == files.get("result.json"), f"{run}: its result.json is not the file that the ledger has")
        record, program = json.loads(blob), cmd[cmd.index("-m") + 1] if "-m" in cmd else " ".join(cmd)
        name = record.get("set") if program == "analysis.calibration.recovery" else PROGRAMS.get(program)
        name = "full-size" if name == "fit" and "fit" in runs else name
        need(name in WHAT and (name != "study" or record["what"] == "repeated"), f"{run}: the report uses no such run of {program} ({record.get('set') or record.get('what')})")
        need(name not in runs, f"{run}: {name} is there twice")
        runs[name] = SimpleNamespace(run=run, program=program, record=record, files=files, ended=told["run_end"]["ts"])
    return runs


def agree(runs: dict, tree: str) -> None:
    """3.1's reasons to stop: a run that is missing, or that belongs to another fit or to other fitting code; and a fixed sentence whose
    figures have changed. tree: this checkout's fitting code."""
    missing = sorted(WHAT.keys() - WORLDS - FIRED - runs.keys())
    need(not missing, f"no run among the inputs for: {'; '.join(f'{name} ({WHAT[name]})' for name in missing)}")
    need(len(WORLDS & runs.keys()) != 1, "the writing of the worlds and the check on them go together: give both runs or neither")
    r, fitted = {name: x.record for name, x in runs.items()}, runs["fit"]
    for x in runs.values():
        need(x.record["code"]["tree"] == tree, f"{x.run}: made with other fitting code than this checkout's")
    table = fitted.files["blobs/parameters.json"]
    for what, files in (("sizes", ("parameters", "estimates")), ("counts", ("parameters", "estimates", "skus"))):
        need(all(r[what][f"{name}_sha256"] == fitted.files[f"blobs/{name}.json"] for name in files), f"{WHAT[what]}: read from the files of another fit")
    need("check" not in r or Path(r["check"]["fit"]).name == fitted.run and r["worlds"]["index"]["inputs"]["params"] == table, "the worlds, or the check on them, belong to another fit")
    if "check" in r:
        need(runs["check"].program == "analysis.open_check", "the check comes from D-0535's open record, not from the check's own run")
        need(not r["check"]["too_many_corners"] or FIRED <= r.keys(), "a check that fired needs the runs of D-0534, D-0536 and D-0581")
    need(all(Path(r[name]["fit"]).name == fitted.run for name in FIRED & r.keys()), "a run of D-0534, D-0536 or D-0581 belongs to another fit")
    need(r["fit"]["inputs"]["sha256"][fit.OPERATING.name] == fit.sha256(fit.OPERATING), f"{fit.OPERATING.name} is not the file that the fit read")
    for name in (*RECOVERIES, "full-size"):
        need(r["trust"]["sets"][name]["run"] == runs[name].run, f"the study of the fitted sizes used another run of {name}")
    study, own, drawn = *(r["study"]["estimated"][x]["log"] for x in ("department", "own")), r["study"]["drawn_skus"]
    need(study["coverage95"] < COVERAGE or study["rms_z"] > RMS_Z, "the study of s_i meets its criterion, so the fixed sentences on its failure do not hold")
    need(study["coverage95"] < own["coverage95"] < 0.95, "the study's intervals for items that rest on their own prices are not a little too narrow, as the fixed sentence says")
    need(round(drawn["data and weak"]["any omega"]["mean_error"], 1) == 0.1, "the drawn SKUs of the study are not too steep by about a tenth, as the fixed sentence says")
    need(r["study"]["drawn_skus_with_omega_held"]["weak"]["any omega"]["coverage95"] <= drawn["weak"]["any omega"]["coverage95"], "the coverage of the study's weak SKUs rises with omega held, against the fixed sentence")
    for family in r["trust"]["by_units_a_day"].values():
        need(all(family["suspect days dropped"][band]["plain"]["mean_error"] > 0 for band in ("0 to 0.5", "0.5 to 1")), "slow sellers do not get sizes that are too large, as the fixed sentence says")
    sets = r["trust"]["sets"]
    need(sets.keys() == {*RECOVERIES, "full-size", *VERY_ERRATIC, *WITH_GAPS}, "the study of the fitted sizes is not on the five sets, the two of very erratic sellers and the two with many gaps")
    need(all(10 * sets[name]["plain_size_of_0.5_or_less"]["true"] < sets[name]["item_stores"] for name in (*RECOVERIES, "full-size")), "one of the five sets has many sizes of 0.5 or below, against the fixed sentence")


def decided(events: list[dict], decision: str | None, fitted: SimpleNamespace) -> None:
    """A fit of recorded sales needs T2.4's decision on the selected specification, filed after the fit had ended."""
    if fitted.record["data_origin"] == fit.ORIGIN[True]:
        return need(decision is None, "a fit of simulated sales has no decision on its specification")
    found = [e for e in events if e["type"] == "decision" and e["data"]["id"] == decision]
    need(len(found) == 1 and found[0]["data"]["task"] == "T2.4" and found[0]["ts"] > fitted.ended,
         "a fit of recorded sales needs --decision with T2.4's decision on the selected specification, filed after the fit had ended")


# ---------------------------------------------------------------- figures in print
def dec(digits: int, sign: str = ""):
    return lambda x: f"{round(x, digits) + 0.0:{sign}.{digits}f}"  # + 0.0: no minus before a zero


def pct(x: float, digits: int = 1) -> str:
    return f"{100 * x:.{digits}f}%"


def closed(t: dict) -> bool:
    return t.get("says") == fit.TOO_FEW


def listed(xs: list[str]) -> str:
    return " and ".join([*([", ".join(xs[:-1])] if xs[1:] else []), *xs[-1:]])


def cell(t: dict, key: str, how=str) -> str:
    """A figure of a table. Only a closed table may lack one, and one beside a closed table its number of items (fit.published)."""
    need(key in t or closed(t) or key == "items", f"a record has no {key!r} and does not say why")
    return NOT_SHOWN if key not in t else "none" if t[key] is None else how(t[key])


def inside(t: dict, *keys: str) -> dict:
    """The table at these keys, or the closed one that it lies in."""
    for key in keys:
        if closed(t):
            return t
        t = t[key]
    return t


def share(t: dict) -> str:
    """A share of days (fit.some_days), which a record rounds to three decimals."""
    if t.get("items") == 0:
        return "none"
    if "share" not in t or closed(t):
        return NOT_SHOWN
    return pct(t["share"]) if t["share"] >= 0.0005 else "less than 0.05%" + ("" if "items" in t else " or none")


def share_of_kind(t: dict, kind: str) -> str:
    """The same for a table with a "by_kind": none is 0 items of the kind, and small kinds close the share."""
    kinds = t.get("by_kind", {})
    return "none" if kinds.get(kind, {}).get("items") == 0 else NOT_SHOWN if any(map(closed, kinds.values())) else share(t)


def end(x: float | None) -> str:
    """An end of an envelope, a factor. fit.factor writes one without a limit as e to the power of 700 or more."""
    return "none" if x is None else "no end" if not math.exp(-fit.HUGE) < x < math.exp(fit.HUGE) else f"{x:.2f}"


def quantiles(t: dict, how) -> list[str]:
    """Of five values a record has the median only (fit.summary)."""
    if closed(t) or not t or t.get("items") == 0:
        return ["none" if not closed(t) else NOT_SHOWN] * len(QUANTILES)
    need("median" in t, "a distribution without its median")
    return [how(t[q]) if q in t else "-" for q in QUANTILES]


def about(t: dict, limit: float) -> str:
    """What share of a distribution lies at or below a value, as far as its quantiles tell."""
    below, above = [p for q, p in QUANTILES.items() if q in t and t[q] <= limit], [p for q, p in QUANTILES.items() if q in t and t[q] > limit]
    return f"about {max(below)}% to {min(above)}%" if below and above else f"at least about {max(below)}%" if below else f"at most about {min(above)}%"


def mass(t: dict, unit: float) -> str:
    """env_spec 5.2's truncated mass: the mean, with the smallest and the largest in brackets, in per cent. unit: what 1 is, in per cent."""
    mean, smallest, largest = ("less than 0.05%" if unit * t[k] < 0.05 else f"{unit * t[k]:.1f}%" for k in ("mean", "smallest", "largest"))
    return f"{mean} ({smallest} to {largest})"


def table(head, rows) -> str:
    line = lambda cells: f"| {' | '.join(str(c).replace('|', chr(92) + '|') for c in cells)} |"
    return "\n".join([line(head), "|---" * len(head) + "|", *map(line, rows)])


def bullets(*lines: str) -> str:
    return "\n".join(f"- {line}" for line in lines)


def words(spec: dict) -> str:
    return (f"the {'zero-inflated ' if spec['zero_inflated'] else ''}negative binomial with {('no season', 'one seasonal harmonic', 'two seasonal harmonics')[spec['harmonics']]}, "
            f"events by {spec['events'].removeprefix('event_')} and {'an effect on the ' + str(spec['leads']) + ' days before an event' if spec['leads'] else 'no effect before an event'}")


# ---------------------------------------------------------------- the sections
def signs(f: dict) -> dict[str, bool | None]:
    """Whether each of the two signs is there. None: the open record cannot say."""
    groups, lift = f["level_correlation"].values(), f["deep_discounts"]["0.50 to 0.70"]
    first = any(x["largest"] > CORRELATION for x in groups if x.get("largest") is not None)
    return {"level_correlation": first or (None if any(map(closed, groups)) else False), "largest_lift": lift["largest_lift"] >= NEAR_THE_CAP if "largest_lift" in lift else None}


def two_treatments(f: dict) -> SimpleNamespace:
    """The sources and the departments' elasticities with the suspect days dropped and kept, and what section 9 of the page asks of them."""
    counts, open_ones = [f["source_counts"][kind] for kind in ("primary", "keeps_suspect_days")], [d for d in f["departments"] if not closed(inside(d, "reference_effect", "keeps_suspect_days"))]
    beta = {d["dept"]: [d["reference_effect"][kind]["beta_d"] for kind in ("primary", "keeps_suspect_days")] for d in open_ones}
    low = [c["edge_inelastic"] + c["wrong_sign"] for c in counts]
    part = abs(counts[0]["data"] - counts[1]["data"]) <= 5 and counts[1]["wrong_sign"] - counts[0]["wrong_sign"] >= 10 and bool(beta) and all(a < -1 and b > -0.5 for a, b in beta.values())
    return SimpleNamespace(counts=counts, beta=beta, small=len(beta) < len(f["departments"]), low=low, part=part, inelastic=all(2 * x > counts[0]["items"] for x in low))


def scored(f: dict) -> SimpleNamespace:
    """How many of the held-out days were scored, and at least how many of the others, in per cent, are suspected stockouts. The record does
    not divide them, but has the share of all the fit's days that were set aside for their price, to three decimals."""
    dev, n, away = next(w for w in f["windows"] if w["split"] == "dev"), f["dispersion_limits"]["train_and_dev"]["item_stores"], f["days"]["outside_span"].get("share")
    whole, days = n * (dev["last_day"] - dev["first_day"] + 1), f["holdout_checks"]["days"]  # the items are listed throughout (protocol 3.4)
    price = None if away is None else (away + 0.0005) * n * dev["last_day"]
    return SimpleNamespace(days=days, whole=whole, rest=whole - days, price=price, suspect=None if price is None or price >= whole - days else math.floor(100 * (1 - price / (whole - days))))


def go_together(f: dict) -> bool:
    """Whether the residuals of days that lie apart are correlated, at every distance that was looked at."""
    return all(x > 0 for x in f["holdout_checks"]["residual_autocorrelation"].values())


def mostly_lasting(f: dict) -> bool:
    """Whether most days off the reference price come from lasting changes, in each open department."""
    off = [d["share_off_reference"] for d in f["departments"] if not closed(d)]
    return bool(off) and all("share" in x[kind] for x in off for kind in ("lasting", "other")) and all(x["lasting"]["share"] > x["other"]["share"] for x in off)


def overridden(r: dict) -> tuple[int, str]:
    """How many SKUs have a precise estimate that the band overrides, if env_spec 5.2's second fixed sentence applies, and the words for it:
    at least those of the open sources, if the number over all is closed."""
    whole, among = r["counts"]["outside_the_band"], sum(x.get(PRECISE, 0) for x in r["counts"]["by_source"].values())
    n = whole.get(PRECISE, among) if r["fit"]["questions_for_hari"]["sources"] else 0
    return n, str(n) if PRECISE in whole else f"at least {n}"


def resting(r: dict) -> list[str]:
    """How many of the `data` SKUs and of the precise ones at the inelastic edge rest on their department, as far as it is open."""
    f, there, none = r["fit"], r["counts"]["precise_at_the_inelastic_edge"], lambda x: x or "none"
    data = f["source_counts"]["primary"]["data"]
    return [*([f"{none(f['not_data_share']['data_skus']['rest_on_the_department'])} of the {data}"] if data >= fit.FEW else []),
            *([f"{none(there['rest_on_the_department'])} of the {there['items']} precise ones at the inelastic edge"] if "says" not in there and there["items"] else [])]


def answer(r: dict) -> str:
    return f" {REVIEWED}Hari has answered it ({r['answered'][0]}, event {r['answered'][1]})." if r.get("answered") else ""


def in_short(r: dict) -> list[str]:
    f, study = r["fit"], r["study"]["estimated"]["department"]["log"]
    (c, other), cover, asked = two_treatments(f).counts, f["holdout_checks"]["coverage_by_pit"], [QUESTIONS[q][0] for q, yes in f["questions_for_hari"].items() if yes]
    held, (against, so_many) = scored(f), overridden(r)
    there = [{True: "is there", False: "is not there", None: "cannot be told from the open record"}[x] for x in signs(f).values()]
    return [bullets(
        f"**{'A check on the standard errors' if r.get('check', {}).get('too_many_corners') else 'One check'} failed, and nothing was changed for it.** Where prices seldom move, the standard errors of the price response are too small. On simulated sales made hard on purpose, their 95% intervals held the true value for {pct(study['coverage95'])} of the items whose estimate rests on their department. At least {COVERAGE:.0%} had been asked. That is no lower bound (6.3)."
        + (f" {REVIEWED}it bears on estimates that rest on their department: {listed(resting(r))} do (6.1 to 6.3)."
           + (f" For the {c['data']} `data` SKUs that does not make their standard errors safe: estimates that rest on their own prices had intervals a little too narrow"
              + (", and the days are not independent, so 6.3 finds their standard errors probably too small too." if go_together(f) else ".") if c["data"] else "") if resting(r) else ""),
        f"**The model** is {words(f['selected']['spec'])}. A rule fixed beforehand chose it among 24 (section 3). {REVIEWED}its 50% and 80% intervals held {pct(cover['0.5'])} and {pct(cover['0.8'])} of the scored days, which are {pct(held.days / held.whole)} of the held-out days. "
        + ("The others were left out as suspected stockouts, that is, because nothing was sold on them for many days in a row, or because of their price (section 4)." if held.suspect is None else f"The others were left out, at least about {held.suspect}% of them as suspected stockouts, that is, because nothing was sold on them for many days in a row (section 4)."),
        f"**Price response.** For {c['data']} of the {c['items']} SKUs the elasticity comes from the data. For the other {c['items'] - c['data']} it is an assumption (6.1). "
        + (f"{REVIEWED}{so_many} of these have an estimate that is precise enough, but it lies outside the assumed margin band, which overrides it (6.1). " if against else "")
        + f"{AFTER}with the suspect days kept, {other['data']} SKUs instead of {c['data']} would be `data`, and {other['wrong_sign']} estimates instead of {c['wrong_sign']} would lie above zero (6.1).",
        f"**Two signs that a ruling made before the fit was wrong.** The first {there[0]}, and the second {there[1]} (section 8).",
        f"**Suspected stockout days and how erratic demand is.** The trigger of D-0445 {'fires' if r['sizes']['trigger']['fires'] else 'does not fire'} (section 7). {AFTER}{share(f['days']['suspect'])} of the listed days are flagged (section 5).",
        f"**Questions for Hari before G2.** {f'{len(asked)} of the five: ' + '; '.join(asked) if asked else 'None of the five arises'} (section 11).{answer(r)}",
        (f"{REVIEWED}written on 29 December 2026, with the result of the check known, as is the change of the first point's opening words. **The check on corners fired**, its verdict stands, and the draws were not narrowed (section 9)." if r["check"]["too_many_corners"] else "**The check on the train and dev worlds** is in section 9.") if "check" in r else "**Still missing:** the check on the train and dev worlds, which do not exist yet. G2 cannot pass before it (section 9).")]


def data_and_rules(r: dict, operating: dict) -> list[str]:
    f, labels = r["fit"], Counter(x["label"] for x in operating["parameters"])
    n, files, stores, items, band = f["inputs"]["counts"], f["inputs"]["sha256"], f["stores"], f["items"], f["classification_band"]
    span = lambda ends: f"{ends[0]:.2f} to {ends[1]:.2f}"
    return [
        f"**Sales and prices.** `{f['inputs']['folder']}`: {n['series']:,} series of {n['items']:,} items at {n['stores']} stores over {n['days']:,} days, and {n['price_rows']:,} weekly prices.",
        table(("File", "SHA-256"), files.items()),
        f"**Stores.** The model was fitted on {', '.join(stores['train_dev'])}. The test stores {', '.join(stores['test'])} have a fit of their own demand levels, and every number of it stays closed until protocol 3.5 (L3) opens it. {stores['reserve']} is in reserve.",
        "**Windows.** " + "; ".join(f"{w['split']}: days {w['first_day']} to {w['last_day']}, from {w['start_date']}" for w in f["windows"]) + ".",
        f"**Items.** Of {items['foods']:,} Foods items, {items['listed_throughout']:,} are listed throughout. Protocol 3.4 takes {items['chosen']} of them, and they are the simulator's SKUs."
        + (f" That is {items['shortfall']} fewer than planned, which is a deviation (protocol 12)." if items["shortfall"] else "")
        + f" {REVIEWED}these are items with a price record in every week of days {f['windows'][0]['first_day'] - 7 * R_REF} to {n['days']:,} at every store but the one in reserve, and with a sale on at least 10% of the train windows' days at the stores of the fit. "
        f"They are ranked by sales and split into five groups of equal size, and a hash takes ten of each. Only {items['listed_throughout']:,} of the {items['foods']:,} pass the first condition, so the {items['chosen']} are long-lived products. "
        "That condition reads the price records of the test windows, but no sale in them.",
        "**Fixed before any recorded sale was read:**",
        bullets(f"The margin band that sorts the elasticities ({band['parameter']}): {span(band['perishable'])} of the list price for perishables and {span(band['non_perishable'])} for the others ({band['decision']}, event {band['ledger_seq']}). It is an assumption.",
                f"The rule that chooses the model. {f['criterion']['rule']} ({', '.join(f'''{d['decision']}, event {d['ledger_seq']}''' for d in f['criterion']['decisions'])}).",
                f"The operating values, `{fit.OPERATING.relative_to(fit.ROOT)}`, written under env_spec {operating['spec']['version']} and protocol {operating['protocol']['version']}. The fit was made under the amended texts. No value of the {len(operating['parameters'])} rows changed.",
                f"Of these {len(operating['parameters'])} parameters {labels['DATA']} are fitted here, {labels['CITED']} is cited from the literature, and {labels['ASSUMPTION']} are assumptions with a range. Section 13 lists them. "
                f"{REVIEWED}one of the {labels['DATA']} is the elasticity (P11), and it is fitted for {f['source_counts']['primary']['data']} of the {f['source_counts']['primary']['items']} SKUs only. The other {f['source_counts']['primary']['items'] - f['source_counts']['primary']['data']} take an assumption (6.1).")]


def candidates(r: dict, decision: str | None) -> list[str]:
    f = r["fit"]
    rows, chosen, best = f["candidates"], f["selected"], max(c["score"] for c in f["candidates"])
    leading = [c["score"] for c in rows if c["score"] >= best - fit.MARGIN]
    near, order = len(leading), sorted(range(len(rows)), key=lambda i: -rows[i]["score"])
    spec = lambda s: ("zero-inflated" if s["zero_inflated"] else "negative binomial", s["harmonics"], s["events"].removeprefix("event_"), s["leads"])
    return [f"**Selected: {words(chosen['spec'])}.** " + (f"No other specification lies within {fit.MARGIN} nats of its score, the highest." if near == 1 else
                f"{near} specifications lie within {fit.MARGIN} nats of the highest score, {best:.5f}, and the rule takes the one of them with the fewest parameters.") + (f" {decision} records the choice." if decision else "")
            + (f" {REVIEWED}the scores of these {near} differ by at most {best - min(leading):.5f}, so they say little about which of them is right." if near > 1 else ""),
            table(("Count family", "Harmonics", "Events by", "Days before an event", "Score", "Parameters", *(f"`{s}`" for s in SOURCES)),
                  [(*(("**selected:** " + spec(rows[i]["spec"])[0], *spec(rows[i]["spec"])[1:]) if rows[i]["spec"] == chosen["spec"] else spec(rows[i]["spec"])), dec(5)(rows[i]["score"]), rows[i]["parameters"],
                    *(f["source_counts"]["candidates"][i][s] for s in SOURCES)) for i in order]),
            ("The score is the mean log predictive probability of one held-out day of an item-store, in nats. The last five columns are the SKUs of each source (6.1) that this specification's fit to the days before the held-out window would give. Only the selected one's later fit to all days sets the sources. "
            f"{REVIEWED}only the scored days of section 4 count in it, so long runs without a sale had no say in the choice."),
            "Every fit converged. One that does not would have stopped the run (env_spec 5.3, item 7)."]


def held_out(r: dict) -> list[str]:
    h, dev = r["fit"]["holdout_checks"], next(w for w in r["fit"]["windows"] if w["split"] == "dev")
    lags, held, n, apart = h["residual_autocorrelation"], scored(r["fit"]), r["fit"]["items"]["chosen"], [*h["residual_autocorrelation"]]
    return [f"The selected specification was fitted to the days before the dev window and scored on days {dev['first_day']} to {dev['last_day']}: {h['days']:,} days of item-stores. No limit was set beforehand, so none of these figures is called passed or failed.",
            f"{AFTER}these figures are for the {h['days']:,} of the {held.whole:,} days of these item-stores that the rules for suspected stockouts and for prices leave in.",
            f"{REVIEWED}the other {held.rest:,} were left out as suspected stockouts, which the rule picks by their own zero sales (section 5), or because of their price. The open record does not say how many by which. "
            + ("" if held.suspect is None else f"Over all days of the fit prices set aside at most about {round(held.price, -2):,.0f}, so at least about {held.suspect}% of the {held.rest:,} are suspected stockouts. ")
            + "So these figures say nothing about how well the model predicts long runs without a sale. And if such runs were genuine, even a right model would not give the last column on the days that remain.",
            table(("Check", "Found", "If the model were right"), [
                *((f"Coverage of the central {float(p):.0%} interval, a count's jump at an end shared out", pct(h["coverage_by_pit"][p]), f"{float(p):.0%}") for p in ("0.5", "0.8")),
                *((f"Days inside the whole-number {float(p):.0%} interval", pct(h["coverage_by_interval"][p]), pct(h["coverage_by_interval_expected"][p])) for p in ("0.5", "0.8")),
                ("Mean squared Pearson residual", dec(3)(h["pearson_dispersion"]), "1"), ("Mean Pearson residual", dec(3, "+")(h["mean_pearson_residual"]), "0"),
                *((f"Correlation of residuals {lag} day{'s' * (lag != '1')} apart", dec(3, "+")(v), "0") for lag, v in lags.items()),
                ("Probability integral transform, share of days in each tenth", ", ".join(map(pct, h["pit_histogram"])), "10% each")]),
            (f"{REVIEWED}these figures have no standard error. One clustered by item needs sums by item, which the fit did not keep. They rest on {n} items at {len(r['fit']['stores']['train_dev'])} stores in one window of {dev['last_day'] - dev['first_day'] + 1} days, "
            f"{'and the residuals of its days are correlated, ' if go_together(r['fit']) else ''}so the number of days overstates how much was seen. The same window chose this specification among the {len(r['fit']['candidates'])} (section 3), so it is no independent test of it."),
            *([f"{REVIEWED}which way the departures go: on the scored days sales came out on average {'lower' if h['mean_pearson_residual'] < 0 else 'higher'} than predicted and {'more' if h['pearson_dispersion'] > 1 else 'less'} spread out, both measured in each day's own spread (Pearson residuals). That does not show that total units were {'lower' if h['mean_pearson_residual'] < 0 else 'higher'}. Coverage near its nominal value does not show that."]
              if h["mean_pearson_residual"] and h["pearson_dispersion"] != 1 else []),
            *([f"{REVIEWED}the residuals of days that lie {', '.join(apart[:-1])} and {apart[-1]} days apart go together. The simulator draws each day by itself (env_spec 17, L6), so sales over several days should vary more in the recorded store than in the simulated one."] if go_together(r["fit"]) else [])]


SUSPECT = ("The fit leaves out runs of days without a sale that are too long to be chance, as suspected stockouts. Some of them are genuine. On simulated sales without stockouts this moved the fitted elasticities towards zero and raised expected demand. "
           "On simulated sales with extra zeros it also made the zero shares too low, so the simulated stores get fewer days without demand than the truth. An estimate that leaves the margin band this way is set to its inelastic edge. "
           "The simulated price response is then stronger than the data say, which favours the arms that price most, in the direction of H1 and H2 if those are the trained policies.")


BOTH_FITS = ("Runs of days without a sale that are too long to be chance for a Poisson seller are left out of the fit as suspected stockouts. Where such runs are genuine, slow and erratic sellers get a dispersion size that is too large, "
             "and their simulated demand is less erratic than the truth. Where they are stockouts, leaving them out is right. The sales cannot tell the two apart, so we give the sizes of both fits.")  # D-0445, point 6


NO_NET = ("at the same book margin, a price response that is too strong makes price cuts worth more than they are and price rises worth less. "
          "Which of the two is larger is not known")
ON_THE_LEAN = (f"{REVIEWED}written on 29 December 2026. The lab's present reading of the words quoted here on which arms gain: {NO_NET}, so no net lean follows from them. "
               "D-0580 drafts the correction of env_spec 5.2 and L4.")


def suspect_days(r: dict) -> list[str]:
    d, others, both, parts = r["fit"]["days"], [x["share_of_listed_days_flagged"] for name, x in r["trust"]["sets"].items() if name not in WITH_GAPS], two_treatments(r["fit"]), (("elasticity", "elasticity"), ("window_level", "log of expected demand"), ("zero_share", "zero share"), ("log_dispersion", "log of `k`"))
    sets, genuine = r["trust"]["sets"], [x["share_of_listed_days_flagged"] for name, x in r["trust"]["sets"].items() if name in RECOVERIES and not x["stockouts"]]
    wild = sets[VERY_ERRATIC[0]]
    worst = [wild["price"][HOW[how]]["elasticity"]["fitted_minus_true"]["mean_error"] for how in HOW]
    return [table(("Share of the listed days", "All SKUs", *CLASS.values()),
                  [(name, share(d[key]), *(share(inside(d["by_class"][c], key)) for c in CLASSES)) for key, name in (("suspect", "left out as a suspected stockout"), ("outside_span", "set aside because of the price"))]),
            f"A price outside 0.50 to 1.20 of the reference price sets a day aside. Item-stores with no sale at all in these days: {d['item_stores_with_no_sale']}. How many of the suspect runs are genuine cannot be told from sales.",
            f"> {SUSPECT}", *([f"{AFTER}in this fit it is the other way round. With these days dropped the fitted price response is much stronger than with them kept (6.1)." + (f" {REVIEWED}that is said of the departments shown there." if both.small else "")] if both.part else []), ON_THE_LEAN,
            (f"{REVIEWED}the rule behind these words. A run of listed days without a sale is left out if it is at least max(7, ceil(ln(100) / m)) days long, where m is the item-store's mean daily sales (env_spec 5.3, item 2). "
            "A Poisson seller with that mean on every day would begin so long a run on a given day with a probability of at most 1%. So \"too long to be chance\", here and in section 7, says too much. The rule flags too many runs, for two reasons that env_spec names. "
            "Demand more erratic than Poisson has longer runs. And the 1% holds for each starting day, so over the hundreds of days of a series the chance of at least one such run is much higher. "
            f"On simulated sets without a stockout every flagged day is genuine: {pct(min(genuine))} to {pct(max(genuine))} of the listed days in {('none', 'one', 'two', 'three', 'four')[len(genuine)]} of them, and {pct(wild['share_of_listed_days_flagged'])} in the one with very erratic demand."),
            f"{REVIEWED}how many of these runs the fitted model itself would make by chance has not been looked at. Such a description was agreed (event 4339, point 3) and is postponed (event 4494). It would set nothing.",
            "The size of these errors, as the mean of fitted minus true. The worlds take the fit that drops suspect days:",
            table(("Simulated set", "Of", "Suspect days dropped", "Kept"), [(name, what, *(dec(3, "+")(r[name]["errors"][how][key]["mean_error"]) for how in ("primary", "keep")))
                  for name in RECOVERIES for key, what in parts if key in r[name]["errors"]["primary"]]
                  + [(name, what, *(dec(3, "+")(x["mean_error"]) for how in HOW.values() for x in [get(sets[name]["price"][how])])) for name in VERY_ERRATIC for what, get in
                     (("elasticity", lambda t: t["elasticity"]["fitted_minus_true"]), ("log of expected demand", lambda t: t["expected_demand"]))]),
            "The simulated sets: " + "; ".join(f"{name}: {what}" for name, what in RECOVERIES.items()) + ". An elasticity's error above zero is one towards zero. In recovery-seldom most of it comes from the seldom price changes, since it is there with the days kept too.",
            (f"{REVIEWED}the two sets of very erratic sellers (section 7) stand here and in the tables below. The first two versions of this report left them out, though the figures were on file. "
            f"In the set {VERY_ERRATIC[0]} every flagged run is genuine, and the mean error of the elasticity is {dec(3, '+')(worst[0])} in the fit that the worlds take and {dec(3, '+')(worst[1])} in the other."),
            f"{AFTER}this fit flags {share(d['suspect'])} of the listed days as suspected stockouts. The seven simulated sets without many gaps had {pct(min(others))} to {pct(max(others))}."
            + (" The errors measured on them may be too small for this fit." if d["suspect"]["share"] > max(others) else ""),
            *with_many_gaps(r["trust"])]


def an_error(t: dict) -> tuple[str, str]:
    """A mean error with its standard error, and the root mean square."""
    return (f"{dec(3, '+')(t['mean_error'])} ± {dec(3)(t['standard_error'])}", dec(2)(t["rms_error"])) if t["n"] else ("none", "none")


def with_many_gaps(trust: dict) -> list[str]:
    """D-0477 and event 4376: the two sets beside the four recoveries and the two sets of very erratic sellers. No reading of the figures."""
    sets, both = {name: trust["sets"][name] for name in (*WITH_GAPS, *RECOVERIES, *VERY_ERRATIC)}, trust["skus_in_both_sets_with_gaps"]
    low, price, shares = sets[WITH_GAPS[1]]["gaps"], {name: x["price"] for name, x in sets.items()}, [sets[name]["share_of_listed_days_flagged"] for name in WITH_GAPS]
    elasticity = lambda t: (*an_error(t["fitted_minus_true"]), *an_error(t["log_of_fitted_over_true"]))
    heads = ("Fitted minus true elasticity, all SKUs", "Root mean square", "Log of fitted over true", "Root mean square")
    dark = [(name, sets[name]["gaps"]["share_of_series_with_more_than_half_of_the_days_in_gaps"]) for name in WITH_GAPS]
    return [(f"**Two simulated sets with many gaps.** Added after the read (D-0477), with all that follows in this section, and made after it. In the other simulated sets the stockouts, where there are any, begin on random days. So in two more sets every series has {low['gaps_per_series']} gaps, or as many as it has room for, in which nothing is sold. Each is twice as long as the shortest run that the rule flags there. "
            f"The two have the same true values, prices and gap lengths. In {WITH_GAPS[0]} the gaps begin on any day. In the second set, {WITH_GAPS[1]}, a gap began at a low price wherever there was room for one, which was {pct(low['share_that_begin_at_a_low_price'])} of them. The rest fell at random. So the set shows less of the effect than gaps that all begin at low prices would. "
            "The number of gaps is the smallest at which the rule flags as many of the listed days as in the recorded sales, in both sets. That share is the only number taken from the recorded sales. The two sets say how wrong each fit is if the runs are gaps. They cannot say that those of the recorded sales are."),
            table(("Simulated set", "Listed days flagged", "Of these in a gap", "Gaps that begin at a low price", "Gap days with a low price", "Low-price days in a gap"),
                  [(name, pct(x["share_of_listed_days_flagged"]), pct(x["share_of_these_in_a_gap"]), *(pct(x["gaps"][key]) if "gaps" in x else "-" for key in
                    ("share_that_begin_at_a_low_price", "share_of_gap_days_with_a_low_price", "share_of_low_price_days_in_a_gap"))) for name, x in sets.items()]),
            *(["The flagged shares of the two sets lie more than one percentage point apart."] if abs(shares[0] - shares[1]) > 0.01 else []),
            *(f"In {name} gaps fill more than half of the listed days in {pct(x)} of the series." for name, x in dark if x > 0.05),
            "The errors of both fits, as mean ± standard error. The logarithm leaves out the SKUs whose fitted elasticity is not below zero:",
            table(("Simulated set", "Suspect days", *heads, "Left out", "Median `s_i`", "Log of plain size", "Root mean square", "Log of expected demand", "Root mean square"),
                  [(name, how, *elasticity(t["elasticity"]), t["elasticity"]["fitted_minus_true"]["n"] - t["elasticity"]["log_of_fitted_over_true"]["n"], dec(3)(t["median_s"]), *an_error(t["plain_size"]), *an_error(t["expected_demand"]))
                   for name, x in price.items() for how, key in HOW.items() for t in [x[key]]]),
            "The departments' responses to price, `beta_d` to a day's price and `rho` to the reference price:",
            table(("Simulated set", "Department", *(f"`{key}`, {what}" for key in ("beta_d", "rho") for what in ("true", *HOW))),
                  [(name, d, *("none" if (v := x[what]["departments"][d][key]) is None else dec(2)(v) for key in ("beta_d", "rho") for what in ("the truth", *HOW.values()))) for name, x in price.items() for d in x["the truth"]["departments"]]),
            "The SKUs of each source, and those that the true elasticities would give if they were known exactly:",
            table(("Simulated set", "Suspect days", *(f"`{s}`" for s in SOURCES)), [(name, how, *(x[key]["sources"][s] for s in SOURCES)) for name, x in price.items() for how, key in {"the truth": "the truth", **HOW}.items()]),
            *([f"The fits of the two sets have the same {both['skus']} SKUs."] if "elasticity_over_these" not in both else
              [f"The fits of the two sets have {both['skus']} SKUs in common. The errors of the elasticities over these:",
               table(("Simulated set", "Suspect days", *heads), [(name, how, *elasticity(x[key])) for name, x in both["elasticity_over_these"].items() for how, key in HOW.items()])])]


def second_sentence(r: dict) -> str:
    """env_spec 5.2's words above its threshold, with the conditions that stand under them (section 13 of the page)."""
    f, counts, (over, so_many) = r["fit"], r["counts"], overridden(r)
    c, dependent = f["source_counts"]["primary"], go_together(f)
    n, data, edge = c["items"], c["data"], sum(c[s] for s in EDGE)
    vague = n - data - over if PRECISE in counts["outside_the_band"] else 0  # closed: at least so many are precise, and no number may stand for the others
    rest = resting(r)
    return (f"For {n - data} of the {n} SKUs, elasticity is an assumption, and the paper's pricing findings rest on that assumption. We take an elasticity from the data only if its estimate lies inside our assumed margin band and is precise, that is, at least about twice its standard error."
            + (f" {edge} estimates fell outside the band or had the wrong sign, and are set at its edge." if edge else "")
            + (" Some of these may be precise all the same, and we would then replace an answer of the sales by the edge of our assumed band." if edge in range(1, fit.FEW) else
               f" {so_many[0].upper()}{so_many[1:]} of these were precise all the same. There the sales gave an answer, and we replace it by the edge of our assumed band." if over else "")
            + (f" {c['weak']} estimates lay inside the band but were not precise, and are set at the estimate." if c["weak"] else "")
            + (f" For {vague} of the {n - data} altogether the standard error is more than half the size of the estimate. That limit is relative: an estimate near zero can miss it although its whole interval lies outside our band." if vague else "")
            + " The precision goes by the standard error that the fit states."
            + (f" That one treats days as independent, and the residuals of this fit are not, so it is probably too small{f', also for the {data} SKUs whose elasticity comes from the data' if data else ''}." if dependent else "")
            + f" On simulated sales with few price changes it was too small{' as well' if dependent else ''}, a little for estimates that rest on the SKU's own prices and clearly for those that rest on its department{f'; {listed(rest)} do' if rest else ''} (6.3). "
            "A small standard error also does not make an estimate right: prices were not set by an experiment, and the estimates depend on how suspected stockout days are treated.")


def the_lean(c: dict) -> str:
    """Which way the assumption leans, in env_spec 5.2's words."""
    low, high, wrong = (c[s] for s in EDGE)
    return " ".join([*([(f"For {low} of these SKUs the estimate was less price-sensitive than the assumed margin band allows, and for {wrong} it had the wrong sign. The simulator sets them all at the least price-sensitive edge of the band, so they respond to price more strongly than their estimates say. "
                        "This raises the value of active pricing, and can favour the arms that price most.")] if low + wrong else []),
                     *([f"For {high} SKUs the estimate was more price-sensitive than the band allows. They are set at its most price-sensitive edge, so they respond less strongly than their estimates say."] if high else [])])


def paper_says(r: dict) -> list[str]:
    """The paper's paragraphs: env_spec 5.2's first or second fixed sentence, with the fourth if it applies, and under the second which way it leans."""
    f, second = r["fit"], r["fit"]["questions_for_hari"]["sources"]
    c, on_dept = f["source_counts"]["primary"], f["not_data_share"]["data_skus"]
    n, data, edge = c["items"], c["data"], sum(c[s] for s in EDGE)
    text = (second_sentence(r) if second else
            f"Own-price elasticities are calibrated to the data, pooled within department where the calibration pools, for {data} of the {n} SKUs: their estimates lie inside the assumed margin band and are at least about twice their standard error. "
            f"For the other {n - data}, the elasticity is an assumption. {edge} estimates fell outside the band or had the wrong sign, and are set at its edge. {c['weak']} lay inside it but were less precise, and are set at the estimate.")
    few = data in range(1, fit.FEW)
    if few or on_dept["rest_on_the_department"]:
        text += (f" Of the {data} SKUs whose elasticity counts as calibrated, {'some may' if few else on_dept['rest_on_the_department']} take it mainly from the other items of their department. Their standard errors treat the spread between items as known and are probably too small, "
                 "so for them an estimate of twice its standard error is weaker evidence than it looks.")
    return [text, *filter(None, [the_lean(c) if second else ""])]


def third_sentence(r: dict) -> str:
    c, drawn, level = r["fit"]["source_counts"]["primary"], r["check"]["truncated_mass"], r["worlds"]["truncated_mass"]["level"]
    others = (" How much they leave out for the others is not shown, since only one to four SKUs are drawn." if closed(drawn) else "")
    if not closed(drawn) and drawn["items"]:  # the range is the worlds' run's, which is open; the check's record keeps the mean only
        theirs = r["worlds"]["truncated_mass"]["elasticity"]
        need(abs(100 * drawn["mean"] - theirs["mean"]) < 0.051, "the worlds' run and the check give other truncated masses")
        others = f" For the others, they leave out {mass(theirs, 1)} of the stated uncertainty."
    return f"For the {sum(c[s] for s in EDGE)} SKUs set at a band edge, the nominal worlds carry no uncertainty in elasticity at all.{others} For demand levels, the nominal worlds leave out {mass(level, 1)} of the stated uncertainty."


def under_the_sentence(r: dict) -> list[str]:
    """What stands under the fixed sentence of 6.1: env_spec 5.2's table and words on both treatments of the suspect days, and what they do not say (sections 9 and 13 of the page)."""
    f, b, second = r["fit"], two_treatments(r["fit"]), r["fit"]["questions_for_hari"]["sources"]
    whole, by_source, there, both = (r["counts"][x] for x in ("outside_the_band", "by_source", "precise_at_the_inelastic_edge", "data_in_both_fits"))
    (c, other), more = b.counts, b.low[1] > b.low[0]
    row = lambda name, k: (name, *(b.counts[k][s] for s in SOURCES), sum(b.counts[k][s] for s in EDGE), *(dec(2)(x[k]) for x in b.beta.values()))
    precise = ["-" if s not in EDGE else by_source[s].get(PRECISE, NOT_SHOWN) for s in SOURCES] + [whole.get(PRECISE, NOT_SHOWN)]
    outermost = -(1 / max(f["classification_band"][x][1] for x in ("perishable", "non_perishable"))) / 3  # protocol 8.1: s_b = 1/3, at the smaller inelastic edge
    gone = [what for what, holds in (("that the residuals are not independent", go_together(f)), ("that the number of `data` SKUs hardly moves while the wrong signs and the price response do", b.part),
                                     ("that most SKUs respond more strongly in the simulator under both treatments", b.inelastic), ("that more SKUs do so with the days kept", more or not b.inelastic)) if not holds]
    return [f"{AFTER}both treatments of suspected stockout days, by the SKUs of each source and the departments' elasticities `beta_d`{', without a department of one to four items' if b.small else ''}:",
            table(("Suspect days", *(f"`{s}`" for s in SOURCES), "The last three together", *b.beta), [row("dropped (the fit that counts)", 0), ("of these, with an `s_i` of 0.5 or less", *precise, *("-" for _ in b.beta)), row("kept", 1)]),
            *(["A number that is not shown belongs to one to four SKUs, or would tell something of them (D-0329)."] if NOT_SHOWN in precise else []),
            f"{'> ' if second else AFTER}The counts depend on how suspected stockout days are treated, which we fixed before we saw the sales. With them dropped, {c['data']} SKUs count as `data`, {c['edge_inelastic']} lie at the inelastic edge, {c['edge_elastic']} at the elastic edge and {c['wrong_sign']} have the wrong sign. "
            f"With them kept it is {other['data']}, {other['edge_inelastic']}, {other['edge_elastic']} and {other['wrong_sign']}."
            + (f" The number of `data` SKUs hardly moves, but that is no sign of stability: the number with the wrong sign goes from {c['wrong_sign']} to {other['wrong_sign']}, and the price response of the {'two larger departments' if b.small and len(b.beta) == 2 else 'departments in the table'} goes from clearly negative to weak or none." if b.part else "")
            + " We cannot say which treatment is right."
            + (f" Under both, most SKUs respond to price more strongly in the simulator than the sales say{', and by more if the suspected days were true days without demand' if more else ''}." if b.inelastic else ""),
            *([f"{AFTER}{'Most' if both['more_than_half'] else 'At most half'} of the {both['items']} `data` SKUs are `data` in both fits. {REVIEWED}the number itself is withheld (D-0497)."] if both["items"] and "says" not in both else []),
            *([f"{REVIEWED}env_spec 5.2 wrote these words for the first fit, and asks for a decision if another fit takes its place. Left out here, because it does not hold: {listed(gone)}."] if second and gone else []),
            *([f"{REVIEWED}how many of the precise ones at the inelastic edge rest on their department (6.2) is not given, because that group or its source has one to four SKUs (D-0329)."] if "says" in there else []),
            *([f"{REVIEWED}written on 29 December 2026. A simulated response that is stronger than the sales say has no known net lean: {NO_NET}, so no direction follows for H1 or H2 (D-0580). The elasticity-down levels of the transfer study are the check on how much the response matters"
               + (", but with the days kept the departments in the table lie beyond its outermost level, a third of the edge value" if b.beta and all(x[1] > outermost for x in b.beta.values()) else "") + "."] if b.inelastic else [])]


def split_by_class(counts: dict) -> list[tuple] | None:
    """env_spec 5.2's rows for P11 and P27: the `data` SKUs and all others, by shelf-life class. None if one of the two has fewer than five SKUs,
    or if a class has fewer others than a source of one to four has SKUs, since that would tell where these are not (D-0500, D-0502)."""
    classes, small = [counts["by_class"][c] for c in CLASSES], [counts[s] for s in SOURCES if s != "data" and counts[s] in range(1, fit.FEW)]
    if any(map(closed, classes)):
        return None
    data, others = [x["data"] for x in classes], [x["items"] - x["data"] for x in classes]
    return [("`data`", sum(data), *data), ("all others", sum(others), *others)] if min(sum(data), sum(others)) >= fit.FEW and min(others) >= max(small, default=0) else None


def sources(r: dict) -> list[str]:
    f = r["fit"]
    counts, test = f["source_counts"], f["not_data_share"]
    split = split_by_class(counts["primary"])
    row = lambda name, t: (name, cell(t, "items"), cell(t, "share", pct), "not shown" if closed(t) else "**yes**" if t["share"] > 0.5 else "no", cell(inside(t, "data_skus"), "share_if_these_count_too", pct))
    others = (("the fit that counts", "primary"), ("with suspect days kept", "keeps_suspect_days"), ("each item on its own", "unpooled"), ("standard errors clustered by item and price week", "primary_clustered"))
    return ["### 6.1 Where each elasticity comes from",
            "A margin at the static best price implies an elasticity, so the assumed margin band allows a band of elasticities. An estimate counts as `data` only inside it.",
            table(("Source", "What it means", "SKUs"), [(f"`{s}`", SOURCE[s], counts["primary"][s]) for s in SOURCES]),
            f"{REVIEWED}protocol 13.1 asks for the SKUs of every source by shelf-life class. That split is left out, because a source of one to four SKUs may give its number of SKUs only and the other rows would tell the rest (D-0500). It gets a row in the deviations table (T7.1a). "
            + ("The two rows that env_spec 5.2 asks for stand by class, `data` (P11) and all other SKUs together (P27):" if split else
               "The two rows that env_spec 5.2 asks for, `data` (P11) and all other SKUs together (P27), are not given by class either, and nor are the rows by class of the test below. One of the two has fewer than five SKUs, or they would tell something of the classes of a source of one to four."),
            *([table(("SKUs", "Number", *CLASS.values()), split)] if split else []),
            "Hari is asked if more than half are not `data`. The last column counts the `data` SKUs that rest on their department (6.2) as not `data` too. It sets nothing.",
            table(("SKUs", "Number", "Not `data`", "More than half", "Not `data`, counted again"), [row("all", test), *([row("perishable", test["by_class"]["perishable"]), row("not perishable", test["by_class"]["non_perishable"])] if split else [])]),
            f"{REVIEWED}env_spec 5.2 has other words for this case since its version 1.8.0 (D-0479, D-0492, D-0510). They were fixed after the read, with the counts of the first fit known, and before any arm had a score. "
            "The first of them replace a sentence that was fixed before the read, which blamed the precision of the data for every SKU that is not `data`, also where the assumed band overrides a precise estimate. The paper says, here and under the table:"
            if f["questions_for_hari"]["sources"] else "The paper says, in the words that env_spec 5.2 fixed:",
            *(f"> {x}" for x in paper_says(r)), *([ON_THE_LEAN] if f["questions_for_hari"]["sources"] else []), *under_the_sentence(r),
            f"The third fixed sentence, on what the worlds leave out, {'stands in section 9 beside its figures' if 'check' in r else 'needs the worlds (section 9)'}.",
            "The sources that other fits of the same specification would have given:",
            table(("Fit", *(f"`{s}`" for s in SOURCES), "No estimate"), [(name, *(counts[key][s] for s in SOURCES), counts[key].get("no_estimate", 0)) for name, key in others]),
            "The clustered standard errors take the spread between the items of a department as known too. If they agree with `s_i`, that says nothing about an `s_i` that is too small because this spread is uncertain. Both stand by SKU in the fit's closed files only."]


def rests_on(r: dict) -> list[str]:
    f = r["fit"]
    drawn, at_floor, counts = f["drawn_skus"], f["drawn_skus_by_omega"]["by_dept"]["at_its_floor"], f["source_counts"]["primary"]
    rows = [(f"`{s}`", counts[s], cell(drawn.get("by_source", {}).get(s, drawn), "rest_on_the_department")) for s in fit.DRAWN] + [("all that are drawn", drawn["items"], cell(drawn, "rest_on_the_department"))]
    moved = lambda d, t: (d["dept"], NOT_SHOWN) if closed(d) else (d["dept"], f"of the items whose price moved on a fitted day, {cell(t, 'items')} of {d['items']}")
    return ["### 6.2 What the estimates rest on",
            "An estimate rests on its item's own prices if they carry at least half of its weight, and on its department otherwise (protocol 8.2).",
            table(("SKUs", "Number", "Resting on their department"), rows),
            table(("Department", "Items", "Elasticity `beta_d`", "Standard error of its log, `s_d`", "Spread between items, `omega_d`", "At its floor"),
                  [(d["dept"], d["items"], cell(d, "beta_d", dec(2)), cell(d, "s_d", dec(3)), cell(d, "omega", dec(3)), cell(f["fits"]["primary"][d["dept"]], "omega_at_floor", lambda x: "**yes**" if x else "no")) for d in f["departments"]]),
            f"Drawn SKUs in a department with its spread at its floor: {cell(at_floor, 'drawn_skus')}. A department with one to four items is not counted there. A spread at its floor does not prove that no solution lies above it. The search at most halves the spread in one step, so it can pass two solutions that lie closer together than that.",
            "How much prices moved. The quantiles are over items:",
            table(("Department", "Behind the figures", "What", *QUANTILES), [(*moved(d, t), name, *quantiles(t, how)) for d in f["departments"] for key, name, how in
                  (("fitted_days_off_reference", "fitted days off the reference price", dec(0)), ("sd_log_price_ratio", "standard deviation of the log price ratio", dec(3))) for t in [inside(d, "price_variation", key)]]),
            f"Items over all departments whose price never left its reference on a fitted day, so that they have no estimate of their own: {f['items_with_no_own_estimate']}.",
            f"{REVIEWED}{f['loadings_floored_at_0']} of the {counts['items']} loadings came out below 0 and were set to 0. A loading is the correlation of an item's estimate with its department's (env_spec 5.2)."]


def standard_errors(r: dict) -> list[str]:
    study = r["study"]
    own, mine = study["estimated"]["own"]["log"], r["fit"]["drawn_skus"]
    first, drawn, held = study["estimated"]["department"]["log"], study["drawn_skus"]["data and weak"], study["drawn_skus_with_omega_held"]["data and weak"]
    everyone, floor = "any omega", "omega at its floor"
    se = lambda x: f"{100 * x['coverage95_se']:.1f} points"
    behind = lambda x: f"standard error {se(x)}, {x['in_departments']} departments"
    return ["### 6.3 How far the standard errors can be trusted",
            "`s_i` is the standard error of the log of an elasticity. It sets how widely a world draws, the ends of the envelope and which estimates count as `data`. These are the figures of a study on simulated sets, in the order that was fixed beforehand:",
            "\n".join(f"{i}. {x}" for i, x in enumerate((
                f"**The criterion.** {study['fitted_sets']} simulated sets have seldom price changes, a hard case on purpose. Of the items whose estimate rests on their department, the 95% intervals of the log of the elasticity held the true value for {pct(first['coverage95'])} ({behind(first)}), and the root mean square z was {first['rms_z']:.2f}. At least {COVERAGE:.0%} and at most {RMS_Z} had been asked, so the criterion failed. This is no lower bound: seldom price changes together with extra zeros or stockouts were not tried, and could be worse.",
                f"**The SKUs that a world draws.** For the items that a world draws it was {pct(drawn[everyone]['coverage95'])} ({behind(drawn[everyone])}) and {drawn[everyone]['rms_z']:.2f}. Both fall short of the nominal values.",
                f"**The spread at its floor.** Where the spread between the items of a department was estimated at its floor, it was {pct(drawn[floor]['coverage95'])} ({behind(drawn[floor])}).",
                f"**A cause.** With the spread held at its true value it was {pct(held[everyone]['coverage95'])} (standard error {se(held[everyone])}) for the items that a world draws, and {pct(held[floor]['coverage95'])} ({se(held[floor])}) where the spread had been at its floor. For the items labelled `weak` it did not rise.",
                "**The direction.** In these simulated sets the elasticities of the items that a world draws were too steep on average, by about a tenth on the log scale, and the draws of the worlds do not mend that. It is one hard simulated case and says nothing about M5."), 1)),
            f"{REVIEWED}for the items whose estimate rests on their own prices it was {pct(own['coverage95'])} ({behind(own)}) and {own['rms_z']:.2f}."
            + (f" The {pct(own['coverage95'])} of point 4 is another quantity." if pct(own["coverage95"]) == pct(held[everyone]["coverage95"]) else "")
            + (f" Of the {mine['items']} SKUs that a world draws in this fit {mine['items'] - mine['rest_on_the_department']} rest on their own prices (6.2)." if mine.get("rest_on_the_department") is not None else ""),
            f"{REVIEWED}the standard errors take the days as independent (env_spec 5.3, item 7)." + (between_days(r) if go_together(r["fit"]) else ""),
            "Which way an `s_i` that is too small leans. This is reasoning and was not measured (event 3361):",
            bullets("**Draws.** The true elasticities lie closer to the books in every nominal world. That helps the arms that use the book elasticity by formula (heuristic, pto) and gives ppo less variety to train on. So for H2 it leans against ppo if it leans at all, and the net sign is not known.",
                    "**Envelope.** It comes out too narrow. H4b is then harder to support, and \"no break-even within the range\" is easier to find.",
                    "**Labels.** Too many SKUs count as `data`, so the 50% threshold is easier to pass."),
            "`s_i` is not changed after the read without a deviation."]


def drawn_s_at_most(r: dict) -> float | None:
    """A bound on `s_i` of the drawn SKUs, from the largest upper end of their envelope, where that is open and small."""
    e = r["fit"]["envelope"]["elasticity"]
    widest = e["up"].get("max") if e["items"] >= fit.FEW else None
    s = math.log(widest) / 1.96 if widest else None
    return s if s is not None and s < 0.25 else None


def between_days(r: dict) -> str:
    """What the correlation of the residuals means for the standard errors, and its limits (prof-stats' third finding)."""
    f, e = r["fit"], r["fit"]["envelope"]["elasticity"]
    lags, simulated = (x["holdout_checks"]["residual_autocorrelation"] for x in (f, r["full-size"]))
    text = (f" In this fit they are not. The residuals of held-out days have correlations of {listed([*map(dec(3, '+'), lags.values())])} at {listed([*lags])} days (section 4). So `s_i` is probably too small for this reason too, by how much was not measured. "
            f"The study above cannot show it, because its simulated sets draw every day by itself. So does the set full-size, where the same check gives {listed([dec(3, '+')(simulated[k]) for k in lags])}. "
            "The standard errors clustered by item and price week (6.1) can show only the part within a week."
            + (" Where a price stays for weeks this costs most, and most days off the reference price come from lasting changes (6.5)." if mostly_lasting(f) else ""))
    widest = e["up"].get("max") if e["items"] >= fit.FEW else None
    if widest:
        text += f" The dependence touches the {e['items']} SKUs that a world draws, since 1.96 `s_i` sets {e['set_by']['up']['1.96 s']} of their {e['items']} upper widths (6.4)" + (", and the numbers of precise estimates in 6.1" if overridden(r)[0] else "") + "."
    text += (" Limits of the point: 7 and 28 days are whole weeks, so part of it may be weekday patterns of single items, which the model has by department only. "
             "The correlations are of days after those of the fit, so part may be drift that a forecast misses.")
    if s := drawn_s_at_most(r):
        text += f" And no label of a drawn SKU hangs on it. Their largest upper end is {end(widest)}, so none has an `s_i` above about {s:.2f}, and it could more than double before a `data` SKU became `weak`."
    return text


def envelope(r: dict) -> list[str]:
    f = r["fit"]
    e, level = f["envelope"]["elasticity"], f["envelope"]["level"]
    apart = f["drawn_skus"].get("by_rests_on") or {side: {"says": fit.TOO_FEW} for side in ("own", "department")}  # left out beside a source of one to four SKUs
    n, groups = e["items"], (("all SKUs that are drawn", e), ("those that rest on their own prices", apart["own"]), ("those that rest on their department", apart["department"]))
    row = lambda name, number, t: (name, number, *(cell(inside(t, side), q, end) for side in ("up", "down") for q in ("median", "p80", "max")))
    given = n not in range(fit.FEW)
    out = ["### 6.4 The calibration envelope",
           "The envelope says how far the calibration itself leaves the truth open. For each SKU that a world draws it takes the widest of three: 1.96 `s_i`; the range between the fits with and without suspect days; and the range between the pooled estimate, the item's own and the department's. An end is the median over the SKUs (protocol 8.2). It is a factor on the size of the elasticity, or on expected demand.",
           f"{n} SKUs are drawn." + ("" if given or not n else " No end is given for elasticity, and T2.6 waits for Hari's word (D-0334).") + ("" if n else f" So there is {e['label']}."),
           table(("Of", "SKUs", "Up: median", "80th percentile", "Largest", "Down: median", "80th percentile", "Largest"),
                 [*((row(f"Elasticity, {name}", cell(t, "items"), t) for name, t in groups) if given else ()), row("Demand level, over item-stores", r["fit"]["metrics"]["skus"], level)])]
    if given and any(x is not None and x < math.exp(-fit.HUGE) for x in (e["down"][q] for q in ("median", "p80", "max"))):
        out.append(f'{AFTER}"no end" means that another of these estimates is zero or above for so many of the SKUs that nothing bounds the size of the elasticity from below.')
    if edge := sum(f["source_counts"]["primary"][s] for s in EDGE):
        out.append(f"{NEEDED}for the {edge} SKUs at a band edge the difference between the two fits is carried nowhere, neither in this envelope nor in a world.")
    if given:
        out += ["Which part sets the width of each SKU (`set_by`):",
                table(("SKUs", *(f"{side}: {part}" for side in ("Up", "Down") for part in e["set_by"]["up"])), [(name, *(cell(inside(t, "set_by", side), part) for side in ("up", "down") for part in e["set_by"]["up"])) for name, t in groups]),
                bullets("The ends over the SKUs that rest on their own prices are no corrected envelope. These SKUs are the ones with the better price data, so their ends are narrower by selection. The envelope of protocol 8.2 is the one over all drawn SKUs, and the levels and their labels come from it alone.",
                        "`set_by` counts which part sets the width of each SKU. It does not say which part sets an end of the envelope, because an end is a median over the SKUs.")]
        if e["more_than_half_rest_on_the_department"]:
            out.append("> More than half of the SKUs behind the elasticity envelope rest on their department, and their standard errors are probably too small. The envelope may therefore be too narrow, and a level just beyond it may still lie within the data's uncertainty.")
    return out


def allowed_prices(r: dict) -> list[str]:
    f = r["fit"]
    rows, small, markdowns = f["departments"], sum(map(closed, f["departments"])), f["perishables_without_a_markdown"]["by_dept"].values()
    known = not any(map(closed, markdowns))
    total = lambda key: sum(x[key] for x in markdowns)
    return ["### 6.5 The prices that the simulator allows",
            "A price level is allowed if the department charged it, or went beyond it, on at least 1% of its days (env_spec 6). Prices are shares of the reference price. A lasting change is one that became the reference price.",
            table(("Department", "Items", "Lowest", "Highest", "Allowed levels", "Items at or beyond the lowest", "Items at or beyond the highest", "Days off the reference: lasting changes", "Days off the reference: all others"),
                  [(d["dept"], d["items"], *(cell(d, m, lambda x: f"{x / 100:.2f}") for m in ("m_lo", "m_hi")), cell(d, "allowed_multipliers", lambda x: ", ".join(f"{m:.2f}" for m in x)),
                    *(cell(inside(d, "items_at_or_beyond"), m) for m in ("m_lo", "m_hi")), *(share(inside(d, "share_off_reference", kind)) for kind in ("lasting", "other"))) for d in rows]),
            *([f"{small} department{'s' * (small > 1)} with one to four items {'are' if small > 1 else 'is'} left out."] if small else []),
            *([(f"{AFTER}most days off the reference price come from lasting changes. So the price response is read mainly from these and not from promotions. "
               f"{REVIEWED}that counts days. How much each kind of change weighs in the fit hangs on how far the prices moved too, which is not given by kind.")] if mostly_lasting(f) else []),
            "How much of each allowed level rests on lasting changes, as a share of the days at or beyond it:",
            table(("Department", "Level", "Lasting changes"), [(d["dept"], f"{float(m):.2f}", share_of_kind(t, "lasting")) for d in rows if not closed(d) for m, t in d["lasting_share_at_level"].items()]),
            (f"{total('without_a_markdown')} of the {total('perishable_skus')} perishable SKUs have no allowed price below list." if known else "How many perishable SKUs have no allowed price below list is not shown.") + " Hari is asked if they are more than half (section 11)."]


def more_on_prices(r: dict) -> list[str]:
    f, names = r["fit"], {"primary": "the fit that counts", "keeps_suspect_days": "suspect days kept", "unpooled": "each item on its own"}
    told = [(kind, d, t) for kind in names for d, t in f["fits"][kind].items() if not closed(t)]
    wide = [f"{names[kind]}, {d}: {', '.join(which)}" for kind, d, t in told for each in [t["standard_error_above_5"]]
            if (which := [*each["of_the_department"], *(f"{n} of the items' {part}" for part, n in each["of_items"].items() if (kind, part) != ("unpooled", "elasticity"))])]
    lift = f["deep_discounts"]["0.50 to 0.70"]
    unused = [f"{names[kind]}, {d}: {', '.join(t['columns_on_no_fitted_day'])}" for kind, d, t in told if t["columns_on_no_fitted_day"]]
    return ["### 6.6 More on the price model",
            "**The reference price.** `rho` is how a department's demand moved with its reference price. It is no elasticity (env_spec 5.1). Its standard error stands in brackets, and `beta_d` beside it.",
            table(("Department", *(f"{name}: `rho`" for name in names.values()), *(f"{name}: `beta_d`" for name in [*names.values()][:2])),
                  [(d["dept"], *(NOT_SHOWN if closed(t) else f"{dec(2)(t['rho'])} ({dec(2)(t['se'])})" for t in by_fit), *(cell(t, "beta_d", dec(2)) for t in by_fit[:2]))
                   for d in f["departments"] for by_fit in [[inside(d, "reference_effect", kind) for kind in names]]]),
            ("**Deep discounts,** beside the simulator's cap of 8 on the lift. A lift is the units sold divided by the units expected at the reference price, over an item's days in the range. Items with fewer than 28 such days are left out. "
            f"{REVIEWED}days left out as suspected stockouts do not count in a lift. If they were genuine, the lifts would be lower."),
            table(("Share of the reference price", "Items", "Median lift", "Largest lift"), [(name, *((t["items"], cell(t, "median_lift", dec(2)), cell(t, "largest_lift", dec(2))) if t["items"] else ("none: the data hold no comparison", "none", "none"))) for name, t in f["deep_discounts"].items()]),
            *([f"{AFTER}at 0.50 to 0.70 of the reference price {lift['items']} items had 28 such days or more, and their median lift was {dec(2)(lift['median_lift'])}, which is almost none. So few items at such prices are no proof."] if lift.get("median_lift", 9) < 1.25 else []),
            "**Fitted lifts above 8** on a day of the fit. The simulator would cap them:",
            table(("Source", "SKUs", "With such days"), [(f"`{s}`", t["items"], cell(t, "skus_with_such_days")) for s, t in f["lift_above_8"].items()]),
            "**Estimates with a standard error above 5,** of which the data say little: " + ("; ".join(wide) if wide else "none") + f". {AFTER}elasticities of the fit of each item on its own are not listed, because an item whose price never moved is always among them, and by department such a number could tell of a small one. Over all departments it stands in 6.2.",
            "**Effects that no day of the fit shows,** so that they keep their prior: " + ("; ".join(unused) if unused else "none") + "."]


def two_fits(sizes: dict) -> list[str]:
    """D-0445, points 2, 3 and 5: both fits' sizes, how far they differ, and the trigger's answer."""
    c, mean, shares, answer = sizes["ratio_of_c"], sizes["ratio_of_the_means"], sizes["ratio_of_c_1.10_or_more"], sizes["trigger"]
    slow, limits = next(iter(shares)), [f"{x:.0%}" for x in sizes["more_than"].values()]
    of = lambda t, name: share_of_kind({**t, "share": t.get(name)}, "in_it")
    value = [shares[name].get("share_of_expected_sales_value_at_list", 0) for name in [*shares][:2]]  # the perishables, slow and fast
    leaves_out = value[1] > value[0] > 0
    mine, median = [of(shares[slow], name) for name in sizes["more_than"]], lambda t: quantiles(t, dec(2))[2]
    both = [(name[0].upper() + name[1:], what, x["items"], *quantiles(x, dec(2))) for name in ("all", *c["by_group"]) for what, t in (("c", c), ("the mean", mean)) for x in [t if name == "all" else t["by_group"][name]]]
    return ["**How far the two fits differ.** c is the standard deviation of a day's demand over its mean, at list price in the middle of the dev window. The ratio is c with the suspect days kept divided by c with them dropped. The same ratio is given for the mean:",
            table(("Item-stores", "Ratio of", "Items", *QUANTILES), both),
            f"**D-0445's trigger** was fixed before any recorded sale was read. It asks whether the perishable item-stores that sell less than 2 units a day and have a ratio of c of 1.10 or more are more than {limits[0]} of the perishable item-stores, or hold more than {limits[1]} of their expected sales value at list. The other two rows never fire it:",
            table(("Item-stores with a ratio of c of 1.10 or more", "Share of item-stores", "Share of expected sales value at list"), [(name[0].upper() + name[1:], *(of(x, s) for s in sizes["more_than"])) for name, x in shares.items()]),
            ("**It fires.** The two fits differ where it matters. That does not say which of them is right. The dev worlds are written a second time for an exploratory comparison, in which the item-stores that sell less than 2 units a day take their demand from the other fit (D-0445, point 4). " + NEEDED + "these worlds change how much slow items sell and how erratically, both at once, and not how demand answers prices. A change in a difference between arms cannot be put down to dispersion alone."
             if answer["fires"] else "**It does not fire.**") + f" The ratio of c has a median of {median(c)} over all item-stores and of {median(c['by_group'][slow])} over the perishable ones that sell less than 2 units a day. "
            + ("The two shares of those with a ratio of 1.10 or more are not shown, because one to four items are in them or outside them." if NOT_SHOWN in mine else "None of the perishable item-stores that sell less than 2 units a day has a ratio of 1.10 or more." if mine[0] == "none" else
               f"Those of them that have a ratio of 1.10 or more are {mine[0]} of the perishable item-stores and hold {mine[1]} of their expected sales value at list."),
            *(["The faster perishables pass at least one of the two limits by themselves. For them real stockouts are the likelier reason. "
               f"{REVIEWED}that is an argument from chance, for days that are independent, made before the read. It is no measurement."
               + (f" {AFTER}their sizes and levels are not swapped, so that comparison leaves out most of the money for which the two fits differ." if answer["fires"] and leaves_out else "")] if answer["the_faster_perishables_pass_a_limit_by_themselves"] else []),
            *(["Of the perishable item-stores with such a ratio, more sell 2 units a day or more than less. So the rule looks away from where the two fits differ, which D-0445 names as a sign against it."] if answer["more_of_them_sell_2_units_a_day_or_more_than_less"] else [])]


def dispersions(r: dict) -> list[str]:
    f, sizes, spec = r["fit"], r["sizes"], r["fit"]["selected"]["spec"]
    held, score, plain = f["dispersion_limits"]["train_and_dev"], f["dispersion_limits"]["holdout"], sizes["plain_size"]
    n, floored, zero = held["item_stores"], held["floored"], spec["zero_inflated"]
    size, pooled = "plain size" if zero else "size", plain["suspect days dropped"]
    groups = lambda t: [("All", t), *t["by_dept"].items(), *((CLASS[c], x) for c, x in t["by_class"].items()), *((f"{name} units a day", x) for name, x in t.get("by_units_a_day", {}).items())]
    at = lambda t: [(name, x["items"], *quantiles(x, dec(2))) for name, x in groups(t)]
    both = [row for each in zip(*([(name.capitalize() if name[0] == "b" else name, how, *rest) for name, *rest in at(plain[f"suspect days {how}"])] for how in ("dropped", "kept")), strict=True) for row in each]
    return ["The size `k` says how erratic demand is: the smaller, the more erratic. A world carries the fitted size, held between a floor of 0.01 and a ceiling of 1,000,000, both chosen for computation (env_spec 5.1).",
            bullets((f"None of the {n} item-stores lies below the floor." if not floored else f"{floored} of the {n} item-stores ({pct(floored / n)}) lie below the floor and carry it. Their demand is then less erratic than fitted, which makes the store slightly easier for every arm.") + " Hari is asked above 5%.",
                    *(["On the held-out days the score of the item-stores below the floor is not shown."] if closed(score) else
                      [f"On the held-out days the {score['item_stores']} item-stores below the floor in the selection fit ({score['items']} items) score {dec(4)(score['score_at_k_min'])} at the floor and {dec(4)(score['score_at_k_hat'])} at their fitted size."] if score["items"] else []),
                    f"{held['capped'] or 'None'} of them lie{'' if held['capped'] > 1 else 's'} above the ceiling. That triggers nothing, and it does not count the item-stores whose sales vary no more than Poisson counts."),
            "**How large the sizes are,** over item-stores:", table(("`k`", "Items", *QUANTILES), at(sizes["k"])),
            f"> {BOTH_FITS}", ("With extra zeros demand is more erratic than `k` alone says. The plain size is that of the negative binomial with the same mean and variance. " if zero else "")
            + "The worlds carry the sizes of the fit that drops suspect days. In both fits the rows by units a day are those of that fit, at list price in the middle of the dev window:",
            table((size.capitalize(), "Suspect days", "Items", *QUANTILES), both),
            (f"**Beside the sizes that decisions assume.** {about(pooled, 2).capitalize()} of the item-stores have a {size} of 2 or less, the size that the runs before the fit assumed for every product (D-0273), and {about(pooled, 0.5)} one of 0.5 or less, where D-0287 begins to call demand very erratic. "
            f"D-0273's check and D-0287's count read the worlds themselves. {REVIEWED}these two shares are of the fit that drops suspect days, which the worlds take. With the days kept they are {about(plain['suspect days kept'], 2)} and {about(plain['suspect days kept'], 0.5)}."),
            *two_fits(sizes), *on_known_sizes(r["trust"], zero, size, f["days"]["suspect"])]


def on_known_sizes(trust: dict, zero: bool, size: str, suspect: dict) -> list[str]:
    """What the simulated sets show, whose true sizes are known (T2.4-expected.md, sections 5 and 8). Nothing in them is closed."""
    pooled, parts, sets = trust["by_units_a_day"]["zero-inflated" if zero else "negative binomial"], ("k", "plain") if zero else ("k",), trust["sets"]
    mean = lambda t, key: "none" if key not in t else dec(3, "+")(t[key]["mean_error"]) + (" (one item)" if t[key]["standard_error"] is None else f" ± {dec(3)(t[key]['standard_error'])}")
    both = lambda t, key: (mean(t, key), dec(2)(t[key]["rms_error"]) if key in t else "none")
    heads = lambda name: (f"{name}: mean ± standard error", f"{name}: root mean square")
    erratic, few = [sets[name]["by_units_a_day"] for name in VERY_ERRATIC], lambda x: x["plain_size_of_0.5_or_less"]
    flagged = [x["share_of_listed_days_flagged"] for name, x in sets.items() if name not in WITH_GAPS]
    in_gaps = {how: [sets[name]["price"][HOW[how]]["plain_size"]["mean_error"] for name in WITH_GAPS] for how in HOW}
    small = min(t[parts[-1]]["mean_error"] for t in (*pooled["suspect days kept"].values(), *(x for s in erratic for x in s["suspect days kept"].values())) if parts[-1] in t)
    found = lambda x: f"{few(x)['true']} of the {x['item_stores']} item-stores have a true {size} of 0.5 or less. The fit that drops suspect days finds {few(x)['suspect days dropped']}, the one that keeps them {few(x)['suspect days kept']}."
    return ["**How far a size can be trusted.** On five simulated sets with known sizes, the log of fitted over true, by what an item-store sells:",
            table(("Units a day", "Item-stores", *(h for p in parts for h in heads("`k`" if p == "k" else "Plain size")), *heads(f"{size.capitalize()} with suspect days kept")),
                  [(band, t["item_stores"], *(x for p in parts for x in both(t, p)), *both(pooled["suspect days kept"][band], parts[-1])) for band, t in pooled["suspect days dropped"].items()]),
            "In these sets slow sellers get sizes that are too large, mostly because suspect days are dropped." + (" For them `k` alone says little, because it and the zero share make up for each other. The plain size is better known, so it is the one compared above." if zero else "")
            + " Added after the read, but asked for before it (D-0445, point 8): the standard errors above, and all that follows in this section. A standard error counts the stores of one item as one cluster. The five sets:",
            table(("Simulated set", "Stockouts in it", "Item-stores fitted", f"Of these with a true {size} of 0.5 or less"),
                  [(f"{name}: {what}", sets[name]["stockouts"], sets[name]["item_stores"], few(sets[name])["true"]) for name, what in (*RECOVERIES.items(), ("full-size", "extra zeros and stockouts, at M5's size"))]),
            "None of these sets has many sizes of 0.5 or below, and those are the sizes that D-0287 counts. So two more sets have true sizes mostly between 0.2 and 0.6, with the same true values in both and stockouts in one of them. "
            + ("" if zero else "Where a set or a fit has extra zeros, the size is that of the negative binomial with the same mean and variance. ") + f"The log of fitted over true {size} there:",
            table(("Units a day", *(f"{name}: {what}" for name in ("No stockout", "With stockouts") for what in ("item-stores", "suspect days dropped", "suspect days kept"))),
                  [(band, *(x for t in erratic for x in (t["suspect days dropped"][band]["item_stores"], mean(t["suspect days dropped"][band], "plain"), mean(t["suspect days kept"][band], "plain")))) for band in erratic[0]["suspect days dropped"]]),
            bullets("Without a stockout, " + found(sets["erratic"]), f"With {sets['erratic-stockouts']['stockouts']} stockouts, " + found(sets["erratic-stockouts"])),
            *([(f"{REVIEWED}in these seven sets the rule flags {pct(min(flagged))} to {pct(max(flagged))} of the listed days, and in this fit {share(suspect)}. In the two sets with many gaps (section 5) the mean error of the log of the plain size is {' and '.join(map(dec(3, '+'), in_gaps['kept']))} "
               f"with the suspect days kept, and {' and '.join(map(dec(3, '+'), in_gaps['dropped']))} with them dropped. So the small errors with the days kept, in the tables above, do not carry over to a store where many of the runs are gaps.")] if max(in_gaps["kept"]) < small else []),
            "No parameter is set by any of these simulated sets."]


def two_signs(r: dict) -> list[str]:
    f, there, lift = r["fit"], signs(r["fit"]), r["fit"]["deep_discounts"]["0.50 to 0.70"]
    yes = lambda x: "**yes**" if x else "no"
    shut = any(map(closed, f["level_correlation"].values())) or closed(lift)
    return ["D-0304 settled open points of the model before the fit, and it named two signs that would speak against it. If one is there, the lead hears of it at once, and prof-stats and prof-or see it before T2.6 writes a world. Nothing in the fit changes for it without a decision and a deviation.",
            "**First sign.** Demand levels are drawn one by one, so their estimates should hardly move together. The largest mean correlation between the level estimates of two items, over a department's stores and windows:",
            table(("Department", "Largest", "The sign", "There"), [(d, cell(t, "largest", dec(4)), f"more than {CORRELATION}", NOT_SHOWN if closed(t) else yes((t["largest"] or 0) > CORRELATION)) for d, t in f["level_correlation"].items()]),
            "**Second sign.** The fit has no cap on the lift from a price cut, and the simulator has one. The largest lift seen at 0.50 to 0.70 of the reference price:",
            "None: the data hold no comparison, so this sign is neither there nor ruled out." if not lift["items"] else
            table(("Items with at least 28 such days", "Largest lift", "The sign", "There"), [(lift["items"], cell(lift, "largest_lift", dec(2)), f"{NEAR_THE_CAP:.0f} or more, beside the simulator's cap of {fit.LIFT_CAP:.0f}", NOT_SHOWN if there["largest_lift"] is None else yes(there["largest_lift"]))]),
            "If the second sign is there, it means that somebody looks, and nothing more. It is the largest of many noisy lifts, no evidence by itself and no reason to change the fit (D-0445).",
            *(["Where a figure is not shown, calibration-analyst looks in the fit's closed file. The answer goes to the lead and the integrity-auditor only."] if shut else [])]


def the_deviation(r: dict) -> str:
    """Section 2 of docs/review_responses/T2.6e-deviation.md, with every figure from a run."""
    c, limits, gain, s = r["check"], r["limits"]["by_limit"], r["gain"]["metrics"], r["fit"]["source_counts"]["primary"]
    rest, passing = s["items"] - s["data"], next((x for x in limits if x["corners"] <= 10), None)
    need(passing and 2 * (s["edge_inelastic"] + s["wrong_sign"]) > rest, "the words of the deviation do not hold for these runs")
    return ("Before any arm had played a world, a check fixed in our plan fired. "
            f"For {c['corners']['data']['share']:.0%} of the item-worlds in the {c['metrics']['worlds']} training and development worlds whose elasticity comes from the data, the best static price lay at an end of the allowed range; the plan allowed 10%. "
            "Its remedy was to narrow the elasticity draws. We did not do so. This is a deviation, decided after we knew the result of the check. For these items the range is one price step each way, so every best price other than list counted. "
            f"At the widest limit we worked out in full that was expected to pass, the draws would have left out about {passing['mean_truncated_mass']:.0f}% of the stated uncertainty of these items instead of {limits[0]['mean_truncated_mass']:.1f}%. "
            f"What stays in the worlds is a static price gain: with stock not limiting, the best fixed prices would earn on average {gain['mean']:.2f}% more than list prices in the training and development worlds, and {gain['largest']:.2f}% more in the world where it is largest. "
            "The tuned heuristic cannot learn it and a trained policy might, so the choice can favour the trained policies. "
            f"We give the size of that gain on the test worlds (S13) and the same comparison on the {rest} items that have no such gain (S10). "
            f"The elasticity of those {rest} items is our assumption, for most of them stronger than the sales suggest, and every policy was trained or tuned on the whole store, so this comparison removes one source of advantage and not all.")


def draws_against_expected(r: dict) -> str:
    """D-0581's sentence, for either answer."""
    x = r["spread"]
    head = (f"{REVIEWED}the table has no figure beside it that says whether the draws are right. A limit fixed before the calculation asks whether the figure found for {x['dept']} lies in the range that holds 95% of such figures over "
            f"{x['metrics']['worlds']} worlds if the draw of env_spec 5.2, step 4, is right, with its truncation and loadings (D-0581). ")
    found = (f"It does. Step 4 gives {x['expected']:.3f}. " if x["within"] else
             "It does not: **the check failed.** The figure that step 4 gives is not printed (D-0581). ")
    return head + found + ("The check is coarse. A right draw would fail it once in 20 times. A draw half as wide would be caught, and one that is narrower by a fifth would pass about three times in five. "
                           "It would catch a draw in which all SKUs of the department move together, and it cannot show whether loadings as small as most of those in the table above were applied. "
                           "It uses the function that also drew the worlds, so a fault inside that function would not show here; the tests hold it against cases worked out by hand.")


def corners_against_expected(r: dict) -> str:
    """D-0534's expected share of corners over the draws beside the share in the written worlds."""
    mine, p = r["check"]["corners"]["data"], r["limits"]["by_limit"][0]["corners"] / 100
    return (f"{REVIEWED}the calculation of D-0534, whose purpose and check were fixed before it was made, expects {pct(p)} of the `data` SKU-worlds to be corners, and the written worlds have {pct(mine['share'])}. "
            f"If the {mine['sku_worlds']:,} SKU-worlds were independent, the standard error would be {100 * math.sqrt(p * (1 - p) / mine['sku_worlds']):.1f} points. "
            "They are not independent, since the SKUs of a department share a score in each world, so the true standard error is larger. "
            "The agreement speaks for each SKU's own spread and truncation. It cannot show the department's shared score, which does not move the expected share.")


def on_the_worlds(r: dict) -> list[str]:
    if "check" not in r:
        return ["The fit's own run cannot give what follows. It needs the train and dev worlds, which T2.6 writes from the fitted parameters. The report is then written again. G2 cannot pass before that (env_spec 5.2).",
                bullets("the corners, SKUs whose best price in a world is the lowest or the highest allowed, and whether more than 10% of the `data` SKU-worlds are such; and the static gain over list",
                        "the truncated masses, that is how much of the estimates' uncertainty the worlds leave out, with the third fixed sentence", "the signed estimates by shelf-life class",
                        "how large the `s_i` and the loadings are, beside the values that D-0270 assumed", "the spread of the draws by department, beside `s_d`")]
    c, w = r["check"], r["check"]["worlds"]
    corners, gains, mine = c["corners"], c["static_gain_over_list"], c["corners"].get("data")
    having = lambda t, kind: NOT_SHOWN if closed(t) else t["by_kind"][kind]["items"] or "none"
    return [f"The check read the {w['train']} train and {w['dev']} dev worlds as T2.6 wrote them. It simulated nothing.",
            "**What the worlds leave out.** The paper says:", f"> {third_sentence(r)}", "The figure on demand levels is for the train and dev worlds only. That of the test stores stays closed (protocol 3.5, L3).",
            "**Corners.** A corner is a SKU in a world whose best allowed price, with stock not limiting, is the lowest or the highest allowed and is not list.",
            table(("Source", "SKUs", "With a corner in some world", "Corners among its SKU-worlds"), [(f"`{s}`", t["items"], having(t, "corner"), share_of_kind(t, "corner")) for s, t in corners.items()]),
            *([f"{f'None of the {mine['items']} `data` SKUs has a corner in any world' if having(mine, 'corner') == 'none' else f'{having(mine, 'corner')} of the {mine['items']} `data` SKUs have a corner in some world'}. Of the `data` SKU-worlds {'**more than 10%** are corners' if c['too_many_corners'] else 'not more than 10% are corners'}."] if mine else []),
            *([(f"{REVIEWED}that verdict stands. The draw limit of protocol 3.5 was not narrowed and no world was written again: a deviation from env_spec 5.2 and protocol 3.5 ({r['deviation'][0]}), which Hari approved (event {r['deviation'][1]}). "
               "The allowed price levels of the departments with five or more SKUs stand in 6.5. The paper says:"), f"> {the_deviation(r)}"] if c["too_many_corners"] else []),
            "**Static gain over list** of the best allowed price, with stock not limiting:",
            table(("Source", "SKUs", "With a gain in some world", *QUANTILES), [(f"`{s}`", t["items"], having(t, "gain"), *(quantiles(t if "median" in t else {"says": fit.TOO_FEW}, lambda x: pct(x, 2)))) for s, t in gains.items()]),
            (f"{REVIEWED}the quantiles are over SKU-worlds, SKUs times worlds, each a share of that SKU's own static profit at list. The paper's figures for a store are shares of the whole store's static profit at list, another base. "
            "A SKU at a band edge or with the wrong sign has no gain by construction, up to the rounding of cents: at nominal its elasticity is the one that its list price was set for (env_spec 5.2)."),
            "**The estimates before they were sorted,** with their sign:",
            table(("SKUs", "Number", *QUANTILES), [("all", c["beta_tilde"]["items"], *quantiles(c["beta_tilde"], dec(2)))]),
            f"{REVIEWED}of these, {c['beta_tilde']['wrong_sign']} lie above zero (6.1). env_spec 5.2 asks for this table by shelf-life class. It is left out, because some of its figures would tell of a group of one to four SKUs (D-0535); it gets a row in the deviations table (T7.1a).",
            f"**Beside what D-0270 assumed,** `s_i` = 0.5 and loadings of 0. A loading is what an item's draw shares with its department. One that comes out below 0 is set to 0, as {c['loadings_floored_at_0']} were:",
            table(("Of the SKUs", "SKUs", *QUANTILES), [("`s_i`", c["s"]["items"], *quantiles(c["s"], dec(3))), ("loadings above 0", c["loading"]["items"], *quantiles(c["loading"], dec(3)))]),
            *([f"{REVIEWED}the row on `s_i` is over all {c['s']['items']} SKUs. The worlds draw {c['truncated_mass']['items']} only"
               + (f", and by 6.3 none of these has an `s_i` above about {s:.2f}." if (s := drawn_s_at_most(r)) else ".")] if not closed(c["truncated_mass"]) else []),
            f"**The draws themselves.** The standard deviation, over the {w['train']} train worlds, of the mean log ratio of a department's drawn SKUs:",
            table(("Department", "In the draws", "`s_d`"), [(d["dept"], cell(inside(d, "drawn"), "sd_of_mean_log_r", dec(3)), cell(d, "s_d", dec(3))) for d in c["departments"]]),
            "The two come close only where the SKUs rest on their department. Estimates that rest on their own prices err nearly independently, so their mean spreads less.",
            *([draws_against_expected(r), corners_against_expected(r)] if c["too_many_corners"] else [])]


def closed_places(x, path: str = "") -> list[str]:
    """Where a record gives a group's number of items only (fit.published), without the group's own name if it is one of a list of candidates."""
    if isinstance(x, list):
        return [p for v in x for p in closed_places(v, f"{path}.{v.get('dept', '[]') if isinstance(v, dict) else '[]'}")]
    if not isinstance(x, dict):
        return []
    here = closed(x) or any(map(closed, x.get("by_kind", {}).values()))
    return [path] if here else [p for k, v in x.items() for p in closed_places(v, f"{path}.{k}".lstrip("."))]


def left_out(r: dict) -> dict[str, tuple[str, str | None]]:
    """{closed place: (what it holds, the text that asks for it)}, over the records that may have small groups."""
    places = dict.fromkeys(p for name in ("fit", "sizes", "check") if name in r for p in closed_places(r[name]))
    return {p: next((what, asked) for pattern, what, asked in ASKED if re.match(pattern, p)) for p in places}


def figures_left_out(r: dict) -> list[str]:
    rows = {}
    for place, what in left_out(r).items():
        rows.setdefault(what, []).append(f"`{place}`")
    return ["A group of one to four items gives its number of items and nothing else, and what would let the rest be worked out goes with it (D-0329, D-0409). These places of the open records are closed:",
            table(("What", "Asked for by", "Places"), [(what, asked or "no text", ", ".join(places)) for (what, asked), places in rows.items()]),
            f"{REVIEWED}the report's program also withholds these counts, which no place above shows:",
            bullets("how many of the `data` SKUs are `data` in both fits (D-0497)", "how many of all SKUs at the inelastic edge rest on their department (D-0497)",
                    "the SKUs of each source by shelf-life class (D-0500)", "the signed estimates by shelf-life class (D-0535)",
                    "how many SKUs of each department are drawn", "how many items of each department had a price that moved"),
            "Each one that a text asks for needs a row in the deviations table (T7.1a). What a text asks for by item or by SKU stands in the fit's closed files only (D-0307): the width of each SKU's envelope, its own weight and price variation, the days set aside, the clustered standard errors and the names of weak estimates."]


def questions(r: dict) -> list[str]:
    return [("The lead files each one with a yes, with `./h question add`, before G2. "
            f"{AFTER}the answers count small groups too, but for one part. Whether a spread is at its floor is not asked of a department with one to four items (6.2), so a \"no\" on the drawn SKUs does not cover that. "
            "There calibration-analyst looks in the fit's closed file, and the answer goes to the lead and the integrity-auditor only." + answer(r)),
            table(("Asked if", "Asked"), [(QUESTIONS[q][1], "**yes**" if yes else "no") for q, yes in r["fit"]["questions_for_hari"].items()])]


def the_runs(runs: dict) -> list[str]:
    return [f"All were made with the same fitting code, `{runs['fit'].record['code']['path']}`, whose hash is `{runs['fit'].record['code']['tree']}`. The ledger has the hash of each result.json, and this program compared it.",
            table(("What", "Run", "Program", "Commit"), [(WHAT[name], x.run, f"`{x.program}`", x.record.get("made_by", x.record["code"])["commit"]) for name, x in runs.items()]),
            f"{REVIEWED}four more fits of simulated sales stand behind the trust in the sizes and the price response: " + ", ".join(f"{runs['trust'].record['sets'][name]['run']} on {name}" for name in (*VERY_ERRATIC, *WITH_GAPS)) + "."]


def parameters(operating: dict) -> list[str]:
    def label(x):
        refs = dict.fromkeys(c["ref"] for c in x.get("cited") or ())
        return x["label"] + (f": {', '.join(refs)}; its range is an assumption" if refs else "")
    return ["DATA: fitted here. CITED: from a verified source. ASSUMPTION: chosen by us, with the range that the study varies or states. No assumption is calibrated. `docs/T2.5_operating_parameters.md` gives the sources and the reasons.",
            table(("ID", "Parameter", "Label", "Value", "Range"), [(x["id"], x["name"], label(x), x.get("spec_default", "fitted"), x.get("spec_range", "")) for x in sorted(operating["parameters"], key=lambda x: x["id"])])]


def write_up(runs: dict, operating: dict, decision: str | None, me: str, found: dict) -> str:
    r = {name: x.record for name, x in runs.items()} | found
    title = ("Everything in this report is simulated. It tries out the report's generator and says nothing about M5." if r["fit"]["data_origin"] == fit.ORIGIN[True]
             else "Calibration report: the demand model fitted to the M5 sales (T2.4)")
    prices = [block for part in (sources, rests_on, standard_errors, envelope, allowed_prices, more_on_prices) for block in part(r)]
    sections = [("In short", in_short(r)), ("Data, items and rules", data_and_rules(r, operating)), ("The 24 specifications", candidates(r, decision)), ("The held-out days", held_out(r)),
                ("Days left out as suspected stockouts", suspect_days(r)), ("How demand responds to price", prices), ("How erratic demand is", dispersions(r)), ("Two signs that a ruling was wrong", two_signs(r)),
                ("The check on the worlds", on_the_worlds(r)), ("Figures left out", figures_left_out(r)), ("Questions for Hari before G2", questions(r)), ("The runs", the_runs(runs)), ("The 48 parameters", parameters(operating))]
    head = [f"# {title}", (f"Written by `analysis/calibration_report.py` in run {me}. Every figure is taken by program from the runs of section 12. What stands here in each case was fixed before any recorded sale was read (`docs/review_responses/T2.4-expected.md`), except what is marked \"Added after the read\" or \"Added after the review\". Such a mark holds for the paragraph or the sentences that it opens. "
            "\"Added after the review\" marks what came after prof-stats had reviewed the second version (event 4488), and was written with every figure known. \"Not shown\" means that one to four items stand behind a figure (section 10).")]
    return "\n\n".join([*head, *(block for i, (name, blocks) in enumerate(sections, 1) for block in (f"## {i}. {name}", *blocks))]) + "\n"


def signed_for(events: list[dict], deviation: str | None, answered: str | None) -> dict:
    """The events that carry Hari's approval of the deviation and the answer to the question, by the names given."""
    found = {}
    for key, name, fits in (("deviation", deviation, lambda e: e.get("actor") == "hari" and e["type"] == "note" and re.search(rf"\bapprove\b.*\b{deviation}\b", e["data"]["text"])),
                            ("answered", answered, lambda e: e["type"] == "answer" and e["data"]["id"] == answered)):
        if name:
            seq = [e["seq"] for e in events if fits(e)]
            need(seq, f"the ledger has nothing that settles {name}")
            found[key] = (name, seq[-1])
    return found


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.calibration_report", description="T2.4's report, with every figure from the runs of --inputs.")
    p.add_argument("--decision", metavar="D-xxxx", help="T2.4's decision on the selected specification; a fit of recorded sales needs it")
    p.add_argument("--deviation", metavar="D-xxxx", help="the decision by which the draws were not narrowed, which Hari has approved")
    p.add_argument("--answered", metavar="Q-xxx", help="the question of section 11 that Hari has answered")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    out, code = Path(out), {**fit.code_version(), "generator": fit.sha256(__file__)}
    ledger = out.parents[1] / "harness" / "ledger" / "events.jsonl"  # the live one, also for a run from a worktree
    events = [json.loads(line) for line in ledger.read_text().splitlines()]
    runs = read([x for x in os.environ.get("HARNESS_INPUTS", "").split(",") if x], out.parent, events)
    agree(runs, code["tree"])
    decided(events, a.decision, runs["fit"])
    r = {name: x.record for name, x in runs.items()}
    found = signed_for(events, a.deviation, a.answered)
    need(a.deviation or not r.get("check", {}).get("too_many_corners"), "a check that fired needs --deviation")
    text = write_up(runs, json.loads(fit.OPERATING.read_text()), a.decision, out.name, found)
    record = {"metrics": {"runs_read": len(runs)}, "data_origin": r["fit"]["data_origin"], "code": code, "inputs": {x.run: x.files["result.json"] for x in runs.values()}, "decision": a.decision, "signed_for": found,
              "with_the_check_on_the_worlds": "check" in r, "signs": signs(r["fit"]), "questions_for_hari": r["fit"]["questions_for_hari"], "closed_places": len(left_out(r)),
              "report_sha256": hashlib.sha256(text.encode()).hexdigest()}
    (out / REPORT).write_text(text)
    fit.write(out / "result.json", record)


if __name__ == "__main__":
    main(sys.argv[1:])
