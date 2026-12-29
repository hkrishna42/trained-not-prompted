"""One registered run makes everything that 7.7 asks of T3.8: what the other modules of analysis/ add to confirm.py's result (T3.7d, T3.7e). The
answers are in section 16 of docs/review_responses/T3.7d-expected.md, written before the code."""
import json
import os
import re
import runpy
import subprocess
import sys
from collections import Counter
from types import SimpleNamespace

import constructed as C
import pytest
from campaigns import (
    DEV_PAIRS,
    as_a_run,
    dev,
    inputs,
    loops,
    one_shift_level,
    pilot,
    registered,
    s8,
    s9,
    small_models,
    tier2,
    whole,
)
from test_bound import WORDS
from test_results import checked, table, the_size_of_the_constructed_design  # noqa: F401

from analysis import confirm as A
from analysis import describe as D
from analysis import elasticity
from analysis import products as P
from analysis import records as R

W1, _ = C.WORLDS
S8 = f"{W1}.constrained"


def with_s8(root):
    """Section 1's campaign and the heuristic on one of S8's worlds, which no confirmatory result reads. (lab, the ID of that run)"""
    def listed(lab):
        lab.line(1, "heuristic", S8, C.SEEDS, campaign="tier1-v1", base_world_id=W1, pricing_regime="constrained")
        C.lists(lab)
    made = []
    return C.base(root, listed=listed, later=lambda lab: made.append(lab.run("heuristic", S8)["run_id"])), *made


def add(res, c):
    """Another module of the run. It reads records of `c` and puts what it found into the one result."""
    found = {k: r for k, r in c.records.items() if k[1] == S8}
    res.used |= {r["run_id"] for r in found.values()}
    res.tables["extra"] = [{"episodes": len(found), "notes": len(R.closing_notes(c.log, (1,))[1])}]
    res.claims["extra.episodes"] = str(len(found))
    res.sentences.append({"place": "extra", "where": "results", "text": "A sentence of another module."})
    res.groups["extra"] = {"items": 50}


def read(out, name):
    return json.loads((out / f"constructed_{name}.json").read_text())


def files(out):
    return {f.relative_to(out).as_posix() for f in out.rglob("*") if f.is_file()}


def test_the_inputs_are_asked_once_over_all_that_the_run_reads(tmp_path):
    lab, s8 = with_s8(tmp_path)
    c = checked(lab, ("H2",))
    res = A.results(c, ("H2",))
    own = sorted(res.used)
    assert s8 not in own
    with pytest.raises(R.Refused, match=f"{s8} is an input, and none of its records enters a result"):
        A.write(res, c, [*own, s8], tmp_path / "unread", constructed=True)
    A.write(res, c, own, tmp_path / "alone", constructed=True)
    add(res, c)
    with pytest.raises(R.Refused, match=f"a record of {s8} enters a result, and it is not an input"):
        A.write(res, c, own, tmp_path / "missing", constructed=True)
    assert not (tmp_path / "unread").exists() and not (tmp_path / "missing").exists(), "nothing is written before the inputs are checked"
    A.write(res, c, [*own, s8], tmp_path / "all", constructed=True)

    assert files(tmp_path / "all") - files(tmp_path / "alone") == {"tables/constructed_extra.csv", "constructed_groups.json"}
    assert table(tmp_path / "all", "extra") == [{"episodes": "4", "notes": "1"}]
    assert read(tmp_path / "all", "claims") == read(tmp_path / "alone", "claims") | {"extra.episodes": "4"}
    assert read(tmp_path / "all", "sentences") == read(tmp_path / "alone", "sentences") + res.sentences[-1:]
    assert read(tmp_path / "all", "groups") == {"extra": {"items": 50}}
    for name in ("confirmatory", "reruns", "training_seeds"):
        assert table(tmp_path / "all", name) == table(tmp_path / "alone", name)
    assert s8 in {r["run_id"] for r in table(tmp_path / "alone", "other_official_runs")} - {r["run_id"] for r in table(tmp_path / "all", "other_official_runs")}


def test_what_may_not_be_public_goes_to_one_file_of_its_own(tmp_path):
    lab, _ = with_s8(tmp_path)
    c = checked(lab, ("H2",))
    res = A.results(c, ("H2",))
    res.closed["held back"] = [{"items": 3}]
    A.write(res, c, sorted(res.used), tmp_path / "out", constructed=True)
    assert [x for x in files(tmp_path / "out") if x.startswith("blobs/")] == ["blobs/constructed_closed.json"]
    assert json.loads((tmp_path / "out" / "blobs" / "constructed_closed.json").read_text()) == {"held back": [{"items": 3}]}


