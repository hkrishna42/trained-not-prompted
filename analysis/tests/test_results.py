"""From constructed records to results: protocol 5.4, 7.1, 8.4 and 10.3. The answers are in section 7 of
docs/review_responses/T3.7b-expected.md, its part for D-0308 included, written before analysis/confirm.py existed, and in
section 9, each written before the code that it tests."""
import csv
import json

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


def checked(lab, families):
    return R.check(R.load(lab.ledger, lab.runs, lab.save(), constructed=True), A.blocks(families))


def results(lab, families=("H2", "H1")):
    return A.results(checked(lab, families), families)


def twice(arm, at, tseed=None):
    """The arm's run on the first world fails twice in its episode `at`, and the others are played (10.4)."""
    def play(lab):
        lab.retry(lab.run(arm, fails_in=at, tseed=tseed))
        lab.retry(lab.run(arm, fails_in=at, tseed=tseed), plays=f"all-but:{W1}/{at}/{tseed or '-'}")
        lab.run(arm, seeds=tuple(s for s in C.SEEDS if s != at), tseed=tseed)
    return play


def texts(res, where="results"):
    return [s["text"] for s in res.sentences if s["where"] == where]


def table(out, name):
    with open(out / "tables" / f"constructed_{name}.csv", newline="") as f:
        return list(csv.DictReader(f))


def shifted(factors):
    """Block 4 for some shift families: (what puts it on the list, what plays it). factors: {family: its levels}. At the j-th level
    every arm earns what it earns without shift, and the policies 5 j less."""
    name = {(w, f, j): f"{w}.{f}.up{j}" for f, levels in factors.items() for w in C.WORLDS for j in range(1, len(levels) + 1)}
    arms = [*((a, None) for a in ("naive", "oracle", "hindsight", "heuristic", "pto")), *(("ppo", k) for k in C.PPO)]

    def listed(lab):
        for (w, f, j), world in name.items():
            for arm, k in arms:
                lab.line(4, arm, world, C.SEEDS, campaign="shift-v1", tseed=k, family="shift", base_world_id=w, shift_family=f,
                         shift_level=factors[f][j - 1])
        lab.write_list(4)
        lab.cut(*(f"{f} up" for f in factors))

    def play(lab):
        for (_, _, j), world in name.items():
            def lower(records, skus, j=j):
                for r in records:
                    r["profit"] -= 5.0 * j
            for arm, k in arms:
                lab.run(arm, world, campaign="shift-v1", declared="shift", family="shift", tseed=k, change=lower if arm == "ppo" else None)
    return listed, play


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
    keys = [(w, s) for w in C.WORLDS for s in C.SEEDS]
    lab = C.base(tmp_path, swap={("llm-A", *k): None for k in keys}, excused={3: ",".join(f"llm-A/{w}/{s}/-:not-run" for w, s in keys)},
                 later=lambda lab: lab.decline(3))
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
    with pytest.raises(R.Refused, match="7.8's record for C2.1"):
        A.write(res, c, sorted(res.used), tmp_path / "bare", constructed=True)
    assert not (tmp_path / "bare").exists()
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
    assert len(last) == 4 and last[1] == last[3] and last[1].startswith(f"Not run, of the nine planned: elasticity moved down ({cut['s_b down']}), ")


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
    assert {k: v for k, v in claims.items() if k.endswith(".verdict")} == {f"{family}.verdict": v for family, v in judged.items()}
    assert with_all["metrics"] == {"comparisons_with_a_test": 2 + 1 + 2 + 2 + 2 * 2, "tests_made": 7 * 4 + 2 * 8}
    lab.config["h3_descriptive"] = True
    fewer = A.results(checked(lab, families), families, SENS)
    assert fewer.verdicts["H3"] == "descriptive (10.9)" and not any(x["place"].startswith("H3") for x in fewer.sentences)
    A.write(fewer, c, sorted(fewer.used), tmp_path / "fewer", constructed=True)
    without = json.loads((tmp_path / "fewer" / "constructed_result.json").read_text())
    assert without["planned"] == A.planned(1, 0, True) and without["metrics"]["comparisons_with_a_test"] == 2 + 1 + 2 + 2 * 2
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

    for name, value, family, words in (("h3", ["C3.2"], "H3", "on the lists of blocks 2 and 3 .*: missing C3.1 "),
                                       ("h3", ["C3.1", "C3.2", "C3.3"], "H3", "on the lists of blocks 2 and 3 .*: not there, or named twice, C3.3 "),
                                       ("h1", [], "H5", "on the list of block 3 .*: missing llm-A ")):
        held, lab.config[name] = lab.config[name], value
        with pytest.raises(R.Refused, match=f"the configuration's {name} differs from .*{words}"):  # 12.4 (N1)
            A.results(c, (family,))
        lab.config[name] = held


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
                lab.run(arm, f"D{w}", tuple(range(1000, 1005)), campaign="dev-v1", declared="dev", family="dev", kind="dev", tseed=k, change=change)
        lab.config["sensitivity_runs"] = [run("sensitivity", [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start"], "--families", "H2")]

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

    kit = []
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
