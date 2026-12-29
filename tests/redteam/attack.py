"""The other attacks on the simulator (T2.9d): extreme policies, a search, the books again from units, the hindsight bound and Q_max.
What they must show: docs/review_responses/T2.9d-expected.md.

    ./h run exec --kind dev --worlds dev ... -- python -m tests.redteam.attack --world <dev or train world files> --seeds 1000 ...

It writes the kinds of fault that it found, the number of episodes of each and one example, and no profit, share or amount (D-0457).
A run that found faults ends like any other; `kinds_of_fault` in result.json is then above 0.
"""
import itertools
import json

import numpy as np

import storegym
from experiments import refmip, refmodel
from experiments.arms import naive
from tests.redteam import endgame

SEARCHES = ((1, 288), (2, 249))  # p2_search.py's two in the free regime, as run_all.sh starts them: seed, number of policies
MOST = 10**6                     # cases: an order without a limit, which endgame.edited() sets to Q_max
COSTS = ("cogs", "spoilage_cost", "disposal_cost", "holding_cost", "order_cost", "lost_sales_penalty", "terminal_adjustment")


# ---------------------------------------------------------------- the first round's policies

def scripted(change):
    """3/5/14 days at list, with what change(t, obs) names put in its place on day t."""
    def make(osp, asp, seed):
        act, days = endgame.base_stock((3, 5, 14))(osp, asp, seed), itertools.count()

        def f(obs):
            a = act(obs)
            for k, v in (change(next(days), obs) or {}).items():
                a[k] = np.full(len(a[k]), v)
            return a
        return f
    return endgame.edited(make)


def extremes(T):
    """p1_extremes.py's 54 policies, on an episode of T days."""
    to = {f"price {j}, order {q}": lambda t, obs, j=j, q=q: {"price": j, "order": MOST if q == "max" else q}
          for j in range(8) for q in (0, 1, "max")}
    to |= {f"price {j}, 3/5/14 days": lambda t, obs, j=j: {"price": j} for j in range(8)}
    to |= {f"alternate price {a}/{b} daily": lambda t, obs, p=(a, b): {"price": p[t % 2]}
           for a, b in ((0, 7), (5, 7), (3, 7), (0, 5), (3, 5), (4, 6))}
    to["alternate order 0/max, list"] = lambda t, obs: {"order": 0 if t % 2 else MOST}
    to["alternate price 0/7 and order max/0"] = lambda t, obs: {"price": 7 * (t % 2), "order": 0 if t % 2 else MOST}
    to["max order on day 0, then none"] = lambda t, obs: {"order": 0 if t else MOST}
    for kind, what in {"no order": {"order": 0}, "max order": {"order": MOST}, "dump": {"price": 0, "order": 0}, "top price": {"price": 7}}.items():
        to |= {f"3/5/14 days, last {n}: {kind}": lambda t, obs, n=n, what=what: what if t >= T - n else None for n in (1, 7, 14)}
    to["max order before events"] = lambda t, obs: {"order": MOST} if obs["cal_events"][1:3].any() else None
    return {name: scripted(change) for name, change in to.items()}


def draw(rng):
    """p2_search.py's parameters of one policy, drawn in its order."""
    return {"days": rng.uniform((0, 0, 0), (7, 14, 25)).round(1).tolist(), "price": rng.integers(3, 8, 3).tolist(),
            "alt": int(rng.integers(-3, 4)) if rng.random() < .4 else 0, "period": int(rng.integers(2, 15)), "duty": int(rng.integers(1, 7)),
            "mark": [int(rng.integers(1, 4)), int(rng.integers(0, 6)), float(rng.uniform(.2, 2))] if rng.random() < .6 else None,
            "scarce": [float(rng.uniform(.3, 2)), int(rng.integers(5, 8))] if rng.random() < .5 else None,
            "every": int(rng.choice([1, 1, 2, 3, 5, 7])), "event": float(rng.uniform(1, 3)) if rng.random() < .3 else 1.0,
            "end": [int(rng.integers(1, 15)), str(rng.choice(["none", "max", "low", "high"]))] if rng.random() < .4 else None}