def test_every_table_of_the_run_stands_there_a_second_time_as_under_the_first_closing_note(tmp_path):
    """10.3: a block with a second closing note. D27: the outcomes are all tables of the run."""
    lab, _ = with_s8(tmp_path)
    lab.close(1, after=lab.decision("The first note was filed under the wrong task. No score of the block had been read."))
    c = checked(lab, ("H2",))
    res = A.results(c, ("H2",))
    add(res, c)
    marks = []
    A.write(res, c, sorted(res.used), tmp_path / "out", constructed=True, more=(add, lambda then, _: marks.append(then.first)))
    assert marks == [True] and not res.first, "event 3514: a module knows that it fills the second copy"
    now, then = table(tmp_path / "out", "extra"), table(tmp_path / "out", "first_closing_note_extra")
    assert now == [{"episodes": "4", "notes": "2"}] and then == [{"episodes": "4", "notes": "1"}], "the second call sees the state at the first note"
    assert read(tmp_path / "out", "groups") == {"extra": {"items": 50}, "first_closing_note": {"extra": {"items": 50}}}


def test_the_program_calls_the_modules_that_it_is_given(tmp_path, monkeypatch):
    lab, s8 = with_s8(tmp_path)
    inputs, out = sorted({*A.results(checked(lab, ("H2",)), ("H2",)).used, s8}), tmp_path / "out"
    A.main(["tests", *as_a_run(lab, monkeypatch, out, inputs), "--families", "H2"], constructed=True, more=(add,))
    assert table(out, "extra") == [{"episodes": "4", "notes": "1"}] and read(out, "result")["inputs"] == inputs


@pytest.mark.parametrize("fallback", [False, True])
def test_the_modules_get_the_records_of_closed_blocks_alone(tmp_path, monkeypatch, fallback):
    """10.3: block 3 is asked for and has no closing note. Its episodes are held to nothing, so no module can read them, or that a decision counts one as missing."""
    lab = C.base(tmp_path, close=(1,), swap={("llm-A", W1, 0): lambda lab: lab.run("llm-A", W1, (0,), campaign="llm-v1", fails_in=0)})
    lab.config["decisions"].append({"id": lab.decision("The retry is left out (10.4)."), "stop": "10.4", "runs": [], "episode": f"llm-A/{W1}/0/-",
                                    "outcome": "the episode is missing", "known": False})
    if fallback:
        lab.config |= {"fallback": lab.decision("The reference planner is not available (4.5)."), "fallback_words": WORDS}
    c, given = checked(lab, ("H2",)), []
    assert ("llm-A", W1, 0, None) in R.check(R.load(lab.ledger, lab.runs, lab.save(), constructed=True), (1, 3)).missing
    A.main(["tests", *as_a_run(lab, monkeypatch, tmp_path / "out", sorted(A.results(c, ("H2",)).used)), "--families", "H2", "--blocks", "3"], constructed=True,
           more=(lambda res, c: given.append(c),))
    seen, = given
    assert {k[0] for k in seen.records} == {"naive", "oracle", "hindsight", "heuristic", "pto", "ppo"} and seen.closed.keys() == {1, 3} and seen.closed[3]
    assert not any(k[0] == "llm-A" for k in seen.missing) and (seen.records["oracle", W1, 0, None]["profit"] == 250.0) == fallback


def test_the_copy_under_the_first_closing_note_goes_the_same_way(tmp_path):
    lab = C.base(tmp_path, close=(1,))
    lab.close(1, after=lab.decision("The first note was filed under the wrong task. No score of the block had been read."))
    c, given = R.check(R.load(lab.ledger, lab.runs, lab.save(), constructed=True), (1, 3)), []
    res = A.results(c, ("H2",))
    A.write(res, c, sorted(res.used), tmp_path / "out", constructed=True, more=(lambda then, c: given.append((then.first, {k[0] for k in c.records})),))
    assert given == [(True, {"naive", "oracle", "hindsight", "heuristic", "pto", "ppo"})]


def finished_twice(root, closed=(1, 3)):
    """llm-A finished its first episode in a run that then failed, and its retry counts."""
    def twice(lab):
        run = lab.run("llm-A", W1, (0,), campaign="llm-v1")
        lab.events[-1]["data"]["exit"] = 1
        lab.retry(run)
        lab.run("llm-A", W1, (0,), campaign="llm-v1")
    return C.base(root, swap={("llm-A", W1, 0): twice}, close=closed)


