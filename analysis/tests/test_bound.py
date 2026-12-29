"""An arm above the hindsight bound (D-0345; event 3453, E26), and the bound in the place of the reference planner (5.4's fallback). The answers are in
sections 14 and 11 of docs/review_responses/T3.7d-expected.md, written before the code."""
import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

import constructed as C
import numpy as np
import pytest
from campaigns import PAIRS, W1, W2, as_a_run, checked, put, said, tier2, whole
from test_results import the_size_of_the_constructed_design, twice  # noqa: F401

from analysis import confirm as A
from analysis import records as R

EPISODE = f"ppo/{W1}/2/103"
MADE = ("NS_h", "raw", "share", "iqm", "world")  # the reruns that a campaign without a missing episode has


def with_one_above(root, profit=250.1, bound=250.0):
    """Section 1's campaign, and the policy of training seed 103 earns `profit` on pair 2."""
    def play(lab):
        lab.run("ppo", W1, tseed=103, change=put(profit=lambda i, k: profit if i == 2 else 168.5))
    return whole(root, swap={(103, W1): play, ("hindsight", W1): lambda lab: lab.run("hindsight", W1, change=put(hindsight_bound=bound))})


def table(out, name):
    with open(out / "tables" / f"constructed_{name}.csv", newline="") as f:
        return list(csv.DictReader(f))


def answer(A, lab, out, more=(), **config):
    """What a run of this copy of confirm.py gives, or the words with which it refuses. After a refusal nothing is on disk."""
    kept, lab.config = lab.config, lab.config | config
    try:
        c = checked(lab)
        res = A.results(c, ("H2",))
        for add in more:
            add(res, c)
        A.write(res, c, sorted(res.used), out, constructed=True, more=more)
    except R.Refused as e:
        assert not out.exists()
        return str(e)
    finally:
        lab.config = kept
    return {"res": res, "reruns": {(r["comparison"], r["how"]): r for r in table(out, "reruns")}, "checks": json.loads((out / "constructed_checks.json").read_text())}


# --------------------------------------------------------------------------------------------- 14: the five cases
def test_an_episode_above_the_bound_stops_the_run(tmp_path):
    lab = with_one_above(tmp_path / "lab")
    d, other = lab.decision("The episode above the bound was examined."), f"ppo/{W1}/3/103"
    fallback = {"fallback": d, "fallback_words": WORDS}
    for i, config in enumerate(({}, {"above_bound": {other: d}}, fallback, {"above_bound": {EPISODE: d}} | fallback)):
        said = answer(A, lab, tmp_path / str(i), **config)
        assert isinstance(said, str) and EPISODE in said and "250" not in said, "it names the episode and gives no profit"
        assert said.startswith("one episode is above the hindsight bound of its pair") and ("4.5" in said) == ("fallback" in config)
    said = answer(A, lab, tmp_path / "idle", above_bound={EPISODE: d, other: d})
    assert other in said and EPISODE not in said and "no episode there is above the bound" in said
    assert "D-0999" in answer(A, lab, tmp_path / "unknown", above_bound={EPISODE: "D-0999"})


def test_with_a_decision_no_episode_leaves_and_no_figure_reads_the_bound(tmp_path):
    lab = with_one_above(tmp_path / "lab")
    d = lab.decision("The episode above the bound was examined.")
    found, gone = answer(A, lab, tmp_path / "out", above_bound={EPISODE: d}), f"not available ({d})"
    res = found["res"]
    for name, estimate in (("C2.1", 0.2452), ("C2.2", 0.3452)):
        s = res.studies[name]
        assert (s.main.n, s.main.lead, s.main.estimate) == (8, "ahead", pytest.approx(estimate))
        assert set(s.reruns) == set(MADE) and s.reruns["NS_h"].n == 0
        row = found["reruns"][name, "NS_h"]
        assert (row["pairs"], row["mark"], row["difference"], row["interval"]) == ("0", gone, "", "")
    assert res.verdicts["H2"] == "supported" and res.above == {EPISODE}
    words = f"This could not be checked with the hindsight bound in the normaliser, which is not available ({d})."
    assert [said(res, "H2", where).count(words) for where in ("results", "abstract")] == [1, 1], "D9: where the yes stands, in the abstract too"
    assert not (tmp_path / "out" / "tables" / "constructed_pairs_left_out.csv").exists(), "this rerun leaves no pair out, since it is not made"

    whole_bound = answer(A, with_one_above(tmp_path / "higher", bound=260.0), tmp_path / "as before")  # the same profits, and nothing is above
    for key, row in whole_bound["reruns"].items():
        assert key[1] == "NS_h" or row == found["reruns"][key], "the other reruns stay as they are"
    assert whole_bound["reruns"]["C2.1", "NS_h"]["difference"] != ""


