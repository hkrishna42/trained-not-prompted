"""Deliberate breaks for T2.3e (test-engineer): the opening position and the capacity are at most Q_max cases
(env_spec 1.4.0 section 8, steps 5 and 6; D-0361). Not a test module: pytest does not collect it. Run from the
repository root, under ./h run exec:

    uv run --locked --no-editable python tests/sim/breaks_t23e.py

FIXED is a trial of the rule in a copy of src/storegym. It is here only to show that the tests can pass and to
carry the breaks. It is not storegym's implementation, which sim-engineer writes: once that is there, FIXED
goes and the breaks take its text. Each break gets one rule wrong, as an exact text replacement
(breaks_t23b.py's helpers: the copy refuses an edit whose text does not occur exactly once, and every run
checks that storegym imports from the copy), and names the tests that must turn red. Writes breaks.json and
result.json into $HARNESS_RUN_DIR (or the folder given as argv[1]).
"""
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from breaks_t23b import ROOT, _copy, _pytest, _red
from breaks_t23f import CODE, _by_assertion, _git

SELECT = ["tests/sim/test_qmax.py", "tests/sim/test_stock.py"]
E = "env.py"
RECEIPTS = """        for j in range(int(tr.J.max()), 0, -1):  # the cohort received on day -j has age j
            units = np.minimum(np.where(tr.J >= j, _cases(pre[W - j], tr.pack), 0.0), left)
            self._oh[:, min(j, b.A - 1)] += units
            left -= units
"""
TABLE = "        self._ordered = np.zeros((W + T, N))  # units ordered per day, row r = day r - W\n"
ORDER = "            self._ordered[W - k] = units\n"
ORDERS = f"""        for k in range(int(tr.L.max()), 0, -1):  # one order on each of days -L..-1
            units = np.minimum(np.where(tr.L >= k, _cases(pre[W - k], tr.pack), 0.0), left)
{ORDER}            left -= units
"""
FIXED = [
    (E, """        for j in range(1, int(tr.J.max()) + 1):  # the cohort received on day -j has age j
            self._oh[:, min(j, b.A - 1)] += np.where(tr.J >= j, _cases(pre[W - j], tr.pack), 0.0)
""", "        most = b.q_max * tr.pack.astype(np.float64)\n        left = most.copy()\n" + RECEIPTS),
    (E, """        for k in range(1, int(tr.L.max()) + 1):  # one order on each of days -1..-L
            self._ordered[W - k] = np.where(tr.L >= k, _cases(pre[W - k], tr.pack), 0.0)
""", ORDERS),
    (E, "        self._cap = np.maximum.reduce([", "        self._cap = np.minimum(most, np.maximum.reduce(["),
    (E, "self._i0 + self._ordered[:W].sum(axis=0)])", "self._i0 + self._ordered[:W].sum(axis=0)]))")]

Q = "tests/sim/test_qmax.py::test_"
HAND = Q + "the_opening_position_by_hand"
EXACT, ONE, FAR, SHELF = (f"{HAND}[{case}]" for case in (
    "exactly Q_max cases, so unchanged", "one case over, which the order of day -1 loses",
    "far over at 7 days, with a whole shelf and no newest orders", "a shelf that is over by itself, so its newest receipt is cut"))
