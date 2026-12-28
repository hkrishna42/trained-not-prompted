"""Deliberate breaks of storegym for T2.3a (test-engineer): env_spec 1.3.6 section 16 item 19, and the
breaks that show T2.3a's new tests (test_qmax.py, test_regime_rule.py) catching what they are for. Not a
test module: pytest does not collect it. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python tests/sim/breaks_t23a.py

Item 19: "Breaking the simulator on purpose turns at least one test red: selling a spoiled unit, skipping
holding cost, delivering a day early, valuing leftover stock at zero, ignoring the lift cap, drawing r for
an edge SKU." Each is applied to the checkout's storegym (base `today`) in one or more ways (ITEM19).

Drawing r is the world generator's (5.2 step 4, section 13; T2.6, not built). storegym receives resolved
worlds (D-0109), whose elasticity already carries r, and its part is the loader's refusal of an edge or
wrong-sign SKU with r other than 1. So that break is applied to the loader, as T2.3b's driver does. The
generator's own draw is broken by T2.6 (D-0188).

Delivering a day early has two forms. At a lead time of 2 days or more the order of day t - L + 1 arrives
on day t (arrival-a-day-early). At L = 1, every class's default (D-0116), a day early is the same day: the
order is on the shelf before that day's demand (same-day-delivery-at-lead-time-1; prof-or T2.3a r1).

Bases, copies of src/storegym:
  today            the checkout's storegym, unchanged. test_qmax.py fails on it (no P07 check yet).
  fixed            today's plus a P07 check in reset (QCHECK). It is here only to show that test_qmax.py can
                   pass, that the rest of tests/sim passes with such a check (simkit's Q_KIT), and to carry
                   the Q_max breaks. It is not storegym's implementation, which T2.3e writes.
  fixed-as-marked  fixed, with test_qmax.py's xfail(strict=True) markers in force: its 12 cases must fail,
                   as XPASS(strict), and nothing else. That shows the markers fail once a refusal lands.
Every other run passes --runxfail, so test_qmax.py's cases count as they are (D-0188). Edits are exact text
replacements; the copy refuses one whose text does not occur exactly once, and every run checks that
storegym imports from the copy (breaks_t23b.py's helpers). lead-time-shift-ignored took world.py's new text
with T2.6c, as breaks_t23b.py says. Every run is the whole of tests/sim, so
breaks.json shows every case a break turns red, with its failure message.

A break is caught when at least one case passes on its base and fails on the break. For item 19 the
acceptance asks for a T2.2 test: t22_red lists the red cases T2.2 wrote (_t22). Each break also
names the tests expected to catch it (the expected outcome, docs/review_responses/T2.3a-round2-expected.md);
named_red and named_not_red say whether they did, extra_red what else turned red. result.json's
new_cases_shown_by_no_break lists every case of T2.3a's files (NEW_FILES) that no break naming it turns red
(prof-or T2.3b r1's coverage rule); it should be empty. Writes breaks.json and result.json into
$HARNESS_RUN_DIR (or the folder given as argv[1]), with the commit and src tree they ran on, and
code_status: `git status --porcelain` over the code paths and tests/ only, since the run's own results
folder is always untracked while it runs (prof-or T2.3a r1 minor).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from breaks_t23b import ROOT, _copy, _is, _pytest, _red

SELECT = ["--runxfail", "tests/sim"]  # test_qmax.py's cases as they are, not as xfail (D-0188)
MARKED = ["tests/sim"]                # with the markers in force
CODE = ("src", "tests", "experiments", "analysis", "configs", "scripts", "pyproject.toml", "uv.lock")  # policy.json's, and tests/
E, WD = "env.py", "world.py"
T22_FILES = ("test_accounting.py", "test_api.py", "test_assign.py", "test_bounds.py", "test_demand.py",
             "test_no_peek.py", "test_params.py", "test_seal.py", "test_shift.py", "test_stock.py",
             "test_text_wrapper.py")  # written by T2.2 (commit 2c92834), except test_text_wrapper.py's test_summary_*


def _t22(case):
    """A case T2.2 wrote: in T2.2's files, and not one of the summary tests T2.3b added to test_text_wrapper.py."""
    file, test = case.split("::", 1)
    file = file.rsplit("/", 1)[-1]
    return file in T22_FILES and not (file == "test_text_wrapper.py" and test.startswith("test_summary_"))


