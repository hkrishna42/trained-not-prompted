"""From constructed records to results: protocol 5.4, 7.1, 8.4 and 10.3. The answers are in section 7 of
docs/review_responses/T3.7b-expected.md, its part for D-0308 included, written before analysis/confirm.py existed, and in
sections 9 and 12, each written before the code that it tests."""
import csv
import json
from types import SimpleNamespace

import constructed as C
import numpy as np
import pytest

from analysis import confirm as A
from analysis import records as R

W1, W2 = C.WORLDS
S8 = f"{W1}.constrained"
SENS = {"C2.1": {"mde": 0.0281, "power": 0.9988, "n": 120}, "C2.2": {"mde": 0.0422, "power": 0.8415, "n": 120},
        "llm-A": {"mde": 0.0588, "power": None, "n": 24}}
UNABLE = "This could not be checked with the interquartile mean: with 8 pairs, that test could not have rejected, whatever the differences were. "


@pytest.fixture(autouse=True)
def the_size_of_the_constructed_design(monkeypatch):
    """7.1's design has 12 test worlds and 10 seeds. The constructed campaigns have two and four."""
    monkeypatch.setattr(A, "TEST_WORLDS", 2)
    monkeypatch.setattr(A, "TEST_SEEDS", 4)


def checked(lab, families):
    return R.check(R.load(lab.ledger, lab.runs, lab.save(), constructed=True), A.blocks(families))


def results(lab, families=("H2", "H1")):
    return A.results(checked(lab, families), families)


def twice(arm, at, tseed=None):
    """The arm's run on the first world fails twice in its episode `at`, a decision leaves that episode out, and the others are played (10.4)."""
    def play(lab):
        lab.retry(lab.run(arm, fails_in=at, tseed=tseed))
        run, name = lab.run(arm, fails_in=at, tseed=tseed), f"{W1}/{at}/{tseed or '-'}"
        lab.retry(run, plays=f"all-but:{name}", decision=lab.leave_out(f"{arm}/{name}"))
        lab.run(arm, seeds=tuple(s for s in C.SEEDS if s != at), tseed=tseed)
    return play


def texts(res, where="results"):
    return [s["text"] for s in res.sentences if s["where"] == where]


def table(out, name):
    with open(out / "tables" / f"constructed_{name}.csv", newline="") as f:
        return list(csv.DictReader(f))


def shifted(factors, short=()):
    """Block 4 for some shift families: (what puts it on the list, what plays it). factors: {family: its levels}. At the j-th level
    every arm earns what it earns without shift, and the policies 5 j less. short: (family, j), where no arm has the pair (W2, 0)."""
    name = {(w, f, j): f"{w}.{f}.up{j}" for f, levels in factors.items() for w in C.WORLDS for j in range(1, len(levels) + 1)}
    arms = [*((a, None) for a in ("naive", "oracle", "hindsight", "heuristic", "pto")), *(("ppo", k) for k in C.PPO)]
    seeds = {x: C.SEEDS[1:] if x == (W2, *short) else C.SEEDS for x in name}

    def listed(lab):
        for (w, f, j), world in name.items():
            for arm, k in arms:
                lab.line(4, arm, world, seeds[w, f, j], campaign="shift-v1", tseed=k, family="shift", base_world_id=w, shift_family=f,
                         shift_level=factors[f][j - 1])
        lab.write_list(4)
        lab.cut(*(f"{f} up" for f in factors))
        d = lab.decision("The levels of each family-direction and the number of shift seeds (8.2, 8.7).")
        lab.config["counts"] = {"levels": [{f"{f} up": len(levels) for f, levels in factors.items()}, d], "shift_seeds": [len(C.SEEDS), d]}

    def play(lab):
        for (w, f, j), world in name.items():
            def lower(records, skus, j=j):
                for r in records:
                    r["profit"] -= 5.0 * j
            for arm, k in arms:
                lab.run(arm, world, seeds[w, f, j], campaign="shift-v1", declared="shift", family="shift", tseed=k, change=lower if arm == "ppo" else None)
    return listed, play


def lacking(*arms):
    """Section 7's campaign without the pair (W2, 0) on block 1's list for these arms."""
    def short(arm, w):
        return C.SEEDS[1:] if w == W2 and arm in arms else C.SEEDS

    def listed(lab):
        for w in C.WORLDS:
            for arm in ("naive", "oracle", "hindsight", "heuristic", "pto"):
                lab.line(1, arm, w, short(arm, w), campaign="tier1-v1")
            for k in C.PPO:
                lab.line(1, "ppo", w, short("ppo", w), campaign="tier1-v1", tseed=k)
        C.lists(lab, arms=(), ppo=())
    swap = {(arm, W2): lambda lab, arm=arm: lab.run(arm, W2, C.SEEDS[1:]) for arm in arms if arm != "ppo"}
    return {"listed": listed, "swap": swap | {(k, W2): lambda lab, k=k: lab.run("ppo", W2, C.SEEDS[1:], tseed=k) for k in C.PPO if "ppo" in arms}}


def runs_of(lab, arm="heuristic"):
    return [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == arm]


def counted(lab, families):
    """The report's rows beside the protocol's counts: {(campaign, arm, regime): (listed, records, protocol, whether they differ)}."""
    c = checked(lab, families)
    return {(r["campaign"], r["arm"], r["regime"]): (r["listed"], r["records"], r["protocol"], r["differs"]) for r in R.report(c, A.expected(c))["rows"]}


def test_the_base_campaign(tmp_path):
    lab = C.base(tmp_path)
    res = results(lab)
    for name, mean, ends in [("C2.1", 0.235, "0.210 to 0.260"), ("C2.2", 0.335, "0.310 to 0.360"), ("C1 llm-A", 0.535, "0.513 to 0.557")]:
        s = res.studies[name]
        assert s.main.estimate == pytest.approx(mean) and A.span(s.main.ends) == ends and s.main.up.p == 1 / 256
        assert s.main.n == 8 and s.flags() == [] and s.left_out == [] and s.fewer_seeds == []
    values, k = {name: s.seed_values() for name, s in res.studies.items()}, np.arange(10) / 100
    assert values["C2.1"]["T_k"] == pytest.approx(0.19 + k) and values["C2.2"]["T_k"] == pytest.approx(0.29 + k)
    assert values["C2.1"]["IQM of NS"] == pytest.approx(0.655 + k)
    first, unable, second = texts(res)
    assert first.startswith("Under equal, logged tuning budgets, these trained policies closed more of the gap")
    assert unable == UNABLE + "Its estimates were 0.235 against the tuned heuristic and 0.335 against the planner."
    assert second == "These policies also closed more of the gap than each prompted language model tested (model-a-1, 2027-02-01)."
    assert texts(res, "abstract") == texts(res), "nothing here is for one place only"
    official = {e["data"]["run_id"] for e in lab.events if e["type"] == "run_start"}
    assert res.used == official, "every run of the base campaign gives a record that enters a result"


