"""The analyses that read single products: S10 to S14 of protocol 7.5, 5.6, both of 5.4's lists and the bound of one SKU. Every expected number
was worked out by hand in docs/review_responses/T3.7e-expected.md, before this file and before analysis/products.py. The sections are its."""
import csv
import json
import re
import runpy
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import constructed as C
import numpy as np
import pytest
import simkit as K
import small_changes
import stores as S
from arms import data, ten
from campaigns import as_a_run
from test_bound import WORDS as OF_CONFIRM
from test_one_run import without_the_words
from test_results import runs_of, twice

from analysis import confirm as A
from analysis import describe
from analysis import products as P
from analysis import records as R
from experiments import evaluate, t33_report

W1, W2 = C.WORLDS
ROOT = Path(P.__file__).resolve().parents[1]
YES = "D-0001"  # any decision of the constructed ledger
SOURCES, LISTS = ("data", "weak", "edge"), ("test pairs", "development worlds")
DATA, WEAK, EDGE = ("items whose price elasticity comes from the data (2)", "items with an imprecise estimate, used by assumption (2)",
                    "items set at the edge of the assumed margin band, by assumption (2)")
OPENING = "Split by where the items' price elasticity comes from, this result holds for "
LAST = (" A result holds for a group if the group's 95% interval lies on the same side of zero (secondary, unadjusted). Where it does not, the group may be "
        "too small to show it, and the groups are not compared with each other.")
BOTH = (" A result holds for a group if both of the group's 95% intervals, one on each scale, lie on the same side of zero (secondary, unadjusted). Where they "
        "do not, the group may be too small to show it, and the groups are not compared with each other.")
NOTHING = "so there is no result to split. The intervals by source are in the table."
NOT_PUBLIC = "The split by the source of the items' price elasticity is not public, so we make no claim about pricing from this result."
NO_SEEDS = "the ten values by training seed are held back, because the group has fewer than ten items"  # D-0379
WOULD_FOLLOW = "the ten values by training seed are held back, because those of a group with fewer than ten items would follow from them"
WAITS = "days on which a fallback acted: not yet counted again (T4.9)"  # D32
FEW = "With 4 evaluation seeds per world, the within-world variance is understated by a factor of about 0.75, so this interval is too narrow."
FEW_DEV = f"{FEW} It also conditions on the 2 development worlds and says nothing about other stores."
# round 2 (D-0419, D-0437)
NO_SHARE = "the share of the gap is in blobs/closed.json alone, because with another share it would give the group's gap on the pairs of one store"
TOO_FEW = "held back: the group has fewer than ten items, or the figure of such a group would follow from it; the figures are in blobs/closed.json"
ONE_STORE = "held back: a figure on the pairs of one store alone is in it or would follow from it; the figures are in blobs/closed.json"
ROUNDED = "rounded as the paper prints it; the full figures are in blobs/closed.json"
ERRORS_IN_WORDS = "with the episodes that an arm lost to its own errors at its lowest result, the interval is given in words alone"
SIX_IN_WORDS = "the interval is given in words alone, because on six pairs its ends are two pairs' own values"
MEAN_IN_WORDS = "the mean of the pairs' own shares is given in words alone, because a value on the pairs of one store could follow from it and the share"
NOT_GIVEN = " What is not given here is held back, because a group behind it has fewer than ten items. The full sentence is in blobs/closed.json."


def about(*x):
    """The page has six digits."""
    return pytest.approx(x[0] if len(x) == 1 else list(x), abs=6e-7)


def added(shop, families=("H2", "H1"), first=False, both=False, tables=None, **config):
    """What products.add puts into the one result. first: as in the copy for a block's first closing note. both: after T3.7d's part, as in confirm.py's run.
    tables: what T3.7d's part would have there. config: keys of the configuration that this run has."""
    c = shop.checked(families, **config)
    res = A.results(c, families)
    res.first = first
    res.tables |= tables or {}
    c = A.fallback(A.of_closed_blocks(c))
    for add in (describe.add, P.add) if both else (P.add,):
        add(res, c)
    R.other_runs(c, res.used, sorted(res.used))  # every run that it read is an official one that ended ok
    return res


def row(rows, **who):
    found = [r for r in rows if all(r.get(k) == v for k, v in who.items())]
    assert len(found) == 1, (who, len(found))
    return found[0]


def said(res, place):
    return [s["text"] for s in res.sentences if s["place"] == place]


def split(res, comparison, figure="difference"):
    """{the store or a source: (estimate, 95% interval)} in full, from the closed file."""
    return {g: (r["estimate"], r["interval_95"]) for g in ("whole store", *SOURCES)
            for r in [row(res.closed["by_source"], comparison=comparison, figure=figure, group=g)]}


@pytest.fixture(scope="module")
def whole(tmp_path_factory):
    """Section 1's campaign with its pilot and its shift study, for the tests that only read it."""
    with pytest.MonkeyPatch.context() as patch:
        shop = S.Shop(tmp_path_factory.mktemp("whole"), patch)
        shop.play(study={"d_L": (2, 4), "f_S": (1.5, 2)}, pilot=True)
        yield shop


@pytest.fixture(scope="module")
def found(whole):
    return added(whole, ("H2", "H1", "H4"))


@pytest.fixture
def shop(tmp_path, monkeypatch):
    return S.Shop(tmp_path, monkeypatch)


# ------------------------------------------------------------------------------- 2. a profit by SKU, from the recorded days
def test_an_items_profit_from_its_recorded_days():
    w = S.world("w", "test", 1, holding_rate=0.365, order_fee=0.25, disposal_rate=0.10, lost_sale_penalty=0.5, terminal_value=0.5,
                shift={"factor": "s_c", "value": 0.25}, list_price=[2.0], unit_cost=[1.2])
    days = {"price_index": [5, 6, 3], "price": [2.0, 2.2, 1.6], "sales": [3, 2, 4], "spoiled": [0, 1, 2], "lost": [0, 1, 0], "on_hand_end": [10, 7, 4],
            "order_placed": [0, 2, 0]}
    of = P.rebuilt(w, {k: np.array(v, float)[:, None] for k, v in days.items()})
    assert [float(of[k][0]) for k in ("profit", "lost", "left", "moves", "above")] == about(-5.9315, 2, 6, 2, 1)


COSTS = {"holding_rate": 0.25, "order_fee": 0.25, "disposal_rate": 0.05, "lost_sale_penalty": 0.5, "terminal_value": 0.5}


MOVED = {"as it is": {}, "costs less": {"shift": {"factor": "s_c", "value": -0.3}}, "costs more": {"shift": {"factor": "s_c", "value": 3 / 7}},
         "spoils sooner": {"shift": {"factor": "f_S", "value": 2.0}}, "holding": {"variants": [{"param": "P31", "value": 0.4}]},
         "ordering": {"variants": [{"param": "P32", "value": 1.0}]}, "disposal": {"variants": [{"param": "P45", "value": 0.1}]},
         "cases": {"variants": [{"param": "P42", "value": 12}]},
         "a hair off whole cents": {"skus": (OWN := K.make_world(n=5, t=30, **COSTS)["skus"]) | {k: [x + 9e-9 for x in OWN[k]] for k in ("list_price", "unit_cost")}}}


@pytest.mark.parametrize("moved", MOVED)
@pytest.mark.parametrize("policy", [lambda: K.random_policy(3), lambda: K.const_policy(6, 1), lambda: K.naive_policy()])
def test_the_rebuilt_profit_is_the_simulators_own(moved, policy):
    """The simulator is the second implementation: its record has every money term by day and SKU."""
    w = K.make_world(n=5, t=30, **COSTS) | MOVED[moved]
    rec = K.rollout(K.env_for(w), policy(), 7, w["T"]).record
    theirs = (rec["revenue"] - rec["cogs"] - rec["spoilage_cost"] - rec["disposal_cost"] - rec["holding_cost"] - rec["order_cost"] - rec["lost_sales_penalty"]
              - rec["terminal_adjustment"]).sum(0)
    mine = P.rebuilt(w, {k: np.asarray(rec[k]) for k in P.DAYS})["profit"]
    assert mine == pytest.approx(theirs, abs=1e-8) and mine.sum() == pytest.approx(rec["reward"].sum(), abs=1e-8)
    assert len(set(np.round(mine, 6))) == 5, "the five items earn different profits, so the comparison can fail"


def test_the_rebuilt_episode_is_the_runners_own():
    """The runner is the second implementation of the profit by SKU, and over all items of the fields of its own record that 5.5's price label reads."""
    w = K.make_world(n=5, t=30, **COSTS)
    rec = K.rollout(K.env_for(w), K.random_policy(3), 7, w["T"]).record
    theirs, of = evaluate.summarize(rec, w, arm="heuristic", kind="dev", run_id="R", campaign=None), P.rebuilt(w, {k: np.asarray(rec[k]) for k in P.DAYS})
    assert of["profit"] == pytest.approx(evaluate.by_sku(rec, theirs, kind="dev")["profit_by_sku"], abs=1e-8)
    mine = P.fields(of, np.ones(5, bool))
    assert mine == pytest.approx({k: theirs[k] for k in mine}, abs=1e-8) and mine["price_change_sku_days"] > mine["above_list_sku_days"] > 0


def test_every_run_whose_days_are_read_is_one_that_the_result_names(whole):
    c, used = whole.checked(), set()
    P.by_item(c, used)
    assert used == {r["run_id"] for r in c.records.values()} and len(used) > 10


def changed(arm, change=None, **more):
    """A run of the first world in which one episode, of seed 2, is not as it should be."""
    return {(arm, W1): lambda lab: lab.run(arm, W1, change=change and (lambda records, skus: change(records[2], skus[2])), **more)}


def other_order(record, line):
    line["profit_by_sku"] = line["profit_by_sku"][::-1]


FAULTS = {"the sum": (changed("pto", lambda r, line: r.update(profit=r["profit"] + 1)), {}, f"pto/{W1}/2/-.*not the profit of its record"),
          "one item": (changed("heuristic", other_order), {}, f"heuristic/{W1}/2/-.*by_sku.jsonl"),
          "the bounds": (changed("hindsight", lambda r, line: line["reference_report"]["skus"][0].update(bound=1.0)), {}, f"hindsight/{W1}/2/-.*bounds"),
          "a source": ({}, {W1: {"source": [*S.SOURCES[:5], "guess"]}}, f"/{W1}/.*source"),
          "sources": ({}, {W2: {"source": [*S.SOURCES[:4], "data", "wrong_sign"]}}, f"/{W2}/.*source.*{W1}"),
          "lost_sale_penalty": ({}, {W1: {"lost_sale_penalty": 0.1}}, f"/{W1}/.*lost_sale_penalty"),
          "terminal_value": ({}, {W2: {"terminal_value": 0.9}}, f"/{W2}/.*terminal_value")}


@pytest.mark.parametrize("fault", FAULTS)
def test_what_a_rebuilt_profit_is_held_against(tmp_path, monkeypatch, fault):
    swap, worlds, says = FAULTS[fault]
    shop = S.Shop(tmp_path, monkeypatch, worlds)
    shop.play(swap=swap)
    with pytest.raises(R.Refused, match=says) as stop:
        added(shop)
    assert not re.search(r"\d\.\d", str(stop.value)), "the message names the episode and no amount"


def test_an_episode_without_its_line_by_sku_is_refused(shop):
    shop.play(swap={("heuristic", W1): lambda lab: lab.run("heuristic", W1, change=lambda records, skus: skus.pop(2))})
    with pytest.raises(R.Refused, match=f"heuristic/{W1}/2/-.*no line in by_sku.jsonl"):
        added(shop)


def test_an_episode_without_its_days_is_refused(shop):
    shop.play(swap={("pto", W1): lambda lab: lab.run("pto", W1, days=lambda r: {} if r["eval_seed"] == 2 else shop.days(r))})
    with pytest.raises(R.Refused, match=f"pto/{W1}/2/-.*recorded days"):
        added(shop)


def test_an_episode_without_its_world_file_is_refused(shop):
    shop.play()
    file = shop.root / C.path_of(W2)
    text = file.read_text()
    file.write_text(text + " ")
    with pytest.raises(R.Refused, match=f"/{W2}/.*sha256"):
        added(shop)
    file.unlink()
    with pytest.raises(R.Refused, match=f"/{W2}/.*no world file"):
        added(shop)


# ------------------------------------------------------------------------------------ 3. S10: comparisons by source
BY_SOURCE = {"C2.1": {"whole store": (0.106875, None), "data": (0.19, (0.146667, 0.233333)), "weak": (-0.09, (-0.133333, -0.046667)), "edge": (0, (-0.043333, 0.043333))},
             "C2.2": {"whole store": (0.151875, None), "data": (0.256667, (0.235556, 0.277778)), "weak": (-0.13, (-0.173333, -0.086667)),
                      "edge": (0.08, (0.036667, 0.123333))},
             "C1 llm-A": {"whole store": (0.294375, None), "data": (0.323333, (0.291111, 0.355556)), "weak": (0.21, (0.166667, 0.253333)),
                          "edge": (0.3, (0.256667, 0.343333))}}
OTHER = "does not hold: the interval lies on the other side of zero"
RESULTS = {"C2.1": ("holds", OTHER, "does not hold"), "C2.2": ("holds", OTHER, "holds"), "C1 llm-A": ("holds",) * 3}


@pytest.mark.parametrize("comparison", BY_SOURCE)
def test_every_comparison_by_source(found, comparison):
    for group, (estimate, interval) in BY_SOURCE[comparison].items():
        r = row(found.closed["by_source"], comparison=comparison, figure="difference", group=group)
        assert (r["estimate"], r["pairs"], r["pairs_left_out"], r["value_tested"]) == (about(estimate), 8, 0, 0)
        assert interval is None or r["interval_95"] == about(*interval)
        assert r["share_of_gap"] == about({"whole store": 1, "data": 2 / 3}.get(group, 1 / 6)) and r["items"] == (6 if group == "whole store" else 2)
    assert tuple(row(found.closed["by_source"], comparison=comparison, figure="difference", group=g)["result"] for g in SOURCES) == RESULTS[comparison]


def test_each_arm_by_source_stands_in_the_closed_file_alone(found):
    arms = {(r["arm"], r["group"]): (r["mean_J"], r["mean_NS"]) for r in found.closed["arms_by_source"] if r["comparison"] == "C2.1"}
    assert arms == {("ppo", "data"): about(102, 0.523333), ("ppo", "weak"): about(30.5, 0.41), ("ppo", "edge"): about(35, 0.5),
                    ("heuristic", "data"): about(60, 0.333333), ("heuristic", "weak"): about(35, 0.5), ("heuristic", "edge"): about(35, 0.5)}
    assert "arms_by_source" not in found.tables


def test_the_sentence_says_for_which_sources_a_result_holds(found):
    assert said(found, "S10 C2.1") == [f"{OPENING}{DATA} only, and not for {WEAK} and {EDGE}. For {WEAK} the interval lies on the other side of zero.{LAST}"]
    assert said(found, "S10 C2.2") == [f"{OPENING}{DATA} and {EDGE}, and not for {WEAK}. For {WEAK} the interval lies on the other side of zero.{LAST}"]
    assert said(found, "S10 C1 llm-A") == [f"{OPENING}each of the three groups: {DATA}, {WEAK} and {EDGE}.{LAST}"]


SLOPES = {"slope_own": {"whole store": -0.018553, "data": (-0.03, (-0.03, -0.03)), "weak": (0.01, (0.01, 0.01)), "edge": (0, (-0.006667, 0.006667))},
          "slope_nominal": {"whole store": -0.016875, "data": (-0.03, (-0.03, -0.03)), "weak": (0.01, (0.01, 0.01)), "edge": (0, (0, 0))},
          "outermost_own": {"whole store": 0.032664, "data": (0.07, (0.026667, 0.113333)), "weak": (-0.05, (-0.093333, -0.006667)), "edge": (0, (-0.016667, 0.016667))},
          "outermost_nominal": {"whole store": 0.039375, "data": (0.07, (0.026667, 0.113333)), "weak": (-0.05, (-0.093333, -0.006667)),
                                "edge": (0, (-0.043333, 0.043333))}}


OWN, FAR, FLAT = (0.588235, 0.147059, 0.264706), (0.526316, 0.131579, 0.342105), (2 / 3, 1 / 6, 1 / 6)
SHARES = {"slope_own": OWN, "slope_nominal": FLAT, "outermost_own": FAR, "H4b outermost_own": FAR, "H4b outermost_nominal": FLAT}  # E38


def test_a_curve_by_source(found):
    rows = [r for r in found.closed["by_source"] if r["comparison"] == "H4 heuristic d_L up"]
    for name, by in SLOPES.items():
        for figure in {"slope_own": ["slope_own"], "slope_nominal": ["slope_nominal"], "outermost_own": ["outermost_own", "H4b outermost_own"],
                       "outermost_nominal": ["H4b outermost_nominal"]}[name]:
            for group, want in by.items():
                r = row(rows, figure=figure, group=group)
                assert r["estimate"] == about(want if group == "whole store" else want[0]) and r["pairs"] == 8
                assert group == "whole store" or r["interval_95"] == about(*want[1])
                assert r["value_tested"] == (0.05 if figure.startswith("H4b") else 0)
                assert r["share_of_gap"] == about(dict(zip(("whole store", *SOURCES), (1, *SHARES[figure]), strict=True))[group])
    result, lies = ({f: [row(rows, figure=f, group=g)[column] for g in SOURCES] for f in {r["figure"] for r in rows}} for column in ("result", "interval_lies"))
    slope, none = ["holds", "does not hold: both intervals lie on the other side of zero", "does not hold"], ["", "", ""]
    assert result == {"slope_own": slope, "slope_nominal": slope, "outermost_own": ["holds", OTHER, "does not hold"], "H4b outermost_own": none, "H4b outermost_nominal": none}
    falls, h4b = ["below zero", "above zero", "zero lies inside"], ["0.05 lies inside", "below 0.05", "below 0.05"]
    assert lies == {"slope_own": falls, "slope_nominal": falls, "outermost_own": ["above zero", "below zero", "zero lies inside"], "H4b outermost_own": h4b,
                    "H4b outermost_nominal": h4b}
    assert {row(rows, figure=f"H4b outermost_{scale}", group="whole store")["interval_lies"] for scale in ("own", "nominal")} == {"0.05 lies inside"}
    assert said(found, "S10 H4 heuristic d_L up slope") == [
        f"{OPENING}{DATA} only, and not for {WEAK} and {EDGE}. For {WEAK} both intervals lie on the other side of zero.{BOTH}"]
    assert said(found, "S10 H4 heuristic d_L up outermost level") == said(found, "S10 C2.1")


@pytest.mark.parametrize("value, name", [(0, "zero"), (0.05, "0.05")])
def test_where_an_interval_lies(value, name):
    """Events 3644 and 4047: "0.050" or "0.000" alone does not show it. An end within 1e-12 of the value is at the value, and the value is inside then."""
    for low, high, says in ((-0.04, -1e-4, f"below {name}"), (1e-4, 0.15, f"above {name}"), (-0.04, 0.15, f"{name} lies inside"), (-0.04, 0, f"{name} lies inside"),
                            (0, 0.15, f"{name} lies inside"), (-0.04, 1e-13, f"{name} lies inside"), (-0.04, -1e-13, f"{name} lies inside"), (1e-13, 0.15, f"{name} lies inside"),
                            (-1e-13, 0.15, f"{name} lies inside"), (0, 0, f"{name} lies inside")):
        assert P.where((value + low, value + high), value) == says, (low, high)
    assert (P.where((None, None), value), P.where(None, value)) == (f"{name} lies inside", ""), "without bounds it holds every value, and without a pair there is none"


@pytest.mark.parametrize("more, estimate, ends, says", [(2.17, 0.0434, (0.000067, 0.086733), "above zero"), (2.16, 0.0432, (-0.000133, 0.086533), "zero lies inside")])
def test_a_comparison_without_a_side_says_where_each_sources_interval_lies(shop, more, estimate, ends, says):
    """Event 4047, finding 3. C2.1 is not distinguished, so no source has a verdict, and both of these print 0.043 with 0.000 to 0.087."""
    shop.add |= {("ppo", u, 0): -20 * (1 if u <= 4 else 2) for u in range(1, 9)} | {("ppo", u, 4): more for u in range(1, 9)}
    shop.play()
    res = added(shop)
    rows = {g: row(res.tables["by_source"], comparison="C2.1", figure="difference", group=g) for g in ("whole store", *SOURCES)}
    assert {g: r["interval_lies"] for g, r in rows.items()} == {"whole store": "zero lies inside", "data": "zero lies inside", "weak": "below zero", "edge": says}
    assert {r["result"] for r in rows.values()} == {""} and (rows["edge"]["estimate"], rows["edge"]["interval_95"]) == ("0.043", "0.000 to 0.087")
    assert split(res, "C2.1")["edge"] == (about(estimate), about(*ends)) and res.claims["by_source.C2.1.difference.edge.interval_lies"] == says


def test_a_curve_without_a_change_has_nothing_to_split(found):
    rows = [r for r in found.closed["by_source"] if r["comparison"] == "H4 heuristic f_S up" and r["figure"].startswith("slope")]
    assert len(rows) == 8 and {r["result"] for r in rows} == {""} and all(r["estimate"] == about(0) for r in rows)
    assert said(found, "S10 H4 heuristic f_S up slope") == [f"No change was established, {NOTHING}"]
    open_ = {(r["comparison"][13:16], r["group"]): r["estimate"] for r in found.tables["by_source"] if r["figure"] == "slope_own"}
    assert (open_["f_S", "data"], open_["f_S", "whole store"], open_["d_L", "weak"], open_["d_L", "whole store"]) == ("0.000", "0.0000", "0.0100", "-0.0186"), (
        "a small group's slope has the fourth digit for lead time alone (E44)")


def test_a_slope_that_changed_on_one_scale_only_has_nothing_to_split(whole):
    c = whole.checked(("H2", "H4"))
    res = A.results(c, ("H2", "H4"))
    main = res.curves["heuristic"]["d_L up"].main
    main.falls = (main.falls[0], replace(main.falls[1], p=1.0))
    assert main.joint == "one"
    P.add(res, c)
    assert said(res, "S10 H4 heuristic d_L up slope") == [f"No change in the same direction was established on both scales, {NOTHING}"]


def test_a_slope_with_one_interval_on_the_other_side_says_which():
    """E37, for a rise."""
    down, open_ = P.Figure(-0.015, (-0.02, -0.01), {}), P.Figure(0.005, (-0.01, 0.02), {})
    says = "the interval measured {} lies on the other side of zero"
    assert P.holds(1, [open_, down], {}) == (False, says.format("against the same pairs' gap without shift"))
    assert P.holds(1, [down, open_], {}) == (False, says.format("against each level's own reference gap"))
    assert P.holds(1, [down, down], {}) == (False, "both intervals lie on the other side of zero") and P.holds(-1, [down, down], {}) == (True, "")
    assert P.holds(1, [open_, open_], {}) == (False, "") and P.holds(-1, [down, open_], {}) == (False, "")


def test_only_the_elasticity_family_is_split_against_the_planner(shop):
    """7.5 asks for the split beside every confirmatory comparison and every result of the elasticity family. S4's curves against pto are neither confirmatory
    nor, but for s_b, of that family (E10). They open with ten items alone (E34)."""
    shop.play(study={"s_b": (3 ** (1 / 3), 3.0), "s_D": (0.5, 1.0)})
    res = added(shop, ("H2", "H4"))
    assert {r["comparison"] for r in res.closed["by_source"]} == {"C2.1", "C2.2", "H4 heuristic s_b up", "H4 heuristic s_D up", "H4 pto s_b up"}
    rows = [r for r in res.tables["by_source"] if r["comparison"] == "H4 pto s_b up" and r["group"] in SOURCES]
    assert len(rows) == 15 and all(r["note"].startswith("held back") for r in rows) and not any("result" in r for r in rows)
    rows = [r for r in res.closed["by_source"] if r["comparison"] == "H4 pto s_b up" and r["group"] in SOURCES]
    assert {r["result"] for r in rows} == {""}, "no verdict"
    assert [{r["interval_lies"] for r in rows if r["group"] == g and r["figure"].startswith("H4b")} for g in SOURCES] == [
        {"above 0.05"}, {"below 0.05"}, {"0.05 lies inside"}], "nothing moves here, so these are C2.2's three intervals"
    assert said(res, "S10 H4 pto s_b up") == [NOT_PUBLIC]
    assert {name: {x["open"] for x in groups.values()} for name, groups in res.groups.items() if name.startswith("by_source")} == {"by_source": {True}, "by_source, H4 pto s_b up": {False}}


def test_a_record_of_a_group_has_no_bound_but_hindsights_own(whole):
    """The bound in a record is the store's, and a figure of a group that read it would be wrong without a word. hindsight has the sum of the group's own bounds,
    for S8's table: 230 on SKUs 1 to 5 in W1, and 60 more is the store's."""
    c = whole.checked()
    records = P.part(c, P.by_item(c, set()), lambda of: ~P.in_class(of["world"])).records
    assert records.keys() == c.records.keys() and {k[0] for k, r in records.items() if not np.isnan(r["hindsight_bound"])} == {"hindsight"}
    assert (records["hindsight", W1, 0, None]["hindsight_bound"], c.records["hindsight", W1, 0, None]["hindsight_bound"]) == (230, 290)


@pytest.mark.parametrize("less", [250, 200])
def test_a_pair_that_the_main_comparison_does_not_have_is_in_no_split(shop, less):
    shop.add["oracle", 2, 5] = -less  # D is -50 or exactly 0 there
    shop.play()
    res = added(shop)
    assert res.tables["pairs_left_out_by_source"] == [
        {"comparison": name, "group": "whole store", "pair": f"{W1}/1", "level": 0, "reason": "D is 0 or less", "note": ""} for name in ("S11, test pairs", "S13")]
    want = {"whole store": (0.115357, (0.0525, 0.16875)), "data": (0.197143, (0.15, 0.24)), "weak": (-0.097143, (-0.14, -0.05)), "edge": (0.007143, (-0.04, 0.05))}
    for group, (estimate, interval) in split(res, "C2.1").items():
        assert (estimate, interval) == (about(want[group][0]), about(*want[group][1]))
        r = row(res.closed["by_source"], comparison="C2.1", figure="difference", group=group)
        assert (r["pairs"], r["pairs_left_out"], r["share_of_gap"]) == (7, 1 if group == "whole store" else 0, about({"whole store": 1, "data": 1500 / 2200}.get(group, 350 / 2200)))
    assert {r["group"] for r in res.closed["pairs_left_out_by_source"]} == {"whole store"}, "a source's own list has the pairs that the store has and the source has not"
    for table, by in (("pricing_share", (0.171429, 0.185714, 0.214286, 0.1)), ("static_gain", (0.071429, 0.061905, 0.04, 0.16))):
        for group, mean in zip(("whole store", *SOURCES), by, strict=True):
            r = row(res.closed[table], group=group, on="test pairs")
            assert (r["mean"], r["pairs"]) == (about(mean), 7)
    assert [row(res.closed["static_gain"], group="whole store")[k] for k in ("lowest", "highest")] == about(0.05, 0.1)
    assert len(res.closed["gap_over_profit"]) == 7 and f"{W1}/1" not in {r["pair"] for r in res.closed["gap_over_profit"]}


def test_a_pair_on_which_only_the_source_has_no_gap(shop, monkeypatch):
    shop.add["oracle", 3, 5] = -60
    shop.play()
    res = added(shop)
    rows = {g: row(res.closed["by_source"], comparison="C2.1", figure="difference", group=g) for g in ("whole store", *SOURCES)}
    assert {g: (r["pairs"], r["pairs_left_out"]) for g, r in rows.items()} == {"whole store": (8, 0), "data": (8, 0), "weak": (8, 0), "edge": (7, 1)}
    assert rows["edge"]["estimate"] == about(0.004286)
    assert [rows[g]["share_of_gap"] for g in SOURCES] == about(0.683761, 0.17094, 0.145299)
    for name in "C2.1", "S11, test pairs", "S13":
        assert [r for r in res.closed["pairs_left_out_by_source"] if r["comparison"] == name] == [
            {"comparison": name, "group": "edge", "pair": f"{W1}/2", "level": 0, "reason": "D is 0 or less"}]
    assert "pairs_left_out_by_source" not in res.tables and W1 not in json.dumps(res.tables["by_source"]), "their number is open, their names are not (E36)"
    shown = row(res.tables["by_source"], comparison="C2.1", figure="difference", group="edge")
    assert shown["pairs_left_out"] == 1 and "The list by pair is held back, because the group has fewer than ten items" in shown["note"]
    monkeypatch.setattr(P, "TEN", 2)
    listed = added(shop).tables["pairs_left_out_by_source"]
    assert [(r["comparison"], r["group"], r["pair"]) for r in listed if r["comparison"][:3] in ("S11", "S13")] == [(name, "edge", f"{W1}/2") for name in ("S11, test pairs", "S13")]


@pytest.mark.parametrize("levels", [[1], [1, 2]])
def test_a_source_without_a_gap_at_one_level_loses_the_pair_at_every_level(shop, levels):
    """At two levels it is one pair on two rows."""
    shop.add |= {("oracle", 3, 2, j): -60 for j in levels}
    shop.play(study={"d_L": (2, 4)})
    res = added(shop, ("H2", "H4"))
    for figure, estimate, interval in (("slope_own", 0.01, None), ("slope_nominal", 0.01, None), ("outermost_own", -0.054286, (-0.1, 0.0))):
        r = row(res.closed["by_source"], comparison="H4 heuristic d_L up", figure=figure, group="weak")
        assert (r["estimate"], r["pairs"]) == (about(estimate), 7) and (interval is None or r["interval_95"] == about(*interval))
        assert r["pairs_left_out"] == 1 and {row(res.closed["by_source"], comparison="H4 heuristic d_L up", figure=figure, group=g)["pairs"] for g in ("data", "edge")} == {8}
    assert [(r["pair"], r["level"]) for r in res.closed["pairs_left_out_by_source"] if r["comparison"] == "H4 heuristic d_L up"] == [(f"{W1}/2", j) for j in levels]
    open_ = {r["figure"]: r for r in res.tables["by_source"] if (r["comparison"], r["group"]) == ("H4 heuristic d_L up", "weak")}
    assert {f: (r["items"], r["pairs"]) for f, r in open_.items() if r["note"] == ONE_STORE} == dict.fromkeys(("outermost_own", "H4b outermost_own", "H4b outermost_nominal"), (2, 7)), (
        "D-0437: with levels at 0, 2 and 4 days level 0 would follow from the slope and the outermost level, and with C2.1 the one pair that the curve lost")
    assert (open_["slope_own"]["estimate"], open_["slope_nominal"]["estimate"]) == ("0.0100", "0.0100")
    assert said(res, "S10 H4 heuristic d_L up outermost level") == [NOT_PUBLIC] != said(res, "S10 H4 heuristic d_L up slope")


def test_a_share_of_the_gap_can_give_a_pair_away_too(shop):
    """D-0437: a curve with one shift level. On pair u = 3 `weak` has no gap without shift, and the store none at +4 days. So C2.1 and the curve have the same seven
    pairs on `weak`, and only the shares tell: 700 - 350 - 340 is less its gap on that pair. From round 3 on the share alone is held back then, and the row stands."""
    shop.add |= {("oracle", 3, 2, 0): -60, ("oracle", 3, 2, 1): -300}
    shop.play(study={"d_L": (4,)})
    res = added(shop, ("H2", "H4"))
    for name, figure, share in ("H4 heuristic d_L up", "slope_own", 700 / 4680), ("H4 heuristic d_L up", "outermost_own", 350 / 2480), ("C2.1", "difference", 340 / 2340):
        r = row(res.closed["by_source"], comparison=name, figure=figure, group="weak")
        assert (r["share_of_gap"], r["pairs"]) == (about(share), 7)
    held = {(r["group"], r["figure"]) for r in res.tables["by_source"] if r["note"] == ONE_STORE}
    assert held == {(g, f) for g in ("data", "edge") for f in ("outermost_own", "H4b outermost_own", "H4b outermost_nominal")}, "these two also lost a pair that C2.1 has"
    without = {(r["group"], r["figure"]) for r in res.tables["by_source"] if r["group"] != "whole store" and "share_of_gap" not in r}
    assert without - held == {*((g, "slope_own") for g in SOURCES), ("weak", "outermost_own"), ("weak", "H4b outermost_own")}
    assert all(NO_SHARE in row(res.tables["by_source"], comparison="H4 heuristic d_L up", figure=f, group=g)["note"] for g, f in without - held)