def played_again(lab, arm, d, **kw):
    """The one run of this arm on W1 is stale by d, and it is played again with the repaired simulator. The old run."""
    old, = (e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == arm and W1 in " ".join(e["data"]["cmd"])
            and (kw.get("tseed") is None or e["data"]["cmd"][-1] == str(kw["tseed"])))
    lab.config["stale"] |= {old: lab.reviewed(d)}
    lab.run(arm, W1, freezes={f"arm:{arm}": f"tree-{arm}", "test-worlds": C.TREE, "sim": "tree-new"}, **kw)
    return old


@pytest.mark.parametrize("arm, copy", [("ppo", (0.2452, 0.3452)), ("hindsight", (0.235, 0.335))])
def test_an_episode_above_its_bound_under_the_first_closing_note(tmp_path, arm, copy):
    """Section 14, cases 6 and 7: the result has nothing above a bound, and 10.3 and 4.5 ask for the outcomes before the repair too."""
    lab = with_one_above(tmp_path / "lab") if arm == "ppo" else with_one_above(tmp_path / "lab", profit=168.5, bound=174.0)
    d = lab.decision("A fault that a profit above its bound showed; the run is stale (10.6).")
    old = played_again(lab, arm, d, **({"tseed": 103, "change": put(profit=168.5)} if arm == "ppo" else {"change": put(hindsight_bound=250.0)}))
    lab.close(1, after=d)
    out = tmp_path / "out"
    now, gone = answer(A, lab, out), f"not available ({d})"
    then = {(r["comparison"], r["how"]): r for r in table(out, "first_closing_note_reruns")}
    for name, estimate, before in zip(("C2.1", "C2.2"), (0.235, 0.335), copy, strict=True):
        assert now["res"].studies[name].main.estimate == pytest.approx(estimate) and now["reruns"][name, "NS_h"]["difference"] != ""
        row = next(r for r in table(out, "first_closing_note") if r["comparison"] == name)
        assert (row["pairs"], float(row["difference"])) == ("8", pytest.approx(before, abs=5e-4))
        assert (then[name, "NS_h"]["mark"], then[name, "NS_h"]["difference"]) == (gone, "") and then[name, "raw"]["difference"] != ""
    over = [EPISODE] if arm == "ppo" else [f"{a}/{W1}/{i}/{k}" for a, k in (("hindsight", "-"), ("oracle", "-"), ("ppo", 109)) for i in range(4)]
    head, *rest = table(out, "first_closing_note")
    many = "one episode was" if arm == "ppo" else "12 episodes were"
    assert (head["family"], head["comparison"], head["result"]) == ("H2", "", f"Before the repair under {d}: {many} above the hindsight bound ({', '.join(over)}).")
    assert [r["comparison"] for r in rest] == [r["comparison"] for r in table(out, "confirmatory")]
    assert [(r["run_id"], r["now"]) for r in table(out, "first_closing_note_runs")] == [(old, f"stale by {d}")]
    assert "no episode there is above the bound" in answer(A, lab, tmp_path / "named", above_bound={EPISODE: d}), "case 5: the result has none"

    row, = answer(A, lab, tmp_path / "fallback", fallback=d, fallback_words=WORDS) and table(tmp_path / "fallback", "first_closing_note")
    assert row["comparison"] == "none" and "above the hindsight bound" in row["result"] and "4.5" in row["result"], "case 8"