NEW_FILES = ("tests/sim/test_qmax.py", "tests/sim/test_regime_rule.py", "tests/sim/test_shelf_life.py")
ST, AC, DM, LD = ("tests/sim/test_stock.py::test_", "tests/sim/test_accounting.py::test_",
                  "tests/sim/test_demand.py::test_", "tests/sim/test_loader.py::test_loader_refuses")
SHELF = "tests/sim/test_shelf_life.py::test_a_two_day_item_is_written_off_on_its_second_day_and_never_sold_after"
QM, RR = "tests/sim/test_qmax.py::test_", "tests/sim/test_regime_rule.py::test_"

QCHECK = ("        if np.any(np.ceil(self._cap / tr.pack) > b.q_max):\n"
          "            self._t = None\n"
          '            raise ValueError("world: ceil(cap_i / pack_i) exceeds Q_max for some SKU (P07)")\n')
REC = "        self._rec = {key: np.zeros((T, N), dtype=bool if key in FLAGS"
FIXED = [(E, REC, QCHECK + REC)]
STEP_RULE = 'np.minimum(b.hi, LIST) if b.regime == "constrained" else b.hi)\n        if b.regime == "constrained" and'


def rule(regime):
    return [(E, STEP_RULE, STEP_RULE.replace('b.regime == "constrained"', regime))]


ARRIVE = "units = self._ordered[t + b.W - tr.L, np.arange(b.N)]"
# A day early at L = 1 (prof-or T2.3a r1, blocking): the order placed in step 4 is on the shelf before step 5's
# demand, recorded and paid that day, and not delivered again the next morning. Day 0's arrival, the
# prehistory's order of day -1, is left as it is.
SAME_DAY = [(E, "        self._oh[:, 0] += units\n",
             "        units = np.where((tr.L == 1) & (t > 0), 0.0, units)\n        self._oh[:, 0] += units\n"),
            (E, "        self._ordered[r] = q * tr.pack\n",
             ("        self._ordered[r] = q * tr.pack\n        same = np.where(tr.L == 1, q * tr.pack, 0.0)\n"
              '        self._oh[:, 0] += same\n        self._rec["arrivals"][t] += same\n'))]
REWARD_HOLD = '- money["holding_cost"] - money["order_cost"] - money["lost_sales_penalty"]'
CONSERVED, FIFO, ARRIVALS = ST + "units_are_conserved_every_day_and_over_the_episode", \
    ST + "fifo_picking_spoilage_and_ageing", ST + "arrivals_follow_the_true_lead_time"
TERMS, IDENTITY = AC + "every_cost_term_follows_section_7_at_true_values", \
    AC + "reward_cash_identity_and_profit_link_hold_every_day"