@pytest.mark.parametrize("level", [1, 2])
def test_level_0s_shares_rest_on_every_pair_with_a_gap_there(shop, level):
    """E38. On pair u = 3 the store has no gap at +2 or at +4 days, 240 or 280 less 300, so the curve loses the pair. The shares at level 0 need level 0 alone."""
    shop.add["oracle", 3, 2, level] = -300
    shop.play(study={"d_L": (2, 4)})
    res = added(shop, ("H2", "H4"))
    for figure, shares in ("slope_nominal", (0.666667, 0.166667, 0.166667)), ("slope_own", (0.604839, 0.141129, 0.254032)):
        rows = [row(res.closed["by_source"], comparison="H4 heuristic d_L up", figure=figure, group=g) for g in SOURCES]
        assert {r["pairs"] for r in rows} == {7} and [r["share_of_gap"] for r in rows] == about(*shares)


ALL = [(w, s) for w in (W1, W2) for s in range(4)]
SEVEN = [p for p in ALL if p != (W1, 2)]


def mean_of(a, b, pairs, by_level=(1,)):
    """The weights of a figure: the mean over these pairs of a's score less b's, with one weight for each level."""
    return {((arm, level), pair): sign * w for arm, sign in ((a, 1), (b, -1)) for level, w in enumerate(by_level) if w for pair in pairs}


def test_a_figure_on_the_pairs_of_one_store():
    """D-0419 (2). A store is its worlds together, whatever their windows and draws."""
    assert P.one_store_alone([mean_of("ppo", "pto", ALL[:4])]) and P.one_store_alone([mean_of("ppo", "pto", [("S1-100-1", 0), ("S1-128-2", 3)])])
    assert not any(P.one_store_alone(rows) for rows in ([], [{}], [mean_of("ppo", "pto", ALL)], [mean_of("ppo", "pto", [ALL[0], ALL[4]])]))
    assert not P.one_store_alone([mean_of("ppo", "heuristic", SEVEN), mean_of("ppo", "pto", ALL)]), "another arm stands in each"
    assert P.one_store_alone([mean_of("ppo", "pto", SEVEN), mean_of("ppo", "pto", ALL)]), "8 times the one less 7 times the other"
    assert P.stores_of([("S1-100-1", 0), ("S1-128-2", 3), ("S2-100-1", 0)], [True, True, False]) == {"S1"}, "in 5.4's lists and S14 too"


@pytest.mark.parametrize("levels, pairs, alone", [((0, 2, 4), SEVEN, True), ((0, 3), SEVEN, True), ((0, 2, 4), ALL, False), ((0, 1, 3), SEVEN, False), ((0, 1, 2, 3), SEVEN, False)])
def test_a_short_curve_that_lost_a_pair_and_the_comparison_without_a_shift(levels, pairs, alone):
    """D-0437: the slope has no weight on the middle one of three levels in equal steps. No curve of the study is that short."""
    slope = [round(w, 12) for w in A.slopes(np.eye(len(levels)), np.array(levels, float))]
    rows = [mean_of("ppo", "heuristic", ALL), mean_of("ppo", "heuristic", pairs, slope), mean_of("ppo", "heuristic", pairs, [0] * (len(levels) - 1) + [1])]
    assert P.one_store_alone(rows) == alone and not P.one_store_alone(rows[:2]) and not P.one_store_alone(rows[1:])


RING = {"C1 llm-A": ("ppo", "llm-A", ALL), "C1 llm-B": ("ppo", "llm-B", ALL), "C5.2 llm-A": ("sft-small", "llm-A", SEVEN), "C5.2 llm-B": ("sft-small", "llm-B", SEVEN)}


@pytest.mark.parametrize("order, pairs, held", [(("C1 llm-A", "C1 llm-B", "C5.2 llm-A", "C5.2 llm-B"), SEVEN, ["C5.2 llm-B"]),
                                                (("C5.2 llm-A", "C5.2 llm-B", "C1 llm-A", "C1 llm-B"), SEVEN, ["C1 llm-B"]), (tuple(RING), ALL, [])])
def test_of_a_ring_of_comparisons_the_last_to_be_opened_is_held_back(order, pairs, held):
    """D-0437. The order is fixed on the page beforehand, that of 7.5's table; in another order another row would be held back. With no episode lost all four stand."""
    page = P.Page(A.Results())
    assert [name for name in order if page.beside({"weak": [mean_of(*RING[name][:2], ALL if name[:2] == "C1" else pairs)]}) == P.ALONE] == held
    assert page.beside({"data": [mean_of(*RING[held[0] if held else order[-1]])]}) == P.LET_OUT, "each source has its own rows"


def test_rows_that_are_asked_for_together_are_opened_together_or_not_at_all():
    page = P.Page(A.Results())
    assert page.beside({"a": [mean_of("ppo", "pto", ALL)]}) == P.LET_OUT and page.beside({"b": [mean_of("ppo", "pto", ALL)], "a": [mean_of("ppo", "pto", SEVEN)]}) == P.ALONE
    assert page.beside({"b": [mean_of("ppo", "pto", SEVEN)]}) == P.LET_OUT, "of the two that were held back none is among the open ones"


def test_the_check_holds_at_the_size_of_the_study():
    """Twelve worlds of three stores, ten seeds, the test pairs and 30 shift levels, for a group of four items that moves at every level. Nothing follows, and with one pair less at
    the last level its value there does. numpy's singular values of rows as alike as these were no numbers at all from the 24th list on, and the rank then 0."""
    pairs = [(f"S{1 + w % 3}-100-{w}", s) for w in range(12) for s in range(10)]
    page = P.Page(A.Results())

    def rows(level, there):
        return {"four": P.gaps_of([[(i, level + p / 1000) for i in range(4)] for p in range(len(there))], there)}
    assert {page.beside(rows(level, pairs)) for level in range(31)} == {P.LET_OUT}
    assert page.beside(rows(31, pairs[1:])) == P.ALONE


@pytest.mark.parametrize("lost", [None, 2])
def test_what_a_row_is_a_sum_of(lost):
    """weights() on its own, all eight pairs or without pair u = 3. A - B, B - C and C - A add up to nothing, so if the last one alone lost a pair, its value there
    follows. And a curve's level 0 is the comparison without shift: the outermost level less 4 times the slope is C2.1 on the pairs of the curve."""
    def rows(a, b, of, without=lost, days=(0, 4), moved=("naive", "oracle", "a", "b"), on=range(8)):
        own = {x: np.isin(np.arange(8), on)[:, None] * np.arange(len(days)) * by * (x in moved) for x, by in (("naive", 1), ("oracle", 2), ("a", 4), ("b", 7))}  # no two alike
        data = SimpleNamespace(a=a, b=b, x=np.array(days, float), pairs=ALL, naive=own["naive"], oracle=own["oracle"], profit={a: own["a"][..., None], b: own["b"][..., None]})
        worlds = {d: {w: f"{w}.{d}" if d else w for w in (W1, W2)} for d in days}
        levels = [*range(len(days))] if of == "slope_own" else [len(days) - 1] if of == "outermost_own" else [0]
        return P.weights(data, own["oracle"] - own["naive"], worlds, of, [i != without for i in range(8)], levels, [True] * 8)
    ring = rows("A", "B", "difference", None, (0,)), rows("B", "C", "difference", None, (0,)), rows("C", "A", "difference", days=(0,))
    c21 = rows("ppo", "heuristic", "difference", None, (0,))
    for some in ring, (c21, rows("ppo", "heuristic", "slope_own"), rows("ppo", "heuristic", "outermost_own")):
        assert not P.one_store_alone([*some[0], *some[1]]) and P.one_store_alone([*some[0], *some[1], *some[2]]) == (lost is not None)
    # event 5073, finding 1: a level at which nothing moved for the source has the scores of the test pairs, and its slope is a sum of nothing
    for scale, still in ("own", ()), ("nominal", ("oracle",)):
        assert P.one_store_alone([*c21, *rows("ppo", "heuristic", f"outermost_{scale}", moved=still)]) == (lost is not None) and rows("ppo", "heuristic", f"slope_{scale}", moved=still)[0] == {}
        assert not any(P.one_store_alone([*c21, *rows("ppo", "heuristic", f"outermost_{scale}", moved=(who,))]) for who in ("naive", "a", "b"))
    assert not P.one_store_alone([*c21, *rows("ppo", "heuristic", "outermost_own", moved=("oracle",))]), "on its own scale the score moves with the gap"
    assert P.one_store_alone(rows("ppo", "heuristic", "slope_own", None, on=range(4, 8))), "and where only the other store moved, the slope is that store's"


def test_the_split_holds_back_the_last_comparison_of_a_ring(shop):
    """The same in a campaign: H1 on two models, H5 on the same two, and sft-small lost its episode of pair u = 3."""
    at = f"{W1}/2/-"

    def listed(lab):
        lab.config["h1"] = ["llm-A", "llm-B"]
        for arm in ("llm-B", "sft-small", "sft-base"):
            lab.config["models"][arm] = lab.config["models"]["llm-A"] | {"name": arm}
        for w, s in ALL:
            lab.line(3, "llm-B", w, (s,), campaign="llm-v1", cap=5.0)
            for arm in ("sft-small", "sft-base"):
                lab.line(6, arm, w, (s,), campaign="sft-v1", cap=5.0)
        the_list(lab, "with_b.jsonl", 3)
        lab.write_list(6)

    def later(lab):
        for w, s in ALL:
            lab.run("llm-B", w, (s,), campaign="llm-v1")
            lab.run("sft-base", w, (s,), campaign="sft-v1")
            if (w, s) != (W1, 2):
                lab.run("sft-small", w, (s,), campaign="sft-v1")
        lab.retry(lab.run("sft-small", W1, (2,), campaign="sft-v1", fails_in=0, how="crash"), "REPLAY 9.4", f"all-but:{at}", "programming-error", broke=at)
    shop.play(listed=listed, later=later, close=(1, 3, 6), excused={6: f"sft-small/{at}:programming-error"}, profit=lambda *of: 0.0)  # the shop's own replace these
    res = added(shop, ("H2", "H1", "H5"))
    assert list(dict.fromkeys(r["comparison"] for r in res.tables["by_source"])) == ["C2.1", "C2.2", "C1 llm-A", "C1 llm-B", "C5.1", "C5.2 llm-A", "C5.2 llm-B"], "the order of 7.5's table"
    assert P.ORDER == "21345", "H3 and the curves have no arm in common, so only the order of the rows would show these two exchanged"
    c = A.fallback(A.of_closed_blocks(shop.checked(("H2", "H1", "H5"))))
    again = A.results(c, ("H2", "H1", "H5"))
    again.studies = dict(reversed(again.studies.items()))
    P.add(again, c)
    assert [name[1] for name in dict.fromkeys(r["comparison"] for r in again.tables["by_source"])] == [*"2211555"], "in whatever order confirm.py has them"
    for name, estimate, ends, pairs in (("C1 llm-A", 0.21, (0.166667, 0.253333), 8), ("C1 llm-B", -0.04, (-0.126667, 0.046667), 8), ("C5.2 llm-A", 0.3, (0.3, 0.3), 7),
                                        ("C5.2 llm-B", 0.045714, (0, 0.1), 7)):
        full, shown = (row(x["by_source"], comparison=name, figure="difference", group="weak") for x in (res.closed, res.tables))
        assert (full["estimate"], full["interval_95"], full["pairs"]) == (about(estimate), about(*ends), pairs)
        assert (shown["note"] == ONE_STORE, shown["pairs"], said(res, f"S10 {name}") == [NOT_PUBLIC]) == (name == "C5.2 llm-B", pairs, name == "C5.2 llm-B")
    assert {(r["comparison"], r["group"]) for r in res.tables["by_source"] if r["note"] == ONE_STORE} == {("C5.2 llm-B", g) for g in SOURCES}
    assert res.groups["by_source"]["weak"] == {"items": 2, "open": True}


def a_curve_that_lost(name):
    """The heuristic has no episode of seed 2 in this shifted world. Of W1 that is pair u = 3."""
    more = {"campaign": "shift-v1", "declared": "shift", "family": "shift"}

    def later(lab, arm, world, k):
        if (arm, world) != ("heuristic", name):
            return False
        lab.retry(lab.run(arm, name, fails_in=2, **more))
        lab.retry(lab.run(arm, name, fails_in=2, **more), plays=f"all-but:{name}/2/-", decision=lab.leave_out(f"heuristic/{name}/2/-"))
        lab.run(arm, name, seeds=(0, 1, 3), **more)
        return True
    return {"later": later, "excused": {4: f"heuristic/{name}/2/-:machine-lost"}}


UNMOVED = {"data": ("0.190", 0.194286, "0.667"), "weak": ("-0.090", -0.094286, "0.167"), "edge": ("0.000", 0.004286, "0.167")}


def test_a_curve_on_which_nothing_moves_for_a_source_is_held_against_the_comparison_without_a_shift(shop):
    """Event 5073, finding 1, for S10. f_S moves nothing here, and the curve lost pair u = 3. So 8 x (-0.090) - 7 x (-0.094) = -0.062 would be `ppo` less `heuristic` on
    `weak` on that pair, in truth -0.060. The outermost level is held back. The slope is zero and stands, and so does each share, which is over all eight pairs (E38)."""
    shop.play(study={"f_S": (1.5, 2)}, **a_curve_that_lost(f"{W1}.f_S.up2"))
    res = added(shop, ("H2", "H4"))
    for g, (without_shift, outermost, share) in UNMOVED.items():
        rows, full = ({r["figure"]: r for r in x["by_source"] if (r["comparison"], r["group"]) == ("H4 heuristic f_S up", g)} for x in (res.tables, res.closed))
        assert row(res.tables["by_source"], comparison="C2.1", group=g)["estimate"] == without_shift and full["outermost_own"]["estimate"] == about(outermost)
        assert {f for f, r in rows.items() if r["note"] == ONE_STORE} == {"outermost_own", "H4b outermost_own", "H4b outermost_nominal"} and {r["pairs"] for r in rows.values()} == {7}
        assert [rows[f]["estimate"] for f in ("slope_own", "slope_nominal")] == ["0.000"] * 2
        assert {rows[f]["share_of_gap"] for f in ("slope_own", "slope_nominal")} == {share}
    assert said(res, "S10 H4 heuristic f_S up outermost level") == [NOT_PUBLIC]


OF_WEAK = {"C2.1": (-0.02, -0.05), "C2.2": (-0.06, -0.09), "C1 llm-A": (0.28, 0.25)}


@pytest.mark.parametrize("gone, shares, store", [(range(2, 9), ("0.780", "0.195"), (0.12558, (0.063611, 0.187143))), (range(5, 9), ("0.727", "0.182"), (0.118393, (0.050833, 0.187143)))],
                         ids=["one pair", "one store"])
def test_a_source_with_a_gap_in_one_store_alone_is_held_back(shop, gone, shares, store):
    """Event 4054, finding 1 (b). `oracle` earns 20 less on SKU 2 and 30 less on SKU 3 of the pairs in `gone`, so `weak` has no gap there."""
    shop.add |= {("oracle", u, sku): -less for u in gone for sku, less in ((2, 20), (3, 30))}
    shop.play()
    res = added(shop)
    for name, values in OF_WEAK.items():
        rows = {g: row(res.tables["by_source"], comparison=name, figure="difference", group=g) for g in SOURCES}
        assert rows["weak"] == {"comparison": name, "figure": "difference", "group": "weak", "items": 2, "pairs": 8 - len(gone), "note": ONE_STORE}
        assert row(res.closed["by_source"], comparison=name, figure="difference", group="weak")["estimate"] == about(values[len(gone) == 4])
        assert (rows["data"]["share_of_gap"], rows["edge"]["share_of_gap"]) == shares and {rows[g]["note"][:7] for g in ("data", "edge")} == {"rounded"}
        assert said(res, f"S10 {name}") == [NOT_PUBLIC] and row(res.closed["sentences"], place=f"S10 {name}")["text"].startswith(OPENING)
    assert split(res, "C2.1")["whole store"] == (about(store[0]), about(*store[1])) and res.groups["by_source"]["weak"] == {"items": 2, "open": False}
    assert not any("weak" in k.split(".") for k in res.claims)


def test_on_six_pairs_the_interval_of_a_small_source_is_in_words(shop, monkeypatch):
    """D-0437: its ends are two pairs' own values. `oracle` earns 50 less on SKU 5 of pairs u = 1 and 2, so the edge items have no gap there."""
    shop.add |= {("oracle", u, 5): -50 for u in (1, 2)}
    shop.play()
    res = added(shop)
    for name, estimate, ends, says in ("C2.1", 0.02, (-0.03, 0.07), "zero lies inside"), ("C2.2", 0.1, (0.05, 0.15), "above zero"), ("C1 llm-A", 0.32, (0.27, 0.37), "above zero"):
        full, shown = (row(x["by_source"], comparison=name, figure="difference", group="edge") for x in (res.closed, res.tables))
        assert (full["pairs"], full["estimate"], full["interval_95"]) == (6, about(estimate), about(*ends))
        assert (shown["pairs"], shown["estimate"], shown["interval_lies"]) == (6, f"{estimate:.3f}", says) and "interval_95" not in shown and SIX_IN_WORDS in shown["note"]
        assert not [k for k in res.claims if k.startswith(f"by_source.{name.replace(' ', '.')}.difference.edge.interval_95")]
    assert SIX_IN_WORDS not in row(res.tables["by_source"], comparison="C2.1", figure="difference", group="data")["note"]
    counted = row(res.tables["intervals_of_products"], null_value="0")
    assert (counted["in_the_open_file"], counted["in_the_closed_file_alone"]) == (9 - 3 + 2 + 8 + 1, 3 + 6), "S10, S11 on the test pairs alone, S12 and S14"
    monkeypatch.setattr(P, "TEN", 2)
    assert row(added(shop).tables["by_source"], comparison="C2.1", figure="difference", group="edge")["interval_95"] == "-0.030 to 0.070"


def test_a_small_sources_second_estimate_is_in_words(shop, monkeypatch):
    """Event 4054, finding 1 (a). `pto` lost its one episode of pair u = 4, so 8 x 0.290 - 7 x 0.253 = 0.549 would be that pair's value on `data`, in truth 0.546667."""
    shop.play(**broken("pto"))
    res = added(shop)
    for g, first, ends, second, again, says in (("data", 0.253333, (0.23, 0.276667), 0.29, (0.235556, 0.393333), "above zero"), ("weak", -0.131429, (-0.18, -0.08), -0.13,
                                                (-0.173333, -0.086667), "below zero"), ("edge", 0.081429, (0.03, 0.13), 0.08, (0.036667, 0.123333), "above zero")):
        full, shown = (row(x["by_source"], comparison="C2.2", figure="difference", group=g) for x in (res.closed, res.tables))
        assert (full["pairs"], full["estimate"], full["interval_95"]) == (7, about(first), about(*ends))
        assert (full["estimate_own_errors"], full["interval_95_own_errors"]) == ({"pto": about(second)}, {"pto": about(*again)})
        assert (shown["estimate"], shown["interval_lies"], shown["interval_lies_own_errors"]) == (f"{first:.3f}", says, f"pto: {says}")
        assert not {"estimate_own_errors", "interval_95_own_errors"} & shown.keys() and ERRORS_IN_WORDS in shown["note"]
        assert res.claims[f"by_source.C2.2.difference.{g}.interval_lies_own_errors.pto"] == says
        assert ERRORS_IN_WORDS not in row(res.tables["by_source"], comparison="C2.1", figure="difference", group=g)["note"]
    store = split(res, "C2.2")["whole store"], row(res.tables["by_source"], comparison="C2.2", figure="difference", group="whole store")
    assert store[0] == (about(0.155357), about(0.1075, 0.19875)) and store[1]["estimate_own_errors"] == "pto: 0.179" and store[1]["interval_lies_own_errors"] == "pto: above zero"
    monkeypatch.setattr(P, "TEN", 2)
    r = row(added(shop).tables["by_source"], comparison="C2.2", figure="difference", group="data")
    assert (r["estimate_own_errors"], r["interval_95_own_errors"], r["note"]) == ("pto: 0.290", "pto: 0.236 to 0.393", "")


def test_small_gaps_on_a_source_are_listed_and_stay(shop):
    shop.add |= {("oracle", 1, 5): -46, ("oracle-list", 1, 5): -46}
    shop.play(pilot=True)
    res = added(shop)
    for name, pair, ns in (("C2.1", f"{W1}/0", {"ppo": 5.375, "heuristic": 6.25}), ("C1 llm-A", f"{W1}/0", {"ppo": 5.375, "llm-A": 2.5}),
                           ("S11, test pairs", f"{W1}/0", {"oracle": 1, "oracle-list": -0.25}), ("S11, development worlds", f"{S.D1}/1000", {"oracle": 1, "oracle-list": -0.25})):
        small = {(r["group"], r["pair"], r["arm"]): r["NS"] for r in res.closed["small_gaps_by_source"] if r["comparison"] == name}
        assert small == {("edge", pair, arm): about(v) for arm, v in ns.items()}, "and over the store none is small"
    r = row(res.tables["by_source"], comparison="C2.1", figure="difference", group="edge")
    assert (r["small_gaps"], r["pairs"]) == (1, 8) and "small_gaps_by_source" not in res.tables
    assert {r["arm"] for r in res.closed["small_gaps_by_source"] if r["not_yet"] == WAITS} == {"llm-A"} == {r["arm"] for r in res.closed["small_gaps_by_source"] if r["not_yet"]}


@pytest.mark.parametrize("group, sku, less", [("edge", 5, 46), ("whole store", 1, 198)])
def test_a_pair_that_a_comparison_lost_is_not_among_its_small_gaps(shop, group, sku, less):
    shop.add["oracle", 1, sku] = -less
    shop.play(swap={("pto", W1): twice("pto", 0)}, excused={1: f"pto/{W1}/0/-:machine-lost"})
    res = added(shop)
    counted = {name: row(res.tables["by_source"], comparison=name, figure="difference", group=group) for name in ("C2.1", "C2.2")}
    assert {name: (r["pairs"], r["small_gaps"]) for name, r in counted.items()} == {"C2.1": (8, 1), "C2.2": (7, 0)}
    assert not [r for r in res.closed.get("small_gaps_by_source", []) if r["comparison"] == "C2.2"]


def not_distinguished(shop):
    """ppo is level with the heuristic over the store: its lead on SKU 1 goes, and 5% of the gap comes and goes from pair to pair."""
    for u in range(1, 9):
        shop.add["ppo", u, 1] = -((10 + 2 * u) * S.size(u) - 4.5) + (-1) ** u * 10 * (1 if u <= 4 else 2)


def test_a_comparison_that_was_not_distinguished_has_no_side_to_hold(shop):
    not_distinguished(shop)
    shop.play()
    res = added(shop)
    rows = [r for r in res.closed["by_source"] if r["comparison"] == "C2.1"]
    assert res.studies["C2.1"].main.lead == "neither" and {r["result"] for r in rows} == {""} and all(r["interval_95"] for r in rows)
    assert said(res, "S10 C2.1") == [f"This comparison was not distinguished, {NOTHING}"]


def test_beside_a_model_the_split_says_what_is_not_counted_again_yet(whole):
    """E41: the words are confirm.py's (D32). They stand beside each of a model's own figures and beside the sentence on H1's result too."""
    counted = whole.lab.decision("The fallback days of llm-v1 are taken as they are, and not counted again.")
    for config, words in ({}, WAITS), ({"recount_models": {"llm-v1": counted}}, ""):
        res = added(whole, **config)
        rows = [*res.tables["by_source"], *(r for r in res.closed["seed_values"] if r["analysis"] == "S10")]
        assert {(r["comparison"], r["not_yet"]) for r in rows} == {("C2.1", ""), ("C2.2", ""), ("C1 llm-A", words)}
        assert {(r["arm"], r["not_yet"]) for r in res.closed["arms_by_source"]} == {("ppo", ""), ("heuristic", ""), ("pto", ""), ("llm-A", words)}
        assert {s["place"]: s["not_yet"] for s in res.sentences if "not_yet" in s} == ({"S10 C1 llm-A": words} if words else {})
        assert ("S10.C1.llm-A.results.1.of.1" in of_sentences(res)) == (not words)
        assert ("by_source.C1.llm-A.difference.data.estimate" in res.claims) == (not words) and "by_source.C2.1.difference.data.estimate" in res.claims, "D43"


def test_no_open_table_has_a_models_figure_without_the_words(whole, monkeypatch):
    """T3.7d's check on this part's tables, with two in the place of ten, so that the price label by source is open too."""
    monkeypatch.setattr(P, "TEN", 2)
    counted = whole.lab.decision("The fallback days of llm-v1 are taken as they are, and not counted again.")
    assert without_the_words(added(whole).tables) == []
    assert {name for name, _ in without_the_words(added(whole, recount_models={"llm-v1": counted}).tables)} == {"by_source", "price_labels_by_source", "seed_values"}


def test_a_descriptive_family_gets_neither_a_verdict_nor_a_sentence(whole):
    c = whole.checked()
    res = A.results(c, ("H2", "H1"))
    res.verdicts["H1"] = f"descriptive (10.9, {YES})"
    P.add(res, c)
    assert {r["result"] for r in res.closed["by_source"] if r["comparison"] == "C1 llm-A"} == {""} and not said(res, "S10 C1 llm-A")
    assert said(res, "S10 C2.1")


def test_an_arms_own_errors_can_take_a_result_of_a_source_back():
    """Section 3, E5: the interval on the completed episodes is 0.10 to 0.10. With the lost seeds at the lowest result it is -0.11 to 0.03."""
    f = P.figures(data(ten([0.10] * 8, (0, -2.00)), [0.0] * 8, crashed=[("ppo", (i, 0, 9)) for i in range(1, 7)]))["difference"]
    assert (f.estimate, f.ends) == (about(0.10), about(0.10, 0.10)) and f.own["ppo"][1] == about(-0.11, 0.03)
    held = {"data": P.holds(1, [f], {"ppo": "the trained policy"}), "weak": P.holds(1, [f._replace(own={})], {"ppo": "the trained policy"}),
            "edge": P.holds(1, [f], {"heuristic": "the tuned heuristic"})}
    assert {g: h.yes for g, h in held.items()} == {"data": False, "weak": True, "edge": True}, "only the errors of the arm that the result favours can take it back"
    assert P.split_sentence(dict.fromkeys(SOURCES, 2), held) == (
        f"{OPENING}{WEAK} and {EDGE}, and not for {DATA}. For {DATA} it no longer holds once the episodes that the trained policy lost to its own errors are scored at its "
        f"lowest result.{LAST}")


def test_the_words_for_fewer_groups_and_for_none():
    f = {"yes": P.Held(True), "no": P.Held(False), "gone": P.Held(False, "no pair was left")}
    four, two = DATA.replace("(2)", "(4)"), WEAK
    sizes = {"data": 4, "weak": 2, "edge": 0}
    bare = "items set at the edge of the assumed margin band, by assumption"
    assert P.split_sentence(sizes, {"data": f["yes"], "weak": f["yes"]}) == f"{OPENING}each of the two groups: {four} and {two}. No item is in the group {bare}.{LAST}"
    assert P.split_sentence(sizes, {"data": f["no"], "weak": f["gone"]}) == (
        f"{OPENING}neither of the two groups taken by itself. For {two} no pair was left. No item is in the group {bare}.{LAST}")
    assert P.split_sentence(dict.fromkeys(SOURCES, 2), dict.fromkeys(SOURCES, f["no"])) == f"{OPENING}none of the three groups taken by itself.{LAST}"
    assert P.split_sentence({"data": 6, "weak": 0, "edge": 0}, {"data": f["yes"]}) == (
        f"Every item is in the group {DATA.replace('(2)', '(6)')}, so there is nothing to split.")


LOST, LEFT = "lost_sale_penalty 0.5", "terminal_value 0.5"
SEED_VALUES = {  # (analysis, S12's score, comparison, arm, figure, group): (training seed 100's value, seed 109's, how many of the ten T_k are above zero)
    ("S10", None, "C2.1", None, "difference", "data"): (0.16, 0.22, 10), ("S10", None, "C2.1", None, "difference", "weak"): (-0.09, -0.09, 0),
    ("S10", None, "C2.1", None, "difference", "edge"): (0, 0, 0), ("S10", None, "C2.2", None, "difference", "data"): (0.226667, 0.286667, 10),
    ("S10", None, "C2.2", None, "difference", "weak"): (-0.13, -0.13, 0), ("S10", None, "C2.2", None, "difference", "edge"): (0.08, 0.08, 10),
    ("S10", None, "C1 llm-A", None, "difference", "data"): (0.293333, 0.353333, 10), ("S10", None, "C1 llm-A", None, "difference", "weak"): (0.21, 0.21, 10),
    ("S10", None, "C1 llm-A", None, "difference", "edge"): (0.3, 0.3, 10),
    **{("S10", None, name, None, "IQM of NS", g): (*ends, None) for name in ("C2.1", "C2.2", "C1 llm-A")
       for g, ends in (("data", (0.493333, 0.553333)), ("weak", (0.41, 0.41)), ("edge", (0.5, 0.5)))},
    ("S10", None, "H4 heuristic d_L up", None, "slope_own", "data"): (-0.03, -0.03, 0), ("S10", None, "H4 heuristic d_L up", None, "slope_nominal", "data"): (-0.03, -0.03, 0),
    ("S10", None, "H4 heuristic d_L up", None, "outermost_own", "data"): (0.04, 0.1, 10),
    ("S10", None, "H4 heuristic d_L up", None, "outermost_nominal", "data"): (0.04, 0.1, 10),
    ("S10", None, "H4 heuristic d_L up", None, "IQM of NS outermost", "data"): (0.373333, 0.433333, None),
    ("S10", None, "H4 heuristic d_L up", None, "IQM of NS outermost", "weak"): (0.45, 0.45, None),
    ("S10", None, "H4 heuristic d_L up", None, "IQM of NS outermost", "edge"): (0.192308, 0.192308, None),
    ("S14", None, "C2.2", None, "difference", "without the class"): (0.051875, 0.085625, 10), ("S14", None, "C2.2", None, "IQM of NS", "without the class"): (0.295625, 0.329375, None),
    ("S12", LOST, "C2.1", None, "difference", "whole store"): (0.10647, 0.137878, 10), ("S12", LOST, "C2.2", None, "difference", "whole store"): (0.148347, 0.179755, 10),
    ("S12", LEFT, "C2.1", None, "difference", "whole store"): (0.033574, 0.066502, 10), ("S12", LEFT, "C2.2", None, "difference", "whole store"): (0.077479, 0.110407, 10),
    **{("S12", score, name, None, "IQM of NS", "whole store"): (*ends, None) for score, ends in ((LOST, (0.478974, 0.510381)), (LEFT, (0.434908, 0.467837))) for name in ("C2.1", "C2.2")},
    ("S12", LOST, None, "ppo", "mean_J", "whole store"): (151, 160, None), ("S12", LEFT, None, "ppo", "mean_J", "whole store"): (145, 154, None),
    ("S12", LOST, None, "ppo", "mean_NS", "whole store"): (0.476384, 0.507792, None), ("S12", LEFT, None, "ppo", "mean_NS", "whole store"): (0.432374, 0.465302, None),
    ("S12", LOST, None, "ppo", "iqm_NS", "whole store"): (0.478974, 0.510381, None), ("S12", LEFT, None, "ppo", "iqm_NS", "whole store"): (0.434908, 0.467837, None)}


