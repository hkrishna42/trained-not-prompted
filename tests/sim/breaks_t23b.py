"""Deliberate breaks for T2.3b's simulator tests (test-engineer). Not a test module: pytest does not
collect it. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python tests/sim/breaks_t23b.py

One base, `today`: a copy of the checkout's src/storegym, unchanged. Until T2.3c a second base, `fixed`,
added D-0157's two rules to it, to carry the item-25 breaks. T2.3c (merged at 3d2c44f) put them in
storegym (K_MIN = 0.01 in world.py, the clip at 1 - 2**-53 in env.py), so T2.3a retargeted the item-25
breaks to that text and dropped `fixed`: every break now applies to `today`. T2.6c moved the loader's rules
into check_world (422be1c), so nine texts of world.py were replaced here by the ones that now do the same;
what each break takes away, and which tests must see it, did not change.
Each break is one or more exact text replacements in a copy of the base. FILES run against the copy
(PYTHONPATH puts it first; the checkout's tests and venv are used, and every run checks that storegym
imports from the copy). A break is caught when every test it names passes on its base and fails on
the break; a name without [...] is a test function and stands for all its cases.

Coverage counts named tests only (prof-or T2.3b r1, second major). A case is shown by a break only if
that break names it (or its function) and turns it red; a case another break turns red as a side effect
does not count. result.json's cases_shown_by_neither lists every collected case that passes on today's
storegym and that no break shows in this sense; it should be empty. breaks.json records, for each
break, named_red (named cases turned red), named_not_red (named cases that stayed green), extra_red
(cases turned red that the break does not name) and the failure message of each red case, so a reader
can see which assertion caught it. Writes breaks.json and result.json into $HARNESS_RUN_DIR (or the
folder given as argv[1]).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = ["tests/sim/test_loader.py", "tests/sim/test_interface.py", "tests/sim/test_shock_tail.py"]
E, WD, AC = "env.py", "world.py", "access.py"
L, I, S = "tests/sim/test_loader.py::", "tests/sim/test_interface.py::", "tests/sim/test_shock_tail.py::"
REFUSES = L + "test_loader_refuses"
W_CHECK = "need(W >= max(L.max(), J.max()),"
SHIFT_RULE = ('and shift["factor"] in list(SHIFT_OK)\n         and _is_num(shift["value"]) and SHIFT_OK[shift["factor"]](shift["value"])')
DRAW = "nbinom.ppf(q, k, k / (k + lam))"

BREAKS = [  # (name, base, [(file, old, new)], tests that must turn red, pytest selection or None for FILES)
    # D-0148 (4): the loader's refusals
    ("H-above-W-accepted", "today", [(WD, 'need(H <= W, "H",', 'need(True, "H",')], [REFUSES + "[H above W]"], None),
    ("W-ignores-lead-time", "today", [(WD, W_CHECK, "need(W >= J.max(),")],
     [REFUSES + "[W below the true lead time]", REFUSES + "[W below the true lead time under d_L]"], None),
    ("W-checks-book-lead-time", "today", [(WD, W_CHECK, 'need(W >= max(max(w["skus"]["lead_time"]), J.max()),')],
     [REFUSES + "[W below the true lead time under d_L]"], None),
    ("W-ignores-J-init", "today", [(WD, W_CHECK, "need(W >= L.max(),")],
     [REFUSES + "[W below J_init]", REFUSES + "[W below J_init of a non-perishable]"], None),
    ("cents-unchecked", "today", [(WD, "np.all(np.abs(a - cents[name]) < 1e-6)", "True")],
     [REFUSES + "[list price not whole cents]", REFUSES + "[unit cost not whole cents]"], None),
    ("range-without-list-accepted", "today", [(WD, "np.all((pr[:, 0] <= LIST) & (LIST <= pr[:, 1]))", "True")],
     [REFUSES + "[price range below list]", REFUSES + "[price range above list]"], None),
    ("edge-r-unchecked", "today", [(WD, "all(r == 1.0 for x, r in zip(source, draw_r, strict=True) if x in EDGE)", "True")],
     [REFUSES + f"[{s} with r other than 1]" for s in ("edge_inelastic", "edge_elastic", "wrong_sign")], None),
    ("wrong-sign-drawn", "today", [(WD, 'EDGE = ("edge_inelastic", "edge_elastic", "wrong_sign")',
                                    'EDGE = ("edge_inelastic", "edge_elastic")')],
     [REFUSES + "[wrong_sign with r other than 1]"], None),
    ("s_b-domain-open", "today", [(WD, '"s_b": lambda v: v > 0', '"s_b": lambda v: True')],
     [REFUSES + "[s_b = 0.0]", REFUSES + "[s_b = -1.0]"], None),
    ("s_D-domain-open", "today", [(WD, '"s_D": lambda v: v > -1', '"s_D": lambda v: True')],
     [REFUSES + "[s_D = -1.0]", REFUSES + "[s_D = -1.5]"], None),
    ("d_L-not-whole", "today", [(WD, '"d_L": lambda v: v == int(v)', '"d_L": lambda v: True')], [REFUSES + "[d_L = 1.5]"], None),
    ("f_S-domain-open", "today", [(WD, '"f_S": lambda v: v > 0', '"f_S": lambda v: True')], [REFUSES + "[f_S = -0.5]"], None),
    ("s_c-domain-open", "today", [(WD, '"s_c": lambda v: v > -1}', '"s_c": lambda v: True}')], [REFUSES + "[s_c = -1.0]"], None),
    ("unknown-factor-accepted", "today",
     [(WD, SHIFT_RULE, 'and _is_num(shift["value"]) and SHIFT_OK.get(shift["factor"], lambda v: True)(shift["value"])')],
     [REFUSES + "[an unknown shift factor]"], None),
    ("not-JSON-native", "today",  # load_world and check_world each ask for JSON (D-0326)
     [(WD, "w = json.loads(_as_json(world))", 'w = __import__("copy").deepcopy(world)'),
      (WD, "    _as_json(world)\n    need(isinstance(world, dict)", "    need(isinstance(world, dict)")],
     [REFUSES + "[a NumPy array]", REFUSES + "[a NumPy integer]"], None),
    ("NaN-slips-through", "today",  # NaN allowed through JSON, and past the range test (NaN compares False)
     [(WD, "json.dumps(world, allow_nan=False)", "json.dumps(world)"),
      (WD, "a.shape == shapes[size] and np.all(np.isfinite(a)) and np.all((a >= lo) & (a <= hi))",
       "a.shape == shapes[size] and np.all(np.isnan(a) | ((a >= lo) & (a <= hi)))")],
     [REFUSES + "[a NaN]"], None),
    ("test-world-with-shift-accepted", "today", [(WD, 'need(family != "test" or not (shift or variants),', "need(True,")],
     [L + "test_loader_refuses_a_family_that_contradicts_the_world[test]"], None),
    ("test-world-with-variant-accepted", "today", [(WD, 'family != "test" or not (shift or variants)', 'family != "test" or not shift')],
     [L + "test_loader_refuses_a_family_that_contradicts_the_world[test]"], None),
    ("shift-world-without-shift-accepted", "today", [(WD, 'need(family != "shift" or shift,', "need(True,")],
     [L + "test_loader_refuses_a_family_that_contradicts_the_world[shift]"], None),
    ("variant-world-without-variant-accepted", "today", [(WD, 'need(family != "variant" or variants,', "need(True,")],
     [L + "test_loader_refuses_a_family_that_contradicts_the_world[shift]"], None),
    # D-0148 (5): the action and the episode's bounds
    ("float-action-accepted", "today", [(E, " or not np.issubdtype(a.dtype, np.integer)", "")],
     [I + "test_a_non_integer_action_is_refused_and_the_day_does_not_advance"], None),
    ("step-after-truncation-unchecked", "today", [(E, "if t is None or t >= b.T:", "if t is None:")],
     [I + "test_step_after_truncation_raises_and_changes_nothing"], None),
    ("step-before-reset-unchecked", "today", [(E, "if t is None or t >= b.T:", "if t is not None and t >= b.T:")],
     [I + "test_step_before_reset_raises_runtime_error"], None),
    # D-0148 (6): the training view's check at step
    ("train-view-unguarded-at-step", "today", [(AC, "            guard(env.world_family)\n            obs, reward", "            obs, reward")],
     [I + "test_a_train_view_never_steps_a_dev_world",
      I + "test_a_train_view_refuses_to_step_once_another_view_has_switched_to_a_dev_world",
      I + "test_a_train_view_never_steps_a_sealed_world"], None),
    # D-0148 (7): the static check's normalisation
    ("no-normalisation", "today", [(AC, 'text = unicodedata.normalize("NFKC", source)', "text = source")],
     [I + "test_static_check_catches_a_lookalike_spelling"], None),
    ("NFC-not-NFKC", "today", [(AC, 'unicodedata.normalize("NFKC", source)', 'unicodedata.normalize("NFC", source)')],
     [I + "test_static_check_catches_a_lookalike_spelling"], None),
    ("substring-match", "today", [(AC, 'rf"(?<!\\w){re.escape(name)}(?!\\w)"', "re.escape(name)")],
     [I + "test_static_check_passes_a_lookalike_of_a_longer_identifier"], None),
    # Item 25 (D-0157), retargeted by T2.3a to T2.3c's text
    ("floor-too-strict", "today", [(WD, "K_MIN = 0.01  #", "K_MIN = 0.010001  #")],
     [L + "test_loader_accepts_dispersion_at_k_min"], None),
    # Added by T2.3a: these cases failed on T2.3b's `today` and so needed no break; since T2.3c they pass,
    # and this break, the floor T2.3c replaced, is what shows them
    ("floor-back-at-1e-12", "today", [(WD, "K_MIN = 0.01  #", "K_MIN = 1e-12  #")],
     [L + "test_loader_refuses_dispersion_below_k_min"], None),
    ("guard-too-wide", "today", [(E, "0.0, 1.0 - 2.0**-53)", "0.0, 1.0 - 1e-12)")],
     [S + "test_the_guard_leaves_every_other_cell_unchanged"], None),
    ("rounding-case-gives-zero", "today",
     [(E, "0.0, 1.0 - 2.0**-53)", "0.0, 1.0)"),
      (E, "return np.where(u <= pi, 0.0, " + DRAW, "return np.where((u <= pi) | (q >= 1.0), 0.0, " + DRAW)],
     [S + "test_zero_inflated_demand_at_the_top_cell_is_finite"], None),
    ("top-shock-is-one", "today", [(E, "dtype=np.int64) + 0.5) / 2.0**52", "dtype=np.int64) + 1.0) / 2.0**52")],
     [S + "test_a_draw_at_k_min_and_lambda_1e4_at_the_top_cell_finishes_with_a_finite_integer"], None),
    ("draw-at-a-millionth-of-k", "today", [(E, DRAW, "nbinom.ppf(q, k * 1e-6, k * 1e-6 / (k * 1e-6 + lam))")],
     [S + "test_a_draw_at_k_min_and_lambda_1e4_at_the_top_cell_finishes_with_a_finite_integer"],
     [S + "test_a_draw_at_k_min_and_lambda_1e4_at_the_top_cell_finishes_with_a_finite_integer"]),
]


def _copy(work, name, edits):
    d = work / name
    shutil.copytree(ROOT / "src", d / "src")
    for file, old, new in edits:
        p = d / "src/storegym" / file
        text = p.read_text()
        if text.count(old) != 1:
            raise SystemExit(f"{name}: the text to replace occurs {text.count(old)} times in {file}: {old!r}")
        p.write_text(text.replace(old, new))
    return d / "src"


def _pytest(src, select):
    env = {**os.environ, "PYTHONPATH": str(src), "COLUMNS": "1000"}  # wide, so no node id is cut short
    where = subprocess.run([sys.executable, "-c", "import storegym; print(storegym.__file__)"], env=env, cwd=ROOT,
                           capture_output=True, text=True, check=True).stdout.strip()
    assert where.startswith(str(src)), (where, src)
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *(select or FILES)],
                       env=env, cwd=ROOT, capture_output=True, text=True, check=False, timeout=1800)
    lines = r.stdout.splitlines()
    messages = dict(sorted((x.split(" ", 1)[1].split(" - ", 1) + [""])[:2]
                           for x in lines if x.startswith(("FAILED ", "ERROR "))))
    return {"exit": r.returncode, "failed": sorted(messages), "messages": messages,
            "summary": lines[-1] if lines else "", "imported_from": where}


def _is(case, test):
    """`test` is a node id, or a function's id standing for all its cases."""
    return case == test or case.startswith(test + "[")


