"""Book and true values (section 12, item 12), shapes (section 4, item 13), variant worlds (12.1,
item 22). Each shift test also checks that the shift acts, so a simulator that ignores it fails."""
import json

import numpy as np
import pytest
import simkit as K
from hypothesis import given
from hypothesis import strategies as st

SEEDS = st.integers(0, 2**31)
DAY0_MAY_DIFFER = {"sales_hist", "on_hand", "pipeline", "capacity"}


def _differing(o1, o2):
    return {k for k in o1 if K.digest(o1[k]) != K.digest(o2[k])}


@pytest.mark.parametrize("factor", sorted(K.SHIFT_LEVELS))
def test_day0_differs_only_in_history_stock_pipeline_and_capacity(factor):
    """Item 12: at day 0 a base world and its shift world differ only in sales_hist, on_hand,
    pipeline and capacity; the book fields never move (D-0032)."""
    base = K.make_world(n=5, t=4, sku={"shelf_life": [4, 0, 6, 2, 8]})
    for value in K.SHIFT_LEVELS[factor]:
        o_base, _ = K.env_for(base).reset(seed=11)
        o_shift, _ = K.env_for(K.with_shift(base, factor, value)).reset(seed=11)
        diff = _differing(o_base, o_shift)
        assert diff <= DAY0_MAY_DIFFER, (factor, value, diff)
        if factor in ("s_b", "s_c"):
            assert diff == set(), (factor, value, diff)


@given(K.worlds(shift=False), st.sampled_from(K.SHIFT_LEVELS["s_c"]), SEEDS, SEEDS)
def test_cost_shift_is_invisible_for_any_actions(world, s_c, seed, pseed):
    """Section 11 table, item 12: cost-family observations equal the base world's for any actions;
    the true cost drives cogs, purchases and holding."""
    a = K.rollout(K.env_for(world), K.random_policy(pseed), seed, world["T"])
    b = K.rollout(K.env_for(K.with_shift(world, "s_c", s_c)), K.random_policy(pseed), seed, world["T"])
    assert K.digest(a.obs) == K.digest(b.obs) and K.digest(a.infos) == K.digest(b.infos)
    for name in ("cogs", "purchase_cost", "holding_cost", "spoilage_cost"):
        assert np.allclose(b.record[name], (1 + s_c) * a.record[name], rtol=1e-9, atol=1e-9), name


@given(K.worlds(shift=False), st.sampled_from(K.SHIFT_LEVELS["s_b"]), SEEDS, st.integers(0, 3))
def test_elasticity_shift_is_invisible_while_prices_stay_at_list(world, s_b, seed, order):
    """Item 12: elasticity-family observations equal the base world's while every price is at list.
    Off list, demand moves with s_b; at list it does not (the same shock, the same lambda)."""
    shifted = K.with_shift(world, "s_b", s_b)
    a = K.rollout(K.env_for(world), K.const_policy(K.LIST, order), seed, world["T"])
    b = K.rollout(K.env_for(shifted), K.const_policy(K.LIST, order), seed, world["T"])
    assert K.digest(a.obs) == K.digest(b.obs)
    assert np.array_equal(a.record["demand"], b.record["demand"])


def test_elasticity_shift_moves_demand_off_list():
    """P50: beta_true = s_b beta. For a fixed shock, a steeper response lowers demand above list and
    raises it below list (up to the cap); at list nothing changes."""
    w = K.make_world(n=5, t=20, sku={"price_range": [[0, 7]] * 5})
    s = K.with_shift(w, "s_b", 3.0)
    for j, sign in ((7, -1), (3, +1), (K.LIST, 0)):
        d0 = K.rollout(K.env_for(w), K.const_policy(j), 6, 20).record["demand"]
        d1 = K.rollout(K.env_for(s), K.const_policy(j), 6, 20).record["demand"]
        assert np.all(sign * (d1 - d0) >= 0), j
        assert np.sign(d1.sum() - d0.sum()) == sign, j


def test_demand_level_shift_scales_demand():
    """P51: lambda_true = lambda (1 + s_D). For a fixed shock the quantile is non-decreasing in the
    mean, so demand at s_D > 0 is never below the base world's, and at s_D < 0 never above."""
    w = K.make_world(n=5, t=20)
    base = K.rollout(K.env_for(w), K.const_policy(K.LIST), 4, 20).record["demand"]
    up = K.rollout(K.env_for(K.with_shift(w, "s_D", 1.0)), K.const_policy(K.LIST), 4, 20).record["demand"]
    down = K.rollout(K.env_for(K.with_shift(w, "s_D", -0.5)), K.const_policy(K.LIST), 4, 20).record["demand"]
    assert np.all(up >= base) and np.all(down <= base)
    assert up.sum() > base.sum() > down.sum()


def test_shift_worlds_share_the_base_worlds_shocks():
    """13: shifted worlds use their base world's key, so their shocks equal the base world's."""
    w = K.make_world(n=3, t=6)
    us = []
    for world in [w] + [K.with_shift(w, f, v[0]) for f, v in K.SHIFT_LEVELS.items()]:
        env = K.env_for(world)
        env.reset(seed=8)
        us.append(np.asarray(env.privileged("hindsight")["shocks"]))
    assert all(np.array_equal(us[0], u) for u in us[1:])


