"""What the rule on assumed elasticities asks for (protocol 13.5 and 8.6). The answers are in section 14 of docs/review_responses/T3.7f-expected.md, worked out by
hand before this file and before the code. Every store and every profit is constructed."""
import json

import constructed as C
import pytest
import stores as S
from arms import data
from test_products import row, said

from analysis import confirm as A
from analysis import describe
from analysis import elasticity as E
from analysis import products as P
from analysis import records as R

FACTORS = (1.0, 0.8, 0.6, 0.4)
FAR = (0.05, 0.15)  # the interval of a point whose interval the case does not name
A0, LAST, H = 0.10, "In the end", "tuned heuristic"
GONE = "The estimated lead over the tuned heuristic was gone at {} times the price response that we assumed ({}, 95% interval {}). By this estimate the lead rests on that assumption."
ZERO = "The interval includes zero, so this is an estimate and not an established loss of the lead."
ABOVE = ("The estimated lead over the tuned heuristic stayed above zero at all 3 levels. {} That does not show that the lead would hold at the price responses that the "
         "sales suggest.")
SIGNS = ("The estimated difference from the tuned heuristic changed sign more than once as the price response weakened ({}). The lead was not found at every weaker "
         "response, and we give no single point at which it ends.")
NOT_ABOVE = ("On the pairs of this curve the estimated difference from the tuned heuristic was not above zero even without the shift ({}), so the curve cannot say whether "
             "the lead rests on the price response that we assumed.")
NOMINAL = "Measured against the same pairs' gap without shift:"
CASE_A = [0.10, (0.06, 0.02, 0.10), (0.03, -0.01, 0.07), (0.01, -0.04, 0.06)]
CASE_C = [0.10, (0.04, 0.00, 0.08), (-0.01, -0.05, 0.03), (-0.05, -0.09, -0.01)]


def points(values):
    return [(s, *(v if isinstance(v, tuple) else (v, *FAR))) for s, v in zip(FACTORS, values, strict=True)]


# ------------------------------------------------------------------------------------------------- the rule
def items(perishable, others):
    """{source: how many} of the perishable and of the other items."""
    source = [s for of in (perishable, others) for s, n in of.items() for _ in range(n)]
    return source, [3] * sum(perishable.values()) + [0] * sum(others.values())


@pytest.mark.parametrize("perishable, others, applies", [
    ({"data": 8, "weak": 5, "edge_inelastic": 7}, {"data": 12, "edge_inelastic": 8, "edge_elastic": 4, "wrong_sign": 6}, True),
    ({"data": 5, "weak": 5}, {"data": 20, "edge_inelastic": 20}, False),
    ({"data": 9, "weak": 11}, {"data": 21, "weak": 9}, True), ({"data": 21, "weak": 9}, {"data": 9, "weak": 11}, True), ({}, {"data": 26, "weak": 24}, False)])
def test_when_the_rule_applies(perishable, others, applies):
    assert E.assumed(*items(perishable, others))["applies"] is applies


def test_the_three_counts():
    found = E.assumed(*items({"data": 8, "weak": 5, "edge_inelastic": 7}, {"data": 12, "edge_inelastic": 8, "edge_elastic": 4, "wrong_sign": 6}))
    assert (found["n"], found["rest"], found["strong"], found["edge"]) == (50, 30, 21, 25)


# ------------------------------------------------------------------------------------------------- the four sentences
@pytest.mark.parametrize("values, expected", [
    (CASE_A, [ABOVE.format("At 2 of them the 95% interval includes zero.")]),
    ([0.10, (0.06, 0.02, 0.10), (0.05, 0.01, 0.09), (0.04, 0.01, 0.07)], [ABOVE.format("At none of them does the 95% interval include zero.")]),
    (CASE_C, [GONE.format("0.600", "-0.010", "-0.050 to 0.030"), ZERO]),
    ([0.10, (0.04, 0.00, 0.08), (-0.03, -0.05, -0.01), (-0.06, -0.09, -0.03)], [GONE.format("0.600", "-0.030", "-0.050 to -0.010")]),
    ([0.10, -0.01, 0.02, 0.03], [SIGNS.format("-0.010, 0.020, 0.030")]), ([0.10, -0.02, 0.03, -0.04], [SIGNS.format("-0.020, 0.030, -0.040")]),
    ([-0.02, 0.03, 0.04, 0.05], [NOT_ABOVE.format("-0.020")]),
    ([0.10, 0.05, 0.02, (0.0, -0.02, 0.02)], [GONE.format("0.400", "0.000", "-0.020 to 0.020"), ZERO])], ids="abcdefgh")
