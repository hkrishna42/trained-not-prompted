"""S7's development scores beside the test scores, and what the pilot decides (10.1, 13.5). The answers are in sections 7 and 13 of
docs/review_responses/T3.7d-expected.md, written before this file and before this part of analysis/describe.py."""
import re
from dataclasses import replace
from types import SimpleNamespace

import campaigns
import constructed as C
import pytest
from campaigns import (
    DEV,
    DEV_PAIRS,
    PAIRS,
    checked,
    dev,
    loops,
    on_dev,
    pilot,
    put,
    said,
    small_models,
    tier2,
    tuned,
    whole,
)
from test_inputs import TEXT, found, of, the_size_of_the_other_designs, waits  # noqa: F401
from test_results import the_size_of_the_constructed_design  # noqa: F401

from analysis import confirm as A
from analysis import describe as D
from analysis import records as R

LOOPS = {"heuristic": 2, "pto": 3, "ppo": 4, "llm-A": 1}  # their attempts after attempt 0
ON_DEV = "It also conditions on the 2 development worlds and says nothing about other stores."
TWO_SEEDS = "With two seeds per world these intervals are too narrow (roughly 83% coverage, an analytic approximation)."
WARNED = f"{TWO_SEEDS} They also condition on the 2 development worlds and say nothing about other stores."
KEPT, FIRST = "tree-heuristic-5", "tree-heuristic-0"
FIXED = "Each sentence of this paragraph was chosen by a point estimate and not by its interval, by a rule that was fixed before any result (13.5)."
PRACTICE = ("none: its prompt was chosen in llm-A's loop, and its playbook was written over six practice episodes on development worlds, whose profit it was shown, with no rule "
            "that kept or dropped a playbook (9.7)")  # event 3760


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    """Section 1's campaign with blocks 2 and 3, S7's runs without the reference arms, and the pilot's."""
    lab = whole(tmp_path_factory.mktemp("lab"), tier2(), loops(LOOPS), dev(anchors=False), pilot())
    recorded = lab.decision("The development scores of the prompted models (T4.4).")
    return SimpleNamespace(lab=lab, c=checked(lab, ("H2",), (2, 3)), recorded=recorded)


@pytest.fixture
def c(made):
    """The checked records, of which a test may change the runs on development worlds and the configuration."""
    runs = {name: r if r.sealed else replace(r, start=dict(r.start), records={k: dict(x) for k, x in r.records.items()}, result=dict(r.result))
            for name, r in made.c.log.runs.items()}
    return replace(made.c, records=dict(made.c.records), log=replace(made.c.log, runs=runs, config=dict(made.c.log.config)))


def runs(c, campaign, arm, tree=None, seed=None):
    """The runs of an arm on development worlds, of one version or one training seed if given."""
    return [r for r in c.log.runs.values() if (r.campaign, r.arm) == (campaign, arm) and tree in (None, R.version(r.start)) and seed in (None, r.keys[0][3])]


def play(c, campaign, arm, tree=None, seed=None, **fields):
    """What these runs played, changed as campaigns.put() has it."""
    for r in runs(c, campaign, arm, tree, seed):
        put(**fields)(r.records.values(), None)


def without(c, *gone):
    c.log.runs = {name: r for name, r in c.log.runs.items() if r not in gone}


def scores(f):
    return {(r["arm"], r["dev_score"]): r for r in of(f, "dev_and_test")}


# ----------------------------------------------------------------------------------------- 7. S7, dev and test side by side
def test_the_development_scores_beside_the_test_scores(c):
    got = {k: r for k, r in scores(found(D.dev_table, c)).items() if k[0] != "llm-A-practice"}
    assert {k: (r["dev_mean"], r["dev_mean_95"], r["test_iqm"], r["test_mean"]) for k, r in got.items()} == {
        ("heuristic", "the final dev score"): ("0.530", "0.520 to 0.540", "0.465", "0.465"), ("pto", "the final dev score"): ("0.400", "0.400 to 0.400", "0.365", "0.365"),
        ("ppo", "the mean of the ten final seeds"): ("0.700", "0.700 to 0.700", "0.700", "0.700"), ("ppo", "the tuning seed"): ("0.800", "0.800 to 0.800", "0.700", "0.700")}
    assert {k: r["note"] for k, r in got.items()} == {
        ("heuristic", "the final dev score"): "carries the winner's curse of 2 selections", ("pto", "the final dev score"): "carries the winner's curse of 3 selections",
        ("ppo", "the mean of the ten final seeds"): "new training seeds; the configuration was chosen on these pairs with the tuning seed, in 4 selections",
        ("ppo", "the tuning seed"): "carries the winner's curse of 4 selections"}, "event 3706"
    assert {(r["dev_pairs"], r["test_on"], r["test_pairs"], r["test_warning"]) for r in got.values()} == {(4, "P_test", 8, D.warning(PAIRS))}
    assert {r["dev_warning"] for r in got.values()} == {f"{TWO_SEEDS} {ON_DEV}"}
    assert [got["ppo", x]["dev_episodes"] for x in ("the mean of the ten final seeds", "the tuning seed")] == [40, 4]
    assert all(r["test_iqm_95"] and r["test_mean_95"] for r in got.values())


def test_each_final_seeds_development_score(c):
    play(c, "dev-v1", "ppo", seed=103, profit=190.0)
    got = scores(found(D.dev_table, c))["ppo", "the mean of the ten final seeds"]
    assert (got["dev_mean"], got["103"], got["104"]) == ("0.720", "0.900", "0.700")