ITEM, OTHER, KEY = f"ppo/{W1}/1/103", f"ppo/{W1}/3/103", "above_bound_first_note"
STOP = "one episode is above the hindsight bound of its pair: {}. A beaten bound is a fault to repair first (D-0345; event 3453, E26)"
USE = ("`above_bound_first_note` names {}, and it is for episodes that were above their bound on an item alone at a first closing note and that `above_bound` does not name "
       "(T3.7e, E47)")


def an_item_too(root):
    """T3.7e's E47: the run of training seed 103 was stale and was played again. Under the first closing note EPISODE was above its bound, and ITEM was on one of
    its items alone. (the laboratory, the decision)"""
    lab = with_one_above(root)
    d = lab.decision("A fault that a profit above its bound showed; the run is stale (10.6).")
    played_again(lab, "ppo", d, tseed=103, change=put(profit=168.5))
    lab.close(1, after=d)
    return lab, d


def named(A, lab, d, root):
    """What a run gives with these names in its configuration: the words with which it refuses, or (the mark of its own rerun with NS_h, whether that rerun has a
    figure, what stands at the head of the copy)."""
    def found(i, names, still=False, both=False, aside=False):
        def add(res, c):  # as products.add holds each item against its own bound. still: ITEM is above it now as well. aside: a refusal takes this part alone
            try:
                A.hold_to_bound(res, c, {ITEM} if still or c.records["ppo", W1, 2, 103]["profit"] > 250 else set())
            except R.Refused as e:
                if not (aside and res.first):
                    raise
                res.tables["waits"] = [{"what": "this part", "why": str(e)}]
        ran = answer(A, lab, root / str(i), (add,), **({KEY: names} | ({"above_bound": names} if both else {})))
        if isinstance(ran, str):
            return ran
        rerun = ran["reruns"]["C2.1", "NS_h"]
        return rerun["mark"], bool(rerun["difference"]), [r["result"] for r in table(root / str(i), "first_closing_note") if not r["comparison"]]
    return {"the item": found(0, {ITEM: d}), "and two more": found(1, dict.fromkeys((ITEM, EPISODE, OTHER), d)), "another": found(2, {OTHER: d}),
            "with no such decision": found(3, {ITEM: "D-0999"}), "above it now too": found(4, {ITEM: d}, still=True),
            "so under both keys": found(5, {ITEM: d}, still=True, both=True), "another, and that part steps aside": found(6, {OTHER: d}, aside=True)}


def test_a_name_that_the_copy_for_the_first_closing_note_alone_reads(tmp_path):
    """Section 12 of T3.7e's page. The run itself is what it is without that key, and a name there that covers nothing is refused."""
    lab, d = an_item_too(tmp_path / "lab")
    before, why = f"Before the repair under {d}: one episode was above the hindsight bound", ". For that note: "
    assert named(A, lab, d, tmp_path) == {
        "the item": ("", True, [f"{before} ({EPISODE}).", f"{before} on an item alone ({ITEM})."]),
        "and two more": USE.format(f"{EPISODE}, {OTHER}"),
        "another": USE.format(OTHER) + why + STOP.format(ITEM),
        "with no such decision": USE.format(ITEM) + why + "the configuration names D-0999, which is not a decision in the ledger",
        "above it now too": STOP.format(ITEM),
        "so under both keys": USE.format(ITEM),
        "another, and that part steps aside": USE.format(OTHER) + why + STOP.format(ITEM)}
    reads = {(r["comparison"], r["how"]): r["mark"] for r in table(tmp_path / "0", "first_closing_note_reruns")}
    assert reads["C2.1", "NS_h"] == f"not available ({d})" and not reads["C2.1", "raw"], "in the copy the bound is not available"