def test_the_sentence_on_the_lead(values, expected):
    assert E.on_the_lead(H, points(values), points(values)) == [" ".join(expected)]


@pytest.mark.parametrize("own, nominal, more", [
    (CASE_C, [0.10, 0.05, 0.01, (-0.02, -0.06, 0.02)], [f"{NOMINAL} {GONE.format('0.400', '-0.020', '-0.060 to 0.020')} {ZERO}"]),
    (CASE_C, [0.10, 0.05, -0.02, -0.03], []), (CASE_A, [0.10, 0.09, 0.08, 0.07], []),
    (CASE_A, [0.10, 0.09, 0.08, (-0.01, -0.05, 0.03)], [f"{NOMINAL} {GONE.format('0.400', '-0.010', '-0.050 to 0.030')} {ZERO}"])])
def test_the_nominal_scale_has_its_own_sentence_where_it_leads_elsewhere(own, nominal, more):
    assert E.on_the_lead(H, points(own), points(nominal))[1:] == more


def test_every_sentence_is_in_the_protocol():
    text = " ".join((R.ROOT / "docs" / "RESEARCH_PROTOCOL.md").read_text().replace("`", "").split())
    for name, template in E.WORDS.items():
        for part in E.FIELD.split(template) if name not in ("held back", "not here", "transfer gap") else ():
            assert part.strip(" .;,()") in text, name


# ------------------------------------------------------------------------------------------------- in the result
def store(root, monkeypatch, weak=True, levels=(0.7, 0.5), cut=False, less=0):
    """T3.7e's constructed store, in which ppo earns 7.5 or more above the heuristic on every pair, and pto 12 less than that. weak: 4 of its 6 items are not `data`,
    else none. The kit's shift study goes up, so its two entries of the configuration are turned round."""
    sources = {} if weak else {w: {"source": ["data"] * 6} for w in C.WORLDS}
    shop = S.Shop(root, monkeypatch, sources)
    shop.add = {("ppo", u, 0): -less for u in range(1, 9)} if less else {}
    lab = shop.play(study={"d_L": (2, 4)} if cut else {"s_b": levels})
    if not cut:
        (_, d), config = lab.config["counts"]["levels"], lab.config
        config["counts"]["levels"] = [{"s_b down": len(levels)}, d]
        config["cut"] = {k: next(iter(config["cut"].values())) for k in {*config["cut"], "s_b up"} - {"s_b down"}}
    return shop


def added(shop, families=("H2", "H4")):
    c = shop.checked(families)
    res = A.results(c, families)
    c = A.fallback(A.of_closed_blocks(c))
    for add in (describe.add, P.add, E.add):
        add(res, c)
    return res


ABSTRACT = ("In the simulated store, price response is set by our assumption for 4 of the 6 products. For 2 of them it is stronger than the sales data suggest, which may favour "
            "methods that set prices, our trained policies included.")
READING = ("For the 2 SKUs set at a band edge, the level without shift is our assumption and not the estimate. So a break-even here, or the lack of one, is a distance from what "
           "we assumed and not from what the sales suggest.")


def test_what_stands_in_the_result_where_the_rule_applies(tmp_path, monkeypatch):
    res = added(store(tmp_path, monkeypatch))
    abstract = [x["text"] for x in res.sentences if x["where"] == "abstract"]
    at = abstract.index(ABSTRACT)
    assert abstract.count(ABSTRACT) == 1 and next(x for x in res.sentences if x["place"] == "H2" and x["where"] == "abstract")["text"] == abstract[at + 1]
    assert said(res, "H4 heuristic s_b down").count(READING) == said(res, "H4 pto s_b down").count(READING) == 1
    text = said(res, "H2 elasticity")
    assert text[0].startswith("These levels put the policies trained on the assumed price response into a store with a weaker one.") and "down to 0.500 times it" in text[0]
    assert res.studies["C2.1"].main.lead == res.studies["C2.2"].main.lead == "ahead"
    assert [("tuned heuristic" in t, "tuned planner" in t) for t in text[1:3]] == [(True, False), (False, True)] and all("at all 2 levels" in t for t in text[1:3])
    assert "is held back: by the rule of this study" in text[3] and len(text) == 4 and not any(ch.isdigit() for ch in text[3])


