"""What the reference planners report of themselves (protocol 5.1), and which arms write it: three findings of T3.3b's second review
(m4 to m6) that were left for T3.5b, the count of re-plans first (event 3776). The code behind them is older than these tests, so
they are green from the start. breaks_t35b.py has for each the change that turns it red."""
import functools
import json

import pytest
import simkit as K
from test_arm_process import OF_104, SHORT, model_run, plant, played, trained

import experiments.evaluate as ev
from experiments import refdp, refmip

SMALL = K.make_world(n=3, t=14, w=8, h=8, d_cap=6, q_max=64, sku={"shelf_life": [0, 3, 5]}, family="dev", world_id="dev-reports")


def line(arm):
    """The episode's line of by_sku.jsonl, from the code that plays it in the episode's process."""
    return json.loads(ev.encode(ev.play(arm, SMALL, 0, kind="dev", run_id="R", campaign=None)["by_sku"]))


@pytest.mark.parametrize("arm", ["oracle", "oracle-list"])
@pytest.mark.parametrize("forgets", [[], [(1, 3), (0, 6), (1, 9)]], ids=["no plan forgets", "three days forgotten"])
def test_each_re_plan_is_counted_and_listed_with_its_sku_and_day(arm, forgets, monkeypatch):
    """5.1: the report gives "the re-plans". 5.4 prints their number, and by 4.5 one without a known cause is a validity failure. A
    plan of this oracle knows every state it can meet, so on these days it is made to say that it does not: SKU 1 on day 3, SKU 0
    on day 6, and on day 9 the plan that SKU 1 got on day 3."""
    choose = refdp.Oracle._choose

    def chosen(self, sku, i):
        plan = choose(self, sku, i)
        days, act = {day for s, day in forgets if s == i and day > sku.t0}, plan.act
        plan.act = lambda t, *state: None if t in days else act(t, *state)  # only now, since choosing plays the candidates too
        return plan

    monkeypatch.setattr(refdp.Oracle, "_choose", chosen)
    report = line(arm)["reference_report"]
    assert report["replans"] == len(forgets) and [(e["sku"], e["day"]) for e in report["replan_events"]] == forgets


def test_hindsights_plan_value_is_what_its_plan_earns():
    """5.1: for each SKU "the best plan found" beside "the proven bound", which is a millionth above it. A plan made with the coming
    demand earns its own value, so the profits by SKU say what the value has to be. Of these three SKUs all are solved exactly."""
    of = line("hindsight")
    for profit, sku in zip(of["profit_by_sku"], of["reference_report"]["skus"], strict=True):
        assert abs(profit - sku["incumbent"]) <= 1e-9 * max(1.0, abs(profit)) and sku["status"] == 0


def test_hindsights_status_is_the_solvers():
    """5.1: "the method and the solver's status". 10.4 and 10.8 read it: 1, scipy's "iteration or time limit reached", excuses a SKU
    from coming back identical. Here every SKU's solver is out of time before it starts."""
    with pytest.MonkeyPatch.context() as m:
        m.setattr(refmip, "bound", functools.partial(refmip.bound, time_limit=0.001, exact_routes=False))
        assert [sku["status"] for sku in line("hindsight")["reference_report"]["skus"]] == [1, 1, 1]


@pytest.fixture(scope="module")
def tree(tmp_path_factory):
    return plant(tmp_path_factory.mktemp("reports"))


@pytest.mark.parametrize("kind", ["smoke", "dev", "tune", "analysis", "official"])
def test_a_reference_arms_run_of_every_kind_writes_its_line_by_sku(tree, kind):
    """5.1: "Every run of … `oracle` … of any kind, also writes this file: one JSON object per episode"."""
    episodes, rd = played(tree, "oracle-list", SHORT, seeds=(0, 1), kind=kind, tag=kind)
    lines = [json.loads(x) for x in (rd / "by_sku.jsonl").read_text().splitlines()]
    assert [(x["world_id"], x["eval_seed"]) for x in lines] == [(e["world_id"], e["eval_seed"]) for e in episodes]
    assert all(len(x["profit_by_sku"]) == 3 and "replans" in x["reference_report"] for x in lines)


@pytest.mark.parametrize("arm", ["ppo", "ppo-ref", "llm-B", "llm-C"])
def test_an_arm_that_5_1_does_not_name_writes_no_line_by_sku(tree, arm):
    """5.1 names five arms for by_sku.jsonl, because it "holds true-parameter quantities"."""
    if arm.startswith("ppo"):
        trained(tree, arm)
        _, rd = played(tree, arm, SHORT, tag=arm, **OF_104)
    else:
        out, _, rd, _ = model_run(tree, SHORT, arm=arm, tag=arm)
        assert out.returncode == 0, out.stderr
    assert (rd / "episodes.jsonl").read_text().count("\n") == 1 and not (rd / "by_sku.jsonl").exists()
