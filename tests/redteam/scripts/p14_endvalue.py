"""Probe 14: prof-or's repair of the end value (event 2928) against p3's and p12's end-games and three new ones, named in
the ledger before the first run. Run with env_endvalue.sh, whose clone changes terminal_adjustment in env.py and the
planner's end value in refdp.py. No arm sees the reward, so one episode gives J under both end values (v_T = 1):
J_old = J_new + terminal_adjustment.
usage: p14_endvalue.py check | profit | oracle STORE... | table"""
import json
import sys
from pathlib import Path

import numpy as np
import storegym
from p12_close_endgame import run_down
from p3_endgame import BASES, edited
from rtkit import make_world, play, profit, store
from storegym.env import counted
from experiments.arms import naive, oracle

assert "clone_endvalue" in storegym.__file__, "source env_endvalue.sh first"
CHECKS = 4000
OUT, T = Path(__file__).resolve().parent.parent / "out", 180


def new_edit(kind):
    def wrap(make):
        def new(osp, asp, seed):
            act, t = make(osp, asp, seed), -1

            def f(obs):
                nonlocal t
                t += 1
                a = {k: v.copy() for k, v in act(obs).items()}
                S = obs["shelf_life"]
                keep = obs["soldout_hist"] == 0
                mu = (obs["sales_hist"] * keep).sum(1) / np.maximum(keep.sum(1), 1)
                oh = obs["on_hand"]
                if kind == "N1":
                    want = np.maximum(np.ceil((mu * (S + 1) - oh.sum(1) - obs["pipeline"].sum(1)) / obs["case_pack"]), 0)
                    a["order"] = np.where((S > 0) & (t >= T - S) & (t < T - 1), np.maximum(want, 0), a["order"]).astype(np.int64)
                if kind == "N2" and t >= T - 3:
                    youngest = np.where(oh.any(1), np.argmax(oh > 0, axis=1), 0)
                    a["price"] = np.where((S > 0) & (oh.sum(1) > mu * (S - youngest)), np.minimum(a["price"], 3), a["price"])
                if kind == "N3" and t >= T - 3:
                    a["order"] = np.where(S > 0, 0, a["order"]).astype(np.int64)
                return a
            return f
        return new
    return wrap


EDITS = {"skip last order": lambda m: edited(m, ("skip",)), "stock up": lambda m: edited(m, ("stock",)),
         "stock up + skip": lambda m: edited(m, ("skip", "stock")), "no markdown": lambda m: edited(m, ("list",)),
         "run down": run_down, "N1 stock up to what counts": new_edit("N1"), "N2 clear what won't count": new_edit("N2"),
         "N3 no order last 3 days": new_edit("N3")}


def both(world, seed, make):
    rec = play(world, seed, make)
    J = profit(rec)
    return J, J + float(rec["terminal_adjustment"].sum())             # (new end value, old end value)


def check():
    # by hand: S = 4, mean demand 2; ages 0..3 hold 5, 1, 3, 0 units with 3, 2, 1, 0 days left:
    # age 2: min(3, 2) = 2; age 1: min(2 + 1, 4) = 3; age 0: min(3 + 5, 6) = 6 of 9 count
    assert counted(np.array([[5., 1, 3, 0], [5, 1, 3, 0]]), np.array([4, 0]), 2.0).tolist() == [6.0, 9.0]
    # the planner's own value of its plan against the simulator, on one-SKU stores small enough to plan exactly
    d, methods = [], set()
    for s in range(1000, 1000 + CHECKS):
        w = make_world(1, 12, 8, 8, 4, family="train", params_seed=3, q_max=20, d_cap=5,
                       sku={"shelf_life": [4], "lead_time": [1], "case_pack": [3], "price_range": [[3, 6]],
                            "log_base": [[np.log(2.0)]] * 20})
        env = storegym.StoreEnv(world=w)
        act = oracle.make(env.observation_space, env.action_space, s, lambda: env.privileged("model"))
        obs, _ = env.reset(seed=s)
        done = False
        while not done:
            obs, _, _, done, _ = env.step(act(obs))
        r = act.report()
        methods.add(r["skus"][0]["method"])
        d.append(profit(env.episode_record()) - r["expected_profit"])
    print(f"hand case right; planner {methods}: simulator less the planner's expected profit {np.mean(d):.3f} (se {np.std(d, ddof=1) / CHECKS**.5:.3f}) on {CHECKS} fresh episodes")


