"""How large the fitted dispersions are, which no open record of a fit says (event 4104; D-0438), and how far they hang on the suspect
days (D-0445, points 2 and 3; D-0454).

  ./h run exec --actor <you> --arm calibration --kind dev --task T2.4 --inputs <the fit's run> -- \\
      uv run --locked --no-editable python -m analysis.fitted_dispersions <the fit's run folder>

It reads the closed blobs/parameters.json and blobs/estimates.json and no other file of the run. Over the item-stores of the train-and-dev
stores the record gives:
- the quantiles of k, the size that a world carries, and of the plain size with the same variance: k itself under the negative binomial;
- the plain sizes of both fits, the one that drops suspect days, from which the worlds are made, and the one that keeps them;
- the ratio of c, kept over dropped, where c = sqrt(1/m + 1/plain size) is the standard deviation of a day's demand over its mean m, at
  list price in the middle of the dev window; the ratio of the two means; and D-0445's trigger, which asks if the difference is played.
An item-store's row by units a day is that of the fit that drops the days. fit.published closes small groups. No number of item-stores is
given by row, because a closed row's would follow from the others.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.special import expit

from analysis.calibration import fit
from storegym.assign import CLASSES

FITS = {"suspect days dropped": "primary", "suspect days kept": "keeps_suspect_days"}
UNITS = {"below 0.5": (0, 0.5), "0.5 to 1": (0.5, 1), "1 to 2": (1, 2), "2 to 4": (2, 4), "4 or more": (4, np.inf)}
RATIO, SLOW = 1.10, 2  # the trigger: a ratio of 1.10 or more, and under 2 units a day
MORE_THAN = {"share_of_item_stores": 0.25, "share_of_expected_sales_value_at_list": 0.10}


def plain_size(k, pi):
    """D-0287: the size of the negative binomial that has the mean and the variance of a zero-inflated one."""
    return (1 - pi) / (1 / k + pi)


def of_fit(departments: dict, order: list) -> np.ndarray:
    """One fit's m and plain size, from a k held between its floor and its ceiling as in a world, for each (item, store) of `order`."""
    m = {(x["item"], x["store"]): np.exp(x["log_expected_demand"][-1]) for d in departments.values() for x in d["window_levels"]}
    size = {(x["item"], x["store"]): plain_size(np.clip(np.exp(x["log_k"][0]), fit.K_MIN, fit.K_MAX), expit(x["logit_pi"][0]) if "logit_pi" in x else 0.0)
            for d in departments.values() for x in d["item_stores"]}
    return np.array([(m[x], size[x]) for x in order]).T


def groups(m, fresh) -> dict:
    return {"perishable, under 2 units a day": fresh & (m < SLOW), "perishable, 2 units a day or more": fresh & (m >= SLOW), "not perishable": ~fresh}


def trigger(ratio, m, value, fresh, item) -> dict:
    """D-0445, point 3. Only the first group fires it."""
    n, far = lambda mine: {"items": len(set(item[mine]))}, ratio >= RATIO

    def shares(mine, among, **kinds):
        """Of the item-stores `among`. by_kind: what must not be a few items, or fit.published closes the shares."""
        return {**n(among), "share_of_item_stores": mine.sum() / among.sum(), "share_of_expected_sales_value_at_list": value[mine].sum() / value[among].sum(),
                "by_kind": {"in_it": n(mine), "outside_it": n(among & ~mine), **kinds}}

    slow, fast, dry = ((name, mine & far) for name, mine in groups(m, fresh).items())
    # one less the two shares of perishables is that of the perishables below 1.10
    out = {slow[0]: shares(slow[1], fresh), fast[0]: shares(fast[1], fresh, perishable_with_a_smaller_ratio=n(fresh & ~far)), dry[0]: shares(dry[1], ~fresh)}
    passes = lambda name: any(out[name][share] > limit for share, limit in MORE_THAN.items())
    return {"ratio_of_c_1.10_or_more": out, "more_than": MORE_THAN,
            "trigger": {"fires": passes(slow[0]), "the_faster_perishables_pass_a_limit_by_themselves": passes(fast[0]), "more_of_them_sell_2_units_a_day_or_more_than_less": bool(fast[1].sum() > slow[1].sum())}}


def sizes(fitted: dict, estimates: dict) -> dict:
    rows, sku = fitted["item_stores"], {x["item"]: x for x in fitted["skus"]}
    k, item, price = (np.array([of(x) for x in rows]) for of in (lambda x: x["k"], lambda x: x["item"], lambda x: x["list_price_cents"][-1]))
    dept, shelf = (np.array([sku[i][name] for i in item]) for name in ("dept", "shelf_class"))
    (m, size), (m_kept, size_kept) = (of_fit(estimates[kind], [(x["item"], x["store"]) for x in rows]) for kind in FITS.values())
    of = lambda x, mine=slice(None): fit.summary(x[mine], len(set(item[mine])))
    table = lambda x: {**of(x), "by_dept": {d: of(x, dept == d) for d in sorted(set(dept))}, "by_class": {c: of(x, shelf == c) for c in CLASSES}}
    by_units = lambda x: {"by_units_a_day": {name: of(x, (m >= lo) & (m < hi)) for name, (lo, hi) in UNITS.items()}}
    fresh, ratio = shelf != "non_perishable", np.sqrt(1 / m_kept + 1 / size_kept) / np.sqrt(1 / m + 1 / size)
    apart = lambda x: {**of(x), "by_group": {name: of(x, mine) for name, mine in groups(m, fresh).items()}}
    return {"k": table(k), "plain_size": {name: table(x) | by_units(x) for name, x in zip(FITS, (size, size_kept), strict=True)},
            "ratio_of_c": apart(ratio), "ratio_of_the_means": apart(m_kept / m), **trigger(ratio, m, price * m, fresh, item)}


def main(argv) -> None:
    p = argparse.ArgumentParser(prog="python -m analysis.fitted_dispersions", description="How large the fitted dispersions are, in both fits.")
    p.add_argument("fit", type=Path, help="the run folder of fit.py")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    code, files = fit.code_version(), {name: a.fit / "blobs" / f"{name}.json" for name in ("parameters", "estimates")}
    sha256, (table, estimates) = {f"{name}_sha256": fit.sha256(f) for name, f in files.items()}, (json.loads(f.read_text()) for f in files.values())
    fit.refuse_stale_files(table["data_origin"])
    fitted = table["fitted"]
    Path(out, "blobs").mkdir()
    fit.write_records(out, {"metrics": {"item_stores": len(fitted["item_stores"])}, "data_origin": table["data_origin"], "code": code,
                            "fit": fit.shown(a.fit), **sha256, "specification": fitted["specification"], **sizes(fitted, estimates)})


if __name__ == "__main__":
    main(sys.argv[1:])