@pytest.mark.parametrize("closed, rows", [((1, 3), [("llm-A/S1-100-1/0/-", "0.200", "0.200")]), ((1,), [])])
def test_no_score_of_an_open_block_among_the_records_that_do_not_count(tmp_path, closed, rows):
    """Block 3 is read beside H2's."""
    lab = finished_twice(tmp_path, closed)
    c = R.check(R.load(lab.ledger, lab.runs, lab.save(), constructed=True), (1, 3))
    assert [(r["episode"], r["NS"], r["NS_that_counts"]) for r in A.tables_of(A.results(c, ("H2",)), c)["records_not_used"]] == rows


WAITS = "days on which a fallback acted: not yet counted again ({})"


def test_every_row_with_a_models_score_says_that_the_fallback_days_wait(tmp_path):
    """Event 3534: "wherever a model's score or H1 stands in that run". No row that has nothing of a model says it."""
    lab = finished_twice(tmp_path)
    c = checked(lab, ("H2", "H1"))
    found = A.tables_of(A.results(c, ("H2", "H1")), c)
    for name, of, n in (("confirmatory", {"C1 llm-A"}, 1), ("training_seeds", {"C1 llm-A"}, 2), ("reruns", {"C1 llm-A"}, 5)):
        with_words = [r for r in found[name] if r.get("not_yet") == WAITS.format("T4.9")]
        assert {r["comparison"] for r in with_words} == of and len(with_words) == n and len(found[name]) > n, name
    assert [r["not_yet"] for r in found["records_not_used"]] == [WAITS.format("T4.9")]
    lab.config["recount_models"] = {"llm-v1": lab.decision("The fallback days of llm-v1 are counted again (T4.9).")}
    c = checked(lab, ("H2", "H1"))
    assert not [r for rows in A.tables_of(A.results(c, ("H2", "H1")), c).values() for r in rows if "not_yet" in r]


def without_the_words(tables):
    """The rows with a figure of a model arm's play that do not say that its fallback days wait. The tuning attempts are counted from the ledger."""
    plain = [(name, {k: v for k, v in r.items() if v != "" and k != "not_yet"}, r.get("not_yet")) for name, rows in tables.items() if name != "attempts" for r in rows]
    return [(name, r) for name, r, words in plain if not words and re.search(r"\b(llm|sft)-", " ".join(map(str, (*r, *r.values())))) and D.claims_of({"x": [r]})]


def test_no_table_has_a_models_figure_without_the_words(tmp_path):
    """Section 12: the reference gap is small on a pair that the models played too. Until T4.9 their rows wait, and the other arms' do not."""
    lab = whole(tmp_path, tier2(), profit=lambda arm, i, k=0: 105.0 if (arm, i) == ("oracle", 0) else C.profit(arm, i, k))
    played = {"naive": "0.000", "oracle": "1.000", "hindsight": "30.000", "heuristic": "10.000", "pto": "8.000", "ppo": "14.000", "pac-A": "2.000"}
    models, runs = {"llm-A": "4.000", "llm-A-practice": "6.000"}, [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["campaign"] == "llm-v1"]
    note = lab.note(f"Fallback days counted again: {', '.join(runs)}.", "integrity-auditor")["seq"]
    for entries, wait in (({}, True), ({"llm-v1": note}, False)):
        lab.config["recount_models"] = entries
        c = R.check(R.load(lab.ledger, lab.runs, lab.save(), constructed=True), (1, 2, 3))
        res = A.results(c, ("H2", "H1"))
        D.add(res, c)
        tables = A.tables_of(res, c)
        for where in ("P_test", "P_LLM"):
            small = [r for r in tables["small_gaps"] if r["on"] == where]
            assert {r["arm"]: (r["pair"], r["D"], r["median_D"], r["NS"]) for r in small} == {arm: (f"{W1}/0", "5.0", "100.0", x) for arm, x in (played | models).items()}
            assert {r["arm"]: r["not_yet"] for r in small if r["not_yet"]} == (dict.fromkeys(models, WAITS.format("T4.9")) if wait else {}) and len(small) == 9
            assert {k: v for k, v in res.claims.items() if k.startswith(f"small_gaps.{where}.") and k.endswith(".NS")} == {
                f"small_gaps.{where}.{arm}.{W1}/0.NS": x for arm, x in (played if wait else played | models).items()}
        assert {r["arm"] for r in tables["profile"] if r["not_yet"]} == ({*models} if wait else set())
        assert without_the_words(tables) == [] if wait else {name for name, _ in without_the_words(tables)} >= {"confirmatory", "profile", "small_gaps", "second_list"}


