"""T2.10a, scratch: does the repaired count give what was expected of it (T2.10a-expected.md, 16)? Two runs of
analysis.realism.rates --development 10 on the same seeds are compared, cell by cell. Simulated sales only; no figure here is a rate.

  python again.py <run folder before> <run folder after>       under ./h run exec with both runs among its --inputs
"""
import csv
import json
import os
import shutil
import statistics
import sys
from pathlib import Path

before, after = (Path(p) for p in sys.argv[1:3])
out = Path(os.environ["HARNESS_RUN_DIR"])
THERE, LINKED = "a difference is there", "weeks hang together"


def table(run, name):
    with open(run / "tables" / f"{name}.csv") as f:
        return list(csv.DictReader(f))


def by_look(run):
    keys = ("kind", "seed", "simulator", "values", "fault")
    return {tuple(r[k] for k in keys): {k: v for k, v in r.items() if k not in keys} for r in table(run, "verdicts")}


old, new = by_look(before), by_look(after)
assert old.keys() == new.keys(), "the two runs do not have the same sets and simulators"
word = lambda cell: cell.split("; ")[0]
cells = [(look, row) for look in old for row in old[look] if old[look][row] or new[look].get(row)]
changed = [f"{', '.join(look)} | {row}: {old[look][row]!r} -> {word(new[look].get(row, ''))!r}" for look, row in cells if word(old[look][row]) != word(new[look].get(row, ""))]

sizes_old, sizes_new = ({tuple(r[k] for k in ("kind", "seed", "fault", "times", "row")): tuple(r[k] for k in ("size", "difference", "without")) for r in table(run, "sizes")} for run in (before, after))
other_size = [f"{', '.join(k)}: {sizes_old.get(k)} -> {v}" for k, v in sizes_new.items() if sizes_old.get(k) != v] + [f"{k}: gone" for k in sizes_old if k not in sizes_new]

result_of = json.loads((after / "result.json").read_text())
lost = result_of["metrics"]["days_that_the_list_price_takes_away"]
EDGE = ("prices, set at the low edge", "prices, set at the high edge")


def over(values, word_, leave_out=(), comparison=None):
    """(in how many rows of a right simulator this is said, of how many with a result)"""
    mine = [c for look, rows in new.items() if look[2:] == ("right", values, "") for row, c in rows.items()
            if c and c != "no result" and row not in leave_out and (comparison is None or row.startswith(comparison)) and not (word_ == LINKED and row.startswith("prices"))]
    return sum(word_ in c.split("; ")[1:] for c in mine), len(mine)


COMPARISONS = ("daily_sales", "zero_days", "weekdays", "prices", "high_days")
metrics = {"cells": len(cells), "verdicts_that_changed": len(changed), "sizes": len(sizes_new), "sizes_that_changed": len(other_size), "days_that_the_list_price_takes_away": lost}
for name, (count, n), least in (("rows_whose_weeks_hang_together_fitted", over("fitted", LINKED), 28), ("rows_with_a_difference_true_values_without_the_edges", over("true", THERE, EDGE), None)):
    metrics |= {name: count, f"{name}_of": n, f"{name}_departs_from": least or -(-12 * n // 100)}
departures = [name for name, yes in (("a verdict changed", changed), ("a size changed", other_size), ("the list price took a day away", lost),
                                     ("more linked rows than expected", metrics["rows_whose_weeks_hang_together_fitted"] >= metrics["rows_whose_weeks_hang_together_fitted_departs_from"]),
                                     ("more differences than expected", metrics["rows_with_a_difference_true_values_without_the_edges"] >= metrics["rows_with_a_difference_true_values_without_the_edges_departs_from"])) if yes]
shown = {f"a difference is there, {values}": {c: "{} of {}".format(*over(values, THERE, EDGE, c)) for c in COMPARISONS} for values in ("fitted", "true")}
shown |= {"the edge rows": {values: {row: "{} of {}".format(*over(values, THERE, (), row)) for row in EDGE} for values in ("fitted", "true")}, "weeks hang together": {values: {c: "{} of {}".format(*over(values, LINKED, (), c)) for c in COMPARISONS if c != "prices"} for values in ("fitted", "true")}}
own = {}
for kind in ("nb", "zinb", "edges"):
    for g in (4, 5):
        for fault, look, sign in (("too many zero days", "over all days", 1), ("too few zero days", "after the rule", -1)):
            for column, values in (("right_fitted", "fitted"), ("without", "true values")):
                v = [sign * float(r[column]) for r in table(after, "sizes") if (r["kind"], r["row"], r["fault"], r["times"]) == (kind, f"volume group {g}", fault, "the limit") and r[column]]
                own[f"{kind}, volume group {g}, {look}, {values}"] = {"median": statistics.median(v), "from": min(v), "to": max(v), "sets": len(v)}
result = {"metrics": metrics, "departures": departures, "data_origin": "simulated", "note": "Development sets of simulated sales. No figure here is a rate.", "before": before.name, "after": after.name,
          "code_of_the_run_after": result_of["code"], "verdicts_that_changed": changed, "sizes_that_changed": other_size[:200], "shown_by_a_right_simulator": shown,
          "the_right_simulators_own_zero_days_in_limits_simulated_less_recorded": own}
(out / "result.json").write_text(json.dumps(result, indent=1) + "\n")
shutil.copy(__file__, out / "again.py")
print(json.dumps({k: result[k] for k in ("metrics", "departures", "shown_by_a_right_simulator")}, indent=1))
print("own zero days of the right simulator, in limits:")
for k, v in own.items():
    print(f"  {k}: median {v['median']:+.3f}, {v['from']:+.3f} to {v['to']:+.3f}")
for line in (*changed[:40], *other_size[:20]):
    print("  ", line)
