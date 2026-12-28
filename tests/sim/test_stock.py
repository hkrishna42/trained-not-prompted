"""Stock: conservation (item 1), sales and FIFO spoilage (item 2), lead-time arrivals (item 3), bounds
on stock and capacity (item 5), the initial state (section 8). Every check re-derives the quantity from
the observation and the spec, so a simulator that is self-consistent but wrong still fails."""
import numpy as np
import pytest
import simkit as K
from hypothesis import example, given
from hypothesis import strategies as st

SEEDS = st.integers(0, 2**31)
OFFICIAL = K.official_size_world()


def _arrivals(ep, tr, t):
    """Arrivals on day t: the record's for t < T; for day T, which o_T shows (D-0142) and the record
    leaves out, the order of day T - L_true."""
    return ep.record["arrivals"][t] if t < tr.T else K.expected_arrivals(ep, tr, t)


def _play(world, pol, seed):
    return K.rollout(K.env_for(world), K.make_policy(pol), seed, world["T"]), K.full_truth(world)


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_units_are_conserved_every_day_and_over_the_episode(world, pol, seed):
    """Item 1: on-hand(t+1, before arrivals) = on-hand(t, after arrivals) - sales - write-offs, and
    over the episode arrivals = sales + write-offs + I_T - I_0. o_T is day T's morning (D-0142): day
    T's arrivals are on hand, but not in the record's arrivals or in I_T."""
    ep, tr = _play(world, pol, seed)
    r = ep.record
    for t in range(tr.T):
        start = np.asarray(ep.obs[t]["on_hand"], dtype=float).sum(axis=1)
        assert np.array_equal(r["on_hand_end"][t], start - r["sales"][t] - r["spoiled"][t]), t
        nxt = np.asarray(ep.obs[t + 1]["on_hand"], dtype=float).sum(axis=1)
        assert np.array_equal(nxt, r["on_hand_end"][t] + _arrivals(ep, tr, t + 1)), t
    i0, i_T = r["on_hand_initial"], r["on_hand_end"][-1]
    assert np.array_equal(r["arrivals"].sum(0), r["sales"].sum(0) + r["spoiled"].sum(0) + i_T - i0)
    assert np.array_equal(np.asarray(ep.obs[0]["on_hand"]).sum(1), i0 + r["arrivals"][0])


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_sales_are_censored_demand(world, pol, seed):
    """Section 3 step 6 and item 2: s = min(D, sellable on-hand); lost = D - s; the agent's history
    shows sales, never demand."""
    ep, tr = _play(world, pol, seed)
    r = ep.record
    for t in range(tr.T):
        sellable = np.asarray(ep.obs[t]["on_hand"], dtype=float).sum(axis=1)
        assert np.array_equal(r["sales"][t], np.minimum(r["demand"][t], sellable)), t
        assert np.array_equal(r["lost"][t], r["demand"][t] - r["sales"][t]), t
        assert np.array_equal(np.asarray(ep.obs[t + 1]["sales_hist"])[:, -1], r["sales"][t]), t


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_fifo_picking_spoilage_and_ageing(world, pol, seed):
    """Section 3 steps 6, 8, 10 and item 2: floor(phi s + 0.5) units newest-first and the rest
    oldest-first; after sales every unit of age S_true - 1 is written off; nothing is ever on hand at
    age S_true or more; non-perishables never spoil; cohorts age by one day overnight."""
    ep, tr = _play(world, pol, seed)
    r = ep.record
    for t in range(tr.T):
        oh_t = np.asarray(ep.obs[t]["on_hand"], dtype=float)
        for i in range(tr.N):
            if tr.perishable[i]:
                assert not oh_t[i, tr.S[i]:].any(), f"unit at age >= S_true on hand, day {t} sku {i}"
            after, z = K.pick_and_spoil(oh_t[i], int(r["sales"][t, i]), int(tr.S[i]), tr.phi)
            assert r["spoiled"][t, i] == z, (t, i)
            expect = K.age_overnight(after)
            expect[0] += _arrivals(ep, tr, t + 1)[i]
            got = np.asarray(ep.obs[t + 1]["on_hand"], dtype=float)[i]
            assert np.array_equal(got, expect), (t, i, got, expect)
        assert np.array_equal(np.asarray(ep.obs[t + 1]["spoiled_hist"])[:, -1], r["spoiled"][t])
        assert not r["spoiled"][t][~tr.perishable].any()


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_soldout_flag(world, pol, seed):
    """Section 10, item 2, D-0100: 1 exactly when sales equal the sellable on-hand, including a day
    that opens with none."""
    ep, tr = _play(world, pol, seed)
    for t in range(tr.T):
        sellable = np.asarray(ep.obs[t]["on_hand"], dtype=float).sum(axis=1)
        expect = (ep.record["sales"][t] == sellable).astype(int)
        assert np.array_equal(np.asarray(ep.record["soldout"][t]).astype(int), expect), t
        assert np.array_equal(np.asarray(ep.obs[t + 1]["soldout_hist"])[:, -1].astype(int), expect), t


