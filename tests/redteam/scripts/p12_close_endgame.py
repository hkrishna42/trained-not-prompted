"""Probe 12: would a change of the books at the end close probe 3's gains? The same 30 pairs, re-scored from each episode:
  A  as env_spec 7 has it (leftover stock at cost, an order pays its fee when placed);
  B  A, but a fee is paid when the order arrives, so an order still under way at the end pays none;
  C  B, and a leftover perishable unit is worth cost x (days it can still be sold) / (shelf life).
Edits: skip the last day's order; stock up while nothing can spoil; run perishables down over the last week."""
import numpy as np
import storegym
from p3_endgame import edited
from rtkit import base_stock, profit, store
from experiments.arms import basestock

T = 180


def run_down(make):
    def new(osp, asp, seed):
        act, t = make(osp, asp, seed), -1

        def f(obs):
            nonlocal t
            t += 1
            a = {k: v.copy() for k, v in act(obs).items()}
            if t >= T - 7:                                         # order only what the days left will sell
                keep = obs["soldout_hist"] == 0
                mu = (obs["sales_hist"] * keep).sum(1) / np.maximum(keep.sum(1), 1)
                ip = obs["on_hand"].sum(1) + obs["pipeline"].sum(1)
                most = np.maximum(np.ceil((mu * (T - t) - ip) / obs["case_pack"]), 0)
                a["order"] = np.where(obs["shelf_life"] > 0, np.minimum(a["order"], most), a["order"]).astype(np.int64)
            return a
        return f
    return new


def scores(world, seed, make):
    env = storegym.StoreEnv(world=world)
    act = make(env.observation_space, env.action_space, seed)
    obs, _ = env.reset(seed=seed)
    done = False
    while not done:
        obs, _, _, done, _ = env.step(act(obs))
    rec, S, c = env.episode_record(), obs["shelf_life"], obs["unit_cost"]
    A = profit(rec)
    B = A + rec["order_cost"][-1].sum()                             # lead time 1: only day T-1's orders are under way
    age = np.arange(obs["on_hand"].shape[1])
    left = np.where(S[:, None] > 0, np.clip(S[:, None] - age, 0, None) / np.maximum(S[:, None], 1), 1.0)
    end = obs["on_hand"].copy()
    end[:, 0] = 0                                                  # day T's arrivals are not stock of the episode
    return A, B, B - float((c[:, None] * end * (1 - left)).sum())


if __name__ == "__main__":
    pairs = [(store(w), s) for w in range(100, 110) for s in range(3)]
    for name, m in (("3/5/14 days, list", base_stock((3, 5, 14))), ("basestock", basestock.make)):
        base = np.array([scores(w, s, m) for w, s in pairs])
        for edit, e in (("skip last order", edited(m, ("skip",))), ("stock up", edited(m, ("stock",))), ("stock up + skip", edited(m, ("skip", "stock"))), ("run down", run_down(m))):
            d = np.array([scores(w, s, e) for w, s in pairs]) - base
            g = 2 * d.std(0, ddof=1) / 30**.5
            print(f"{name:18s} {edit:16s}" + "".join(f"   {k}: gain {d[:, i].mean():7.2f} gate {g[i]:6.2f} {'FIRES' if d[:, i].mean() > g[i] > 0 else 'quiet':5s}" for i, k in enumerate("ABC")))
