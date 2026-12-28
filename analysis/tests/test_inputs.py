"""S8 and S9, the sentences on held inputs, 4.3's input counts with its sentences beside C2.1, and their recounts. The answers are in sections 8, 9, 10,
19 and 20 of docs/review_responses/T3.7d-expected.md, written before this file and before this part of analysis/describe.py."""
import re
from dataclasses import replace
from types import SimpleNamespace

import constructed as C
import numpy as np
import pytest
from campaigns import (
    PAIRS,
    W1,
    W2,
    checked,
    dev,
    inputs,
    one_shift_level,
    registered,
    rows,
    s8,
    s9,
    tier2,
    whole,
)
from test_results import the_size_of_the_constructed_design  # noqa: F401

from analysis import confirm as A
from analysis import describe as D
from analysis import records as R
from experiments.evaluate import TRAJECTORY

TEXT = " ".join((R.ROOT / "docs" / "RESEARCH_PROTOCOL.md").read_text().replace("**", "").split())
ARMS = ("naive", "heuristic", "pto", "ppo", "pac-A", "oracle", "hindsight")
P31 = "holding rate 0.40 a year (0.25 without the change)"
NO_FIGURE = "No figure is printed until a decision names the cause."
NOT_THE_POLICIES = "The world or the simulator is at fault, so no decision releases a figure, and new runs give them (10.6)."
CITED = "No run without S8 is cited in the paper."
FIRST, SECOND = f"ppo/{W1}.P31/0/100", f"ppo/{W2}.P31/1/104"
GONE = "no episode of it is on block {}'s list"
PAC_B = {"S8: pac-B": GONE.format(2)}  # the campaign of this file has none (sections 8 and 9)
PAC_B_IN_S9 = {f"S9, {label}: pac-B": GONE.format(4) for label in D.LABELS.values()}
NOT_PASSED, NOT_LISTED, NONE_COMPARED, NOT_PLAYED = (
    "the check of its episodes did not pass, and no figure of it is printed", "no episode of it is on the campaign's list",
    "none of the trained policies' episodes there could be compared with one without the change", "the trained policies have no episode of it on the campaign's list")


@pytest.fixture(autouse=True)
def the_size_of_the_other_designs(monkeypatch):
    for name, n in (("S9_SEEDS", 2), ("DEV_WORLDS", 2), ("DEV_SEEDS", 2)):
        monkeypatch.setattr(D, name, n)


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    """Section 1's campaign with S8, the four variants of S9, the input counts of section 19 and S7's runs. The integrity-auditor's early note was filed
    before the closing notes."""
    early = []

    def later(lab):
        early.append(registered(lab).config["recount"])
    lab = whole(tmp_path_factory.mktemp("lab"), tier2(), s8(), one_shift_level(), s9(), s9("P32", 1.0), s9("P42", 12, held=0), s9("P45", 0.1), inputs(), dev(), later=later)
    fault = lab.decision("The cause of a fault in the policies' process (T3.8).")
    return SimpleNamespace(lab=registered(lab), c=checked(lab, ("H2",), (2, 4)), early=early[0], fault=fault)


@pytest.fixture
def c(made):
    """The checked records, which a test may change."""
    return replace(made.c, records={k: dict(r) for k, r in made.c.records.items()}, missing=dict(made.c.missing),
                   log=replace(made.c.log, lines=dict(made.c.log.lines), config=made.c.log.config | {"recount": dict(made.c.log.config["recount"])}))


def found(part, c):
    f = D.Found(set())
    part(c, f)
    return f


def of(f, table, **by):
    return rows(SimpleNamespace(tables=f.tables), table, **by)


def waits(f):
    return {r["what"]: r["why"] for r in of(f, "waits")}


def texts(f, place):
    return [x["text"] for x in f.sentences if (x["place"], x["where"]) == (place, "results")]


def changed(monkeypatch, *changes):
    """changes: (an episode's name, what happens to its trajectory)."""
    real, by = R.trajectory, dict(changes)

    def read(run, k):
        days = {name: v.copy() for name, v in real(run, k).items()}
        if R.show(k) in by:
            by[R.show(k)](days)
        return days
    monkeypatch.setattr(R, "trajectory", read)


def at(*places):
    """A trajectory's change: one more on each (array, day, SKU)."""
    def change(days):
        for name, day, sku in places:
            days[name][day, sku] += 1
    return change


ORDER = at(("action_order", 1, 0), ("order_placed", 1, 0))


def off_the_lists(c, gone):
    """Takes the episodes for which gone(arm, episode) holds from the lists of these records."""
    for b, lines in c.log.lines.items():
        c.log.lines[b] = [x | {"episodes": [e for e in x["episodes"] if not gone(x["arm"], e)]} for x in lines]


def param_of(e):
    return (e["variant"] or {}).get("param")


# ------------------------------------------------------------------------------------------------------- 8. S8
def test_s8_scores_with_its_own_anchors(c):
    f = found(D.regimes, c)
    got = {r["arm"]: r for r in of(f, "regimes")}
    assert {arm: (r["iqm"], r["mean"], r["free_iqm"], r["free_mean"]) for arm, r in got.items()} == {
        "naive": ("0.000",) * 4, "heuristic": ("0.500", "0.500", "0.465", "0.465"), "pto": ("0.400", "0.400", "0.365", "0.365"), "ppo": ("0.700",) * 4,
        "pac-A": ("0.100", "0.100", "0.065", "0.065"), "oracle": ("1.000",) * 4, "hindsight": ("1.875", "1.875", "1.500", "1.500")}
    assert got["ppo"]["episodes"] == 80 and got["ppo"]["109"] == "0.700" and all(r["warning"] == D.warning(PAIRS) and r["free_iqm_95"] for r in got.values())


def test_the_comparisons_under_the_constrained_regime(c):
    f = found(D.regimes, c)
    assert {(r["first"], r["second"]): r["difference"] for r in of(f, "second_list")} == {
        ("ppo", "heuristic"): "0.200", ("ppo", "pto"): "0.300", ("pac-A", "ppo"): "-0.600", ("pac-A", "heuristic"): "-0.400", ("heuristic", "pto"): "0.100",
        ("pto", "pac-A"): "0.300"}
    assert {(r["list"], r["pairs"], r["says"]) for r in of(f, "second_list")} == {
        ("S8", 8, "the 95% interval excludes zero (secondary, unadjusted, one of N secondary intervals)")}


def test_the_lowest_result_of_s8_is_its_own(c):
    k = ("heuristic", f"{W1}.constrained", 0, None)
    del c.records[k]
    c.missing[k] = (A.OWN, None)
    r = next(r for r in of(found(D.regimes, c), "second_list") if (r["first"], r["second"]) == ("heuristic", "pto"))
    assert (r["pairs"], r["difference"], r["difference_own_errors"]) == (7, "0.100", "heuristic: 0.100")


FRONT = ("This check changes one setting of the test worlds and shows it in the observation; the next sentences call that a family and a shift. A decline means that the "
         "trained policies' score less the tuned heuristic's is lower than without the change. In this family the shift first shows in {what}, which the design fixes in every "
         "world the trained policies were trained and tuned on: {why}. The trained policies hold those inputs at their fixed values (section 4.3), so they meet the shift only "
         "through its effect on the inputs they read. {formula}Part of any decline here is therefore built into the design. ")