def test_the_figures_beside_h2_are_those_of_the_curves(tmp_path, monkeypatch):
    res = added(store(tmp_path, monkeypatch))
    rows = res.tables["beside_h2_elasticity"]
    for other in ("heuristic", "pto"):
        points = A.point_rows(res.curves[other]["s_b down"])
        assert [(r["level"], r["factor"], r["estimate"], r["interval_95"]) for r in rows if r["against"] == other and r["what"] == "level"] == [
            (p["level"], p["factor"], p["own"], p["own_95"]) for p in points] and len(points) == 3
        for comparison in ("C2.1" if other == "heuristic" else "C2.2", f"H4 {other} s_b down"):
            mine = [r for r in rows if r["what"] == f"{comparison} by source"]
            there = [r for r in res.tables["by_source"] if r["comparison"] == comparison and r["figure"] in ("difference", "outermost_own", "outermost_nominal")]
            assert mine and [(r["group"], r["figure"], r["estimate"]) for r in mine] == [(r["group"], r["figure"], r.get("estimate", "")) for r in there]
    assert "T6.3" in row(rows, what="ppo-ref's transfer gap at the outermost level")["note"]


def test_the_level_has_its_own_scale_first_and_the_nominal_one_second():
    """At the second level the gap is twice as large: the lead is 0.10 of it, and 0.20 of the gap without shift."""
    d = data([[0.6, 0.6]] * 8, [[0.5, 0.5]] * 8, x=(0.0, 0.5), gap=[[1.0, 2.0]] * 8)
    x = A.curve(d, A.compare(data([0.6] * 8, [0.5] * 8), 0.0125), "s_b", "down")
    assert [[round(p[1], 9) for p in scale] for scale in E.points(x)] == [[0.1, 0.1], [0.1, 0.2]]


def test_no_sentence_on_a_lead_that_is_not_there(tmp_path, monkeypatch):
    shop = store(tmp_path, monkeypatch, less=40)
    res = added(shop)
    assert "ahead" not in (res.studies["C2.1"].main.lead, res.studies["C2.2"].main.lead)
    assert not any("lead" in t or "not above zero" in t for t in said(res, "H2 elasticity")[1:])


def test_nothing_of_it_where_the_rule_does_not_apply(tmp_path, monkeypatch):
    res = added(store(tmp_path, monkeypatch, weak=False))
    assert said(res, "H2 elasticity") == [] and "beside_h2_elasticity" not in res.tables
    assert not any("set by our assumption" in x["text"] or "set at a band edge" in x["text"] for x in res.sentences)


def test_a_curve_that_was_cut(tmp_path, monkeypatch):
    shop = store(tmp_path, monkeypatch, cut=True)
    d = shop.lab.config["cut"]["s_b down"]
    text = said(added(shop), "H2 elasticity")
    assert text == [f"The levels with a weaker price response have no result (its runs were cut, {d}), so we cannot say whether the lead over the {arm} rests on the price "
                    "response that we assumed." for arm in ("tuned heuristic", "tuned planner")]


def test_a_run_without_h4_says_what_is_not_here(tmp_path, monkeypatch):
    res = added(store(tmp_path, monkeypatch), ("H2",))
    assert said(res, "H2 elasticity") == [] and any(x["what"] == "the elasticity-down levels beside H2" for x in res.tables["waits"])


@pytest.mark.parametrize("note, why", [("held back", "fewer than ten items of the sales data"), ("one store", "the pairs of one store alone"), (None, None)])
def test_the_reason_of_a_split_that_is_held_back(tmp_path, monkeypatch, note, why):
    shop = store(tmp_path, monkeypatch)
    c = shop.checked(("H2", "H4"))
    res = A.results(c, ("H2", "H4"))
    res.tables["by_source"] = [{"comparison": "H4 pto s_b down", "figure": "outermost_own", "group": "edge", "note": note and P.MINE[note]}]
    E.add(res, A.fallback(A.of_closed_blocks(c)))
    held = [t for t in said(res, "H2 elasticity") if "is held back" in t]
    text = (f"The split of the levels against the tuned planner by the source of the items' price elasticity is held back: by the rule of this study no figure is printed that "
            f"rests on {why}, or from which such a figure would follow.")
    assert held == ([text] if why else [])


def test_worlds_that_do_not_share_their_sources_are_refused(tmp_path, monkeypatch):
    shop = S.Shop(tmp_path, monkeypatch, {C.WORLDS[1]: {"source": ["data"] * 6}})
    shop.play()
    with pytest.raises(R.Refused, match="do not share their items' elasticity sources"):
        E.sources(shop.checked(("H2",)), set())


def test_a_world_file_that_is_not_the_records_is_refused(tmp_path, monkeypatch):
    shop = store(tmp_path, monkeypatch)
    c = shop.checked(("H2", "H4"))
    file = tmp_path / C.path_of(C.WORLDS[1])
    file.write_text(json.dumps(json.loads(file.read_text()) | {"holding_rate": 0.1}))
    with pytest.raises(R.Refused, match="another sha256"):
        E.sources(c, set())