def test_s8s_worlds_are_not_in_p_test(tmp_path):
    """D-0308, V4: P_test is the worlds without a base world, whatever family they have."""
    arms = ("naive", "oracle", "hindsight", "heuristic", "pto")

    def listed(lab):
        for arm, k in [*((a, None) for a in arms), *(("ppo", k) for k in C.PPO)]:
            lab.line(1, arm, S8, C.SEEDS, campaign="tier1-v1", tseed=k, base_world_id=W1, pricing_regime="constrained")
        C.lists(lab)

    def richer(records, skus):
        for r in records:
            r["profit"] = 199.0

    def later(lab):
        for arm in arms:
            lab.run(arm, S8, change=richer if arm == "heuristic" else None)
        for k in C.PPO:
            lab.run("ppo", S8, tseed=k)
    lab = C.base(tmp_path, listed=listed, later=later)
    c = checked(lab, ("H2",))
    assert c.open == [] and sum(k[1] == S8 for k in c.records) == 60 and {r["world_family"] for r in c.records.values()} == {"test"}
    res = A.results(c, ("H2",))
    assert [(res.studies[n].main.n, res.studies[n].main.estimate) for n in ("C2.1", "C2.2")] == [(8, pytest.approx(0.235)), (8, pytest.approx(0.335))]
    assert not any(r["run_id"] in res.used for k, r in c.records.items() if k[1] == S8)
    rows = counted(lab, ("H2",))  # 12.10 (A6): the two pricing regimes are counted apart
    assert rows["tier1-v1", "heuristic", "free"] == (8, 8, 120, True) and rows["tier1-v1", "heuristic", "constrained"] == (4, 4, 120, True)
    assert rows["tier1-v1", "ppo", "free"] == (80, 80, 1200, True) and rows["tier1-v1", "ppo", "constrained"] == (40, 40, 1200, True)


# --------------------------------------------------------------------------------------------- the normaliser, 5.4 and W4
def test_a_gap_of_zero_or_less_leaves_the_pair_undefined_for_every_arm(tmp_path):
    lab = C.base(tmp_path, profit=lambda arm, i, k=0: 90.0 if (arm, i) == ("oracle", 3) else C.profit(arm, i, k))
    res = results(lab)
    for name in ("C2.1", "C2.2", "C1 llm-A"):
        assert res.studies[name].main.n == 7
        assert res.studies[name].left_out == [{"pair": (W1, 3), "level": 0, "reason": "D is 0 or less"}]
    raw, every = (res.studies["C2.1"].reruns[name] for name in ("raw", "raw, all pairs"))
    assert (raw.n, raw.estimate, raw.ends) == (7, pytest.approx(165 / 7), pytest.approx((20, 27)))
    assert (every.n, every.estimate, every.ends) == (8, pytest.approx(23.5), pytest.approx((21, 26)))
    assert "raw, all pairs" not in {h.name for h, _ in A.compared(res.studies["C2.1"].reruns)}, "W15 (i): beside it, not compared"
    assert "raw, all pairs" not in results(C.base(tmp_path / "whole"), ("H2",)).studies["C2.1"].reruns


def test_an_oracle_without_its_episode_is_the_same_with_its_own_reason(tmp_path):
    lab = C.base(tmp_path, swap={("oracle", W1): twice("oracle", 3)}, excused={1: f"oracle/{W1}/3/-:machine-lost"})
    s = results(lab, ("H2",)).studies["C2.1"]
    assert s.main.n == 7 and s.left_out == [{"pair": (W1, 3), "level": 0, "reason": "no episode of oracle"}]
    assert not {"zero", "lowest"} & s.reruns.keys(), "S5 fills nothing in where D is unknown"


def test_a_missing_training_seed_and_a_missing_pair(tmp_path):
    lab = C.base(tmp_path / "a", swap={(109, W1): twice("ppo", 3, 109)}, excused={1: f"ppo/{W1}/3/109:machine-lost"})
    s = results(lab, ("H2",)).studies["C2.1"]
    assert s.main.n == 8 and s.fewer_seeds == [{"pair": (W1, 3), "level": 0, "seeds": 9}] and s.reruns["ten"].n == 7
    lab = C.base(tmp_path / "b", swap={("heuristic", W1): twice("heuristic", 3)}, excused={1: f"heuristic/{W1}/3/-:machine-lost"})
    res = results(lab, ("H2",))
    assert res.studies["C2.1"].main.n == 7 and res.studies["C2.2"].main.n == 8
    assert res.studies["C2.1"].left_out == [{"pair": (W1, 3), "level": 0, "reason": "no episode of heuristic"}]


def test_an_own_error_is_read_from_the_closing_note(tmp_path):
    def play(lab):
        run = lab.run("ppo", fails_in=3, how="crash", tseed=109)
        lab.retry(run, "REPLAY 9.4", f"all-but:{W1}/3/109", "programming-error", broke=f"{W1}/3/109")
        lab.run("ppo", seeds=(0, 1, 2), tseed=109)
    lab = C.base(tmp_path, swap={(109, W1): play}, excused={1: f"ppo/{W1}/3/109:programming-error"})
    s = results(lab, ("H2",)).studies["C2.1"]
    assert (s.main.lead, s.main.up.own, s.main.up.lost, s.main.down.own) == ("ahead", {"ppo": 1 / 256}, {"ppo": 1}, {})
    assert s.data.cause["ppo"][3, 0].tolist() == [""] * 9 + ["programming-error"]