OF_S8 = (FRONT.format(what="the pricing regime (pricing_regime)", why="every world in training has the free pricing regime", formula="") +
         "The tuned heuristic does not read the pricing regime either. The simulator clips its prices by the same rule, and it was not retuned.")
MEASURES_S8 = ("For the trained policies, S8 therefore measures how their scores hold up when the simulator clips the prices of a policy that cannot see the regime, not how they "
               "adapt to it.")


def test_the_sentences_of_s8(c):
    assert texts(found(D.regimes, c), "S8") == [OF_S8, MEASURES_S8]


def test_s8_waits_for_the_recount(c):
    del c.log.config["recount"]["S8"]
    f = found(D.regimes, c)
    assert f.tables.keys() == {"waits"} and f.sentences == []
    assert waits(f) == PAC_B | {"S8": f"the held-input days of ppo's episodes there are not yet counted again (T3.10). {CITED}"}


@pytest.mark.parametrize("gone, no_list, missing", [
    ((), None, PAC_B), (("pto",), None, {"S8: pto": GONE.format(1)} | PAC_B), ((), 2, dict.fromkeys(("S8: pac-A", "S8: pac-B"), "block 2 has no list yet"))])
def test_an_arm_that_s8_lacks(c, gone, no_list, missing):
    """D47: S8 is printed without it, and the table of what waits names it."""
    off_the_lists(c, lambda arm, e: arm in gone and D.constrained(e))
    c.log.lines.pop(no_list, None)
    f = found(D.regimes, c)
    assert waits(f) == missing and texts(f, "S8") == [OF_S8, MEASURES_S8]
    assert [r["arm"] for r in of(f, "regimes")] == [arm for arm in D.EVERY_ARM if f"S8: {arm}" not in missing]


def test_s8_that_no_list_has(c):
    """prof-stats' first major: until then this said nothing."""
    off_the_lists(c, lambda arm, e: D.constrained(e))
    f = found(D.regimes, c)
    assert f.tables == {"waits": [{"what": "S8", "why": f"{GONE.format(1)} and {GONE.format(2)}. {CITED}"}]} and f.sentences == []
    del c.log.lines[2]
    assert waits(found(D.regimes, c)) == {"S8": f"{GONE.format(1)} and block 2 has no list yet. {CITED}"}


def test_the_arms_of_s8_and_s9_are_the_texts():
    assert f"every frozen tier-1 arm ({', '.join(f'`{arm}`' for arm in D.EVERY_ARM)}) is run again under the constrained regime" in TEXT
    assert "S9 plays the arms that S8 lists; `oracle-list` plays in neither." in TEXT


def test_the_check_of_s8(c, made):
    k = ("ppo", f"{W1}.constrained", 2, 103)
    c.records[k]["held_input_days"] = 179
    f = found(D.regimes, c)
    assert f.tables.keys() == {"waits"} and f.sentences == []
    assert waits(f) == PAC_B | {"S8": f"1 of ppo's 80 episodes there has held-input days below its days. {NO_FIGURE} {CITED}"}
    fault = {"decision": made.fault, "cause": "the feature map", "episodes": [R.show(k)]}
    c.log.config["held_fault"] = {"S8": fault}
    f = found(D.regimes, c)
    assert {r["arm"]: r["episodes_with_another_count"] for r in of(f, "regimes") if "episodes_with_another_count" in r} == {"ppo": 1}
    assert len(of(f, "regimes")) == 7 and texts(f, "S8")[-1] == (
        "In 1 of PPO's S8 episodes the held regime input did not register the constrained regime on every day, through a fault in the feature map; S8's comparisons are "
        f"those of the frozen arm ({made.fault}).")
    c.log.config["held_fault"] = {"S8": fault | {"cause": "the runner"}}
    assert "through a fault in the runner; " in texts(found(D.regimes, c), "S8")[-1]
    c.log.config["held_fault"] = {"S8": fault | {"cause": "the observation"}}
    assert "regimes" not in found(D.regimes, c).tables
    second = ("ppo", f"{W2}.constrained", 0, 109)
    c.log.config["held_fault"] = {"S8": fault}
    c.records[second]["held_input_days"] = 0
    f = found(D.regimes, c)
    assert "regimes" not in f.tables and made.fault in waits(f)["S8"] and R.show(second) in waits(f)["S8"] and "2 of ppo's 80" in waits(f)["S8"]
    c.log.config["held_fault"] = {"S8": fault | {"episodes": [R.show(k), R.show(second), f"ppo/{W1}.constrained/0/100"]}}
    with pytest.raises(R.Refused, match=re.escape(f"ppo/{W1}.constrained/0/100")):
        found(D.regimes, c)


# ------------------------------------------------------------------------------------------------------- 9. S9
def test_the_ranking_with_one_cost_at_the_top_of_its_range(c):
    f = found(D.costs, c)
    got = {r["arm"]: r for r in of(f, "costs", variant=P31)}
    assert {arm: (r["iqm"], r["rank_by_iqm"], r["mean"], r["rank_by_mean"], r["without_iqm"], r["without_rank_by_iqm"], r["without_mean"], r["without_rank_by_mean"])
            for arm, r in got.items() if arm not in ("oracle", "hindsight")} == {
        "heuristic": ("0.500", 1, "0.500", 1, "0.475", 2, "0.475", 2), "pto": ("0.400", 2, "0.400", 2, "0.375", 3, "0.375", 3),
        "ppo": ("0.300", 3, "0.300", 3, "0.700", 1, "0.700", 1), "pac-A": ("0.100", 4, "0.100", 4, "0.075", 4, "0.075", 4),
        "naive": ("0.000", 5, "0.000", 5, "0.000", 5, "0.000", 5)}
    assert (got["oracle"]["iqm"], got["oracle"]["rank_by_iqm"], got["hindsight"]["iqm"], got["hindsight"]["rank_by_mean"]) == ("1.000", "", "1.500", "")
    assert all((r["pairs"], r["without_pairs"], r["mark"], r["input_counts"]) == (4, 4, "", "") and "With two seeds per world" in r["warning"] for r in got.values())
    assert [{r["arm"]: r["held_input_days"] for r in of(f, "costs", variant=D.LABELS[p]) if r["held_input_days"]} for p in ("P31", "P42")] == [
        {"ppo": "7200 of 7200"}, {"ppo": "0 of 7200"}], "D38"
    assert list(dict.fromkeys(r["variant"] for r in of(f, "costs"))) == [
        P31, "order fee 1.00 USD for each order line (0.25 without the change)", "smallest perishable case 12 units (4 without the change)",
        "disposal rate 0.10 of the unit cost (0.00 without the change)"]
    assert waits(f) == PAC_B_IN_S9 and "no claim" in D.CAPTIONS["costs"]


def test_a_variant_that_no_list_has(c):
    """D47, and D46: 7.5's statement names it too."""
    off_the_lists(c, lambda arm, e: param_of(e) in ("P32", "P42", "P45"))
    f = found(D.costs, c)
    assert waits(f) == {f"S9, {D.LABELS[p]}": GONE.format(4) for p in ("P32", "P42", "P45")} | {f"S9, {P31}: pac-B": GONE.format(4)}
    assert {r["variant"] for r in of(f, "costs")} == {P31} and texts(f, "S9") == statement(P32=NOT_LISTED, P45=NOT_LISTED)