def test_the_prompted_models_stand_with_the_decision_that_records_them(c, made):
    names = ["the kept prompt's evaluator score", "the kept prompt's score on the guard's fresh pairs", "attempt 0's score on the guard's fresh pairs"]
    f = found(D.dev_table, c)
    assert {what for what in waits(f) if "llm-A:" in what} == {f"S7, llm-A: {x}" for x in names}
    assert waits(f)[f"S7, llm-A: {names[0]}"] == "the configuration's `recorded` names no decision for it"
    c.log.config["recorded"] = {"llm-A": dict.fromkeys(names, made.recorded)}
    f = found(D.dev_table, c)
    got = {score: r for (arm, score), r in scores(f).items() if arm == "llm-A"}
    assert {x: (r["dev_mean"], r["note"], r["test_on"], r["test_iqm"], r["test_mean"], r["test_pairs"]) for x, r in got.items()} == {
        x: (f"recorded in {made.recorded}", note, "P_LLM", "0.165", "0.165", 8) for x, note in zip(names, ("carries the winner's curse of 1 selection", "", ""), strict=True)}
    assert all(r["not_yet"] for r in got.values()) and not any("llm-A" in what for what in waits(f))
    practice = scores(f)["llm-A-practice", PRACTICE]
    assert (practice.get("dev_mean", ""), practice["note"], practice["test_on"], practice["test_iqm"], practice["test_mean"]) == ("", "", "P_LLM", "0.265", "0.265")
    c.log.config["recorded"]["llm-A"][names[1]] = "D-9999"
    with pytest.raises(R.Refused, match="D-9999"):
        found(D.dev_table, c)


def test_no_figure_without_its_label(c, made):
    """The number of selections is not known where the configuration names no attempt 0. The guard's pairs carry no such label."""
    c.log.config["attempts"] = {"heuristic": c.log.config["attempts"]["heuristic"]}
    c.log.config["recorded"] = {"llm-A": dict.fromkeys(D.MODEL_SCORES, made.recorded)}
    f = found(D.dev_table, c)
    unnamed = "the configuration names no run as its attempt 0 (4.2)"
    assert {what for what, why in waits(f).items() if why == unnamed} == {
        "S7, pto: the final dev score", "S7, ppo: the mean of the ten final seeds", "S7, ppo: the tuning seed", "S7, llm-A: the kept prompt's evaluator score"}
    assert {k for k in scores(f) if k[0] != "llm-A-practice"} == {
        ("heuristic", "the final dev score"), *(("llm-A", f"{x} score on the guard's fresh pairs") for x in ("the kept prompt's", "attempt 0's"))}


NO_ATTEMPT = "no run of kind tune on record that counts as an attempt"


def test_an_arm_without_an_attempt_in_the_ledger(c, made):
    """Event 3760: "0 selections" would say that nothing was chosen. The guard's pairs carry no label, so their rows stand."""
    c.log.config["recorded"] = {"llm-A": dict.fromkeys(D.MODEL_SCORES, made.recorded)}
    zero = {run for own in c.log.config["attempts"].values() for run in own["attempt_0"]}
    c.log.events = [e for e in c.log.events if not (e["type"] == "run_start" and e["data"]["kind"] == "tune" and e["data"]["arm"] in ("pto", "llm-A")
                                                    and e["data"]["run_id"] not in zero)]
    f = found(D.dev_table, c)
    assert {what for what, why in waits(f).items() if why == NO_ATTEMPT} == {"S7, pto: the final dev score", "S7, llm-A: the kept prompt's evaluator score"}
    assert {k for k in scores(f) if k[0] in ("pto", "llm-A")} == {("llm-A", f"{x} score on the guard's fresh pairs") for x in ("the kept prompt's", "attempt 0's")}
    row, = of(found(D.from_ledger, c), "attempts", arm="pto")
    assert (row["attempt_0"], row["attempts"]) == (1, 0)


@pytest.mark.parametrize("n", [3, 0])
def test_the_arms_of_the_fine_tuning_tier(tmp_path, n):
    lab = whole(tmp_path, small_models(), loops(LOOPS), campaigns.part(before=lambda lab: [tuned(lab, "sft-small") for _ in range(n)]), dev(), pilot())
    d = lab.decision("The dev scores of sft-small and sft-base (T5.3).")
    lab.config["recorded"] = {arm: {"the final dev score": d} for arm in ("sft-small", "sft-base")}
    f = found(D.dev_table, checked(lab, ("H2",), (3, 6)))
    small = {"sft-small": (f"recorded in {d}", "chosen by dev score among 3 configurations", "P_LLM")} if n else {}
    assert {arm: (r["dev_mean"], r["note"], r["test_on"]) for (arm, _), r in scores(f).items() if arm.startswith("sft-")} == small | {
        "sft-base": (f"recorded in {d}", "", "P_LLM")}
    assert waits(f).get("S7, sft-small: the final dev score") == (None if n else NO_ATTEMPT)


def test_an_arm_that_was_not_played_there(c):
    without(c, *runs(c, "dev-v1", "ppo", seed=0))
    f = found(D.dev_table, c)
    gone = "it has no official run in dev-v1"
    assert waits(f)["S7, pac-A: the final dev score"] == waits(f)["S7, ppo: the tuning seed"] == gone and ("ppo", "the tuning seed") not in scores(f)
    without(c, *(r for r in c.log.runs.values() if r.campaign == "dev-v1"))
    f = found(D.dev_table, c)
    assert waits(f) == {"S7": "no official run of campaign dev-v1"} and not scores(f)


def test_s7_waits_for_its_blocks(c):
    c.closed = {1: None, 3: None}
    assert waits(found(D.dev_table, c))["S7, pac-A: the final dev score"] == "block 2 was not read"
    c.closed = {1: None, 2: None, 3: "it is open"}
    assert waits(found(D.dev_table, c))["S7, llm-A"] == "block 3 is not closed: it is open"
    c.closed = {1: "it is open", 2: None, 3: None}
    assert waits(found(D.dev_table, c)) == {"S7": "block 1 is not closed: it is open"}


