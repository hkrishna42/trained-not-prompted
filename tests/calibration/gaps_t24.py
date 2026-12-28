"""Makes and fits a simulated set whose series have many gaps without a sale, at random or where the price is low (T2.4; D-0477, event 4376).
Not a test module: pytest does not collect it.

    ./h run exec ... -- uv run --locked --no-editable python -m tests.calibration.gaps_t24 <set>

The two sets stand in gap_sets_t24.json beside this file. True values, prices, the sales outside the gaps, and the number and length of the
gaps are the same in both. Only the days on which the gaps begin differ. The number is the smallest at which the frozen rule for suspect
days flags the share of listed days that the file asks for in both sets. It is counted before any fit is made, so each run makes the gaps of
both sets and fits one. A set is written to a temporary folder and not kept.
$HARNESS_RUN_DIR gets what a recovery run leaves there: result.json, true_values.json with the files' hashes, and blobs/fit/.
tests/calibration/sizes_t24.py compares them. Nothing is set by it.
"""
import argparse
import json
import os
import tempfile
from pathlib import Path

import numpy as np

from analysis.calibration import fit, m5, rules, simulate

SETS = Path(__file__).with_name("gap_sets_t24.json")


def load() -> tuple[dict, dict]:
    """The file, and the set that both sets are made from."""
    config = json.loads(SETS.read_text())
    return config, simulate.load_set(config["like"]) | config["changes"]


def next_gap(gap, listed, wanted, length: int, u: float) -> int | None:
    """The first day, counted from 0, of one more gap in a series: a listed day from which the gap ends before the last day of sales and
    meets no earlier one. It is drawn with u among the wanted days, or among all if none of these is left. None: no day has room for it."""
    n, taken = max(len(gap) - length, 0), np.concatenate([[0], np.cumsum(gap)])
    room = listed[:n] & (taken[length:length + n] == taken[:n])
    for days in (np.flatnonzero(room & wanted[:n]), np.flatnonzero(room)):  # the second is D-0477's rule for the gaps left over
        if len(days):
            return int(days[int(u * len(days))])
    return None


def flagged(files: m5.Files, stockouts: list[dict]) -> dict:
    """The share of a fit's listed days that the frozen rule flags, as the fit itself counts them, and how many of these lie in a gap."""
    split, win = m5.split_stores(files.states), m5.windows(files.T)
    p, last = fit.panel_of(files, fit.choose(files, split, win), split["train_dev"], win["last_dev_day"], "count"), win["last_dev_day"]
    y, listed, gap = p.y.reshape(-1, last), (p.cents > 0).reshape(-1, last), np.zeros(p.y.shape, dtype=bool)
    item, store = ({x: k for k, x in enumerate(names)} for names in (p.items, p.stores))
    for x in stockouts:
        if x["item"] in item and x["store"] in store:
            gap[item[x["item"]], store[x["store"]]][x["first_day"] - 1:x["first_day"] - 1 + x["days"]] = True
    suspect = rules.suspect_days(y, listed, rules.mean_listed(y, listed))
    return {"share_of_listed_days_flagged": float(suspect.sum() / listed.sum()), "share_of_these_in_a_gap": float((suspect & gap.reshape(y.shape)).sum() / max(suspect.sum(), 1))}


def leaning(gap, listed, low, stockouts: list[dict]) -> dict:
    """How strongly the gaps of a set lean on low prices, over all its series (event 4367, 2c)."""
    return {"gaps": len(stockouts), "share_that_begin_at_a_low_price": float(np.mean([x["at_a_low_price"] for x in stockouts])),
            "share_of_gap_days_with_a_low_price": float(low[gap].mean()), "share_of_low_price_days_in_a_gap": float(gap[low].mean()),
            "share_of_series_with_more_than_half_of_the_days_in_gaps": float((2 * gap.sum(axis=-1) > listed.sum(axis=-1)).mean())}