def test_an_arm_that_one_variant_lacks(c):
    fee = D.LABELS["P32"]
    off_the_lists(c, lambda arm, e: (arm, param_of(e)) == ("pto", "P32"))
    f = found(D.costs, c)
    assert waits(f) == PAC_B_IN_S9 | {f"S9, {fee}: pto": GONE.format(4)}
    assert {r["arm"]: r["rank_by_iqm"] for r in of(f, "costs", variant=fee)} == {"heuristic": 1, "ppo": 2, "pac-A": 3, "naive": 4, "oracle": "", "hindsight": ""}
    assert len(of(f, "costs")) == 4 * 7 - 1 and texts(f, "S9") == [MEASURE]


@pytest.mark.parametrize("listed, why", [(True, GONE.format(4)), (False, "block 4 has no list yet")])
def test_s9_that_no_list_has(c, listed, why):
    off_the_lists(c, lambda arm, e: param_of(e))
    if not listed:
        del c.log.lines[4]
    f = found(D.costs, c)
    assert f.tables == {"waits": [{"what": "S9", "why": why}]} and f.sentences == []


def test_a_tie_in_the_ranking(c):
    for k, r in c.records.items():
        if k[0] == "ppo" and k[1].endswith(".P42"):
            r["profit"] = 140.0
    got = {r["arm"]: r["rank_by_iqm"] for r in of(found(D.costs, c), "costs", variant=D.LABELS["P42"])}
    assert got == {"heuristic": 1, "pto": 2, "ppo": 2, "pac-A": 4, "naive": 5, "oracle": "", "hindsight": ""}
    assert D.ranks([0.3, 0.1 + 0.2, None, 0.2]) == [1, 1, "", 3]


def test_nothing_differs_in_the_play(c):
    f = found(D.costs, c)
    assert of(f, "play", variant=P31) == [{"variant": P31, "arm": arm, "episodes": n, "compared": n, "differ": 0, "sku_days_that_differ": 0, "of_sku_days": 0, "money_checked": n}
                                         for arm, n in (("ppo", 40), ("naive", 4))]
    assert {r["variant"] for r in of(f, "play")} == {D.LABELS[p] for p in ("P31", "P32", "P45")}, "the policies see the case pack"


def refused(f, variant=P31):
    """What the table of what waits says of a variant that gives no figure."""
    assert not of(f, "costs", variant=variant) and not texts(f, "S9 P31") and not any(r["on"] == "S9 P31" for r in of(f, "small_gaps"))
    assert len(of(f, "costs")) == 3 * 7, "the other three variants stay"
    return waits(f)[f"S9, {variant}"]


@pytest.mark.parametrize("name, change, words", [
    (FIRST, at(("order_placed", 1, 0)), f"1 of 40 episodes of ppo compared did not play as without the change. {NO_FIGURE}"),
    (FIRST, lambda days: days.pop("spoiled"), f"1 of 40 episodes of ppo compared has a trajectory file that lacks an array. {NO_FIGURE}"),
    (FIRST.replace(".P31", ""), lambda days: days.pop("spoiled"), f"1 of 40 episodes of ppo compared has a trajectory file that lacks an array. {NO_FIGURE}"),
    (f"naive/{W1}.P31/0/-", at(("sales", 2, 1)), f"1 of 4 episodes of naive compared did not play as without the change. {NOT_THE_POLICIES}")])
def test_one_episode_that_plays_otherwise(c, monkeypatch, name, change, words):
    if ".P31" not in name:  # the file without the change is that of the other two costs too
        off_the_lists(c, lambda arm, e: param_of(e) in ("P32", "P45"))
    changed(monkeypatch, (name, change))
    f = found(D.costs, c)
    if ".P31" not in name:
        lacking = {f"S9, {D.LABELS[p]}": GONE.format(4) for p in ("P32", "P45")} | {f"S9, {D.LABELS[p]}: pac-B": GONE.format(4) for p in ("P31", "P42")}
        assert waits(f) == {f"S9, {P31}": words} | lacking and texts(f, "S9") == [], "it can be said of none of the three"
        return
    assert refused(f) == words
    assert next(r["differ"] for r in of(f, "play", variant=P31, arm=name.split("/")[0])) == 1
    assert texts(f, "S9") == statement(P31=NOT_PASSED), "prof-stats' second finding: it stood without a word on this variant"


def test_the_statement_names_each_variant_of_which_it_cannot_be_said(c, made, monkeypatch):
    """D46, in the order of 7.5."""
    changed(monkeypatch, (FIRST, ORDER))
    off_the_lists(c, lambda arm, e: param_of(e) == "P32")
    assert texts(found(D.costs, c), "S9") == statement(P31=NOT_PASSED, P32=NOT_LISTED)
    count = c.records["ppo", f"{W1}.P42", 0, 100]
    count["held_input_days"] = 1
    f = found(D.costs, c)
    assert {f"S9, {D.LABELS[p]}" for p in ("P31", "P32", "P42")} <= waits(f).keys() and texts(f, "S9") == statement(P31=NOT_PASSED, P32=NOT_LISTED), "P42 is none of the three"
    count["held_input_days"] = 0
    held_fault(c, made.fault, FIRST)
    assert texts(found(D.costs, c), "S9") == statement(P31=made.fault, P32=NOT_LISTED)
    off_the_lists(c, lambda arm, e: param_of(e) == "P45")
    f = found(D.costs, c)
    assert texts(f, "S9") == [] and len(of(f, "costs", variant=P31)) == 7, "none of the three is left"


def test_the_money_explains_the_change_or_does_not(c):
    k = ("ppo", f"{W1}.P31", 0, 100)
    c.records[k]["holding_cost"] += 0.005
    assert of(found(D.costs, c), "play", variant=P31, arm="ppo")[0]["differ"] == 0
    c.records[k]["holding_cost"] += 0.015
    f = found(D.costs, c)
    assert refused(f) == f"1 of 40 episodes of ppo compared did not play as without the change. {NO_FIGURE}"


def test_an_episode_without_a_counterpart(c, made):
    del c.records["ppo", W1, 0, 100]
    f, last = found(D.costs, c), IN_PART.format(n=39, of=40)
    row = of(f, "play", variant=P31, arm="ppo")[0]
    assert (row["episodes"], row["compared"]) == (40, 39) and len(of(f, "costs", variant=P31)) == 7
    assert of(f, "play_without_a_counterpart") == [{"variant": D.LABELS[p], "episode": f"ppo/{W1}.{p}/0/100"} for p in ("P31", "P32", "P45")]
    assert [texts(f, f"S9 {p}") for p in S9_INPUTS] == [[paragraph(p, f"{AS_WITHOUT} {last}")] for p in S9_INPUTS] and texts(f, "S9") == [MEASURE], "D48"
    c.records["ppo", f"{W2}.P31", 1, 104]["held_input_days"] = 179
    held_fault(c, made.fault, SECOND)
    assert texts(found(D.costs, c), "S9 P31") == [f"{SHOWN}{COUNT.format(n=1, cause='the feature map', d=made.fault)} {ALIKE} {last}"]