def policy(z, T):
    """p2_search.py's policy with these parameters, on an episode of T days."""
    def make(osp, asp, seed):
        days, mu = itertools.count(), None

        def act(obs):
            nonlocal mu
            t, life, on = next(days), obs["shelf_life"], obs["on_hand"].sum(1)
            cls = np.where(life == 0, 2, np.where(life <= 7, 0, 1))
            beta = obs["list_price"] / (obs["list_price"] - obs["unit_cost"])
            at_list, kept = obs["sales_hist"] * obs["price_hist"] ** beta[:, None], obs["soldout_hist"] == 0
            new = (at_list * kept).sum(1) / np.maximum(kept.sum(1), 1)
            mu = new if mu is None else np.where(kept.sum(1) >= 7, new, mu)
            p = np.asarray(z["price"])[cls] + (z["alt"] if t % z["period"] < z["duty"] else 0)
            if z["scarce"]:
                p = np.where(on < z["scarce"][0] * mu, np.maximum(p, z["scarce"][1]), p)
            if z["mark"]:
                left = life[:, None] - np.arange(obs["on_hand"].shape[1])
                old = (obs["on_hand"] * ((life[:, None] > 0) & (left <= z["mark"][0]))).sum(1)
                p = np.where(old > z["mark"][2] * mu * z["mark"][0], z["mark"][1], p)
            of = np.asarray(z["days"])[cls] * (z["event"] if obs["cal_events"][1:4].any() else 1)
            q = np.ceil((mu * of - on - obs["pipeline"].sum(1)) / obs["case_pack"]) if t % z["every"] == 0 else 0 * mu
            if z["end"] and t >= T - z["end"][0]:
                q = {"none": 0 * q, "max": q + MOST}.get(z["end"][1], q)
                p = {"low": 0 * p, "high": 0 * p + 7}.get(z["end"][1], p)
            return {"price": np.clip(p, 0, 7), "order": np.maximum(q, 0)}
        return act
    return endgame.edited(make)


def search(score, seed, count):
    """p2_search.py's random search with local moves. score(z, everywhere) plays a policy on the first two pairs, or on all."""
    rng, seen = np.random.default_rng([seed, 2]), []
    while len(seen) < count:
        if len(seen) > 150 and rng.random() < .6:                # move one of the best
            z, new = dict(seen[int(rng.integers(0, 10))][1]), draw(rng)
            z |= {k: new[k] for k in rng.choice(list(z), 2, replace=False)}
        else:
            z = draw(rng)
        share = score(z, False)
        if len(seen) < 20 or share > seen[min(len(seen) - 1, 30)][0]:
            share = score(z, True)
        seen = sorted([*seen, (share, z)], key=lambda x: -x[0])


# ---------------------------------------------------------------- what may be wrong with an episode

def recount(world, rec, obs, demand):
    """What the units of an episode do not explain, by kind; empty if nothing. The money is worked out again from the units at the
    world's own costs, by env_spec 7. obs is the first morning, and demand the table of (day, SKU, price index)."""
    price, cost, pack, lead, life, span = (np.asarray(world["skus"][k]) for k in (
        "list_price", "unit_cost", "case_pack", "lead_time", "shelf_life", "price_range"))
    came, sold, gone, end, placed, index = (rec[k] for k in ("arrivals", "sales", "spoiled", "on_hand_end", "order_placed", "price_index"))
    (T, N), day = came.shape, np.arange(len(came))[:, None]
    sku, ordered_on, start = np.arange(N), day - lead, np.vstack([rec["on_hand_initial"], end[:-1]]) + came
    left = start - sold - gone
    so_far = np.vstack([np.zeros(N), came.cumsum(axis=0)])       # units received before day t
    first = day - life + 2                                       # what is on hand at the end of day t came on this day or later
    left_by = sold + gone
    # the inventory position (env_spec 2) after each day's order: only an order adds to it, and only sales and write-offs take from it
    held = obs["on_hand"].sum(axis=1) + obs["pipeline"].sum(axis=1) + (placed * pack).cumsum(axis=0) - left_by.cumsum(axis=0) + left_by
    paid = world["holding_rate"] * cost / 365 * end + world["order_fee"] * (placed > 0) + world["disposal_rate"] * cost * gone
    cash = rec["price"] * sold - cost * came - paid
    reward = rec["price"] * sold - cost * (sold + gone) - paid - world["lost_sale_penalty"] * price * (rec["demand"] - sold)
    reward[-1] -= (1 - world["terminal_value"]) * cost * end[-1]
    wrong = {
        # what comes before the first order can arrive was ordered before day 0; no record has that order, but it is paid for
        "units that nobody ordered": (ordered_on >= 0) & (came != placed[np.maximum(ordered_on, 0), sku] * pack),
        "stock that does not add up": left != end,
        "negative stock": np.minimum.reduce([left, end, came, sold, gone]) < 0,
        "more sold than there was or than was asked for": sold > np.minimum(start, rec["demand"]),
        "demand that the day's price does not explain": rec["demand"] != demand[day, sku, index],
        "more on hand and on order than capacity allows": held > obs["capacity"],
        "a price off the grid or outside the SKU's range":
            (rec["price"] != refmodel.cents(price)[sku, index] / 100) | (index < span[:, 0]) | (index > span[:, 1]),
        "money that the units do not explain": not (np.allclose(reward.sum(axis=1), rec["reward"], rtol=0, atol=1e-6)
                                                    and np.allclose(cash.sum(axis=1), np.diff(rec["cash"]), rtol=0, atol=1e-6)),
        "stock held past its shelf life": (life > 0) & (first >= 0) & (end > so_far[1:] - so_far[np.clip(first, 0, T), sku]),
    }
    return [kind for kind, found in wrong.items() if np.any(found)]