@pytest.mark.filterwarnings("ignore:.*found in sys.modules")
def test_the_program_gives_this_tasks_module_to_the_run(monkeypatch):
    """The module that runs is the one that the others import, so a refusal of theirs is one of its own."""
    given = []
    monkeypatch.setattr(A, "main", lambda *, more: given.append(more))
    runpy.run_module("analysis.confirm", run_name="__main__")
    assert given == [(D.add, P.add, elasticity.add)]  # in this order: each reads what the one before it left


def test_a_refusal_ends_the_program():
    ended = subprocess.run([sys.executable, "-m", "analysis.confirm", "checks", "--ledger", "none", "--runs", "none"], check=False, capture_output=True, text=True,
                           cwd=R.ROOT, env={k: v for k, v in os.environ.items() if not k.startswith("HARNESS_")})
    assert (ended.returncode, ended.stderr.strip()) == (1, "refused: official records are read only by a run of kind analysis (10.3)")


# ------------------------------------------------------------------------------------------------------------- the claims
def test_the_key_of_a_figure():
    rows = {"second_list": [{"list": "S1, S2", "first": "pac-A", "second": "ppo", "pairs": 8, "difference": "-0.635", "difference_95": "no bound to no bound",
                             "difference_own_errors": "pac-A: 0.175; ppo: -0.027", "says": "too few pairs for a 95% interval", "in_N": 2, "warning": "", "100": "-0.590"}],
            "costs": [{"variant": "order fee 1.00 USD (0.25)", "arm": "ppo", "iqm": "0.300", "rank_by_iqm": 3, "without_rank_by_iqm": 1, "held_input_days": "7199 of 7200"}],
            "attempts": [{"arm": "llm-A", "attempts": 0, "unused": "1 over the budget", "store-days": "recorded in D-0901", "counted": "from the ledger"}],
            "normaliser": [{"input": "every input", "epsilon": 1e-08}], "pilot": [{"arm": "oracle", "mark": "not available (D-0901)"}],
            "profile": [{"on": "P_test", "arm": "ppo", "tau": "0.43", "share": "1.000"}]}
    assert D.claims_of(rows) == {
        "second_list.S1.S2.pac-A.ppo.pairs": "8", "second_list.S1.S2.pac-A.ppo.difference": "-0.635", "second_list.S1.S2.pac-A.ppo.difference_95": "no bound to no bound",
        "second_list.S1.S2.pac-A.ppo.difference_own_errors.pac-A": "0.175", "second_list.S1.S2.pac-A.ppo.difference_own_errors.ppo": "-0.027",
        "second_list.S1.S2.pac-A.ppo.100": "-0.590", "costs.order.fee.1.00.USD.0.25.ppo.iqm": "0.300", "costs.order.fee.1.00.USD.0.25.ppo.held_input_days": "7199 of 7200",
        "attempts.llm-A.from.the.ledger.attempts": "0", "normaliser.every.input.epsilon": "1e-08"}


def test_a_row_that_waits_for_a_recount_gives_no_claim():
    row = {"arm": "llm-A", "iqm": "0.165"}
    assert D.claims_of({"per_arm": [row | {"not_yet": "days on which a fallback acted: not yet counted again (T4.9)"}]}) == {}
    assert D.claims_of({"per_arm": [row | {"not_yet": ""}]}) == {"per_arm.llm-A.iqm": "0.165"}


def test_two_figures_with_one_key():
    with pytest.raises(R.Refused, match="per_arm.ppo.iqm"):
        D.claims_of({"per_arm": [{"arm": "ppo", "iqm": "0.700"}, {"arm": "ppo", "iqm": "0.701"}]})


FIGURES = ("pairs", "difference", "interval", "level", "p_ahead", "p_behind")