# ------------------------------------------------------------------------------------- when a result is computed, 10.3
def test_no_result_before_every_block_that_it_reads_is_closed(tmp_path):
    def second_look(lab):
        lab.run("llm-A", W1, (0,), campaign="llm-v1")
        lab.run("llm-A", W1, (0,), campaign="llm-v1")
    lab = C.base(tmp_path / "a", swap={("llm-A", W1, 0): second_look})
    assert results(lab, ("H2",)).studies["C2.1"].main.estimate == pytest.approx(0.235), "block 3 is not read by H2"
    with pytest.raises(R.Refused, match="stop 1"):
        results(lab, ("H2", "H1"))
    lab = C.base(tmp_path / "b", close=(3,))
    with pytest.raises(R.Refused, match="block 1 is not closed"):
        results(lab, ("H2",))


def test_a_model_without_a_single_pair(tmp_path):
    first, *others = [(w, s) for w in C.WORLDS for s in C.SEEDS]
    swap = {("llm-A", *k): None for k in others} | {("llm-A", *first): lambda lab: lab.run("llm-A", W1, (0,), campaign="llm-v1", fails_in=0, how="budget")}
    lab = C.base(tmp_path, swap=swap, later=lambda lab: lab.decline(3),
                 excused={3: ",".join([f"llm-A/{W1}/0/-:budget-stop", *(f"llm-A/{w}/{s}/-:not-run" for w, s in others)])})
    res = results(lab)
    assert res.studies["C1 llm-A"].main.n == 0
    assert res.studies["C1 llm-A"].reruns == {}, "10.12: with nothing measured there is nothing to fill in"
    assert texts(res)[-1] == "There is no result against model-a-1, because the budget ran out."
    assert res.verdicts["H1"].startswith("not supported")


def test_h1_holds_against_every_model_on_the_frozen_list(tmp_path):
    """12.4 (N1): a second model is ahead of the policies, and a configuration that leaves it out does not turn that into support."""
    def listed(lab):
        for w, s in where:
            lab.line(3, "llm-B", w, (s,), campaign="llm-v1", cap=5.0)
        C.lists(lab)

    def later(lab):
        for w, s in where:
            lab.run("llm-B", w, (s,), campaign="llm-v1")
    where = [(w, s) for w in C.WORLDS for s in C.SEEDS]
    lab = C.base(tmp_path, listed=listed, later=later, profit=lambda arm, i, k=0: 190.0 - i if arm == "llm-B" else C.profit(arm, i, k))
    lab.config["models"]["llm-B"] = lab.config["models"]["llm-A"] | {"name": "model-b-1"}
    lab.config["h1"] = ["llm-A", "llm-B"]
    c = checked(lab, ("H1",))
    res = A.results(c, ("H1",))
    assert res.studies["C1 llm-B"].main.estimate == pytest.approx(-0.165) and res.verdicts == {"H1": "not supported: model-b-1 is ahead"}
    for h1, words in ((["llm-A"], "missing llm-B"), (["llm-A", "llm-B", "llm-C"], "not there, or named twice, llm-C"),
                      (["llm-A", "llm-A"], "missing llm-B; not there, or named twice, llm-A")):
        lab.config["h1"] = h1
        with pytest.raises(R.Refused) as refused:
            A.results(c, ("H1",))
        assert str(refused.value) == ("the configuration's h1 differs from the prompted models on the list of block 3 (sha256 "
                                      f"{c.log.hashes[3][:12]}): {words} (7.5)")


def test_the_inputs_are_checked_and_a_constructed_result_is_marked(tmp_path):
    lab = C.base(tmp_path / "lab")
    c = checked(lab, ("H2",))
    res = A.results(c, ("H2",))
    A.write(res, c, sorted(res.used), tmp_path / "bare", constructed=True)
    row = table(tmp_path / "bare", "confirmatory")[1]  # 12.10 (A9): no run holds 7.8's figures, so the decision that records them is named
    figures = ("detectable", "detectable_pairs", "equivalence_power", "detectable_recorded_in")
    assert [row[x] for x in figures] == ["", "", "", lab.config["sensitivity"]["H2"]]
    res = A.results(c, ("H2",), SENS)
    with pytest.raises(R.Refused, match="not an input"):
        A.write(res, c, sorted(res.used)[1:], tmp_path, constructed=True)
    out = tmp_path / "out"
    A.write(res, c, sorted(res.used), out, constructed=True)
    files = [f for f in out.rglob("*") if f.is_file()]
    assert files and all(f.name.startswith("constructed_") for f in files)
    claims = json.loads((out / "constructed_claims.json").read_text())
    assert claims["C2.1.difference"] == "0.235" and claims["C2.1.interval"] == "0.210 to 0.260" and claims["C2.1.pairs"] == "8"
    assert all(isinstance(v, str) for v in claims.values())
    first = (out / "tables" / "constructed_confirmatory.csv").read_text().splitlines()[1]
    assert first.startswith("H2,") and "supported" in first
    marks = {(r["comparison"], r["how"]): r["mark"] for r in table(out, "reruns")}
    assert marks["C2.1", "iqm"] == marks["C2.2", "iqm"] == "could not have rejected" and marks["C2.1", "NS_h"] == ""
    seeds = [r for r in table(out, "training_seeds") if r["comparison"] == "C2.1"]
    assert [(r["what"], r["100"], r["109"], r["above_zero"]) for r in seeds] == [("T_k", "0.190", "0.280", "10"), ("IQM of NS", "0.655", "0.745", "")]
    assert not any("score" in r["why"] for r in R.other_runs(c, res.used, res.used))


# ---------------------------------------------------------------- where the code did less than the text (12.10): the results
def test_the_rows_beside_the_protocols_counts(tmp_path):
    """A7."""
    lab = C.base(tmp_path / "base")
    rows = counted(lab, ("H1",))
    assert rows["llm-v1", "llm-A", "free"] == (8, 8, 8, False) and rows["tier1-v1", "heuristic", "free"] == (8, 8, 120, True)
    lab.config["counts"] = {"levels": [{"s_D up": 3}, "D-0099"], "shift_seeds": [10, "D-0099"]}
    with pytest.raises(R.Refused, match="D-0099"):
        counted(lab, ("H1",))
    listed, play = shifted({"s_D": [1.0]})
    lab = C.base(tmp_path / "shift", listed=lambda lab: (C.lists(lab), listed(lab)), later=play, close=(1, 4))
    lab.config["counts"]["levels"][0]["s_b down"] = 3  # cut (10.9), so its levels are not counted
    assert counted(lab, ("H4",))["shift-v1", "heuristic", "free"] == (8, 8, 1 * 12 * 4 + 240, True)
    del lab.config["counts"]
    rows = counted(lab, ("H4",))
    assert rows["shift-v1", "heuristic", "free"] == (8, 8, None, None) and rows["tier1-v1", "heuristic", "free"] == (8, 8, 120, True)


