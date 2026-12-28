"""T2.6b: the count of P07's bound, scripts/p07_count.py. Written from docs/review_responses/T2.6b-expected.md, D-0532,
D-0533 and env_spec 8, steps 4 to 6, before the program was read. Every world here is simulated, by hand.

The hand case, worked from env_spec 8 (q_max 4, pack 6: at most 24 units; n_min 2: at least 12; d_cap 21; j_init 2).
Prehistory of days -4..-1: A 2, 0, 5, 3 (mean 2.5), B 1, 1, 1, 1. Cohorts of days -2, -1 in whole packs: 6, 6 each.
L = 1: one order of 6 each, IP 18, nothing cut. ceil(21 x mean) = 53 and 21, so capacity without the bound is 53 and 21,
with it 24 and 21. L = 4: the orders are A 6, 0, 6, 6 and B 6, 6, 6, 6, IP 30 and 36 before the cut and 24 after it;
capacity without the bound 53 and 36, with it 24 and 24."""
import json

import numpy as np
import pytest
import worldkit as K
from simkit import FITTED, make_world

A_B = ([2, 0, 5, 3], [1, 1, 1, 1])
ONES = ([1, 1, 1, 1], [1, 1, 1, 1])
SHARES = ("share_bound", "value_share_bound")


def P():
    import scripts.p07_count as p
    return p


@pytest.fixture
def prehistory(monkeypatch):
    """Sets the demand of days -4..-1 in place of the draw, one list per SKU."""
    def put(skus):
        import storegym.env
        demand = np.array(skus, dtype=float).T
        monkeypatch.setattr(storegym.env, "quantile", lambda u, lam, k, pi: demand.copy())
    return put


def world(lam=(2, 1), *, price=(1.5, 2.0), pi=0.0, name="w", q_max=4, family="train", origin="simulated", n=2):
    """`lam`: the mean demand of days 0..2 before zero_share, one number or three per SKU. The prehistory's mean is 7."""
    days = np.array([np.broadcast_to(x, 3) for x in lam], dtype=float).T
    log_base = np.log(np.vstack([np.full((4, n), 7.0), days])).tolist()
    sku = {"list_price": list(price), "unit_cost": [p / 2 for p in price], "case_pack": [6] * n, "lead_time": [1] * n,
           "shelf_life": [0] * n, "zero_share": [pi] * n, "log_base": log_base}
    w = make_world(n, 3, 4, 4, 2, sku=sku, q_max=q_max, j_init=2, family=family, data_origin=origin)
    return {**w, "world_id": name}


def one(*worlds, seeds=(0,)):
    return P().count(list(worlds), list(seeds))


def at_L4(w):
    from storegym.world import moved
    return moved(w, "d_L.up3", shift={"factor": "d_L", "value": 3})


def test_hand_case_at_lead_time_1_and_4(prehistory):
    prehistory(A_B)
    for w, cap, ip, cap0, ip0 in [(world(), [24, 21], [18, 18], [53, 21], [18, 18]),
                                  (at_L4(world()), [24, 24], [24, 24], [53, 36], [30, 36])]:
        assert [x.tolist() for x in P().opening(w, 0)] == [cap, ip]
        assert [x.tolist() for x in P().opening({**w, "q_max": 10**9}, 0)] == [cap0, ip0]
    got = one(world())
    assert (got["worlds"], got["seeds"], got["skus"], got["bound_skus"], got["cut_skus"]) == (1, 1, 2, 1, 0)
    assert got["share_bound"] == 0.5 and got["value_share_bound"] == pytest.approx(9 / 15)  # v = 1.5*2*3 and 2*1*3
    assert got["share_above_5pct"] is True and got["value_share_above_5pct"] is True
    assert got["cover_min_days"] == pytest.approx(12) and got["cover_below_10_days"] is False
    assert got["cover_below_10_days_where_bound"] is False
    r = [24 / 42, 1.0]
    assert [got["ratio"][k] for k in ("min", "p05", "p50", "p95", "max")] == pytest.approx(list(np.quantile(r, [0, .05, .5, .95, 1])))
    assert got["ratio"]["seed_sd_median"] == 0
    got = one(at_L4(world()))
    assert (got["bound_skus"], got["cut_skus"], got["share_bound"], got["value_share_bound"]) == (2, 2, 1, 1)
    assert got["cover_min_days"] == pytest.approx(12) and got["cover_below_10_days_where_bound"] is False
    assert [got["ratio"]["min"], got["ratio"]["max"]] == pytest.approx([24 / 42, 24 / 21])