def test_the_ten_seed_values(found):
    """7.2 and 7.6: in equal steps from training seed 100 to 109, with the number above zero and each seed's interquartile mean. S10's and S14's are not open here (E42)."""
    for key, (first, last, above) in SEED_VALUES.items():
        r = row(found.closed["seed_values"], **dict(zip(("analysis", "score", "comparison", "arm", "figure", "group"), key, strict=True)))
        assert [r[str(k)] for k in C.PPO] == about(*np.linspace(first, last, 10)) and r["above_zero"] == above, key
    assert (len(found.tables["seed_values"]), len(found.closed["seed_values"])) == (14, 14 + 18 + 2 * 15 + 2), "two curves against the heuristic"
    assert {r["analysis"] for r in found.tables["seed_values"]} == {"S12"}
    r = row(found.tables["seed_values"], score=LOST, comparison="C2.1", figure="difference")
    assert (r["100"], r["109"], r["above_zero"]) == ("0.106", "0.138", 10) and found.claims["seed_values.S12.lost_sale_penalty.0.5.C2.1.difference.whole.store.above_zero"] == "10"


SEEDS_WITH_ITS_SIGN = {"C2.1": ("10 of 10", "10 of 10", "0 of 10"), "C2.2": ("10 of 10",) * 3, "C1 llm-A": ("10 of 10",) * 3, "H4 heuristic d_L up": ("10 of 10", "10 of 10", "0 of 10")}


def test_a_row_without_the_ten_values_says_so_and_counts_the_seeds(found):
    """D-0379: on how many training seeds the difference has the sign of its mean. On edge every seed of C2.1 is at zero, as the mean is."""
    for name, want in SEEDS_WITH_ITS_SIGN.items():
        rows = [r for r in found.tables["by_source"] if r["comparison"] == name]
        assert {g: {r["seeds_with_its_sign"] for r in rows if r["group"] == g} for g in SOURCES} == {g: {w} for g, w in zip(SOURCES, want, strict=True)}
        assert all(r["note"].endswith(f"; {NO_SEEDS}") for r in rows if r["group"] in SOURCES), "each row of a curve too, and H4b's"
        assert {(r["seeds_with_its_sign"], r["note"]) for r in rows if r["group"] == "whole store"} == {("", "")}
    r = row(found.tables["without_class"], comparison="C2.2")
    assert r["seeds_with_its_sign"] == "10 of 10" and r["note"] == f"{ROUNDED}; {NO_SEEDS}", "and no word on own errors, since no arm lost an episode"
    assert not any("seeds_with_its_sign" in r for name, rows in found.closed.items() if name not in ("by_source", "without_class") for r in rows), "none for one arm's score"


def test_a_seed_at_zero_is_on_neither_side(shop):
    """By seed -0.04 to 0.02 with the mean -0.01: six below zero, seed 106 at zero, three above."""
    for u in range(1, 9):
        shop.add["ppo", u, 0] = -20 * S.size(u)
    shop.play()
    res = added(shop)
    r = row(res.tables["by_source"], comparison="C2.1", figure="difference", group="data")
    assert (r["estimate"], r["seeds_with_its_sign"]) == ("-0.010", "6 of 10")
    values = row(res.closed["seed_values"], analysis="S10", comparison="C2.1", figure="difference", group="data")
    assert [values[str(k)] for k in C.PPO] == about(*np.linspace(-0.04, 0.02, 10)) and values["106"] == 0 and values["above_zero"] == 3
    assert P.same_sign(np.array([0.1, -0.1, 0, np.nan, 0.2]), 0.05) == "2 of 4"


def test_the_ten_values_by_source_are_open_for_all_or_for_none(tmp_path, monkeypatch):
    """Sources of 4, 1 and 1 items with two in the place of ten, as 30, 9 and 1 with ten: the rule on subtraction alone would open the values of the 4."""
    monkeypatch.setattr(P, "TEN", 2)
    of_items = {"source": [*["data"] * 4, "weak", "edge_inelastic"]}
    shop = S.Shop(tmp_path, monkeypatch, {W1: of_items, W2: of_items})
    shop.play()
    res = added(shop)
    r = row(res.tables["by_source"], comparison="C2.1", figure="difference", group="data")
    assert (r["estimate"], r["seeds_with_its_sign"], r["note"]) == ("0.131", "10 of 10", WOULD_FOLLOW)
    values = row(res.closed["seed_values"], analysis="S10", comparison="C2.1", figure="difference", group="data")
    assert (values["100"], values["109"]) == (about(0.109524), about(0.152381))
    assert {r["analysis"] for r in res.tables["seed_values"]} == {"S12", "S14"}, "the class has two items, and the rest five"
    assert (row(res.tables["without_class"], comparison="C2.2")["seeds_with_its_sign"], row(res.tables["without_class"], comparison="C2.2")["note"]) == ("", "")
    monkeypatch.setattr(P, "TEN", 4)  # the group has just as many as the rule asks for, and the other two have two between them
    assert row(added(shop).tables["by_source"], comparison="C2.1", figure="difference", group="data")["note"] == (
        "rounded as the paper prints it; the full figures are in blobs/closed.json. The list by pair is held back, because the one of a group with fewer than ten items would "
        f"follow from it; {WOULD_FOLLOW}")


def test_a_comparison_without_the_trained_policies_has_no_seed_values(whole):
    c = A.fallback(whole.checked())
    res = A.results(c, ("H2", "H1"))
    x = res.studies["C1 llm-A"]
    res.studies["C1 llm-A"] = A.compare(A.gather(c, "llm-A", "heuristic", x.data.pairs, P.same(x.data.pairs), res.used, x.data.names), x.alpha)
    P.add(res, c)
    rows = [r for r in res.tables["by_source"] if r["comparison"] == "C1 llm-A"]
    assert len(rows) == 4 and {r["seeds_with_its_sign"] for r in rows} == {""} and not any("training seed" in r["note"] for r in rows)
    assert not [r for r in res.closed["seed_values"] if r.get("comparison") == "C1 llm-A"]


def flat(x):
    return [v for y in (x.values() if isinstance(x, dict) else x) for v in flat(y)] if isinstance(x, dict | tuple) else [x]


def test_a_source_without_a_gap_on_any_pair_has_no_figure(shop):
    """oracle earns on SKUs 4 and 5 what naive does, and 50 more on SKU 1, so the store's gap stays."""
    for u in range(1, 9):
        shop.add |= {("oracle", u, 4): -10, ("oracle", u, 5): -40, ("oracle", u, 1): 50, ("bound", u, 1): 50}
    shop.play()
    res = added(shop)
    rows = {g: row(res.closed["by_source"], comparison="C2.1", figure="difference", group=g) for g in SOURCES}
    assert [rows["edge"][k] for k in ("pairs", "pairs_left_out", "small_gaps", "share_of_gap", "estimate", "interval_95", "result")] == [
        0, 8, 0, 0, None, None, "does not hold: no pair was left"] and rows["data"]["estimate"] == about(0.148571)
    assert said(res, "S10 C2.1") == [f"{OPENING}{DATA} only, and not for {WEAK} and {EDGE}. For {WEAK} the interval lies on the other side of zero. For {EDGE} no pair was left.{LAST}"]
    assert [row(res.closed[table], group="edge")["pairs"] for table in ("pricing_share", "static_gain")] == [0, 0]
    assert not [r for table in ("arms_by_source", "seed_values") for r in res.closed[table] if r.get("group") == "edge"]


def test_a_gap_of_half_a_unit_is_a_gap(shop):
    shop.add["oracle", 2, 5] = -199.5
    shop.play()
    res = added(shop)
    rows = {g: row(res.closed["by_source"], comparison="C2.1", figure="difference", group=g) for g in ("whole store", *SOURCES)}
    assert (rows["whole store"]["pairs"], [rows[g]["share_of_gap"] for g in SOURCES]) == (8, about(0.727107, 0.181777, 0.091116))
    assert row(res.closed["static_gain"], group="whole store")["pairs"] == len(res.tables["gap_over_profit"]) == 8
    assert {r["pairs"] for r in res.closed["rescored"]} == {8} and "rescored_pairs_left_out" not in res.closed
    assert not [r for name in ("pairs_left_out_by_source", "gap_pairs_left_out") for r in res.tables.get(name, [])]


def test_a_source_with_five_pairs_has_an_interval_without_bounds(shop):
    """Five pairs have 32 patterns of signs, and 2/32 is more than 5%."""
    for u in (1, 2, 3):
        shop.add["oracle", u, 5] = -50
    shop.play(pilot=True)
    res = added(shop)
    r = row(res.tables["by_source"], comparison="C2.1", figure="difference", group="edge")
    assert [r[k] for k in ("pairs", "estimate", "interval_95", "result", "interval_lies")] == [5, "0.030", "no bound to no bound", "does not hold", "zero lies inside"]
    counted = row(res.tables["intervals_of_products"], null_value="0")
    assert counted["in_the_open_file"] + counted["in_the_closed_file_alone"] == 35 - 3, "an interval without bounds is none (event 4047)"


def test_what_counts_as_an_interval():
    """As a pair of ends and as describe.py's text. One without bounds is none, and neither is an empty field, as in the label of an arm without an episode."""
    page = P.Page(A.Results())
    for i, x in enumerate(((0.1, 0.2), "0.1 to 0.2", (None, None), None, "")):
        page.put("some", {"group": str(i), "share_95": x}, P.OPEN)
    assert dict(page.intervals) == {("none", True): 2}


def test_a_slope_holds_only_if_its_second_intervals_lie_on_that_side_on_both_scales():
    good, bad = (P.Figure(0.02, (0.01, 0.03), {"ppo": own}) for own in ((0.015, (0.005, 0.02)), (0.0, (-0.01, 0.02))))
    says = "it no longer holds once the episodes that the trained policy lost to its own errors are scored at its lowest result"
    assert [P.holds(1, x, {"ppo": "the trained policy"}) for x in ([good, bad], [bad, good], [good, good])] == [(False, says), (False, says), (True, "")]


@pytest.mark.parametrize("last, side, favoured", [("above", 1, "ppo"), ("below", -1, "heuristic")])
def test_whose_errors_can_take_a_curves_results_back(last, side, favoured):
    """E5: at the outermost level those of the arm that the result favours, and for a slope each arm's."""
    slope, outermost = P.results_of(SimpleNamespace(main=SimpleNamespace(last=last, joint="declined"), data=SimpleNamespace(a="ppo", b="heuristic")))
    assert slope[2:4] == (-1, ("ppo", "heuristic")) and outermost[2:4] == (side, (favoured,))


def test_a_result_against_us_and_an_error_of_the_arm_that_it_favours(shop):
    """ppo earns 0.2 of the gap less than the heuristic on each pair, and the heuristic lost its episode of pair u = 4 to a programming error."""
    for u in range(1, 9):
        m = S.size(u)
        shop.add |= {("ppo", u, 1): -(20 + 2 * u) * m, ("ppo", u, 4): -25.5 if m == 1 else -45.5}
    shop.play(**broken("heuristic"))
    res = added(shop)
    rows = {g: row(res.closed["by_source"], comparison="C2.1", figure="difference", group=g) for g in ("whole store", *SOURCES)}
    assert res.studies["C2.1"].main.lead == "behind" and (rows["whole store"]["estimate"], rows["whole store"]["pairs"]) == (about(-0.2), 7)
    assert (rows["data"]["estimate"], rows["data"]["estimate_own_errors"]) == (about(-0.1), {"heuristic": about(-0.058333)})
    assert (rows["data"]["interval_95"], rows["data"]["interval_95_own_errors"]) == (about(-0.1, -0.1), {"heuristic": about(-0.1, 0.066667)})
    assert rows["weak"]["estimate"] == about(-0.091429) and [rows[g]["result"] for g in SOURCES] == [
        "does not hold: it no longer holds once the episodes that the tuned heuristic lost to its own errors are scored at its lowest result", "holds", "holds"]
    assert said(res, "S10 C2.1")[0] == (f"{OPENING}{WEAK} and {EDGE}, and not for {DATA}. For {DATA} it no longer holds once the episodes that the tuned heuristic lost to its own "
                                        f"errors are scored at its lowest result.{LAST}")


def test_with_every_item_from_one_source_its_rows_are_the_stores(tmp_path, monkeypatch):
    """The figures by source are confirm.py's own, on other records (D-0384): with all the items they are those of the main table, a lost episode included."""
    monkeypatch.setattr(S, "SOURCES", ("data",) * 6)
    shop = S.Shop(tmp_path, monkeypatch)
    shop.play(study={"d_L": (2, 4)}, pilot=True, **broken("ppo", 109))
    res = added(shop, ("H2", "H1", "H4"))
    main = {name: {"difference": x.main.estimate} for name, x in res.studies.items()}
    x = res.curves["heuristic"]["d_L up"].main
    main["H4 heuristic d_L up"] = {"slope_own": x.slope[0], "slope_nominal": x.slope[1], "outermost_own": x.outer[0], "outermost_nominal": x.outer[1]}
    stores = {name: [r for r in res.closed[name] if r["group"] == "whole store"] for name in ("by_source", "pricing_share", "static_gain")}
    assert {name: len(rows) for name, rows in stores.items()} == {"by_source": 8, "pricing_share": 2, "static_gain": 1}
    for name, rows in stores.items():
        for store in rows:
            who = {k: store[k] for k in ("comparison", "figure", "on") if k in store}
            data = row(res.closed[name], **who, group="data")
            fields = [k for k in store if k not in ("group", "result", "seeds_with_its_sign")]
            assert flat({k: data[k] for k in fields}) == pytest.approx(flat({k: store[k] for k in fields}), abs=1e-9), who
            if name == "by_source":
                assert store["estimate"] == about(main[store["comparison"]][store["figure"].removeprefix("H4b ")]) and store["pairs"] == 8
    assert row(res.closed["by_source"], comparison="C2.1", group="data")["estimate_own_errors"].keys() == {"ppo"}
    assert said(res, "S10 C2.1") == ["Every item is in the group items whose price elasticity comes from the data (6), so there is nothing to split."]
    empty = [r for r in res.tables["by_source"] if r["group"] in ("weak", "edge")]
    assert len(empty) == 2 * 8 and {tuple(r[k] for k in ("items", "pairs", "pairs_left_out", "small_gaps", "share_of_gap", "estimate", "note")) for r in empty} == {
        (0, 0, 0, 0, "0.000", "", "")}
    assert not [name for name, r in closed_rows(res.tables) if r.get("group") in ("weak", "edge")]
    assert "" not in res.claims.values(), "an empty field is no claim"


S8 = {  # section 3: (estimate, lower end, upper end) over the store and on each source, and on `data` the values of seeds 100 and 109
    "S8 ppo against heuristic": ((0.084375, 0.020833, 0.148750), (0.15, 0.086667, 0.213333), (-0.09, -0.133333, -0.046667), (0, -0.043333, 0.043333), (0.12, 0.18)),
    "S8 ppo against pto": ((0.129375, 0.080833, 0.178750), (0.216667, 0.184444, 0.248889), (-0.13, -0.173333, -0.086667), (0.08, 0.036667, 0.123333), (0.186667, 0.246667)),
    "S8 heuristic against pto": ((0.045, 0.03, 0.06), (0.066667, 0.033333, 0.1), (-0.04, -0.04, -0.04), (0.08, 0.08, 0.08), None)}


def test_s8s_comparisons_by_source(shop):
    shop.play(s8=True)
    res = added(shop, ("H2",), both=True)
    for name, (*figures, by_seed) in S8.items():
        for group, (estimate, *ends) in zip(("whole store", *SOURCES), figures, strict=True):
            r = row(res.closed["by_source"], comparison=name, group=group)
            assert (r["estimate"], r["interval_95"], r["pairs"], r["result"]) == (about(estimate), about(*ends), 8, ""), (name, group)
            open_ = row(res.tables["by_source"], comparison=name, group=group)
            assert ("estimate" in open_) == (group == "whole store") and open_["items"] == (6 if group == "whole store" else 2)
            assert group == "whole store" or open_["note"].startswith("held back: ")
        assert [row(res.closed["by_source"], comparison=name, group=g)["share_of_gap"] for g in SOURCES] == about(2 / 3, 1 / 6, 1 / 6)
        seeds = [r for r in res.closed["seed_values"] if (r.get("comparison"), r["group"], r["figure"]) == (name, "data", "difference")]
        assert [(r["100"], r["109"]) for r in seeds] == ([about(*by_seed)] if by_seed else [])
        assert not said(res, f"S10 {name}")
    assert said(res, "S10 S8") == [NOT_PUBLIC] and row(res.closed["by_source"], comparison="C2.1", group="data")["estimate"] == about(0.19)
    assert res.groups["by_source, S8"] == {g: {"items": 2, "open": False} for g in SOURCES} and res.groups["by_source"]["data"] == {"items": 2, "open": True}
    assert not any(r.get("comparison", "").startswith("S8") or r["analysis"] == "S8" for r in res.tables["seed_values"])


def test_s8s_split_stands_only_where_s8_stands(shop):
    shop.play(s8=True)
    res = added(shop, ("H2",), both=True, recount={})
    assert {r["comparison"] for r in res.closed["by_source"]} == {"C2.1", "C2.2"} and not said(res, "S10 S8")
    with pytest.raises(R.Refused, match="S8.*describe.py"):
        added(shop, ("H2",))


def test_with_enough_items_s8s_split_is_open(shop, monkeypatch):
    monkeypatch.setattr(P, "TEN", 2)
    shop.play(s8=True)
    res = added(shop, ("H2",), both=True)
    r = row(res.tables["by_source"], comparison="S8 ppo against heuristic", group="data")
    assert (r["estimate"], r["interval_95"], r["result"]) == ("0.150", "0.087 to 0.213", "") and not said(res, "S10 S8")


REGIMES = {"naive": ((0, 0),) * 3, "oracle": ((1, 1),) * 3, "ppo": ((0.483333, 0.523333), (0.41, 0.41), (0.5, 0.5)), "heuristic": ((0.333333,) * 2, (0.5,) * 2, (0.5,) * 2),
           "pto": ((0.266667,) * 2, (0.54,) * 2, (0.42,) * 2), "hindsight": ((1.133333,) * 2, (1.4,) * 2, (1.4,) * 2)}  # section 3: on each source, constrained and free
ARMS_NOT_PUBLIC = ("Each arm's NS on the items of each elasticity source under the two regimes is not public, so we make no claim about pricing from how far an arm's NS falls.")


def test_each_arm_by_source_under_both_regimes(shop, monkeypatch):
    """D-0419 (5), for E46. The mean and the interquartile mean are the same figure here, and the pairs of a world are alike for every arm but ppo."""
    shop.play(s8=True)
    res = added(shop, ("H2",), both=True)
    rows = {(r["arm"], r["group"]): r for r in res.closed["regimes_by_source"]}
    assert rows.keys() == {(arm, g) for arm in REGIMES for g in SOURCES} and {arm for arm, _ in rows} == {r["arm"] for r in res.tables["regimes"] if "mark" not in r}
    for (arm, g), r in rows.items():
        for regime, value in zip(("constrained", "free"), REGIMES[arm][SOURCES.index(g)], strict=True):
            assert [r[f"{regime}_{k}"] for k in ("pairs", "mean", "iqm")] == [8, about(value), about(value)], (arm, g, regime)
            if (arm, g) != ("ppo", "data"):  # section 3: `ppo`'s eight differ by 0.02 each, and a resample draws four in each world
                assert r[f"{regime}_mean_95"] == about(value - 0.015 * (arm == "ppo"), value + 0.015 * (arm == "ppo"))
            low, high = r[f"{regime}_iqm_95"]
            assert low <= value + 1e-6 and value - 1e-6 <= high
        assert r["warning"] == FEW
    for regime, first, last in ("constrained", 0.453333, 0.513333), ("free", 0.493333, 0.553333):
        seeds = row(res.closed["seed_values"], analysis="S8", regime=regime, arm="ppo", group="data", figure="mean_NS")
        assert [seeds[str(k)] for k in C.PPO] == about(*np.linspace(first, last, 10)) and seeds["above_zero"] is None
    assert all(r == {"arm": r["arm"], "group": r["group"], "items": 2, "note": TOO_FEW} for r in res.tables["regimes_by_source"]) and len(res.tables["regimes_by_source"]) == 18
    assert said(res, "S10 S8 arms") == [ARMS_NOT_PUBLIC] and res.groups["regimes_by_source"] == {g: {"items": 2, "open": False} for g in SOURCES}
    counted = {r["null_value"]: r["in_the_closed_file_alone"] for r in res.tables["intervals_of_products"]}
    assert (counted["none"], counted["0"]) == (4 + 21 + 72, 6 + 9), "S13, the label and here 6 arms, 3 sources, two means and two regimes; S11 and the split of S8"
    monkeypatch.setattr(P, "TEN", 2)
    res = added(shop, ("H2",), both=True)
    open_ = {(r["arm"], r["group"]): (r["constrained_mean"], r["free_mean"]) for r in res.tables["regimes_by_source"]}
    assert (open_["ppo", "data"], open_["hindsight", "weak"]) == (("0.483", "0.523"), ("1.400", "1.400")) and not said(res, "S10 S8 arms")
    assert row(res.tables["seed_values"], analysis="S8", regime="free", figure="mean_NS", group="data")["100"] == "0.493"


def test_with_a_source_of_too_few_items_no_arms_ns_by_regime_is_open(tmp_path, monkeypatch):
    """The rule of S11 and S13, and not each source for itself: 4, 1 and 1 items with two in the place of ten."""
    monkeypatch.setattr(P, "TEN", 2)
    monkeypatch.setattr(S, "SOURCES", (*["data"] * 4, "weak", "edge_inelastic"))
    shop = S.Shop(tmp_path, monkeypatch)
    shop.play(s8=True)
    res = added(shop, ("H2",), both=True)
    assert {(r["group"], r["note"]) for r in res.tables["regimes_by_source"]} == {(g, TOO_FEW) for g in SOURCES} and said(res, "S10 S8 arms") == [ARMS_NOT_PUBLIC]
    assert {r["group"] for r in res.closed["seed_values"] if r["analysis"] == "S8"} == {*SOURCES} and not any(r["analysis"] == "S8" for r in res.tables["seed_values"])


@pytest.mark.parametrize("less, constrained, on_data", [(60, (8, 8, 7), 0.266667), (200, (7, 7, 7), 0.247619)], ids=["on the edge items", "over the store"])
def test_each_arm_by_regime_rests_on_the_pairs_with_a_gap_in_that_regime(shop, less, constrained, on_data):
    """On pair u = 1 `oracle` earns so much less on SKU 5 under the constrained regime that the edge items, or the store, have no gap there, the store's
    being exactly 0; under the free one they keep theirs."""
    shop.add["oracle", 1, 5, "constrained"] = -less
    shop.play(s8=True)
    closed = added(shop, ("H2",), both=True).closed
    rows = {(r["arm"], r["group"]): r for r in closed["regimes_by_source"]}
    seeds = row(closed["seed_values"], analysis="S8", regime="constrained", arm="ppo", group="data", figure="mean_NS")
    assert np.mean([seeds[str(k)] for k in C.PPO]) == about(rows["ppo", "data"]["constrained_mean"]), "over the same pairs"
    assert [rows["pto", g]["constrained_pairs"] for g in SOURCES] == list(constrained) and {rows["pto", g]["free_pairs"] for g in SOURCES} == {8}
    assert (rows["pto", "edge"]["constrained_mean"], rows["pto", "edge"]["free_mean"]) == (about(0.42), about(0.42))
    assert (rows["pto", "data"]["constrained_mean"], rows["pto", "data"]["free_mean"]) == (about(on_data), about(0.266667))


def test_a_gap_of_half_a_unit_under_one_regime_is_a_gap(shop):
    """Over the store on pair u = 1, where the edge items have none, and over the edge items on u = 2."""
    shop.add |= {("oracle", 1, 5, "constrained"): -199.5, ("oracle", 2, 5, "constrained"): -49.5}
    shop.play(s8=True)
    rows = {(r["arm"], r["group"]): r for r in added(shop, ("H2",), both=True).closed["regimes_by_source"]}
    assert [rows["pto", g]["constrained_pairs"] for g in SOURCES] == [8, 8, 7]


def test_a_gap_of_exactly_zero_on_a_source_is_none(tmp_path):
    """The edge items have 0 on pair u = 1 with 50 less, and -10 with 60. A resample that drew the pair with 0 would give another interval."""
    rows = []
    for less in 50, 60:
        with pytest.MonkeyPatch.context() as patch:
            shop = S.Shop(tmp_path / str(less), patch)
            shop.add["oracle", 1, 5, "constrained"] = -less
            shop.play(s8=True)
            rows.append(row(added(shop, ("H2",), both=True).closed["regimes_by_source"], arm="ppo", group="edge"))
    assert rows[0] == rows[1] and rows[0]["constrained_pairs"] == 7 and rows[0]["constrained_mean_95"][0] < rows[0]["constrained_mean_95"][1]


def test_a_source_without_a_gap_on_any_pair_of_a_regime_has_no_ns_there(shop):
    shop.add |= {("oracle", u, 5, "constrained"): -60 for u in range(1, 9)}
    shop.play(s8=True)
    res = added(shop, ("H2",), both=True)
    rows = [r for r in res.closed["regimes_by_source"] if r["group"] == "edge"]
    assert {(r["constrained_pairs"], r["constrained_mean"], r["constrained_iqm_95"], r["free_pairs"]) for r in rows} == {(0, None, None, 8)}
    assert {r["regime"] for r in res.closed["seed_values"] if r["analysis"] == "S8" and r["group"] == "edge"} == {"free"}


def test_the_planners_rows_by_regime_under_the_fallback(shop):
    """T3.7d's words in the place of figures that do not exist say nothing of a source, so these rows are open."""
    shop.play(s8=True)
    res = added(shop, ("H2",), both=True, fallback=YES, fallback_words=WORDS)
    gone = [r for r in res.tables["regimes_by_source"] if r["arm"] == "oracle"]
    assert {(r["group"], r["mark"], r["note"]) for r in gone} == {(g, f"not available ({YES})", "") for g in SOURCES}
    assert {r["note"] for r in res.tables["regimes_by_source"] if r["arm"] != "oracle"} == {TOO_FEW}


def test_the_price_label_by_source(shop):
    """5.5's label on each source's own items, for the arms and the pairs of T3.7d's table."""
    shop.prices = {("heuristic", None, u, 0): (5, 6, 6) for u in (1, 2)} | {("ppo", 100, u, i): (5, 4, 3) for u in range(1, 9) for i in (2, 3)}
    shop.play()
    res = added(shop)
    classical = ("naive", "heuristic", "pto", "ppo", "oracle", "oracle-list", "hindsight")
    for on, arms in ("P_test", classical), ("P_LLM", (*classical, "llm-A")):
        rows = {(r["group"], r["arm"]): r for r in res.closed["price_labels_by_source"] if r["on"] == on}
        assert rows.keys() == {(g, arm) for g in SOURCES for arm in arms}
        assert {k: (r["episodes"], r["labelled"], r["by_price_changes"], r["by_share_above_list"], r["share"], r["share_95"]) for k, r in rows.items() if r["labelled"]} == {
            ("data", "heuristic"): (8, 2, 0, 2, "0.250", "0.000 to 0.500"), ("weak", "ppo"): (80, 8, 8, 0, "0.100", "0.000 to 0.300")}
        assert [rows["weak", "ppo"][str(k)] for k in C.PPO] == ["1.000", *["0.000"] * 9] and rows["weak", "ppo"]["warning"] == FEW
    assert all(r.keys() == {"on", "group", "arm", "items", "note"} for r in res.tables["price_labels_by_source"])
    assert said(res, "S10 price label") == [NOT_PUBLIC] and res.groups["price_labels_by_source"] == {g: {"items": 2, "open": False} for g in SOURCES}


def test_the_price_label_by_source_has_the_arms_and_the_pairs_of_the_stores_own(shop):
    shop.play()
    res = added(shop, both=True)
    store = {(r["on"], r["arm"]): r["of_pairs"] for r in res.tables["price_labels"]}
    assert store == {(on, arm): len(pairs) for on, arms, pairs in describe.sets(shop.checked()) for arm in arms}
    assert {(r["on"], r["arm"]) for r in res.closed["price_labels_by_source"]} == store.keys()


def test_with_enough_items_the_price_label_by_source_is_open(whole, monkeypatch):
    monkeypatch.setattr(P, "TEN", 2)
    res = added(whole)
    assert {r["share"] for r in res.tables["price_labels_by_source"]} == {"0.000"} and not said(res, "S10 price label")
    rows = {r["null_value"]: (r["in_the_open_file"], r["in_the_closed_file_alone"]) for r in res.tables["intervals_of_products"]}
    assert rows["none"] == (87, 1), "NS_dev(heuristic) without naive's losses stays closed, since these are on one item (section 10)"


def test_the_price_labels_fields_by_source():
    """Fourteen days, four items: the records' fields of 5.5's label, over the store and on a source's items."""
    up, still, bump, down = np.array([6, 7] * 5 + [7] * 4), np.full(14, 5), np.array([5] * 3 + [6] * 7 + [5] * 4), np.array([5, 4] * 3 + [5] * 8)
    index = np.stack([up, still, bump, down], 1)
    w = S.world("w", "test", 1, list_price=[2.0] * 4, unit_cost=[1.0] * 4)
    of = P.rebuilt(w, {k: np.zeros((14, 4)) for k in P.DAYS} | {"price_index": index})
    assert (of["moves"].tolist(), of["above"].tolist()) == ([10, 0, 2, 6], [14, 0, 7, 0])
    for items, median, share in ([1, 1, 1, 1], 2.0, 0.375), ([1, 1, 0, 0], 2.5, 0.5), ([0, 0, 1, 1], 2.0, 0.25):
        f = P.fields(of, np.array(items, bool))
        assert (f["median_sku_price_changes_per_week"], f["above_list_sku_days"] / f["sku_days"]) == (median, share)
    parts = [P.fields(of, np.array(x, bool)) for x in ([1, 1, 0, 0], [0, 0, 1, 1])]
    assert {k: parts[0][k] + parts[1][k] for k in ("sku_days", "above_list_sku_days", "price_change_sku_days")} == {
        "sku_days": 56, "above_list_sku_days": 21, "price_change_sku_days": 18}


# ---------------------------------------------------------------------------------------------------- 4. S11: the pricing share
@pytest.mark.parametrize("on", LISTS)
def test_the_pricing_share(found, on):
    for group, mean, mean_95, iqm, iqm_95 in (("whole store", 0.175, (0.15, 0.225), 0.15, (0.15, 0.2)), ("data", 0.2, (0.2, 0.2), 0.2, (0.2, 0.2)),
                                              ("weak", 0.2, (0.1, 0.4), 0.1, (0.1, 0.3)), ("edge", 0.1, (0.1, 0.1), 0.1, (0.1, 0.1))):
        r = row(found.closed["pricing_share"], on=on, group=group)
        assert (r["mean"], r["mean_95"], r["iqm"], r["iqm_95"], r["pairs"]) == (about(mean), about(*mean_95), about(iqm), about(*iqm_95), 8)
    beside = row(found.closed["beside_the_pricing_share"], on=on)
    assert (beside["oracle_NS_h"], beside["pairs_with_the_bound"]) == (about(0.819398), 8)
    by_pair = [r["D_over_J_oracle"] for r in found.closed["gap_over_profit"] if r["on"] == on]
    assert by_pair == about(*[0.869565] * 4, *[0.930233] * 4)
    theirs, own = ({r["kind"]: r["share_of_items"] for r in found.closed[name] if r["on"] == on} for name in ("gap_by_kind", "plans_of_oracle_list"))
    assert (theirs["exact"], own["exact"], theirs["age-aware"], own["age-aware"]) == about(20 / 48, 1, 16 / 48, 0)
    assert said(found, "5.6") == [P.SAYS["5.6"]]