@pytest.mark.parametrize("family", ["H2", "H1"])
def test_what_7_8_has_no_figures_and_no_decision_for_is_refused_before_any_result(tmp_path, family):
    """A9: later the refusal would tell the outcome."""
    lab = C.base(tmp_path)
    lab.config["sensitivity"][family] = "D-0099"
    with pytest.raises(R.Refused, match="D-0099"):
        results(lab, (family,))
    del lab.config["sensitivity"][family]
    with pytest.raises(R.Refused, match=f"7.8's figures for {family}"):
        results(lab, (family,))


def lost_to_its_own_errors(arm, world):
    """The arm's four episodes there fail one after the other, each by an error of its own program (REPLAY 9.4)."""
    def play(lab):
        for at, s in enumerate(C.SEEDS):
            run, episode = lab.run(arm, world, C.SEEDS[at:], fails_in=0, how="crash"), f"{world}/{s}/-"
            if C.SEEDS[at + 1:]:
                lab.retry(run, "REPLAY 9.4", f"all-but:{episode}", "programming-error", broke=episode)
    return play


NO_PLANNER = "the planner has no pair left, because its episodes were lost to a programming error (13.2 has no sentence for this)"
OPENING = "Under equal, logged tuning budgets, "


@pytest.mark.parametrize("heuristic, estimate, words, said", [
    (None, 0.235, "", None),
    ([215 - i for i in range(8)], -0.415, "the tuned heuristic is ahead; ",
     f"{OPENING}the tuned heuristic closed more of {A.GAP} than these trained policies, {A.STORE} (0.415, 97.5% interval 0.390 to 0.440)."),
    ([179, 162, 177, 164, 176, 163, 178, 161], 0.0, "the tuned heuristic is not distinguished; ",
     f"{OPENING}these trained policies were not distinguished from the tuned heuristic, {A.STORE} (0.000, 97.5% interval -0.080 to 0.080).")])
def test_a_comparison_of_h2_without_a_pair_left(tmp_path, heuristic, estimate, words, said):
    """A10: the verdict gives the reasons, and the other comparison has its whole result."""
    lab = C.base(tmp_path / "lab", profit=lambda arm, i, k=0: float(heuristic[i]) if heuristic and arm == "heuristic" else C.profit(arm, i, k),
                 swap={("pto", w): lost_to_its_own_errors("pto", w) for w in C.WORLDS},
                 excused={1: ",".join(f"pto/{w}/{s}/-:programming-error" for w in C.WORLDS for s in C.SEEDS)})
    c = checked(lab, ("H2", "H1"))
    res = A.results(c, ("H2", "H1"), SENS)
    assert res.verdicts["H2"] == f"not supported: {words}{NO_PLANNER}" and res.title == {"tuning": False, "prompting": False}
    assert res.studies["C2.1"].main.estimate == pytest.approx(estimate, abs=1e-12) and res.studies["C2.2"].main.n == 0
    A.write(res, c, sorted(res.used), tmp_path, constructed=True)
    rows = {r["comparison"]: r for r in table(tmp_path, "confirmatory")}
    assert rows["C2.1"]["pairs"] == "8" and [rows["C2.2"][x] for x in ("pairs", "result", "mark")] == ["0", "no result", "no pair left"]
    in_results, in_abstract = ([x["text"] for x in res.sentences if x["place"] == "H2" and x["where"] == where] for where in ("results", "abstract"))
    if said is None:
        assert in_abstract == [] and in_results == [UNABLE + "Its estimate was 0.235 against the tuned heuristic."]
    else:
        assert in_results[0] == in_abstract[0] == said
    sensitivity = [x for x in in_results if "could not establish" in x]
    assert len(sensitivity) == (estimate == 0) and all(x in in_abstract for x in sensitivity)


def test_h2_without_a_pair_in_either_comparison(tmp_path):
    lab = C.base(tmp_path, profit=lambda arm, i, k=0: 100.0 if arm == "oracle" else C.profit(arm, i, k))
    res = results(lab, ("H2",))
    why = "has no pair left, because the reference gap was not above zero on its pairs"
    assert res.verdicts["H2"] == f"not supported: the tuned heuristic {why}; the planner {why} (13.2 has no sentence for this)" and res.sentences == []


def test_an_arm_of_h2_that_is_on_no_line_of_the_list(tmp_path):
    lab = C.base(tmp_path, listed=lambda lab: C.lists(lab, arms=("naive", "oracle", "hindsight", "heuristic")), swap={("pto", w): None for w in C.WORLDS})
    res = results(lab, ("H2",))
    assert res.verdicts["H2"] == "not supported: the planner has no pair left, because it is not on the list (13.2 has no sentence for this)"
    assert res.studies["C2.2"].left_out == [{"pair": (w, s), "level": 0, "reason": "no episode of pto"} for w in C.WORLDS for s in C.SEEDS]


# -------------------------------------------------------------------------------- the planned pairs (12.10, reading 1)
def test_the_number_of_planned_pairs_is_the_designs(tmp_path, monkeypatch):
    base = C.base(tmp_path / "base")
    with monkeypatch.context() as m:
        m.setattr(A, "TEST_WORLDS", 12)
        m.setattr(A, "TEST_SEEDS", 10)
        with pytest.raises(R.Refused, match="C2.1 has 8 planned pairs on its list, and the design has 120"):
            results(base, ("H2",))
    anchors, judged = ("naive", "oracle", "hindsight"), ("heuristic", "pto", "ppo")
    with pytest.raises(R.Refused, match="C2.1 has 7 planned pairs on its list, and the design has 8"):
        results(C.base(tmp_path / "no arm", **lacking(*anchors, *judged)), ("H2",))
    with pytest.raises(R.Refused, match="stop 12"):
        results(C.base(tmp_path / "the anchors alone", **lacking(*judged)), ("H2",))
    s = results(C.base(tmp_path / "all but one arm", **lacking("heuristic")), ("H2",)).studies["C2.1"]
    assert (len(s.data.pairs), s.main.n) == (8, 7) and s.left_out == [{"pair": (W2, 0), "level": 0, "reason": "no episode of heuristic"}]
    for p_llm, words in ((7, "C1 llm-A has 8 planned pairs on its list, and the design has 7"), (None, "p_llm")):
        base.config["p_llm"] = p_llm
        with pytest.raises(R.Refused, match=words):
            results(base, ("H1",))