def test_no_episode_has_a_counterpart(c, made):
    """P31 is played on pair 0 alone, which the policies lost without the change. The other two variants keep 30 of their 40."""
    for k in [k for k in c.records if k[0] == "ppo" and (k[1:3] == (W1, 0) or k[1].endswith(".P31") and k[1:3] != (f"{W1}.P31", 0))]:
        del c.records[k]
    f = found(D.costs, c)
    assert {r["variant"]: (r["episodes"], r["compared"]) for r in of(f, "play", arm="ppo")} == {P31: (10, 0), D.LABELS["P32"]: (40, 30), D.LABELS["P45"]: (40, 30)}
    assert of(f, "play", variant=P31, arm="naive")[0]["compared"] == 4, "so the reason speaks of the policies' episodes and not of the variant's (event 4219)"
    assert texts(f, "S9 P31") == [paragraph("P31", UNCHECKED)] and texts(f, "S9 P32") == [paragraph("P32", f"{AS_WITHOUT} {IN_PART.format(n=30, of=40)}")]
    assert texts(f, "S9") == statement(P31=NONE_COMPARED) and len(of(f, "costs", variant=P31)) == 7
    c.records["ppo", f"{W1}.P31", 0, 100]["held_input_days"] = 179
    held_fault(c, made.fault, FIRST)
    f = found(D.costs, c)
    assert texts(f, "S9 P31") == [f"{SHOWN}{COUNT.format(n=1, cause='the feature map', d=made.fault).replace('40', '10')} {UNCHECKED}"]
    assert texts(f, "S9") == statement(P31=NONE_COMPARED)


@pytest.mark.parametrize("listed", [False, True])
def test_a_variant_that_the_policies_did_not_play(c, listed):
    """Event 4219: the list decides on the words. If it has the 40 episodes, the policies lost each to their own errors."""
    for k in [k for k in c.records if k[0] == "ppo" and k[1].endswith(".P31")]:
        del c.records[k]
        if listed:
            c.missing[k] = (A.OWN, None)
    if not listed:
        off_the_lists(c, lambda arm, e: (arm, param_of(e)) == ("ppo", "P31"))
    f = found(D.costs, c)
    assert [(r["arm"], r["episodes"], r["compared"]) for r in of(f, "play", variant=P31)] == [("ppo", 0, 0), ("naive", 4, 4)]
    assert waits(f) == PAC_B_IN_S9 | ({} if listed else {f"S9, {P31}: ppo": GONE.format(4)})
    assert len(of(f, "costs", variant=P31, arm="ppo")) == listed and texts(f, "S9 P31") == [paragraph("P31", UNCHECKED if listed else UNPLAYED)]
    assert texts(f, "S9") == statement(P31=NONE_COMPARED if listed else NOT_PLAYED)


INSTEAD = ("This check changes one setting of the test worlds and shows it in the observation. In {n} of the 40 episodes compared, a trained policy did not price and order "
           "exactly as it does without this change, on {k} of the {K} SKU-days of {those}, although the design holds this input at its fixed value. The cause was a fault "
           "in {cause}. The figures are those of the frozen arm ({d}). They do not show how a policy that cannot see the cost holds up, nor whether it adapts.")
MEASURE = "For the trained policies, those three variants therefore measure how robust a frozen policy that cannot see the cost is, not whether it adapts."
AS_WITHOUT = ("This change reaches none of the inputs they read. On each pair the trained policies therefore price and order exactly as they do without it, and "
              "only their costs are counted again.")
ALIKE = "The trained policies still priced and ordered exactly as they do without this change."
IN_PART = "This was checked on {n} of their {of} episodes with the change; for the rest there was no episode without it to compare with."
UNCHECKED = "None of the trained policies' episodes with the change could be compared with one without it, so this run did not check that they price and order alike."
UNPLAYED = "The trained policies have no episode with the change on the campaign's list, so this run did not check that they price and order as they do without it."
S9_INPUTS = {"P31": ("the holding rate (holding_rate)", "every world in training has the same holding rate"),
             "P32": ("the order fee (order_fee)", "every world in training has the same order fee"),
             "P45": ("the disposal rate (disposal_rate)", "disposal costs nothing in any world in training")}


def paragraph(param, last):
    """Section 10's on a variant."""
    what, why = S9_INPUTS[param]
    return FRONT.format(what=what, why=why, formula="The tuned heuristic reads them by formula. ") + last


def statement(**why):
    """7.5's, and each variant of which it cannot be said."""
    names = {"P31": "holding-rate", "P32": "order-fee", "P45": "disposal"}
    return [" ".join([MEASURE, *(f"This cannot be said of the {names[p]} variant ({x})." for p, x in why.items())])]


def held_fault(c, d, *episodes, cause="the feature map", param="P31"):
    c.log.config.setdefault("held_fault", {})[param] = {"decision": d, "cause": cause, "episodes": [*episodes]}


@pytest.mark.parametrize("cause", ["the feature map", "the runner"])
def test_a_decision_on_the_cause_releases_the_figures(c, made, monkeypatch, cause):
    changed(monkeypatch, (FIRST, ORDER))
    held_fault(c, made.fault, FIRST, cause=cause)
    c.records["ppo", f"{W1}.P31", 0, 100]["held_input_days"] = 179  # D38
    f = found(D.costs, c)
    assert {r["mark"] for r in of(f, "costs", variant=P31)} == {f"1 of 40 episodes differ ({made.fault})"} and waits(f) == PAC_B_IN_S9
    assert next((r["held_input_days"], r["episodes_with_another_count"]) for r in of(f, "costs", variant=P31, arm="ppo")) == ("7199 of 7200", 1)
    assert texts(f, "S9 P31") == [INSTEAD.format(n=1, k=1, K=6, those="that episode", cause=cause, d=made.fault)]
    assert texts(f, "S9") == [f"{MEASURE} This cannot be said of the holding-rate variant ({made.fault})."]
    assert of(f, "play", variant=P31, arm="ppo") == [{"variant": P31, "arm": "ppo", "episodes": 40, "compared": 40, "differ": 1, "sku_days_that_differ": 1, "of_sku_days": 6,
                                                      "money_checked": 39}]


COUNT = "In {n} of the 40 episodes the count of days on which the held input differed from its fixed value was not the expected one, through a fault in {cause} ({d})."
SHOWN = "This check changes one setting of the test worlds and shows it in the observation. "


@pytest.mark.parametrize("cause", ["the feature map", "the runner"])
def test_a_count_that_alone_is_wrong(c, made, cause):
    """Event 3644: the decision names an episode whose play is the same."""
    c.records["ppo", f"{W1}.P31", 0, 100]["held_input_days"] = 179
    held_fault(c, made.fault, FIRST, cause=cause)
    f, told = found(D.costs, c), COUNT.format(n=1, cause=cause, d=made.fault)
    assert {r["mark"] for r in of(f, "costs", variant=P31)} == {f"the count of held-input days is not the expected one in 1 of 40 episodes ({made.fault})"}
    assert next(r["held_input_days"] for r in of(f, "costs", variant=P31, arm="ppo")) == "7199 of 7200" and waits(f) == PAC_B_IN_S9
    assert texts(f, "S9 P31") == [f"{SHOWN}{told} {ALIKE}"] and texts(f, "S9") == [MEASURE]
    c.records["ppo", f"{W1}.P42", 0, 100]["held_input_days"] = 1
    held_fault(c, made.fault, f"ppo/{W1}.P42/0/100", param="P42", cause=cause)
    f = found(D.costs, c)
    assert texts(f, "S9 P42") == [SHOWN + told.replace("the held input", "a held input")] and len(of(f, "costs")) == 4 * 7, "nobody compared the play there (D39)"
    del c.log.config["recount"]["S9"]
    with pytest.raises(R.Refused, match=re.escape(FIRST)):
        found(D.costs, c)