def test_record_carries_the_shift():
    w = K.with_shift(K.make_world(), "d_L", 2)
    rec = K.rollout(K.env_for(w), K.naive_policy(), 0, w["T"]).record
    assert rec["shift"] == {"factor": "d_L", "value": 2}


def test_book_fields_show_book_values_under_shift():
    """Section 12: observations carry book values, which the shifts never move."""
    w = K.make_world(n=4)
    o_base, _ = K.env_for(w).reset(seed=0)
    for f, levels in K.SHIFT_LEVELS.items():
        o, _ = K.env_for(K.with_shift(w, f, levels[-1])).reset(seed=0)
        for name in ("unit_cost", "lead_time", "shelf_life", "list_price", "case_pack", "price_range"):
            assert np.array_equal(o[name], o_base[name]), (f, name)


# ------------------------------------------------------------------------------------- shapes
def test_loader_refuses_a_world_that_exceeds_the_age_shape():
    """Section 4, item 13: a perishable unit can reach age S_true - 1, and the last bin is the
    non-perishables' overflow, so S_true must be at most A - 1."""
    ok = K.make_world(n=1, age_bins=9, sku={"shelf_life": [4]})
    K.env_for(K.with_shift(ok, "f_S", 0.5))  # S_true = 8 = A - 1 fits
    too_long = K.make_world(n=1, age_bins=8, sku={"shelf_life": [4]})
    with pytest.raises(ValueError):
        K.env_for(K.with_shift(too_long, "f_S", 0.5))  # S_true = 8 > A - 1
    with pytest.raises(ValueError):
        K.sg().load_world(K.make_world(n=1, age_bins=4, sku={"shelf_life": [6]}))


def test_loader_refuses_a_world_that_exceeds_the_pipeline_shape():
    """Section 4, item 13: the loader refuses a world whose true lead time does not fit the pipeline
    shape (P = 12 is a design bound in env_spec 1.3, not derived from the grid; D-0110 (6))."""
    K.env_for(K.with_shift(K.make_world(n=1, pipeline_bins=6, sku={"lead_time": [1]}), "d_L", 4))
    with pytest.raises(ValueError):
        K.env_for(K.with_shift(K.make_world(n=1, pipeline_bins=5, sku={"lead_time": [3]}), "d_L", 4))


def test_official_shapes_are_61_and_12():
    """Section 4: A = 61 and P = 12 for official worlds, the default here."""
    o, _ = K.env_for(K.make_world()).reset(seed=0)
    assert np.asarray(o["on_hand"]).shape[1] == 61 and np.asarray(o["pipeline"]).shape[1] == 12


# ----------------------------------------------------------------------------------- variants
VARIANTS = {"P31": ("holding_rate", 0.40), "P32": ("order_fee", 1.00), "P45": ("disposal_rate", 0.10)}


@pytest.mark.parametrize("param", sorted(VARIANTS))
def test_variant_moves_book_and_true_together(param):
    """12.1, item 22: book and true both take the value; the observation shows it; outside the
    variant parameter, day 0 equals the base world's."""
    field, value = VARIANTS[param]
    base = K.make_world(n=4, t=8)
    var = dict(base, variants=[{"param": param, "value": value}])
    a = K.rollout(K.env_for(base), K.random_policy(2), 3, 8)
    b = K.rollout(K.env_for(var), K.random_policy(2), 3, 8)
    assert np.allclose(b.obs[0][field], [value])
    assert _differing(a.obs[0], b.obs[0]) == {field}
    tr = K.full_truth(var)
    cost = {"holding_rate": ("holding_cost", tr.h * b.record["on_hand_end"]),
            "order_fee": ("order_cost", value * (b.record["order_placed"] > 0)),
            "disposal_rate": ("disposal_cost", value * tr.c * b.record["spoiled"])}[field]
    assert np.allclose(b.record[cost[0]], cost[1], rtol=1e-9, atol=1e-12)
    assert list(b.record["variants"]) == [{"param": param, "value": value}]


@pytest.mark.parametrize("variants", [
    [{"param": "P31", "value": 0.50}],
    [{"param": "P31", "value": 0.05}],
    [{"param": "P32", "value": 1.50}],
    [{"param": "P45", "value": 0.20}],
    [{"param": "P42", "value": 13}],
    [{"param": "P42", "value": 0}],
    [{"param": "P31", "value": 0.40}, {"param": "P32", "value": 1.00}],
])
def test_loader_refuses_bad_variants(variants):
    """12.1: a value outside the parameter's range (P31 0.10-0.40, P32 0-1.00, P45 0-0.10; P42's
    variant sets the perishable value, range 1-12 in env_spec 1.1) or more than one variant."""
    with pytest.raises(ValueError):
        K.sg().load_world(dict(K.make_world(), variants=variants))


def test_loader_refuses_a_variant_combined_with_a_shift():
    w = K.with_shift(K.make_world(), "s_c", 3 / 7)
    w["variants"] = [{"param": "P31", "value": 0.40}]
    with pytest.raises(ValueError):
        K.sg().load_world(json.loads(json.dumps(w)))