def test_whose_episodes_are_the_anchors(c, tmp_path):
    used = found(D.dev_table, c).used
    assert {r.id for r in runs(c, "pilot-v1", "naive") + runs(c, "pilot-v1", "oracle")} <= used, "dev-v1 has none of its own"
    lab = whole(tmp_path, loops(LOOPS), dev(), pilot(oracle={"profit": 999.0, "hindsight_bound": None}))
    own = checked(lab, ("H2",))
    f = found(D.dev_table, own)
    assert scores(f)["heuristic", "the final dev score"]["dev_mean"] == "0.530" and not f.used & {r.id for r in runs(own, "pilot-v1", "oracle")}


@pytest.mark.parametrize("arm", ["naive", "oracle", "hindsight"])
@pytest.mark.parametrize("tree", ["another tree", None])
def test_anchors_of_another_version(c, arm, tree):
    one = runs(c, "dev-v1", "heuristic")[0]
    one.start["freezes"] = {k: v for k, v in (one.start["freezes"] | {f"arm:{arm}": tree}).items() if v}
    with pytest.raises(R.Refused, match=f"arm:{arm}"):
        found(D.dev_table, c)


def test_a_reference_arm_that_was_frozen_after_another_ones_pilot_runs(c):
    one = runs(c, "pilot-v1", "naive")[0]
    one.start["freezes"] = {"arm:naive": "tree-naive"}
    assert scores(found(D.dev_table, c))["heuristic", "the final dev score"]["dev_mean"] == "0.530"
    one.start["freezes"] = {"arm:naive": "tree-naive-2"}
    with pytest.raises(R.Refused, match="two versions of naive"):
        found(D.dev_table, c)
    runs(c, "pilot-v1", "naive")[1].start["freezes"] = {"arm:naive": "tree-naive-2"}
    with pytest.raises(R.Refused, match="arm:naive"):
        found(D.dev_table, c)


def test_anchors_whose_version_nobody_recorded(c):
    """Every run says the same of it, that is nothing."""
    for r in (r for r in c.log.runs.values() if r.campaign in ("dev-v1", "pilot-v1")):
        r.start["freezes"] = {k: v for k, v in r.start["freezes"].items() if k != "arm:hindsight"}
    with pytest.raises(R.Refused, match="do not all record the tree of arm:hindsight"):
        found(D.dev_table, c)


def test_no_anchors_at_all(c):
    without(c, *runs(c, "pilot-v1", "naive"))
    with pytest.raises(R.Refused, match="naive has no official episode on the development pairs"):
        found(D.dev_table, c)


def test_another_version_than_on_the_test_worlds(c):
    for r in runs(c, "dev-v1", "pto"):
        r.start["freezes"] = r.start["freezes"] | {"arm:pto": "another tree"}
    with pytest.raises(R.Refused, match="pto .*another version"):
        found(D.dev_table, c)


def test_the_same_pairs_for_every_arm(c):
    gone = runs(c, "dev-v1", "pto")[0]
    del gone.records["pto", DEV[0], 1001, None]
    with pytest.raises(R.Refused, match="dev-v1 has 3 development pairs of pto"):
        found(D.dev_table, c)


def test_a_seed_with_fewer_pairs(c):
    without(c, runs(c, "dev-v1", "ppo", seed=108)[1])
    with pytest.raises(R.Refused, match="dev-v1 has 2 development pairs of ppo with training seed 108"):
        found(D.dev_table, c)


def test_two_versions_that_nothing_names(c):
    one = runs(c, "dev-v1", "heuristic")[1]
    one.start["freezes"] = one.start["freezes"] | {"arm:heuristic": "another tree"}
    with pytest.raises(R.Refused, match="two versions of heuristic"):
        found(D.dev_table, c)


def test_what_is_not_read_on_development_worlds(tmp_path):
    """A second look, a run that failed, one that is no official run, a stale one, and an episode on a changed world."""
    def more(lab):
        on_dev(lab, "heuristic", "dev-v1", profit=199.0)
        on_dev(lab, "heuristic", "dev-v1", kind="dev", profit=199.0)
        world = f"{DEV[0]}.s_D-3"
        lab.moved[world] = C.PLAIN | {"base_world_id": DEV[0], "shift_family": "s_D", "shift_level": {"param": "s_D", "value": 3.0}}
        lab.run("oracle", world, (1000,), campaign="pilot-v1", declared="dev", family="dev", path=f"worlds/open/dev/{world}.json", change=put(profit=999.0))
    first = dev(anchors=False)
    lab = whole(tmp_path, loops(LOOPS), SimpleNamespace(**{**vars(first), "before": lambda lab: (first.before(lab), more(lab))}), pilot())
    late = lab.decision("The simulator had a fault (10.6).")
    own = checked(lab, ("H2",))
    f = found(D.dev_table, own)
    assert scores(f)["heuristic", "the final dev score"]["dev_mean"] == "0.530"
    again = runs(own, "dev-v1", "heuristic")[2:]
    assert len(again) == 2 and not f.used & {r.id for r in again}
    others = {r["run_id"]: r["why"] for r in R.other_runs(own, f.used, f.used)}
    assert all("a second look at 2 of its episodes" in others[r.id] for r in again)
    earlier = runs(own, "dev-v1", "heuristic")[:2]
    own.log.config["stale"] = {r.id: "D-0001" for r in earlier}
    f = found(D.dev_table, own)
    assert scores(f)["heuristic", "the final dev score"]["dev_mean"] == "0.990", "a stale run is no look for one that started after that decision"
    others = {r["run_id"]: r["why"] for r in R.other_runs(own, f.used, f.used)}
    assert not any("a second look" in words for words in others.values()) and not {r.id for r in again} & others.keys()
    own.log.config["stale"] = {r.id: late for r in earlier}  # filed when both had been played (event 3760)
    with pytest.raises(R.Refused, match=r"dev-v1 has 0 development pairs of heuristic and 4 of all arms together, and the evaluator has 4 \(10.1\), and a second look is not read \(7.1\)"):
        found(D.dev_table, own)