@pytest.mark.parametrize("oracle, naive", [(240, 300), (230, 290)])
def test_a_pair_on_which_the_planner_earns_nothing_or_less_has_no_share_of_its_profit(shop, oracle, naive):
    shop.add |= {("oracle", 1, 1): -oracle, ("naive", 1, 1): -naive}
    shop.play()
    res = added(shop)
    assert [r["D_over_J_oracle"] for r in res.closed["gap_over_profit"]] == [None, *[about(0.869565)] * 3, *[about(0.930233)] * 4]
    assert row(res.tables["gap_over_profit"], pair=f"{W1}/0")["D_over_J_oracle"] == "" and row(res.closed["pricing_share"], group="whole store")["pairs"] == 8


@pytest.mark.parametrize("arm, pairs, with_bound", [("oracle-list", 7, 8), ("hindsight", 8, 7)])
def test_a_missing_reference_episode_takes_its_pair_out_of_one_figure(shop, arm, pairs, with_bound):
    shop.play(swap={(arm, W1): twice(arm, 1)}, excused={1: f"{arm}/{W1}/1/-:machine-lost"})
    res = added(shop)
    assert row(res.closed["pricing_share"], on="test pairs", group="whole store")["pairs"] == pairs and res.studies["C2.1"].main.n == 8
    beside = row(res.closed["beside_the_pricing_share"], on="test pairs")
    assert beside["pairs_with_the_bound"] == with_bound
    assert beside["oracle_NS_h"] == about((4 * 200 / 260 + 4 * 400 / 460) / 8 if with_bound == 8 else (3 * 200 / 260 + 4 * 400 / 460) / 7)
    assert res.tables["products_held_to_the_bound"][0]["without_a_bound"] == (0 if with_bound == 8 else 5 + 10 + 1)
    assert res.tables["pairs_left_out_by_source"] == [{"comparison": f"{'S11' if arm == 'oracle-list' else 'NS_h of oracle'}, test pairs", "group": "whole store",
                                                       "pair": f"{W1}/1", "level": 0, "reason": f"no episode of {arm}", "note": ""}]


def test_the_resamples_draw_from_every_pair_with_a_gap(shop):
    """D6 of T3.7d: a pair on which oracle-list has no episode is drawn like the others and dropped inside the resample. The pair is listed (5.4, 5.6)."""
    shop.play(swap={("oracle-list", W1): twice("oracle-list", 0)}, excused={1: f"oracle-list/{W1}/0/-:machine-lost"})
    res = added(shop)
    for group, mean, mean_95 in ("whole store", 0.142857, (0.12, 0.15)), ("data", 0.185714, (0.14, 0.2)), ("weak", 0.1, (0.1, 0.1)), ("edge", 0.1, (0.1, 0.1)):
        r = row(res.closed["pricing_share"], on="test pairs", group=group)
        assert (r["mean"], r["mean_95"], r["pairs"]) == (about(mean), about(*mean_95), 7)
    store = row(res.closed["pricing_share"], on="test pairs", group="whole store")
    assert (store["iqm"], store["iqm_95"]) == (about(0.14), about(0.1, 0.15))
    assert res.tables["pairs_left_out_by_source"] == [
        {"comparison": "S11, test pairs", "group": "whole store", "pair": f"{W1}/0", "level": 0, "reason": "no episode of oracle-list", "note": ""}]
    assert "gap_pairs_left_out" not in res.tables and row(res.closed["static_gain"], group="whole store")["pairs"] == 8


def test_every_interval_of_the_bootstrap_has_7_3s_warning(found):
    names = set()
    for name, rows in found.closed.items():
        for r in rows:
            if {"mean_95", "mean_J_95", "oracle_NS_h_95", "share_95"} & r.keys():
                names.add(name)
                assert r["warning"] == (FEW_DEV if name == "without_naives_losses" or r.get("on") == "development worlds" else FEW), name
            else:
                assert "warning" not in r, "an interval of 7.2 has none"
    assert names == {"pricing_share", "beside_the_pricing_share", "static_gain", "rescored_arms", "without_naives_losses", "price_labels_by_source"}
    assert row(found.tables["pricing_share"], group="whole store", on="development worlds")["warning"] == FEW_DEV


EXACT = (
    "These are constructed problems with one product each, a lead time of one day and shelf lives of 1 to 7 days, not the store. The exact method solved 4 of 5 problems (10 of 15 cases, "
    "each problem run with three seeds). On these, setting prices gave 29.5% of the gap between the naive rule and the optimum on average (15.0% to 50.0% by problem), and 26.0% by our planner's "
    "own plans. The unsolved cases have shelf lives of 3 and 7 days, and nothing is known about them from this. On the solved ones our planner played exact and restricted plans; the share says "
    "nothing about the other kinds of plan, about products that do not spoil or about longer lead times.")


def test_the_exact_pricing_share_stands_beside_it(found):
    r = found.closed["exact_pricing_share"][0]
    assert [r[k] for k in ("mean", "lowest", "highest", "planner_mean", "planner_lowest", "planner_highest")] == about(0.295, 0.15, 0.5, 0.26, 0.17, 0.4)
    assert (r["problems_solved"], r["problems"], r["cases_solved"], r["cases"], r["without_a_gap"]) == (4, 5, 10, 15, "S5-mu6.0 seed 0")
    assert said(found, "S11 exact pricing share") == [EXACT]


@pytest.mark.parametrize("change, says", [(lambda rows: rows[:-1], "three seeds"), (lambda rows: [*rows[:-1], rows[-2]], "three seeds"), (lambda rows: [r for r in rows if r["S"] < 7], "1 to 7"),
                                          (lambda rows: [r | ({"ps_planner": None} if r["S"] == 2 else {}) for r in rows], "S2-mu1.0"),
                                          (lambda rows: [], "no row"),
                                          (lambda rows: [r | ({"ps_exact": None, "ps_planner": None} if "ps_exact" in r else {}) for r in rows], "no solved row with a gap")])
def test_an_exact_pricing_share_that_is_refused(whole, change, says):
    run = whole.repeat("quality.json", json.dumps(change(S.quality())))
    with pytest.raises(R.Refused, match=f"{run}.*{says}"):
        added(whole, ("H2",), exact_pricing_share=run)


# --------------------------------------------------------------------------------------------------- 5. S12: re-scored
RESCORED = {("lost_sale_penalty 0.5", "C2.1"): (0.122174, (0.074159, 0.171053), (0.071101, 0.175837)),
            ("lost_sale_penalty 0.5", "C2.2"): (0.164051, (0.129205, 0.199761), (0.126147, 0.204545)),
            ("terminal_value 0.5", "C2.1"): (0.050038, (-0.023463, 0.124384), (-0.026699, 0.12931)),
            ("terminal_value 0.5", "C2.2"): (0.093943, (0.03479, 0.153941), (0.031553, 0.158867))}
ARMS = {"lost_sale_penalty 0.5": {"naive": (6, 0, 0), "oracle": (324, 1, 1), "ppo": (155.5, 0.492088, 0.494678), "heuristic": (112, 0.369914, 0.369914),
                                  "pto": (100, 0.328037, 0.328037)},
        "terminal_value 0.5": {"naive": (18, 0, 0), "oracle": (324, 1, 1), "ppo": (149.5, 0.448838, 0.451373), "heuristic": (127, 0.3988, 0.3988),
                               "pto": (115, 0.354895, 0.354895)}}


def test_h2_re_scored(found):
    for (score, comparison), (estimate, wide, narrow) in RESCORED.items():
        r = row(found.closed["rescored"], score=score, comparison=comparison)
        assert (r["estimate"], r["interval_95"], r["interval_97.5"], r["pairs"]) == (about(estimate), about(*wide), about(*narrow), 8)
    for score, arms in ARMS.items():
        rows = {r["arm"]: r for r in found.closed["rescored_arms"] if r["score"] == score and r["regime"] == "free"}
        assert rows.keys() == {*arms, "oracle-list", "hindsight"} and {arm: [rows[arm][k] for k in ("mean_J", "mean_NS", "iqm_NS")] for arm in arms} == {
            arm: about(*v) for arm, v in arms.items()}
        for r in (rows[arm] for arm in (*arms, "oracle-list")):
            assert all(r[f"{k}_95"][0] - 1e-9 <= r[k] <= r[f"{k}_95"][1] + 1e-9 for k in ("mean_J", "mean_NS", "iqm_NS")), "7.6: each with its interval"
        assert {rows["hindsight"][k] for k in ("mean_J", "mean_NS", "iqm_NS")} == {"not reported: hindsight is not a bound for a score that it did not optimise (7.5)"}
        assert row(found.tables["rescored_arms"], score=score, arm="hindsight")["mean_NS"] == rows["hindsight"]["mean_NS"]
        shown, money = row(found.tables["rescored_arms"], score=score, arm="naive"), f"{arms['naive'][0]}.0"
        assert (shown["mean_J"], shown["mean_J_95"]) == (money, f"{money} to {money}"), "`naive` earns the same on every pair; money has one digit"
        assert not {"episodes", "pairs"} & rows["hindsight"].keys() and (rows["ppo"]["episodes"], rows["ppo"]["pairs"], rows["pto"]["episodes"]) == (80, 8, 8)
    assert said(found, "S12") == [P.SAYS["S12"]] and not any("NS_h" in k for r in found.closed["rescored_arms"] for k in r)
    assert not any(word in json.dumps(found.closed["rescored"]) for word in ("ahead", "holds", "confirmed", "distinguished"))


def the_list(lab, name, block=1):
    """A block's list as it stands now, in the place of the one that is on file."""
    lab.write_list(block, name)
    lab.config["lists"][str(block)] = lab.config["lists"][str(block)][-1:]


def left_out_of_regimes(res):
    return [(r["score"], r["regime"], r["pair"], r["reason"]) for r in res.tables.get("rescored_pairs_left_out", []) if "regime" in r]


def one_world_constrained(shop):
    """naive, oracle and the heuristic play W1's copy in that regime too. What Shop.play takes for it."""
    s8 = {"base_world_id": W1, "pricing_regime": "constrained"}

    def listed(lab):
        shop.file(f"{W1}.constrained", "test", 1, **s8)
        for arm in ("naive", "oracle", "heuristic"):
            lab.line(1, arm, f"{W1}.constrained", C.SEEDS, campaign="tier1-v1", **s8)
        the_list(lab, "with_s8.jsonl")
    return {"listed": listed, "later": lambda lab: [lab.run(arm, f"{W1}.constrained") for arm in ("naive", "oracle", "heuristic")]}


ON_ONE_WORLD = {"waits": [{"what": "S8", "why": "this campaign has it on one world alone"}]}


def test_the_constrained_regime_is_re_scored_in_rows_of_its_own(shop):
    """E15. By hand: the heuristic earns 130 and loses 18 units, `naive` 30 and 24, `oracle` 230 and 6, so NS' is (112 - 6) / (224 - 6). On pair u = 2 `oracle`
    has 420 units more in stock at the end, so its re-scored gap at v_T = 0.5 is 206 - 210 there, and 5.4 has the pair listed for each regime."""
    shop.units["oracle", 2] = (0, 420)
    shop.play(**one_world_constrained(shop))
    res = added(shop, tables=ON_ONE_WORLD)
    rows = {r["arm"]: (r["mean_J"], r["mean_NS"], r["episodes"]) for r in res.closed["rescored_arms"] if (r["score"], r["regime"]) == ("lost_sale_penalty 0.5", "constrained")}
    assert rows == {"naive": (about(6), about(0), 4), "oracle": (about(224), about(1), 4), "heuristic": (about(112), about(106 / 218), 4)}
    assert row(res.closed["rescored_arms"], score="lost_sale_penalty 0.5", regime="free", arm="heuristic")["episodes"] == 8
    assert left_out_of_regimes(res) == [(LEFT, "free", f"{W1}/1", "D as re-scored is 0 or less"), (LEFT, "constrained", f"{W1}.constrained/1", "D as re-scored is 0 or less")]
    assert {(r["regime"], r["episodes"], r["pairs"]) for r in res.closed["rescored_arms"] if r["score"] == LEFT and r["arm"] != "hindsight"} == {
        ("free", 8, 7), ("free", 80, 7), ("constrained", 4, 3)}


def test_a_pair_that_one_arm_alone_lacks_is_listed_with_the_arms_name(shop):
    shop.play(**broken("pto"))
    res = added(shop)
    assert left_out_of_regimes(res) == [(score, "free", f"{W1}/3", "no episode of pto") for score in (LOST, LEFT)]
    assert {r["arm"]: r["pairs"] for r in res.closed["rescored_arms"] if r["score"] == LEFT and r["arm"] != "hindsight"} == {
        arm: 7 if arm == "pto" else 8 for arm in ("naive", "oracle", "oracle-list", "heuristic", "pto", "ppo")}
    for score, mean, ends in ((LOST, 0.3133, (0.266143, 0.328037)), (LEFT, 0.338327, (0.285308, 0.354895))):
        r = row(res.closed["rescored_arms"], score=score, regime="free", arm="pto")
        assert (r["mean_NS"], r["mean_NS_95"]) == (about(mean), about(*ends)), "the resamples draw the lost pair too"


def test_under_the_fallback_only_a_pair_without_an_episode_is_listed(shop):
    """There is no NS' to leave a pair out of, such as u = 2, on which `naive` earns what the bound is."""
    shop.add |= {("naive", 2, i): more for i, more in enumerate((70, 50, 30, 40, 20, 50))}
    shop.play(**broken("pto"))
    assert left_out_of_regimes(added(shop, fallback=YES, fallback_words=WORDS)) == [(score, "free", f"{W1}/3", "no episode of pto") for score in (LOST, LEFT)]


OF_SEVEN = {(LOST, "C2.1"): (0.130781, (0.080275, 0.175837), (0.071101, 0.190191)), (LOST, "C2.2"): (0.170777, (0.135321, 0.204545), (0.126147, 0.2189)),
            (LEFT, "C2.1"): (0.062388, (-0.01699, 0.12931), (-0.026699, 0.144089)), (LEFT, "C2.2"): (0.104243, (0.041262, 0.158867), (0.031553, 0.173645))}
ARMS_OF_SEVEN = {LOST: {"naive": (6, 0, 0), "oracle": (298.375, 1, 1), "ppo": (155.5, 0.484077, 0.482426), "heuristic": (112, 0.353296, 0.346649), "pto": (100, 0.3133, 0.307405)},
                 LEFT: {"naive": (18, 0, 0), "oracle": (298.375, 1, 1), "ppo": (149.5, 0.442569, 0.441583), "heuristic": (127, 0.380181, 0.372734), "pto": (115, 0.338327, 0.331699)}}


def test_a_pair_without_a_gap_as_recorded_does_not_come_back_when_it_is_re_scored(shop):
    """Event 4047, finding 1. `oracle` earns 205 less on SKU 1 of pair u = 1: D is -5 there, and D' is 13 at pi_L = 0.5 and 1 at v_T = 0.5, since `naive` loses more
    units. 5.4 takes the pair out of every NS analysis. A mean J' keeps it. In W1's copy of the constrained regime it is the same."""
    shop.add["oracle", 1, 1] = -205
    shop.play(**one_world_constrained(shop))
    res = added(shop, tables=ON_ONE_WORLD)
    assert res.studies["C2.1"].main.n == 7 and res.studies["C2.1"].main.estimate == about(0.116786)
    for (score, name), (estimate, wide, narrow) in OF_SEVEN.items():
        r = row(res.closed["rescored"], score=score, comparison=name)
        assert (r["pairs"], r["estimate"], r["interval_95"], r["interval_97.5"]) == (7, about(estimate), about(*wide), about(*narrow))
    for score, arms in ARMS_OF_SEVEN.items():
        rows = {r["arm"]: r for r in res.closed["rescored_arms"] if (r["score"], r["regime"]) == (score, "free")}
        assert {arm: [rows[arm][k] for k in ("mean_J", "mean_NS", "iqm_NS")] for arm in arms} == {arm: about(*v) for arm, v in arms.items()}
        assert {arm: (rows[arm]["episodes"], rows[arm]["pairs"]) for arm in arms} == {arm: (80 if arm == "ppo" else 8, 7) for arm in arms}
    for score, name, first, last in (LOST, "C2.1", 0.115783, 0.145779), (LEFT, "C2.1", 0.046692, 0.078083), (LOST, None, 0.469078, 0.499075), (LEFT, None, 0.426874, 0.458265):
        r = row(res.closed["seed_values"], analysis="S12", score=score, comparison=name, figure="difference" if name else "mean_NS")
        assert [r["100"], r["109"]] == about(first, last)
    own = {r["arm"]: r for r in res.closed["rescored_arms"] if (r["score"], r["regime"]) == (LOST, "constrained")}
    assert (own["heuristic"]["mean_NS"], own["heuristic"]["pairs"], own["heuristic"]["mean_J"], own["oracle"]["mean_J"]) == (about(0.486239), 3, about(112), about(172.75))
    why = "D as recorded is 0 or less"
    assert left_out_of_regimes(res) == [(score, regime, pair, why) for score in (LOST, LEFT) for regime, pair in (("free", f"{W1}/0"), ("constrained", f"{W1}.constrained/0"))]
    assert [(r["score"], r["comparison"], r["pair"], r["reason"]) for r in res.tables["rescored_pairs_left_out"] if "comparison" in r] == [
        (score, name, f"{W1}/0", why) for score, name in OF_SEVEN], "each once, with one reason"


def broken(arm, tseed=None):
    """The arm loses its episode of seed 3 on the first world, pair u = 4, to a programming error."""
    at = f"{W1}/3/{tseed or '-'}"

    def play(lab):
        lab.retry(lab.run(arm, fails_in=3, how="crash", tseed=tseed), "REPLAY 9.4", f"all-but:{at}", "programming-error", broke=at)
        lab.run(arm, seeds=(0, 1, 2), tseed=tseed)
    return {"swap": {(tseed or arm, W1): play}, "excused": {1: f"{arm}/{at}:programming-error"}}


def test_h2_re_scored_with_an_episode_that_an_arm_lost_to_its_own_error(shop):
    shop.play(**broken("ppo", 109))
    res = added(shop)
    for score, comparison, first, second, lowest in (
            ("lost_sale_penalty 0.5", "C2.1", (0.121887, (0.073394, 0.171053), (0.071101, 0.175837)), (0.119594, (0.069956, 0.171053), (0.066514, 0.175837)), 0.389952),
            ("lost_sale_penalty 0.5", "C2.2", (0.163764, (0.12844, 0.199761), (0.126147, 0.204545)), (0.161471, (0.125002, 0.199761), (0.12156, 0.204545)), 0.389952),
            ("terminal_value 0.5", "C2.1", (0.049735, (-0.024272, 0.124384), (-0.026699, 0.12931)), (0.047706, (-0.026699, 0.124384), (-0.031172, 0.12931)), 0.357143),
            ("terminal_value 0.5", "C2.2", (0.093639, (0.033981, 0.153941), (0.031553, 0.158867)), (0.091611, (0.031553, 0.153941), (0.02708, 0.158867)), 0.357143)):
        r = row(res.closed["rescored"], score=score, comparison=comparison)
        assert (r["estimate"], r["interval_95"], r["interval_97.5"]) == (about(first[0]), about(*first[1]), about(*first[2]))
        assert (r["estimate_own_errors"]["ppo"], r["interval_95_own_errors"]["ppo"], r["interval_97.5_own_errors"]["ppo"]) == (
            about(second[0]), about(*second[1]), about(*second[2]))
        assert (r["lowest_NS"]["ppo"], r["episodes_lost_to_own_errors"]) == (about(lowest), {"ppo": 1})
        assert row(res.tables["rescored"], score=score, comparison=comparison)["episodes_lost_to_own_errors"] == "ppo: 1"
    for score, mean, ns in ("lost_sale_penalty 0.5", 155.4375, 0.491801), ("terminal_value 0.5", 149.4375, 0.448534):
        r = row(res.closed["rescored_arms"], score=score, regime="free", arm="ppo")
        assert (r["mean_J"], r["mean_NS"], r["episodes"]) == (about(mean), about(ns), 79)


def second_estimates(res, *want):
    for score, name, first, second, lowest in want:
        r = row(res.closed["rescored"], score=score, comparison=name)
        assert (r["estimate"], r["interval_95"], r["interval_97.5"]) == (about(first[0]), about(*first[1]), about(*first[2])), (score, name)
        assert [r[f"{k}_own_errors"]["ppo"] for k in ("estimate", "interval_95", "interval_97.5")] == [about(second[0]), about(*second[1]), about(*second[2])], (score, name)
        assert (r["lowest_NS"], r["episodes_lost_to_own_errors"]) == ({"ppo": about(lowest)}, {"ppo": 1})


def test_an_own_error_is_re_scored_over_the_same_pairs(shop):
    """Both of the cases above in one: ppo's lowest NS' is over the seven pairs. On pair u = 1 it would be far from it, since D is exactly 0 there and D' 18 and 6."""
    shop.add["oracle", 1, 1] = -200
    shop.play(**broken("ppo", 109))
    second_estimates(added(shop), *(
        (LOST, "C2.1", (0.130453, (0.079128, 0.175837), (0.071101, 0.190191)), (0.127833, (0.071101, 0.175837), (0.068812, 0.190191)), 0.389952),
        (LOST, "C2.2", (0.170449, (0.134174, 0.204545), (0.126147, 0.2189)), (0.167828, (0.126147, 0.204545), (0.123858, 0.2189)), 0.389952),
        (LEFT, "C2.1", (0.062041, (-0.018204, 0.12931), (-0.026699, 0.144089)), (0.059723, (-0.025936, 0.12931), (-0.026699, 0.144089)), 0.357143),
        (LEFT, "C2.2", (0.103896, (0.040049, 0.158867), (0.031553, 0.173645)), (0.101578, (0.032316, 0.158867), (0.031553, 0.173645)), 0.357143)))


def test_under_the_fallback_an_own_error_is_re_scored_in_currency(shop):
    """Event 4047, finding 4, in S15's way: `naive`'s J' plus r times the pair's D, 260 on pair u = 4. r is 163/460 and 145/460, from seed 100 on pair u = 5."""
    shop.play(**broken("ppo", 109))
    res = added(shop, fallback=YES, fallback_words=WORDS)
    second_estimates(res, *(
        (LOST, "C2.1", (43.4375, (16, 71.5), (15.5, 73.5)), (43.02663, (15.5, 71.5), (14.606522, 73.5)), 0.354348),
        (LOST, "C2.2", (55.4375, (28, 83.5), (27.5, 85.5)), (55.02663, (27.5, 83.5), (26.606522, 85.5)), 0.354348),
        (LEFT, "C2.1", (22.4375, (-5, 50.5), (-5.5, 52.5)), (22.124457, (-5.5, 50.5), (-6.002174, 52.5)), 0.315217),
        (LEFT, "C2.2", (34.4375, (7, 62.5), (6.5, 64.5)), (34.124457, (6.5, 62.5), (5.997826, 64.5)), 0.315217)))
    r = row(res.tables["rescored"], score=LOST, comparison="C2.1")
    assert (r["unit"], r["estimate"], r["estimate_own_errors"], r["episodes_lost_to_own_errors"], r["lowest_NS"]) == ("currency", "43.4", "ppo: 43.0", "ppo: 1", "ppo: 0.354")


@pytest.mark.parametrize("price, at", [("lost_sale_penalty", {"pi_L": 0.5}), ("terminal_value", {"v_T": 0.5})])
def test_the_re_scored_profit_is_what_the_simulator_pays_in_the_other_world(price, at):
    """The simulator is the second implementation: the same actions, played where a lost sale or the stock at the end counts at once."""
    w = K.make_world(n=5, t=30, holding_rate=0.25, order_fee=0.25, disposal_rate=0.05, lost_sale_penalty=0.0, terminal_value=1.0)
    recs = [K.rollout(K.env_for(x), K.random_policy(3), 7, w["T"]).record for x in (w, w | {price: 0.5})]
    mine, theirs = (P.rebuilt(x, {k: np.asarray(rec[k]) for k in P.DAYS}) for x, rec in zip((w, w | {price: 0.5}), recs, strict=True))
    assert P.rescore(mine, **at) == pytest.approx(theirs["profit"], abs=1e-8) and P.rescore(mine, **at).sum() == pytest.approx(recs[1]["reward"].sum(), abs=1e-8)
    assert abs(recs[0]["reward"].sum() - recs[1]["reward"].sum()) > 1


@pytest.mark.parametrize("less, left, pairs", [(0, 210, 8), (0, 411, 8), (0, 420, 7), (199.5, 20, 7)])
def test_a_pair_whose_re_scored_gap_is_zero_or_less_is_listed_and_left_out(shop, less, left, pairs):
    """With 199.5 less, D as recorded is half a unit, and the reason is the re-scored one all the same."""
    shop.add["oracle", 2, 1] = -less
    shop.units["oracle", 2] = (0, left)
    shop.play()
    res = added(shop)
    assert row(res.closed["rescored"], score="terminal_value 0.5", comparison="C2.1")["pairs"] == pairs
    arms = {arm: row(res.closed["rescored_arms"], score="terminal_value 0.5", regime="free", arm=arm) for arm in ("ppo", "oracle")}
    assert arms["ppo"]["pairs"] == pairs and arms["oracle"]["mean_NS"] == about(1)
    assert row(res.closed["rescored"], score="lost_sale_penalty 0.5", comparison="C2.1")["pairs"] == 8
    assert [(r["score"], r["pair"], r["reason"]) for r in res.tables.get("rescored_pairs_left_out", []) if r.get("comparison") == "C2.1"] == (
        [] if pairs == 8 else [("terminal_value 0.5", f"{W1}/1", "D as re-scored is 0 or less")])


# --------------------------------------------------------------------------------------------------- 6. S13: the static gain
def test_the_static_gain(found):
    for group, mean, lowest, highest in ("whole store", 0.075, 0.05, 0.1), ("data", 0.066667, 0.033333, 0.1), ("weak", 0.04, 0.04, 0.04), ("edge", 0.16, 0.16, 0.16):
        r = row(found.closed["static_gain"], group=group)
        assert [r[k] for k in ("mean", "lowest", "highest")] == about(mean, lowest, highest) and r["pairs"] == 8 and len(r["mean_95"]) == 2


def static(change):
    return {("naive", W1): lambda lab: lab.run("naive", W1, change=lambda records, skus: change(skus))}


@pytest.mark.parametrize("change, says", [
    (lambda skus: skus[2].update(static_profit=None), f"naive/{W1}/2/-.*has no static_profit"),
    (lambda skus: skus[2]["static_profit"].__setitem__(0, [None, None, 98.0, 99.0, 104.5, 100.0, 99.0, None]), f"naive/{W1}/2/-.*differs.*seed"),
    (lambda skus: [line["static_profit"].__setitem__(0, [None, None, 98.0, 99.0, 104.0, None, 99.0, None]) for line in skus], f"naive/{W1}/0/-.*list price")])
def test_a_static_profit_that_is_refused(shop, change, says):
    shop.play(swap=static(change))
    with pytest.raises(R.Refused, match=says):
        added(shop)


# ------------------------------------------------------------------------------ 7. S14: C2.2 without erratic short-life products
def test_the_class_of_erratic_short_life_products():
    at = [np.flatnonzero(P.in_class(S.world("w", "test", m))).tolist() for m in (1, 3)]
    assert at == [[0], [0, 2]] and P.in_class(S.world("w", "test", 1, shelf_life=[1, 0, 5, 6, 14, 9])).tolist() == [True] + [False] * 5
    far = [[np.flatnonzero(P.in_class(S.world("w", "shift", m, shift={"factor": "f_S", "value": f}), true_life=True)).tolist() for m in (1, 3)] for f in (1.5, 2)]
    assert [len(x) + len(y) for x, y in far] == [5, 7] and far[1] == [[0, 3, 5], [0, 2, 3, 5]]


def test_the_class_counts_its_different_items(tmp_path, monkeypatch):
    """SKU 0 alone is in it, in both worlds: two combinations and one item, and with two in the place of ten one is too few."""
    monkeypatch.setattr(P, "TEN", 2)
    shop = S.Shop(tmp_path, monkeypatch, {W2: {"zero_share": [0.0] * 6}})
    shop.play()
    r = row(added(shop).tables["without_class"], comparison="C2.2")
    assert (r["combinations"], r["seeds_with_its_sign"]) == (2, "10 of 10") and "closed.json" in r["note"]


def test_the_planner_is_compared_without_the_class(found, whole):
    r = row(found.closed["without_class"], comparison="C2.2")
    assert (r["estimate"], r["interval_95"]) == (about(0.06875), about(-0.014167, 0.152917))
    assert (r["combinations"], r["of"], r["pairs"], r["all_products"]) == (3, 12, 8, about(0.151875))
    assert found.closed["without_class_by_pair"][0]["by_pair"] == about(-0.0275, -0.0175, -0.0075, 0.0025, 0.12375, 0.14125, 0.15875, 0.17625)
    by_level = {name: {(r["curve"], r["level"]): r.get("combinations") for r in rows["class_by_level"]} for name, rows in (("open", found.tables), ("closed", found.closed))}
    assert by_level == {"open": {("f_S up", 0): 3, ("f_S up", 2): None}, "closed": {("f_S up", 0): 3, ("f_S up", 1): 5, ("f_S up", 2): 7}}


HOLDS_ZERO = "Without these products, C2.2's 95% interval holds zero."


@pytest.mark.parametrize("arm, tseed, first, second, lowest, whose, numbers", [
    ("ppo", 109, (0.068437, (-0.015, 0.152917), 8), (0.067344, (-0.0175, 0.152917), 8), 0.2525, "the trained policy", "0.067 (95% interval -0.018 to 0.153)"),
    ("pto", None, (0.078214, (-0.0175, 0.15875), 7), (0.09375, (-0.0125, 0.173333), 8), 0.14, "the planner", "0.094 (95% interval -0.013 to 0.173)")])
def test_without_the_class_with_an_episode_that_an_arm_lost_to_its_own_error(shop, monkeypatch, arm, tseed, first, second, lowest, whose, numbers):
    """E39: 7.1's rule for the part of the profit outside the class. With fewer than ten items the second estimate is open in words alone (D-0419): from pto's row
    8 x 0.094 - 7 x 0.078 would be one pair's value."""
    shop.play(**broken(arm, tseed))
    res = added(shop)
    r = row(res.closed["without_class"], comparison="C2.2")
    assert (r["estimate"], r["interval_95"], r["pairs"]) == (about(first[0]), about(*first[1]), first[2])
    assert [r[k] for k in ("estimate_own_errors", "interval_95_own_errors", "pairs_own_errors", "lowest_NS")] == [
        {arm: about(second[0])}, {arm: about(*second[1])}, {arm: second[2]}, {arm: about(lowest)}]
    assert (r["interval_lies"], r["interval_lies_own_errors"]) == ("zero lies inside", {arm: "zero lies inside"})
    shown = row(res.tables["without_class"], comparison="C2.2")
    assert (shown["pairs"], shown["pairs_own_errors"], shown["interval_lies_own_errors"]) == (first[2], f"{arm}: {second[2]}", f"{arm}: zero lies inside")
    assert not {"estimate_own_errors", "interval_95_own_errors", "lowest_NS"} & shown.keys() and ERRORS_IN_WORDS in shown["note"] and "0.2525" not in opens(res)
    front = f"With the one episode that {whose} lost to its own errors scored at its lowest result, "
    sentences = said(res, "S14 C2.2")
    assert len(sentences) == 3 and sentences[1:] == [HOLDS_ZERO, f"{front}that interval holds zero."]
    assert {k: v for k, v in of_sentences(res).items() if k.startswith("S14.C2.2.")} == {f"S14.C2.2.results.{i}.of.3": x for i, x in enumerate(sentences, 1)}
    copy, = said(added(shop, first=True), "S14 C2.2")
    assert "C2.2's difference is not given here (95% interval not given here) instead of" in copy and copy.endswith(NOT_GIVEN), "the copy for a first closing note"
    monkeypatch.setattr(P, "TEN", 2)  # the class has two items, and five are outside it
    assert said(added(shop), "S14 C2.2")[1:] == [f"{front}it is {numbers}."]