def test_the_levels_of_a_curve_and_their_pairs_are_the_designs(tmp_path):
    listed, play = shifted({"s_D": [1.0, 3.0]}, short=("s_D", 2))
    lab = C.base(tmp_path / "short", listed=lambda lab: (C.lists(lab), listed(lab)), later=play, close=(1, 4))
    with pytest.raises(R.Refused, match="s_D up at level 2 has 7 planned pairs on its list, and the design has 8"):
        results(lab, ("H4",))
    listed, play = shifted({"s_D": [1.0]})
    lab = C.base(tmp_path / "levels", listed=lambda lab: (C.lists(lab), listed(lab)), later=play, close=(1, 4))
    lab.config["counts"]["levels"][0]["s_D up"] = 2
    with pytest.raises(R.Refused, match="s_D up has 1 levels on its list, and the design has 2"):
        results(lab, ("H4",))
    del lab.config["counts"]
    with pytest.raises(R.Refused, match="counts"):
        results(lab, ("H4",))


def test_the_levels_of_a_curve_have_the_same_pairs():
    """12.10, reading 1: each level has as many as the design, and the levels together have more."""
    episodes = [{"shift_family": "s_D", "variant": None, "shift_level": level, "base_world_id": w, "world_id": f"{w}/{level}", "eval_seed": s}
                for level, seeds in ((1.0, (0, 1, 2, 3)), (3.0, (1, 2, 3, 4))) for w in C.WORLDS for s in seeds]
    log = SimpleNamespace(lines={4: [{"arm": "ppo", "episodes": episodes}]}, decision=lambda name: None,
                          config={"counts": {"levels": [{"s_D up": 2}, "D-0001"], "shift_seeds": [4, "D-0001"]}})
    with pytest.raises(R.Refused, match="s_D up has 10 planned pairs on its list, and the design has 8"):
        A.shift_worlds(SimpleNamespace(log=log), "s_D", "up")


# --------------------------------------------------------------- the outcomes under the first closing note (12.10, reading 5)
def under_the_first_note(lab, out, families=("H2", "H1")):
    """(the table of the result, the table beside it, the runs that it names), or None for a table that is not there."""
    c = checked(lab, families)
    res = A.results(c, families, SENS)
    A.write(res, c, sorted(res.used), out, constructed=True)
    return [table(out, name) if (out / "tables" / f"constructed_{name}.csv").exists() else None
            for name in ("confirmatory", "first_closing_note", "first_closing_note_runs")]


def test_the_outcomes_under_the_first_closing_note_stand_beside_the_result(tmp_path):
    assert under_the_first_note(C.base(tmp_path / "one"), tmp_path / "1")[1:] == [None, None], "one closing note, so nothing stands beside"

    lost = f"llm-A/{W1}/0/-"
    lab = C.base(tmp_path / "cause", close=(1,), swap={("llm-A", W1, 0): lambda lab: lab.run("llm-A", W1, (0,), campaign="llm-v1", fails_in=0)})
    d = lab.decision("The retry is left out (10.4).")
    lab.config["decisions"].append({"id": d, "stop": "10.4", "runs": [], "episode": lost, "outcome": "the episode is missing", "known": False})
    lab.close(3, f"{lost}:programming-error+{d}")
    lab.close(3, f"{lost}:machine-lost+{d}", after=lab.decision("The cause in the first note was wrong. No score of the block had been read."))
    now, then, _ = ({r["comparison"]: r for r in rows or ()} for rows in under_the_first_note(lab, tmp_path / "2"))
    assert now["C1 llm-A"]["p_behind_own_errors"] == "" and then["C1 llm-A"]["p_behind_own_errors"] == "llm-A: 1.00000"
    assert now["C1 llm-A"]["pairs"] == then["C1 llm-A"]["pairs"] == "7"

    def richer(records, skus):
        for r in records:
            r["profit"] += 10
    lab = C.base(tmp_path / "stale")
    old = runs_of(lab)
    d = lab.decision("A fault in the simulator; both runs of the heuristic are stale (10.6).")
    lab.config["stale"] = dict.fromkeys(old, lab.reviewed(d))
    for w in C.WORLDS:
        lab.run("heuristic", w, change=richer, freezes={"arm:heuristic": "tree-heuristic", "test-worlds": C.TREE, "sim": "tree-new"})
    lab.close(1, after=d)
    now, then, runs = under_the_first_note(lab, tmp_path / "3")
    assert [r["difference"] for rows in (now, then) for r in rows if r["comparison"] == "C2.1"] == ["0.135", "0.235"]
    assert {(r["run_id"], r["now"]) for r in runs} == {(name, f"stale by {d}") for name in old}


def test_a_first_closing_note_under_which_nothing_was_computed(tmp_path):
    lab = C.base(tmp_path / "wrong", excused={1: f"heuristic/{W1}/0/-:machine-lost"})
    lab.close(1, after=lab.decision("The first note excused an episode that has its record."))
    row, = under_the_first_note(lab, tmp_path / "1")[1]
    assert row["comparison"] == "none" and "block 1 is not closed" in row["result"]

    def second_look(lab):
        for _ in range(2):
            lab.run("llm-A", W1, (0,), campaign="llm-v1")
    lab = C.base(tmp_path / "stop", swap={("llm-A", W1, 0): second_look})
    d = lab.decision("The second look is not used.")
    lab.config["decisions"].append({"id": d, "stop": 1, "runs": [runs_of(lab, "llm-A")[1]], "episode": f"llm-A/{W1}/0/-", "outcome": "the record is not used",
                                    "known": False})
    lab.close(3, after=d)
    row, = under_the_first_note(lab, tmp_path / "2")[1]
    assert row["comparison"] == "none" and "stop 1" in row["result"]