ITEM19 = [  # (break of item 19, name, [(file, old, new)], tests expected to turn red)
    ("selling a spoiled unit", "write-off-a-day-late",  # a unit of age S_true is on hand and sold, then written off
     [(E, "spoiled[rows] = oh[rows, tr.S[rows] - 1]\n        oh[rows, tr.S[rows] - 1] = 0.0",
       "spoiled[rows] = oh[rows, tr.S[rows]]\n        oh[rows, tr.S[rows]] = 0.0")], [FIFO, SHELF]),
    ("selling a spoiled unit", "written-off-units-stay-on-hand",  # charged as spoiled, then sold the next day
     [(E, "        oh[rows, tr.S[rows] - 1] = 0.0\n", "")], [CONSERVED, FIFO, SHELF]),
    ("skipping holding cost", "holding-cost-zero", [(E, '"holding_cost": tr.h * end', '"holding_cost": 0.0 * end')],
     [TERMS, AC + "holding_cost_is_charged_on_end_of_day_stock"]),
    ("skipping holding cost", "holding-cost-not-in-reward",
     [(E, REWARD_HOLD, '- money["order_cost"] - money["lost_sales_penalty"]')], [IDENTITY]),
    ("skipping holding cost", "holding-cost-not-in-cash",
     [(E, '- money["holding_cost"] - money["order_cost"]\n', '- money["order_cost"]\n')], [IDENTITY]),
    ("delivering a day early", "arrival-a-day-early",  # lead times of 2 days or more; at 1 day it would be today's own order
     [(E, ARRIVE, ARRIVE.replace("- tr.L,", "- tr.L + (tr.L > 1),"))],
     [ARRIVALS, ST + "non_perishable_lead_times_one_to_seven_load_and_arrive"]),
    ("delivering a day early", "same-day-delivery-at-lead-time-1", SAME_DAY, [ARRIVALS, CONSERVED]),  # D-0116's default L
    ("delivering a day early", "lead-time-shift-ignored",  # d_L days early: the book lead time drives arrivals
     [(WD, 'L = lead + (shift["value"] if shift["factor"] == "d_L" else 0)', "L = lead + 0")], [ARRIVALS]),
    ("valuing leftover stock at zero", "leftover-worth-zero",
     [(E, '"terminal_adjustment": (1 - tr.v_T) * tr.c * end if', '"terminal_adjustment": tr.c * end if')],
     [TERMS, AC + "leftover_stock_is_worth_its_cost_at_default_v_T"]),
    ("valuing leftover stock at zero", "leftover-worth-zero-in-reward",  # the record's term is right, the reward's is not
     [(E, '- money["terminal_adjustment"]))', "- (tr.c * end if t == b.T - 1 else 0.0)))")], [IDENTITY]),
    ("ignoring the lift cap", "lift-cap-ignored-in-demand",
     [(E, "lift = np.minimum((price / b.p_ref) ** tr.beta, tr.lambda_max)", "lift = (price / b.p_ref) ** tr.beta")],
     [DM + "demand_is_the_inverse_cdf_at_the_hindsight_shocks"]),
    ("ignoring the lift cap", "lift-cap-ignored-in-static-profit",
     [(E, "lift = np.minimum((p / b.p_ref[:, None]) ** tr.beta[:, None], tr.lambda_max)",
       "lift = (p / b.p_ref[:, None]) ** tr.beta[:, None]")],
     [DM + "lift_cap_binds_below_list", DM + "static_profit_follows_its_definition"]),
    ("drawing r for an edge SKU", "edge-r-accepted",
     [(WD, "all(r == 1.0 for x, r in zip(source, draw_r, strict=True) if x in EDGE)", "True")],
     [LD + f"[{s} with r other than 1]" for s in ("edge_inelastic", "edge_elastic", "wrong_sign")]),
    ("drawing r for an edge SKU", "wrong-sign-r-accepted",
     [(WD, 'EDGE = ("edge_inelastic", "edge_elastic", "wrong_sign")', 'EDGE = ("edge_inelastic", "edge_elastic")')],
     [LD + "[wrong_sign with r other than 1]"]),
]
FAMILY = QM + "every_family_is_checked_sealed_worlds_included"
QCEIL = QM + "capacity_is_counted_in_cases_rounded_up"
QPAIR, QSHIFT, QRESET = (QM + "capacity_above_q_max_cases_is_refused_and_at_q_max_it_loads",
                         QM + "a_demand_level_shift_that_lifts_capacity_past_64_cases_is_refused",
                         QM + "a_reset_into_such_a_world_is_refused_and_leaves_no_episode")