def test_an_episode_above_its_bound_on_a_development_world(c, made):
    own = runs(c, "dev-v1", "ppo", seed=103)[0]
    own.records["ppo", DEV[0], 1000, 103]["profit"] = 250.1
    res = A.results(c, ("H2",))
    with pytest.raises(R.Refused, match=f"one episode is above the hindsight bound of its pair: ppo/{DEV[0]}/1000/103 of {own.id}") as e:
        D.add(res, c)
    assert "250.1" not in str(e.value)
    c.log.config["above_bound"] = {f"ppo/{DEV[0]}/1000/103 of {own.id}": made.recorded}
    res = A.results(c, ("H2",))
    D.add(res, c)
    assert scores(res)["ppo", "the mean of the ten final seeds"]["dev_mean"] == "0.720" and res.above == {f"ppo/{DEV[0]}/1000/103 of {own.id}"}
    assert res.tables["dev_held_to_the_bound"] == [{"on": "dev-v1", "compared": 64, "without_a_bound": 0, "above": 1}, {"on": "pilot-v1", "compared": 24, "without_a_bound": 0, "above": 0}]


@pytest.mark.parametrize("tree", [KEPT, FIRST])
def test_each_version_of_the_pilots_heuristic_is_held_to_its_bound(c, made, tree):
    own = runs(c, "pilot-v1", "heuristic", tree)[1]
    own.records["heuristic", DEV[1], 1000, None]["profit"] = 251.0
    assert found(D.framing, c).above == {f"heuristic/{DEV[1]}/1000/- of {own.id}"}
    without(c, *runs(c, "pilot-v1", "heuristic", FIRST if tree == KEPT else KEPT))
    c.log.config.pop("e_c_run")  # it was made on the runs of attempt 0, which are gone if the kept version stands for both
    c.log.config["versions"] = {"pilot-v1": [{"heuristic": {"heuristic": tree, "heuristic, attempt 0": tree}}, made.recorded]}
    assert of(found(D.framing, c), "dev_held_to_the_bound") == [{"on": "pilot-v1", "compared": 20, "without_a_bound": 0, "above": 1}], "one version under two names is counted once"


def test_an_episode_without_a_bound(c):
    for r in runs(c, "pilot-v1", "hindsight"):
        r.start["freezes"] = {}
    without(c, *runs(c, "pilot-v1", "hindsight"))
    assert of(found(D.framing, c), "dev_held_to_the_bound") == [{"on": "pilot-v1", "compared": 0, "without_a_bound": 20, "above": 0}]


def test_a_file_that_is_not_the_one_in_the_ledger(tmp_path):
    lab = whole(tmp_path, dev(), pilot())
    own = checked(lab, ("H2",))
    for campaign, part in (("dev-v1", D.dev_table), ("pilot-v1", D.framing)):
        file = runs(own, campaign, "oracle")[0].folder / "episodes.jsonl"
        text = file.read_text()
        file.write_text(text.replace("200.0", "201.0"))
        with pytest.raises(R.Refused, match=f"of {campaign}: 1 files differ from their recorded hashes"):
            found(part, own)
        file.write_text(text)
    file = own.log.runs[own.log.config["e_c_run"]].folder / "result.json"  # of the count
    file.write_text(file.read_text().replace('"short": 5', '"short": 4'))
    with pytest.raises(R.Refused, match=f"{file.parent.name} of pilot-v1: 1 files differ from their recorded hashes or are absent: result.json"):
        found(D.framing, own)


# ----------------------------------------------------------------------------------------- 13. what the pilot decides
HEADROOM = ("On development worlds, a lightly tuned heuristic already closed most of the gap between the naive rule and the reference planner (0.900, interval 0.890 to 0.910, the best "
            "of six versions on the pairs it was chosen on), so little headroom was left for learning relative to that planner.")
PRICING = "In this store, pricing accounted for 10.0% of the gap between the naive rule and the reference planner on development worlds, so the study is in effect one of ordering{}."
NO_PRICING = ("In this store, the reference planner gained nothing from setting prices, markdowns included, on development worlds (pricing share {}), so the study is in effect one of "
              "ordering.")
MARGIN = ("Under an untuned base-stock rule{}, the simulated store's realised gross margin on development worlds, which the assumed margin band largely sets, was {} (interval {} to {}), "
          "{} the 0.214 to 0.277 range of store-wide gross margins reported for US grocery stores and supercenters, and for the M5 retailer as a whole, in 2011 to 2016.")
TIED = (" In this simulator each SKU's margin and its book price response are tied (its book elasticity is the inverse of its margin), so the store's book price responses also differ from "
        "those the tie would give at a US grocer's margins. In which direction that moves the pricing results is not known.")
RATE = "The M5 retailer's rate is consolidated and store-wide, and the scope of its cost of sales was not read (D-0123)."
WROTE_OFF = "Under an untuned base-stock rule{}, the simulated store wrote off {} (interval {} to {}) of the units it received in the {} shelf-life class on development worlds, "
INSIDE = "within the 4 to 12 percent all-cause retail loss of US fresh food groups in 2010."
ABOVE = "above the all-cause retail loss of every US fresh food group in 2010 (4 to 12 percent), so the simulated store's {} items spoil more than US retail data suggest."
BELOW = ("below the all-cause retail loss of every US fresh food group in 2010 (4 to 12 percent). Expiry is only part of that loss, but the simulator's picking rule, oldest first, and its "
         "single daily price both understate spoilage (env_spec L7), so spoilage, and with it the value of markdowns, may be understated here.")
WITH = " with expiry-triggered markdowns"
SHORT = " It left short items unstocked on 10.0% of SKU-days (360 SKU-days). On 5 of these its rule expected a case to pay, and on the others it expected none to."
MEDIUM = " It left medium items unstocked on 2.0% of SKU-days, items on which its rule expected no case to pay."
NO_REASON = "No reason is given for this, because the SKU-days on which a case was expected to pay could not be counted."
DIFFERENT = ("To count the SKU-days on which a case was expected to pay, its 4 episodes were played again beside a second version of its rule: 3 of them did not come out the same, and in 1 "
             "the two versions asked for another price or order, so no count is reported (10.1).")


