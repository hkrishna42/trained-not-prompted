"""What protocol 13.5's rule on assumed elasticities asks of the analysis (D-0479, D-0510, D-0550): the abstract's sentence, 8.6's reading note beside both
elasticity directions, and beside H2's result the figures of elasticity down with the sentence on what they say of the lead. analysis/confirm.py's main calls
add(res, c) in the run that makes the confirmatory tests, after products.add, whose split by source is repeated here as it was let out.

The expected answers are in docs/review_responses/T3.7f-expected.md, section 14. No figure is worked out here a second time and none is a test: the levels are
those of 8.4's points, and the counts of the SKUs' sources come from the world files."""
import json
import re

from analysis import confirm as A
from analysis import products as P
from analysis import records as R
from storegym.world import EDGE

STRONGER = ("edge_inelastic", "wrong_sign")  # 13.5: assumed stronger than the estimate says
TUNED = {"heuristic": "tuned heuristic", "pto": "tuned planner"}
CURVE, PLACE, TABLE = "s_b down", "H2 elasticity", "beside_h2_elasticity"
FIELD = re.compile(r"\{\w+\}")
HELD = {P.MINE["held back"]: "fewer than ten items of the sales data", P.MINE["one store"]: "the pairs of one store alone"}  # what products.py says of a row: why
WORDS = {
    "abstract": "In the simulated store, price response is set by our assumption for {rest} of the {n} products. For {strong} of them it is stronger than the sales data "
                "suggest, which may favour methods that set prices, our trained policies included.",
    "reading": "For the {edge} SKUs set at a band edge, the level without shift is our assumption and not the estimate. So a break-even here, or the lack of one, is a distance "
               "from what we assumed and not from what the sales suggest.",
    "levels": "These levels put the policies trained on the assumed price response into a store with a weaker one. They weaken the response of all {n} SKUs by the same factor, "
              "down to {last} times it, and do not put each SKU at its own estimate. With the suspected stockout days kept, the fitted response of the two larger departments "
              "is weaker still. So these levels do not cover all that the sales may say. ppo-ref shows, at the outermost level only, with three training seeds and as a "
              "secondary result, what a policy trained at the weaker response does. No run trains a policy at the estimates themselves.",
    "not above": "On the pairs of this curve the estimated difference from the {arm} was not above zero even without the shift ({first}), so the curve cannot say whether the "
                 "lead rests on the price response that we assumed.",
    "gone": "The estimated lead over the {arm} was gone at {factor} times the price response that we assumed ({estimate}, 95% interval {interval}). By this estimate the lead "
            "rests on that assumption.",
    "zero": "The interval includes zero, so this is an estimate and not an established loss of the lead.",
    "signs": "The estimated difference from the {arm} changed sign more than once as the price response weakened ({estimates}). The lead was not found at every weaker "
             "response, and we give no single point at which it ends.",
    "above": "The estimated lead over the {arm} stayed above zero at all {levels} levels. {some} That does not show that the lead would hold at the price responses that the "
             "sales suggest.",
    "some": "At {k} of them the 95% interval includes zero.", "none": "At none of them does the 95% interval include zero.",
    "no result": "The levels with a weaker price response have no result ({reason}), so we cannot say whether the lead over the {arm} rests on the price response that we "
                 "assumed.",
    "nominal": "Measured against the same pairs' gap without shift:",
    # the protocol has no words for these three (D-0550 for the first)
    "held back": "The split of the levels against the {arm} by the source of the items' price elasticity is held back: by the rule of this study no figure is printed that "
                 "rests on {what}, or from which such a figure would follow.",
    "not here": "this run does not make H4's tests, whose curves they are",
    "transfer gap": "missing here: the program of T6.3 works it out, from ppo-ref's own runs"}


def assumed(source, shelf_life):
    """13.5's rule and its counts. source, shelf_life: of each SKU. It applies if more than half are not `data`, over all or in one of P30's two classes."""
    kept = [s != "data" for s in source]
    classes = kept, *([k for k, life in zip(kept, shelf_life, strict=True) if bool(life) is perishable] for perishable in (True, False))
    return {"n": len(source), "rest": sum(kept), "strong": sum(s in STRONGER for s in source), "edge": sum(s in EDGE for s in source),
            "applies": any(2 * sum(x) > len(x) for x in classes)}


def sources(c, used):
    """(the elasticity source of each SKU, its shelf life), which every world that naive played has to share."""
    found, seen = {}, set()
    for r in (r for k, r in c.records.items() if k[0] == "naive"):
        run = c.log.runs[r["run_id"]]
        file = R.ROOT / next(w for w, k in run.episodes if k[1:] == R.place(r))
        used.add(run.id)
        if file in seen:
            continue
        seen.add(file)
        if not file.is_file() or R.sha(file) != r["world_sha256"]:
            raise R.Refused(f"the world file of {R.show((run.arm, *R.place(r)))} is gone or has another sha256 than its record")
        skus = R.evidence([json.loads(file.read_text())], file, "constructed" in c.log.config)[0]["skus"]
        found[tuple(skus["source"]), tuple(life > 0 for life in skus["shelf_life"])] = r["world_id"]
    if len(found) != 1:
        raise R.Refused(f"the worlds that naive played do not share their items' elasticity sources and classes: {', '.join(found.values()) or 'there is none'}")
    return next(iter(found))