def _red(failed, test):
    return any(_is(f, test) for f in failed)


def main():
    out = Path(os.environ.get("HARNESS_RUN_DIR") or sys.argv[1])
    work = Path(tempfile.mkdtemp(prefix="breaks_t23b_"))
    base_runs = {"today": _pytest(_copy(work, "base-today", []), None)}
    for b, r in base_runs.items():
        print(json.dumps({"base": b, **r}), flush=True)

    def one(spec):
        name, base, edits, tests, select = spec
        r = _pytest(_copy(work, name, edits), select)
        green_on_base = [t for t in tests if not _red(base_runs[base]["failed"], t)]
        caught = len(green_on_base) == len(tests) and all(_red(r["failed"], t) for t in tests)
        return {"name": name, "base": base, "must_turn_red": tests, "caught": caught, **r}

    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, BREAKS))
    collected = subprocess.run([sys.executable, "-m", "pytest", "-q", "--collect-only", "-p", "no:cacheprovider", *FILES],
                               cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    cases = [x for x in collected if "::" in x]
    for x in res:  # what each break turned red, split into what it names and what it does not
        base_failed = base_runs[x["base"]]["failed"]
        new_red = [f for f in x["failed"] if f not in base_failed]
        named = [c for c in cases if any(_is(c, t) for t in x["must_turn_red"]) and c not in base_failed]
        x["named_red"] = [c for c in named if c in new_red]
        x["named_not_red"] = [c for c in named if c not in new_red]
        x["extra_red"] = [f for f in new_red if f not in named]
        print(json.dumps(x), flush=True)
    # Every case must fail on today's storegym, or pass there and be turned red by a break that names it.
    shown = {c for x in res for c in x["named_red"]}
    unshown = [c for c in cases if c not in base_runs["today"]["failed"] and c not in shown]
    metrics = {"base_today_failed": base_runs["today"]["failed"], "base_today_summary": base_runs["today"]["summary"],
               "breaks": len(res), "caught": sum(x["caught"] for x in res),
               "not_caught": [x["name"] for x in res if not x["caught"]],
               "cases": len(cases), "cases_failing_today": len(base_runs["today"]["failed"]),
               "cases_shown_by_a_break_that_names_them": sum(c in shown for c in cases),
               "cases_shown_by_neither": unshown,
               "named_not_red": {x["name"]: x["named_not_red"] for x in res if x["named_not_red"]},
               "extra_red": {x["name"]: x["extra_red"] for x in res if x["extra_red"]}}
    (out / "breaks.json").write_text(json.dumps([{"base": b, **r} for b, r in base_runs.items()] + res, indent=1) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()
