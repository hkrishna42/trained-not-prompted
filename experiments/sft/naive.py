"""Protocol 4.5's naive arm, the one copy experiments/sft uses (T2.8's tested arm replaces it when it merges).

List price every day. A count u of units to replace grows each day by yesterday's sales and write-offs, the
order is floor(u / case_pack) cases (at most q_max), and u falls by what was ordered. On an episode's day 0
the count does not grow, because env_spec 8's initial pipeline already replaces the prehistory's demand.

`counts_yesterday=True` is for an arm that takes over a running store, as on a training instance's tail (memo
section 4.1): its first day does count yesterday, because nothing has replaced yesterday's flows yet.
"""
import numpy as np


def naive_policy(q_max, counts_yesterday=False):
    state = {"first": True, "u": None}

    def act(obs):
        if state["u"] is None:
            state["u"] = np.zeros(len(obs["case_pack"]))
        if counts_yesterday or not state["first"]:
            state["u"] = state["u"] + obs["sales_hist"][:, -1] + obs["spoiled_hist"][:, -1]
        state["first"] = False
        n = np.minimum(np.floor(state["u"] / obs["case_pack"]), q_max)
        state["u"] = state["u"] - n * obs["case_pack"]
        return {"price": np.full(len(obs["case_pack"]), 5), "order": n.astype(np.int64)}
    return act


if __name__ == "__main__":  # self-check on two hand-computed days
    obs = {"case_pack": np.array([4.0]), "sales_hist": np.array([[0.0, 6.0]]), "spoiled_hist": np.array([[0.0, 1.0]])}
    fresh, tail = naive_policy(64), naive_policy(64, counts_yesterday=True)
    assert fresh(obs)["order"][0] == 0           # day 0: nothing counted
    assert fresh(obs)["order"][0] == 1           # day 1: 6 + 1 = 7 units, 1 case, 3 carried
    assert tail(obs)["order"][0] == 1            # a tail's first day counts yesterday: 7 units, 1 case
    assert tail(obs)["order"][0] == 2            # 3 carried + 7 = 10 units, 2 cases
    print("naive.py: self-check passed")