SHIFT = Q + "a_demand_shift_that_lifts_capacity_past_64_cases_loads_with_64"
FAMILY = Q + "every_family_keeps_the_bound_sealed_worlds_included"
EMPTY = Q + "from_an_empty_position_the_capacity_and_not_q_max_ends_the_order"
WITHIN = Q + "a_sku_within_q_max_cases_comes_out_as_if_there_were_no_bound"
INITIAL = "tests/sim/test_stock.py::test_initial_state"
MOST = "most = b.q_max * tr.pack"
BREAKS = [  # (name, [(file, old, new)], tests that must turn red)
    ("capacity-not-bounded", [(E, "np.minimum(most, ", "np.minimum(np.inf, ")], [SHIFT, FAMILY, EMPTY, INITIAL]),
    ("opening-not-cut", [(E, "left = most.copy()", "left = np.full(N, np.inf)")], [ONE, FAR, SHELF, FAMILY, INITIAL]),
    ("orders-before-receipts", [(E, RECEIPTS + TABLE + ORDERS, TABLE + ORDERS + RECEIPTS)], [ONE, FAR, SHELF, INITIAL]),
    ("youngest-receipt-first", [(E, "range(int(tr.J.max()), 0, -1)", "range(1, int(tr.J.max()) + 1)")], [SHELF, INITIAL]),
    ("newest-order-first", [(E, "range(int(tr.L.max()), 0, -1)", "range(1, int(tr.L.max()) + 1)")], [FAR, INITIAL]),
    ("order-over-the-bound-dropped-whole",
     [(E, ORDER, "            units = np.where(units == _cases(pre[W - k], tr.pack), units, 0.0)\n" + ORDER)], [ONE, FAR, INITIAL]),
    ("one-case-short", [(E, MOST, "most = (b.q_max - 1) * tr.pack")], [EXACT, ONE, FAR, SHELF, SHIFT, FAMILY, INITIAL]),
    ("one-pack-for-all-skus", [(E, MOST, "most = b.q_max * np.full(N, tr.pack.min())")], [WITHIN, INITIAL]),
    ("history-cut-too",
     [(E, ORDER, ORDER + '            self._hist["sales"][W - k] = np.where(tr.L >= k, np.minimum(pre[W - k], units), pre[W - k])\n')], [WITHIN]),
    ("sealed-worlds-not-bounded", [(E, MOST, 'most = (b.q_max if self._world.raw["family"] in ("train", "dev", "small") else np.inf) * tr.pack')],
     [FAMILY + f"[{c}]" for c in ("test-official-test", "shift-official-shift", "variant-official-shift")]),
    ("world-switch-not-bounded", [(E, MOST, 'most = (np.inf if options and "world" in options else b.q_max) * tr.pack')], [SHIFT]),
]


def main():
    out = Path(os.environ.get("HARNESS_RUN_DIR") or sys.argv[1])
    work = Path(tempfile.mkdtemp(prefix="breaks_t23e_"))
    today, base = _pytest(_copy(work, "today", []), SELECT), _pytest(_copy(work, "fixed", FIXED), SELECT)
    res = []
    for name, edits, tests in BREAKS:
        r = _pytest(_copy(work, name, FIXED + edits), SELECT)
        res.append({"name": name, "must_turn_red": tests, "named_not_red": [t for t in tests if not _red(r["failed"], t)],
                    "by_assertion": all(map(_by_assertion, r["messages"].values())), **r})
        print(json.dumps(res[-1]), flush=True)
    status = _git("status", "--porcelain", "--", *[p for p in CODE if (ROOT / p).exists()])
    new = [c for c in today["failed"] if c not in base["failed"]]
    metrics = {"commit": _git("rev-parse", "HEAD"), "src_tree": _git("rev-parse", "HEAD:src"),
               "tests_sim_tree": _git("rev-parse", "HEAD:tests/sim"), "code_status": status.splitlines(),
               "today_failed": today["failed"], "today_summary": today["summary"],
               "fixed_failed": base["failed"], "fixed_summary": base["summary"],
               "breaks": len(res), "caught": sum(not x["named_not_red"] and x["by_assertion"] for x in res),
               "named_not_red": {x["name"]: x["named_not_red"] for x in res if x["named_not_red"]},
               "red_today_and_by_no_break": [c for c in new if not any(c in x["failed"] for x in res)],
               "red_by_break": {x["name"]: x["failed"] for x in res}}
    (out / "breaks.json").write_text(json.dumps([{"base": "today", **today}, {"base": "fixed", **base}] + res, indent=1) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()