def texts(f, where="results"):
    return [x["text"] for x in f.sentences if (x["place"], x["where"]) == ("pilot", where)]


def rules(f):
    return {r["rule"]: r for r in of(f, "framing")}


def test_everything_that_the_pilot_says(c):
    f = found(D.framing, c)
    assert texts(f) == [HEADROOM, PRICING.format(" with markdowns"), MARGIN.format(WITH, *["0.277"] * 3, "within"), RATE,
                        WROTE_OFF.format(WITH, *["12.0%"] * 3, "short") + INSIDE + SHORT, WROTE_OFF.format(WITH, *["3.0%"] * 3, "medium") + BELOW + MEDIUM, FIXED, WARNED]
    assert texts(f, "abstract") == [HEADROOM, f"{TWO_SEEDS} {ON_DEV}", PRICING.format(" with markdowns")], "7.3's warning stands beside the interval"
    assert {name: (r["value"], r["value_95"], r["limits"], r["outcome"]) for name, r in rules(f).items()} == {
        "little headroom": ("0.900", "0.890 to 0.910", "0.9 or more", "met"), "little pricing value": ("10.0%", "10.0% to 10.0%", "0.1 or less", "met"),
        "margin": ("0.277", "0.277 to 0.277", "0.214 to 0.277", "within"), "spoilage, short life": ("12.0%", "12.0% to 12.0%", "0.04 to 0.12", "within"),
        "spoilage, medium life": ("3.0%", "3.0% to 3.0%", "0.04 to 0.12", "below")}
    assert rules(f)["little pricing value"]["the_paper_calls_itself"] == "an ordering study with markdowns" and rules(f)["little pricing value"]["iqm"] == "10.0%"
    assert {r["warning"] for r in rules(f).values()} == {D.warning(DEV_PAIRS, dev=True)} and ON_DEV in D.warning(DEV_PAIRS, dev=True)


def test_the_fixed_words_are_the_protocols():
    words = {name: f"`<{name}>`" for name in ("NS_dev", "lo", "hi", "PS_dev", "RGM", "RGM_lo", "RGM_hi", "WR_c", "WR_lo", "WR_hi", "c", "U_c", "u_c", "e_c")}
    for name, text in D.FRAMING.items():
        filled = text.format(**words, markdowns=" with markdowns", expiry=WITH)
        assert filled in TEXT, name
    assert len(D.FRAMING) == 14


def test_the_limit_of_the_headroom_rule(c):
    play(c, "pilot-v1", "heuristic", KEPT, profit=lambda i, _: (191.0, 194.0, 188.0, 186.0)[i])
    f = found(D.framing, c)
    assert HEADROOM[:40] not in " ".join(texts(f) + texts(f, "abstract")) and rules(f)["little headroom"]["outcome"] == "not met"
    assert texts(f)[-1] == WARNED and texts(f, "abstract") == [PRICING.format(" with markdowns")], "no interval in the abstract, so no warning either"
    play(c, "pilot-v1", "heuristic", KEPT, profit=lambda i, _: (180.0, 183.0, 198.0, 199.0)[i])
    f = found(D.framing, c)
    assert D.summary([0.80, 0.83, 0.98, 0.99], DEV_PAIRS)["mean"] < 0.9, "rounding leaves it below"
    assert rules(f)["little headroom"]["outcome"] == "met" and texts(f)[0].startswith("On development worlds, a lightly tuned heuristic")
    play(c, "pilot-v1", "heuristic", KEPT, profit=189.96)
    assert rules(found(D.framing, c))["little headroom"]["value"] == "0.8996", "0.900 would hide on which side of the limit it lies"


def test_the_mean_decides_and_not_the_interquartile_mean(c):
    play(c, "pilot-v1", "heuristic", KEPT, profit=lambda i, _: (180.0, 189.0, 189.0, 202.0)[i])
    play(c, "pilot-v1", "oracle-list", profit=lambda i, _: (170.0, 190.0, 200.0, 195.0)[i])
    f = found(D.framing, c)
    kept = next(r for r in of(f, "pilot") if r["arm"] == "heuristic")
    assert (kept["mean"], kept["iqm"], rules(f)["little headroom"]["outcome"]) == ("0.900", "0.890", "met")
    share = rules(f)["little pricing value"]
    assert (share["value"][:3], share["iqm"], share["outcome"]) == ("11.", "7.5%", "not met") and texts(f, "abstract")[1:] == [f"{TWO_SEEDS} {ON_DEV}"]


@pytest.mark.parametrize("list_price, markdowns, says, itself, value", [
    (189.0, True, [], "", "11.0%"), (200.0, True, [NO_PRICING.format("0.0%")], "an ordering study", "0.0%"), (205.0, True, [NO_PRICING.format("-5.0%")], "an ordering study", "-5.0%"),
    (190.0, False, [PRICING.format("")], "an ordering study", "10.0%"), (189.96, True, [], "", "10.04%")])
def test_the_rule_on_the_pricing_share(c, list_price, markdowns, says, itself, value):
    play(c, "pilot-v1", "oracle-list", profit=list_price)
    c.log.config["markdowns"] = markdowns
    f = found(D.framing, c)
    r = rules(f)["little pricing value"]
    assert texts(f, "abstract")[2:] == says and (r["value"], r["the_paper_calls_itself"]) == (value, itself) and r["outcome"] == ("met" if says else "not met")
    assert [x for x in texts(f) if x.startswith("In this store")] == says