def test_the_claims_of_h1_h3_and_h5_wait_for_the_recounts(tmp_path):
    """Event 3760, D43, on each side of both recounts. H2 and H4 are not touched, and what the run shows stays."""
    lab, families = whole(tmp_path, tier2(), small_models(), one_shift_level()), ("H2", "H1", "H3", "H4", "H5")
    lab.config["h3"] = ["C3.1", "C3.2"]
    played = {x: [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["campaign"] == x] for x in ("llm-v1", "sft-v1")}
    notes = {x: lab.note(f"Fallback days counted again: {', '.join(runs)}.", "integrity-auditor")["seq"] for x, runs in played.items()}
    prompted, tuned, shown, values = {"C1 llm-A", "C3.1", "C3.2"}, {"C5.1"}, [], {}
    api, other = (WAITS.format(x) for x in ("T4.9", "the recount of sft-v1"))
    for counted, judged, compared, late in (
            ((), "H2 H4", set(), {"H1": api, "H3": api, "H5": WAITS.format("T4.9 and the recount of sft-v1")}), (("llm-v1",), "H2 H1 H3 H4", prompted, {"H5": other}),
            (("sft-v1",), "H2 H4", tuned, {"H1": api, "H3": api, "H5": api}), (("llm-v1", "sft-v1"), "H2 H1 H3 H4 H5", prompted | tuned | {"C5.2 llm-A"}, {})):
        lab.config["recount_models"], out = {x: notes[x] for x in counted}, tmp_path / f"out {len(shown)}"
        c = checked(lab, families)
        res = A.results(c, families)
        A.write(res, c, sorted(res.used), out, constructed=True)
        claims = read(out, "claims")
        assert {k for k in claims if k.endswith(".verdict")} == {f"{family}.verdict" for family in judged.split()}
        assert {k for k in claims if k.startswith("C")} == {f"{x}.{what}" for x in {"C2.1", "C2.2"} | compared for what in FIGURES}
        assert any(k.startswith("H4.heuristic.") for k in claims) and all(values.setdefault(k, v) == v for k, v in claims.items())
        said, result = read(out, "sentences"), read(out, "result")
        assert sorted(v for k, v in claims.items() if k.startswith("sentences.")) == sorted(x["text"] for x in said if x["place"][:2] in judged.split()), "D45"
        assert all(x.get("not_yet") == late.get(x["place"][:2]) for x in said) and result.get("not_yet", {}) == late
        plain = [[{k: v for k, v in r.items() if k != "not_yet"} for r in rows] for rows in (table(out, "confirmatory"), said)]
        shown.append((*plain, result["verdicts"]))
    assert all(x == shown[0] for x in shown) and [*shown[0][2]] == [*families]
    first, second = (values[f"sentences.H2.results.{i}.of.2"] for i in (1, 2))
    assert first.startswith("Under equal, logged tuning budgets, ") and "0.235, 97.5% interval " in first
    assert second.startswith("This could not be checked with the interquartile mean: "), "the paper cannot leave it out unseen"
    assert "s_D = 0.000 to s_D = 1.000" in values["sentences.H4.heuristic.s_D.up.abstract.1.of.3"] and "0.565" in values["sentences.H5.C5.1.results.1.of.1"]
    places = Counter((x["place"], x["where"]) for x in said)
    assert {k for k in values if k.startswith("sentences.")} == {
        f"sentences.{place.replace(' ', '.')}.{where}.{i}.of.{n}" for (place, where), n in places.items() for i in range(1, n + 1)}


ODD = '#$&^~\\{}`<>|"\u2212\u03b4\u2019\n'  # what TeX would not print as it stands: event 3798's nine, and what section 16 adds


def test_a_claim_that_tex_would_not_print_is_refused(tmp_path):
    """Event 3798. The run stops before its first file, whether the sentence waits or not, and shows no outcome."""
    lab, out = whole(tmp_path), tmp_path / "out"
    runs = [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["campaign"] == "llm-v1"]
    note = lab.note(f"Fallback days counted again: {', '.join(runs)}.", "integrity-auditor")["seq"]

    def written(name, *more, claims=(), **config):
        lab.config["models"]["llm-A"]["name"] = name
        kept, lab.config = lab.config, lab.config | config
        try:
            c = checked(lab, ("H2", "H1"))
            res = A.results(c, ("H2", "H1"))
            res.sentences += [{"place": place, "where": "results", "text": "an input `held` at its value"} for place in more]
            res.claims |= dict(claims)
            A.write(res, c, sorted(res.used), out, constructed=True)
        finally:
            lab.config = kept
    for entries in ({}, {"llm-v1": note}):
        for x in ODD if entries else "#`":
            with pytest.raises(R.Refused) as e:
                written(f"model {x} one", recount_models=entries)
            assert str(e.value).startswith("the claim sentences.H1.results holds " if entries else "a sentence under H1 (results) holds ") and f" holds {x!r}, " in str(e.value)
            assert "0." not in str(e.value) and "model" not in str(e.value) and not out.exists()
    fallback = {"fallback": lab.decision("The reference planner failed its validity check (4.5, 5.4).")}
    with pytest.raises(R.Refused, match="the claim sentences.H2.*holds '~'"):
        written("a model", **fallback, fallback_words={k: f"{v}~" for k, v in WORDS.items()})
    with pytest.raises(R.Refused, match="the claim sentences.H2.C2.1.*holds '`'"):
        written("a model", "S8", "H2 C2.1")
    with pytest.raises(R.Refused, match="the claim sentences.S14.*holds '~'"):  # its text has no such sign before the fallback's words come in
        written("a model", claims={"sentences.S14.results.1.of.2": "a unit of this gap"}, **fallback, fallback_words=WORDS | {"unit of this": "unit~of that"})
    assert not out.exists()
    written("model_1 at 50%", "S8", recount_models={"llm-v1": note})
    assert "(model_1 at 50%, " in read(out, "claims")["sentences.H1.results.1.of.1"], "the harness escapes these two"