# -------------------------------------------------------------------------------------------------- curves from records
def test_a_curve_is_read_from_shift_v1_with_level_0_from_tier1_v1(tmp_path):
    listed, play = shifted({"s_D": [2 ** (j / 3) - 1 for j in (1, 2, 3)]})
    lab = C.base(tmp_path, listed=lambda lab: (C.lists(lab), listed(lab)), later=play, close=(1, 4))
    res = results(lab, ("H2", "H4"))
    c = res.curves["heuristic"]["s_D up"]
    assert c.data.pairs == [(w, s) for w in C.WORLDS for s in C.SEEDS] and c.data.x == pytest.approx(np.log(2) * np.arange(4) / 3)
    assert c.main.n == 8 and c.main.level == pytest.approx([0.235, 0.185, 0.135, 0.085]) and c.main.category == "N"
    assert c.main.slope == (pytest.approx(-0.15 / np.log(2)),) * 2
    assert "With 8 pairs left, this test could not have rejected, whatever the differences were." in " ".join(c.sentences())
    assert set(res.curves) == {"heuristic", "pto"} and set(res.curves["pto"]) == {"s_D up"}
    assert len({r["run_id"] for k, r in checked(lab, ("H4",)).records.items() if "s_D" in k[1]} & res.used) == 90
    places = {where: {x["place"] for x in res.sentences if x["where"] == where} for where in ("results", "abstract")}
    assert places["results"] - places["abstract"] == {"H4 pto s_D up", "H4 pto summary"}, "S4 never stands in the abstract"
    cut = lab.config["cut"]
    last = [x["text"] for x in res.sentences if x["place"] == "H4 heuristic summary"]
    assert len(last) == 6 and last[2] == last[5] == A.WORDS["of H4"], "5.4: in the results and in the abstract"
    assert last[1] == last[4] and last[1].startswith(f"Not run, of the nine planned: elasticity moved down ({cut['s_b down']}), ")


def test_every_family_direction_ran_or_is_named_with_the_decision_that_cut_it(tmp_path):
    listed, play = shifted({"s_D": [1.0]})
    lab = C.base(tmp_path, listed=lambda lab: (C.lists(lab), listed(lab)), later=play, close=(1, 4))
    assert results(lab, ("H4",)).verdicts["H4"].endswith("of the 1 family-directions that ran, of nine planned")
    whole = dict(lab.config["cut"])
    for cut in ({k: v for k, v in whole.items() if k != "s_b up"}, whole | {"s_D up": whole["s_b up"]}, {}):
        lab.config["cut"] = cut
        with pytest.raises(R.Refused, match="each of the nine"):
            results(lab, ("H4",))
    lab.config["cut"] = whole | {"s_b up": "D-0099"}
    with pytest.raises(R.Refused, match="D-0099"):
        results(lab, ("H4",))


# ------------------------------------------------------------------------------------------------- 7.8, from dev records
def test_the_estimate_is_read_from_the_dev_records():
    def row(arm, world, seed, profit, train=None):
        return {"arm": arm, "world_id": world, "eval_seed": seed, "train_seed": train, "profit": profit, "world_family": "dev"}
    rows = []
    for i in range(30):
        w, s = f"D{i // 5}", 1000 + i % 5
        rows += [row("naive", w, s, 0.0), row("oracle", w, s, 100.0), row("heuristic", w, s, 50.0), row("pto", w, s, 50.0)]
        rows += [row("ppo", w, s, 50.0 + 20 * (i % 2), k) for k in C.PPO]
    d, gone = A.dev_differences(rows, "heuristic")
    assert A.sensitivity(d, "H2")["mde"] == pytest.approx(0.028625, abs=1e-6) and gone == []
    with pytest.raises(R.Refused, match="twice"):
        A.dev_differences(rows + [rows[3]], "pto")
    again = rows + [row("llm-A", "D0", 1000, 30.0), row("llm-A", "D0", 1000, 40.0)]
    assert A.dev_differences(again, "llm-A")[0] == pytest.approx([0.2, 0.1]), "a prompt attempt repeats a dev pair"
    with pytest.raises(R.Refused, match="dev worlds"):
        A.dev_differences([*rows, row("heuristic", "S1", 0, 1.0) | {"world_family": "test"}], "heuristic")

    gaps = {("oracle", "D0", 1000): 0.0, ("oracle", "D0", 1001): -10.0}
    flat = [r | {"profit": gaps.get((r["arm"], r["world_id"], r["eval_seed"]), r["profit"])} for r in rows]
    found = A.sensitivity_records(flat, ("H2",), {})["C2.1"]
    assert (found["dev_pairs"], found["left_out"]) == (28, ["D0/1000", "D0/1001"]), "5.4: no gap, no NS"
    assert [found[k] for k in ("sigma", "mde", "power")] == [pytest.approx(x, abs=1e-6) for x in (0.1018350, 0.028660, 0.998294)]
    with pytest.raises(R.Refused, match="no record of naive/D0/1000/-"):
        A.sensitivity_records(rows[1:], ("H2",), {})
    with pytest.raises(R.Refused, match="29 for C2.1"):
        A.sensitivity_records([r for r in rows if (r["arm"], r["world_id"], r["eval_seed"]) != ("heuristic", "D5", 1004)], ("H2",), {})