def test_that_key_lets_no_episode_through_and_is_for_nothing_where_there_is_no_copy(tmp_path):
    lab = with_one_above(tmp_path / "lab")
    d = lab.decision("The episode above the bound was examined.")
    assert answer(A, lab, tmp_path / "new key", **{KEY: {EPISODE: d}}) == answer(A, lab, tmp_path / "no key") == STOP.format(EPISODE)
    assert answer(A, lab, tmp_path / "one note", **{KEY: {ITEM: d}}, above_bound={EPISODE: d}) == (
        USE.format(ITEM) + ". For that note: no block that is read has a second closing note")


def test_the_head_of_the_copy_has_a_line_for_each_decision():
    assert A.before_the_repair({"b": "D-0903", "c": "D-0902", "a": "D-0903"}) == [
        "Before the repair under D-0902: one episode was above the hindsight bound (c).", "Before the repair under D-0903: 2 episodes were above the hindsight bound (a, b)."]
    assert A.before_the_repair({}) == []


def test_an_episode_that_a_decision_lets_through_in_both_states(tmp_path):
    """Case 2, and block 1 is closed twice with nothing played between."""
    lab = with_one_above(tmp_path / "lab")
    d = lab.decision("The bound's fault cannot be repaired.")
    lab.close(1, after=lab.decision("The first note was filed under the wrong task. No score of the block had been read."))
    out = tmp_path / "out"
    assert answer(A, lab, out, above_bound={EPISODE: d})["reruns"]["C2.1", "NS_h"]["mark"] == f"not available ({d})"
    for name in ("reruns", "training_seeds"):
        assert table(out, f"first_closing_note_{name}") == table(out, name)
    assert table(out, "first_closing_note") == table(out, "confirmatory")


def test_an_episode_above_its_bound_that_something_else_took_away(tmp_path):
    """Its run is not stale: a decision left it out. The row names it, as before."""
    lab = with_one_above(tmp_path / "lab")
    c, d = checked(lab), lab.decision("Constructed.")
    lab.config["stale"] = {c.records["ppo", W2, 2, 103]["run_id"]: d}
    assert A.repaired_since(checked(lab), c) == {}, "the run of another episode"
    lab.config["stale"] = {c.records["ppo", W1, 2, 103]["run_id"]: d}
    assert A.repaired_since(checked(lab), c) == {EPISODE: d}


def test_what_is_compared_with_the_bound(tmp_path):
    assert not A.above(250 + 1e-9, 250.0) and A.above(250.1, 250.0) and A.above(250 + 1e-5, 250.0) and not A.above(249.0, 250.0)
    assert not A.above(0.0, 0.0) and A.above(-1.0, -1.1)
    lost = whole(tmp_path / "lost", swap={("hindsight", W1): twice("hindsight", 2)}, excused={1: f"hindsight/{W1}/2/-:machine-lost"})
    checks = answer(A, lost, tmp_path / "1")["checks"]
    assert checks["held_to_the_bound"] == {"compared": 7 * 15, "without_a_bound": 14, "above": []}, "five arms and ten seeds on a pair"

    def second_block(lab):
        for w, s in PAIRS:
            lab.run("pac-A", w, (s,), change=put(profit=999.0))
    lab = whole(tmp_path / "open", later=second_block)
    res = A.results(checked(lab, blocks=(2,)), ("H2",))
    assert res.above == set(), "10.3: a block that is not closed has no profit read"
    lab.close(2)
    with pytest.raises(R.Refused, match="8 episodes are above the hindsight bound"):
        A.results(checked(lab, blocks=(2,)), ("H2",))


def test_the_mode_checks_compares_nothing(tmp_path, monkeypatch):
    lab, out = with_one_above(tmp_path / "lab"), tmp_path / "out"
    A.main(["checks", *as_a_run(lab, monkeypatch, out, ["R-x"]), "--blocks", "1"], constructed=True)
    assert "held_to_the_bound" not in json.loads((out / "constructed_checks.json").read_text())