def test_no_fixed_sentence_has_such_a_character():
    """So the run that counts is not stopped by a sentence of the protocol. In S4 one stands for a word while the others are replaced, and NUMBER is a pattern."""
    fixed = [s for m in (A, D) for name in dir(m) if name.isupper() and name not in ("S4", "NUMBER") for s in strings(getattr(m, name))]
    assert len(fixed) > 200 and [s for s in fixed if A.NOT_AS_TYPED.search(re.sub(r"\{\w*\}", "", s))] == []


# ------------------------------------------------------------------------------------------------------- every part in one campaign
def numbers(text):
    """The numbers in a text, without those that belong to a name such as D-0123, S8 or T3.6."""
    return set(re.findall(r"(?<![\w.-])-?\d+(?:\.\d+)?(?:e-\d+)?%?(?![\w-])", text))


def strings(x):
    return [x] if isinstance(x, str) else [s for v in (x.values() if isinstance(x, dict) else x if isinstance(x, tuple) else ()) for s in strings(v)]


def all_parts(root, patch, *more):
    """One campaign with every part of this module."""
    for module, name, n in ((A, "TEST_WORLDS", 2), (A, "TEST_SEEDS", 4), (D, "S9_SEEDS", 2), (D, "DEV_WORLDS", 2), (D, "DEV_SEEDS", 2)):
        patch.setattr(module, name, n)
    return whole(root, tier2(), *more, loops({"heuristic": 2, "pto": 3, "ppo": 4, "pac-A": 1, "llm-A": 1}), s8(), one_shift_level(), s9(), s9("P32", 1.0),
                 s9("P42", 12, held=0), s9("P45", 0.1), inputs(), dev(), pilot())


@pytest.fixture(scope="module")
def every_part(tmp_path_factory):
    """The program on one campaign with every part, before T4.9's recount, and again after it and a second closing note of block 1."""
    root = tmp_path_factory.mktemp("lab")
    with pytest.MonkeyPatch.context() as patch:
        lab = all_parts(root, patch)
        lab.config["recorded"] = {"llm-A": dict.fromkeys(D.MODEL_SCORES, lab.decision("The development scores of llm-A (T4.4)."))}

        def made(name):
            c = R.check(R.load(lab.ledger, lab.runs, registered(lab).save(), constructed=True), (1, 2, 3, 4))
            res = A.results(c, ("H2", "H1"))
            before = len(res.sentences)
            D.add(res, A.fallback(A.of_closed_blocks(c)))
            own = SimpleNamespace(out=root / name, runs=res.used, added=len(res.sentences) - before)
            at, log = as_a_run(lab, patch, own.out, sorted(res.used)), len(lab.events)
            A.main(["tests", *at, "--families", "H2,H1", "--blocks", "2,4"], constructed=True, more=(D.add,))
            del lab.events[log - 1:]  # the analysis run itself
            return own
        first = made("first")
        lab.close(1, after=lab.decision("The first note was filed under the wrong task. No score of the block had been read."))
        models = [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["campaign"] == "llm-v1"]
        lab.config["recount_models"] = {"llm-v1": lab.note(f"Fallback days counted again: {', '.join(models)}.", "integrity-auditor")["seq"]}
        return first, made("second")


OWN = ("second_list", "per_arm", "per_world", "profile", "metrics", "price_labels", "attempts", "dev_held_to_the_bound", "dev_and_test", "waits", "regimes", "play", "costs",
       "normaliser", "input_shares", "clip_by_field", "pilot", "framing", "store_realism", "intervals_of_describe")


def test_every_part_has_its_table(every_part):
    first, _ = every_part
    gone = "no episode of it is on block {}'s list".format
    assert sorted((r["what"], r["why"]) for r in table(first.out, "waits")) == sorted([
        ("S7, pac-A: the final dev score", "it has no official run in dev-v1"), ("S1, S3: pac-B", gone(2)), ("S8: pac-B", gone(2)),
        *((f"S9, {label}: pac-B", gone(4)) for label in D.LABELS.values())])
    alone = {"confirmatory", "detectable_h1", "reruns", "curves", "curve_points", "curve_counts", "pairs_left_out", "pairs_with_fewer_seeds", "training_seeds", "records_not_used",
             "other_official_runs"}
    assert {f.stem.removeprefix("constructed_") for f in (first.out / "tables").iterdir()} - alone == {*OWN}
    assert [(r["null_value"], r["intervals"]) for r in table(first.out, "intervals_of_describe")][:2] == [("0", "77"), ("0.5", "26")], "59 and 3 x 6; 20 and 6"
    assert without_the_words({name: table(first.out, name) for name in (*OWN, *alone) if (first.out / "tables" / f"constructed_{name}.csv").exists()}) == []