# ------------------------------------------------------------------------------------ all five families, and the tables
def test_all_five_families(tmp_path):
    """Section 9: H3 and H5 from records, the order of 7.5, 8.3's mark, and C2.1's row where H2 was not asked for."""
    others = {"llm-A-practice": (3, "llm-v1"), "pac-A": (2, "tier1-v1"), "sft-small": (6, "sft-v1"), "sft-base": (6, "sft-v1")}
    listed, play = shifted({"s_D": [1.0], "d_L": [1]})

    def lists(lab):
        for arm, (block, campaign) in others.items():
            for w in C.WORLDS if arm != "pac-A" else ():  # C.lists has pac-A's lines already
                for s in C.SEEDS:
                    lab.line(block, arm, w, (s,), campaign=campaign, cap=5.0)
        C.lists(lab)
        lab.write_list(6)
        listed(lab)

    def later(lab):
        for arm, (_, campaign) in others.items():
            for w in C.WORLDS:
                for s in C.SEEDS:
                    lab.run(arm, w, (s,), campaign=campaign)
        play(lab)
    lab = C.base(tmp_path / "lab", listed=lists, later=later, close=(1, 2, 3, 4, 6))
    lab.config |= {"h3": ["C3.2", "C3.1"]}  # what is written has 7.5's order
    lab.config["models"] |= {arm: {"name": arm, "date": "2027-02-01", "config": C.CONFIG_SHA, "prompt": C.PROMPT_SHA}
                             for arm in ("llm-A-practice", "sft-small", "sft-base")}
    families = ("H5", "H4", "H1", "H3", "H2")
    formula = [("0.05", "0.049"), ("0.10", "0.099"), ("0.15", "0.148"), ("0.20", "0.198"), ("0.30", "0.297")]
    c = checked(lab, families)
    res = A.results(c, families, SENS)
    assert c.open == [] and list(res.verdicts) == ["H2", "H1", "H3", "H4", "H5"]
    for name, x, ends, side in (("C3.1", 0.1, "0.100 to 0.100", "up"), ("C3.2", -0.1, "-0.100 to -0.100", "down"),
                                ("C5.1", 0.565, "0.540 to 0.590", "up"), ("C5.2 llm-A", 0.4, "0.400 to 0.400", "up")):
        o = res.studies[name].main
        assert (o.estimate, A.span(o.ends), getattr(o, side).p) == (pytest.approx(x), ends, 1 / 256), name
    judged = {"H2": "supported", "H1": "supported", "H3": "C3.1 supported; C3.2 not supported: model-a-1 is ahead",
              "H4": "supported for 0 of the 2 family-directions that ran, of nine planned", "H5": "supported"}  # 12.2 (i), 12.4
    assert res.verdicts == judged
    said = {x["place"]: x["text"] for x in res.sentences if x["place"][:2] in ("H3", "H5")}
    assert not any(x["place"][:2] in ("H3", "H5") for x in res.sentences if x["where"] == "abstract")
    assert said == {place: "This could not be checked with the interquartile mean: with 8 pairs, that test could not have rejected, whatever "
                           f"the differences were. Its estimate was {x}." for place, x in
                    (("H3 C3.1", "0.100"), ("H3 C3.2", "0.100"), ("H5 C5.1", "0.565"), ("H5 C5.2 llm-A", "0.400"))}

    A.write(res, c, sorted(res.used), tmp_path / "all", constructed=True)
    with_all = json.loads((tmp_path / "all" / "constructed_result.json").read_text())
    assert with_all["planned"] == A.planned(1, 2, True) and with_all["verdicts"] == judged
    claims = json.loads((tmp_path / "all" / "constructed_claims.json").read_text())
    assert {k: v for k, v in claims.items() if k.endswith(".verdict")} == {f"{family}.verdict": judged[family] for family in ("H2", "H4")}, "12.9, row 67"
    assert with_all["metrics"] == {"comparisons_with_a_test": 2 + 1 + 2 + 2 + 2 * 2, "tests_made": 7 * 4 + 2 * 8}
    for value in (True, "D-0099"):  # 12.5 (N2)
        lab.config["h3_descriptive"] = value
        with pytest.raises(R.Refused, match=f"names {value}, which is not a decision"):
            A.results(c, ("H3",))
    lab.config["h3_descriptive"] = None
    assert A.results(c, ("H3",)).verdicts == {"H3": judged["H3"]}
    lab.config["h3_descriptive"] = cut = lab.decision("H3 is descriptive (10.9).")
    fewer = A.results(checked(lab, families), families, SENS)
    assert fewer.verdicts["H3"] == f"descriptive (10.9, {cut})" and not any(x["place"].startswith("H3") for x in fewer.sentences)
    A.write(fewer, c, sorted(fewer.used), tmp_path / "fewer", constructed=True)
    without = json.loads((tmp_path / "fewer" / "constructed_result.json").read_text())
    assert without["planned"] == A.planned(1, 0, True) and without["metrics"]["comparisons_with_a_test"] == 2 + 1 + 2 + 2 * 2
    for name in ("confirmatory", "reruns"):  # 12.5 (N3): the numbers stay, and no word says who is ahead
        judged_rows, rows = ([r for r in table(tmp_path / out, name) if r["comparison"] in ("C3.1", "C3.2")] for out in ("all", "fewer"))
        assert {r["result"] for r in rows} == {"descriptive"} and "descriptive" not in {r["result"] for r in judged_rows}
        assert {r["practically_equivalent"] for r in rows} == {""} and "False" in {r["practically_equivalent"] for r in judged_rows}
        numbers = [k for k in rows[0] if k not in ("result", "practically_equivalent")]
        assert [[r[k] for k in numbers] for r in rows] == [[r[k] for k in numbers] for r in judged_rows]
    seeds = {(r["comparison"], r["what"]) for r in table(tmp_path / "all", "training_seeds")}
    assert len(seeds) == 2 * 3 + 5 * 4, "7.2: beside every comparison that involves PPO, the curves against both arms included"
    rows = table(tmp_path / "all", "confirmatory")
    assert [(r["family"], r["result"]) for r in rows if r["comparison"] == "verdict"] == list(judged.items())
    assert [(r["comparison"], r["alpha"]) for r in rows if r["family"] == "H3"][1:] == [("C3.1", "0.0125000"), ("C3.2", "0.0125000")]
    assert [(r["detectable"], r["detectable_pairs"], r["equivalence_power"]) for r in rows if r["comparison"] == "C2.1"] == [("0.028", "120", "0.999")]
    counts = {r["group"]: r for r in table(tmp_path / "all", "curve_counts") if r["against"] == "heuristic"}
    assert {g: r["n"] for g, r in counts.items()} == {"all": "2", "without the lead time moved up": "1", **dict(zip(A.GROUPS, "200", strict=True))}
    words = ("visible at day 0 to the heuristic and to the trained arm's order formula, which both count the stock on order; to the "
             "trained policies' network only through its consequences")
    assert [g for g, r in counts.items() if words in r["note"]] == ["visible at day 0"]

    alone = A.results(checked(lab, ("H4",)), ("H4",))
    A.write(alone, c, sorted(alone.used), tmp_path / "h4", constructed=True)
    rows = table(tmp_path / "h4", "confirmatory")
    assert [(r["family"], r["comparison"]) for r in rows] == [("H4", "verdict"), ("H4", "C2.1"), ("H4", "C2.2")], "condition 1 is shown"
    assert [(r["sigma_d"], r["detectable_difference"]) for r in table(tmp_path / "all", "detectable_h1")] == formula  # 12.10 (A9)
    assert not (tmp_path / "h4" / "tables" / "constructed_detectable_h1.csv").exists()

    for name, value, family, words in (("h3", ["C3.2"], "H3", "on the lists of blocks 2 and 3 .*: missing C3.1 "),
                                       ("h3", ["C3.1", "C3.2", "C3.3"], "H3", "on the lists of blocks 2 and 3 .*: not there, or named twice, C3.3 "),
                                       ("h1", [], "H5", "on the list of block 3 .*: missing llm-A ")):
        held, lab.config[name] = lab.config[name], value
        with pytest.raises(R.Refused, match=f"the configuration's {name} differs from .*{words}"):  # 12.4 (N1)
            A.results(c, (family,))
        lab.config[name] = held


