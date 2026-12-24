"""Scratch breaks of T2.3c's implementation (d19d7a7), test-engineer review. Not a lab file.

Run from the clean copy's root under ./h run exec:  uv run --locked --no-editable python <this> <out_dir>
Each break is exact replacements (each old text must occur exactly once) in a fresh copy of src/; the
three T2.3b simulator files run against it with PYTHONPATH first, after checking storegym imports from
the copy. A break is caught when every named test is red.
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
FILES = ["tests/sim/test_loader.py", "tests/sim/test_interface.py", "tests/sim/test_shock_tail.py"]
W, E = "world.py", "env.py"
L, S = "tests/sim/test_loader.py::", "tests/sim/test_shock_tail.py::"
REF = L + "test_loader_refuses_dispersion_below_k_min"
ACC = L + "test_loader_accepts_dispersion_at_k_min"
DRAW = S + "test_a_draw_at_k_min_and_lambda_1e4_at_the_top_cell_finishes_with_a_finite_integer"
ZI_E = S + "test_zero_inflated_demand_at_the_top_cell_is_finite[episode]"
ZI_P = S + "test_zero_inflated_demand_at_the_top_cell_is_finite[prehistory]"
OTHER = S + "test_the_guard_leaves_every_other_cell_unchanged"
KM = "K_MIN = 0.01  #"
GUARD = "q = np.clip((u - pi) / (1.0 - pi), 0.0, 1.0 - 2.0**-53)"
UNGUARDED = "np.where({u} <= tr.pi, 0.0, nbinom.ppf(np.clip(({u} - tr.pi) / (1.0 - tr.pi), 0.0, 1.0), tr.k, tr.k / (tr.k + {lam})))"
PRE = "pre = quantile(self._u[:W], self._lam[:W], tr.k, tr.pi)"
EPI = "demand = quantile(self._u[r], self._lam[r] * lift, tr.k, tr.pi)"

BREAKS = [
    ("none (baseline)", [], []),
    # the floor
    ("floor-removed (lo 1e-12)", [(W, 'sku("dispersion", lo=K_MIN)', 'sku("dispersion", lo=1e-12)')], [REF + f"[{k}]" for k in ("0.0099", "0.009999999999999998", "0.001", "1e-06")]),
    ("floor-one-double-low", [(W, KM, "K_MIN = 0.009999999999999998  #")], [REF + "[0.009999999999999998]"]),
    ("floor-0.0099", [(W, KM, "K_MIN = 0.0099  #")], [REF + "[0.0099]", REF + "[0.009999999999999998]"]),
    ("floor-one-double-high", [(W, KM, "K_MIN = 0.010000000000000002  #")], [ACC, DRAW]),
    ("floor-exclusive", [(W, 'sku("dispersion", lo=K_MIN)', '(lambda a: (_need(np.all(a > K_MIN), "k"), a)[1])(sku("dispersion", lo=K_MIN))')], [ACC, DRAW]),
    # the guard
    ("guard-removed (1.0)", [(E, GUARD, GUARD.replace("1.0 - 2.0**-53", "1.0"))], [ZI_E, ZI_P]),
    ("guard-2^-54 (rounds to 1.0)", [(E, GUARD, GUARD.replace("2.0**-53", "2.0**-54"))], [ZI_E, ZI_P]),
    ("guard-one-double-tight (1-2^-52)", [(E, GUARD, GUARD.replace("2.0**-53", "2.0**-52"))], [OTHER]),
    ("guard-on-u-not-ratio", [(E, GUARD, "q = np.clip((np.minimum(u, 1.0 - 2.0**-53) - pi) / (1.0 - pi), 0.0, 1.0)")], [ZI_E, ZI_P]),
    ("guard-missing-in-prehistory", [(E, PRE, "pre = " + UNGUARDED.format(u="self._u[:W]", lam="self._lam[:W]"))], [ZI_P]),
    ("guard-missing-in-episode", [(E, EPI, "demand = " + UNGUARDED.format(u="self._u[r]", lam="self._lam[r] * lift"))], [ZI_E]),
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
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", "--durations=3", *FILES],
                       env=env, capture_output=True, text=True, check=False)
    failed = sorted(set(re.findall(r"^FAILED (\S+)", r.stdout, re.M)))
    summary = r.stdout.strip().splitlines()[-1]
    return {"name": name, "imports_from": where, "summary": summary, "failed": failed,
            "messages": re.findall(r"^FAILED \S+ - (.*)$", r.stdout, re.M)[:6],
            "durations": [x for x in r.stdout.splitlines() if re.match(r"^\d+\.\d+s call", x)]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    out = []
    for name, reps, named in BREAKS:
        res = run(name, reps)
        res["named"] = named
        res["named_not_red"] = [t for t in named if t not in res["failed"]]
        res["caught"] = (not named and not res["failed"]) or (bool(named) and not res["named_not_red"])
        res["extra_red"] = [t for t in res["failed"] if t not in named]
        out.append(res)
        print(f"{'CAUGHT' if res['caught'] else 'MISSED'}  {name}: {res['summary']}; not red {res['named_not_red']}; extra {res['extra_red']}", flush=True)
    (OUT / "mutants.json").write_text(json.dumps(out, indent=1))
    shutil.copy(__file__, OUT / "mutate.py")
    n = sum(r["caught"] for r in out[1:])
    (OUT / "result.json").write_text(json.dumps({"metrics": {"breaks": len(out) - 1, "caught": n,
                                                             "baseline": out[0]["summary"]}}))
    print(f"{n} of {len(out) - 1} caught; baseline {out[0]['summary']}")


if __name__ == "__main__":
    main()
