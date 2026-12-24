"""T2.3a: the write-off day by hand, with no oracle from simkit (prof-or T2.3a r1 minor 5). test-engineer.

Spec: env_spec 1.3.6 section 3 (steps 1, 6, 8 and 10), section 4 (ages), section 16 item 2 ("Nothing is sold
at age S_true or more. Write-offs happen only at age S_true - 1"). test_stock.py's FIFO test checks the same
rule against simkit.pick_and_spoil; this one states every number by hand, so the catch does not rest on that
oracle.

One perishable SKU, S = 2, pack 1, lead time 1. Demand is nil (log lambda -30) until day 3, then large
(lambda 1000, checked), so the store starts empty and capacity is n_min x pack = 10 units. The only order is
5 cases on day 0. By the spec:
  day 1  step 1: the 5 units arrive at age 0                    o_1: 5 at age 0
  day 1  step 8: nothing is of age S - 1 = 1 yet; overnight they reach age 1
  day 2  morning                                                o_2: 5 at age 1
  day 2  step 8: the 5 units are of age 1 = S - 1: written off   spoiled[2] = 5
  day 3  morning: nothing on hand, so day 3's demand is all lost o_3: empty, sales[3] = 0
"""
import math

import numpy as np
import simkit as K


def test_a_two_day_item_is_written_off_on_its_second_day_and_never_sold_after():
    w = K.make_world(n=1, t=4, w=8, h=8, n_min=10, sku={
        "shelf_life": [2], "lead_time": [1], "case_pack": [1], "price_range": [[5, 5]],
        "log_base": [[-30.0]] * 11 + [[math.log(1000.0)]]})  # rows -8..2 nil, row 11 = day 3
    orders = [5, 0, 0, 0]
    env = K.env_for(w)
    obs = [env.reset(seed=0)[0]]
    for t in range(4):
        obs.append(env.step({"price": np.array([K.LIST]), "order": np.array([orders[t]])})[0])
    r = env.episode_record()
    on_hand = [np.asarray(o["on_hand"])[0] for o in obs]
    assert not on_hand[0].any() and r["demand"][0:3].sum() == 0 and r["demand"][3, 0] > 0, "preconditions"
    assert np.asarray(obs[0]["capacity"]).tolist() == [10.0], "precondition: room for the order"
    assert r["order_placed"][:, 0].tolist() == [5, 0, 0, 0]
    assert r["arrivals"][:, 0].tolist() == [0, 5, 0, 0]
    assert on_hand[1][0] == 5 and on_hand[1].sum() == 5, ("o_1: 5 units at age 0", on_hand[1][:3])
    assert on_hand[2][1] == 5 and on_hand[2].sum() == 5, ("o_2: 5 units at age 1", on_hand[2][:3])
    assert r["spoiled"][:, 0].tolist() == [0, 0, 5, 0], ("written off on day 2, at age S - 1 = 1", r["spoiled"][:, 0])
    assert not on_hand[3].any(), ("o_3: nothing left, nothing of age 2", on_hand[3][:3])
    assert r["sales"][:, 0].tolist() == [0, 0, 0, 0], ("nothing sold, none at age 2 on day 3", r["sales"][:, 0])
    assert r["lost"][3, 0] == r["demand"][3, 0]