@pytest.mark.parametrize("more, figures, says, lies, ends", [
    (2.9, "0.083 (95% interval 0.000 to 0.167) instead of 0.166", "lies above zero", "above zero", (0.000333, 0.167417)),
    (2.8, "0.083 (95% interval 0.000 to 0.167) instead of 0.166", "holds zero", "zero lies inside", (-0.000167, 0.166917)),
    (-50, "-0.181 (95% interval -0.264 to -0.097) instead of -0.098", "lies below zero", "below zero", (-0.264167, -0.097083))])
def test_two_intervals_that_print_alike_say_on_which_side_of_zero_they_lie(shop, more, figures, says, lies, ends):
    """Event 4047, finding 3: `ppo` earns so much more on SKU 1 in W1, and twice as much in W2."""
    shop.add |= {("ppo", u, 1): more * (1 if u <= 4 else 2) for u in range(1, 9)}
    shop.play()
    res = added(shop)
    fixed, beside = said(res, "S14 C2.2")
    assert f"Without them, C2.2's difference is {figures}." in fixed and beside == f"Without these products, C2.2's 95% interval {says}."
    shown, full = (row(x["without_class"], comparison="C2.2") for x in (res.tables, res.closed))
    assert shown["interval_lies"] == lies == res.claims["without_class.C2.2.interval_lies"] and full["interval_95"] == about(*ends)


@pytest.mark.parametrize("worlds, less, n, figures", [
    ({W2: {"shelf_life": [6, 0, 5, 6, 14, 9], "zero_share": [0.0] * 6}}, {}, 1, (8, 0.089375, (-0.014167, 0.19375))),
    pytest.param({W2: {"shelf_life": [3, 5, 5, 5, 4, 2], "dispersion": [0.5, 0.4, 0.3, 0.3, 0.2, 0.2], "zero_share": [0.0] * 6}}, {}, 7, (8, -0.00625, (-0.015, 0.000833)),
                 marks=[pytest.mark.filterwarnings(f"ignore:{x}") for x in ("Mean of empty slice", "invalid value")]),  # an episode's price changes on no item, which S14 does not read
    ({}, {("oracle", 1, 5): -250, ("oracle", 5, 5): -450}, 3, (6, 0.075625, (-0.0175, 0.17625)))], ids=["the class in one store", "the rest in one store", "six pairs"])
def test_without_the_class_the_row_is_held_back_as_a_whole(tmp_path, monkeypatch, worlds, less, n, figures):
    """D-0419 (2) and D-0437. What the class adds follows from C2.2 and this row, and there it would be a figure on one store's pairs. On six pairs both ends are one
    pair's value. The fixed sentence stands but for its two figures, and no word on zero follows it."""
    shop = S.Shop(tmp_path, monkeypatch, worlds)
    shop.add |= less
    shop.play()
    res = added(shop)
    full, shown = (row(x["without_class"], comparison="C2.2") for x in (res.closed, res.tables))
    assert (full["combinations"], full["pairs"], full["estimate"], full["interval_95"]) == (n, figures[0], about(figures[1]), about(*figures[2]))
    assert shown == {"comparison": "C2.2", "pairs": figures[0], "note": ONE_STORE} and not any(k.startswith("without_class") for k in res.claims)
    sentence, = said(res, "S14 C2.2")
    assert f"They were {n} of the 12 product-and-world combinations" in sentence and sentence.endswith(NOT_GIVEN)
    assert "Without them, C2.2's difference is not given here (95% interval not given here) instead of 0.1" in sentence
    assert f"C2.2's difference is {figures[1]:.3f}" in row(res.closed["sentences"], place="S14 C2.2")["text"]
    monkeypatch.setattr(P, "TEN", 1)
    assert row(added(shop).tables["without_class"], comparison="C2.2")["estimate"] == f"{figures[1]:.3f}", "with items enough it is open, whatever its pairs are"


FOURTEEN = (
    "We compared pto with the exact optimum on 20 single-product cases that the reviewer set after its code was final, with the true demand parameters given. It missed the standard fixed "
    "beforehand, a mean of at least 0.97 and at least 0.95 of the optimum in every case. The mean over the 19 cases worth stocking was {}, but three fell short, at {}, {} and {}. They are the only "
    "three with both very erratic demand (dispersion 0.5 or less) and a shelf life of five days or less. We noticed this pattern after the run, and we do not know its cause. On such products, "
    "part of any lead of ppo over pto may be the planner's own shortfall and not something that training added. They were 3 of the 12 product-and-world combinations in the test worlds. Without "
    "them, C2.2's difference is 0.069 (95% interval -0.014 to 0.153) instead of 0.152. This weakness leans towards our claim: it can make a lead look larger, and it cannot explain a tie or a loss.")
LEAD_TIME = (
    "At a lead time of two days, pto earned 0.870 of the optimum on an erratic product with a four-day life. On the two other cases with longer leads, a ten-day life at three days and a "
    "non-perishable at four, it earned 0.970 and 0.990. For erratic short-life products pto's curve may therefore lie too low, which leans towards the trained policy.")
SHORTER = (
    "Shorter lives bring more products into the class on which pto missed its standard: {} of the 12 product-and-world combinations at the outermost level by their true life, against {} without "
    "shift. For them pto's curve may lie too low, which leans towards the trained policy.")
CAN_BRING = (  # the integrity-auditor's words, event 4569
    "Shorter lives can bring more products into the class on which pto missed its standard. Without shift it has {} of the 12 product-and-world combinations. How many it has at the outermost level "
    "is not given, because the class then has fewer than five products. For them pto's curve may lie too low, which leans towards the trained policy.")
FEW_THERE = ("held back: at this level the class has fewer than five products, and the number without shift would be a count inside it; the number is in "
             "blobs/closed.json")


def test_the_sentences_beside_c22_and_beside_two_curves_against_the_planner(found):
    assert said(found, "S14 C2.2") == [FOURTEEN.format("0.981", "0.910", "0.890", "0.870"), HOLDS_ZERO]
    assert said(found, "S14 H4 pto d_L up") == [LEAD_TIME] and said(found, "S14 H4 pto f_S up") == [CAN_BRING.format(3)]


FEWER = {W1: {"dispersion": [0.5, 0.4, 0.51, 3.0, 3.0, 3.0]}, W2: {"dispersion": [0.5, 0.4, 2.0, 3.0, 3.0, 3.0]}}
IN_THE_CLASS = {  # what differs from section 1's worlds; the class at f_S = 2: its different items; the combinations without a shift and there
    "four items": ({}, 4, 3, 7),
    "two items, as without a shift": (FEWER, 2, 3, 3),
    "one item": (FEWER | {W2: {"dispersion": [0.5, 0.4, 3.0, 3.0, 3.0, 3.0], "zero_share": [0.0] * 6}}, 1, 2, 2),
    "five items": ({W1: {"dispersion": [0.5, 0.4, 0.51, 0.3, 0.3, 0.2], "shelf_life": [3, 0, 5, 6, 10, 9]},
                    W2: {"dispersion": [0.5, 0.4, 2.0, 0.3, 0.3, 0.2], "shelf_life": [3, 0, 5, 6, 10, 9]}}, 5, 3, 9),
    "five items, as without a shift": (FEWER | {W2: {"dispersion": [0.5, 0.4, 2.0, 0.3, 0.2, 3.0], "shelf_life": [3, 5, 5, 5, 5, 9]}}, 5, 6, 6),
    "no item": ({w: {"dispersion": [3.0] * 6, "zero_share": [0.0] * 6} for w in (W1, W2)}, 0, 0, 0)}


@pytest.mark.parametrize("worlds, items, n, n_J", IN_THE_CLASS.values(), ids=IN_THE_CLASS)
def test_the_number_at_the_outermost_level_is_held_back_where_the_class_has_one_to_four_items(tmp_path, monkeypatch, worlds, items, n, n_J):
    """Event 4569, D-0501. The number without a shift stands always, and whether the other one differs from it decides nothing. The copy has the same."""
    far = [P.in_class(S.world("w", "shift", m, shift={"factor": "f_S", "value": 2}, **worlds.get(w, {})), true_life=True) for w, m in ((W1, 1), (W2, 3))]
    assert (np.any(far, axis=0).sum(), np.sum(far)) == (items, n_J)
    shop, few, place = S.Shop(tmp_path, monkeypatch, worlds), 0 < items < 5, "S14 H4 pto f_S up"
    shop.play(study={"f_S": (1.5, 2)})
    for first in False, True:
        res = added(shop, ("H2", "H4"), first=first)
        note = f"only the number{' without shift is' if few else 's without shift and at the outermost level are'} open; the others are in blobs/closed.json"
        assert res.tables["class_by_level"] == [{"curve": "f_S up", "level": 0, "combinations": n, "note": note}, {"curve": "f_S up", "level": 2, **(
            {"note": FEW_THERE} if few else {"combinations": n_J, "note": note})}]
        assert [r["combinations"] for r in res.closed["class_by_level"]][::2] == [n, n_J]
        assert {k: v for k, v in res.claims.items() if k.startswith("class_by_level")} == {
            f"class_by_level.f_S.up.{j}.combinations": str(x) for j, x in ((0, n), (2, n_J)) if j == 0 or not few}
        assert said(res, place) == [CAN_BRING.format(n) if few else SHORTER.format(n_J, n)]
        assert [r["text"] for r in res.closed["sentences"] if r["place"] == place] == [SHORTER.format(n_J, n)] * few


def test_the_open_files_do_not_tell_whether_shorter_lives_added_to_a_small_class(tmp_path):
    """Event 4569: with three combinations without a shift, seven at the outermost level in one campaign and three in the other. The copy tells nothing either."""
    res = []
    for name in "four items", "two items, as without a shift":
        with pytest.MonkeyPatch.context() as patch:
            shop = S.Shop(tmp_path / str(len(res)), patch, IN_THE_CLASS[name][0])
            shop.play(study={"d_L": (2, 4), "f_S": (1.5, 2)})
            res.append([added(shop, ("H2", "H4"), first=first) for first in (False, True)])
    assert [opens(x) for x in res[0]] == [opens(x) for x in res[1]]
    assert [row(x.closed["class_by_level"], level=2)["combinations"] for of in res for x in of] == [7, 7, 3, 3]


def test_the_figures_of_the_twenty_cases_come_from_the_official_run(whole):
    c = whole.checked()
    used = set()
    assert P.cases(c, used) == {"mean": about(18.63 / 19), 1: 0.91, 2: 0.89, 18: 0.87, 19: 0.97, 20: 0.99} and used == {c.log.config["pto_cases"]}


def case(n, **new):
    return lambda rows: [r | new if r["case"] == n and "ratio" in r else r for r in rows]


@pytest.mark.parametrize("change, says", [
    (lambda rows: [r for r in rows if r["case"] != 7], "20 cases"), (case(5, ratio=None), "19 cases"), (case(5, ratio=0.94), "0.95.*5"), (case(1, ratio=0.96), "0.95"),
    (lambda rows: rows + rows[-1:], "20 cases")])
def test_twenty_cases_that_the_sentence_does_not_describe_are_refused(whole, change, says):
    run = whole.repeat("rows.jsonl", S.shelf(change(S.twenty())))
    with pytest.raises(R.Refused, match=f"{run}.*{says}"):
        added(whole, ("H2",), pto_cases=run)


def test_a_case_at_the_standard_itself_is_not_short_of_it(whole):
    run = whole.repeat("rows.jsonl", S.shelf(case(5, ratio=0.95)(S.twenty())))
    assert "three fell short, at 0.910, 0.890 and 0.870." in said(added(whole, ("H2",), pto_cases=run), "S14 C2.2")[0]


def test_a_decision_in_the_place_of_the_official_runs(whole):
    res = added(whole, ("H2", "H4"), pto_cases=YES, exact_pricing_share=YES)
    there = "the value recorded in docs/reviews/task-T3.2__prof-or__r2.md"
    assert said(res, "S14 C2.2") == [FOURTEEN.format(*[there] * 4), HOLDS_ZERO] and said(res, "S14 H4 pto d_L up") == [f"not available ({YES})"]
    assert res.tables["exact_pricing_share"][0]["mean"] == f"not available ({YES})" and said(res, "S11 exact pricing share") == [f"not available ({YES})"]


@pytest.mark.parametrize("key, name", [("pto_cases", "rows.jsonl"), ("exact_pricing_share", "quality.json")])
def test_what_both_readers_refuse(whole, key, name):
    text = {"rows.jsonl": S.shelf(S.twenty()), "quality.json": json.dumps(S.quality())}[name]
    failed, moved, another = whole.repeat(name, text, exit=1), whole.repeat(name, text), whole.repeat("other.json", "[]")
    (whole.lab.runs / moved / name).write_text(text + "\n")
    for run, says in ((None, key), ("R-20270301-000000-000000", "no official run"), ("D-9999", "D-9999"), (failed, "did not end ok"), (moved, "recorded hash"), (another, name)):
        with pytest.raises(R.Refused, match=says):
            added(whole, ("H2",), **{key: run})


# ------------------------------------------------------------------------------------------------ 8. what D is made of (5.4)
KINDS = {"exact": (0.416667, 0.533333, 0.4625), "restricted": (0.166667, 0.1, 0.1), "age-blind": (0.083333, 0.066667, 0.1), "base-stock": (0, 0, 0),
         "age-aware": (0.333333, 0.3, 0.3375)}
PARTS = {"s_loss": (0.2, 0.225), "naive's losses alone": (0.033333, 0.0375), "s_3": (0.8, 0.775), "short": (0.366667, 0.4125), "medium": (0.166667, 0.1875),
         "non_perishable": (0.466667, 0.4)}


@pytest.mark.parametrize("on", LISTS)
def test_the_gap_by_kind_of_plan_and_by_item(found, on):
    kinds = {r["kind"]: (r["share_of_items"], r["share_of_gap"], r["mean_of_pairs"]) for r in found.closed["gap_by_kind"] if r["on"] == on}
    assert kinds == {k: about(*v) for k, v in KINDS.items()}, "and no row for the two order-up-to kinds together: the lead time is one day"
    assert {r["part"]: (r["share_of_gap"], r["mean_of_pairs"]) for r in found.closed["gap_by_item"] if r["on"] == on} == {k: about(*v) for k, v in PARTS.items()}
    whole = row(found.tables["gap"], on=on)
    assert (whole["sum_of_D"], whole["pairs"], whole["pairs_left_out"], whole["planned_again"]) == ("2400.0", 8, 0, 4)
    assert (found.closed["gap_by_kind"][0]["items"], row(found.closed["markdown_zero"], on=on)["plans"], row(found.closed["markdown_zero"], on=on)["of"]) == (3, 8, 16)


def test_the_two_order_up_to_kinds_together_where_every_lead_time_is_above_one_day(tmp_path, monkeypatch):
    shop = S.Shop(tmp_path, monkeypatch, {w: {"lead_time": [2] * 6} for w in (W1, W2)})
    shop.play()
    r, theirs = (row(added(shop).closed[name], on="test pairs", kind="age-aware and base-stock") for name in ("gap_by_kind", "plans_of_oracle_list"))
    assert [r[k] for k in ("share_of_items", "share_of_gap", "mean_of_pairs")] == about(*KINDS["age-aware"]) and (theirs["share_of_items"], theirs["items"]) == (0, 0)


def test_the_mean_of_the_pairs_own_shares_is_in_words_for_a_small_group(found):
    """D-0437. With `D` by pair, 200 and 400, the share and the mean of `exact` give its gap in each store: 202 and 1077, in truth 200 and 1080."""
    says = {"exact": "below the share", "restricted": "at the share", "age-blind": "above the share", "base-stock": "at the share", "age-aware": "above the share"}
    assert {r["kind"]: r["mean_of_pairs_lies"] for r in found.closed["gap_by_kind"] if r["on"] == "test pairs"} == says
    rows = {r["kind"]: r for r in found.tables["gap_by_kind"] if r["on"] == "test pairs" and r["note"][:4] != "held"}
    assert {k: (r["mean_of_pairs_lies"], r["pairs"], "mean_of_pairs" in r) for k, r in rows.items()} == {
        "exact": (says["exact"], 8, False), "age-aware": (says["age-aware"], 8, False), "base-stock": (says["base-stock"], 0, True)}
    parts = {r["part"]: r for r in found.tables["gap_by_item"] if r["on"] == "test pairs" and r["note"][:4] != "held"}
    assert {k: (r["mean_of_pairs_lies"], r["pairs"], "mean_of_pairs" in r) for k, r in parts.items()} == {"s_loss": ("above the share", 8, False), "s_3": ("below the share", 8, False)}
    assert found.claims["gap_by_kind.test.pairs.exact.mean_of_pairs_lies"] == "below the share" and "gap_by_kind.test.pairs.exact.mean_of_pairs" not in found.claims
    assert [P.beside_the_share(x, 0.3) for x in (0.3 + 1e-13, 0.3 - 1e-13, 0.3001, 0.2999)] == ["at the share", "at the share", "above the share", "below the share"]


def test_a_part_of_the_gap_on_the_pairs_of_one_store_is_held_back(shop):
    """D-0419 (2). `naive` and `oracle` earn 15 more on SKU 0 in W2, so `naive` loses money in W1 alone. `s_3` rests on both stores and stands."""
    shop.add |= {(arm, u, 0): 15 for arm in ("naive", "oracle", "bound") for u in range(5, 9)}
    shop.play()
    res = added(shop)
    full, shown = (row(x["gap_by_item"], on="test pairs", part="s_loss") for x in (res.closed, res.tables))
    assert (full["share_of_gap"], full["mean_of_pairs"], full["pairs"]) == (about(0.1), about(0.15), 4)
    assert shown == {"on": "test pairs", "part": "s_loss", "items": 1, "pairs": 4, "note": ONE_STORE} and row(res.tables["gap_by_item"], part="s_3")["share_of_gap"] == "0.800"
    assert said(res, "5.4 items") == [ITEMS.replace("20.0%", "a part") + NOT_GIVEN]
    assert res.groups["gap_by_item, test pairs"]["s_loss"] == {"items": 1, "open": False}


def test_the_sentence_on_the_kinds_where_its_row_is_held_back(shop):
    """The planner plays the age-aware rule in W1 alone. With `age-blind` there too the closed kinds have one store between them, so the smallest open one is closed."""
    shop.plans["oracle", W2] = tuple("restricted" if p.startswith("age-aware") else p for p in S.KINDS[3])
    shop.play()
    res = added(shop)
    aware = row(res.closed["gap_by_kind"], kind="age-aware")
    assert (aware["share_of_items"], aware["share_of_gap"], aware["pairs"]) == (about(8 / 48), about(0.15), 4)
    assert {r["kind"]: r["note"] == ONE_STORE for r in res.tables["gap_by_kind"]} == {"exact": True, "restricted": False, "age-blind": True, "base-stock": False, "age-aware": True}
    assert said(res, "5.4 kinds") == [KIND.replace("33.3%", "some").replace("30.0%", "a part") + NOT_GIVEN]


def test_oracle_lists_plans_follow_its_own_items(shop):
    """D-0419 (4), event 4054, finding 3. The planner plays no age-blind plan, and oracle-list plays one on SKU 5 alone, on 8 of 48 SKU-pairs."""
    shop.plans |= {("oracle", W1): tuple("restricted" if p == "age-blind-3" else p for p in S.KINDS[1])} | dict.fromkeys((("oracle-list", w) for w in (W1, W2)), (*["exact"] * 5, "age-blind-3"))
    shop.play()
    now, copy = added(shop), added(shop, first=True)
    planners, own = (row(now.tables[name], on="test pairs", kind="age-blind") for name in ("gap_by_kind", "plans_of_oracle_list"))
    assert (planners["items"], planners["share_of_items"], planners["note"]) == (0, "0.000", "") and not any("oracle_list" in k for r in now.closed["gap_by_kind"] for k in r)
    assert (own["items"], own["pairs"], own["share_of_items"]) == (1, 8, "0.167") and own["note"].startswith("rounded")
    held = {"on": "test pairs", "kind": "age-blind", "items": 1, "note": TOO_FEW}
    assert row(copy.tables["plans_of_oracle_list"], kind="age-blind") == held and row(copy.closed["plans_of_oracle_list"], kind="age-blind")["share_of_items"] == about(8 / 48)
    assert not any(k.startswith("plans_of_oracle_list.test.pairs.age-blind") for k in copy.claims) and now.claims["plans_of_oracle_list.test.pairs.age-blind.share_of_items"] == "0.167"
    assert now.groups["plans_of_oracle_list, test pairs"]["age-blind"] == {"items": 1, "open": True} and not copy.groups["plans_of_oracle_list, test pairs"]["age-blind"]["open"]


def test_the_lists_stand_without_oracle_list_too(whole):
    """The first runs of the pilot are the references' alone (10.1), and analysis/pilot.py calls lists() on them."""
    c, res = whole.checked(), A.Results()
    items = {k: of for k, of in P.by_item(c, set()).items() if k[0] != "oracle-list"}
    P.lists(P.Page(res), c, items, P.TEST, [(w, s) for w in (W1, W2) for s in C.SEEDS], 8)
    assert row(res.closed["gap_by_kind"], kind="age-aware")["share_of_gap"] == about(KINDS["age-aware"][1]) and "plans_of_oracle_list" not in res.closed


def test_oracle_lists_plans_are_given_where_it_plays(found):
    """No shifted world: its plans are on the test pairs and on the pilot's alone."""
    assert {r["on"] for r in found.closed["plans_of_oracle_list"]} == {*LISTS}


AS_A_KIND = "held back under this name: these are the SKU-pairs that were planned as {}, whose share stands in the table by kind of plan"


@pytest.mark.parametrize("plan, second, says", [("exact", S.AWARE.format(0), AS_A_KIND.format("exact")), ("age-blind-3", S.AWARE.format(0), AS_A_KIND.format("age-blind")),
                                                ("exact", "restricted", TOO_FEW)])
def test_a_class_with_the_items_of_one_kind_of_plan(shop, monkeypatch, plan, second, says):
    """D-0419 (6), E59. One kind on SKU 1 alone, the one that does not spoil. If the age-aware plan on SKU 0 is played in W1 alone, that kind is held back with it."""
    monkeypatch.setattr(S, "KINDS", {1: (S.AWARE.format(0), plan, *["restricted"] * 4), 3: (second, plan, *["restricted"] * 4)})
    shop.play()
    now, copy = added(shop), added(shop, first=True)
    assert (row(now.tables["gap_by_kind"], kind=plan.removesuffix("-3"))["note"] == ONE_STORE) == (says == TOO_FEW)
    assert {p: row(now.tables["gap_by_item"], part=p) for p in ("short", "medium", "non_perishable")} == {
        p: {"on": "test pairs", "part": p, "items": n, "note": note} for p, n, note in (("short", 3, TOO_FEW), ("medium", 2, TOO_FEW), ("non_perishable", 1, says))}
    assert row(copy.tables["gap_by_item"], part="non_perishable")["note"] == TOO_FEW


def test_the_three_items_are_the_same_on_every_pair():
    got = P.second_list(np.array([[10, 8, 6, 1, 0], [1, 2, 3, 7, 12]], float), np.zeros((2, 5)), np.full((2, 5), "short"))["s_3"]
    assert (got["share_of_gap"], got["mean_of_pairs"], got["items"]) == (about(0.66), about(0.66), {0, 1, 4})


@pytest.mark.parametrize("seed", range(20))
def test_the_kinds_against_another_authors_code(seed):
    """experiments/t33_report.py's kind_shares, on constructed rows drawn at random."""
    rng = np.random.default_rng(seed)
    naive, gap = rng.normal(0, 20, (6, 9)), rng.normal(6, 15, (6, 9))
    plans = rng.choice(["exact", "restricted", "age-blind-3", "base-stock-7", S.AWARE.format(0), S.AWARE.format(1)], (6, 9))
    theirs, out = t33_report.kind_shares([[{"J_oracle": n + g, "J_naive": n, "method": m} for n, g, m in zip(*x, strict=True)] for x in zip(naive, gap, plans, strict=True)])
    kept = gap.sum(1) > 0
    mine = P.kinds(gap[kept], plans[kept], together=True)
    assert np.flatnonzero(~kept).tolist() == out
    for kind, want in theirs.items():
        if kind != "age-aware with markdown step 0":
            got = mine["age-aware and base-stock" if kind.startswith("rules") else kind]
            assert (got["share_of_items"], got["share_of_gap"], got["mean_of_pairs"]) == pytest.approx((want["share_of_skus"], want["share_of_gap"], want["mean_pair_share"]))
    assert P.markdown_zero(plans[kept]) == (theirs["age-aware with markdown step 0"]["skus"], int(np.char.startswith(plans[kept], "age-aware").sum()))


@pytest.mark.parametrize("arm, name", [("oracle", "age-old-3"), ("oracle-list", "age-old-3"), ("oracle", "exactly")])
def test_a_kind_of_plan_that_4_5_does_not_have_is_refused(shop, arm, name):
    shop.play(swap=changed(arm, lambda r, line: line["reference_report"]["skus"][1].update(method=name)))
    with pytest.raises(R.Refused) as stop:
        added(shop)
    assert str(stop.value) == f"{arm}/{W1}/2/-: a plan of its report is none of the planner's kinds of plan (4.5)", "and not the plan's own name (event 4054)"


@pytest.mark.parametrize("less", [250, 200])
def test_the_pairs_left_out_of_both_lists_are_listed(shop, less):
    """5.4: each with its reason, on the test pairs and on the pilot's. D is -50 or exactly 0."""
    shop.add["oracle", 2, 5] = -less
    shop.play(pilot=True)
    res = added(shop)
    assert [(r["on"], r["pair"], r["reason"]) for r in res.tables["gap_pairs_left_out"]] == [
        ("test pairs", f"{W1}/1", "D is 0 or less"), ("development worlds", f"{S.D1}/1001", "D is 0 or less")]
    assert [(r["sum_of_D"], r["pairs"], r["pairs_left_out"]) for r in res.tables["gap"]] == [("2200.0", 7, 1)] * 2
    assert [r["pairs"] for r in res.closed["plans_of_oracle_list"] if r["kind"] == "exact"] == [7, 7]
    assert len(res.tables["gap_over_profit"]) == 14 and not {f"{W1}/1", f"{S.D1}/1001"} & {r["pair"] for r in res.tables["gap_over_profit"]}


@pytest.mark.parametrize("arm, config, total", [("naive", {}, "2200.0"), ("oracle", {}, "2200.0"), ("hindsight", {"fallback": YES}, "2620.0")])
def test_a_pair_that_an_anchor_lost_is_listed_with_the_anchors_name(shop, arm, config, total):
    shop.play(**broken(arm))
    res = added(shop, **config, **({"fallback_words": WORDS} if config else {}))
    assert [(r["on"], r["pair"], r["reason"]) for r in res.tables["gap_pairs_left_out"]] == [("test pairs", f"{W1}/3", f"no episode of {arm}")]
    assert row(res.tables["gap"], on="test pairs")["sum_of_D"] == total and row(res.tables["gap"], on="test pairs")["pairs"] == 7


def test_a_pair_that_both_anchors_lost_is_listed_once_for_each(shop):
    lost = [broken(arm) for arm in ("naive", "oracle")]
    shop.play(swap=lost[0]["swap"] | lost[1]["swap"], excused={1: ",".join(x["excused"][1] for x in lost)})
    res = added(shop)
    assert [(r["pair"], r["reason"]) for r in res.tables["gap_pairs_left_out"]] == [(f"{W1}/3", "no episode of naive"), (f"{W1}/3", "no episode of oracle")]
    assert [row(res.tables["gap"], on="test pairs")[k] for k in ("sum_of_D", "pairs", "pairs_left_out")] == ["2200.0", 7, 1]


def test_the_row_of_a_level_says_where_its_left_out_pairs_are(found):
    says = {r["on"]: r["note"] for r in found.tables["gap"]}
    assert {on for on, note in says.items() if note == "the pairs left out are those of this curve against the heuristic, in the table pairs_left_out"} == {
        f"{key}, level {j}" for key in ("d_L up", "f_S up") for j in range(3)}


LEVELS = {0: ("2400.0", 0.3, 0, None, 0.2, 0.8), 1: ("2720.0", 0.264706, 0.647059, (0.666667, 0.911765, 0.903409), 0.176471, 0.823529),
          2: ("3040.0", 0.236842, 0.684211, (0.666667, 0.921053, 0.915179), 0.157895, 0.842105)}


def test_the_gap_at_every_level_of_a_curve(found):
    for level, (total, aware, stock, both, loss, three) in LEVELS.items():
        on = f"d_L up, level {level}"
        kinds = {r["kind"]: r for r in found.closed["gap_by_kind"] if r["on"] == on}
        assert row(found.tables["gap"], on=on)["sum_of_D"] == total
        assert (kinds["age-aware"]["share_of_gap"], kinds["base-stock"]["share_of_gap"]) == (about(aware), about(stock))
        assert ("age-aware and base-stock" in kinds) == (both is not None)
        if both:
            assert [kinds["age-aware and base-stock"][k] for k in ("share_of_items", "share_of_gap", "mean_of_pairs")] == about(*both)
        assert [row(found.closed["gap_by_item"], on=on, part=p)["share_of_gap"] for p in ("s_loss", "s_3")] == about(loss, three)
    assert said(found, "8.4 d_L up") == ["Where the shares by kind of plan change along the levels, part of a change in D can be the planner's and not the shift's."]
    assert not said(found, "8.4 f_S up"), "the kinds do not change along f_S"


def test_the_kinds_are_compared_sku_pair_by_sku_pair(shop):
    """8.4, event 4047. At f_S = 1.5 the planner takes `restricted` for SKU 1 of W1 and `exact` for SKU 2: each kind keeps its 20 and 8 of the 48 SKU-pairs."""
    aware, _, _, *rest = S.KINDS[1]
    shop.plans["oracle", f"{W1}.f_S.up1"] = (aware, "restricted", "exact", *rest)
    shop.play(study={"f_S": (1.5, 2)})
    res = added(shop, ("H2", "H4"))
    for level, exact, restricted in (0, 0.533333, 0.1), (1, 0.5, 0.133333), (2, 0.533333, 0.1):
        rows = {r["kind"]: r for r in res.closed["gap_by_kind"] if r["on"] == f"f_S up, level {level}"}
        assert [rows[k]["share_of_items"] for k in ("exact", "restricted")] == about(20 / 48, 8 / 48) and [rows[k]["share_of_gap"] for k in ("exact", "restricted")] == about(exact, restricted)
    assert said(res, "8.4 f_S up") == [P.SAYS["8.4"]]


def test_a_pair_that_a_curve_lost_is_out_of_the_gap_at_every_level(shop):
    lost = {}

    def later(lab, arm, name, k):
        if (arm, name) != ("heuristic", f"{W1}.d_L.up2"):
            return False
        more = {"campaign": "shift-v1", "declared": "shift", "family": "shift"}
        lab.retry(lab.run(arm, name, fails_in=2, **more))
        lab.retry(lab.run(arm, name, fails_in=2, **more), plays=f"all-but:{name}/2/-", decision=lab.leave_out(f"heuristic/{name}/2/-"))
        lab.run(arm, name, seeds=(0, 1, 3), **more)
        return lost.setdefault("yes", True)
    shop.play(study={"d_L": (2, 4)}, later=later, excused={4: f"heuristic/{W1}.d_L.up2/2/-:machine-lost"})
    res = added(shop, ("H2", "H4"))
    for level, total, aware in (0, "2200.0", 0.286364), (1, "2480.0", 0.254032), (2, "2760.0", 0.228261):
        assert row(res.tables["gap"], on=f"d_L up, level {level}")["sum_of_D"] == total
        assert row(res.closed["gap_by_kind"], on=f"d_L up, level {level}", kind="age-aware")["share_of_gap"] == about(aware)


