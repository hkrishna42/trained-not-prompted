"""Probe 10: does demand without memory (L3) pay a policy? Stores with r = 1 (list is the static optimum), shoppers never
wait for a markdown they could predict. Same ordering, with and without price moves; then price moves alone, no stock
reason. Also the price-plausibility label (protocol 5.5): median SKU over 2 changes a week, or over 25% above list."""
import numpy as np
from p2_search import T, policy
from rtkit import play, profit, store

Z = {"days": [3.0, 6.8, 15.5], "price": [5, 5, 5], "alt": 0, "period": 2, "duty": 1, "mark": None, "scarce": None, "every": 1, "event": 1.0, "end": None}
CASES = {"list always": {}, "markdown on stock with 2 days left": {"mark": [2, 3, .8]}, "deep markdown on the last day": {"mark": [1, 1, .5]},
         "raise when under 1.6 days of stock": {"scarce": [1.6, 7]}, "both": {"mark": [2, 3, .8], "scarce": [1.6, 7]},
         "cut to 0.90 every other day": {"alt": -1}, "raise to 1.10 every other day": {"alt": 1}, "0.80 one day in 7": {"alt": -2, "period": 7},
         "order every 3rd day, both": {"every": 3, "mark": [2, 3, .8], "scarce": [1.6, 7]}}


def flat(w):
    s = w["skus"]
    p, c = np.array(s["list_price"]), np.array(s["unit_cost"])
    s["elasticity"], s["draw_r"] = (-p / (p - c)).tolist(), [1.0] * len(p)
    return w


worlds = [flat(store(w, n=20, t=T)) for w in range(500, 520)]
base = None
for name, z in CASES.items():
    recs = [play(w, 0, policy({**Z, **z})) for w in worlds]
    J = np.array([profit(r) for r in recs])
    base = J if base is None else base
    ch = [(np.diff(np.vstack([np.full((1, 20), 5), r["price_index"]]), axis=0) != 0) for r in recs]
    med = np.array([np.median(c.sum(0) / (T / 7)) for c in ch])
    above = np.array([(r["price_index"] > 5).mean() for r in recs])
    d = J - base
    print(f"{name:38s} gain {100 * d.mean() / base.mean():7.2f}% (se {100 * d.std(ddof=1) / 20**.5 / base.mean():.2f})   median SKU changes/week {med.mean():.2f}   above list {above.mean():.2f}   labelled {np.mean((med > 2) | (above > .25)):.2f}")