def test_mean_demand_is_that_of_the_played_days_without_the_zero_share(prehistory):
    prehistory(A_B)
    got = one(world(([2, 4, 6], 2), pi=0.5))  # m = 0.5 x 4 and 0.5 x 2
    assert got["cover_min_days"] == pytest.approx(12)
    assert got["value_share_bound"] == pytest.approx(1.5 * 2 / (1.5 * 2 + 2.0 * 1))


@pytest.mark.parametrize("lam, old, new", [((3, 1), True, True), ((2, 3), True, False), ((2, 1), False, False)])
def test_the_two_cover_flags(prehistory, lam, old, new):
    prehistory(A_B)  # only A is bound: covers 24 / lam_A and 21 / lam_B
    got = one(world(lam))
    assert (got["cover_below_10_days"], got["cover_below_10_days_where_bound"]) == (old, new)


def test_with_nothing_bound(prehistory):
    prehistory(A_B)
    got = one(world((6, 1), q_max=64))  # A: 53 / 6 days
    assert (got["bound_skus"], got["share_bound"], got["value_share_bound"]) == (0, 0, 0)
    assert got["cover_below_10_days"] is True and got["cover_below_10_days_where_bound"] is False


def test_the_5_percent_limit_is_above_and_sku_positions_are_pooled(prehistory):
    prehistory(A_B)
    ten = lambda bound: [world(name=f"w{i}", q_max=4 if i < bound else 64) for i in range(10)]
    got = one(*ten(1))
    assert (got["worlds"], got["skus"], got["bound_skus"], got["share_bound"]) == (10, 2, 1, 0.05)
    assert got["value_share_bound"] == pytest.approx(9 / 150)
    assert got["share_above_5pct"] is False and got["value_share_above_5pct"] is True
    assert one(*ten(2))["share_above_5pct"] is True


def test_the_ratio_spreads_over_the_seeds():
    from storegym import StoreEnv
    w, seeds = world((3, 3), q_max=64), range(5)
    r = np.array([StoreEnv(w).reset(seed=s)[0]["capacity"] for s in seeds]) / (21 * 3)
    assert r.std(axis=0).max() > 0, "the case does not vary with the seed"
    got = one(w, seeds=seeds)["ratio"]
    assert got["seed_sd_median"] == pytest.approx(np.median(r.std(axis=0)))
    assert got["p50"] == pytest.approx(np.median(r))


@pytest.mark.parametrize("skus, bound, shown", [(11, 0, True), (11, 1, False), (11, 4, False), (11, 5, True), (11, 6, True),
                                                (11, 7, False), (11, 10, False), (11, 11, True)])
def test_a_share_of_one_to_four_skus_is_held_back(prehistory, skus, bound, shown):
    prehistory(A_B)
    found = {**one(world()), "skus": skus, "bound_skus": bound}
    kept = dict(found)
    got = P().held_back(found)
    assert [got[k] for k in SHARES] == ([kept[k] for k in SHARES] if shown else [None, None])
    assert got["share_above_5pct"] is True and got["value_share_above_5pct"] is True
    assert (got["bound_skus"], got["cut_skus"], got["skus"]) == (bound, 0, skus)