def test_the_pricing_share_varies(c):
    play(c, "pilot-v1", "oracle-list", profit=lambda i, _: (180.0, 190.0, 200.0, 190.0)[i])
    r = rules(found(D.framing, c))["little pricing value"]
    assert (r["value"], r["value_95"], r["iqm"], r["outcome"]) == ("10.0%", "5.0% to 15.0%", "10.0%", "met") and r["iqm_95"]
    dev_c = D.pilot(c)
    assert D.pricing_share(dev_c, DEV_PAIRS, set()) == pytest.approx([0.2, 0.1, 0.0, 0.1])


@pytest.mark.parametrize("fields, printed, side", [
    ({"spoilage_cost": 22.0}, "0.278", "above"), ({"cogs": 763.0}, "0.214", "within"), ({"cogs": 764.0}, "0.213", "below"), ({"spoilage_cost": 22.96}, "0.27704", "above")])
def test_the_margins_side(c, fields, printed, side):
    play(c, "pilot-v1", "heuristic", FIRST, **fields)
    f = found(D.framing, c)
    text = next(x for x in texts(f) if "gross margin on" in x)
    assert text.startswith(MARGIN.format(WITH, printed, *text.split("(interval ")[1].split(")")[0].split(" to "), side)) and text.endswith(TIED) == (side != "within")
    assert rules(f)["margin"]["outcome"] == side and texts(f)[texts(f).index(text) + 1] == RATE


@pytest.mark.parametrize("spoiled, value, side", [(13, "13.0%", ABOVE.format("short")), (4, "4.0%", INSIDE), (3, "3.0%", BELOW), (12.01, "12.01%", ABOVE.format("short"))])
def test_the_write_offs_side(c, spoiled, value, side):
    play(c, "pilot-v1", "heuristic", FIRST, spoiled_units_by_class={"short": spoiled, "medium": 3, "non_perishable": 0})
    text = next(x for x in texts(found(D.framing, c)) if "in the short shelf-life class" in x)
    assert text == WROTE_OFF.format(WITH, value, *text.split("(interval ")[1].split(")")[0].split(" to "), "short") + side + SHORT


def test_ratios_of_sums_and_not_means_of_ratios(c):
    last = runs(c, "pilot-v1", "heuristic", FIRST)[1].records["heuristic", DEV[1], 1001, None]
    last |= {"revenue": 200.0, "cogs": 100.0, "received_units_by_class": {"short": 300, "medium": 100, "non_perishable": 0}, "spoiled_units_by_class": {"short": 60, "medium": 3, "non_perishable": 0}}
    f = found(D.framing, c)
    assert (rules(f)["margin"]["value"], rules(f)["margin"]["value_95"]) == ("0.284", "0.277 to 0.295")
    assert (rules(f)["spoilage, short life"]["value"], rules(f)["spoilage, short life"]["value_95"]) == ("16.0%", "12.0% to 18.0%")


def test_what_stands_beside_the_realism_figures(c):
    play(c, "pilot-v1", "naive", unstocked_sku_days_by_class={"short": 9, "medium": 0, "non_perishable": 0})
    got = {r["arm"]: r for r in of(found(D.framing, c), "store_realism")}
    assert list(got) == ["heuristic, attempt 0", "naive", "oracle"]
    assert {(r["RGM"], r["written_off_short"], r["written_off_medium"], r["sku_days_short"]) for r in got.values()} == {("0.277", "12.0%", "3.0%", 3600)}
    assert [(r["unstocked_short"], r["unstocked_sku_days_short"], r["unstocked_medium"]) for r in got.values()] == [("10.0%", 360, "2.0%"), ("1.0%", 36, "0.0%"), ("10.0%", 360, "2.0%")]
    assert [(r.get("a_case_expected_short", ""), r.get("a_case_expected_medium", "")) for r in got.values()] == [(5, 0), ("", ""), ("", "")]


# -- the count behind the reason: section 13 of docs/review_responses/T3.3e-expected.md
def the_count(c, **metrics):
    """The run that the configuration names, with these numbers."""
    run = c.log.runs[c.log.config["e_c_run"]]
    run.result["metrics"] = run.result["metrics"] | metrics
    return run


WITHOUT_A_REASON = [WROTE_OFF.format(WITH, *["12.0%"] * 3, "short") + INSIDE + " It left short items unstocked on 10.0% of SKU-days.", NO_REASON,
                    WROTE_OFF.format(WITH, *["3.0%"] * 3, "medium") + BELOW + " It left medium items unstocked on 2.0% of SKU-days.", NO_REASON]


def test_the_count_of_unstocked_days_on_which_a_case_should_pay(c):
    """Of the run that the configuration names, which is an input of the analysis then."""
    own = the_count(c, e_c={"short": 7, "medium": 1})
    f = found(D.framing, c)
    assert SHORT.replace("On 5", "On 7") in " ".join(texts(f)) and " On 1 of these its rule expected a case to pay" in texts(f)[-3]
    assert own.id in f.used and not own.records
    for r in runs(c, "pilot-v1", "heuristic", FIRST):  # nothing is read from attempt 0's own runs, where the runner writes no such count
        r.result["metrics"] = r.result["metrics"] | {"e_c": {"short": 1, "medium": 1}}
    assert texts(found(D.framing, c)) == texts(f)


def test_no_run_of_the_count_is_named(c):
    own = c.log.config.pop("e_c_run")
    f = found(D.framing, c)
    assert texts(f)[4:] == [*WITHOUT_A_REASON, FIXED, WARNED] and own not in f.used
    assert of(f, "store_realism")[0]["a_case_expected_short"] == "not reported"


