"""experiments/cover_split.py (D-0561) on constructed stores and constructed cases. The expected values are those of
docs/review_responses/T2.8-expected.md, section 7, worked out by hand before the program."""
import json
import math

import numpy as np
import pytest
import simkit as K

from experiments.cover_split import cases, classify, main, report

G, H = math.log(5), math.log(2)


def one(m=20.0, pre=4.0, drawn=2.0, cap=42, floor=2, need=42, ip=8, most=64):
    got = classify(*(np.array([x]) for x in (cap, m, pre, drawn, floor, need, ip, most)))
    return got[0]


def test_the_split_by_hand():
    growth, chance = one(), one(pre=10.0)
    assert (growth["why"], growth["log_g"], growth["log_h"]) == (None, math.log(5), math.log(2))
    assert (chance["log_g"], chance["log_h"]) == (math.log(2), math.log(5))


def test_a_cover_of_exactly_ten_days_is_not_short():
    assert one(m=10.0, cap=100, need=100, most=200) is None
    assert one(m=10.0, cap=99, need=99, most=200)["why"] is None


@pytest.mark.parametrize(("kw", "why"), [
    ({"cap": 42, "need": 84, "most": 42}, "bound"),
    ({"cap": 50, "ip": 50}, "opening"),
    ({"cap": 42, "ip": 42}, "opening"),  # a tie with the 21-day term counts apart
    ({"cap": 60, "floor": 60}, "floor"),
    ({"cap": 42, "floor": 42}, "floor"),
])
def test_what_set_the_capacity(kw, why):
    assert one(**kw)["why"] == why


def test_a_capacity_that_is_not_the_simulators_is_refused():
    with pytest.raises(AssertionError):
        one(cap=43)


def rows(n, log_g=G, log_h=H, cls="short", why=None, world="w1", seed=0):
    return [{"world": world, "seed": seed, "sku": i, "class": cls, "why": why, "log_g": log_g, "log_h": log_h} for i in range(n)]


@pytest.mark.parametrize(("got", "says"), [
    (rows(5), "mostly growth or season"),
    (rows(5, math.log(2), math.log(5)), "mostly the chance of 28 days"),
    (rows(8) + rows(2, 0.0, -0.1, world="w2"), "the split does not explain them"),
    (rows(9) + rows(1, 0.0, 0.0, world="w2"), "mostly growth or season"),  # a tenth is not more than a tenth
    (rows(5, 1.0, 1.0), None),
])
def test_the_three_wordings(got, says):
    assert report(got)["total"]["says"] == says


def test_medians_and_items():
    got = report(rows(5) + rows(5, world="w2", seed=1))["by_class"]["short"]
    assert got == {"items_at_least": 5, "cases": 10, "median_log_g": math.log(5), "median_log_h": math.log(2),
                   "median_log_sum": pytest.approx(math.log(10)), "median_share_g": pytest.approx(math.log(5) / math.log(10)),
                   "says": "mostly growth or season"}


def test_a_group_of_four_closes_itself_and_the_total():
    four = [r for w in ("w1", "w2") for r in rows(4, cls="medium", world=w)]
    got = report(four + rows(5) + rows(4, why="floor", cls="medium") + rows(5, why="opening"))
    assert got["by_class"]["medium"] == {"items_at_least": 4} and got["total"] == {"items_at_least": 5}
    assert got["by_class"]["short"]["cases"] == 5
    assert got["apart"] == {"floor": {"items_at_least": 4}, "opening": {"items_at_least": 5, "cases": 5}}


def store(log_base, k=1e6, sku=None, **kw):
    n = len(log_base[0])
    sku = {"log_base": log_base, "dispersion": [k] * n, "shelf_life": [0] * n, "case_pack": [1] * n, "lead_time": [1] * n,
           **{name: [value] * n for name, value in (sku or {}).items()}}
    return K.make_world(n=n, t=40, w=28, sku=sku, family="train", q_max=100_000, **kw)


def test_demand_that_only_grows_gives_h_near_1():
    flat = [[math.log(20.0)] * 6] * 28 + [[math.log(100.0)] * 6] * 40
    got = cases(store(flat), range(2))
    assert len(got) == 12 and {r["why"] for r in got} == {None}
    assert all(r["log_g"] == pytest.approx(math.log(5)) and abs(r["log_h"]) < 0.15 for r in got)
    assert report(got)["total"]["says"] == "mostly growth or season"