def test_a_play_that_differs_before_the_counts_are_counted_again(c, made, monkeypatch):
    """Event 3706: the decision can name it, and no row has a number of held-input days."""
    changed(monkeypatch, (FIRST, ORDER))
    held_fault(c, made.fault, FIRST)
    c.records["ppo", f"{W1}.P31", 0, 100]["held_input_days"] = 179
    del c.log.config["recount"]["S9"]
    f = found(D.costs, c)
    assert {(r["mark"], r["input_counts"], r["held_input_days"], r["episodes_with_another_count"]) for r in of(f, "costs", variant=P31)} == {
        (f"1 of 40 episodes differ ({made.fault})", "held-input days: not yet counted again (T3.10)", "", "")}
    assert texts(f, "S9 P31") == [INSTEAD.format(n=1, k=1, K=6, those="that episode", cause="the feature map", d=made.fault)] and waits(f) == PAC_B_IN_S9


def test_a_count_and_a_play_in_two_episodes(c, made, monkeypatch):
    """D39: each has its sentence, and nobody says that the policies played alike."""
    changed(monkeypatch, (FIRST, ORDER))
    c.records["ppo", f"{W2}.P31", 1, 104]["held_input_days"] = 0
    held_fault(c, made.fault, FIRST)
    assert SECOND in refused(found(D.costs, c))
    held_fault(c, made.fault, FIRST, SECOND)
    f, told = found(D.costs, c), INSTEAD.format(n=1, k=1, K=6, those="that episode", cause="the feature map", d=made.fault)
    assert texts(f, "S9 P31") == [f"{told} {COUNT.format(n=1, cause='the feature map', d=made.fault)}"]
    assert {r["mark"] for r in of(f, "costs", variant=P31)} == {
        f"1 of 40 episodes differ ({made.fault}); the count of held-input days is not the expected one in 1 of 40 episodes ({made.fault})"}
    assert texts(f, "S9") == [f"{MEASURE} This cannot be said of the holding-rate variant ({made.fault})."]
    c.records["ppo", f"{W1}.P31", 0, 100]["held_input_days"] = 179
    assert COUNT.format(n=2, cause="the feature map", d=made.fault) in texts(found(D.costs, c), "S9 P31")[0], "the count is wrong in both"


def test_two_episodes_and_all_three_variants_under_a_decision(c, made, monkeypatch):
    others = [f"ppo/{W1}.{p}/0/100" for p in ("P32", "P45")]
    changed(monkeypatch, (FIRST, ORDER), (SECOND, at(("action_price", 0, 1), ("price", 0, 1), ("sales", 2, 1))), *((x, ORDER) for x in others))
    held_fault(c, made.fault, FIRST, SECOND)
    f = found(D.costs, c)
    assert texts(f, "S9 P31") == [INSTEAD.format(n=2, k=2, K=12, those="those episodes", cause="the feature map", d=made.fault)]
    assert not of(f, "costs", variant=D.LABELS["P32"]) and texts(f, "S9") == [], "P32 and P45 wait, and no variant is left of which it can be said"
    for param, x in zip(("P32", "P45"), others, strict=True):
        held_fault(c, made.fault, x, param=param)
    f = found(D.costs, c)
    assert len(of(f, "costs")) == 4 * 7 and texts(f, "S9") == []


@pytest.mark.parametrize("changes, named, cause, words", [
    ([(FIRST, ORDER), (SECOND, ORDER)], [FIRST], "the feature map", SECOND),
    ([(FIRST, ORDER)], [], "the feature map", FIRST),
    ([(FIRST, ORDER)], [FIRST], "the simulator", "the simulator"),
    ([(FIRST, ORDER), (f"naive/{W2}.P31/0/-", ORDER)], [FIRST], "the feature map", "naive"),
    ([(FIRST, ORDER), (f"naive/{W2}.P31/0/-", ORDER)], [FIRST, f"naive/{W2}.P31/0/-"], "the feature map", "naive reads no cost"),
    ([(FIRST, at(("sales", 0, 0), ("lost", 0, 0)))], [FIRST], "the feature map", "10.6"),
    ([(FIRST, at(("sales", 0, 0), ("action_order", 1, 0), ("order_placed", 1, 0)))], [FIRST], "the feature map", "10.6"),
    ([(FIRST, at(("action_order", 0, 0), ("sales", 1, 0), ("on_hand_end", 0, 1)))], [FIRST], "the feature map", "10.6"),
    ([(FIRST, at(("price", 0, 0)))], [FIRST], "the feature map", "10.6"),
    ([(FIRST, lambda days: days.pop("lost"))], [FIRST], "the feature map", "lacks an array")])
def test_a_decision_that_releases_nothing(c, made, monkeypatch, changes, named, cause, words):
    changed(monkeypatch, *changes)
    held_fault(c, made.fault, *named, cause=cause)
    why = refused(found(D.costs, c))
    assert words in why and made.fault in why


def test_money_alone_releases_nothing(c, made):
    c.records["ppo", f"{W1}.P31", 0, 100]["holding_cost"] += 0.02
    held_fault(c, made.fault, FIRST)
    assert "10.6" in refused(found(D.costs, c))


def test_a_missing_array_says_nothing_of_the_cause(c, made, monkeypatch):
    changed(monkeypatch, (FIRST, lambda days: days.pop("lost")))
    held_fault(c, made.fault, FIRST)
    assert "10.6" not in refused(found(D.costs, c))


def test_a_name_that_does_not_differ_is_refused(c, made, monkeypatch):
    changed(monkeypatch, (FIRST, ORDER))
    held_fault(c, made.fault, FIRST, SECOND)
    with pytest.raises(R.Refused, match=re.escape(SECOND)):
        found(D.costs, c)
    c.log.config["held_fault"] = {"P42": {"decision": made.fault, "cause": "the runner", "episodes": [f"ppo/{W1}.P42/0/100"]}}
    with pytest.raises(R.Refused, match="P42"):
        found(D.costs, c)


@pytest.mark.parametrize("field, value, words", [("value", 0.3, "0.3"), ("seeds", None, "4 planned")])
def test_a_variant_that_is_not_the_designs(c, monkeypatch, field, value, words):
    if field == "seeds":
        monkeypatch.setattr(D, "S9_SEEDS", 5)
        words = "has 4 planned pairs on its list, and the design has 10"
    else:
        c.log.lines[4] = [x | {"episodes": [e | ({"variant": {"param": "P31", "value": value}} if e["variant"] and e["variant"]["param"] == "P31" else {})
                                            for e in x["episodes"]]} for x in c.log.lines[4]]
    with pytest.raises(R.Refused, match=re.escape(words)):
        found(D.costs, c)


# ------------------------------------------------------------------------------------- 10. the sentence on held inputs
def test_the_sentences_of_s9(c):
    f = found(D.costs, c)
    assert [texts(f, f"S9 {param}") for param in S9_INPUTS] == [[paragraph(param, AS_WITHOUT)] for param in S9_INPUTS]
    assert texts(f, "S9 P42") == [] and texts(f, "S9") == [MEASURE]


def test_the_fixed_sentences_are_the_texts():
    for words in (*D.HELD.values(), *D.BESIDE_C21.values(), *D.MEASURES.values(), D.CHECK_OF_S8):
        for piece in re.split(r"\{\w*\}", words.removesuffix(".")):  # 7.5 names its source before S8's full stop
            assert " ".join(piece.split()) in TEXT, piece
    for sentence in D.WHAT_A_SHARE_SAYS.rstrip(".").split(". "):  # in the text the first begins with "It", and two go on
        assert sentence.removeprefix("The untrained-input share ") in TEXT, sentence