def test_the_claims_of_the_run(every_part):
    first, second = (read(x.out, "claims") for x in every_part)
    expected = {
        "per_arm.P_test.heuristic.iqm": "0.465", "per_arm.P_test.ppo.103": "0.685", "second_list.C2.1.ppo.heuristic.difference_95": "0.213 to 0.257",
        "second_list.S1.S2.pac-A.ppo.difference": "-0.635", "second_list.S8.ppo.heuristic.difference": "0.200", "intervals_of_describe.0.intervals": "77",
        "costs.holding.rate.0.40.a.year.0.25.without.the.change.ppo.iqm": "0.300", "dev_and_test.ppo.the.tuning.seed.dev_mean": "0.800",
        "framing.little.headroom.value_95": "0.890 to 0.910", "framing.margin.limits": "0.214 to 0.277", "attempts.heuristic.from.the.ledger.attempts": "2",
        "input_shares.P_test.untrained.range": "0.0% to 10.0%", "regimes.ppo.episodes_with_another_count": "0", "normaliser.every.input.clip": "10",
        "normaliser.every.input.epsilon": "1e-08", "normaliser.day_of_year.scale": "366", "normaliser.shelf_life.scale": "30"}
    assert {k: first.get(k) for k in expected} == expected
    assert not [k for k in first if k.partition(".")[0] in OWN and "llm-" in k and k.partition(".")[0] != "attempts"], "D43"
    of_models = {"per_arm.P_LLM.llm-A.iqm": "0.165", "second_list.S3.llm-A.naive.difference": "0.165"}
    of_one, before = "intervals_of_describe.none.intervals", dict(first)
    assert int(second[of_one]) - int(before.pop(of_one)) == 7 * 2 * 2, "the fallback counts are printed now: seven with a value in the kit's records, for two arms"
    assert {k: second.get(k) for k in of_models} == of_models and {k: second[k] for k in before} == before
    assert not [k for k in second if "rank" in k or k.startswith(("profile", "waits")) or k.endswith("in_N")] and all(isinstance(v, str) for v in second.values())


def test_each_sentence_of_this_module_is_a_claim_as_a_whole(every_part):
    """Section 16. H2's own and H1's are confirm.py's, and a caption is none."""
    first, _ = every_part
    claims, said = read(first.out, "claims"), read(first.out, "sentences")
    n = {"H2.C2.1.results": 2, "S8.results": 2, "S9.P31.results": 1, "S9.P32.results": 1, "S9.P45.results": 1, "S9.results": 1, "pilot.abstract": 3, "pilot.results": 8}
    own = {k: v for k, v in claims.items() if k.startswith("sentences.") and not re.match(r"sentences\.H\d\.(results|abstract)", k)}
    assert own.keys() == {f"sentences.{place}.{i}.of.{of}" for place, of in n.items() for i in range(1, of + 1)}
    assert own["sentences.pilot.abstract.1.of.3"].startswith("On development worlds, a lightly tuned heuristic already closed most of the gap ")
    assert own["sentences.pilot.abstract.2.of.3"].endswith("It also conditions on the 2 development worlds and says nothing about other stores.")
    assert own["sentences.pilot.abstract.3.of.3"].startswith("In this store, pricing accounted for 10.0% ")
    assert own["sentences.pilot.results.7.of.8"].startswith("Each sentence of this paragraph was chosen by a point estimate ")
    assert own["sentences.pilot.results.8.of.8"].endswith("They also condition on the 2 development worlds and say nothing about other stores.")
    captions = {x["text"] for x in said if x["where"] == "caption"}
    assert captions and not captions & {*claims.values()} and Counter(own.values()) == Counter(
        x["text"] for x in said if x["where"] != "caption" and x["place"] not in ("H2", "H1"))