# ------------------------------------------------------------------------------------------ 14: the planted faults
FAULTS = {  # what is wrong: (the words of confirm.py, what replaces them)
    "no comparison": ("return profit > bound + 1e-8 * max(1.0, abs(profit))", "return False"),
    "the rerun is made although the bound is not available": ("np.full_like(bound, np.nan) if gone else bound", "bound"),
    "a name covers every episode": ("over = sorted(found - named.keys())", "over = sorted(() if named else found)"),
    "the fallback passes like the rest": ('named = {} if c.log.config.get("fallback") else c.log.config.get("above_bound", {})',
                                          'named = c.log.config.get("above_bound", {})'),
    "a name that covers nothing is accepted": ('idle = sorted(config.get("above_bound", {}).keys() - res.above)', "idle = []"),
    # the key that the copy alone reads
    "that key lets through what is above its bound now": ('else c.log.config.get("above_bound", {})\n',
                                                          'else c.log.config.get("above_bound", {}) | c.log.config.get("above_bound_first_note", {})\n'),
    "that key takes the bound from the run itself": ('named = set(c.log.config.get("above_bound", {}).values())',
                                                     'named = {*c.log.config.get("above_bound", {}).values(), *c.log.config.get("above_bound_first_note", {}).values()}'),
    "the copy does not read that key": (' | log.config.get("above_bound_first_note", {})', ""),
    "a name there that covers nothing is accepted": ("if idle := sorted(names.keys() - then.above.difference(", "if idle := sorted(set() - then.above.difference("),
    "a name there for a whole episode is accepted": (".difference(whole, ", ".difference("),
    "a name under both keys is accepted": ('.difference(whole, c.log.config.get("above_bound", {}))', ".difference(whole)"),
    "the refusal does not say why there is no such copy": ('before or "no block that is read has a second closing note"', '""'),
    "nor why a part of it is missing": ('x["why"] for x in then.tables.get("waits", []) if x not in res.tables.get("waits", [])', "()"),
    "nor that there is no second note": ('before or "no block that is read has a second closing note"', "before"),
    "the head of the copy does not name the item's repair": (', *before_the_repair(on_an_item, " on an item alone")', "")}


def cases(A, lab, d, root):
    """Section 14's five answers in short, as this copy of confirm.py gives them."""
    other = f"ppo/{W1}/3/103"
    configs = ({}, {"above_bound": {EPISODE: d}}, {"above_bound": {other: d}}, {"above_bound": {EPISODE: d}, "fallback": d, "fallback_words": WORDS},
               {"above_bound": {EPISODE: d, other: d}})
    found = [answer(A, lab, root / str(i), **config) for i, config in enumerate(configs)]
    return [x if isinstance(x, str) else [x["reruns"].get(("C2.1", "NS_h"), {}).get(what) for what in ("mark", "difference")] for x in found]


def test_each_planted_fault_makes_an_answer_wrong(tmp_path):
    lab, (repaired, by) = with_one_above(tmp_path / "lab"), an_item_too(tmp_path / "repaired")
    d, source = lab.decision("The episode above the bound was examined."), Path(A.__file__).read_text()

    def found(A, root):
        return cases(A, lab, d, root), named(A, repaired, by, root / "named"), answer(A, lab, root / "one note", **{KEY: {ITEM: d}}, above_bound={EPISODE: d})
    right = found(A, tmp_path / "right")
    assert [isinstance(x, str) for x in right[0]] == [True, False, True, True, True] and right[0][1] == [f"not available ({d})", ""]
    assert [isinstance(x, str) for x in right[1].values()] == [False] + 6 * [True] and isinstance(right[2], str)
    for i, (name, (old, new)) in enumerate(FAULTS.items()):
        assert source.count(old) == 1, name
        file = tmp_path / f"faulty{i}.py"
        file.write_text(source.replace(old, new))
        spec = importlib.util.spec_from_file_location(file.stem, file)
        faulty = sys.modules[file.stem] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(faulty)
        faulty.TEST_WORLDS, faulty.TEST_SEEDS = 2, 4
        assert found(faulty, tmp_path / file.stem) != right, name


# ----------------------------------------------------------------------------------------- 11: the fallback of 5.4
WORDS = {"a reference planner that knows the true demand and cost parameters": "an upper bound that knows each day's demand in advance",  # constructed
         "the reference gap": "the gap to that bound", "reference arms": "arms that set the scale"}


