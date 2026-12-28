"""T2.10a, scratch: the realism report's program on SIMULATED files of M5's full size, for its time and memory and to see that it runs
through, with the fit's own entry in the lab's ledger. The files and the fit are T2.4a's, the worlds come from T2.4a's kit, and the
count is the tests' own: its verdicts were chosen, not counted. Nothing here is a result about anything.

  python full_size2.py <simulated data folder> <run folder of T2.4a's fit of it> <the lab's ledger>      under ./h run exec
All that it writes lies in its run folder, under blobs/.
"""
import json
import os
import resource
import shutil
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path("/Users/hari/code/retail-sim/.claude/worktrees/agent-ae860d0fde2cfe555")
sys.path[:0] = [str(ROOT), str(ROOT / "analysis" / "tests"), str(ROOT / "tests" / "calibration")]
import realism_kit as kit
import runkit

from analysis.calibration import m5
from analysis.realism import compare, figure, report, sides

folder, theirs, lab = map(Path, sys.argv[1:4])
run = Path(os.environ["HARNESS_RUN_DIR"])
out = run / "blobs"
out.mkdir(exist_ok=True)
shutil.copy(__file__, run / "full_size2.py")
commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
dirty = subprocess.run(["git", "status", "--porcelain", "--", "analysis", "src", "docs", "scripts"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
print("commit", commit, "| uncommitted:", dirty or "nothing", flush=True)

files = m5.Files(folder, simulated=True)
parameters = json.loads((theirs / "blobs" / "parameters.json").read_text())
fitted, stores = parameters["fitted"], m5.split_stores(files.states)["train_dev"]
done = SimpleNamespace(files=files, fitted=fitted, out=theirs, items=[x["item"] for x in fitted["skus"]], skus=fitted["skus"], parameters=parameters)
w = next(k for k, x in enumerate(fitted["windows"]) if x["split"] == "dev")
kit.LAST_FIT = fitted["windows"][w]["first_day"] - 1
print("dev window begins on day", kit.LAST_FIT + 1, "|", len(done.items), "items,", len(stores), "stores,", files.T, "days", flush=True)
worlds = kit.write_worlds(out / "worlds", {s: runkit.world(done, s, w) for s in stores}, theirs / "blobs" / "parameters.json")
count = kit.write_count(out / kit.COUNT_RUN)
print("The count in this trial is no count: its verdicts were chosen by the tests' kit.", flush=True)

# the fit's two entries as the lab's ledger has them, and the kit's for its own count
of_fit = [e for e in map(json.loads, lab.read_text().split("\n")[:-1]) if e["type"] in ("run_start", "run_end") and e["data"]["run_id"] == theirs.name]
ledger = out / "ledger.jsonl"
ledger.write_text("\n".join(map(json.dumps, [*of_fit, *kit.events_of(theirs, count)[-2:]])) + "\n")
report.LEDGER = ledger

spent = {}
def timed(module, name):
    inner = getattr(module, name)
    def call(*a, **k):
        begin, cpu = time.perf_counter(), time.process_time()
        try:
            return inner(*a, **k)
        finally:
            wall, used, n = spent.get(name, (0, 0, 0))
            spent[name] = (wall + time.perf_counter() - begin, used + time.process_time() - cpu, n + 1)
    setattr(module, name, call)
for module, name in ((sides, "read"), (sides, "held_out"), (sides, "in_sample"), (sides, "read_worlds"), (compare, "compare"), (figure, "draw")):
    timed(module, name)

target = out / "report"
target.mkdir()
os.environ.update(HARNESS_RUN_KIND="analysis", HARNESS_INPUTS=f"{theirs.name},{count.name}", HARNESS_RUN_DIR=str(target))
begin, cpu = time.perf_counter(), time.process_time()
report.main([str(folder), str(theirs), str(worlds), str(count), "--simulated"])
seconds, used, peak = time.perf_counter() - begin, time.process_time() - cpu, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
print(f"report: {seconds:.1f} s wall, {used:.1f} s CPU, peak {peak / 1e6:.0f} MB")
for name, (wall, cpu_, n) in spent.items():
    print(f"   {name}: {wall:.1f} s wall, {cpu_:.1f} s CPU, {n} calls")
result, claims = (json.loads((target / name).read_text()) for name in ("result.json", "claims.json"))
written = {str(f.relative_to(target)): f.stat().st_size for f in sorted(target.rglob("*")) if f.is_file()}
print(len(claims), "claims:", ", ".join(claims))
print("files:", written)
print(result["verdicts"], result["not_printed"], result["links_between_weeks"], sep="\n")
print("opens with:", *result["opens_with"], sep="\n   ")
print("interval:", *result["interval"], sep="\n   ")
for want in ("daily_sales", "weekdays", "prices"):
    r = next(r for r in result["rows"] if r["comparison"] == want)
    print(f"{want}, {r['row']}:", *r["held_out"].get("says", ["not printed"]), sep="\n   ")
print("curves:", {r["row"]: len(r["held_out"]["curve"]["x"]) for r in result["rows"] if r["comparison"] == "daily_sales" and "curve" in r["held_out"]})
print("beside the rows:", *result["beside_the_comparisons"], sep="\n   ")
print(result["caption"])
(run / "result.json").write_text(json.dumps({
    "metrics": {"seconds": seconds, "cpu_seconds": used, "peak_bytes": peak, "claims": len(claims), "open_rows": sum("not_printed" not in r["held_out"] for r in result["rows"]), "rows": len(result["rows"])},
    "data_origin": "simulated", "note": "A trial for time, memory and form. The count behind it was chosen by the tests' kit.", "commit": commit, "uncommitted": dirty, "code": result["code"], "bytes": written}, indent=1) + "\n")