def test_a_count_that_found_a_difference(c):
    """10.1: no number of it is reported, and the difference is. Each of its numbers stands in a table too, so it is a claim (13.2)."""
    own = the_count(c)
    del own.result["metrics"]["e_c"]
    own.result["tables"] = {"differences": [{"pair": pair, "fields": fields, "items": 1, "sku_days": days} for pair, fields, days in (
        ("a", "profit", 0), ("b", "profit, sales_units", 2), ("c", "sales_units", 0))]}
    f = found(D.framing, c)
    assert texts(f)[4:] == [*WITHOUT_A_REASON, DIFFERENT, FIXED, WARNED] and own.id in f.used and not any("played again" in x for x in texts(f, "abstract"))
    first, *others = of(f, "store_realism")
    assert (first["a_case_expected_short"], first["episodes_played_again"], first["episodes_that_differ"], first["episodes_with_another_price_or_order"]) == ("not reported", 4, 3, 1)
    assert not any("episodes_that_differ" in r for r in others) and {"4", "3", "1"} <= {v for k, v in D.claims_of({"store_realism": [first]}).items() if ".episodes_" in k}
    own.result["tables"]["differences"][0]["fields"] = ""  # an episode in which the two versions alone differ came out the same
    own.result["tables"]["differences"][0]["sku_days"] = 5
    assert " 2 of them did not come out the same, and in 2 the two versions " in texts(found(D.framing, c))[-3]


OF_PILOT_V1 = "it is no official run of pilot-v1 on development worlds that ended ok and that still counts"
NOT_THE_COUNT = {  # what the named run is otherwise, and the message
    "unknown to the ledger": (lambda own, c, d: c.log.config.update(e_c_run="R-none"), OF_PILOT_V1),
    "of kind tune": (lambda own, c, d: c.log.config.update(e_c_run=c.log.config["attempts"]["heuristic"]["attempt_0"][0]), OF_PILOT_V1),
    "of another campaign": (lambda own, c, d: own.start.update(campaign="dev-v1"), OF_PILOT_V1),
    "failed": (lambda own, c, d: setattr(own, "end", own.end | {"exit": 1}), OF_PILOT_V1),
    "on a test world": (lambda own, c, d: setattr(own, "sealed", True), OF_PILOT_V1),
    "stale": (lambda own, c, d: c.log.config.update(stale={own.id: d}), OF_PILOT_V1),
    "another mode": (lambda own, c, d: own.start.update(cmd=["versions" if x == "count" else x for x in own.start["cmd"]]), "analysis.pilot count did not make it"),
    "the runner's": (lambda own, c, d: own.start.update(cmd=["python", "-m", "experiments.evaluate", "--arm", "heuristic"]), "analysis.pilot count did not make it"),
    "on one run of two": (lambda own, c, d: own.start.update(inputs=own.start["inputs"][:1]), "it was not made on exactly the runs that hold attempt 0's records there"),
    "on a run more": (lambda own, c, d: own.start.update(inputs=[*own.start["inputs"], "R-more"]), "it was not made on exactly the runs that hold attempt 0's records there"),
    "a class held back": (lambda own, c, d: the_count(c, e_c={"short": 5}), "it holds back a class")}


@pytest.mark.parametrize("case", NOT_THE_COUNT)
def test_a_run_that_is_not_the_count(c, made, case):
    change, words = NOT_THE_COUNT[case]
    change(the_count(c), c, made.recorded)
    with pytest.raises(R.Refused, match=re.escape(f"`e_c_run` names {c.log.config['e_c_run']}, and {words}")):
        found(D.framing, c)


def test_a_count_with_the_label_of_an_arm_would_stop_the_whole_campaign(c):
    """So analysis/pilot.py refuses to make one (section 7 of its page)."""
    the_count(c).start.update(arm="heuristic", freezes={})
    with pytest.raises(R.Refused, match="of pilot-v1 played a version of heuristic that D-.* does not name"):
        found(D.framing, c)


@pytest.mark.parametrize("short, medium, refused", [(360, 72, None), (361, 0, "short"), (0, 73, "medium")])
def test_more_days_on_which_a_case_should_pay_than_unstocked_ones(c, short, medium, refused):
    """prof-stats' fourth minor: "On 361 of these" would be false. Attempt 0 left 360 short and 72 medium SKU-days unstocked."""
    the_count(c, e_c={"short": short, "medium": medium})
    if not refused:
        assert " On 360 of these its rule expected a case to pay" in " ".join(texts(found(D.framing, c)))
        return
    with pytest.raises(R.Refused) as e:
        found(D.framing, c)
    assert str(e.value) == (f"`e_c` of pilot-v1 counts more {refused}-life SKU-days on which a case was expected to pay than attempt 0 left unstocked (10.1, 13.5)"), "no number"


def test_no_price_below_list_for_any_perishable(c):
    c.log.config["markdowns"] = False
    assert [x for x in texts(found(D.framing, c)) if "expiry-triggered" in x] == []
    assert texts(found(D.framing, c))[2] == MARGIN.format("", *["0.277"] * 3, "within")


def test_a_class_of_which_nothing_was_received(c):
    play(c, "pilot-v1", "heuristic", FIRST, received_units_by_class={"short": 0, "medium": 100, "non_perishable": 900}, spoiled_units_by_class={"short": 0, "medium": 3, "non_perishable": 0})
    f = found(D.framing, c)
    assert not any("short" in x for x in texts(f)) and rules(f)["spoilage, short life"]["outcome"] == "no unit received"
    assert of(f, "store_realism")[0]["written_off_short"] == ""


def test_the_pilot_under_the_fallback(c, made):
    c.log.config |= {"fallback": made.recorded, "fallback_words": {}}
    without(c, *runs(c, "pilot-v1", "oracle"), *runs(c, "pilot-v1", "oracle-list"))
    f = found(D.framing, A.fallback(c))
    assert (rules(f)["little headroom"]["value"], rules(f)["little headroom"]["outcome"]) == ("0.600", "not met") and not texts(f, "abstract")
    gone = f"not available ({made.recorded})"
    assert (rules(f)["little pricing value"]["outcome"], rules(f)["little pricing value"]["the_paper_calls_itself"]) == (gone, "")
    assert [r.get("mark", "") for r in of(f, "store_realism")] == ["", "", gone] and [r["RGM"] for r in of(f, "store_realism")[:2]] == ["0.277"] * 2
    assert D.pricing_share(A.fallback(c), DEV_PAIRS, set()) == pytest.approx([float("nan")] * 4, nan_ok=True)
    assert scores(found(D.dev_table, A.fallback(c)))["heuristic", "the final dev score"]["dev_mean"] == "0.353"