def under_the_fallback(root, *parts, words=WORDS, **kw):
    lab = whole(root, *parts, **kw)
    lab.config |= {"fallback": lab.decision("The reference planner failed its validity check; the bound takes its place (4.5, 5.4)."), "fallback_words": words}
    return lab


def without_the_planner(lab):
    C.lists(lab, arms=("naive", "hindsight", "heuristic", "pto"))


def never_played(root):
    lab = C.base(root, listed=without_the_planner, swap={("oracle", w): None for w in C.WORLDS})
    lab.config |= {"fallback": lab.decision("The planner is not played (4.5)."), "fallback_words": WORDS}
    return lab


def test_the_bound_takes_the_planners_place(tmp_path):
    for lab in (under_the_fallback(tmp_path / "played"), never_played(tmp_path / "never")):
        c = checked(lab)
        res = A.results(c, ("H2",))
        s, runs = res.studies["C2.1"], {r["run_id"]: r["arm"] for r in (e["data"] for e in lab.events if e["type"] == "run_start")}
        assert (s.main.n, s.main.estimate, s.main.ends) == (8, pytest.approx(23.5 / 150), pytest.approx((0.14, 0.52 / 3)))
        assert "NS_h" not in s.reruns and s.reruns["share"].estimate == pytest.approx(0.094) and s.left_out == []
        assert {runs[r] for r in res.used} == {"naive", "hindsight", "heuristic", "pto", "ppo"}, "the planner's episodes are read by nothing"
        out = tmp_path / f"out {lab.root.name}"
        A.write(res, c, sorted(res.used), out, constructed=True)
        assert "a reference planner" not in (out / "constructed_sentences.json").read_text()
        first = json.loads((out / "constructed_sentences.json").read_text())[0]["text"]
        assert " closed more of the gap between a naive rule and an upper bound that knows each day's demand in advance than both " in first
        assert {r["how"] for r in table(out, "reruns")} == {"raw", "share", "iqm", "world"}


def test_a_missing_bound_leaves_the_gap_unknown_and_has_its_own_reason(tmp_path):
    lab = under_the_fallback(tmp_path, swap={("hindsight", W1): twice("hindsight", 3)}, excused={1: f"hindsight/{W1}/3/-:machine-lost"})
    s = A.results(checked(lab), ("H2",)).studies["C2.1"]
    assert s.main.n == 7 and s.left_out == [{"pair": (W1, 3), "level": 0, "reason": "no episode of hindsight"}]


def test_the_share_is_named_after_the_bound(tmp_path):
    """D18. On pair 3 naive loses 2000 and the heuristic earns 240. The policies lead by NS, where that pair weighs 1/2250 and two sign vectors of 256
    reach the mean. By the share it weighs 1/250, and they do not lead. So the sentence names that rerun."""
    odd = {("naive", 3): -2000.0, ("heuristic", 3): 240.0}
    lab = under_the_fallback(tmp_path / "lab", profit=lambda arm, i, k=0: odd.get((arm, i), C.profit(arm, i, k)))
    c = checked(lab)
    res = A.results(c, ("H2",))
    A.write(res, c, sorted(res.used), tmp_path / "out", constructed=True)
    text = (tmp_path / "out" / "constructed_sentences.json").read_text()
    assert "profit as a share of the hindsight bound's without shift" in text and "reference planner" not in text


def test_a_sentence_without_the_decisions_words_is_refused(tmp_path):
    lab = under_the_fallback(tmp_path / "lab", words={"the reference gap": "the gap to that bound"})
    c = checked(lab)
    res = A.results(c, ("H2",))
    with pytest.raises(R.Refused, match="reference planner.*fallback_words") as e:
        A.write(res, c, sorted(res.used), tmp_path / "out", constructed=True)
    assert not (tmp_path / "out").exists()
    assert not any(x["text"][:30] in str(e.value) for x in res.sentences) and not re.search(r"\d\.\d\d|supported|tuning", str(e.value)), "no outcome (D53)"
    lab.config["fallback"] = "D-0999"
    with pytest.raises(R.Refused, match="D-0999"):
        A.results(checked(lab), ("H2",))