def references_earn(shop, monkeypatch, moved):
    """moved: {(the end of a shifted world's name, SKU): what the planner, its bound and hindsight earn more there on each pair}."""
    real = shop.by_sku

    def by_sku(arm, r):
        u, j, v = real(arm, r)
        for (end, sku), more in moved.items():
            v[sku] += more if arm in ("oracle", "bound", "hindsight") and r["world_id"].endswith(end) else 0
        return u, j, v
    monkeypatch.setattr(shop, "by_sku", by_sku)


def with_longer_lives(shop, play):
    """Beside the study's f_S up a level down, f_S = 0.8, with all its episodes."""
    arms, down = [*((a, None) for a in S.FIVE), *(("ppo", k) for k in C.PPO)], [(w, f"{w}.f_S.down1") for w in (W1, W2)]

    def listed(lab):
        for w, name in down:
            shop.file(name, "shift", shop.first[w][0], base_world_id=w, shift={"factor": "f_S", "value": 0.8})
            for arm, k in arms:
                lab.line(4, arm, name, C.SEEDS, campaign="shift-v1", tseed=k, family="shift", base_world_id=w, shift_family="f_S", shift_level=0.8)
        the_list(lab, "both_ways.jsonl", 4)
        lab.cut("f_S up", "f_S down")
        lab.config["counts"]["levels"][0]["f_S down"] = 1

    def later(lab, *of):
        for arm, k in arms if down else ():
            for _, name in down:
                lab.run(arm, name, C.SEEDS, campaign="shift-v1", declared="shift", family="shift", tseed=k)
        down.clear()
        return play["later"](lab, *of)
    shop.play(**play | {"listed": listed, "later": later})


def shares_of(tables, on):
    """{a kind or a part: its row} of both lists, without the empty ones."""
    return {r[c]: r for name, c in (("gap_by_kind", "kind"), ("gap_by_item", "part")) for r in tables[name] if r["on"] == on and r["items"]}


NOT_NAMED = {"naive's losses alone", "short", "medium", "non_perishable"}  # Q-042 lets none of these out
LONGER = {(0, 0): {"exact": "0.777", "age-aware": "0.107", "restricted": "0.117", "s_loss": "0.194", "s_3": "0.777"},
          (1, 0): {"exact": "0.583", "age-aware": "0.301", "restricted": "0.117", "s_loss": "0.194", "s_3": "0.777"},
          (1, 1): {"exact": "0.584", "age-aware": "0.300", "restricted": "0.116", "s_loss": "0.194", "s_3": "0.777"}}


@pytest.mark.parametrize("life, near", LONGER, ids=["none of the three spoils", "one lives a day in both directions", "one of the three moves a little"])
def test_the_levels_of_a_curve_that_lost_a_pair_are_held_against_the_test_pairs(tmp_path, monkeypatch, life, near):
    """Event 5073, finding 1. `s_3` is SKUs 0, 1 and 5. SKUs 1 and 5 never spoil, and SKU 0 never does or lives one day, which f_S = 0.8, 1.25 and 1.5 leave at one.
    The planner earns 3 more a level on SKUs 2 to 4 with longer lives and 3 less with shorter ones, whose curve lost pair u = 3. From the shares and the sums of D
    1920 - 1780 = 140 would be the gap of the three on that pair. THE STRICTER READING: the same where one of them moves by 1 a level, which gives 147 and 154 (D-0437
    makes no difference between what follows and what nearly follows)."""
    shop = S.Shop(tmp_path, monkeypatch, {w: {"shelf_life": [life, 0, 5, 6, 14, 0]} for w in (W1, W2)})
    shop.plans |= {("oracle", u): (S.AWARE.format(1) if life else "exact", "exact", "restricted", S.AWARE.format(0), "restricted", "exact") for u in range(1, 9)}
    references_earn(shop, monkeypatch, {(f".f_S.{way}", sku): by * (near / 3 if sku == 5 else 1) for way, by in (("down1", 3), ("up1", -3), ("up2", -6)) for sku in (2, 3, 4, 5)
                                        if sku != 5 or near})
    with_longer_lives(shop, {"study": {"f_S": (1.25, 1.5)}} | a_curve_that_lost(f"{W1}.f_S.up2"))
    res = added(shop, ("H2", "H4"))
    whole, longer = shares_of(res.tables, "test pairs"), shares_of(res.tables, "f_S down, level 1")
    assert (whole["s_3"]["share_of_gap"], whole["s_loss"]["share_of_gap"], whole["restricted"]["share_of_gap"]) == ("0.800", "0.200", "0.100")
    assert {k: r["share_of_gap"] for k, r in longer.items() if k not in NOT_NAMED} == LONGER[life, near], "a curve that lost no pair stands"
    for level, total, three in (1, 2137 - 7 * near, 1780 - 7 * near), (2, 2074 - 14 * near, 1780 - 14 * near):
        on = f"f_S up, level {level}"
        shown, full = shares_of(res.tables, on), shares_of(res.closed, on)
        assert row(res.tables["gap"], on=on)["sum_of_D"] == f"{total}.0" and full["s_3"]["share_of_gap"] == about(three / total)
        assert {k: (r["pairs"], r["note"]) for k, r in shown.items() if k not in NOT_NAMED} == dict.fromkeys(LONGER[life, near], (7, ONE_STORE)) and "share_of_gap" not in str(shown)
        assert not any(res.groups[f"{name}, {on}"][k]["open"] for name, k in (("gap_by_kind", "exact"), ("gap_by_item", "s_3"), ("gap_by_item", "s_loss")))


def test_what_moved_in_one_store_alone_is_a_figure_of_that_store(shop, monkeypatch):
    """THE STRICTER READING of D-0419 (2), a way that no report names: no pair is lost, and f_S moves SKU 0 in W2 alone, by 5 a level. Then 480 - 460 = 20 is what the shift
    does to that item in that store. `s_loss` and `s_3` have SKU 0, and so have the age-aware plans; `weak` has not."""
    references_earn(shop, monkeypatch, {(f"{W2}.f_S.up{j}", 0): -5 * j for j in (1, 2)})
    shop.play(study={"f_S": (1.5, 2)})
    res = added(shop, ("H2", "H4"))
    for level, loss, three in (1, 0.193277, 0.798319), (2, 0.186441, 0.796610):
        shown, full = (shares_of(x, f"f_S up, level {level}") for x in (res.tables, res.closed))
        assert (full["s_loss"]["share_of_gap"], full["s_3"]["share_of_gap"]) == about(loss, three)
        assert {k for k, r in shown.items() if r["note"] == ONE_STORE} == {"exact", "restricted", "age-blind", "age-aware", "s_loss", "s_3"}
    assert {k for k, r in shares_of(res.tables, "test pairs").items() if r["note"] == ONE_STORE} == {"restricted", "age-blind"}
    held = {(r["group"], r["figure"]) for r in res.tables["by_source"] if r["note"] == ONE_STORE}
    assert held == {("data", f) for f in ("slope_own", "outermost_own", "H4b outermost_own")}, "against the gap without shift nothing moved"


def test_a_closed_level_0_holds_nothing_back(shop, monkeypatch):
    """A curve with one level that lost a pair of each store, u = 3 and 7, and SKU 0 earns 5 less there in W2. Against the test pairs both stores differ, so the rows stand:
    345 of 1785, and 525 for the age-aware plans on SKUs 0 and 3. Against level 0, on the same six pairs, W2 alone would, and level 0 is in no open file."""
    one, two = (a_curve_that_lost(f"{w}.f_S.up1") for w in (W1, W2))
    references_earn(shop, monkeypatch, {(f"{W2}.f_S.up1", 0): -5})
    shop.play(study={"f_S": (1.5,)}, later=lambda *of: one["later"](*of) or two["later"](*of), excused={4: f"{one['excused'][4]},{two['excused'][4]}"})
    shown = shares_of(added(shop, ("H2", "H4")).tables, "f_S up, level 1")
    assert (shown["s_loss"]["pairs"], shown["s_loss"]["share_of_gap"], shown["age-aware"]["share_of_gap"]) == (6, "0.193", "0.294") and "share_of_gap" in shown["s_3"]


SPOILS = [3, 0, 5, 14, 9, 0]  # SKUs 1 and 5 never spoil


def plans(first="restricted", never="exact", fourth="restricted", third="restricted"):
    return (first, never, first, third, fourth, never)


@pytest.mark.parametrize("both", [False, True], ids=["in one store", "in both"])
def test_the_plans_exact_are_as_open_as_those_of_them_that_can_spoil(tmp_path, monkeypatch, both):
    """Event 5073, finding 2, with two in the place of ten. At a lead time of one day the planner solves every item that never spoils exactly, so `exact` less the class of
    these is SKU 4: 0.616667 less 0.600000 of 2400 is 40, its gap in W2. In both stores it is let out, as a kind of its own would be: in cut digits, its mean in words."""
    monkeypatch.setattr(P, "TEN", 2)
    shop = S.Shop(tmp_path, monkeypatch, {w: {"shelf_life": SPOILS} for w in (W1, W2)})
    shop.plans |= {("oracle", W1): plans(fourth="exact" if both else "restricted"), ("oracle", W2): plans(fourth="exact")}
    shop.play()
    now, copy = added(shop), added(shop, first=True)
    shown, full = shares_of(now.tables, "test pairs"), shares_of(now.closed, "test pairs")
    assert [full[k]["share_of_gap"] for k in ("exact", "restricted")] == about(*((0.633333, 0.366667) if both else (0.616667, 0.383333)))
    if both:
        assert [shown[k]["share_of_gap"] for k in ("exact", "restricted")] == ["0.633", "0.367"] and all(shown[k]["note"] == f"{ROUNDED}; {MEAN_IN_WORDS}" for k in ("exact", "restricted"))
        assert not any("mean_of_pairs" in shown[k] for k in ("exact", "restricted")), "two means and `D` by pair would give the store"
    else:
        assert [shown[k] for k in ("exact", "restricted")] == [{"on": "test pairs", "kind": k, "items": n, "pairs": 8, "note": ONE_STORE} for k, n in (("exact", 3), ("restricted", 4))]
    for res in now, copy:
        classes = shares_of(res.tables, "test pairs")
        assert {k: classes[k]["share_of_gap"] for k in ("short", "medium", "non_perishable")} == {"short": "0.267", "medium": "0.133", "non_perishable": "0.600"}
    assert {shares_of(copy.tables, "test pairs")[k]["note"] for k in ("exact", "restricted")} == {TOO_FEW}


@pytest.mark.parametrize("both", [False, True], ids=["in one store", "in both"])
def test_beside_the_class_naives_losses_are_as_open_as_what_is_left_of_the_perishables(tmp_path, monkeypatch, both):
    """A way that no report names. `naive` buys again what it writes off, so nearly all that it loses money on can spoil. Where that is all of it, the store less the class that
    never spoils and less `s_loss` is what else can spoil, here SKU 4 of W2: 1 - 0.600000 - 0.383333 of 2400 is its 40. Two in the place of ten."""
    monkeypatch.setattr(P, "TEN", 2)
    shop = S.Shop(tmp_path, monkeypatch, {w: {"shelf_life": SPOILS} for w in (W1, W2)})
    shop.add |= {(arm, u, i): -20 for arm in ("naive", "oracle") for u in range(1, 9) for i in (2, 3, *([4] if u <= 4 and not both else []))}
    shop.play()
    res = added(shop)
    shown, full = shares_of(res.tables, "test pairs"), shares_of(res.closed, "test pairs")
    assert shown["non_perishable"]["share_of_gap"] == "0.600" and full["s_loss"]["share_of_gap"] == about(880 / 2400 if both else 920 / 2400)
    assert shown["s_loss"]["note"] == (f"{ROUNDED}; {MEAN_IN_WORDS}" if both else ONE_STORE) and shown["naive's losses alone"]["note"] == TOO_FEW
    assert shown["s_3"]["share_of_gap"] == "0.800"


@pytest.mark.parametrize("ten, also, share", [(2, (1,), 2040 / 2400), (3, (), 920 / 2400)], ids=["one of them never spoils", "the class has no row"])
def test_naives_losses_stand_where_nobody_can_tell_what_is_left_of_the_perishables(tmp_path, monkeypatch, ten, also, share):
    """The test before, with SKU 1 among the losses, so that what is left is no part of the perishables; or with three in the place of ten, so that the class is closed."""
    monkeypatch.setattr(P, "TEN", ten)
    shop = S.Shop(tmp_path, monkeypatch, {w: {"shelf_life": SPOILS} for w in (W1, W2)})
    shop.add |= {(arm, u, i): -200 if i == 1 else -20 for arm in ("naive", "oracle") for u in range(1, 9) for i in (2, 3, *also, *([4] if u <= 4 else []))}
    shop.play()
    r = shares_of(added(shop).tables, "test pairs")["s_loss"]
    assert (r["share_of_gap"], r["note"]) == (f"{share:.3f}", "") and "mean_of_pairs" in r


def test_what_is_closed_among_the_kinds_stays_closed_beside_the_class(tmp_path, monkeypatch):
    """With two in the place of ten. `age-blind` is on SKU 4 of W1 alone, and `restricted`, the smallest open kind, on SKU 0 and SKU 4 of W2, closes with it. Without the class
    `exact` has SKUs 2 and 3, as many items, and would close in the place of `restricted` if it were asked anew."""
    monkeypatch.setattr(P, "TEN", 2)
    shop = S.Shop(tmp_path, monkeypatch, {w: {"shelf_life": SPOILS} for w in (W1, W2)})
    shop.plans |= {("oracle", w): ("restricted", "exact", "exact", "exact", last, "exact") for w, last in ((W1, "age-blind-3"), (W2, "restricted"))}
    shop.play()
    shown = shares_of(added(shop).tables, "test pairs")
    assert (shown["exact"]["share_of_gap"], shown["exact"]["note"]) == ("0.767", "") and shown["restricted"]["note"] == shown["age-blind"]["note"] == ONE_STORE


def test_the_plans_exact_are_held_against_each_other_without_the_class(tmp_path, monkeypatch):
    """With two in the place of ten, along the level of demand, which moves the class too: SKUs 1 and 5 earn 4 more a level. SKU 4, planned exactly in both stores, earns 3 more in W2
    alone. The class is open, so 0.644588 less 0.607431 of 2476 is 92, and 0.633333 less 0.600000 of 2400 is 80: 12 is what the shift does to SKU 4 in that store."""
    monkeypatch.setattr(P, "TEN", 2)
    shop = S.Shop(tmp_path, monkeypatch, {w: {"shelf_life": SPOILS} for w in (W1, W2)})
    shop.plans |= {("oracle", u): plans(fourth="exact") for u in range(1, 9)}
    references_earn(shop, monkeypatch, {(f".s_D.up{j}", i): 4 * j for j in (1, 2) for i in (1, 5)} | {(f"{W2}.s_D.up{j}", 4): 3 * j for j in (1, 2)})
    shop.play(study={"s_D": (0.26, 0.59)})
    res = added(shop, ("H2", "H4"))
    shown, full = (shares_of(x, "s_D up, level 1") for x in (res.tables, res.closed))
    assert [full[k]["share_of_gap"] for k in ("exact", "non_perishable")] == about(0.644588, 0.607431) and shown["non_perishable"]["share_of_gap"] == "0.607"
    assert shares_of(res.tables, "test pairs")["exact"]["share_of_gap"] == "0.633" and shown["exact"]["note"] == shown["restricted"]["note"] == ONE_STORE


def test_the_plans_exact_without_a_shift_and_at_a_level_of_the_shelf_life(tmp_path, monkeypatch):
    """A way that no report names. What never spoils is planned exactly at every level of f_S and earns the same there. So `exact` without a shift less `exact` at level 1, where
    SKU 4 of W2 is planned otherwise, is that item's 40, whether the class has a row or not. Two in the place of ten."""
    monkeypatch.setattr(P, "TEN", 2)
    shop = S.Shop(tmp_path, monkeypatch, {w: {"shelf_life": SPOILS} for w in (W1, W2)})
    shop.plans |= {("oracle", u): plans(fourth="exact" if u > 4 else "restricted") for u in range(1, 9)} | {("oracle", f"{W2}.f_S.up1"): plans()}
    shop.play(study={"f_S": (1.5, 2)})
    res = added(shop, ("H2", "H4"))
    held = {on: {k for k in ("exact", "restricted") if shares_of(res.tables, on)[k]["note"] == ONE_STORE} for on in ("test pairs", "f_S up, level 1", "f_S up, level 2")}
    assert held == {"test pairs": {"exact", "restricted"}, "f_S up, level 1": set(), "f_S up, level 2": {"exact", "restricted"}}
    assert shares_of(res.tables, "f_S up, level 1")["exact"]["share_of_gap"] == "0.600"


@pytest.mark.parametrize("ten, whole, there, level", [
    (10, {"fourth": "exact", "third": "exact"}, {"fourth": "exact"}, (0.683333, 0.633333)), (3, {"fourth": "exact"}, {}, (0.616667, 0.6))],
    ids=["on a few items in both places", "on enough of them without the shift"])
def test_an_item_that_leaves_a_small_kind_in_one_store_does_not_show(tmp_path, monkeypatch, ten, whole, there, level):
    """The same for a kind on a few items: at level 1 SKU 3 of W2 is planned `restricted` and not `exact`, and nothing moves. 0.683333 less 0.633333 of 2400 is its 120. The kinds
    of that level are held back, and those of level 2, where each plan is the one without a shift, stand. With three in the place of ten and SKU 4 of W2 in its place, `exact` has
    enough items without the shift, SKUs 1, 4 and 5, and one too few at level 1. The class of what never spoils has no row then."""
    monkeypatch.setattr(P, "TEN", ten)
    shop = S.Shop(tmp_path, monkeypatch, {w: {"shelf_life": SPOILS} for w in (W1, W2)})
    shop.plans |= {("oracle", u): plans(**(whole if u > 4 else there)) for u in range(1, 9)} | {("oracle", f"{W2}.f_S.up1"): plans(**there)}
    shop.play(study={"f_S": (1.5, 2)})
    res = added(shop, ("H2", "H4"))
    for on, exact, held in ("test pairs", level[0], False), ("f_S up, level 1", level[1], True), ("f_S up, level 2", level[0], False):
        shown = shares_of(res.tables, on)
        assert shares_of(res.closed, on)["exact"]["share_of_gap"] == about(exact) and [shown[k]["note"] == ONE_STORE for k in ("exact", "restricted")] == [held] * 2
        assert shown["s_3"]["share_of_gap"] == "0.800", "the other list has not moved"


CAPPED, BY_AGE = "restricted", S.AWARE.format(1)


@pytest.mark.parametrize("without, there, notes, shares", [
    ({**dict.fromkeys(range(1, 6), (CAPPED, CAPPED, BY_AGE)), **dict.fromkeys((6, 7, 8), (CAPPED, BY_AGE, BY_AGE))}, {W1: (CAPPED, CAPPED, BY_AGE), W2: (CAPPED, BY_AGE, BY_AGE)}, ONE_STORE, None),
    ({**dict.fromkeys((1, 2, 3, 5), (CAPPED, CAPPED, BY_AGE)), **dict.fromkeys((4, 6, 7, 8), (CAPPED, BY_AGE, BY_AGE))}, {W1: (CAPPED, CAPPED, BY_AGE), W2: (CAPPED, BY_AGE, BY_AGE)}, f"{ROUNDED}; {MEAN_IN_WORDS}", ("0.117", "0.083")),
    ({**dict.fromkeys(range(1, 6), (CAPPED, CAPPED, BY_AGE)), **dict.fromkeys((6, 7, 8), (BY_AGE, BY_AGE, CAPPED))}, {W1: (CAPPED, CAPPED, BY_AGE), W2: (BY_AGE, BY_AGE, CAPPED)}, "", ("0.100", "0.100"))],
    ids=["one item in one store", "one item in both stores", "three items in one store"])
def test_what_two_large_kinds_exchange_is_a_group_of_its_own(tmp_path, monkeypatch, without, there, notes, shares):
    """With two in the place of ten, SKUs 2 to 4 are planned `restricted` or age-aware. Both kinds have two items or more in both places. What they exchange at level 1 of f_S, where nothing
    moves, follows from their rows: SKU 3 on pair u = 5, so 0.129167 less 0.116667 of 2400 is its 30 there, and no kind of the level stands. Or SKU 3 on a pair of each store, and
    the two are let out as such an item would be. Or three items, which is enough, and both stand. `age-blind` on SKU 0 and `exact` on SKUs 1 and 5 do not change."""
    monkeypatch.setattr(P, "TEN", 2)
    shop = S.Shop(tmp_path, monkeypatch)
    shop.plans |= {("oracle", at): ("age-blind-3", "exact", *some, "exact") for at, some in [*without.items(), *((f"{w}.f_S.up1", some) for w, some in there.items())]}
    shop.play(study={"f_S": (1.5, 2)})
    res = added(shop, ("H2", "H4"))
    for on, words in ("test pairs", ""), ("f_S up, level 2", notes if shares else ""):  # level 2 has the test pairs' plans, and is held against level 1 where that stands
        kinds = shares_of(res.tables, on)
        assert [kinds[k]["note"] for k in (CAPPED, "age-aware")] == [words] * 2 and all(("mean_of_pairs" in kinds[k]) == (not words) for k in (CAPPED, "age-aware"))
    kinds = shares_of(res.tables, "f_S up, level 1")
    assert [kinds[k]["note"] for k in (CAPPED, "age-aware")] == [notes] * 2
    if shares:
        assert tuple(kinds[k]["share_of_gap"] for k in (CAPPED, "age-aware")) == shares and [("mean_of_pairs" in kinds[k]) for k in (CAPPED, "age-aware")] == [not notes] * 2
        assert (kinds["exact"]["share_of_gap"], kinds["age-blind"]["share_of_gap"]) == ("0.600", "0.200")
    else:
        assert kinds["exact"]["note"] == kinds["age-blind"]["note"] == ONE_STORE and "share_of_gap" in kinds["s_3"]
        assert row(res.tables["gap_by_kind"], on="f_S up, level 1", kind="base-stock")["share_of_gap"] == "0.000", "an empty kind hides nobody"


def test_a_large_kind_is_held_against_every_open_row_before_and_not_the_last_alone(tmp_path, monkeypatch):
    """The first of the three stores above, with its level 1 now at level 2. At level 1 SKUs 2 to 4 of W2 all change, so it stands, and level 2 differs from it by the same three.
    From the test pairs level 2 differs by SKU 3 on pair u = 5 alone, so no kind of it stands."""
    monkeypatch.setattr(P, "TEN", 2)
    shop = S.Shop(tmp_path, monkeypatch)
    before, after = (CAPPED, CAPPED, BY_AGE), (CAPPED, BY_AGE, BY_AGE)
    at = dict.fromkeys(range(1, 6), before) | dict.fromkeys((6, 7, 8), after)
    at |= {f"{W1}.f_S.up1": before, f"{W2}.f_S.up1": (BY_AGE, CAPPED, CAPPED), f"{W1}.f_S.up2": before, f"{W2}.f_S.up2": after}
    shop.plans |= {("oracle", on): ("age-blind-3", "exact", *some, "exact") for on, some in at.items()}
    shop.play(study={"f_S": (1.5, 2)})
    tables = added(shop, ("H2", "H4")).tables
    one, two = (shares_of(tables, f"f_S up, level {i}") for i in (1, 2))
    assert [(one[k]["share_of_gap"], one[k]["note"]) for k in (CAPPED, "age-aware")] == [("0.150", ""), ("0.050", "")]
    assert [two[k]["note"] for k in (CAPPED, "age-aware", "exact", "age-blind")] == [ONE_STORE] * 4


@pytest.mark.parametrize("both", [False, True], ids=["in one store", "in both"])
def test_beside_the_class_the_age_aware_plans_are_as_open_as_what_is_left_of_the_perishables(tmp_path, monkeypatch, both):
    """A way that no report names, at a longer lead time. The age-aware rule is for perishables only (4.5). So the store less the class that never spoils, 0.647059, and less the
    age-aware plans, 0.338235, is SKU 4 of W2, which is planned exactly: 0.014706 of 2720 is its 40. Two in the place of ten."""
    monkeypatch.setattr(P, "TEN", 2)
    aware = S.AWARE.format(1)
    shop = S.Shop(tmp_path, monkeypatch, {w: {"shelf_life": SPOILS} for w in (W1, W2)})
    shop.plans |= {("oracle", w): plans(aware, "exact", aware, aware) for w in (W1, W2)}
    shop.plans |= {("oracle", f"{w}.d_L.up{j}"): plans(aware, "base-stock-7", "exact" if both or w == W2 else aware, aware) for w in (W1, W2) for j in (1, 2)}
    shop.play(study={"d_L": (2, 4)})
    res = added(shop, ("H2", "H4"))
    assert {k: r["share_of_gap"] for k, r in shares_of(res.tables, "test pairs").items() if k in P.KINDS} == {"exact": "0.600", "age-aware": "0.400"}
    for level, never, own in (1, "0.647", (0.323529, 0.029412) if both else (0.338235, 0.014706)), (2, "0.684", (0.289474, 0.026316) if both else (0.302632, 0.013158)):
        shown, full = (shares_of(x, f"d_L up, level {level}") for x in (res.tables, res.closed))
        assert shown["non_perishable"]["share_of_gap"] == never and [full[k]["share_of_gap"] for k in ("age-aware", "exact")] == about(*own)
        assert {k for k, r in shown.items() if r["note"] == ONE_STORE} == (set() if both else {"exact", "base-stock", "age-aware", "age-aware and base-stock"})
        assert not both or shown["age-aware"]["note"] == f"{ROUNDED}; {MEAN_IN_WORDS}" and "mean_of_pairs" not in shown["age-aware"]


def test_beside_the_pilots_two_triggers_the_items_on_which_naive_lost_nothing(found):
    rows = {r["figure"]: r for r in found.closed["without_naives_losses"]}
    assert {k: (r["mean"], r["pairs"]) for k, r in rows.items()} == {"NS_dev(heuristic)": (about(0.352941), 8), "PS_dev": (about(0.136555), 8)}
    assert rows["NS_dev(heuristic)"]["mean_95"] == about(0.352941, 0.352941), "the pairs of a world are alike, and seeds are drawn within a world"
    assert rows["PS_dev"]["mean_95"] == about(0.10084, 0.207983)
    naive, oracle = np.array([[-50.0, 10.0], [0.0, 10.0]]), np.array([[20.0, 5.0], [10.0, 20.0]])
    got = P.without_losses(naive, oracle - naive, oracle - naive)
    assert np.isnan(got[0]) and got[1] == 1, "D is 65 on the first pair, and -5 over the item without a loss"


@pytest.mark.parametrize("less", [200, 140])
def test_the_pairs_left_out_beside_the_triggers_have_their_reasons(shop, monkeypatch, less):
    """On pair u = 2 the store has no gap: D is 0. On u = 4 only the items without a loss of naive have none: D is 140 - 200 = -60 there, or 140 - 140 = 0."""
    shop.add |= {("oracle", 2, 5): -200, ("oracle", 4, 0): 200, ("bound", 4, 0): 200, ("oracle", 4, 5): -less}
    shop.play(pilot=True)
    res = added(shop)
    listed = {f: [(r["pair"], r["reason"]) for r in res.closed["without_naives_losses_left_out"] if r["figure"] == f] for f in ("NS_dev(heuristic)", "PS_dev")}
    both = [(f"{S.D1}/1001", "D is 0 or less"), (f"{S.D1}/1003", "D over these items is 0 or less")]
    assert listed == {"NS_dev(heuristic)": both, "PS_dev": both}
    assert {r["figure"]: (r["mean"], r["mean_95"], r["pairs"], r["pairs_left_out"]) for r in res.closed["without_naives_losses"]} == {
        "NS_dev(heuristic)": (about(0.303922), about(0.303922, 0.303922), 6, 2), "PS_dev": (about(0.134454), about(0.086835, 0.182073), 6, 2)}
    monkeypatch.setattr(P, "TEN", 1)  # as open as the two figures
    assert [{k: v for k, v in r.items() if k != "note"} for r in added(shop).tables["without_naives_losses_left_out"]] == res.closed["without_naives_losses_left_out"]
    assert "without_naives_losses_left_out" not in res.tables


def test_beside_the_trigger_stands_the_version_of_the_heuristic_that_was_kept(shop):
    """10.1. Attempt 0 earns 10 less on SKU 1; with it the figure would be 0.302521."""
    shop.play(pilot=True, versions=True)
    res = added(shop)
    assert row(res.closed["without_naives_losses"], figure="NS_dev(heuristic)")["mean"] == about(0.352941)
    assert row(res.tables["products_held_to_the_bound"], on="pilot-v1")["compared"] == 48
    with pytest.raises(R.Refused, match="two versions of heuristic"):
        added(shop, versions={})


def test_a_pilot_in_which_an_arm_lacks_a_pair_is_refused(shop):
    lab = shop.play(pilot=True)
    lab.config["stale"] = {next(e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and (e["data"]["campaign"], e["data"]["arm"]) == ("pilot-v1", "naive")): lab.reviewed(YES)}
    with pytest.raises(R.Refused, match="pilot-v1 has 4 development pairs of naive"):
        added(shop)


def test_the_count_of_plans_without_a_markdown_waits_for_the_freeze_on_development_worlds(whole, monkeypatch):
    """10.1, E22: every arm that the lists or `models` name and that somebody tunes: heuristic, pto, ppo, pac-A, llm-A. With two in the place of ten: the
    age-aware plans are on two items."""
    monkeypatch.setattr(P, "TEN", 2)

    def shown():
        return [r["on"] for r in added(whole, ("H2",)).tables["markdown_zero"] if r.get("plans")]
    assert [r["note"] for r in added(whole, ("H2",)).tables["markdown_zero"]] == ["", "waits until every arm that somebody tunes is frozen (10.1); the count is in blobs/closed.json"]
    for arm in ("heuristic", "pto", "ppo", "pac-A", "llm-A"):
        assert shown() == ["test pairs"]
        whole.lab.event("freeze", "lead", {"name": f"arm:{arm}", "paths": [], "tree": "", "files": 1, "version": 1})
    assert shown() == list(LISTS)
    whole.lab.event("freeze_lift", "lead", {"name": "arm:pto", "decision": YES})
    assert shown() == ["test pairs"]


def test_both_lists_from_runs_that_are_not_official():
    """T3.3a's report is made from dev runs before this code is frozen: the lines of by_sku.jsonl and the worlds are all that it needs."""
    lines = {arm: {(w, s): {"profit_by_sku": S.values(arm, first + s).tolist(), "reference_report": {"replans": 1, "skus": [{"method": m} for m in S.KINDS[S.size(first)]]}}
                   for w, first in ((S.D1, 1), (S.D2, 5)) for s in range(4)} for arm in ("naive", "oracle")}
    made = P.made_of(lines["naive"], lines["oracle"], {S.D1: S.world(S.D1, "dev", 1), S.D2: S.world(S.D2, "dev", 3)})
    assert {k: (v["share_of_items"], v["share_of_gap"], v["mean_of_pairs"]) for k, v in made["kinds"].items()} == {k: about(*v) for k, v in KINDS.items()}
    assert {k: (v["share_of_gap"], v["mean_of_pairs"]) for k, v in made["parts"].items()} == {k: about(*v) for k, v in PARTS.items()}
    for second, together in ([2] * 6, True), ([1, 2, 2, 2, 2, 2], False):
        slow = {S.D1: S.world(S.D1, "dev", 1, lead_time=[2] * 6), S.D2: S.world(S.D2, "dev", 3, lead_time=second)}
        assert ("age-aware and base-stock" in P.made_of(lines["naive"], lines["oracle"], slow)["kinds"]) == together, "E21"
    assert (made["sum_of_D"], made["planned_again"], made["markdown_zero"], len(made["pairs"]), made["left_out"]) == (2400, 8, (8, 16), 8, [])