def test_no_pricing_share_under_the_fallback(c, made):
    """oracle-list's episodes are on file. The planner that a share needs beside them is not available."""
    c.log.config |= {"fallback": made.recorded, "fallback_words": {}}
    own = D.pilot(c)
    assert ("oracle-list", *DEV_PAIRS[0], None) in own.records
    assert D.pricing_share(own, DEV_PAIRS, set()) == pytest.approx([float("nan")] * 4, nan_ok=True)


def test_the_table_per_arm_of_the_pilot(c):
    got = {r["arm"]: (r["mean"], r["mean_NS_h"], r["note"]) for r in of(found(D.framing, c), "pilot")}
    assert got == {"naive": ("0.000", "0.000", ""), "oracle": ("1.000", "0.667", ""), "hindsight": ("1.500", "1.000", ""), "oracle-list": ("0.900", "0.600", ""),
                   "heuristic": ("0.900", "0.600", "the best of up to six versions on the pairs it was chosen on (10.1)"), "heuristic, attempt 0": ("0.500", "0.333", "")}


def test_the_same_version_as_attempt_0_and_as_the_kept_one(c, made):
    without(c, *runs(c, "pilot-v1", "heuristic", KEPT))
    c.log.config["versions"] = {"pilot-v1": [{"heuristic": {"heuristic": FIRST, "heuristic, attempt 0": FIRST}}, made.recorded]}
    f = found(D.framing, c)
    assert rules(f)["little headroom"]["value"] == "0.500" and rules(f)["margin"]["value"] == "0.277"


def test_versions_that_the_decision_does_not_tell_apart(c, made):
    named = c.log.config.pop("versions")
    with pytest.raises(R.Refused, match="pilot-v1 has two versions of heuristic"):
        found(D.framing, c)
    c.log.config["versions"] = {"pilot-v1": [named["pilot-v1"][0], "D-9999"]}
    with pytest.raises(R.Refused, match="names D-9999, which is not a decision in the ledger"):
        found(D.framing, c)
    c.log.config["versions"] = named
    third = runs(c, "pilot-v1", "heuristic", KEPT)[1]
    third.start["freezes"] = third.start["freezes"] | {"arm:heuristic": "tree-heuristic-3"}
    with pytest.raises(R.Refused, match=f"{third.id} of pilot-v1 played a version of heuristic that {named['pilot-v1'][1]} does not name"):
        found(D.framing, c)


@pytest.mark.parametrize("arm, tree, named", [("naive", None, "naive"), ("oracle", None, "oracle"), ("oracle-list", None, "oracle-list"), ("heuristic", KEPT, "heuristic"),
                                              ("heuristic", FIRST, "heuristic, attempt 0")])
def test_a_pilot_without_one_of_its_arms(c, arm, tree, named):
    without(c, *runs(c, "pilot-v1", arm, tree))
    with pytest.raises(R.Refused, match=f"pilot-v1 has no episode of {named}$"):
        found(D.framing, c)


def test_a_pilot_with_fewer_pairs(c, monkeypatch):
    without(c, runs(c, "pilot-v1", "oracle-list")[0])
    with pytest.raises(R.Refused, match="pilot-v1 has 2 development pairs of oracle-list"):
        found(D.framing, c)
    monkeypatch.setattr(D, "DEV_SEEDS", 5)
    without(c, *runs(c, "pilot-v1", "oracle-list"))
    with pytest.raises(R.Refused, match="the evaluator has 10"):
        found(D.framing, c)


def test_a_pilot_that_no_official_run_played(c):
    without(c, *(r for r in c.log.runs.values() if r.campaign == "pilot-v1"))
    f = found(D.framing, c)
    assert f.tables == {"waits": [{"what": "what the pilot decides (13.5)", "why": "no official run of campaign pilot-v1"}]} and not f.sentences


def test_the_pilots_episodes_for_the_other_module(c):
    own = D.pilot(c)
    assert {k[0] for k in own.records} == {"naive", "oracle", "hindsight", "oracle-list", "heuristic"} and len(own.records) == 20 and own.log is c.log
    assert own.records["heuristic", DEV[0], 1000, None]["profit"] == 192.0 and all(r["run_id"] in c.log.runs for r in own.records.values()) and own.missing == {}


def test_the_pilots_sentences_come_first_in_the_abstract(c):
    res = A.results(c, ("H2",))
    before = said(res, where="abstract")
    D.add(res, c)
    assert said(res, where="abstract") == [HEADROOM, f"{TWO_SEEDS} {ON_DEV}", PRICING.format(" with markdowns"), *before] and before
    assert said(res, "pilot") == texts(found(D.framing, c)) and res.tables["pilot"] and res.tables["dev_and_test"]
    assert said(res, "table pilot", where="caption") == ["The pilot of section 10.1, on development worlds. No claim rests on it."]
    assert said(res, "table dev_and_test", where="caption") == [  # event 3706
        ("The dev worlds also differ from the test worlds in store and window. So a fall from dev to test is not read as a weakness of an arm, and the falls are not compared "
         "between arms.")]


def test_the_pilots_sentences_under_the_fallbacks_words(c, made):
    c.log.config |= {"fallback": made.recorded, "fallback_words": {"the reference planner": "the hindsight bound", "that planner": "that bound"}}
    play(c, "pilot-v1", "heuristic", KEPT, profit=lambda i, _: (240.0, 236.0, 238.0, 240.0)[i])
    f = found(D.framing, A.fallback(c))
    text = A.reworded(f.sentences, c.log.config)[0]["text"]
    assert text.startswith("On development worlds, a lightly tuned heuristic already closed most of the gap between the naive rule and the hindsight bound (0.923, ")
    assert text.endswith("relative to that bound.")