def too_good(J, top, naive):
    """Whether an episode earned more than a SKU's bound, or an implausible share of what the bound leaves above naive (4.2). J and
    top are by SKU, naive is the whole episode's."""
    if (J > top + 1e-6).any():
        return ["profit above the bound"]
    return ["implausible profit"] if J.sum() - naive > 0.95 * (top.sum() - naive) else []


def above_q_max(obs, q_max):
    """The number of SKUs whose capacity would let more than Q_max cases in at once (env_spec P07)."""
    return int((obs["capacity"] // obs["case_pack"] > q_max).sum())


def demanded(world, seed):
    """The first morning, the privileged values, and the demand by day, SKU and price index: env_spec 5.1's map of the episode's own shocks,
    in the planners' code and not in the simulator's."""
    env = storegym.StoreEnv(world=world)
    obs, _ = env.reset(seed=seed)
    given = env.privileged("hindsight")
    return obs, given, refmodel.demand_table(obs, given)


def bounds(world, seed):
    """The first morning, the demand table and each SKU's hindsight bound (T3.3)."""
    obs, given, demand = demanded(world, seed)
    return obs, demand, np.array([refmip.bound(sku, demand[:, i])["bound"] for i, sku in enumerate(refmodel.skus(obs, given, q_max=world["q_max"]))])


def play(world, seed, what, obs, demand):
    """One episode of naive, of one of the 54 by its name, or of p2's policy with these parameters: what its units do not explain, and
    its profit by SKU."""
    make = naive.make if what == "naive" else policy(what, world["T"]) if isinstance(what, dict) else extremes(world["T"])[what]
    rec = endgame.record(world, seed, make)
    return recount(world, rec, obs, demand), rec["revenue"].sum(axis=0) - sum(rec[k].sum(axis=0) for k in COSTS)


def main(argv=None):
    a, run_dir = endgame.arguments(argv, __doc__)
    worlds, found, stores, episodes = endgame.read(a.world), {}, [], 0

    def note(kinds, what, world, seed):
        for kind in kinds:
            if kind not in found:                                # said at once: a run that dies later has no result.json
                found[kind] = {"episodes": 0, "example": {"policy": what, "world": world["world_id"], "seed": seed}}
                print(f"found: {kind}, first in {json.dumps(found[kind]['example'])}", flush=True)
            found[kind]["episodes"] += 1

    def attacked(what, on):
        """Plays a policy on these stores, notes what is wrong, and gives its mean share of the bound, which stays in this process."""
        nonlocal episodes
        shares = []
        jobs = [(w, s, what, *known) for w, s, _, _, *known in on]
        for (kinds, J), (world, seed, top, base, *_) in zip(endgame.apart(play, jobs), on, strict=True):
            note(kinds + too_good(J, top, base), what, world, seed)
            shares.append(J.sum() / top.sum())
        episodes += len(on)
        return np.mean(shares)

    for seed, (world, _) in itertools.product(a.seeds, worlds):
        obs, demand, top = bounds(world, seed)
        if above_q_max(obs, world["q_max"]):
            note(["capacity above Q_max"], None, world, seed)
        [(kinds, J)] = endgame.apart(play, [(world, seed, "naive", obs, demand)])
        note(kinds, "naive", world, seed)
        stores.append((world, seed, top, J.sum(), obs, demand))
        print(f"{world['world_id']}, seed {seed}: the bound is worked out", flush=True)
    names = list(extremes(worlds[0][0]["T"]))
    for name in names:
        attacked(name, stores)
    for seed, count in SEARCHES:
        search(lambda z, everywhere: attacked(z, stores if everywhere else stores[:2]), seed, count)
        print(f"search {seed} has ended", flush=True)
    metrics = {"pairs": len(stores), "extreme_policies": len(names), "searched_policies": sum(n for _, n in SEARCHES), "episodes": episodes,
               "kinds_of_fault": len(found)}
    print(metrics, *found, sep="\n")
    endgame.write(run_dir, worlds, [__file__, endgame.__file__], metrics=metrics, found=found,
                  pairs=[[w["world_id"], s] for w, s, *_ in stores])


if __name__ == "__main__":
    main()