# ------------------------------------------------------------------------------------------------ 9. a SKU above its bound
ABOVE, SECOND = f"heuristic/{W1}/2/-", f"pto/{W2}/1/-"
STOP = "on at least one item, held against that item's own bound in hindsight's report, one episode is above the hindsight bound of its pair: "


def test_an_item_above_its_bound_stops_the_run_and_a_decision_passes_it(shop):
    shop.add["heuristic", 3, 4] = 16
    shop.play()
    with pytest.raises(R.Refused, match=ABOVE) as stop:
        added(shop)
    assert str(stop.value).startswith(STOP + ABOVE) and not re.search(r"\b(26|25|146|290)\b", str(stop.value))
    res = added(shop, above_bound={ABOVE: YES})
    assert res.studies["C2.1"].main.n == 8
    beside = row(res.tables["beside_the_pricing_share"], on="test pairs")
    assert beside["oracle_NS_h"] == f"not available ({YES})"
    assert row(res.closed["pricing_share"], on="test pairs", group="data")["mean"] == about(0.2)


def test_every_episode_above_its_bound_needs_its_own_decision(shop):
    shop.add["heuristic", 3, 4], shop.add["pto", 6, 2] = 16, 19
    shop.play()
    with pytest.raises(R.Refused, match=SECOND):
        added(shop, above_bound={ABOVE: YES})
    assert added(shop, above_bound={ABOVE: YES, SECOND: YES}).studies["C2.2"].main.n == 8


def test_the_runners_tolerance_passes(shop):
    shop.add["heuristic", 3, 4] = 25 * (1 + 0.9e-8) - 10
    shop.play()
    held = added(shop).tables["products_held_to_the_bound"][0]
    assert (held["compared"], held["without_a_bound"], held["above"]) == (8 * (6 + 10 + 1), 0, 0)


def test_the_policies_are_held_to_the_bound_too(shop):
    """They have no by_sku.jsonl: their profits are rebuilt (E25)."""
    shop.add["ppo", 3, 4] = 30
    shop.play()
    with pytest.raises(R.Refused, match=f"ppo/{W1}/2/10"):
        added(shop)


def test_hindsights_own_episode_is_held_to_the_bound_too(shop):
    shop.add["hindsight", 3, 4] = 6
    shop.play()
    with pytest.raises(R.Refused, match=f"hindsight/{W1}/2/-"):
        added(shop)


def test_a_pilot_episode_above_its_bound_is_named_with_its_run(shop):
    """A dev pair can have two versions of an arm, so the episode alone would not tell which."""
    shop.add["heuristic", 3, 4] = 16  # on the third pair of the first world, on test and on dev
    shop.play(pilot=True)
    name = rf"heuristic/{S.D1}/1002/- of R-[\w-]+"
    with pytest.raises(R.Refused, match=name) as stop:
        added(shop, above_bound={ABOVE: YES})
    res = added(shop, above_bound={ABOVE: YES, re.search(name, str(stop.value))[0]: YES})
    assert {r["oracle_NS_h"] for r in res.tables["beside_the_pricing_share"]} == {f"not available ({YES})"}


WORDS = {"the naive-to-oracle gap": "the gap between the naive rule and the hindsight bound", "naive-to-oracle gap": "gap between the naive rule and the hindsight bound"}


def test_both_campaigns_on_development_worlds_are_held_to_the_bound(shop):
    """E45. Without an official run of a campaign its row says so."""
    shop.play(pilot=True, dev=True)
    held = {r["on"]: (r["compared"], r["without_a_bound"], r["note"]) for r in added(shop).tables["products_held_to_the_bound"]}
    assert held == {"the blocks read": (136, 0, ""), "pilot-v1": (40, 0, ""), "dev-v1": (128, 0, "")}


def test_one_version_under_two_names_is_compared_once(shop):
    """No attempt after attempt 0 was kept, so the decision gives the version both names (10.1)."""
    lab = shop.play(pilot=True)
    told = {"heuristic": dict.fromkeys(("heuristic", "heuristic, attempt 0"), "tree-heuristic")}
    res = added(shop, versions={"pilot-v1": [told, lab.decision("Attempt 0 is the version that was kept.")]})
    assert row(res.tables["products_held_to_the_bound"], on="pilot-v1")["compared"] == 40
    assert len(describe.official(shop.checked(versions={"pilot-v1": [told, YES]}), "pilot-v1").records) == 48


def test_a_campaign_that_was_not_played_says_so(shop):
    shop.play()
    held = {r["on"]: (r["compared"], r["note"]) for r in added(shop).tables["products_held_to_the_bound"]}
    assert held == {"the blocks read": (136, "")} | {name: (0, f"no official run of campaign {name}") for name in ("pilot-v1", "dev-v1")}


@pytest.mark.parametrize("played, more, name, campaign", [
    ({"versions": True}, {("heuristic, attempt 0", 3, 4): 16}, f"heuristic/{S.D1}/1002/-", "pilot-v1"), ({"dev": True}, {("ppo, training seed 0", 3, 4): 17.5}, f"ppo/{S.D1}/1002/0", "dev-v1")])
def test_a_run_that_only_a_development_table_shows_is_held_to_the_bound_too(shop, played, more, name, campaign):
    """Attempt 0 of the pilot's heuristic, and the tuning seed in S7: 26 on SKU 4, where the bound is 25."""
    shop.add |= more
    lab = shop.play(pilot=True, **played)
    with pytest.raises(R.Refused, match=rf"{name} of (R-[-\w]+)\. A beaten bound") as stop:
        added(shop)
    run = re.search(r"of (R-[-\w]+)\.", str(stop.value))[1]
    assert next(e["data"]["campaign"] for e in lab.events if e["type"] == "run_start" and e["data"]["run_id"] == run) == campaign
    assert row(added(shop, above_bound={f"{name} of {run}": YES}).tables["products_held_to_the_bound"], on=campaign)["above"] == 1


def test_under_the_fallback_the_bound_takes_the_oracles_place(shop):
    shop.play()
    res = added(shop, fallback=YES, fallback_words=WORDS)
    want = {"whole store": (0.090301, (0.039103, 0.142391), 1), "data": (0.170313, (0.122222, 0.21875), 0.611111), "weak": (-0.064286, (-0.095238, -0.033333), 0.194444),
            "edge": (0, (-0.030952, 0.030952), 0.194444)}
    for group, (estimate, interval, share) in want.items():
        r = row(res.closed["by_source"], comparison="C2.1", figure="difference", group=group)
        assert (r["estimate"], r["interval_95"], r["share_of_gap"]) == (about(estimate), about(*interval), about(share))
    assert [row(res.closed["static_gain"], group=g)["mean"] for g in ("whole store", *SOURCES)] == about(0.060201, 0.057292, 0.028571, 0.114286)
    assert (row(res.closed["static_gain"], group="whole store")["lowest"], row(res.closed["static_gain"], group="whole store")["highest"]) == about(0.043478, 0.076923)
    fourteen = row(res.closed["without_class"], comparison="C2.2")
    assert (fourteen["estimate"], fourteen["interval_95"]) == (about(0.06041), about(-0.010897, 0.132971))
    parts = {r["part"]: (r["share_of_gap"], r["mean_of_pairs"]) for r in res.closed["gap_by_item"]}
    assert (parts["s_loss"], parts["naive's losses alone"][0], parts["s_3"]) == (about(0.194444, 0.210702), about(0.027778), about(0.75, 0.729097))
    gone = f"not available ({YES})"
    assert {res.tables[t][0][k] for t, k in (("gap_by_kind", "share_of_gap"), ("pricing_share", "mean"), ("beside_the_pricing_share", "oracle_NS_h"))} == {gone}
    assert {(r["group"], r["arm"], r["mark"]) for r in res.tables["price_labels_by_source"] if "mark" in r} == {(g, arm, gone) for g in SOURCES for arm in ("oracle", "oracle-list")}
    for score, name, estimate, wide, narrow in (
            ("lost_sale_penalty 0.5", "C2.1", 43.5, (16.166667, 71.5), (15.5, 73.5)), ("lost_sale_penalty 0.5", "C2.2", 55.5, (28.166667, 83.5), (27.5, 85.5)),
            ("terminal_value 0.5", "C2.1", 22.5, (-4.833333, 50.5), (-5.5, 52.5)), ("terminal_value 0.5", "C2.2", 34.5, (7.166667, 62.5), (6.5, 64.5))):
        r = row(res.closed["rescored"], score=score, comparison=name)
        assert (r["estimate"], r["interval_95"], r["interval_97.5"], r["unit"]) == (about(estimate), about(*wide), about(*narrow), "currency")
    values = {(r["score"], r.get("comparison"), r["figure"]): ([r[str(k)] for k in C.PPO], r["above_zero"]) for r in res.closed["seed_values"] if r["analysis"] == "S12"}
    assert values == {(score, name, figure): (about(*range(first, first + 10)), above) for score, name, figure, first, above in (
        (LOST, "C2.1", "difference", 39, 10), (LOST, "C2.2", "difference", 51, 10), (LOST, None, "mean_J", 151, None),
        (LEFT, "C2.1", "difference", 18, 10), (LEFT, "C2.2", "difference", 30, 10), (LEFT, None, "mean_J", 145, None))}, "no NS', so no interquartile mean of it"
    arms = {r["arm"]: (r["mean_J"], r["mean_NS"]) for r in res.closed["rescored_arms"] if (r["score"], r["regime"]) == ("terminal_value 0.5", "free")}
    assert arms["ppo"] == (about(149.5), gone) and arms["oracle"] == arms["oracle-list"] == (gone, gone), "D34: both keep their rows"


def test_under_the_fallback_a_curve_has_the_second_list_alone(whole):
    res = added(whole, ("H2", "H4"), fallback=YES, fallback_words=WORDS)
    levels = [f"d_L up, level {j}" for j in range(3)]
    assert [r["share_of_gap"] for r in res.tables["gap_by_kind"] if r["on"] in levels] == [f"not available ({YES})"] * 3 and {r["on"] for r in res.closed["gap_by_item"]} >= {*levels}
    assert not said(res, "8.4 d_L up"), "it compares kinds of plan"


def test_under_the_fallback_no_decision_passes_a_bound(shop):
    shop.add["heuristic", 3, 4] = 16
    shop.play()
    for more in {}, {"above_bound": {ABOVE: YES}}:
        with pytest.raises(R.Refused, match=ABOVE):
            added(shop, fallback=YES, fallback_words=WORDS, **more)


# --------------------------------------------------------------------------------------------- 10. what may stand in an open file
def of(*sizes):
    """Sources with these numbers of items, no item in two of them."""
    ends = np.cumsum((0, *sizes)).tolist()
    return {name: set(range(a, b)) for name, a, b in zip(SOURCES, ends, ends[1:], strict=False)}


@pytest.mark.parametrize("groups, want", [
    (of(30, 12, 8), ["data"]), (of(25, 13, 12), ["data", "weak", "edge"]), (of(40, 6, 4), ["data"]), (of(45, 5, 0), ["edge"]), (of(2, 2, 2), []),
    ({"losses": set(range(12)), "the rest": set(range(9, 50))}, ["losses", "the rest"]), ({"losses": set(range(45)), "the rest": set(range(45, 50))}, []),
    ({"losses": {0}, "the rest": set(range(1, 50))}, [])])
def test_which_groups_ten_items_open(groups, want):
    assert [g for g, yes in P.shown(groups).items() if yes] == want


def test_an_item_that_lost_on_one_pair_and_not_on_another_is_behind_both_sums():
    assert P.losing(np.array([[-1, 0.5, -1], [0, 0.5, -1], [-1, 0.5, -1]])) == {"losses": {0, 2}, "the rest": {0, 1}}


def test_the_two_order_up_to_kinds_together_are_as_open_as_the_smaller_of_them(shop, monkeypatch):
    """With two in the place of ten: age-aware plans on four items, base-stock on one and exact on one."""
    monkeypatch.setattr(P, "TEN", 2)
    monkeypatch.setattr(S, "LATE", (S.AWARE.format(1), "base-stock-7", "exact", *[S.AWARE.format(0)] * 3))
    shop.play(study={"d_L": (2, 4)})
    rows = {r["kind"]: r for r in added(shop, ("H2", "H4")).tables["gap_by_kind"] if r["on"] == "d_L up, level 1"}
    assert {k: r["items"] for k, r in rows.items()} == {"exact": 1, "restricted": 0, "age-blind": 0, "base-stock": 1, "age-aware": 4, "age-aware and base-stock": 5}
    assert {k for k, r in rows.items() if "closed.json" in r["note"]} == {"exact", "base-stock", "age-aware and base-stock"}


@pytest.mark.parametrize("sizes, rows, store", [((30, 12, 8), False, True), ((5, 0, 45), False, False), ((25, 13, 12), True, True), ((40, 10, 0), True, True), ((5, 45, 0), False, True)])
def test_the_pricing_figures_by_source_are_open_for_all_or_for_none(sizes, rows, store):
    """Event 3501: S13 is zero by rule on the edge items, so these hide nobody."""
    assert P.all_or_none(of(*sizes)) == (rows, store)


@pytest.mark.parametrize("sizes, stores, want", [
    ((3, 2, 1), ("12", "12", "12"), ["data", "weak", "edge"]), ((3, 2, 1), ("12", "12", "1"), ["data"]), ((3, 2, 1), ("12", "1", "2"), ["data"]), ((3, 2, 1), ("12", "1", "1"), []),
    ((3, 2, 0), ("12", "12", ""), ["data", "weak", "edge"]), ((30, 12, 8), ("1", "12", "1"), ["data"]), ((30, 12, 8), ("1", "1", "12"), ["data", "weak", "edge"]), ((30, 10, 9), ("1", "1", "1"), ["data"])])
def test_which_groups_two_stores_open(sizes, stores, want):
    """D-0419 (2) in a list whose groups divide the same SKU-pairs: two stores in the place of ten items, for a group and for those that stay closed together."""
    assert [g for g, yes in P.shown(of(*sizes), dict(zip(SOURCES, map(set, stores), strict=True))).items() if yes] == want


def opens(res):
    """Everything of this module that an open file gets."""
    return json.dumps([res.tables, res.claims, res.sentences, res.groups], default=str)


KEPT = {"on", "comparison", "figure", "group", "arm", "items", "note", "part", "kind", "curve", "level"}  # a closed row: which it is, its number of items and where the rest is
STILL = ("Class H* cannot learn the gain of setting each SKU at its best static grid price, by construction (4.10). How large that gain is on these test pairs is not public, because it "
         "rests on 4 items with a drawn price elasticity; so we cannot say here how it compares with C2.1's difference.")


def closed_rows(tables):
    return [(name, r) for name, rows in tables.items() for r in rows if r.get("note", "").startswith("held back")]


def test_what_is_open_and_what_is_closed_with_six_items(found):
    closed = {(name, r.get("group") or r.get("part") or r.get("kind") or r.get("figure") or r.get("on") or r["curve"]) for name, r in closed_rows(found.tables)}
    assert closed == {*((name, g) for name in ("pricing_share", "price_labels_by_source") for g in SOURCES), *(("static_gain", g) for g in ("whole store", *SOURCES)),
                      *(("gap_by_item", p) for p in ("naive's losses alone", "short", "medium", "non_perishable")), ("class_by_level", "f_S up"),
                      *(("without_naives_losses", f) for f in ("NS_dev(heuristic)", "PS_dev")), *(("gap_by_kind", k) for k in ("restricted", "age-blind")),
                      *(("markdown_zero", on) for on in (*LISTS, *(f"{key} up, level {j}" for key in ("d_L", "f_S") for j in (1, 2))))}
    kinds = [(name, r) for name, r in closed_rows(found.tables) if name == "gap_by_kind"]
    assert {r["on"] for _, r in kinds} == {*LISTS, "f_S up, level 1", "f_S up, level 2"}, "at the levels of the lead time every kind that is played is played in both stores"
    assert {r["note"] for _, r in kinds} == {ONE_STORE} and {r["note"] for name, r in closed_rows(found.tables) if name != "gap_by_kind"} == {TOO_FEW, FEW_THERE}
    assert all({k for k, v in r.items() if v not in ("", None)} <= KEPT | ({"pairs"} if r["note"] == ONE_STORE else set()) for _, r in closed_rows(found.tables))
    assert {r["items"] for _, r in closed_rows(found.tables) if r.get("group") in SOURCES} == {2}, "a closed row keeps its number of items"
    assert {r["part"]: r["items"] for name, r in closed_rows(found.tables) if name == "gap_by_item"} == {"naive's losses alone": 1, "short": 3, "medium": 2, "non_perishable": 1}
    assert row(found.tables["pricing_share"], group="whole store", on="test pairs")["mean"] == "0.175"
    assert said(found, "S11") == [NOT_PUBLIC] and said(found, "S13") == [STILL]
    assert not any(k.startswith(("static_gain", "arms_by_source", "without_naives_losses", "seed_values.S10", "seed_values.S14")) or "naive's losses" in k for k in found.claims)
    assert not {"arms_by_source", "without_class_by_pair", "pairs_left_out_by_source", "small_gaps_by_source"} & found.tables.keys()
    assert found.groups["pricing_share"] == {"data": {"items": 2, "open": False}, "weak": {"items": 2, "open": False}, "edge": {"items": 2, "open": False}}


def test_a_group_with_enough_items_is_open(whole, monkeypatch):
    """The rule of ten with two in its place, since the store has six items. The shelf-life classes have 3, 2 and 1 items. The one of one item stays closed, and the
    one of two with it, since the first would else follow from the others."""
    monkeypatch.setattr(P, "TEN", 2)
    res = added(whole)
    assert {name for name, _ in closed_rows(res.tables)} == {"gap_by_item", "without_naives_losses", "gap_by_kind"}
    assert {r["kind"] for name, r in closed_rows(res.tables) if name == "gap_by_kind"} == {"restricted", "age-blind"}, "age-blind is on one item, in one store"
    assert {r["part"] for name, r in closed_rows(res.tables) if name == "gap_by_item"} == {"naive's losses alone", "medium", "non_perishable"}
    assert [row(res.tables["static_gain"], group=g)["mean"] for g in ("whole store", *SOURCES)] == ["0.075", "0.067", "0.040", "0.160"]
    assert all(g["open"] for table in ("by_source", "pricing_share", "static_gain", "price_labels_by_source") for g in res.groups[table].values())
    for table in "static_gain", "pricing_share":
        assert {(r["group"], r["note"]) for r in res.tables[table]} == {("whole store", ""), *((g, "each over its own gap, so the three do not add up to the store's") for g in SOURCES)}
    assert row(res.tables["seed_values"], analysis="S10", comparison="C2.1", figure="difference", group="weak")["100"] == "-0.090"
    assert row(res.tables["seed_values"], analysis="S14", figure="difference")["109"] == "0.086" and not said(res, "S11")
    assert row(added(whole, ("H2", "H4")).tables["seed_values"], comparison="H4 heuristic d_L up", figure="slope_own", group="data")["100"] == "-0.0300"
    assert {r["seeds_with_its_sign"] for r in res.tables["by_source"]} == {""} and not any("training seed" in r["note"] for r in res.tables["by_source"])
    assert said(res, "S13") == [STATIC, "A reader cannot recompute this gain from the public files (D-0307)."]
    assert not {"arms_by_source", "without_class_by_pair"} & res.tables.keys(), "never, whatever the number of items"


def test_the_second_list_where_every_group_is_large_enough(whole, monkeypatch):
    monkeypatch.setattr(P, "TEN", 1)
    rows = added(whole, ("H2",)).tables["gap_by_item"]
    assert {r["part"] for r in rows} == PARTS.keys() and {r["part"] for r in rows if r["note"]} == {"s_3"} and all(r["share_of_gap"] for r in rows)


def test_an_open_figure_of_a_small_group_has_the_digits_that_the_paper_prints(found):
    r = row(found.tables["by_source"], comparison="C2.1", figure="difference", group="data")
    assert (r["estimate"], r["interval_95"], r["share_of_gap"], r["result"]) == ("0.190", "0.147 to 0.233", "0.667", "holds") and "closed.json" in r["note"]
    assert found.claims["by_source.C2.1.difference.data.estimate"] == "0.190"
    assert row(found.tables["by_source"], comparison="H4 heuristic d_L up", figure="slope_own", group="weak")["estimate"] == "0.0100"
    mean = f"{ROUNDED}; {MEAN_IN_WORDS}"
    assert {(r["part"], r["note"]) for r in found.tables["gap_by_item"] if r["note"][:4] != "held"} == {("s_loss", mean), ("s_3", mean)}
    assert {(r["items"] > 0, r["note"]) for r in found.tables["gap_by_kind"] if r["note"][:4] != "held"} == {(True, mean), (False, "")}, "a kind without an item hides nobody"
    assert {(r["items"] > 0, r["note"]) for r in found.tables["plans_of_oracle_list"]} == {(True, ROUNDED), (False, "")}
    assert {r["value_tested"] for r in found.tables["by_source"]} == {0, "0.050"}
    small = [r for name, rows in found.tables.items() for r in rows if "closed.json" in r.get("note", "")]
    of_small = [v for k, v in found.claims.items() if {*k.split(".")} & {*SOURCES, "without_class", "gap_by_item"} or k.startswith("gap_by_kind")]
    assert len(small) > 90 and len(of_small) > 200 and not re.search(r"\d\.\d{5}", json.dumps([small, of_small, found.sentences]))
    assert row(found.tables["rescored"], score="terminal_value 0.5", comparison="C2.1")["estimate"] == "0.05004", "the whole store keeps W7's digits"


def test_the_sentence_without_the_class_has_no_more_digits_than_that(shop, monkeypatch):
    """<x> is 0.05004, which confirm.py would print in full for the whole store, since it looks like delta and is not."""
    shop.add |= {("ppo", u, 1): -0.01871 * (200 if u <= 4 else 400) for u in range(1, 9)}
    shop.play()
    res = added(shop)
    assert row(res.closed["without_class"], comparison="C2.2")["estimate"] == about(0.05004)
    assert "Without them, C2.2's difference is 0.050 (95% interval -0.033 to 0.134) instead of 0.133." in said(res, "S14 C2.2")[0]
    assert row(res.tables["without_class"], comparison="C2.2")["estimate"] == "0.050" == res.claims["without_class.C2.2.estimate"]
    monkeypatch.setattr(P, "TEN", 2)
    res = added(shop)
    assert [row(res.tables["without_class"], comparison="C2.2")[k] for k in ("estimate", "note")] == ["0.05004", ""]
    alone, = said(res, "S14 C2.2")
    assert "C2.2's difference is 0.05004 (95% interval" in alone, "and no word on zero follows, since nothing is cut"


def test_no_two_open_figures_of_a_small_group_differ_by_a_pair(shop):
    """Event 3514. The heuristic lost pair u = 2, so C2.1 has seven pairs and C2.2 eight. A share for each on its own pairs would give each source's gap on that pair."""
    shop.play(swap={("heuristic", W1): twice("heuristic", 1)}, excused={1: f"heuristic/{W1}/1/-:machine-lost"}, study={"d_L": (2, 4)})
    res = added(shop, ("H2", "H4"))
    pairs, shares = ([{row(res.tables["by_source"], comparison=c, figure="difference", group=g)[k] for c in ("C2.1", "C2.2")} for g in SOURCES] for k in ("pairs", "share_of_gap"))
    assert pairs == [{7, 8}] * 3 and shares == [{"0.667"}, {"0.167"}, {"0.167"}]
    assert not [r for name in ("gap_by_kind", "gap_by_item", "markdown_zero") for r in res.tables[name] if r["on"].endswith("level 0")]
    assert row(res.closed["gap_by_kind"], on="d_L up, level 0", kind="exact")["share_of_gap"] == about(1230 / 2200) and row(res.tables["gap"], on="d_L up, level 0")


def test_no_open_row_with_cut_digits_has_an_interval_without_words(shop):
    """prof-stats' question 3 in event 4047, over every table that Q-042 opens. ppo and pto both lost an episode of pair u = 4 to their own errors, so in C2.2 the
    pair comes back with pto's alone."""
    lost = [broken("ppo", 109), broken("pto")]
    shop.play(study={"d_L": (2, 4)}, pilot=True, swap=lost[0]["swap"] | lost[1]["swap"], excused={1: ",".join(x["excused"][1] for x in lost)})
    res = added(shop, ("H2", "H1", "H4"))
    cut = {name: [r for r in rows if "rounded as the paper prints it" in r.get("note", "")] for name, rows in res.tables.items()}
    assert {name for name, rows in cut.items() if rows} == {"by_source", "without_class", "gap_by_kind", "gap_by_item", "plans_of_oracle_list"}
    assert {name for name, rows in cut.items() if any("_95" in k for r in rows for k in r)} == {"by_source", "without_class"}, "the only two with an interval"
    for name in "by_source", "without_class":
        for full, shown in zip(res.closed[name], res.tables[name], strict=True):
            if shown in cut[name]:
                assert shown["interval_lies"] and full["interval_95"] and {x.split(": ")[0] for x in shown["interval_lies_own_errors"].split("; ") if x} == {*full["interval_95_own_errors"]}
    second = {name: [r["interval_lies_own_errors"] for r in cut["by_source"] if r["comparison"] == name] for name in ("C2.1", "C2.2")}
    assert second == {"C2.1": ["ppo: above zero", "ppo: below zero", "ppo: zero lies inside"], "C2.2": ["pto: above zero", "pto: below zero", "pto: above zero"]}


def test_which_intervals_of_the_store_are_counted_here(shop):
    """Event 4047, finding 2, E52. `ppo` lost training seed 109 on pair u = 3 at +4 days to its own error, so each row of the curve has a second interval too. With
    zero: S10's 6 comparisons by source, 9 rows of the curve by source and the store's 2 slopes, 2 of S11 for the store, S12's 8, S14's 1, and of the second ones the
    store's 3; in the closed file alone S11's 6 by source and 9 second ones. With 0.05: 8, and 2 and 6 second ones. From round 3 on two rows of the edge items are held
    back, the slope and H4b's outermost level on the nominal scale: nothing moved for them there but the lost seed, and that is pair u = 3 alone."""
    name, at = f"{W1}.d_L.up2", f"{W1}.d_L.up2/2/109"

    def later(lab, arm, world, k):
        if (arm, world, k) != ("ppo", name, 109):
            return False
        more = {"campaign": "shift-v1", "declared": "shift", "family": "shift", "tseed": 109}
        lab.retry(lab.run(arm, name, fails_in=2, how="crash", **more), "REPLAY 9.4", f"all-but:{at}", "programming-error", broke=at)
        lab.run(arm, name, seeds=(0, 1, 3), **more)
        return True
    shop.play(study={"d_L": (2, 4)}, later=later, excused={4: f"ppo/{at}:programming-error"})
    res = added(shop, ("H2", "H4"))
    r = row(res.tables["by_source"], comparison="H4 heuristic d_L up", figure="outermost_own", group="whole store")
    assert r["interval_95_own_errors"].startswith("ppo: ") and r["interval_lies_own_errors"] == "ppo: zero lies inside"
    counted = {r["null_value"]: (r["in_the_open_file"], r["in_the_closed_file_alone"]) for r in res.tables["intervals_of_products"]}
    assert [(r["group"], r["figure"]) for r in res.tables["by_source"] if r["note"] == ONE_STORE] == [("edge", "slope_nominal"), ("edge", "H4b outermost_nominal")]
    assert (counted["0"], counted["0.05"]) == ((6 + 9 - 1 + 2 + 2 + 8 + 1 + 3, 6 + 9 + 1), (8 - 1 + 2, 6 + 1))


def test_in_the_copy_for_the_first_closing_note_small_groups_are_closed(whole, found):
    """10.3 has every table twice, the second time as it stood at the block's first closing note. The two differ by the episodes between the notes."""
    res = added(whole, first=True)
    for name in "by_source", "gap_by_kind", "gap_by_item", "without_class", "markdown_zero":
        rows = [r for r in res.tables[name] if r.get("group") != "whole store" and r.get("items") != 0]
        assert rows and all(r["note"].startswith("held back") for r in rows), name
    assert res.closed["by_source"] == [r for r in found.closed["by_source"] if not r["comparison"].startswith("H4")]
    assert {g["open"] for g in found.groups["by_source"].values()} == {True} and not any(g["open"] for of in res.groups.values() for g in of.values() if g["items"])
    assert {s["text"] for s in res.sentences if s["place"] in ("S10 C2.1", "S10 C2.2", "S10 C1 llm-A")} == {NOT_PUBLIC}, "E27, wherever a split is closed"
    fourteen = FOURTEEN.format("0.981", "0.910", "0.890", "0.870").replace("0.069 (95% interval -0.014 to 0.153)", "not given here (95% interval not given here)")
    assert [said(res, place) for place in ("5.4 kinds", "5.4 items", "S14 C2.2")] == [
        [KIND.replace("33.3%", "some").replace("30.0%", "a part") + NOT_GIVEN], [ITEMS.replace("20.0%", "a part").replace("80.0%", "a part") + NOT_GIVEN], [fourteen + NOT_GIVEN]]
    assert row(res.closed["sentences"], place="5.4 items")["text"] == ITEMS and [row(res.closed["sentences"], place="S10 C2.1")["text"]] == said(found, "S10 C2.1")
    assert {r["place"]: r["not_yet"] for r in res.closed["sentences"] if "not_yet" in r} == {"S10 C1 llm-A": WAITS}


def test_in_that_copy_a_source_with_enough_items_stays_open(whole, monkeypatch):
    monkeypatch.setattr(P, "TEN", 2)
    now, copy = added(whole), added(whole, first=True)
    assert copy.tables["by_source"] == now.tables["by_source"] and said(copy, "S10 C2.1") == said(now, "S10 C2.1") != [NOT_PUBLIC]


def test_the_row_without_the_class_gives_the_reason_of_a_larger_group(whole, monkeypatch):
    """With three in the place of ten: the class is on two items, and five have a pair outside it. Five are enough for five too."""
    for enough in 3, 5:
        monkeypatch.setattr(P, "TEN", enough)
        assert row(added(whole).tables["without_class"], comparison="C2.2")["note"].endswith(f"; {WOULD_FOLLOW}")


def test_a_sentence_is_as_open_as_the_row_that_has_its_figures(shop, monkeypatch):
    """With two in the place of ten: the age-aware plans are on two items, `exact` on one, `restricted` on three. The one is closed, and the two with it."""
    monkeypatch.setattr(P, "TEN", 2)
    monkeypatch.setattr(S, "KINDS", {m: (S.AWARE.format(1), "exact", "restricted", S.AWARE.format(0), "restricted", "restricted") for m in (1, 3)})
    shop.play()
    now, copy = added(shop), added(shop, first=True)
    aware, rest = (row(now.tables["gap_by_kind"], kind=kind) for kind in ("age-aware", "restricted"))
    assert aware["items"] == 2 and "closed.json" in aware["note"] and rest["items"] == 3 and not rest["note"]
    assert row(now.tables["markdown_zero"], on="test pairs") == {"on": "test pairs", "items": 2, "note": TOO_FEW}, "as open as that row (D-0419 (3))"
    assert said(now, "5.4 kinds")[0].startswith("A score of 1 means")
    assert row(copy.tables["gap_by_kind"], kind="age-aware")["note"].startswith("held back")
    assert said(copy, "5.4 kinds")[0].endswith(NOT_GIVEN) and "On some of the items on the test pairs, which gave a part of the naive-to-oracle gap" in said(copy, "5.4 kinds")[0]