def test_flags_are_taken_before_the_rounding(prehistory):
    prehistory(A_B)
    got = P().held_back(one(world((24 / 9.96, 1))))
    assert got["cover_min_days"] == 10.0
    assert got["cover_below_10_days"] is True and got["cover_below_10_days_where_bound"] is True
    assert got["ratio"] == {"min": 0.47, "p05": 0.5, "p50": 0.74, "p95": 0.97, "max": 1.0, "seed_sd_median": 0.0}
    # min 24 / (21 x 24 / 9.96) = 9.96 / 21 = 0.474; max 21 / 21 = 1


# ---------------------------------------------------------------- the command
def study(folder, train, dev):
    """The command's folder. arms.json's largest d_L level is 3, so L = 4; the levels' order and s_D's 9 are there to mislead."""
    for family, worlds in (("train", train), ("dev", dev)):
        (folder / "open" / family).mkdir(parents=True)
        for i, w in enumerate(worlds):
            (folder / "open" / family / f"{i}.json").write_text(json.dumps({**w, "world_id": f"{family}-{i}", "family": w["family"]}))
    levels = [("d_L.up3", "d_L", 3), ("d_L.up1", "d_L", 1), ("s_D.up9", "s_D", 9)]
    (folder / "open" / "arms.json").write_text(json.dumps({"levels": [dict(zip(("name", "factor", "value"), x, strict=True)) for x in levels]}))
    return folder


def run(folder):
    try:
        return K.command("--worlds", folder, main=P().main)
    except Exception as refused:  # noqa: BLE001  a refusal may be an exception
        from types import SimpleNamespace
        return SimpleNamespace(status=repr(refused), text="")


def metrics(tmp_path, train, dev):
    study(tmp_path / "worlds", train, dev)
    with K.registered("smoke", tmp_path / "R-simulated"):
        done = run(tmp_path / "worlds")
    assert done.status in (0, None), (done.status, done.text)
    return json.loads((tmp_path / "R-simulated" / "result.json").read_text()), done.text


def pair(**kw):
    return world(family="train", **kw), world(family="dev", **kw)


QUIET = {"q_max": 64}  # nothing bound, covers 26.5 and 21: fires nothing
CAUSES = {
    "cover": (A_B, [world((6, 1), q_max=64)]),
    "share": (A_B, [world(price=(0.02, 500.0))]),  # A is bound: share 0.5, value share under 0.001, cover 12
    "value": (A_B, [world(q_max=4 if i == 0 else 64) for i in range(10)]),  # share 0.05, value share 0.06
}


@pytest.mark.parametrize("cause", CAUSES)
@pytest.mark.parametrize("where", ["train", "dev"])
def test_p07_fires_by_each_cause_in_either_family(tmp_path, prehistory, cause, where):
    demand, worlds = CAUSES[cause]
    prehistory(demand)
    sets = {"train": [world(**QUIET)], "dev": [world(**QUIET)]}
    sets[where] = worlds
    sets = {family: [{**w, "family": family} for w in ws] for family, ws in sets.items()}
    result, _ = metrics(tmp_path, sets["train"], sets["dev"])
    m = result["metrics"]
    flags = [m[where]["base"][k] for k in ("cover_below_10_days", "share_above_5pct", "value_share_above_5pct")]
    assert flags == [cause == "cover", cause == "share", cause == "value"]
    assert m["p07_fires"] is True