def write(config: dict, s: dict, name: str, folder) -> tuple[dict, dict]:
    """Writes the set to `folder`. Gives its note, as simulate.generate does, and what was counted on the way."""
    folder, sets = Path(folder), config["sets"]
    once = simulate.generate("one stockout in each series, for its length", s | {"stockout_share": 1.0, "stockout_runs": 1}, folder)["truth"]["stockouts"]
    note = simulate.generate("no gap yet", s | {"stockout_share": 0.0, "stockout_runs": 0}, folder)
    files = m5.Files(folder, simulated=True)
    items, stores = [x["item"] for x in note["truth"]["items"]], [*files.states]
    y, cents = (read(items, stores, 1, files.T, "the gaps") for read in (files.sales, files.prices))
    low, listed = (x[:, :, files.calendar.week[:files.T]] for x in ((cents > 0) & (cents < rules.reference_price(cents)), cents > 0))
    length = np.array([x["days"] for x in once]).reshape(len(items), len(stores))
    gaps, stockouts = {x: np.zeros(y.shape, dtype=bool) for x in sets}, {x: [] for x in sets}

    def share(x: str) -> float:
        """As if the files held the sales with these gaps."""
        sold = np.where(gaps[x], 0, y)
        files.sales = lambda i, t, first, last, _: sold[np.ix_([items.index(k) for k in i], [stores.index(k) for k in t])][:, :, first - 1:last]
        return flagged(files, stockouts[x])["share_of_listed_days_flagged"]

    rng, tried = np.random.default_rng(np.random.SeedSequence([s["seed"], 4])), []  # the frozen generator has the streams 0 to 3
    while not tried or min(tried[-1].values()) < config["share_of_listed_days_flagged"]:
        u, before = rng.random(length.shape), sum(map(len, stockouts.values()))
        for x, how in sets.items():
            for at in np.ndindex(length.shape):
                first = next_gap(gaps[x][at], listed[at], low[at] if how["at_low_prices"] else listed[at], length[at], u[at])
                if first is not None:
                    gaps[x][at][first:first + length[at]] = True
                    stockouts[x].append({"item": items[at[0]], "store": stores[at[1]], "first_day": first + 1, "days": int(length[at]), "at_a_low_price": bool(low[at][first])})
        if sum(map(len, stockouts.values())) == before:
            raise ValueError("no series has room for another gap, and the share of flagged days is not reached")
        tried.append({x: share(x) for x in sets})

    head, *lines = (folder / m5.SALES).read_text().splitlines()
    sold = np.where(gaps[name], 0, y).reshape(-1, files.T).tolist()
    (folder / m5.SALES).write_text("\n".join([head, *(",".join([*line.split(",", 6)[:6], *map(str, row)]) for line, row in zip(lines, sold, strict=True))]) + "\n")
    note |= {"name": name, "set": s | {"gaps_per_series": len(tried), **sets[name]}}
    note["truth"]["stockouts"], note["files"][m5.SALES] = stockouts[name], simulate.sha256(folder / m5.SALES)
    (folder / m5.NOTE).write_text(json.dumps(note, indent=1) + "\n")
    return note, {"gaps_per_series": len(tried), "placed": leaning(gaps[name], listed, low, stockouts[name]), **flagged(m5.Files(folder, simulated=True), stockouts[name]),
                  "share_of_listed_days_flagged_by_gaps_per_series": tried}


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="Make and fit a simulated set with many gaps.")
    p.add_argument("set", choices=json.loads(SETS.read_text())["sets"])
    p.add_argument("--jobs", type=int, choices=range(1, 5), default=2, help="processes")
    a = p.parse_args(argv)
    if not (out := os.environ.get("HARNESS_RUN_DIR")):
        p.error("HARNESS_RUN_DIR is not set: start this with ./h run exec")
    out, code, (config, s) = Path(out), fit.code_version(), load()
    with tempfile.TemporaryDirectory() as folder:
        note, counted = write(config, s, a.set, folder)
        fit.run(folder, fit.OPERATING, out / "blobs" / "fit", simulated=True, jobs=a.jobs)
    selected = json.loads((out / "blobs" / "fit" / "result.json").read_text())["selected"]["spec"]
    fit.write(out / "true_values.json", note)
    fit.write(out / "result.json", {"metrics": {"gaps": counted["placed"]["gaps"], "gaps_per_series": counted["gaps_per_series"]}, "data_origin": fit.ORIGIN[True], "set": a.set, "seed": s["seed"], "code": code,
                                    "sets_sha256": fit.sha256(SETS), "selected_specification": selected, **counted})


if __name__ == "__main__":
    main()