def mirrored(root, patch, among=0.0, policy=0.0, static=0.0):
    """The campaign with profit moved between items: `among` in every arm alike, so no gap and no difference moves, `policy` in ppo alone. static: other
    static profits, and another split of oracle-list's profit. The totals stay."""
    shop = S.Shop(root, patch)
    patch.setattr(S, "GAIN", tuple(g + static * i for i, g in enumerate(S.GAIN)))
    for u in range(1, 9):
        for arm in ("ppo", "heuristic", "pto", "llm-A", "oracle", "oracle-list", "naive", "hindsight", "bound"):
            shop.add[arm, u, 1], shop.add[arm, u, 3] = -among, among
        shop.add["ppo", u, 0], shop.add["ppo", u, 2] = policy, -policy
        shop.add["oracle-list", u, 0], shop.add["oracle-list", u, 2] = static, -static
    shop.play(study={"d_L": (2, 4)}, pilot=True)
    return shop


@pytest.mark.parametrize("moved, same", [({"among": 3.0, "static": 2.0}, True), ({"policy": 0.004}, True), ({"policy": 3.0}, False)])
def test_the_open_files_do_not_tell_two_stores_apart_that_differ_in_closed_figures_only(tmp_path, moved, same):
    res = []
    for name, by in ("a", {}), ("b", moved):
        with pytest.MonkeyPatch.context() as patch:
            res.append(added(mirrored(tmp_path / name, patch, **by), ("H2", "H1", "H4")))
    assert (opens(res[0]) == opens(res[1])) == same
    assert json.dumps(res[0].closed, default=str) != json.dumps(res[1].closed, default=str), "the closed files do differ"


WITHOUT_WEAK = {("oracle", u, sku): -less for u in range(1, 9) for sku, less in ((2, 20), (3, 30))}  # no gap on `weak`
CLOSED_ALONE = {  # what both campaigns have otherwise than section 1's, and what the second one has beyond that; section 10 has the figure that moves
    "a second estimate": ({}, {(arm, 4, sku): more for arm in ("ppo", "heuristic", "llm-A") for sku, more in ((1, 20), (3, -20))}, "pto"),
    "a source on one pair": ({k: v for k, v in WITHOUT_WEAK.items() if k[1] > 1}, {("ppo", 1, 1): 2, ("ppo", 1, 2): -2, ("ppo", 2, 1): -2, ("ppo", 2, 2): 2}, None),
    "a source in one store": ({k: v for k, v in WITHOUT_WEAK.items() if k[1] > 4},
                              {(arm, u, sku): more for arm in ("ppo", "pto", "llm-A") for u, sku, more in ((3, 1, 1), (3, 2, -1), (6, 1, -3), (6, 2, 3))}, None)}


@pytest.mark.parametrize("both, second, lost", CLOSED_ALONE.values(), ids=CLOSED_ALONE)
def test_no_open_figure_tells_a_small_groups_value_on_one_stores_pairs(tmp_path, both, second, lost):
    """Event 4054, finding 6. Each moves a figure of the closed file and nothing in the open ones, the copy for a first closing note included."""
    res = []
    for name, more in ("a", {}), ("b", second):
        with pytest.MonkeyPatch.context() as patch:
            shop = S.Shop(tmp_path / name, patch)
            for key, value in [*both.items(), *more.items()]:
                shop.add[key] = shop.add.get(key, 0) + value
            shop.play(**(broken(lost) if lost else {}))
            res.append([added(shop), added(shop, first=True)])
    assert opens(res[0][0]) == opens(res[1][0]) and opens(res[0][1]) == opens(res[1][1])
    values = [split(x[0], "C2.2" if lost else "C2.1") for x in res]
    assert (values[0] == values[1]) == bool(lost) and json.dumps(res[0][0].closed, default=str) != json.dumps(res[1][0].closed, default=str)


def test_the_copy_does_not_tell_on_how_many_pairs_oracle_list_played_a_kind(tmp_path):
    """The same for D-0419 (4): `age-blind-3` on SKU 5 on 7 pairs in one campaign and on 5 in the other, `exact` elsewhere. Each kind keeps its number of items."""
    res = []
    for n in 7, 5:
        with pytest.MonkeyPatch.context() as patch:
            shop = S.Shop(tmp_path / str(n), patch)
            shop.plans |= {("oracle-list", u): (*["exact"] * 5, "age-blind-3" if u <= n else "exact") for u in range(1, 9)}
            shop.play()
            res.append((added(shop), added(shop, first=True)))
    assert opens(res[0][1]) == opens(res[1][1]) and opens(res[0][0]) != opens(res[1][0])


@pytest.mark.parametrize("families, zero, delta", [(("H2", "H1"), 35, 0), (("H2", "H1", "H4"), 35 + 2 * 11, 2 * 8)])
def test_how_many_secondary_intervals_there_are(whole, families, zero, delta):
    """A curve adds nine by source and the store's two slopes, which no other table counts, and H4b's eight against 0.05 (event 4047)."""
    rows = {r["null_value"]: (r["in_the_open_file"], r["in_the_closed_file_alone"]) for r in added(whole, families).tables["intervals_of_products"]}
    assert (rows["0"], rows.get("0.05", (0, 0)), rows["none"]) == ((zero - 13, 13), (delta, 0), (88 - 50, 50))


def test_the_counts_of_secondary_intervals_are_claims(whole):
    claims = added(whole).claims
    assert (claims["intervals_of_products.0.in_the_open_file"], claims["intervals_of_products.0.in_the_closed_file_alone"]) == ("22", "13")


# ------------------------------------------------------------------------------------------------------ 11. the fixed sentences
KIND = (
    "A score of 1 means as good as a planner that knows each item's true demand and cost parameters. It does not mean optimal. On 33.3% of the items on the test pairs, which gave 30.0% of the "
    "naive-to-oracle gap, that planner played an order-up-to rule with expiry-triggered markdowns, the same kind of rule as our tuned heuristic, set with the true parameters.")
NEVER = (
    "A score of 1 means as good as a planner that knows each item's true demand and cost parameters. It does not mean optimal. That planner may also play an order-up-to rule with expiry-triggered "
    "markdowns, the same kind of rule as our tuned heuristic, set with the true parameters. On the test pairs it chose no such rule at the start of an episode.")
ITEMS = (
    "On the test pairs, 20.0% of the naive-to-oracle gap came from items on which the naive rule lost money, and 80.0% from three of the fifty items. The naive rule re-orders every unit it writes "
    "off, so on short-lived items it keeps buying stock that spoils. To that extent, a score between 0 and 1 is a measure of not doing that.")
STATIC = (
    "A policy that set each SKU at its best static grid price would gain about 0.075 of the naive-to-oracle gap over list prices on these test pairs, with stock not limiting (range 0.050 to "
    "0.100), computed from the worlds' true parameters. Class H* cannot learn that gain, by construction (4.10). C2.1's difference was 0.107.")


def test_the_fixed_sentences_filled(found):
    assert said(found, "5.4 kinds") == [KIND] and said(found, "5.4 items") == [ITEMS]
    assert said(found, "S13") == [STILL] and row(found.closed["sentences"], place="S13")["text"] == STATIC


def of_sentences(res):
    return {k.removeprefix("sentences."): v for k, v in res.claims.items() if k.startswith("sentences.")}


def test_each_open_sentence_is_one_claim_as_a_whole(found):
    """13.2, D-0403. The page's list in section 11: S12's sentence is none, and S10's on C1 waits for the recount."""
    places = ["5.4 kinds", "5.4 items", "S13", "S14 C2.2", "S14 H4 pto d_L up", "S14 H4 pto f_S up", "S11 exact pricing share", "S10 C2.1", "S10 C2.2", "5.6", "8.4 d_L up", "S11",
              "S10 price label", *(f"S10 H4 heuristic {key} up {what}" for key in ("d_L", "f_S") for what in ("slope", "outermost level"))]
    of = {place: 2 if place == "S14 C2.2" else 1 for place in places}
    assert of_sentences(found) == {f"{place.replace(' ', '.')}.results.{i + 1}.of.{n}": said(found, place)[i] for place, n in of.items() for i in range(n)}
    assert {s["place"] for s in found.sentences if not s["place"].startswith("H")} == {*places, "S12", "S10 C1 llm-A"}
    assert found.claims["by_source.C2.1.difference.data.seeds_with_its_sign"] == "10 of 10"


def test_no_fixed_sentence_but_s12s_has_a_sign_that_tex_would_not_print():
    """Event 3798: the harness escapes % and _ alone."""
    fixed = [(name, text) for of in (P.SAYS, P.RULED, P.MINE) for name, text in of.items()]
    assert [name for name, text in fixed if A.NOT_AS_TYPED.search(re.sub(r"\{\w+\}", "", text))] == ["S12"]


OPEN_TABLES = {"by_source", "class_by_level", "exact_pricing_share", "gap", "gap_by_item", "gap_by_kind", "gap_over_profit", "intervals_of_products", "beside_the_pricing_share",
               "plans_of_oracle_list", "pricing_share", "products_held_to_the_bound", "rescored", "rescored_arms", "seed_values", "without_class"}
OF_LARGE = {"markdown_zero", "price_labels_by_source", "regimes_by_source", "small_gaps_by_source", "static_gain"}


@pytest.mark.parametrize("ten, tables", [(10, OPEN_TABLES), (2, OPEN_TABLES | OF_LARGE)])
def test_every_open_figure_of_a_table_is_a_claim(shop, monkeypatch, ten, tables):
    """13.2. T3.7d's claims_of() is the second implementation: it reads the printed tables, and here it has this part's names of a row."""
    monkeypatch.setattr(P, "TEN", ten)
    shop.add["oracle", 1, 5] = -46
    shop.play(study={"d_L": (2, 4), "f_S": (1.5, 2)}, pilot=True, versions=True, s8=True, **broken("ppo", 109))
    res = added(shop, ("H2", "H1", "H4"), both=True)
    mine = {name: [r for r in rows if not r.get("note", "").startswith("held back")] for name, rows in res.tables.items() if name in tables}
    monkeypatch.setattr(describe, "NAMES_OF_A_ROW", P.WHO)
    want = describe.claims_of(mine)
    words = {k: v for k, v in res.claims.items() if "_lies" in k}
    assert want == {k: v for k, v in res.claims.items() if k.split(".")[0] in tables and k not in words} and {k.split(".")[0] for k in want} == tables
    assert {k.split(".")[0] for k in words} == {"by_source", "without_class", "gap_by_kind", "gap_by_item"} and not any("llm-A" in k for k in words), "D43"
    assert (words["by_source.C2.1.difference.weak.interval_lies"], words["by_source.C2.1.difference.data.interval_lies_own_errors.ppo"]) == ("below zero", "above zero")
    assert want["rescored.lost_sale_penalty.0.5.C2.1.episodes_lost_to_own_errors.ppo"] == "1"
    assert ten == 10 or want["price_labels_by_source.P_test.data.ppo.share"] == "0.000"
    assert ("without_class.C2.2.estimate_own_errors.ppo" in want) == any(k.startswith("seed_values.S14.") for k in want) == (ten == 2), "S14's row for a large group has all"
    assert {k for k in want if k.startswith("class_by_level")} == {"class_by_level.f_S.up.0.combinations"}, "its count at the outermost level needs five items, whatever TEN is"


def test_with_enough_drawn_items_the_stores_static_gain_is_open_and_no_sources(whole, monkeypatch):
    """Section 10's row for 30, 12 and 8 items, with three in the place of ten: each source has two items, and four are drawn."""
    monkeypatch.setattr(P, "TEN", 3)
    res = added(whole)
    assert {r["group"]: r.get("mean") for r in res.tables["static_gain"]} == {"whole store": "0.075"} | dict.fromkeys(SOURCES)
    assert {r["group"]: r.get("mean") for r in res.tables["pricing_share"] if r["on"] == "test pairs"} == {"whole store": "0.175"} | dict.fromkeys(SOURCES)
    assert said(res, "S11") == [NOT_PUBLIC], "in the place of the split, though the store's S13 is open"
    assert {k: v for k, v in of_sentences(res).items() if k.startswith("S13")} == {
        "S13.results.1.of.2": STATIC, "S13.results.2.of.2": "A reader cannot recompute this gain from the public files (D-0307)."}


def test_a_sentence_that_has_no_pair_to_stand_on_says_so(shop):
    """7.5 prints S13's sentence beside C2.1 and S14's beside C2.2 always (event 4047). `oracle` earns less than `naive` on every pair."""
    shop.add |= {("oracle", u, 1): -500 for u in range(1, 9)}
    shop.play()
    res = added(shop)
    missing = "The sentence that belongs here ({}) is missing, because no pair was left in {}."
    assert (said(res, "S13"), said(res, "S14 C2.2")) == ([missing.format("S13", "C2.1")], [missing.format("S14", "C2.2")])
    assert of_sentences(res)["S13.results.1.of.1"] == said(res, "S13")[0]


@pytest.mark.parametrize("share, says", [(0, "0.0%"), (0.0004, "less than 0.1%"), (1e-9, "less than 0.1%"), (1e-14, "0.0%"), (0.0006, "0.1%"), (0.3333, "33.3%"), (0.9994, "99.9%"),
                                         (0.9996, "more than 99.9%"), (1 - 1e-9, "more than 99.9%"), (1 - 1e-14, "100.0%"), (1, "100.0%")])
def test_a_percentage_that_would_look_like_nothing_or_all(share, says):
    """Event 4047: a share of the items that is not zero does not read 0.0% in a sentence."""
    assert P.percent(share) == says


def test_the_sentence_if_the_planner_never_played_the_rule_and_without_markdowns(shop, monkeypatch):
    monkeypatch.setattr(S, "KINDS", {m: ("exact",) * 6 for m in (1, 3)})
    shop.play()
    assert said(added(shop), "5.4 kinds") == [NEVER]
    assert said(added(shop, markdowns=False), "5.4 kinds") == [NEVER.replace(" with expiry-triggered markdowns", "")]


def parts_of(template):
    """A template cut at its fields and at the ends of its sentences."""
    return [x for x in (part.strip(" .;,:()") for part in re.split(r"\{\w+\}|(?<=[.)]) ", template)) if x]


def test_every_fixed_sentence_is_in_the_protocol():
    """Each template of 5.4, 5.6, 7.5 and 8.4, cut at its fields."""
    text = " ".join((ROOT / "docs" / "RESEARCH_PROTOCOL.md").read_text().replace("`", "").split())
    for name, template in P.SAYS.items():
        for part in parts_of(template):
            assert part in text, (name, part)


def test_every_word_that_prof_stats_ruled_is_in_its_notes():
    """The words of S10's split, of the exact pricing share, of what stands where a figure is held back and of S14's second estimate: events 3453, 3534 and 3644,
    and D-0379, which has the last two as the integrity-auditor's note changed them. The name of the group `data` is no longer theirs (D-0549): the page has it."""
    ledger = [json.loads(line) for line in (ROOT / "harness" / "ledger" / "events.jsonl").read_text().splitlines()]
    notes = [e["data"]["text"] for e in ledger if e["seq"] in (3453, 3534, 3644) and e["actor"] == "prof-stats"]
    decisions = [f.read_text() for f in (ROOT / "docs" / "decisions").glob("D-0379-*.md")]
    assert (len(notes), len(decisions)) == (3, 1)
    review = (ROOT / "docs" / "reviews" / "task-T3.7e__prof-stats__r1.md").read_text()  # event 4047: "our planner"
    text = " ".join(" ".join([*notes, *decisions, review]).split())
    for name, template in P.RULED.items():
        for part in parts_of(template) if name != "data" else ():
            assert part in text, (name, part)


def test_every_word_of_mine_is_on_the_page_that_prof_stats_reads():
    page = " ".join((ROOT / "docs" / "review_responses" / "T3.7e-expected.md").read_text().replace("`", "").split())
    for name, template in (P.MINE | {"data": P.RULED["data"]}).items():
        for part in parts_of(template):
            assert part in page, (name, part)


def test_no_sentence_calls_an_elasticity_calibrated():
    """13.5: the paper "never uses the word for elasticities without "`<n_data>` of the 50 SKUs" beside it (D-0479)". No sentence here has that number (D-0549)."""
    assert not [name for of in (P.SAYS, P.RULED, P.MINE) for name, text in of.items() if "calibrated" in text]


def test_the_pages_list_names_places_that_the_code_has():
    """Section 13's column "Where" is what a reviewer goes by."""
    rows = re.findall(r"^\| (E\d+) \| .* \| ((?:`[\w.]+`(?:, )?)+) \| .*$", (ROOT / "docs" / "review_responses" / "T3.7e-expected.md").read_text(), re.MULTILINE)
    assert [name for name, _ in rows] == [f"E{i}" for i in range(1, 67)]
    for name, where in rows:
        for place in re.findall(r"`([\w.]+)`", where):
            owner, _, member = place.rpartition(".")
            assert hasattr(A if owner == "confirm" else getattr(P, owner) if owner else P, member), (name, place)


# --------------------------------------------------------------------------------------------- 12. what stops, and what is kept
def test_a_list_without_some_episodes_of_oracle_list_is_refused(shop):
    def short(lab):
        lab.lines[1] = [x for x in lab.lines[1] if (x["arm"], x["episodes"][0]["world_id"]) != ("oracle-list", W2)]
        the_list(lab, "shorter.jsonl")
    shop.play(listed=short, swap={("oracle-list", W2): lambda lab: None})
    with pytest.raises(R.Refused, match="oracle-list.*4 planned pairs.*8"):
        added(shop)


@pytest.mark.parametrize("close", [(1,), (1, 3)])
def test_no_profit_is_read_of_a_block_that_was_asked_for_and_is_not_closed(shop, close):
    """10.3. llm-A plays in block 3 and is above its bound there on one SKU."""
    shop.add["llm-A", 3, 4] = 18
    shop.play(close=close)
    if 3 in close:
        with pytest.raises(R.Refused, match="llm-A/S1-100-1/2/- *\\. A beaten bound"):
            added(shop, ("H2",), asked=(3,))
        return
    res = added(shop, ("H2",), asked=(3,))
    assert row(res.tables["products_held_to_the_bound"], on="the blocks read") == {
        "on": "the blocks read", "compared": 128, "without_a_bound": 0, "above": 0, "note": "block 3 is not closed, so no profit of it was read (10.3)"}
    assert not res.used & {run.id for run in shop.checked().log.runs.values() if run.arm == "llm-A"}
    assert row(res.closed["by_source"], comparison="C2.1", group="data")["estimate"] == about(0.19)


def test_constructed_files_give_no_figure_outside_a_test(whole):
    c = whole.checked()
    del c.log.config["constructed"]
    for reads in P.cases, P.exact_share, P.by_item:
        with pytest.raises(R.Refused, match="constructed"):
            reads(c, set())


def test_two_calls_give_the_same_and_keep_nothing(whole):
    first, second = (added(whole, ("H2", "H1")) for _ in range(2))
    assert opens(first) == opens(second) and json.dumps(first.closed, default=str) == json.dumps(second.closed, default=str) and first.used == second.used


# --------------------------------------------------------------------------------------- the whole run, through confirm.py's main
MINE = {"products_held_to_the_bound", "by_source", "seed_values", "pricing_share", "beside_the_pricing_share", "gap_over_profit", "exact_pricing_share", "static_gain", "rescored",
        "rescored_arms", "without_class", "gap", "gap_by_kind", "plans_of_oracle_list", "gap_by_item", "markdown_zero", "without_naives_losses", "intervals_of_products",
        "price_labels_by_source", "regimes_by_source"}


def the_program(monkeypatch):
    """The modules that `python -m analysis.confirm` hands to the run."""
    given = []
    with monkeypatch.context() as patch:
        patch.setattr(A, "main", lambda *, more: given.extend(more))
        runpy.run_module("analysis.confirm", run_name="__main__")
    return given


@pytest.mark.filterwarnings("ignore:.*found in sys.modules")
def test_no_module_of_the_analysis_is_missing_from_the_program(monkeypatch):
    """A run's files would not show that a part of 7.7 is missing. Section 12."""
    there = {f"analysis.{f.stem}" for f in (ROOT / "analysis").glob("*.py") if re.search(r"^def add\(", f.read_text(), re.MULTILINE)}
    given = [f"{add.__module__}.{add.__name__}" for add in the_program(monkeypatch)]
    assert given == ["analysis.describe.add", "analysis.products.add", "analysis.elasticity.add"] and {name.removesuffix(".add") for name in given} == there


def the_run(shop, monkeypatch, out, families):
    """A registered run of the program on constructed files. ({an open table's name: its rows}, its open files as one text, blobs/closed.json)"""
    used = sorted(added(shop, families, both=True).used)
    argv = ["tests", "--families", ",".join(families), *as_a_run(shop.lab, monkeypatch, out, used)]
    A.main(argv, constructed=True, more=the_program(monkeypatch))
    files = {f.relative_to(out).as_posix(): f.read_text() for f in out.rglob("*") if f.is_file()}
    closed = json.loads(files.pop("blobs/constructed_closed.json"))
    assert not any(name.startswith("blobs/") for name in files), "10.3's folder has this one file"
    tables = {name.removeprefix("tables/constructed_").removesuffix(".csv"): list(csv.DictReader(text.splitlines())) for name, text in files.items() if name.startswith("tables/")}
    return tables, "\n".join(files.values()), closed


@pytest.mark.filterwarnings("ignore:.*found in sys.modules")
def test_one_run_writes_every_file_and_a_copy_for_the_first_closing_note(shop, monkeypatch, tmp_path):
    lab = shop.play(study={"d_L": (2, 4)}, pilot=True, versions=True, dev=True, s8=True)
    lab.close(1, after=lab.decision("The first note was filed under the wrong task. No score of the block had been read."))
    shop.count_again()
    out = tmp_path / "out"
    tables, text, closed = the_run(shop, monkeypatch, out, ("H2", "H1", "H4"))
    assert MINE <= tables.keys() and {f"first_closing_note_{name}" for name in MINE} <= tables.keys()
    now, copy = (row(tables[name], comparison="C2.1", figure="difference", group="data") for name in ("by_source", "first_closing_note_by_source"))
    assert (now["estimate"], now["seeds_with_its_sign"]) == ("0.190", "10 of 10") and not copy.get("estimate") and not copy.get("seeds_with_its_sign")
    claims = json.loads((out / "constructed_claims.json").read_text())
    assert claims["by_source.C2.1.difference.data.estimate"] == "0.190" and claims["C2.1.difference"] == "0.107"
    assert closed["by_source"] == closed["first_closing_note"]["by_source"] and closed["sentences"][-1]["place"] == "S13"
    assert not {"arms_by_source", "without_class_by_pair"} & tables.keys() and "0.5233" not in text, "no arm's own NS on a source is in an open file"
    theirs = {f"S8 {r['first']} against {r['second']}" if r["list"] == "S8" else r["list"]: (r["difference"], r["difference_95"]) for r in tables["second_list"]}
    store = {r["comparison"]: (r["estimate"], r["interval_95"]) for r in tables["by_source"] if r["group"] == "whole store" and r["figure"] == "difference"}
    assert len(store) == 6 and store.items() <= theirs.items(), "C2.1, C2.2, C1 and S8's three, as T3.7d's part has them"
    by_sku, by_episode = ({r["on"]: (r["compared"], r["without_a_bound"]) for r in tables[name]} for name in ("products_held_to_the_bound", "dev_held_to_the_bound"))
    assert by_episode == {"pilot-v1": ("48", "0"), "dev-v1": ("128", "0")} and by_episode.items() <= by_sku.items()


def repaired(shop, monkeypatch, out, moved):
    """pto was above a bound under block 1's first closing note, and its run was made again. (the decision, the_run()'s, the tables of that note's copy)"""
    shop.add |= moved
    lab = shop.play()
    d = lab.decision("A fault in pto's order rule; its run is stale (10.6).")
    lab.config["stale"] = {runs_of(lab, "pto")[0]: lab.reviewed(d)}
    shop.add |= dict.fromkeys(moved, 0)
    lab.run("pto", W1, freezes={"arm:pto": "tree-pto", "test-worlds": C.TREE, "sim": "tree-new"})
    lab.close(1, after=d)
    tables, _, closed = the_run(shop, monkeypatch, out, ("H2", "H1"))
    return d, tables, closed, {name.removeprefix("first_closing_note_"): rows for name, rows in tables.items() if name.startswith("first_closing_note_")}


@pytest.mark.filterwarnings("ignore:.*found in sys.modules")
def test_an_episode_above_its_bound_that_was_repaired_leaves_this_part_in_the_copy_for_the_first_closing_note(shop, monkeypatch, tmp_path):
    """T3.7d's D44: there the episode has its decision, and what reads a bound is not available (section 12)."""
    d, tables, closed, copy = repaired(shop, monkeypatch, tmp_path / "out", {("pto", 3, 4): 182})
    assert MINE & tables.keys() == MINE & copy.keys() and copy["waits"] == tables["waits"]
    for found, gone, above, store in (tables, "0.819", "0", "0.152"), (copy, f"not available ({d})", "1", "0.038"):
        assert row(found["by_source"], comparison="C2.2", figure="difference", group="whole store")["estimate"] == store == row(
            tables["confirmatory" if found is tables else "first_closing_note"], comparison="C2.2")["difference"]
        assert row(found["beside_the_pricing_share"], on="test pairs")["oracle_NS_h"] == gone
        held = row(found["products_held_to_the_bound"], on="the blocks read")
        assert (held["compared"], held["above"]) == ("136", above)
    assert [row(x["by_source"], comparison="C2.2", figure="difference", group="edge")["estimate"] for x in (closed, closed["first_closing_note"])] == about(0.08, -0.375)


@pytest.mark.filterwarnings("ignore:.*found in sys.modules")
def test_a_refusal_in_the_copy_for_a_first_closing_note_takes_this_part_alone(shop, monkeypatch, tmp_path):
    """10.3 asks for the outcomes of the tests under that note. An item of pto was above its bound then, and its episode was not (section 12, E47)."""
    _, tables, closed, copy = repaired(shop, monkeypatch, tmp_path / "out", {("pto", 3, 4): 18, ("pto", 3, 1): -18})
    assert tables["first_closing_note"] == tables["confirmatory"] and row(tables["confirmatory"], comparison="C2.2")["difference"] == "0.152"
    assert [r for r in copy["waits"] if r not in tables["waits"]] == [
        {"what": "S10 to S14, 5.6's figures and both of 5.4's lists", "why": f"{STOP}pto/{W1}/2/-. A beaten bound is a fault to repair first (D-0345; event 3453, E26)"}]
    assert "per_arm" in copy and not MINE & copy.keys() and "first_closing_note" not in closed


@pytest.mark.filterwarnings("ignore:.*found in sys.modules")
def test_the_second_run_that_the_condition_on_e47_needs(shop, monkeypatch, tmp_path):
    """prof-stats' condition (event 4047): the case above again, and nothing changed in the configuration but one name under the key that the copy alone reads. No
    file of the run says anything else outside the copy, and this part is in the copy."""
    def outside(run):
        """{each file: its text}, without the copy, which has tables of its own and one key in the file of the groups and in the closed one."""
        files = {f.relative_to(run).as_posix(): f.read_text() for f in run.rglob("*") if f.is_file() and "first_closing_note" not in f.name}
        for name in "constructed_groups.json", "blobs/constructed_closed.json":
            files[name] = {k: v for k, v in json.loads(files[name]).items() if k != "first_closing_note"}
        return files
    d, before, closed, waits = repaired(shop, monkeypatch, tmp_path / "one", {("pto", 3, 4): 18, ("pto", 3, 1): -18})
    shop.lab.config["above_bound_first_note"] = {f"pto/{W1}/2/-": d}
    after, _, closed_after = the_run(shop, monkeypatch, tmp_path / "two", ("H2", "H1"))
    one, two = (outside(tmp_path / run) for run in ("one", "two"))
    assert one.keys() == two.keys() >= {"constructed_claims.json", "constructed_sentences.json", "constructed_result.json", "tables/constructed_reruns.csv"}
    assert [name for name in one if one[name] != two[name]] == []

    head, *rest = after["first_closing_note"]
    assert head["result"] == f"Before the repair under {d}: one episode was above the hindsight bound on an item alone (pto/{W1}/2/-)." and rest == before["first_closing_note"]
    assert {f"first_closing_note_{name}" for name in MINE & before.keys()} <= after.keys() - before.keys()
    assert after["first_closing_note_waits"] == before["waits"] != waits["waits"], "the row of what waits is gone"
    assert row(after["first_closing_note_reruns"], comparison="C2.2", how="NS_h")["mark"] == f"not available ({d})"
    for g, now, then in ("whole store", 0.151875, 0.151875), ("data", 0.256667, 0.279167), ("edge", 0.08, 0.035):
        assert [row(x["by_source"], comparison="C2.2", figure="difference", group=g)["estimate"] for x in (closed, closed_after["first_closing_note"])] == about(now, then), g
    small = [r for r in after["first_closing_note_by_source"] if r["group"] != "whole store"]
    assert small and all(r["note"] == TOO_FEW and not r["estimate"] for r in small), "else the two runs would give a small group's value on the repaired episode"


@pytest.mark.filterwarnings("ignore:.*found in sys.modules")
def test_that_second_run_stops_where_another_item_has_no_name(shop, monkeypatch, tmp_path):
    """Two episodes had an item above its bound at the first closing note, and one is named: this part cannot be in the copy, and the run stops and says why."""
    d, _, _, copy = repaired(shop, monkeypatch, tmp_path / "one", {("pto", u, k): more for u in (3, 4) for k, more in ((4, 18), (1, -18))})
    assert any(f"2 episodes are above the hindsight bound of their pairs: pto/{W1}/2/-, pto/{W1}/3/-. " in r["why"] for r in copy["waits"])
    shop.lab.config["above_bound_first_note"] = {f"pto/{W1}/2/-": d}
    with pytest.raises(R.Refused) as stop:
        the_run(shop, monkeypatch, tmp_path / "two", ("H2", "H1"))
    assert str(stop.value).startswith(f"`above_bound_first_note` names pto/{W1}/2/-, and it is for episodes that were above their bound on an item alone at a first closing note")
    assert str(stop.value).endswith(f". For that note: {STOP}pto/{W1}/3/-. A beaten bound is a fault to repair first (D-0345; event 3453, E26)")
    assert not (tmp_path / "two" / "tables").exists(), "nothing is written"


@pytest.mark.filterwarnings("ignore:.*found in sys.modules")
def test_one_run_under_the_fallback_names_no_reference_planner(shop, monkeypatch, tmp_path):
    lab = shop.play(pilot=True, versions=True)
    lab.config |= {"fallback": YES, "fallback_words": WORDS | OF_CONFIRM}
    _, text, closed = the_run(shop, monkeypatch, tmp_path / "out", ("H2", "H1"))
    assert not any(name in text + json.dumps(closed) for name in ("reference planner", "reference gap", "naive-to-oracle"))
    assert "On the test pairs, 19.4% of the gap between the naive rule and the hindsight bound came from items on which the naive rule lost money" in text


# ------------------------------------------------------------------------------------------------- 16. how the tests were tried
def test_what_the_program_for_small_changes_changes():
    """small_changes.py is started again before T3.7a freezes the file. By the names in its list it knows what is tried."""
    line = 'a = [d for d in e if d < 2 or f"{not d}"]'
    whole = 'd < 2 or f"{not d}"'
    found = small_changes.changes(f"{line}\nassert a\n")
    assert {k: new for k, (_, new) in found.items()} == {(what, old, 0, line): f"{line.replace(old, new)}\nassert a\n" for what, old, new in [
        ("operand 0 of Or gone", whole, "(f'{not d}')"), ("operand 1 of Or gone", whole, "(d < 2)"), ("the filter gone", whole, "(True)"),
        ("Lt -> LtE", "d < 2", "(d <= 2)"), ("Lt turned", "d < 2", "(d > 2)"), ("2 + 1", "2", "(3)")]}
    assert {frozenset(lines) for lines, _ in found.values()} == {frozenset({1})}, "nothing in a text or in an assert"