def test_the_result_of_a_run(tmp_path, prehistory, monkeypatch):
    """At L = 1 nothing is bound and the covers are 14; only the moved conditions cross a limit, which fires nothing."""
    from storegym import StoreEnv
    seeds, reset = set(), StoreEnv.reset
    monkeypatch.setattr(StoreEnv, "reset", lambda self, *, seed=None, options=None: (seeds.add(seed), reset(self, seed=seed, options=options))[1])
    prehistory(ONES)
    result, _ = metrics(tmp_path, *([w] for w in pair(lam=(1.5, 1.5), q_max=5)))
    assert seeds == set(range(1000, 1100))
    m = result["metrics"]
    assert set(m) == {"data_origin", "seeds", "p07_fires", "train", "dev"}
    assert m["seeds"] == [1000, 1099] and m["data_origin"] == "simulated" and m["p07_fires"] is False
    for family in ("train", "dev"):
        base, up, late = (m[family][k] for k in ("base", "s_D.up3", "d_L.up3"))
        assert len(m[family]) == 3 and (base["seeds"], base["worlds"], base["skus"]) == (100, 1, 2)
        assert (base["bound_skus"], base["cut_skus"], base["cover_min_days"], base["cover_below_10_days"]) == (0, 0, 14.0, False)
        assert (up["cover_min_days"], up["cover_below_10_days"]) == (7.0, True)  # capacity 21, demand 3
        assert (late["bound_skus"], late["cut_skus"], late["share_bound"]) == (2, 2, None)  # two of two SKUs: held back
    assert set(result["moves"]) == {"base", "s_D.up3", "d_L.up3"} and result["moves"]["base"] is None
    assert result["moves"]["s_D.up3"] == {"factor": "s_D", "value": 1.0} and result["moves"]["d_L.up3"] == {"factor": "d_L", "value": 3}
    import hashlib
    assert result["base_worlds"] == {f"{f}-0": hashlib.sha256((tmp_path / "worlds" / "open" / f / "0.json").read_bytes()).hexdigest() for f in ("train", "dev")}


def test_no_figure_of_a_sku_a_position_or_a_world_comes_out(tmp_path, prehistory):
    prehistory(A_B)
    result, text = metrics(tmp_path, *([w] for w in pair()))
    keys = {"worlds", "seeds", "skus", "bound_skus", *SHARES, "share_above_5pct", "value_share_above_5pct", "cover_min_days",
            "cover_below_10_days", "cover_below_10_days_where_bound", "cut_skus", "ratio"}
    assert set(result) == {"metrics", "base_worlds", "moves"}
    for family in ("train", "dev"):
        for found in result["metrics"][family].values():
            assert set(found) == keys and set(found["ratio"]) == {"min", "p05", "p50", "p95", "max", "seed_sd_median"}
            assert [type(v) for k, v in found.items() if k != "ratio" and isinstance(v, (list, dict))] == []
        assert result["metrics"][family]["base"]["share_bound"] is None  # one SKU of two bound
    assert not [x for x in ('"by_sku"', '"per_world"', '"rows"', "0.5714", "log_base") if x in text]


@pytest.mark.parametrize("family", ["train", "dev"])
def test_a_file_in_the_other_familys_folder_is_refused(tmp_path, prehistory, family):
    prehistory(A_B)
    sets = dict(zip(("train", "dev"), ([w] for w in pair()), strict=True))
    other = "dev" if family == "train" else "train"
    sets[family] = [{**sets[family][0], "family": other}]
    study(tmp_path / "worlds", sets["train"], sets["dev"])
    with K.registered("smoke", tmp_path / "R-simulated"):
        done = run(tmp_path / "worlds")
    assert done.status not in (0, None) and not (tmp_path / "R-simulated" / "result.json").exists()


def test_fitted_worlds_are_counted_only_inside_a_registered_run(tmp_path, prehistory):
    prehistory(A_B)
    folder = study(tmp_path / "worlds", *([w] for w in pair(origin=FITTED)))
    done = run(folder)
    assert done.status not in (0, None) and "share_above_5pct" not in done.text
    with K.registered("analysis", tmp_path / "R-simulated"):
        done = run(folder)
    assert done.status in (0, None), (done.status, done.text)
    assert (tmp_path / "R-simulated" / "result.json").is_file()


def test_outside_a_run_the_result_is_printed_and_nothing_is_written(tmp_path, prehistory, monkeypatch):
    prehistory(A_B)
    folder = study(tmp_path / "worlds", *([w] for w in pair()))
    monkeypatch.chdir(tmp_path)
    before = sorted(tmp_path.rglob("*"))
    done = run(folder)
    assert done.status in (0, None) and "p07_fires" in done.text
    assert sorted(tmp_path.rglob("*")) == before