def test_every_number_in_a_sentence_is_a_claim(every_part):
    """Beside the sentence itself. 7.3's warning has its numbers from the design."""
    first, _ = every_part
    fixed = {x for name in dir(D) if name.isupper() for text in strings(getattr(D, name)) for x in numbers(re.sub(r"\{\w*\}", "", text))}
    fixed |= numbers(D.warning(DEV_PAIRS, dev=True))
    known = {x for k, v in read(first.out, "claims").items() if not k.startswith("sentences.") for x in numbers(v)}
    said = [x for x in read(first.out, "sentences") if x["place"] in ("S8", "S9", "pilot", "H2 C2.1") or x["place"].startswith(("S9 ", "table "))]
    assert len(said) == first.added and {x["place"] for x in said} >= {"S8", "S9", "S9 P31", "S9 P32", "S9 P45", "pilot", "H2 C2.1", "table input_shares", "table costs"}
    assert {x["text"]: numbers(x["text"]) - fixed - known for x in said if numbers(x["text"]) - fixed - known} == {}
    printed = {x for text in said for x in numbers(text["text"])} - fixed
    assert printed >= {"5.0%", "2.5%", "0.900", "0.890", "0.910", "0.214", "0.277", "366", "30", "1e-08"}, "the test sees the figures of these sentences"


SAME_FIVE = ("iqm_95", "mean_95", "median_95", "mean_NS_h_95", "mean_profit_95")
OF_THE_BOOTSTRAP = {  # {table: {the column of the warning: the columns of its intervals}}, as section 3 lists them
    "per_arm": {"warning": SAME_FIVE}, "per_world": {"warning": SAME_FIVE}, "pilot": {"warning": SAME_FIVE}, "profile": {"warning": ("share_95",)},
    "regimes": {"warning": (*SAME_FIVE, "free_iqm_95", "free_mean_95")}, "costs": {"warning": (*SAME_FIVE, "without_iqm_95", "without_mean_95")},
    "metrics": {"warning": ("iqm_95", "mean_95")}, "price_labels": {"warning": ("share_95",)}, "framing": {"warning": ("value_95", "iqm_95")},
    "second_list": {"warning": ("difference_of_iqms_95", "iqm_of_differences_95", "p_first_above_95")},
    "dev_and_test": {"dev_warning": ("dev_mean_95",), "test_warning": ("test_iqm_95", "test_mean_95")},
    "store_realism": {"warning": ("RGM_95", "written_off_short_95", "written_off_medium_95", "unstocked_short_95", "unstocked_medium_95")}}
OF_A_CURVE = {f"interval_{what}_{scale}" for what in ("slope", "outermost") for scale in ("own", "nominal")}
OF_7_2 = {"second_list": {"difference_95", "difference_95_own_errors"}, "confirmatory": {"interval", "interval_own_errors"},
          "curves": {x + end for x in OF_A_CURVE for end in ("", "_own_errors")}, "curve_points": {"own_95", "nominal_95"},
          "reruns": {x + end for x in ("interval", "interval_slope", *OF_A_CURVE) for end in ("", "_own_errors")}}


def test_every_interval_of_the_bootstrap_has_its_warning(tmp_path, monkeypatch):
    """prof-stats' fifth question. A column with an interval that neither list has fails here, and so does one of the bootstrap without its warning in any row:
    every world of this campaign has four seeds or fewer."""
    lab, families = all_parts(tmp_path, monkeypatch, small_models()), ("H2", "H1", "H3", "H4", "H5")
    lab.config["h3"] = ["C3.1", "C3.2"]
    c = R.check(R.load(lab.ledger, lab.runs, registered(lab).save(), constructed=True), (1, 2, 3, 4, 6))
    res = A.results(c, families)
    D.add(res, A.fallback(A.of_closed_blocks(c)))
    tables = {name: rows for name, rows in A.tables_of(res, c).items() if name != "intervals_of_describe"}
    found = {name: {k for r in rows for k in r if "_95" in k or k.startswith("interval")} for name, rows in tables.items()}
    of_bootstrap = {name: {x for columns in warned.values() for x in columns} for name, warned in OF_THE_BOOTSTRAP.items()}
    assert {name: columns for name, columns in found.items() if columns} == {name: of_bootstrap.get(name, set()) | OF_7_2.get(name, set()) for name in {*of_bootstrap, *OF_7_2}}
    without = {(name, x) for name, warned in OF_THE_BOOTSTRAP.items() for column, figures in warned.items() for r in tables[name] for x in figures if r.get(x) and not r.get(column)}
    assert without == set()


def test_every_table_a_second_time_as_under_the_first_closing_note(every_part):
    """Nothing was played between the two notes."""
    _, second = every_part
    for name in OWN:
        assert table(second.out, f"first_closing_note_{name}") == table(second.out, name), name
    assert not [k for k in read(second.out, "claims") if "first_closing" in k]
