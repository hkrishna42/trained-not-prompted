"""T4.2d, D-0345 point 1: the whole search for the static check's names in one run. It runs the scripts beside this file one after the other and
keeps them, the draft of the check and every finding in the run folder. No program is started but echo, file and the scripts; no host but 127.0.0.1."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
run_dir = Path(os.environ["HARNESS_RUN_DIR"]); out = run_dir / "search"; out.mkdir()
old, new = HERE / "access_old.py", HERE / "access_new.py"
over = Path(tempfile.mkdtemp()) / "over"; shutil.copytree("src/storegym", over / "storegym"); shutil.copy(new, over / "storegym/access.py")
PACKAGES = ["numpy", "scipy", "torch", "gymnasium", "stable_baselines3"]
failures = []                                                    # a step that fails must not leave an empty finding behind
def go(name, *args, path="", then=lambda s: s):
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": path}
    r = subprocess.run([sys.executable, str(HERE / name), *map(str, args)], capture_output=True, text=True, env=env, check=False)
    text = then(r.stdout)
    (out / f"{Path(name).stem}{'-' + Path(str(args[0])).stem if name in ('live.py', 'real_arm.py') and args else ''}.txt").write_text(text)
    failures.extend([f"{name}: {(r.stderr.strip().splitlines() or ['-'])[-1]}"] * bool(r.returncode))
    print(f"== {name} {' '.join(Path(str(a)).name for a in args)}: exit {r.returncode}", flush=True)
    return text
for f in (*sorted(HERE.glob("*.py")),):
    if f.name in ("static.py", "live.py", "passon.py", "round2.py", "tries_all.py", "net.py", "branches.py", "real_arm.py", "access_old.py", "access_new.py", "search_all.py"): shutil.copy(f, out / f.name)
go("static.py", out / "static.json")
go("passon.py", out / "passon.json", "stdlib", *PACKAGES)
go("round2.py")
for p in ["stdlib", *PACKAGES]: go("live.py", p, out / f"live-{p}.json")
tries = go("tries_all.py", old, new, out / "tries.json")
net = go("net.py")
branches = go("branches.py", *sys.argv[1:], path=str(over))
last = lambda s: "\n".join(l for l in s.splitlines() if l.startswith(("==", "LOOK", "   arm.log: LOOK", "PermissionError", "   files")))
before, after = go("real_arm.py", then=last), go("real_arm.py", new, then=last)
static = json.loads((out / "static.json").read_text()); live = {p: json.loads((out / f"live-{p}.json").read_text()) for p in ["stdlib", *PACKAGES]}
counts = json.loads(tries.splitlines()[-1])
print(tries, branches, before, after, sep="\n")
metrics = {"modules_imported": {p: len(v["loaded"]) for p, v in live.items()}, "modules_that_would_not_import": {p: len(v["failed"]) for p, v in live.items()},
           "names_a_listed_module_has_elsewhere_by_reading": len(static["alias"]), "names_a_listed_module_or_function_has_elsewhere_by_importing": len({k for v in live.values() for k in v["found"]}),
           "routes_tried": counts["routes"], "routes_that_work": counts["work"], "of_those_passed_by_the_old_check": counts["work_and_pass_the_old_check"],
           "of_those_refused_by_the_new_list": counts["of_those_refused_by_the_new_list"], "branches_read": len(branches.splitlines()), "branches_with_a_refused_arm_file": sum("refused: none" not in x for x in branches.splitlines()),
           "arms_in_the_runner_that_pass_the_old_check": before.count("exit 0"), "of_those_refused_with_the_new_list": after.count("PermissionError")}
(run_dir / "result.json").write_text(json.dumps({"metrics": metrics, "python": sys.version.split()[0], "note": "scratch: the search behind the names of env_spec 14.5's static check (D-0345, point 1). No result."}, indent=1))
print(json.dumps(metrics, indent=1))
assert metrics["branches_read"] == len(sys.argv) - 1
sys.exit("; ".join(failures) or 0)