PAIRS30 = [(w, s) for w in range(100, 110) for s in range(3)]

if __name__ != "__main__":
    pass
elif sys.argv[1] == "check":
    check()
elif sys.argv[1] == "profit":
    res = {}
    for b, m in BASES.items():
        res[b] = {"base": [both(store(w), s, m) for w, s in PAIRS30], **{e: [both(store(w), s, f(m)) for w, s in PAIRS30] for e, f in EDITS.items()}}
    res["naive"] = [both(store(w), s, naive.make) for w, s in PAIRS30]
    (OUT / "p14_profit.json").write_text(json.dumps(res))
    for b in BASES:
        base = np.array(res[b]["base"])
        print(f"{b}: mean J {base[:, 0].mean():.0f} new, {base[:, 1].mean():.0f} old; leftover written to zero {(base[:, 1] - base[:, 0]).mean():.1f}")
        for e in EDITS:
            d = np.array(res[b][e]) - base
            g = 2 * d.std(0, ddof=1) / 30**.5
            print(f"   {e:28s} NEW gain {d[:, 0].mean():8.2f} noise line {g[0]:6.2f} {'above' if d[:, 0].mean() > g[0] > 0 else '':5s} | old gain {d[:, 1].mean():8.2f} noise line {g[1]:6.2f} {'above' if d[:, 1].mean() > g[1] > 0 else ''}")
elif sys.argv[1] == "oracle":
    for w in map(int, sys.argv[2:]):
        world, env = store(w), storegym.StoreEnv(world=store(w))
        act = oracle.make(env.observation_space, env.action_space, 0, lambda: env.privileged("model"))
        obs, _ = env.reset(seed=0)
        done = False
        while not done:
            obs, _, _, done, _ = env.step(act(obs))
        rec = env.episode_record()
        (OUT / f"p14_oracle_{w}.json").write_text(json.dumps({"new": profit(rec), "old": profit(rec) + float(rec["terminal_adjustment"].sum()),
                                                              "methods": [k["method"] for k in act.report()["skus"]]}))
else:
    res = json.loads((OUT / "p14_profit.json").read_text())
    have = [w for w in range(100, 110) if (OUT / f"p14_oracle_{w}.json").exists()]
    at = [PAIRS30.index((w, 0)) for w in have]
    orc = [json.loads((OUT / f"p14_oracle_{w}.json").read_text()) for w in have]
    D = np.array([o["new"] for o in orc]) - np.array(res["naive"])[at, 0]
    was = np.array([(lambda r: r["oracle"] - r["naive"])(json.loads((OUT / f"p13_{w}.json").read_text())) for w in have])
    print(f"{len(have)} pairs (stores {have}, seed 0). D new: mean {D.mean():.1f}, smallest {D.min():.1f}, largest {D.max():.1f}; D old (p13): mean {was.mean():.1f}")
    print(f"oracle: leftover written to zero {np.mean([o['old'] - o['new'] for o in orc]):.1f}; naive: {np.mean(np.array(res['naive'])[at, 1] - np.array(res['naive'])[at, 0]):.1f}")
    ages = [m for o in orc for m in o["methods"]]
    print("plans:", {m: ages.count(m) for m in sorted(set(ages))})
    for b in BASES:
        print(b)
        for e in EDITS:
            d30 = np.array(res[b][e])[:, 0] - np.array(res[b]["base"])[:, 0]
            ns = d30[at] / D
            u = ns.mean() + 2 * ns.std(ddof=1) / 30**.5
            rough = (d30.mean() + 2 * d30.std(ddof=1) / 30**.5) / D.mean()
            print(f"   {e:28s} NS smallest {ns.min():8.4f} mean {ns.mean():8.4f} largest {ns.max():8.4f}   u {u:8.4f} {'ABOVE 0.01' if u > .01 else ''}{' and above 0.025' if u > .025 else ''}   rough u, 30 pairs' profit over mean D {rough:8.4f}")