@pytest.mark.parametrize("what, at", [
    ({"second_list": [{"says": "a"}, {"says": "b"}, {"list": "S3", "says": "0.235 of the reference gap"}]}, "second_list, 3, says"),
    ({"sentences": [{"place": "H2", "where": "results", "text": "0.235 of the reference gap"}]}, "sentences, H2 (results), text"),
    ({"claims": {"sentences.H2.results.1.of.2": "0.235 of the reference gap"}}, "claims, sentences.H2.results")])
def test_the_refusal_names_the_place_and_not_the_text(what, at):
    """D53: section 11's three places. How many sentences stand in a place can tell an outcome too."""
    with pytest.raises(R.Refused) as e:
        A.reworded(what, {"fallback": "D-0901"})
    assert str(e.value) == f"under the fallback a text still says 'reference gap', and `fallback_words` has nothing for it (4.5). It stands in {at}"


def test_7_8s_record_divides_by_the_bound():
    """Section 6 of T3.7b's page: differences of 0 and 0.2 in turn. A bound at twice the planner's gap halves them, and with them sigma."""
    def row(arm, i, profit, k=None):
        return {"arm": arm, "world_id": f"D{i // 5}", "eval_seed": 1000 + i % 5, "train_seed": k, "profit": profit, "hindsight_bound": 200.0, "world_family": "dev"}
    rows = [r for i in range(30) for r in (row("naive", i, 0.0), row("hindsight", i, 190.0), row("heuristic", i, 50.0), row("pto", i, 50.0),
                                           *(row("ppo", i, 50.0 + 20 * (i % 2), k) for k in C.PPO))]
    found = A.sensitivity_records(rows, ("H2",), {"fallback": "D-0001"})["C2.1"]
    assert found["sigma"] == pytest.approx(0.1017095 / 2, abs=1e-7) and found["dev_pairs"] == 30
    with pytest.raises(R.Refused, match="no record of oracle"):
        A.sensitivity_records(rows, ("H2",), {})
    rows[2]["profit"] = 201.0
    with pytest.raises(R.Refused, match="one episode is above the hindsight bound of its pair: heuristic/D0/1000/-") as e:
        A.sensitivity_records(rows, ("H2",), {"fallback": "D-0001"})
    assert "201" not in str(e.value)


@pytest.mark.parametrize("campaign", [under_the_fallback, never_played])
def test_the_program_hands_the_modules_the_bound_in_the_planners_place(tmp_path, monkeypatch, campaign):
    lab, seen = campaign(tmp_path / "lab"), []
    lab.close(1, after=lab.decision("The first note was filed under the wrong task. No score of the block had been read."))
    inputs = sorted(A.results(checked(lab), ("H2",)).used)
    A.main(["tests", *as_a_run(lab, monkeypatch, tmp_path / "out", inputs), "--families", "H2"], constructed=True,
           more=(lambda res, c: seen.append((res.first, c.records["oracle", W1, 0, None]["profit"])),))
    assert seen == [(False, 250.0), (True, 250.0)]


def test_the_fallback_changes_no_record_that_it_was_given(tmp_path):
    lab = under_the_fallback(tmp_path, tier2())
    c = checked(lab, ("H2", "H1"), (2,))
    before = {k: dict(r) for k, r in c.records.items()}
    one = A.fallback(c)
    two = A.fallback(one)
    assert c.records == before and one.records == two.records and one.log is c.log
    assert {one.records["oracle", *pair, None]["profit"] for pair in PAIRS} == {250.0} and one.records["oracle", W2, 1, None]["run_id"] == c.records["hindsight", W2, 1, None]["run_id"]
    del lab.config["fallback"]
    assert A.fallback(c) is c and np.isclose(c.records["oracle", W1, 0, None]["profit"], 200.0)