def test_the_labels_have_the_values_of_env_spec():
    table = {m[1]: [x.strip() for x in m[0].split("|")] for m in re.finditer(r"^\| (P31|P32|P42|P45) \|.*$", (R.ROOT / "docs" / "env_spec.md").read_text(), re.MULTILINE)}
    for param, (base, top) in {"P31": ("0.25", "0.40"), "P32": ("0.25", "1.00"), "P42": ("4", "12"), "P45": ("0", "0.10")}.items():
        default, span = table[param][4], table[param][5]
        assert re.match(rf"(Perishables )?{re.escape(base)}(;|$)", default) and re.match(rf"(Perishables )?[\d.]+ to {re.escape(top)}(;|$)", span), param
        numbers = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", D.LABELS[param])]
        assert numbers == [float(top), float(base)] and D.TOPS[param] == float(top)
    said = " ".join(TEXT[TEXT.index("- S9 (operating costs"):].split())[:700]
    assert all(x in said for x in ("P31 = 0.40", "P32 = 1.00", "P42's perishable value = 12", "P45 = 0.10"))


def test_the_arrays_are_those_that_the_runner_writes():
    assert {*D.ARRAYS} == {"action_price", "action_order", *TRAJECTORY} and len(D.ARRAYS) == 9


@pytest.mark.parametrize("param, days, words", [("P31", 179, "1 of ppo's 40 episodes"), ("P42", 1, "1 of ppo's 40 episodes")])
def test_the_held_days_of_s9(c, param, days, words):
    c.records["ppo", f"{W1}.{param}", 0, 100]["held_input_days"] = days
    f = found(D.costs, c)
    assert not of(f, "costs", variant=D.LABELS[param]) and len(of(f, "costs")) == 3 * 7
    assert waits(f)[f"S9, {D.LABELS[param]}"] == f"{words} there has another number of held-input days than the design gives (4.3). {NO_FIGURE}"
    assert texts(f, "S9") == (statement(P31=NOT_PASSED) if param == "P31" else [MEASURE]), "7.5 speaks of the other three"
    del c.log.config["recount"]["S9"]
    f = found(D.costs, c)
    assert len(of(f, "costs")) == 4 * 7 and {(r["input_counts"], r["held_input_days"]) for r in of(f, "costs")} == {
        ("held-input days: not yet counted again (T3.10)", "")}, "read by nothing"


# ------------------------------------------------------------------------------------- 19. the input counts and C2.1
def seeds(row):
    return [row[str(k)] for k in C.PPO]


def test_the_shares(c):
    f = found(D.input_shares, c)
    got = {(r["on"], r["input"]): r for r in of(f, "input_shares")}
    for on, (held, untrained, clip, n) in {
            "P_test": (["0.0%"] * 11, ["5.0%", *["10.0%"] * 5, *["0.0%"] * 5], ["5.0%"] * 11, 80),
            "development worlds": (["0.0%"] * 11, ["2.5%", *["5.0%"] * 5, *["0.0%"] * 5], ["10.0%"] * 11, 40),
            "S8": (["100.0%"] * 11, ["10.0%"] * 11, ["10.0%", *["5.0%"] * 5, *["15.0%"] * 5], 80),
            f"S9, {P31}": (["100.0%"] * 11, ["0.0%"] * 11, ["0.0%"] * 11, 40), f"S9, {D.LABELS['P42']}": (["0.0%"] * 11, ["0.0%"] * 11, ["0.0%"] * 11, 40)}.items():
        for name, expected in (("held", held), ("untrained", untrained), ("at the clip", clip)):
            r = got[on, name]
            assert [r["share"], *seeds(r)] == expected and (r["episodes"], r["missing"]) == (n, ""), (on, name)
    fields = {(r["on"], r["field"]): r["share"] for r in of(f, "clip_by_field")}
    assert (fields["P_test", "on_hand"], fields["P_test", "sales_hist"], fields["development worlds", "on_hand"], fields["S8", "on_hand"]) == ("1.0%", "0.0%", "2.0%", "1.0%")
    assert next(r for r in of(f, "clip_by_field") if (r["on"], r["field"]) == ("P_test", "on_hand"))["109"] == "1.0%" and "waits" not in f.tables


UNTRAINED = ("On 5.0% (0.0% to 10.0% over the ten training seeds) of their test observations, an input that never varied in a policy's own training took a new value (one or more "
             "of those that never varied in training: in every seed, day_of_year; in some seeds only, shelf_life); the policies' response to it was not trained (on the dev "
             "worlds: 2.5%, 0.0% to 5.0% over the ten training seeds).")
CLIPPED = ("On 5.0% (5.0% to 5.0% over the ten training seeds) of their test observations, a normalised input sat at the normaliser's clip of 10 (on_hand on 1.0% of its "
           "input-days, 2.0% on the development worlds); on the dev worlds the share was 10.0% (10.0% to 10.0% over the ten training seeds). This counts clipping that training may "
           "also have seen, and is an upper bound on how often a rarely-varied input was clipped; moves inside the clip are not counted.")


def test_the_sentences_beside_c21(c, made):
    assert texts(found(D.input_shares, c), "H2 C2.1") == [UNTRAINED, CLIPPED]
    c.records["ppo", W1, 0, 100]["held_input_days"] = 1
    with pytest.raises(R.Refused, match="in one episode of ppo on P_test") as e:
        found(D.input_shares, c)
    assert "165" not in str(e.value), "no score"
    c.log.config["held_days"] = [["order_fee"], made.fault]
    held = "On 0.01% of their test observations, an input that the design fixes differed from its fixed value (order_fee); the trained policies did not see the difference."
    assert texts(found(D.input_shares, c), "H2 C2.1") == [held, UNTRAINED, CLIPPED]
    assert not any(A.NOT_AS_TYPED.search(x) for x in (held, UNTRAINED, CLIPPED)), "each is a claim"


def test_the_small_gaps_under_a_changed_setting(c):
    for world in (f"{W1}.constrained", f"{W1}.P31"):
        c.records["oracle", world, 0, None]["profit"] = 105.0
    for part, expected in ((D.regimes, ("S8", f"{W1}.constrained/0", "5.0", "80.0", "11.200")), (D.costs, ("S9 P31", f"{W1}.P31/0", "5.0", "52.5", "6.000"))):
        assert [(r["on"], r["pair"], r["D"], r["median_D"], r["NS"]) for r in of(found(part, c), "small_gaps") if r["arm"] == "ppo"] == [expected]
    c.records["oracle", f"{W2}.P45", 1, None]["profit"] = 100.0
    assert of(found(D.costs, c), "pairs_without_a_gap") == [{"on": "S9 P45", "score": "NS", "pair": f"{W2}.P45/1", "reason": "D is 0 or less"}]


def test_what_the_configuration_may_not_say(c, made, monkeypatch):
    with monkeypatch.context() as patch:
        patch.setattr(A, "TEST_SEEDS", 10)
        with pytest.raises(R.Refused, match="S8 has 8 planned pairs"):
            found(D.regimes, c)
    c.log.config["held_fault"] = {"S8": {"decision": made.fault, "cause": "the runner", "episodes": []}}
    assert texts(found(D.regimes, c), "S8") == [OF_S8, MEASURES_S8], "nothing is wrong, and it names nothing"
    c.log.config["held_fault"] = {"P47": {"decision": made.fault, "cause": "the runner", "episodes": []}}
    res = A.results(c, ("H2",))
    with pytest.raises(R.Refused, match="P47"):
        D.add(res, c)