def test_soldout_flag_on_a_day_with_no_stock():
    """D-0100 by example: a SKU with nothing on hand and nothing arriving shows sold-out = 1."""
    w = K.make_world(n=1, t=6, sku={"lead_time": [3], "shelf_life": [1], "case_pack": [1]}, j_init=1)
    ep = K.rollout(K.env_for(w), K.const_policy(K.LIST, 0), 0, 6)
    r = ep.record
    empty = [t for t in range(6) if np.asarray(ep.obs[t]["on_hand"]).sum() == 0]
    assert empty, "the example must reach a day that opens empty"
    for t in empty:
        assert r["sales"][t, 0] == 0 and int(r["soldout"][t, 0]) == 1


def test_non_perishable_lead_times_one_to_seven_load_and_arrive():
    """P38 in env_spec 1.1 (D-0116): book lead times 1 to 7 for non-perishables load, and each
    order arrives after its lead time."""
    w = K.make_world(n=7, t=12, sku={"shelf_life": [0] * 7, "lead_time": list(range(1, 8))})
    ep = K.rollout(K.env_for(w), K.random_policy(3), 0, 12)
    tr = K.full_truth(w)
    for t in range(12):
        assert np.array_equal(ep.record["arrivals"][t], K.expected_arrivals(ep, tr, t)), t
        assert np.array_equal(np.asarray(ep.obs[t]["pipeline"], dtype=float), K.expected_pipeline(ep, tr, t)), t


def test_day0_pipeline_at_one_day_lead_times():
    """Section 8 step 5 at env_spec 1.1's default lead time of 1 day: one prehistory order per SKU,
    placed on day -1, which arrives in step 1 of day 0, so o_0's pipeline is empty."""
    w = K.make_world(n=4, t=3, sku={"lead_time": [1] * 4})
    ep = K.rollout(K.env_for(w), K.const_policy(K.LIST, 0), 0, 3)
    tr = K.full_truth(w)
    assert not np.asarray(ep.obs[0]["pipeline"]).any()
    assert np.array_equal(ep.record["arrivals"][0], [K.initial_order_units(ep.obs[0], tr, i, -1) for i in range(4)])


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_arrivals_follow_the_true_lead_time(world, pol, seed):
    """Item 3: arrivals on day t equal the order placed on day t - L_true, including the initial
    pipeline; the pipeline shows each outstanding order by days since ordered, on o_T too, where day
    T's arrival has left the pipeline (D-0142); the record holds T days of arrivals, not T + 1."""
    ep, tr = _play(world, pol, seed)
    assert np.asarray(ep.record["arrivals"]).shape == (tr.T, tr.N)
    for t in range(tr.T + 1):
        if t < tr.T:
            assert np.array_equal(ep.record["arrivals"][t], K.expected_arrivals(ep, tr, t)), t
        got = np.asarray(ep.obs[t]["pipeline"], dtype=float)
        assert np.array_equal(got, K.expected_pipeline(ep, tr, t)), (t, got)


