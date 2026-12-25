"""Smoke diagnostic of H* at attempt 0 (T3.1), no profit computed. Same configuration, seeds and arm file as
R-20261225-010044-761090 (small, env_spec 14.6; lives, packs and lead times from storegym.assign; sales rates,
margins and dispersion ASSUMED, not calibrated). Run from a repository root that holds tests/sim/simkit.py.
 A  SKUs that stop being stocked for good (repeats the earlier run's count).
 B  the demand estimate over the true mean at list price, with 4.10's expiry markdowns and with every D = 0.
 C  perishable SKUs that env_spec 7.1 says cannot be stocked at a profit at list, min(1, mu S / n) <= 1 - g:
    how often H* orders them and what share of the units received is written off."""
import json, os, shutil, sys
sys.path[:0] = [os.getcwd(), "tests/sim"]
import numpy as np, simkit as K, experiments.evaluate as ev
from storegym import assign
H = ev.load_arm("heuristic"); N, T, SEEDS = 50, 180, range(10)
cls = np.array([("short", "medium", "non_perishable")[(0, 1, 2, 0, 1, 2, 0, 1, 2, 2)[i % 10]] for i in range(N)])
mean = np.exp(np.linspace(np.log(0.05), np.log(15), N))
g = np.where(cls != "non_perishable", 0.35, 0.25)
life, pack = assign.shelf_lives(mean, cls), assign.case_packs(mean, cls)
w = K.make_world(n=N, t=T, w=28, h=28, f=14, sku={"shelf_life": life.tolist(), "case_pack": pack.tolist(),
    "lead_time": assign.book_lead_times(cls).tolist(), "list_price": [4.0] * N, "unit_cost": [round(4 * (1 - x), 2) for x in g],
    "elasticity": [-1 / x for x in g], "price_range": [[2, 6]] * N, "dispersion": [2.0] * N,
    "log_base": np.tile(np.log(mean), (28 + T, 1)).tolist()})
def play(theta, s):
    env = K.env_for(w); mu = []; real = H.levels
    H.levels = lambda m, *a: (mu.append(m), real(m, *a))[1]
    try:
        act = H.make(env.observation_space, env.action_space, 0, theta)
        ep = K.rollout(env, lambda o, t: act(o), s, T)
    finally:
        H.levels = real
    ip = np.stack([o["on_hand"].sum(1) + o["pipeline"].sum(1) for o in ep.obs[:T]])
    return np.stack(mu), ip, ep.record
out = {"A": {}, "B": {}, "C": {}}
runs = {k: [play({**H.THETA, "D": d}, s) for s in SEEDS] for k, d in (("markdowns_on", (2, 1)), ("markdowns_off", (0, 0)))}
stopped = sum(bool(((ip == 0) & (r["order_placed"] == 0))[-30:, i].all()) for _, ip, r in runs["markdowns_on"] for i in range(N))
out["A"] = {"sku_episodes": N * len(SEEDS), "nothing_stocked_or_ordered_in_the_last_30_days": stopped}
for k, eps in runs.items():
    out["B"][k] = {c: {"mean_estimate_over_true_mean_days_28_on": float(np.mean([(mu[28:, (cls == c) & (mean >= 1)] / mean[(cls == c) & (mean >= 1)]).mean() for mu, _, _ in eps])),
                       "share_of_sku_days_below_list": float(np.mean([(r["price_index"][28:, (cls == c) & (mean >= 1)] < 5).mean() for _, _, r in eps]))} for c in ev.CLASSES}
fail = (life > 0) & (np.minimum(1, mean * np.maximum(life, 1) / pack) <= 1 - g)
for name, m in (("fails_7_1_at_list", fail), ("passes", (life > 0) & ~fail)):
    out["C"][name] = {"skus": int(m.sum()), "highest_mean": float(mean[m].max()), "orders_per_sku_episode": float(np.mean([(r["order_placed"][:, m] > 0).sum(0).mean() for _, _, r in runs["markdowns_on"]])),
                      "spoiled_over_received": float(sum(r["spoiled"][:, m].sum() for _, _, r in runs["markdowns_on"]) / sum((r["on_hand_initial"][m].sum() + r["arrivals"][:, m].sum()) for _, _, r in runs["markdowns_on"]))}
d = os.environ["HARNESS_RUN_DIR"]
shutil.copy(__file__, d)
json.dump({"metrics": out, "assumed_inputs": "means log-spaced 0.05 to 15, dispersion 2, margins 0.35 and 0.25; not calibrated"}, open(d + "/result.json", "w"), indent=1)
print(json.dumps(out, indent=1))