@pytest.mark.parametrize("n, word", [(8, "not distinguished"), (6, "descriptive"), (0, "no result")])
def test_a_table_calls_no_comparison_of_a_descriptive_family_ahead_or_not_distinguished(tmp_path, n, word):
    """12.5 (N3): six pairs planned make H5 descriptive. Without a pair left the row says so in either case."""
    lab = C.base(tmp_path / "lab")
    c, naive, oracle = checked(lab, ("H2",)), np.zeros((n or 6, 1)), np.ones((n or 6, 1))
    pairs = [("W", s) for s in range(n or 6)]
    even = {"sft-small": np.full((len(pairs), 1, 1), 0.5 if n else np.nan), "sft-base": np.tile([0.4, 0.6], len(pairs) // 2)[:, None, None]}
    s = A.compare(A.Data("sft-small", "sft-base", pairs, even, {arm: np.full(p.shape, "", object) for arm, p in even.items()}, naive, oracle, oracle,
                         np.zeros(1)), A.ALPHA["H5"])
    res = A.Results(studies={"C5.1": s}, verdicts={"H5": A.standing("H5", {"C5.1": s})})
    A.write(res, c, [], tmp_path, constructed=True)
    verdict, row = table(tmp_path, "confirmatory")
    assert verdict["result"].startswith("descriptive") == (n != 8) and (row["result"], row["pairs"]) == (word, str(n))
    assert row.get("practically_equivalent", "") == ("False" if n == 8 else "")


# ------------------------------------------------------------------------------------------------------ the command line
def test_the_program_in_its_three_modes(tmp_path, monkeypatch):
    def dev(lab):
        """30 dev pairs, the policies ahead by 0 and by 0.2 in turn (section 6)."""
        for w in range(6):
            lab.moved[f"D{w}"] = dict(C.PLAIN)
            for arm, k in [*((a, None) for a in ("naive", "oracle", "heuristic", "pto")), *(("ppo", k) for k in C.PPO)]:
                def change(records, skus, w=w, arm=arm):
                    for r in records:
                        extra = 20.0 * ((5 * w + r["eval_seed"]) % 2)
                        r["profit"] = {"naive": 0.0, "oracle": 100.0, "ppo": 50.0 + extra}.get(arm, 50.0)
                for kind in ("official", "dev") if (w, arm) == (0, "heuristic") else ("official",):
                    made[w, arm, k, kind] = lab.run(arm, f"D{w}", tuple(range(1000, 1005)), campaign="dev-v1", declared="dev", family="dev", kind=kind,
                                                    tseed=k, change=change, path=f"worlds/open/dev/D{w}.json")["run_id"]
        made["official"] = [name for (*_, kind), name in made.items() if kind == "official"]
        lab.config["sensitivity_runs"] = [run("sensitivity", made["official"], "--families", "H2")]

    def run(mode, inputs, *more):
        """One run of kind analysis, as the harness starts and files it."""
        lab = kit[0]
        name = f"R-{lab.now:%Y%m%d-%H%M%S}-{len(lab.events):06x}"
        lab.event("run_start", "stats-analyst", {"run_id": name, "arm": "analysis", "kind": "analysis", "inputs": inputs, "cmd": [], "worlds": None,
                                                 "campaign": None, "freezes": {}})
        out, config = lab.runs / name, tmp_path / "config.json"
        out.mkdir()
        config.write_text(json.dumps(lab.save()))
        for k, v in {"RUN_KIND": "analysis", "RUN_DIR": out, "RUN_ID": name, "CONFIG": config, "INPUTS": ",".join(inputs)}.items():
            monkeypatch.setenv(f"HARNESS_{k}", str(v))
        A.main([mode, "--ledger", str(lab.ledger), "--runs", str(lab.runs), *more], constructed=True)
        lab.event("run_end", "stats-analyst", {"run_id": name, "exit": 0, "seconds": 1.0, "files": {
            f.relative_to(out).as_posix(): {"sha": R.sha(f), "bytes": f.stat().st_size} for f in out.rglob("*") if f.is_file()}})
        return name

    kit, made = [], {}
    lab = C.base(tmp_path, before=lambda lab: (kit.append(lab), dev(lab)))
    name = lab.config["sensitivity_runs"][0]
    found = json.loads((lab.runs / name / "constructed_sensitivity.json").read_text())
    for c in ("C2.1", "C2.2"):
        assert (found[c]["sigma"], found[c]["mde"], found[c]["power"], found[c]["dev_pairs"]) == (
            pytest.approx(0.1017095, abs=1e-7), pytest.approx(0.028625, abs=1e-6), pytest.approx(0.998332, abs=1e-6), 30)

    out = lab.runs / run("checks", ["R-x"], "--blocks", "1,3")
    assert [f.name for f in out.rglob("*")] == ["constructed_checks.json"]
    text = (out / "constructed_checks.json").read_text()
    assert '"profit' not in text and not any(str(C.profit(*x)) in text for x in (("heuristic", 1), ("llm-A", 1), ("ppo", 0, 3)))

    used = sorted(A.results(checked(lab, ("H2",)), ("H2",)).used)
    with pytest.raises(R.Refused, match=f"{name}.*not an input"):
        run("tests", used, "--families", "H2")
    out = lab.runs / run("tests", [*used, name], "--families", "H2")
    row = next(r for r in table(out, "confirmatory") if r["comparison"] == "C2.1")
    assert (row["difference"], row["interval"], row["detectable"], row["equivalence_power"]) == ("0.235", "0.210 to 0.260", "0.029", "0.998")
    assert json.loads((out / "constructed_result.json").read_text())["inputs"] == sorted([*used, name])

    # 12.10 (A9): a record that rests on a run that is not official gives no figure (7.1, 13.2)
    not_official, official = made[0, "heuristic", None, "dev"], made[0, "heuristic", None, "official"]
    mixed = run("sensitivity", [not_official, *(x for x in made["official"] if x != official)], "--families", "H2")
    lab.config["sensitivity_runs"] = [mixed]
    with pytest.raises(R.Refused, match=f"{mixed}.*{not_official}"):
        run("tests", [*used, mixed], "--families", "H2")