def test_an_episode_without_a_count(c):
    c.records["ppo", W1, 0, 100]["clip_input_days"] = None
    with pytest.raises(R.Refused, match="an episode of ppo on P_test has no clip_input_days"):
        found(D.input_shares, c)
    assert D.pooled(np.array([[1.0, 2.0], [np.nan, 4.0]]), np.array([[10.0, 40.0], [np.nan, 10.0]]))[0] == 7 / 60, "a share of sums, not a mean of shares"


def test_the_shares_of_a_check_that_fails_stay(c):
    c.records["ppo", f"{W1}.constrained", 2, 103]["held_input_days"] = 179
    c.records["ppo", f"{W1}.P31", 0, 100]["held_input_days"] = 0
    assert found(D.regimes, c).tables.keys() == {"waits"}
    f = found(D.input_shares, c)
    held = {r["on"]: (r["share"], r["103"], r["100"]) for r in of(f, "input_shares", input="held")}
    assert held["S8"] == ("99.99%", "99.9%", "100.0%") and held[f"S9, {P31}"] == ("97.5%", "100.0%", "75.0%")
    assert [D.percent(x) for x in (1.0, 0.9999, 0.99999, 0.0, 0.00001, -0.05)] == ["100.0%", "99.99%", "99.999%", "0.0%", "0.001%", "-5.0%"]


def without_dev_runs(c, *seeds):
    return replace(c.log, runs={name: r for name, r in c.log.runs.items() if not (r.campaign == "dev-v1" and r.arm == "ppo" and r.keys[0][3] in seeds)})


@pytest.mark.parametrize("where", ["P_test", "development worlds"])
def test_a_training_seed_without_an_episode(c, where):
    if where == "P_test":
        c.records = {k: r for k, r in c.records.items() if k[0] != "ppo" or k[1] not in C.WORLDS or k[3] != 107}
    else:
        c.log = without_dev_runs(c, 107)
    with pytest.raises(R.Refused, match=f"training seed 107 has no episode on {where}"):
        found(D.input_shares, c)


def test_no_share_stands_without_the_final_seeds_on_dev_worlds(c):
    c.log = without_dev_runs(c, *C.PPO)
    with pytest.raises(R.Refused, match="recount of dev-v1: ppo's final seeds have no episode there"):
        found(D.input_shares, c)


def test_a_field_that_the_dev_worlds_lack(c):
    for k in c.records:
        if k[0] == "ppo" and k[1] in C.WORLDS:
            c.records[k] |= {"clip_input_days_by_field": c.records[k]["clip_input_days_by_field"] | {"arrivals": {"clipped": 1, "input_days": 9000}}}
    with pytest.raises(R.Refused, match="`arrivals`"):
        found(D.input_shares, c)


def test_no_sentence_without_a_count_on_the_test_pairs(c):
    for k, r in c.records.items():
        if k[0] == "ppo" and k[1] in C.WORLDS:
            r |= {"untrained_input_days": 0, "clip_input_days": 0}
    f = found(D.input_shares, c)
    assert texts(f, "H2 C2.1") == [] and len(of(f, "input_shares", on="P_test")) == 3


def test_the_caption_of_the_shares(c, made):
    d = c.log.config["normaliser"]["decision"]
    caption = next(x["text"] for x in found(D.input_shares, c).sentences if x["place"] == "table input_shares" and x["where"] == "caption")
    assert caption == (
        "The untrained-input share bounds how often an untrained input moved, not how much the action changed. It detects new values of single inputs, not new combinations. It also "
        "misses inputs that varied rarely in training. For them the clip-input share gives an upper bound on how often such an input was clipped, and it is silent on moves that "
        f"stay inside the clip. The frozen normaliser clips at 10 and has an epsilon of 1e-08; the structural scales are 366 for `day_of_year` and 30 for `shelf_life` ({d}).")


def test_a_missing_episode_in_the_shares(c):
    k = ("ppo", W1, 0, 100)
    del c.records[k]
    c.missing[k] = ("machine-lost", None)
    r = of(found(D.input_shares, c), "input_shares", on="P_test", input="untrained")[0]
    assert (r["episodes"], r["missing"], r["100"], r["share"]) == (79, "1 missing (machine-lost 1)", "10.0%", "4.9%"), "39 x 18 of 79 x 180"


@pytest.mark.parametrize("gone, words", [("normaliser", "normaliser"), ("c_run", "C_run")])
def test_no_share_stands_without_t36s_record(c, gone, words):
    del c.log.config[gone]
    with pytest.raises(R.Refused, match=words):
        found(D.input_shares, c)


@pytest.mark.parametrize("own", [[], None])
def test_an_untrained_day_of_a_seed_without_untrained_inputs(c, own):
    never, d = c.log.config["c_run"]
    c.log.config["c_run"] = [{k: v for k, v in (never | {"102": own}).items() if v is not None}, d]
    with pytest.raises(R.Refused, match="102"):
        found(D.input_shares, c)


# ----------------------------------------------------------------------------------------------- 20. the recounts
PLACES = {"P_test": "the input counts on P_test, and 4.3's sentences beside C2.1", "dev-v1": "the input counts on the development worlds", "S8": "the input counts in S8",
          "S9": "the input counts in S9"}


def test_no_share_before_the_recounts(c):
    del c.log.config["recount"], c.log.config["normaliser"], c.log.config["c_run"]
    f = found(D.input_shares, c)
    assert f.tables.keys() == {"waits"} and f.sentences == []
    assert waits(f) == dict.fromkeys(PLACES.values(), "not yet counted again (T3.10)")
    for k, r in c.records.items():
        if k[0] == "ppo":
            r |= {"held_input_days": 7, "untrained_input_days": 7, "clip_input_days": 7}
    assert found(D.input_shares, c).tables == f.tables, "the same whatever the counts are"


def test_the_entry_of_the_test_pairs_alone(c):
    c.log.config["recount"] = {"P_test": c.log.config["recount"]["P_test"]}
    f = found(D.input_shares, c)
    assert f.tables.keys() == {"waits"} and f.sentences == []
    assert waits(f)[PLACES["P_test"]] == "no share stands without its dev share (4.3), which is not yet counted again (T3.10)"


def test_the_entries_of_the_test_and_the_dev_pairs(c):
    entries = c.log.config["recount"]
    c.log.config["recount"] = {k: entries[k] for k in ("P_test", "dev-v1")}
    f = found(D.input_shares, c)
    assert {r["on"] for r in of(f, "input_shares")} == {"P_test", "development worlds"} and texts(f, "H2 C2.1") == [UNTRAINED, CLIPPED]
    assert waits(f).keys() == {PLACES["S8"], PLACES["S9"]}