RPROP, RRESET = RR + "the_store_enforces_the_rule_its_field_shows", RR + "field_and_rule_agree_across_resets_that_switch_the_world"
NEW = [  # (what it shows, name, base, [(file, old, new)], tests expected to turn red)
    ("P07 check", "qmax-check-uses-floor", "fixed", [(E, "np.ceil(self._cap / tr.pack)", "np.floor(self._cap / tr.pack)")], [QCEIL]),
    ("P07 check", "qmax-check-reads-n_min-only", "fixed",  # the seed-free part of cap_i alone
     [(E, "np.ceil(self._cap / tr.pack)", "np.ceil(tr.n_min * tr.pack / tr.pack)")], [QPAIR, QCEIL, QSHIFT, QRESET, FAMILY]),
    ("P07 check", "qmax-check-skips-sealed-worlds", "fixed",
     [(E, "if np.any(np.ceil(", 'if self._world.raw["family"] in ("train", "dev", "small") and np.any(np.ceil(')],
     [FAMILY + f"[{c}]" for c in ("test-official-test", "shift-official-shift", "variant-official-shift")]),
    ("P07 check", "qmax-check-skips-a-world-switch", "fixed",
     [(E, "if np.any(np.ceil(", 'if not (options and "world" in options) and np.any(np.ceil(')], [QRESET]),
    ("P07 check", "qmax-refusal-leaves-the-episode", "fixed", [(E, "            self._t = None\n", "")], [QRESET]),
    ("regime field and rule", "rule-kept-from-the-first-world", "today",
     [(E, "        self._t = None\n", "        self._t, self._regime0 = None, self._world.book.regime\n")]
     + rule('self._regime0 == "constrained"'), [RRESET]),
    ("regime field and rule", "field-kept-from-the-first-world", "today",  # T2.3d's break, from the rule's side
     [(E, "self._fixed = book_fields(b)",
       'self._fixed = {**book_fields(b), **{k: v for k, v in getattr(self, "_fixed", {}).items() if k == "pricing_regime"}}')],
     [RRESET]),
    ("regime field and rule", "rule-always-free", "today", rule("False"), [RPROP, RRESET]),
    ("regime field and rule", "rule-always-constrained", "today", rule("True"), [RPROP, RRESET]),
]


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def main():
    out = Path(os.environ.get("HARNESS_RUN_DIR") or sys.argv[1])
    work = Path(tempfile.mkdtemp(prefix="breaks_t23a_"))
    bases = {"today": ([], SELECT), "fixed": (FIXED, SELECT), "fixed-as-marked": (FIXED, MARKED)}
    with ThreadPoolExecutor(3) as ex:
        base = dict(zip(bases, ex.map(lambda b: _pytest(_copy(work, f"base-{b}", bases[b][0]), bases[b][1]), bases),
                        strict=True))
    for b, r in base.items():
        print(json.dumps({"base": b, **r}), flush=True)
    specs = [("item 19: " + what, name, "today", edits, tests) for what, name, edits, tests in ITEM19] + NEW

    def one(spec):
        what, name, b, edits, tests = spec
        r = _pytest(_copy(work, name, (FIXED if b == "fixed" else []) + edits), SELECT)
        new_red = [f for f in r["failed"] if f not in base[b]["failed"]]
        return {"name": name, "breaks": what, "base": b, "must_turn_red": tests, "caught": bool(new_red),
                "t22_red": [f for f in new_red if _t22(f)],
                "named_red": [t for t in tests if _red(new_red, t)],
                "named_not_red": [t for t in tests if not _red(new_red, t) or _red(base[b]["failed"], t)],
                "extra_red": [f for f in new_red if not any(_is(f, t) for t in tests)], **r}

    with ThreadPoolExecutor(5) as ex:
        res = list(ex.map(one, specs))
    for x in res:
        print(json.dumps(x), flush=True)
    collected = subprocess.run([sys.executable, "-m", "pytest", "-q", "--collect-only", "-p", "no:cacheprovider", *NEW_FILES],
                               cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    cases = [x for x in collected if "::" in x]
    shown = {c for x in res for c in cases if any(_is(c, t) for t in x["named_red"])
             and c in x["failed"] and c not in base[x["base"]]["failed"]}
    i19, later = res[:len(ITEM19)], res[len(ITEM19):]
    status = _git("status", "--porcelain", "--", *[p for p in CODE if (ROOT / p).exists()])
    metrics = {"commit": _git("rev-parse", "HEAD"), "src_tree": _git("rev-parse", "HEAD:src"),
               "tests_sim_tree": _git("rev-parse", "HEAD:tests/sim"), "code_status": status.splitlines(),
               "base_today_failed": base["today"]["failed"], "base_today_summary": base["today"]["summary"],
               "base_fixed_failed": base["fixed"]["failed"], "base_fixed_summary": base["fixed"]["summary"],
               "base_fixed_as_marked_failed": base["fixed-as-marked"]["failed"],
               "base_fixed_as_marked_summary": base["fixed-as-marked"]["summary"],
               "marked_fail_exactly_test_qmax_once_fixed":
                   base["fixed-as-marked"]["failed"] == sorted(c for c in base["today"]["failed"] if "test_qmax.py" in c),
               "item19_breaks": len(i19), "item19_caught": sum(x["caught"] for x in i19),
               "item19_caught_by_a_t22_test": sum(bool(x["t22_red"]) for x in i19),
               "item19_by_break": {x["name"]: {"breaks": x["breaks"][9:], "caught": x["caught"], "t22_red": x["t22_red"],
                                               "red": [f for f in x["failed"] if f not in base["today"]["failed"]]}
                                   for x in i19},
               "breaks": len(res), "caught": sum(x["caught"] for x in res),
               "not_caught": [x["name"] for x in res if not x["caught"]],
               "named_not_red": {x["name"]: x["named_not_red"] for x in res if x["named_not_red"]},
               "new_cases": cases, "new_cases_failing_on_today": [c for c in cases if c in base["today"]["failed"]],
               "new_cases_shown_by_no_break": [c for c in cases if c not in shown],
               "new_breaks_caught_by_no_older_test": [x["name"] for x in later
                                                      if not any(f.split("::")[0] not in NEW_FILES for f in x["extra_red"])]}
    (out / "breaks.json").write_text(json.dumps([{"base": b, **r} for b, r in base.items()] + res, indent=1) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()
