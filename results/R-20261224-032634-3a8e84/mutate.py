"""Test-the-tests for T2.3 review (test-engineer). Each mutant is one exact text replacement in a copy of
storegym's src at 1a78b8f; the T2.2 gating suite runs against it (PYTHONPATH puts the copy first; the
tests and venv are the clean checkout's, unchanged). A mutant is killed if pytest exits non-zero.
Writes result.json, mutants.json and a copy of this script into $HARNESS_RUN_DIR."""
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CLEAN = Path(sys.argv[1])
WORK = Path(sys.argv[2])
OUT = Path(os.environ["HARNESS_RUN_DIR"])
PY = str(CLEAN / ".venv/bin/python")
PYTEST = [PY, "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", "tests/sim",
          "--ignore=tests/sim/test_text_wrapper.py"]
E, WD, AC, AS = "env.py", "world.py", "access.py", "assign.py"

M = [  # (name, file, old, new, kind): kind "spec" = a spec break that must be caught; "d0148" = an untested reading
    ("spoil-a-day-late", E, "spoiled[rows] = oh[rows, tr.S[rows] - 1]\n        oh[rows, tr.S[rows] - 1] = 0.0",
     "spoiled[rows] = oh[rows, np.minimum(tr.S[rows], b.A - 1)]\n        oh[rows, np.minimum(tr.S[rows], b.A - 1)] = 0.0", "spec"),
    ("count-spoiled-but-keep-units", E, "        oh[rows, tr.S[rows] - 1] = 0.0\n", "", "spec"),
    ("no-holding-cost", E, '"holding_cost": tr.h * end', '"holding_cost": 0.0 * end', "spec"),
    ("deliver-a-day-early-L>=2", E, "units = self._ordered[t + b.W - tr.L, np.arange(b.N)]",
     "units = self._ordered[t + b.W - tr.L + (tr.L > 1), np.arange(b.N)]", "spec"),
    ("lifo-picking", E, "newest = np.floor(tr.phi * sales + 0.5)", "newest = sales.copy()", "spec"),
    ("picking-share-no-half-round", E, "newest = np.floor(tr.phi * sales + 0.5)", "newest = np.floor(tr.phi * sales)", "spec"),
    ("cash-ignores-purchases", E, 'money["revenue"] - money["purchase_cost"]', 'money["revenue"] - 0.0 * money["purchase_cost"]', "spec"),
    ("cash-ignores-disposal", E, '- money["disposal_cost"]))', '))', "spec"),
    ("sales-not-censored", E, "sales = np.minimum(demand, sellable)", "sales = demand.copy()", "spec"),
    ("demand-at-requested-price", E, "lift = np.minimum((price / b.p_ref) ** tr.beta, tr.lambda_max)",
     "lift = np.minimum((b.cents[sku, req_p] / 100.0 / b.p_ref) ** tr.beta, tr.lambda_max)", "spec"),
    ("no-lift-cap", E, "lift = np.minimum((price / b.p_ref) ** tr.beta, tr.lambda_max)", "lift = (price / b.p_ref) ** tr.beta", "spec"),
    ("capacity-ignores-pipeline", E, "ip = self._oh.sum(axis=1) + self._pipe.sum(axis=1)", "ip = self._oh.sum(axis=1)", "spec"),
    ("pipeline-obs-off-by-one", E, "return np.where(k[None, :] < L[:, None], units, 0.0)",
     "return np.where(k[None, :] <= L[:, None], units, 0.0)", "spec"),
    ("constrained-allows-above-list", E, 'np.minimum(b.hi, LIST) if b.regime == "constrained" else b.hi', "b.hi", "spec"),
    ("constrained-wrong-weekday", E, ".weekday() != 5", ".weekday() != 6", "spec"),
    ("order-fee-per-case", E, '"order_cost": tr.K * (q > 0)', '"order_cost": tr.K * q', "spec"),
    ("no-terminal-adjustment", E, '"terminal_adjustment": (1 - tr.v_T) * tr.c * end if t == b.T - 1 else np.zeros(N)',
     '"terminal_adjustment": np.zeros(N)', "spec"),
    ("lost-penalty-at-charged-price", E, "tr.pi_L * b.p_ref * lost", "tr.pi_L * price * lost", "spec"),
    ("yesterdays-shock", E, "demand = quantile(self._u[r], ", "demand = quantile(self._u[r - 1], ", "spec"),
    ("shocks-depend-on-T", E, "rng.integers(0, 2**52, size=(W + T, N), dtype=np.int64)",
     "rng.integers(0, 2**52, size=(N, W + T), dtype=np.int64).T", "spec"),
    ("shocks-depend-on-actions", E, "demand = quantile(self._u[r], ", "demand = quantile(np.roll(self._u[r], int(req_q.sum()) % N), ", "spec"),
    ("seed-ignored", E, "np.random.SeedSequence([tr.key, seed, DEMAND_STREAM])", "np.random.SeedSequence([tr.key, DEMAND_STREAM])", "spec"),
    ("world-key-ignored", E, "np.random.SeedSequence([tr.key, seed, DEMAND_STREAM])", "np.random.SeedSequence([seed, DEMAND_STREAM])", "spec"),
    ("no-prehistory-orders", E, "self._ordered[W - k] = np.where(tr.L >= k, _cases(pre[W - k], tr.pack), 0.0)",
     "self._ordered[W - k] = 0.0", "spec"),
    ("last-age-bin-drops-units", E, "aged[:, -1] += oh[:, -1]", "aged[:, -1] += 0.0", "spec"),
    ("capacity-peeks-at-last-day", E, "for x in pre.sum(axis=0)]", "for x in pre.sum(axis=0) + 100 * self._lam[-1]]", "spec"),
    ("record-not-marked-privileged", E, "self._privileged = True", "self._privileged = False", "spec"),
    ("spoilage-cost-at-book-cost", E, '"spoilage_cost": tr.c * spoiled', '"spoilage_cost": b.cost * spoiled', "spec"),
    ("day0-arrivals-unpaid", E, "if t < b.T:  # day T", "if 0 < t < b.T:  # day T", "spec"),
    ("history-lags-a-day", E, "rows = slice(t + b.W - b.H, t + b.W)", "rows = slice(t + b.W - b.H - 1, t + b.W - 1)", "spec"),
    ("static-profit-includes-prehistory", E, "lam[b.W:].sum(axis=0)", "lam.sum(axis=0)", "spec"),
    ("zero-share-ignored", E, "return np.where(u <= pi, 0.0, nbinom.ppf(q, k, k / (k + lam)))",
     "return nbinom.ppf(u, k, k / (k + lam))", "spec"),
    ("nb-wrong-p", E, "nbinom.ppf(q, k, k / (k + lam))", "nbinom.ppf(q, k, lam / (k + lam))", "spec"),
    ("soldout-strict", E, "soldout = idx != req_p, q != req_q, sales == sellable",
     "soldout = idx != req_p, q != req_q, demand > sellable", "spec"),
    ("obs-shows-true-lead-time", WD, "lead=L_book,", "lead=L,", "spec"),
    ("obs-shows-true-cost", WD, "cost=cost, pack=pack", "cost=c, pack=pack", "spec"),
    ("holding-at-book-cost", WD, 'h=terms["holding_rate"] * c / 365.0', 'h=terms["holding_rate"] * cost / 365.0', "spec"),
    ("s_b-not-applied", WD, 'beta=beta * (val if fac == "s_b" else 1.0)', "beta=beta", "spec"),
    ("s_D-not-applied", WD, 'lam_scale = 1.0 + (val if fac == "s_D" else 0.0)', "lam_scale = 1.0", "spec"),
    ("initial-stock-older-than-shelf-life", WD, "J = np.where(perish, np.minimum(j_init, S - 1), j_init)",
     "J = np.full(N, j_init)", "spec"),
    ("seal-open-to-test-nonofficial", WD, 'ok = official and family == "test"', 'ok = family == "test"', "spec"),
    ("seal-default-admits-test", WD, 'ok = family in ("train", "dev", "small")', 'ok = family in ("train", "dev", "small", "test")', "spec"),
    ("armview-leaks-reward", AC, "(reward if train else None)", "reward", "spec"),
    ("static-check-misses-privileged", AC, '*(() if arm in PRIVILEGED_ARMS else ("privileged",))', "*()", "spec"),
    ("pack-min-ignored", AS, 'out.append(max(p["pack_min"]["non_perishable" if c == "non_perishable" else "perishable"], n))',
     "out.append(n)", "spec"),
    # D-0148's readings that the package says have no test
    ("d0148-train-view-no-guard-at-step", AC, "            guard(env.world_family)\n            obs, reward",
     "            obs, reward", "d0148"),
    ("d0148-float-action-accepted", E, " or not np.issubdtype(a.dtype, np.integer)", "", "d0148"),
    ("d0148-step-after-truncation-no-check", E, "if t is None or t >= b.T:", "if t is None:", "d0148"),
    ("d0148-no-nfkc", AC, 'text = unicodedata.normalize("NFKC", source)', "text = source", "d0148"),
    ("d0148-test-world-with-shift-accepted", WD, 'family != "test" or not (shift or variants)', "True", "d0148"),
    ("d0148-variant-plus-shift-accepted", WD, "_need(not (variants and shift),", "_need(True,", "d0148"),
    ("d0148-H-gt-W-accepted", WD, '_need(H <= W, "H must', '_need(True, "H must', "d0148"),
]