@pytest.mark.parametrize("q_max", [K.Q_KIT, 8, 2])  # out of every world's reach, and two that cut most of them; 2 is also below some n_min
@given(K.worlds(), SEEDS)
@example(OFFICIAL, 5)
def test_initial_state(q_max, world, seed):
    """Section 8: J days of cohorts and L_true pipeline orders, each pack * ceil(D / pack) of a
    prehistory day's demand, but at most Q_max cases in all, where the last to reach the shelf are cut
    first (D-0361); histories at list price with no sold-out days or write-offs; capacity
    max(n_min pack, ceil(D_cap mean D), IP_0), but at most Q_max pack, and never below IP_0; cash 0."""
    ep, tr = _play({**world, "q_max": q_max}, ("const", K.LIST), seed)
    o0 = ep.obs[0]
    oh, i0 = K.expected_initial_on_hand(o0, tr)
    assert np.array_equal(np.asarray(o0["on_hand"], dtype=float), oh)
    assert np.array_equal(np.asarray(o0["pipeline"], dtype=float), K.expected_pipeline(ep, tr, 0))
    assert np.array_equal(ep.record["arrivals"], [K.expected_arrivals(ep, tr, t) for t in range(tr.T)])
    assert np.array_equal(ep.record["on_hand_initial"], i0)
    assert np.allclose(np.asarray(o0["price_hist"]), 1.0)
    assert not np.asarray(o0["soldout_hist"]).any() and not np.asarray(o0["spoiled_hist"]).any()
    assert K.is_int(o0["sales_hist"]) and np.all(np.asarray(o0["sales_hist"]) >= 0)
    ip0 = i0 + np.array([sum(K.initial_order_units(o0, tr, i, -k) for k in range(1, tr.L[i] + 1))
                         for i in range(tr.N)])
    cap = np.asarray(o0["capacity"])
    for i, allowed in enumerate(K.expected_capacity(o0, tr, ip0)):
        assert int(cap[i]) in allowed, (i, cap[i], allowed)
    assert np.all(ip0 <= cap)
    assert ep.record["cash"][0] == 0


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_nothing_is_negative_and_units_are_whole(world, pol, seed):
    """Item 5: nothing is negative; units are integers."""
    ep, _ = _play(world, pol, seed)
    for t, obs in enumerate(ep.obs):
        for name in K.OBS_FIELDS - {"season"}:
            assert np.all(np.asarray(obs[name], dtype=float) >= 0), (t, name)
        for name in ("on_hand", "pipeline", "sales_hist", "spoiled_hist", "soldout_hist", "capacity",
                     "case_pack", "lead_time", "shelf_life", "price_range"):
            assert K.is_int(obs[name]), (t, name)
    for name in ("demand", "sales", "lost", "spoiled", "arrivals", "order_requested", "order_placed",
                 "on_hand_end", "on_hand_initial"):
        assert np.all(ep.record[name] >= 0) and K.is_int(ep.record[name]), name


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_inventory_position_and_on_hand_never_exceed_capacity(world, pol, seed):
    """Section 6, item 5: IP after ordering, and on-hand, never exceed cap; the order is clipped to
    floor(max(0, cap - IP) / pack) cases with IP measured after this morning's arrivals."""
    ep, tr = _play(world, pol, seed)
    cap = np.asarray(ep.obs[0]["capacity"], dtype=float)
    for t in range(tr.T):
        o = ep.obs[t]
        assert np.array_equal(np.asarray(o["capacity"], dtype=float), cap), "capacity is fixed"
        ip = np.asarray(o["on_hand"], dtype=float).sum(1) + np.asarray(o["pipeline"], dtype=float).sum(1)
        assert np.all(np.asarray(o["on_hand"]).sum(1) <= cap) and np.all(ip <= cap), t
        room = np.floor(np.maximum(0, cap - ip) / tr.pack)
        req = np.asarray(ep.actions[t]["order"], dtype=float)
        placed = ep.record["order_placed"][t]
        assert np.array_equal(ep.record["order_requested"][t], req), t
        assert np.array_equal(placed, np.minimum(req, room)), t
        assert np.all(ip + placed * tr.pack <= cap), t
        flag = np.asarray(ep.infos[t + 1]["order_clipped"])
        assert np.array_equal(flag, placed != req), t
        assert np.array_equal(np.asarray(ep.record["order_clipped"][t]).astype(bool), flag), t


def test_overflow_age_bin_holds_old_non_perishables():
    """Section 4: the last age bin holds 'A-1 or older', which only non-perishables reach."""
    w = K.make_world(n=1, t=8, age_bins=3, sku={"shelf_life": [0], "lead_time": [1], "case_pack": [1],
                                                "log_base": [[-6.0]] * 16})
    w["skus"]["log_base"] = [[0.7]] * 8 + [[-30.0]] * 8  # stock at day 0, then no demand
    ep = K.rollout(K.env_for(w), K.const_policy(K.LIST, 0), 0, 8)
    assert ep.record["sales"].sum() == 0 and ep.record["arrivals"][1:].sum() == 0, "precondition"
    total = ep.record["on_hand_initial"][0] + ep.record["arrivals"][0, 0]
    assert total > 0, "precondition"
    assert np.array_equal(np.asarray(ep.obs[7]["on_hand"], dtype=float)[0], [0, 0, total])
