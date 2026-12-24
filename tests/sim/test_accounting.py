"""Costs, reward and cash (section 7, 14.3; item 4). The cost terms are recomputed from the record's
physical quantities and the world's true values; the identities are checked on the rewards `step`
returned, so a record that agrees with itself but not with the reward still fails."""
import numpy as np
import pytest
import simkit as K
from hypothesis import example, given
from hypothesis import strategies as st

SEEDS = st.integers(0, 2**31)
OFFICIAL = K.official_size_world()
TOL = {"rtol": 1e-9, "atol": 1e-7}


def _terms(ep, tr):
    r = ep.record
    T = tr.T
    last = np.zeros((T, 1))
    last[-1] = 1.0
    return {
        "revenue": r["price"] * r["sales"],
        "cogs": tr.c * r["sales"],
        "spoilage_cost": tr.c * r["spoiled"],
        "disposal_cost": tr.d * tr.c * r["spoiled"],
        "holding_cost": tr.h * r["on_hand_end"],
        "order_cost": tr.K * (r["order_placed"] > 0),
        "lost_sales_penalty": tr.pi_L * tr.p_ref * r["lost"],
        "purchase_cost": tr.c * r["arrivals"],
        "terminal_adjustment": last * (1 - tr.v_T) * tr.c * r["on_hand_end"][-1],
    }


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_every_cost_term_follows_section_7_at_true_values(world, pol, seed):
    ep = K.rollout(K.env_for(world), K.make_policy(pol), seed, world["T"])
    tr = K.full_truth(world)
    for name, expect in _terms(ep, tr).items():
        assert np.allclose(ep.record[name], expect, **TOL), name


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_reward_cash_identity_and_profit_link_hold_every_day(world, pol, seed):
    """Item 4. r_t = sum_i[(p - c)s - (1+d)cz - hI - K1(q>0) - pi_L p_ref l], minus (1 - v_T) sum c I_T
    on day T-1; cash_{t+1} = cash_t + sum_i[p s - c arrivals - h I - K1(q>0) - d c z]; and on every
    day, cumulative reward = (cash - cash_0) + sum c (I_end - I_0) - penalty - terminal adjustment."""
    ep = K.rollout(K.env_for(world), K.make_policy(pol), seed, world["T"])
    tr = K.full_truth(world)
    x = _terms(ep, tr)
    reward = (x["revenue"] - x["cogs"] - x["spoilage_cost"] - x["disposal_cost"] - x["holding_cost"]
              - x["order_cost"] - x["lost_sales_penalty"] - x["terminal_adjustment"]).sum(axis=1)
    assert np.allclose(ep.rewards, reward, **TOL), "step's reward"
    assert np.allclose(ep.record["reward"], ep.rewards, **TOL)
    flow = (x["revenue"] - x["purchase_cost"] - x["holding_cost"] - x["order_cost"]
            - x["disposal_cost"]).sum(axis=1)
    cash = np.concatenate([[0.0], np.cumsum(flow)])
    assert np.allclose(ep.record["cash"], cash, **TOL), "cash"
    i0 = ep.record["on_hand_initial"]
    for t in range(tr.T):
        link = (cash[t + 1] + np.sum(tr.c * (ep.record["on_hand_end"][t] - i0))
                - x["lost_sales_penalty"][: t + 1].sum() - x["terminal_adjustment"][: t + 1].sum())
        assert np.isclose(np.sum(ep.rewards[: t + 1]), link, **TOL), t


@given(K.worlds(), K.policies(), SEEDS)
@example(OFFICIAL, ("random", 11), 5)
def test_episode_totals_satisfy_the_14_3_table(world, pol, seed):
    """14.3: profit = revenue - cogs - spoilage - disposal - holding - order - penalty - terminal;
    cash_T - cash_0 = revenue - purchase - disposal - holding - order; the link between them;
    received_units = I_0 plus all arrivals."""
    ep = K.rollout(K.env_for(world), K.make_policy(pol), seed, world["T"])
    r = ep.record
    tot = {k: float(np.sum(r[k])) for k in ("revenue", "cogs", "spoilage_cost", "disposal_cost",
                                            "holding_cost", "order_cost", "lost_sales_penalty",
                                            "terminal_adjustment", "purchase_cost")}
    J = float(np.sum(ep.rewards))
    assert np.isclose(J, tot["revenue"] - tot["cogs"] - tot["spoilage_cost"] - tot["disposal_cost"]
                      - tot["holding_cost"] - tot["order_cost"] - tot["lost_sales_penalty"]
                      - tot["terminal_adjustment"], **TOL)
    assert np.isclose(r["cash"][-1] - r["cash"][0], tot["revenue"] - tot["purchase_cost"]
                      - tot["disposal_cost"] - tot["holding_cost"] - tot["order_cost"], **TOL)
    c = K.full_truth(world).c
    assert np.isclose(J, r["cash"][-1] - r["cash"][0] + np.sum(c * (r["on_hand_end"][-1] - r["on_hand_initial"]))
                      - tot["lost_sales_penalty"] - tot["terminal_adjustment"], **TOL)


@pytest.mark.parametrize("pi_L,v_T", [(0.3, 1.0), (0.0, 0.5)])
def test_rescoring_at_other_p44_p46_is_exact(pi_L, v_T):
    """14.3: P44 and P46 enter only the reward, never the dynamics. The trajectory is the same at
    any pi_L or v_T, and J' = J - pi_L' sum p_ref l - (1 - v_T') sum c I_T."""
    base = K.make_world(n=4, t=12)
    other = dict(base, lost_sale_penalty=pi_L, terminal_value=v_T)
    a = K.rollout(K.env_for(base), K.random_policy(4), 9, 12)
    b = K.rollout(K.env_for(other), K.random_policy(4), 9, 12)
    assert K.digest(a.obs) == K.digest(b.obs)
    for k in ("demand", "sales", "lost", "spoiled", "arrivals", "order_placed", "price", "cash"):
        assert np.array_equal(a.record[k], b.record[k]), k
    tr = K.full_truth(base)
    J2 = (sum(a.rewards) - pi_L * np.sum(tr.p_ref * a.record["lost"])
          - (1 - v_T) * np.sum(tr.c * a.record["on_hand_end"][-1]))
    assert np.isclose(sum(b.rewards), J2, **TOL)


def test_holding_cost_is_charged_on_end_of_day_stock():
    """P31 by example: one non-perishable SKU, no demand, stock held: holding = r c / 365 per unit-day."""
    w = K.make_world(n=1, t=5, holding_rate=0.365, sku={"shelf_life": [0], "unit_cost": [2.0],
                                                         "log_base": [[1.0]] * 8 + [[-30.0]] * 5})
    ep = K.rollout(K.env_for(w), K.const_policy(K.LIST, 0), 0, 5)
    assert ep.record["on_hand_end"].min() > 0, "precondition"
    assert np.allclose(ep.record["holding_cost"], 0.002 * ep.record["on_hand_end"])
    assert np.all(np.asarray(ep.rewards) < 0)


def test_leftover_stock_is_worth_its_cost_at_default_v_T():
    """P46 = 1 by example: with no demand, J is only holding and order costs, not the stock's value."""
    w = K.make_world(n=1, t=4, sku={"shelf_life": [0], "log_base": [[1.0]] * 8 + [[-30.0]] * 4})
    ep = K.rollout(K.env_for(w), K.const_policy(K.LIST, 0), 0, 4)
    assert np.all(ep.record["terminal_adjustment"] == 0)
    assert np.isclose(sum(ep.rewards), -ep.record["holding_cost"].sum() - ep.record["order_cost"].sum())