def run(name, file, old, new, kind):
    d = WORK / name
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(CLEAN / "src", d / "src")
    if file is not None:
        p = d / "src/storegym" / file
        text = p.read_text()
        n = text.count(old)
        if n != 1:
            return {"name": name, "kind": kind, "error": f"old text occurs {n} times in {file}"}
        p.write_text(text.replace(old, new))
    env = {**os.environ, "PYTHONPATH": str(d / "src")}
    where = subprocess.run([PY, "-c", "import storegym; print(storegym.__file__)"], env=env, cwd=CLEAN,
                           capture_output=True, text=True).stdout.strip()
    r = subprocess.run(PYTEST, env=env, cwd=CLEAN, capture_output=True, text=True, timeout=1800)
    lines = r.stdout.splitlines()
    first = next((x for x in lines if x.startswith("FAILED") or x.startswith("ERROR")), None)
    return {"name": name, "kind": kind, "file": file, "exit": r.returncode, "killed": r.returncode != 0,
            "imported_from": where, "first_failure": first, "summary": lines[-1] if lines else ""}


def main():
    base = run("baseline-unmutated", None, None, None, "baseline")
    print(json.dumps(base), flush=True)
    assert base["exit"] == 0 and str(WORK) in base["imported_from"], base
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda m: run(*m), M))
    for x in res:
        print(json.dumps(x), flush=True)
    spec = [x for x in res if x["kind"] == "spec"]
    d0148 = [x for x in res if x["kind"] == "d0148"]
    metrics = {"baseline_exit": base["exit"], "spec_mutants": len(spec),
               "spec_killed": sum(bool(x.get("killed")) for x in spec),
               "spec_survived": [x["name"] for x in spec if not x.get("killed")],
               "d0148_mutants": len(d0148), "d0148_killed": sum(bool(x.get("killed")) for x in d0148),
               "d0148_survived": [x["name"] for x in d0148 if not x.get("killed")],
               "errors": [x["name"] for x in res if "error" in x]}
    (OUT / "mutants.json").write_text(json.dumps([base, *res], indent=1) + "\n")
    (OUT / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    shutil.copy(__file__, OUT / "mutate.py")
    print(json.dumps(metrics, indent=1))


if __name__ == "__main__":
    main()