def points(x):
    """8.4's points of a curve on the level's own scale and on the nominal one: [(the factor of the price response, the estimate, the ends of its 95% interval)]."""
    s = A.scored(x.data)
    return [[(A.location(x.family, x.direction, size), float(A.over_pairs(d[:, j])), *A.ends(d[:, j], A.POINTS)) for j, size in enumerate(x.data.x)] for d in (s.own, s.nominal)]


def what_they_say(arm, found):
    """(which of 8.6's four sentences applies, with the level that it names, and the sentence). found: as points() has it for one scale."""
    below = [estimate <= A.TIE for _, estimate, _, _ in found]
    with_zero = [(lo is None or lo <= 0) and (hi is None or hi >= 0) for _, _, lo, hi in found]
    if below[0]:
        return (1, 0), WORDS["not above"].format(arm=arm, first=A.num(found[0][1]))
    if not any(below):
        k = sum(with_zero[1:])
        return (4, 0), WORDS["above"].format(arm=arm, levels=len(found) - 1, some=WORDS["some"].format(k=k) if k else WORDS["none"])
    j = below.index(True)
    if not all(below[j:]):
        return (3, 0), WORDS["signs"].format(arm=arm, estimates=", ".join(A.num(p[1]) for p in found[1:]))
    factor, estimate, *interval = found[j]
    text = WORDS["gone"].format(arm=arm, factor=A.num(factor), estimate=A.num(estimate), interval=A.span(interval))
    return (2, j), f"{text} {WORDS['zero']}" if with_zero[j] else text


def on_the_lead(arm, own, nominal):
    """8.6's sentence by the level's own scale and, if the nominal scale leads to another of the four or to another first level, that one's."""
    (case, text), (other, second) = what_they_say(arm, own), what_they_say(arm, nominal)
    return [text, *([f"{WORDS['nominal']} {second}"] if other != case else [])]


def figures(res, curves):
    """The figures that 8.6 has printed a second time beside H2. products.py's rows come as it let them out."""
    rows = [{"what": "level", "against": other, "level": p["level"], "factor": p["factor"], "estimate": p["own"], "interval_95": p["own_95"]}
            for other, x in curves.items() for p in A.point_rows(x)]
    for other in TUNED:
        for comparison in ("C2.1" if other == "heuristic" else "C2.2", f"H4 {other} {CURVE}"):
            rows += [{"what": f"{comparison} by source", "against": other, **{k: r.get(k, "") for k in ("figure", "group", "estimate", "interval_95", "note")}}
                     for r in res.tables.get("by_source", []) if r["comparison"] == comparison and r["figure"] in ("difference", "outermost_own", "outermost_nominal")]
    return [*rows, {"what": "ppo-ref's transfer gap at the outermost level", "against": "", "note": WORDS["transfer gap"]}]


def add(res, c):
    """What this module puts into the result of the run that makes the confirmatory tests, if the rule applies."""
    if "H2" not in res.verdicts:
        return
    source, perishable = sources(c, res.used)
    found = assumed(source, perishable)
    if not found["applies"]:
        return
    texts = {name: WORDS[name].format(**{k: found[k] for k in ("n", "rest", "strong", "edge")}) for name in ("abstract", "reading")}

    def say(place, text):
        res.sentences.append({"place": place, "where": "results", "text": text})
    first = next(i for i, x in enumerate(res.sentences) if x["place"] == "H2" and x["where"] == "abstract")
    res.sentences.insert(first, {"place": "13.5 elasticity", "where": "abstract", "text": texts["abstract"]})  # after the framing ones, before the outcome's
    for other, by_key in res.curves.items():
        for key in by_key:
            if key.startswith("s_b "):
                say(f"H4 {other} {key}", texts["reading"])
    if "H4" not in res.verdicts:
        res.tables["waits"] = [*res.tables.get("waits", []), {"what": "the elasticity-down levels beside H2", "why": WORDS["not here"]}]
        return
    curves = {other: x for other in TUNED if (x := res.curves[other].get(CURVE)) and x.main.n}
    if curves:
        say(PLACE, WORDS["levels"].format(n=found["n"], last=A.num(A.location("s_b", "down", next(iter(curves.values())).data.x[-1]))))
        res.tables[TABLE] = figures(res, curves)
    for other, name in (("heuristic", "C2.1"), ("pto", "C2.2")):
        if res.studies[name].main.lead != "ahead":
            continue
        if other in curves:
            for text in on_the_lead(TUNED[other], *points(curves[other])):
                say(PLACE, text)
        else:
            cut = c.log.config.get("cut", {}).get(CURVE)
            say(PLACE, WORDS["no result"].format(arm=TUNED[other], reason=f"its runs were cut, {cut}" if cut else "no pair of the curve was left"))
    for other in curves:
        notes = {r.get("note") for r in res.tables.get("by_source", []) if r["comparison"] == f"H4 {other} {CURVE}"}
        for what in (why for note, why in HELD.items() if note in notes):
            say(PLACE, WORDS["held back"].format(arm=TUNED[other], what=what))