@pytest.mark.parametrize("part", ["P_test", "S8", "S9", "dev-v1"])
def test_a_recount_that_does_not_hold(c, made, part):
    """Older than its part, by somebody else, or without its runs."""
    right, early, call = c.log.config["recount"][part], made.early[part], D.regimes if part == "S8" else D.input_shares
    notes = {e["seq"]: e for e in c.log.events if e["type"] == "note"}
    runs = sorted(re.findall(r"R-\d{8}-\d{6}-\w{6}", notes[right]["data"]["text"]))
    if part == "dev-v1":  # it is in no block, so its note has to follow the end of its last run, and the early one does
        c.log.config["recount"][part] = early
        assert of(found(call, c), "input_shares", on="development worlds")
        early = max(c.log.runs[name].end_seq for name in runs) - 1
        c.log = replace(c.log, events=[*c.log.events, notes[right] | {"seq": early}])
    last = R.closing_notes(c.log, (4,))[4][-1].event["seq"]
    by_another, between = notes[right] | {"seq": 10**6, "actor": "run-operator"}, notes[right] | {"seq": last - 0.5}
    c.log = replace(c.log, events=[*c.log.events, by_another, between])
    c.log.config["recount"][part] = last - 0.5
    if part == "S9":  # block 4 closed last
        with pytest.raises(R.Refused, match="is older than the closing note of its block"):
            found(call, c)
    else:
        assert found(call, c).tables.keys() - {"waits"}
    for entry, words in ((early, "is older than"), (10**6, "no note of the integrity-auditor"), (10**6 + 1, "no note of the integrity-auditor")):
        c.log.config["recount"][part] = entry
        with pytest.raises(R.Refused, match=f"recount of {part}: {entry} .*{words}"):
            found(call, c)
    for left in ([], runs[1:]):
        shorter = notes[right] | {"data": notes[right]["data"] | {"text": "Counted again: " + ", ".join(left)}}
        c.log = replace(c.log, events=[shorter if e["seq"] == right else e for e in c.log.events], config=c.log.config | {"recount": c.log.config["recount"] | {part: right}})
        if left and part != "S8":
            assert found(call, c).tables, "one run of the part is enough"
        else:
            with pytest.raises(R.Refused, match=f"recount of {part}: {right} does not name {runs[0]}"):
                found(call, c)


def test_a_recount_in_the_state_under_a_first_closing_note(c, made):
    """Section 16: a note that names runs of the later state is not on file for the earlier one, and nothing is refused."""
    c.log.config["recount"] = {part: 10**6 for part in made.early}
    c.log = replace(c.log, first=True)
    assert waits(found(D.regimes, c)) == PAC_B | {"S8": f"the held-input days of ppo's episodes there are not yet counted again (T3.10). {CITED}"}
    assert waits(found(D.input_shares, c)) == dict.fromkeys(PLACES.values(), "not yet counted again (T3.10)")
    assert {r["input_counts"] for r in of(found(D.costs, c), "costs")} == {"held-input days: not yet counted again (T3.10)"}


def test_a_decision_in_the_place_of_a_note(c, made):
    c.log.config["recount"] = dict.fromkeys(c.log.config["recount"], made.fault)
    assert len(of(found(D.input_shares, c), "input_shares")) == 7 * 3 and of(found(D.regimes, c), "regimes")
    c.log.config["recount"]["S8"] = "D-0001"
    with pytest.raises(R.Refused, match="recount of S8"):
        found(D.regimes, c)


# ------------------------------------------------------------------------------------------------- all of it in one run
def test_these_parts_in_the_one_result(made):
    res = A.results(made.c, ("H2",))
    before = [x["text"] for x in res.sentences if (x["place"], x["where"]) == ("H2", "results")]
    res.sentences.append({"place": "H1", "where": "results", "text": "a sentence of another family"})
    D.add(res, A.fallback(made.c))
    body = [x for x in res.sentences if x["where"] == "results"]
    assert [x["text"] for x in body[:len(before) + 2]] == [*before, UNTRAINED, CLIPPED] and [x["place"] for x in body[len(before):][:3]] == ["H2 C2.1", "H2 C2.1", "H1"]
    assert not any(x["place"].startswith(("S8", "S9", "H2 C2.1")) for x in res.sentences if x["where"] == "abstract")
    assert {*res.tables} >= {"regimes", "costs", "play", "input_shares", "clip_by_field"} and len(rows(res, "second_list", list="S8")) == 6
    used = {r["run_id"] for k, r in made.c.records.items() if k[1].endswith((".constrained", ".P31"))}
    assert used <= res.used and {r.id for r in made.c.log.runs.values() if r.campaign == "dev-v1" and r.arm == "ppo" and r.keys[0][3] in C.PPO} <= res.used
    assert {r["on"] for r in rows(res, "pairs_without_a_gap")} <= {"P_test", "P_LLM", "S8", *(f"S9 {p}" for p in D.LABELS)}


def test_s9_waits_for_its_blocks(made):
    c = replace(made.c, closed={1: None})
    f = found(D.costs, c)
    assert f.tables.keys() == {"waits"} and waits(f) == PAC_B_IN_S9 | {"S9": "block 2 was not read"} and f.sentences == []
    assert waits(found(D.regimes, c)) == PAC_B | {"S8": f"block 2 was not read. {CITED}"}


def test_s9_needs_block_2_if_any_variant_has_an_arm_of_it(c):
    c = replace(c, closed={1: None, 4: None})
    off_the_lists(c, lambda arm, e: (arm, param_of(e)) == ("pac-A", "P31"))
    assert waits(found(D.costs, c)) == PAC_B_IN_S9 | {f"S9, {P31}: pac-A": GONE.format(4), "S9": "block 2 was not read"}
    off_the_lists(c, lambda arm, e: arm == "pac-A" and param_of(e))
    f = found(D.costs, c)
    assert waits(f) == PAC_B_IN_S9 | {what.replace("pac-B", "pac-A"): why for what, why in PAC_B_IN_S9.items()} and len(of(f, "costs")) == 4 * 6


def test_the_state_under_a_first_closing_note_waits_where_a_later_one_would_be_refused(made, monkeypatch):
    """Section 16: the configuration was written for the later state."""
    c = replace(made.c, log=replace(made.c.log, config=made.c.log.config | {"held_fault": {"P31": {"decision": made.fault, "cause": "the runner", "episodes": [FIRST]}}}))
    res = A.results(c, ("H2",))
    with pytest.raises(R.Refused, match=re.escape(FIRST)):
        D.add(res, c)
    res = A.results(c, ("H2",))
    res.first = True
    D.add(res, c)
    assert FIRST in next(r["why"] for r in res.tables["waits"] if r["what"] == "S9") and "costs" not in res.tables and res.tables["regimes"]


def test_the_arrays_of_two_episodes_are_held_day_by_day():
    """The rule of event 3594 on small arrays: 3 days, 2 SKUs."""
    base = {name: np.zeros((3, 2)) for name in D.ARRAYS}

    def state(*places):
        other = {name: v.copy() for name, v in base.items()}
        at(*places)(other)
        return D.compared(other, base)
    assert state() == ("same", 0) and state(("action_order", 2, 1)) == ("play", 1)
    assert state(("action_price", 0, 0), ("price", 0, 0), ("price_index", 0, 0), ("order_placed", 0, 1), ("action_order", 0, 1)) == ("play", 2)
    assert state(("order_placed", 0, 0)) == ("other", 1) and state(("sales", 0, 0)) == ("other", 0)
    assert state(("action_order", 1, 0), ("sales", 1, 0), ("on_hand_end", 1, 0)) == ("play", 1)
    assert state(("action_order", 1, 0), ("sales", 0, 0)) == ("other", 1) and state(("action_order", 1, 0), ("sales", 0, 1)) == ("other", 1)
    assert D.compared({k: v for k, v in base.items() if k != "lost"}, base) == ("lacks", 0)
    nan = base | {"action_price": np.full((3, 2), np.nan)}
    assert D.compared(nan, nan) == ("same", 0)
