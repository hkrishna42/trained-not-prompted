"""T3.1 round 1: prof-or's arithmetic, recomputed (docs/reviews/task-T3.1__prof-or__r1.md), and the figures D-0261
and the 4.10 amendment quote. Closed forms and exact count distributions on assumed values: no simulator, no policy,
no arm. Unless said otherwise p = 4, g = 0.35, fee 0.25, a case of 4, price indices 2 to 5, d = 0. Run from the
repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/arithmetic_t31.py"""
import json
import math
import os
from pathlib import Path

import numpy as np
from scipy.optimize import brentq
from scipy.stats import nbinom, norm, poisson

from storegym import assign

P, G, FEE, CASE = 4.0, 0.35, 0.25, 4
MULT = np.array([0.7, 0.8, 0.9, 1.0])  # indices 2 to 5


def case_value(x, life, how, size=2.0):
    """Expected profit of one case at each index; x = mean demand at list over the shelf life / units in the case."""
    r, out = np.arange(CASE), []
    for m in MULT:
        mean = x * CASE * m ** (-1 / G)
        sold = {"average": lambda mean=mean: min(CASE, mean), "poisson": lambda mean=mean: poisson.sf(r, mean).sum(),
                "nb": lambda mean=mean: nbinom.sf(r, size * life, size / (size + mean / life)).sum()}[how]()
        out.append(P * m * sold - CASE * P * (1 - G) - FEE)
    return np.array(out)


def breakeven(life, how, size=2.0):
    return brentq(lambda x: case_value(x, life, how, size).max(), 0.05, 3)


cls = np.array([("short", "medium", "non_perishable")[(0, 1, 2, 0, 1, 2, 0, 1, 2, 2)[i % 10]] for i in range(50)])
mean = np.exp(np.linspace(np.log(0.05), np.log(15), 50))
life, pack = assign.shelf_lives(mean, cls), assign.case_packs(mean, cls)
out = {
    "B1_lift_at_0.9_and_0.8": [0.9 ** (-1 / G), 0.8 ** (-1 / G)],
    "B2_smallest_x_that_pays_without_fee_average_demand": {"formula_(1-g)^(1/g)": (1 - G) ** (1 / G)},
    "B2_breakeven_x": {"average": breakeven(5, "average"), "poisson": breakeven(5, "poisson"),
                       "negative_binomial": {f"life {s}, size {k:g}": breakeven(s, "nb", k)
                                             for s in (3, 5, 7, 14, 21) for k in (0.5, 2.0, 10.0)}},
    "M3_clearing_price_x^g_at_x_0.48": 0.48 ** G,
    "M2_eoq_coefficient_at_unit_cost_2.6": math.sqrt(2 * FEE / (0.25 * 2.6 / 365)),
}
out["M2_eoq_below_mu_SL_above_this_rate"] = {f"life {s}": (out["M2_eoq_coefficient_at_unit_cost_2.6"] / s) ** 2 for s in (3, 5, 7)}
four = {}
for i in np.flatnonzero((life > 0) & (np.minimum(1, mean * np.maximum(life, 1) / pack) <= 1 - G)):
    x = mean[i] * life[i] / pack[i]
    v = {h: case_value(x, life[i], h) for h in ("average", "poisson", "nb")}
    four[f"SKU {i}"] = {"class": str(cls[i]), "mean": float(mean[i]), "life": int(life[i]), "pack": int(pack[i]), "x": float(x),
                        **{f"best_{h}": {"index": int(a.argmax()) + 2, "profit_per_case": float(a.max())} for h, a in v.items()}}
out["B2_the_skus_that_fail_7_1_at_list"] = four
keep = case_value(0.70, 6, "nb")
out["B2_x_0.70_life_6_negative_binomial_size_2"] = {"at_list": float(keep[3]), "at_0.80": float(keep[1]), "average_demand_says_at_list": float(case_value(0.70, 6, "average")[3])}
mu, cost, price = 1 / 56, 3.0, 4.0
g = 1 - cost / price
z = norm.ppf(g / (g + 0.25 * (1 - g) / 365))
s = 2 * mu + z * math.sqrt(2 * mu)
out["B3_floor_1/56"] = {"s": s, "S": s + math.sqrt(2 * FEE * mu / (0.25 * cost / 365)), "probability_of_28_days_without_a_sale_at_10_percent": 0.9 ** 28,
                        "holding_cost_a_day_of_a_case_of_12": 12 * 0.25 * cost / 365, "margin_a_day_at_the_floor_rate": mu * (price - cost)}
out["M1_sampling_error_of_a_weekday_factor_from_4_of_28_days_size_2"] = {
    f"{m:g} a day": {"of_the_4_day_mean_over_the_true_mean": math.sqrt((1 / m + 0.5) / 4),
                     "of_the_factor_which_divides_by_the_28_day_mean": math.sqrt((1 / m + 0.5) * 6 / 28)} for m in (0.25, 1, 5, 15)}
low = {}
for s_ in (5, 19):
    for x in (0.7, 0.85, 1.0, 1.3):
        m = x * CASE / s_
        total = nbinom(2 * 28, 2 / (2 + m))
        be = breakeven(5, "poisson") * CASE / s_
        low[f"life {s_}, x {x:g}"] = {"one_window_drops_it": float(total.cdf(be * 28)), "and_twice_the_estimate_does_not_pay_either": float(total.cdf(be * 28 / 2))}
out["second_look_chance_that_a_28_day_estimate_is_low"] = low


def long_run(mu, stock, rule):
    """Where the estimate settles, over the true mean mu, when every day opens with `stock` units and demand is
    negative binomial of size 2. "drop" ignores sold-out days; "poisson" reads one as E[X | X >= sales]."""
    x = np.arange(4000)
    p = nbinom.pmf(x, 2, 2 / (2 + mu))
    seen, below = (x * p)[:stock].sum(), p[:stock].sum()
    if rule == "drop":
        return seen / below / mu
    f = lambda m: seen + (1 - below) * m * poisson.sf(stock - 2, m) / poisson.sf(stock - 1, m) - m
    return brentq(f, 1e-3 * mu, 2 * mu) / mu


out["sold_out_days_long_run_estimate_over_true"] = {}
for mu in (1.0, 3.0, 10.0):
    for q in (0.95, 0.85, 0.7):
        k = max(int(nbinom.ppf(q, 2, 2 / (2 + mu))), 1)
        out["sold_out_days_long_run_estimate_over_true"][f"{mu:g} a day, {k} units, sold out {nbinom.sf(k - 1, 2, 2 / (2 + mu)):.2f} of days"] = {
            r: float(long_run(mu, k, r)) for r in ("drop", "poisson")}
print(json.dumps(out, indent=1))
Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps(
    {"metrics": out, "label": "arithmetic on assumed values; not a result"}, indent=1) + "\n")
