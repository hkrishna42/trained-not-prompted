"""Scratch breaks of T2.7's storegym.text (branch 034db7c, on the predicted merge tree), test-engineer review.
Not a lab file.

Run from the clean copy's root under ./h run exec:  uv run --locked --no-editable python <this> <out_dir>
Each break is exact replacements (each old text must occur exactly once) in a fresh copy of src/;
tests/sim/test_text_wrapper.py runs against it with PYTHONPATH first, after checking that storegym imports
from the copy. A break is caught when at least one test is red; "expected" names the check meant to catch it,
and expected_red says whether one of those is among the red tests. Breaks marked survive=True are ones the
round-trip parity tests cannot see by design (a consistent mislabel in both render and parse_observation).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
OUT = Path(sys.argv[1])
WORK = Path(__file__).resolve().parent / "mutants"
FILE = "tests/sim/test_text_wrapper.py"
T = "text.py"
AGREE = "test_summary_agrees_with_the_record"          # check 1 (both params and the property)
INV = "test_summary_text_ignores_true_cost"            # check 2
CONTENT = "test_summary_text_has_exactly_the_fields"   # check 3
PROP = "test_summary_agrees_with_the_record_on_random_unshifted_worlds"
TIMING = "test_summary_raises_before_truncation"       # check 4
STATIC = "test_summary_code_passes_the_static_check"   # check 5a
REPLAY = "test_summary_is_built_from_the_views"        # check 5b
COUNTS = "test_summary_refuses_counts_other_than_protocol_9_4s"
PARITY = "test_text_round_trips_every_field_every_day"

ROW_R = '" ".join(_num(v) for v in np.asarray(obs[field])[i]) for field, label in HIST]'
ROW_P = 'out[field][i] = [float(v) for v in re.search(rf"^    {label}: (.*)$", block, re.MULTILINE)[1].split()]'

BREAKS = [  # (name, replacements, expected test prefixes, survive)
    ("none (baseline)", [], [], False),
    # values (check 1, and check 3 through the oracle)
    ("revenue-at-float-price-not-integer-cents",
     [(T, 'p = cents[np.arange(len(c)), np.abs(m[..., None] - MULT).argmin(axis=-1)] / 100',
       'p = np.asarray(o0["list_price"], dtype=np.float64) * m')], [AGREE], False),
    ("writeoff-without-disposal", [(T, '"writeoff_cost": (1 + d) * c * z', '"writeoff_cost": c * z')], [AGREE + "[0.08]"], False),
    ("holding-includes-age-0", [(T, 'np.asarray(o["on_hand"])[:, 1:].sum(axis=1))', 'np.asarray(o["on_hand"])[:, 0:].sum(axis=1))')], [AGREE], False),
    ("holding-over-365.25", [(T, 'hr * c / 365.0 * end', 'hr * c / 365.25 * end')], [AGREE], False),
    ("fee-on-sent-not-clipped-order",
     [(T, 'q = np.minimum(np.array([a["order"] for a in self._actions], dtype=np.float64), room)',
       'q = np.array([a["order"] for a in self._actions], dtype=np.float64)')], [AGREE], False),
    ("headroom-ceil-not-floor", [(T, 'room = np.floor(', 'room = np.ceil(')], [AGREE], False),
    ("ip-from-next-morning", [(T, 'ip = stack(before,', 'ip = stack(after,')], [AGREE], False),
    ("day-t-from-o_t-not-o_t+1", [(T, '(stack(after, lambda o, k=k: np.asarray(o[k])[:, -1])', '(stack(before, lambda o, k=k: np.asarray(o[k])[:, -1])')], [AGREE], False),
    ("mean-over-T+1-days", [(T, 'per = {k: v.mean(axis=0) for k, v in per.items()}', 'per = {k: v.sum(axis=0) / (len(v) + 1) for k, v in per.items()}')], [AGREE], False),
    # source (checks 2 and 5)
    ("profit-from-the-reward",
     [(T, 'self._done = bool(out[3])', 'self._done = bool(out[3]); self._rw = getattr(self, "_rw", []) + [float(out[1] or 0.0)]'),
      (T, 'out = {k: float(per[k].sum()) for k in STORE} |', 'out = {k: float(per[k].sum()) for k in STORE} | {"profit": float(np.mean(self._rw[-len(self._actions):]))} |')],
     [INV, REPLAY], False),
    ("touches-episode-record", [(T, 'out = self._view.step(action)', 'out = self._view.step(action); getattr(self._view, "episode_record", None)')], [STATIC], False),
    # timing (check 4)
    ("done-not-cleared-on-reset", [(T, 'self._obs, self._infos, self._actions, self._done = [obs], [info], [], False', 'self._obs, self._infos, self._actions = [obs], [info], []')], [TIMING], False),
    ("no-truncation-check", [(T, 'if not self._done:', 'if False:')], [TIMING], False),
    # counts (D-0169, D-0177)
    ("fallback-days-sums-three", [(T, 'COUNTS[:4]))', 'COUNTS[:3]))')], [AGREE, CONTENT], False),
    ("negative-count-accepted", [(T, 'not isinstance(v, numbers.Integral) or v < 0', 'not isinstance(v, numbers.Integral)')], [COUNTS + "[negative]"], False),
    ("extra-key-accepted", [(T, 'if set(counts) != set(COUNTS) or', 'if not set(COUNTS) <= set(counts) or')], [COUNTS + "[extra]"], False),
    ("fraction-count-accepted", [(T, 'not isinstance(v, numbers.Integral) or v < 0', 'not isinstance(v, numbers.Real) or v < 0')], [COUNTS + "[fraction]"], False),
    # text form (check 3)
    ("soldout-share-one-decimal", [(T, '"soldout_share": "{:.0%}".format', '"soldout_share": "{:.1%}".format')], [CONTENT, PROP], False),
    ("units-two-decimals", [(T, '"units_sold": "{:.1f}".format', '"units_sold": "{:.2f}".format')], [CONTENT, PROP], False),
    ("day-count-printed", [(T, 'lines = [f"{k}: {_cent(v[k])}" for k in STORE] + [""]', 'lines = [f"days: {len(self._actions)}"] + [f"{k}: {_cent(v[k])}" for k in STORE] + [""]')], [CONTENT, PROP], False),
    ("money-truncated-not-rounded", [(T, 's = f"{x:.2f}"', 's = f"{math.floor(x * 100) / 100:.2f}"')], [CONTENT, PROP], False),
    ("sku-fields-out-of-order", [(T, 'SKU = ("units_sold", "units_written_off",', 'SKU = ("units_written_off", "units_sold",')], [CONTENT, PROP], False),
    # observation side (T2.2's parity tests; code unchanged by T2.7)
    ("unit-cost-to-the-dime", [(T, "f\"unit cost {_money(round(float(obs['unit_cost'][i]) * 100))}", "f\"unit cost {_money(round(float(obs['unit_cost'][i]) * 10) * 10)}")], [PARITY], False),
    ("pipeline-label-off-by-one (render and parse)", [(T, '("pipeline", "on order by days since ordered", 1)', '("pipeline", "on order by days since ordered", 0)')], [], True),
    ("history-rows-newest-first (render and parse)", [(T, ROW_R, ROW_R.replace("[i])", "[i][::-1])")), (T, ROW_P, ROW_P.replace(".split()]", ".split()][::-1]"))], [], True),
]


def run(name, reps):
    d = WORK / re.sub(r"[^a-z0-9]+", "-", name.lower())
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(ROOT / "src", d / "src")
    for f, old, new in reps:
        p = d / "src" / "storegym" / f
        t = p.read_text()
        assert t.count(old) == 1, (name, f, old, t.count(old))
        p.write_text(t.replace(old, new))
    env = {**os.environ, "PYTHONPATH": str(d / "src"), "COLUMNS": "1000"}
    where = subprocess.run([sys.executable, "-c", "import storegym; print(storegym.__file__)"], env=env,
                           capture_output=True, text=True, check=True).stdout.strip()
    assert where.startswith(str(d)), (name, where)
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", FILE],
                       env=env, capture_output=True, text=True, check=False)
    failed = sorted(set(re.findall(r"^FAILED \S+::(\S+)", r.stdout, re.M)))
    return {"name": name, "imports_from": where, "summary": r.stdout.strip().splitlines()[-1], "failed": failed,
            "messages": [m[:200] for m in re.findall(r"^FAILED \S+ - (.*)$", r.stdout, re.M)[:4]]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out = []
    for name, reps, expected, survive in BREAKS:
        res = run(name, reps)
        res |= {"expected": expected, "survive_by_design": survive, "caught": bool(res["failed"]),
                "expected_red": any(f.startswith(e) for f in res["failed"] for e in expected)}
        out.append(res)
        tag = "BASE" if not reps else ("CAUGHT" if res["caught"] else "MISSED")
        print(f"{tag:6} {name}: {res['summary']}; expected red {res['expected_red']}; red {res['failed']}", flush=True)
    (OUT / "mutants.json").write_text(json.dumps(out, indent=1))
    shutil.copy(__file__, OUT / "mutate_t27.py")
    real = [r for r in out[1:] if not r["survive_by_design"]]
    design = [r for r in out[1:] if r["survive_by_design"]]
    metrics = {"baseline": out[0]["summary"], "baseline_green": not out[0]["failed"],
               "breaks": len(real), "caught": sum(r["caught"] for r in real),
               "caught_by_expected_check": sum(r["expected_red"] for r in real),
               "mislabel_breaks": len(design), "mislabel_caught": sum(r["caught"] for r in design)}
    (OUT / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1))
    print(json.dumps(metrics))


if __name__ == "__main__":
    main()