def test_flat_demand_with_a_quiet_month_gives_g_of_1():
    """Very skewed demand: some SKUs draw far less than their mean in the 28 days."""
    got = cases(store([[math.log(50.0)] * 60] * 68, k=0.1), range(3))
    counted = [r for r in got if r["why"] is None]
    assert counted and all(r["log_g"] == pytest.approx(0, abs=1e-12) and r["log_h"] > math.log(2.1) for r in counted)
    assert report(got)["total"]["says"] == "mostly the chance of 28 days"


def test_the_program_writes_no_item_world_or_seed(tmp_path, monkeypatch):
    flat = [[math.log(20.0)] * 6] * 28 + [[math.log(100.0)] * 6] * 40
    (tmp_path / "w.json").write_text(json.dumps(store(flat)))
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    main(["--worlds", str(tmp_path)])
    res = json.loads((tmp_path / "result.json").read_text())["metrics"]
    assert set(res) == {"worlds", "seeds", "worlds_sha256", "by_class", "total", "apart"}
    assert res["worlds"] == 1 and res["seeds"] == [0, 4] and res["total"]["cases"] == 30


def test_a_fitted_world_is_read_in_a_registered_run_only(tmp_path, monkeypatch):
    (tmp_path / "w.json").write_text(json.dumps(store([[1.0]] * 68)))  # family train, so data_origin says fitted
    monkeypatch.delenv("HARNESS_RUN_DIR", raising=False)
    with pytest.raises(SystemExit, match="registered run"):
        main(["--worlds", str(tmp_path)])


@pytest.mark.parametrize(("positions", "want"), [
    (((0, 1), (0, 1), (0, 1)), {"items_at_least": 2}),
    (((0, 1), (2, 3), (4, 5)), {"items_at_least": 6, "cases": 6}),
])
def test_items_are_counted_over_all_worlds(positions, want):
    """Position i is the same item in every world (protocol 3.4), so two in each of three worlds are two or six items."""
    got = report([r | {"sku": i} for w, pair in zip(("w1", "w2", "w3"), positions, strict=True)
                  for r, i in zip(rows(2, world=w), pair, strict=True)])["total"]
    assert {k: got[k] for k in want} == want and ("cases" in got) == ("cases" in want)


def steps(pre, window, n=5):
    return [[math.log(pre)] * n] * 28 + [[math.log(window)] * n] * 40


def test_the_split_with_zero_inflation_and_packs_of_six():
    """By hand: 27 days of 20 and a last day of 48 have mean 21, so the true means are 0.7 x 21 = 14.7 before and
    0.7 x 105 = 73.5 in the window: g = 5 and h = 14.7 over the drawn mean, which the first morning's history shows
    (H = W = 28)."""
    log_base = steps(20.0, 105.0)
    log_base[27] = [math.log(48.0)] * 5
    world = store(log_base, sku={"zero_share": 0.3, "case_pack": 6}, h=28)
    drawn = K.env_for(world).reset(seed=0)[0]["sales_hist"].mean(axis=1)
    got = cases(world, [0])
    assert [r["why"] for r in got] == [None] * 5
    assert [r["log_g"] for r in got] == pytest.approx([math.log(5)] * 5)
    assert [r["log_h"] for r in got] == pytest.approx([math.log(14.7 / d) for d in drawn])


def test_the_floor_is_n_min_whole_cases():
    """By hand: n_min 4 cases of 12 is 48 units, above 21 days of about 0.25 and an opening position of at most two
    cases; the window's true mean is 0.5 x 10 = 5, so the cover is 9.6 days."""
    world = store(steps(0.5, 10.0), sku={"zero_share": 0.5, "case_pack": 12}, n_min=4, j_init=1)
    assert [r["why"] for r in cases(world, range(3))] == ["floor"] * 15


def test_the_share_is_the_median_of_the_cases_shares():
    """By hand: shares .25, .40, .50, .09 and .91, median .40. The medians of log g and of the sum, 3 and 6, give .50."""
    got = [r | {"log_g": g, "log_h": h} for r, (g, h) in zip(rows(5), [(1, 3), (2, 3), (3, 3), (4, 40), (50, 5)], strict=True)]
    assert report(got)["total"]["median_share_g"] == 0.4


def test_a_world_of_another_family_is_refused(tmp_path, monkeypatch):
    (tmp_path / "w.json").write_text(json.dumps(store(steps(20.0, 100.0)) | {"family": "dev"}))
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    with pytest.raises(SystemExit, match="not of family train"):
        main(["--worlds", str(tmp_path)])
