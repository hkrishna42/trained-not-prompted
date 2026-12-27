"""T3.3d (prof-or T3.3 r2): bounds_check counts each row under its own kind of plan, and its section
restricted_5x values the restricted DP at five times the budget beside the one the oracle plays."""
import numpy as np
import pytest
from test_bounds_levels import small_world

from experiments import bounds_check as B
from experiments import refdp, refmodel
from experiments.bruteforce import K

SMALL = 10_000   # a budget at which the small world has a SKU on the restricted DP at d_L +2 (SKU 0)


def row(method, jo, jn, seed=0, sku=0):
    return {"seed": seed, "sku": sku, "method": method, "J_oracle": jo, "J_naive": jn}


def test_oracle_vs_naive_counts_age_aware_apart_from_age_blind():
    """The cited full_size run filed 16 age-aware rows under "age-blind" (36 = 20 + 16)."""
    per = [row("age-aware-z+1-g2", 10.0, 4.0), row("age-aware-z+3-g1", 8.0, 9.0, sku=1),
           row("age-blind-5", 3.0, 5.0, sku=2), row("exact", 7.0, 6.0, sku=3), row("restricted", 2.0, 1.0, sku=4),
           row("base-stock-3", 1.0, 1.0, sku=5)]
    by = B.oracle_vs_naive(per)
    assert set(by) == {"age-aware", "age-blind", "exact", "restricted", "base-stock"}
    assert by["age-aware"] == {"sku_seeds": 2, "naive_above_oracle": 1, "J_oracle": 18.0 / 4, "J_naive": 13.0 / 4}
    assert by["age-blind"] == {"sku_seeds": 1, "naive_above_oracle": 1, "J_oracle": 3.0 / 4, "J_naive": 5.0 / 4}


def test_quality_counts_age_aware_rows_apart_from_age_blind():
    rows = [{"method_free": "age-aware-z+0-g1", "method_list": "restricted"},
            {"method_free": "exact", "method_list": "age-blind-6"},
            {"method_free": "age-blind-2", "method_list": "age-aware-z+1-g0"},
            {"method_free": "restricted", "method_list": "restricted"}]
    assert B.quality_kind_rows(rows) == {"quality_age_blind_rows": 2, "quality_age_aware_rows": 2}


def skus_at(d_l):
    world = small_world("free", ("d_L", d_l))
    env = K.env_for(world)
    obs, _ = env.reset(seed=0)
    return refmodel.skus(obs, env.privileged("model"), q_max=world["q_max"])


def test_the_valuation_paths_are_chooses_own():
    """For a winner that is not a DP, choose's stated value is its mean on these paths, to the bit."""
    hits = 0
    for d_l in (0, 2):
        for i, sku in enumerate(skus_at(d_l)):
            c = refdp.choose(sku, (i, 0), budget=SMALL)
            if c.method not in ("exact", "restricted"):
                v, _ = refdp.simulate(sku, refdp._actor(c), B.valuation_paths(sku, (i, 0)))
                assert float(v.mean()) == c.value
                hits += 1
    assert hits


@pytest.mark.parametrize("d_l", [2])
def test_restricted_5x_values_every_sku_on_the_restricted_dp_at_both_budgets(d_l, monkeypatch):
    monkeypatch.setattr(B, "WORKERS", 1)
    monkeypatch.setattr(B, "BASE_BUDGET", SMALL)
    monkeypatch.delenv("HARNESS_RUN_DIR", raising=False)
    out = []
    m = B.sec_restricted_5x(out, levels=(d_l,), world_fn=small_world)["restricted_5x"][f"d_L_plus_{d_l}"]
    rows = [r for r in out if r["section"] == "restricted_5x"]
    skus = skus_at(d_l)
    played = {i: refdp.choose(s, (i, 0), budget=SMALL) for i, s in enumerate(skus)}
    assert {r["sku"] for r in rows} == {i for i, c in played.items() if c.method == "restricted"} != set()
    for r in rows:
        sku, c = skus[r["sku"]], played[r["sku"]]
        p5 = refdp.plan(sku, budget=5 * SMALL)
        assert (r["value"], r["se"], r["cap_plan"]) == (c.value, c.se, c.plan.cap_plan)
        assert (r["value_5x"], r["cap_plan_5x"]) == (p5.value0, p5.cap_plan)
        assert r["method_5x"] == ("exact" if p5.cap_plan >= sku.cap else "restricted")
        assert r["cap_plan_5x"] >= r["cap_plan"] and r["value_5x"] >= r["value"] - 1e-9 * abs(r["value"])
        u = B.valuation_paths(sku, (r["sku"], 0))
        v1, _ = refdp.simulate(sku, refdp._actor(c), u)
        assert r["paths_mean"] == float(v1.mean()) and r["paths_se"] == float(v1.std(ddof=1) / np.sqrt(len(v1)))
        assert abs(r["paths_mean"] - r["value"]) <= 4 * r["paths_se"] + 1e-6   # the DP's value is its play's mean
        assert abs(r["paths_diff"] - (r["paths_mean_5x"] - r["paths_mean"])) <= 1e-9 * max(1.0, abs(r["paths_mean"]))
    assert m["skus"] == len(rows)
    assert m["gain_stated"] == pytest.approx(sum(r["value_5x"] - r["value"] for r in rows))
    assert m["gain_paths"] == pytest.approx(sum(r["paths_diff"] for r in rows))
