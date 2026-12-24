"""Deliberate breaks for T2.3d's tests, tests/sim/test_s8_regime.py (test-engineer). Not a test module:
pytest does not collect it. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python tests/sim/breaks_t23d.py

Each break hides the constrained regime from the observation, or shows a world's regime wrongly, by
exact text replacements in a copy of the checkout's src/storegym. The whole of tests/sim runs against
each copy and against an unchanged copy (the base), with T2.3b's helpers (breaks_t23b.py: the copy
refuses an edit whose text does not occur exactly once, and every run checks that storegym imports from
the copy). A break is caught when every T2.3d case it names passes on the base and fails on the break.
breaks.json records, per break, named_red, named_not_red, extra_red (other cases of tests/sim the
break turns red, which shows what the older tests already catch) and each red case's message.
Writes breaks.json and result.json into $HARNESS_RUN_DIR (or the folder given as argv[1]).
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

SELECT = ["tests/sim"]
NEW = "tests/sim/test_s8_regime.py::test_"
EVERY, OFFICIAL, RESETS = (NEW + "every_observation_of_every_episode_shows_the_constrained_regime",
                           NEW + "the_constrained_regime_shows_on_every_day_at_official_shapes",
                           NEW + "the_regime_shown_follows_the_world_across_resets")
ALL = [EVERY, OFFICIAL, RESETS]
E, WD, AC = "env.py", "world.py", "access.py"
SHOWN = 'np.array([float(b.regime == "constrained")])'
FIXED = "obs = {key: v.copy() for key, v in fixed.items()}"


def hide(when):
    """observe() shows 0 for the regime on the days where `when` is false."""
    return [(E, FIXED, f'obs = {{key: v * ({when}) if key == "pricing_regime" else v.copy() for key, v in fixed.items()}}')]


VIEW = 'dict(obs, pricing_regime=0.0 * obs["pricing_regime"])'
BREAKS = [  # (name, [(file, old, new)], T2.3d cases it must turn red)
    ("regime-never-shown", [(E, SHOWN, "np.array([0.0])")], ALL),
    ("regime-not-loaded", [(WD, 'regime=w["pricing_regime"]', 'regime="free"')], ALL),
    ("regime-shown-only-at-reset", hide("t == 0"), ALL),
    ("regime-hidden-on-saturdays", hide("day.weekday() != 5"), ALL),
    ("regime-hidden-at-o_T", hide("t < b.T"), ALL),
    ("regime-kept-from-the-first-world", [(E, "self._fixed = book_fields(b)",
      'self._fixed = {**book_fields(b), **{k: v for k, v in getattr(self, "_fixed", {}).items() if k == "pricing_regime"}}')],
     [RESETS]),
    ("regime-always-constrained", [(E, SHOWN, "np.array([1.0])")], [RESETS]),
    ("view-hides-regime", [(AC, "return env.reset(seed=seed, options=options)",
                            f"obs, info = env.reset(seed=seed, options=options)\n            return {VIEW}, info"),
                           (AC, "return obs, (reward if train else None), terminated, truncated, info",
                            f"return {VIEW}, (reward if train else None), terminated, truncated, info")], ALL),
]


def main():
    out = Path(os.environ.get("HARNESS_RUN_DIR") or sys.argv[1])
    work = Path(tempfile.mkdtemp(prefix="breaks_t23d_"))
    base = _pytest(_copy(work, "base", []), SELECT)
    print(json.dumps({"base": "checkout", **base}), flush=True)

    def one(spec):
        name, edits, tests = spec
        r = _pytest(_copy(work, name, edits), SELECT)
        caught = all(not _red(base["failed"], t) for t in tests) and all(_red(r["failed"], t) for t in tests)
        new_red = [f for f in r["failed"] if f not in base["failed"]]
        return {"name": name, "must_turn_red": tests, "caught": caught,
                "named_red": [t for t in tests if _red(new_red, t)],
                "named_not_red": [t for t in tests if not _red(new_red, t)],
                "extra_red": [f for f in new_red if not any(_is(f, t) for t in tests)], **r}

    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, BREAKS))
    for x in res:
        print(json.dumps(x), flush=True)
    collected = subprocess.run([sys.executable, "-m", "pytest", "-q", "--collect-only", "-p", "no:cacheprovider",
                                NEW.split("::")[0]], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    cases = [x for x in collected.splitlines() if "::" in x]
    shown = {c for x in res for c in cases if any(_is(c, t) for t in x["named_red"])}
    metrics = {"base_failed": base["failed"], "base_summary": base["summary"],
               "new_cases": cases, "new_cases_failing_on_base": [c for c in cases if c in base["failed"]],
               "breaks": len(res), "caught": sum(x["caught"] for x in res),
               "not_caught": [x["name"] for x in res if not x["caught"]],
               "new_cases_shown_by_no_break": [c for c in cases if c not in shown],
               "named_not_red": {x["name"]: x["named_not_red"] for x in res if x["named_not_red"]},
               "extra_red": {x["name"]: x["extra_red"] for x in res},
               "caught_by_no_older_test": [x["name"] for x in res if not x["extra_red"]]}
    (out / "breaks.json").write_text(json.dumps([{"base": "checkout", **base}] + res, indent=1) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()
