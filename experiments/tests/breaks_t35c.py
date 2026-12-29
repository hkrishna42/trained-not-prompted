"""Deliberate breaks of T3.5c's rules in the arm's file, the training command and the pilot's analysis, one for each, in the form of
breaks_t42d.py. Not a test module: pytest does not collect it. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/breaks_t35c.py

Each break is an exact text replacement, whose text must occur exactly once in its file, in a copy of the checkout. The tests named
beside it run against that copy up to the first failure, and against an unchanged copy, which must pass. A break is caught when a test
fails (pytest exit 1). Three are tried at a time, or as many as an argument says: on a busy computer 1. Writes result.json, with the
tests that failed, into $HARNESS_RUN_DIR."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from hashlib import sha256
from multiprocessing.pool import ThreadPool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ARM, RUN, PILOT, CROSS = (f"experiments/{f}.py" for f in ("arms/ppo", "ppo/run", "ppo/pilot", "ppo/crosscheck"))
TR, TP = "experiments/tests/test_ppo_run.py", "experiments/tests/test_ppo_pilot.py"
BREAKS = [  # file, old text, new text, test file, the names of the tests that should notice
    # the arm plays the file that it is handed, with 5.1's counts
    (ARM, "policy = Policy(checkpoint)", 'policy = Policy({**checkpoint, "net": {k: 0 * v for k, v in checkpoint["net"].items()}})', TR, "plays_the_checkpoint"),
    (ARM, "    act.checkpoint = checkpoint\n", "", TR, "plays_the_checkpoint"),
    # what a run may start with
    (RUN, "if config.keys() != KEYS:", "if not config.keys() <= KEYS:", TR, "not_set_up"),
    (RUN, "    torch.set_num_threads(1)\n", "", TR, "timed_plays"),
    (RUN, "    if sys.flags.optimize:\n", "    if False:\n", TR, "without_asserts"),
    (RUN, "[*ev.compiled_faults(arm), ", "[", TR, "other_compiled"),
    (RUN, "ev.other_code(code[:2], ", "ev.other_code(code[:1], ", TR, "other_compiled"),
    (RUN, "ev.other_code(code[:2], ", "ev.other_code(code[1:2], ", TR, "other_compiled"),
    (RUN, "for f in ev.stale_files()),", "for f in ()),", TR, "storegym_that_is_not"),
    (RUN, "if ids.count(w) > 1)", "if False)", TR, "not_set_up"),
    (RUN, 'if os.environ.get("VECLIB_MAXIMUM_THREADS") != "1":', "if False:", TR, "not_set_up"),
    (RUN, "    if timing and official:\n", "    if False:\n", TR, "not_set_up"),
    (RUN, "        storegym.load_world(w)\n", "        pass\n", TR, "loader_refuses"),
    (RUN, 'for w in (*worlds, *map(load, config["curve_worlds"])):', 'for w in map(load, config["curve_worlds"]):', TR, "loader_refuses"),
    # the list of what the network holds (D-0269)
    (RUN, '*held_faults(load(config["arms_file"])["fixed_inputs"], storegym.StoreEnv(world=worlds[0]).reset(seed=0)[0])]', "]", TR, "differs_from_what"),
    (RUN, " or ours[x] != theirs[x]]", "]", TR, "differs_from_what"),
    (RUN, "sorted(ours.keys() | theirs.keys())", "sorted(ours)", TR, "differs_from_what"),
    (RUN, "sorted(ours.keys() | theirs.keys())", "sorted(theirs)", TR, "differs_from_what"),
    (RUN, 'for c in e["columns"]}', "for c in [0]}", TR, "list_that_t26"),
    (RUN, 'if e["scope"] != "position"', "if True", TR, "list_that_t26"),
    # the training and what it writes down (event 2229)
    (RUN, "    rollouts = config[\"store_days\"] // (", "    rollouts = 1 + config[\"store_days\"] // (", TR, "trains_what"),
    (RUN, '"store_days": sum(map(sum, of.values()))', '"store_days": config["store_days"]', TR, "trains_what"),
    (RUN, "return self.view.reset(seed=seed, options=options)", "return self.view.reset(seed=seed + 1, options=options)", TR, "trains_what"),
    (RUN, 'self.now = {"slot": self.slot, ', 'self.now = {"slot": 0, ', TR, "every_training_episode"),
    (RUN, '        self.now["store_days"] += 1\n', "", TR, "timed_plays"),
    (RUN, '{"episodes": len(days), ', '{"episodes": sum(map(bool, days)), ', TR, "every_training_episode"),
    (RUN, "if not sum(days)]:", "if not days]:", TR, "never_visited"),
    (RUN, "if not sum(days)]:", "if False]:", TR, "never_visited"),
    # the checkpoints and the curve (D-0345)
    (RUN, "        file.write_bytes(buffer.getvalue())\n", "        torch.save(ck, file)\n", TR, "twenty_checkpoints"),
    (RUN, 'ck["c_run"], strict=True) if still]', 'ck["c_run"], strict=True) if not still]', TR, "twenty_checkpoints"),
    (RUN, "        file.write_bytes(buffer.getvalue())\n",
     "        late = globals().setdefault('late', [])\n        late.append((file, buffer.getvalue()))\n        [f.write_bytes(b) for f, b in late if k == 20]\n",
     TR, "ends_in_its_training"),
    (RUN, "checkpoint=raw[k])", "checkpoint=raw[-1])", TR, "every_point"),
    (RUN, "product(range(len(raw)), ", "product(range(len(raw))[::-1], ", TR, "stand_by_checkpoint"),
    (RUN, 'config["curve_worlds"], config["curve_seeds"]))', 'config["curve_worlds"][:1], config["curve_seeds"]))', TR, "stand_by_checkpoint"),
    (RUN, "train_seed=seed, checkpoint=", "train_seed=None, checkpoint=", TR, "timed_plays"),
    (RUN, 'campaign = ev.ledger_record(run_dir.name).get("campaign")', "campaign = None", TR, "timed_plays"),
    (RUN, "            if official:\n", "            if False:\n", TR, "keeps_the_trajectory"),
    (RUN, "trajectories / f\"{k + 1:02d}__", "trajectories / f\"{k:02d}__", TR, "keeps_the_trajectory"),
    (RUN, "            if not timing:\n", "            if True:\n", TR, "timed_plays"),
    (RUN, "[name for name in names if after[name] != before[name]]", "[]", TR, "changes_while"),
    (RUN, "for name in names if after[name] != before[name]]", 'for name in names if after[name] != before[name] and not name.endswith(".py")]', TR, "changes_while"),
    (RUN, "before[name]] + ev.stale_files():", "before[name]]:", TR, "installed_anew"),
    # the seconds that E is worked out from, and how many episodes play at a time (test-engineer, event 4629)
    (RUN, '"training": trained - start,', '"training": (trained - start) / 2,', TR, "timed_apart"),
    (RUN, '"training": trained - start,', '"training": played - start,', TR, "timed_apart"),
    (RUN, '{"training": trained - start, "curve": played - trained}', '{"curve": trained - start, "training": played - trained}', TR, "timed_apart"),
    (RUN, 'ThreadPoolExecutor(config["side_by_side"])', "ThreadPoolExecutor(1)", TR, "at_a_time"),
    # E
    (PILOT, "(hours * 3600 - (whole - training))", "(hours * 3600)", TP, "largest_multiple"),
    (PILOT, "store_days / training // STEP * STEP)", "store_days / training)", TP, "largest_multiple"),
    (PILOT, "store_days / training // STEP * STEP)", "store_days / training / STEP + 0.5) * STEP", TP, "largest_multiple"),
    (PILOT, '"metrics": {"E": min(by_run.values())', '"metrics": {"E": max(by_run.values())', TP, "slowest"),
    (PILOT, 'need(r.result["config"]["timing"] and not', "need(not", TP, "refused_from"),
    (PILOT, ' and not (r.folder / "episodes.jsonl").exists()', "", TP, "refused_from"),
    (PILOT, 'need(r.result["files"] == first["files"],', "need(True,", TP, "refused_from"),
    (PILOT, "need(min(by_run.values()) >= STEP,", "need(True,", TP, "refused_from"),
    (PILOT, 'need(filed.get("exit") == 0,', "need(True,", TP, "refused_from"),
    (PILOT, 'need(filed.get("exit") == 0,', 'need(not filed.get("exit"),', TP, "refused_from"),
    (PILOT, 'need(sorted(r.result["train_seed"] for r in runs) == SEEDS,', "need(True,", TP, "a_measurement_is"),
    (PILOT, 'need(sorted(r.result["train_seed"] for r in runs) == SEEDS,', 'need(sorted({r.result["train_seed"] for r in runs}) == SEEDS,', TP, "a_measurement_is"),
    (PILOT, 'need(sorted(r.result["train_seed"] for r in runs) == SEEDS,', 'need(len(runs) == 3 == len({r.result["train_seed"] for r in runs}),', TP, "a_measurement_is"),
    (PILOT, '"store_days": result["metrics"]["E"], ', "", TP, "slowest"),
    (PILOT, 'need(first["metrics"]["hours"] == HOURS or families == ["small"],', "need(True,", TP, "other_hours"),
    (PILOT, 'or families == ["small"],', 'or "small" in families,', TP, "other_hours"),
    # the worlds and seeds of the study (section 6), and timed runs beside each other (D-0417): prof-rl's M3 and M1, event 4297
    (PILOT, "    on_the_studys_worlds(runs[0], index)\n", "", TP, "only_the_worlds"),
    (PILOT, "        on_the_studys_worlds(r, index)\n", "", TP, "only_the_worlds"),
    (PILOT, '(("train_worlds", "train"), ("curve_worlds", "dev")):', '(("curve_worlds", "dev"),):', TP, "only_the_worlds"),
    (PILOT, '(("train_worlds", "train"), ("curve_worlds", "dev")):', '(("train_worlds", "train"),):', TP, "only_the_worlds"),
    (PILOT, 'need(sorted(files[w] for w in config[key]) == sorted(w["sha256"] for', "need(len(config[key]) == sum(1 for", TP, "only_the_worlds"),
    (PILOT, 'need(sorted(files[w] for w in config[key]) == sorted(', "need(set(files[w] for w in config[key]) == set(", TP, "only_the_worlds"),
    (PILOT, 'need(config["curve_seeds"] == DEV_SEEDS,', "need(True,", TP, "only_the_worlds"),
    (PILOT, '(a.index or sys.exit("--index: budget and read need the index of the set of worlds"))', "a.index", TP, "index_has_to_be_given"),
    (PILOT, 'need(max(r.filed["started"] for r in runs) < min(r.filed["ended"] for r in runs),', "need(True,", TP, "at_one_moment"),
    (PILOT, 'r.filed["started"] for r in runs) < min(', 'r.filed["started"] for r in runs) <= min(', TP, "at_one_moment"),
    # flat, rising, falling; the one doubling; the noise term
    (CROSS, "if abs(d) < DELTA / 2 else", "if abs(d) <= DELTA / 2 else", TP, "flat_below"),
    (CROSS, "if abs(d) < DELTA / 2 else", "if d < DELTA / 2 else", TP, "flat_below"),
    (CROSS, "if abs(d) < DELTA / 2 else", "if abs(d) < DELTA else", TP, "flat_below"),
    (CROSS, "np.mean(curve[-5:])", "np.mean(curve[-4:])", TP, "last_five"),
    (CROSS, "np.mean(curve[-5:])", "np.median(curve[-5:])", TP, "last_five"),
    (CROSS, "np.mean(curve[-10:-5])", "np.mean(curve[-9:-5])", TP, "last_five"),
    (PILOT, 'any(s["reading"] == "rising"', 'all(s["reading"] == "rising"', TP, "one_rising"),
    (PILOT, 'any(s["reading"] == "rising"', 'any(s["reading"] != "flat"', TP, "one_rising"),
    (PILOT, "2 * E if doubled else E", "E", TP, "one_rising"),
    (PILOT, '"attempt_0": None if doubled else {', '"attempt_0": {', TP, "one_rising"),
    (PILOT, 'if s["reading"] == "falling"]', "if False]", TP, "one_rising"),
    (PILOT, "ddof=1", "ddof=0", TP, "noise_term"),
    (PILOT, '"training_noise_term": 2 * variance', '"training_noise_term": variance', TP, "noise_term"),
    # the score of a checkpoint (5.4)
    (PILOT, '["profit"] - low) / d for', '["profit"]) / d for', TP, "one_rising"),
    (PILOT, ') <= 0:\n            without.append([*pair, "D <= 0"])', ') < 0:\n            without.append([*pair, "D <= 0"])', TP, "without_a_score"),
    (PILOT, '    need(of, "NS is defined on no pair")\n', "", TP, "whole_or_not"),
    (PILOT, "need(all(len(anchors[arm]) == len(x) for arm, x in rows.items()),", "need(True,", TP, "whole_or_not"),
    # the input shares (event 3542)
    (PILOT, "pooled = shares([e for x in last.values() for e in x])", "pooled = shares(everything)", TP, "input_shares"),
    (PILOT, 'sum(e["days_run"] for e in records), {f:', "len(records), {f:", TP, "input_shares"),
    (PILOT, 'n["clipped"] / n["input_days"]', 'n["clipped"] / days', TP, "input_shares"),
    (PILOT, "sorted(set.union(*never) - set.intersection(*never))", "sorted(set.union(*never))", TP, "input_shares"),
    (PILOT, 'set(r.result["checkpoints"][-1]["never_varied"])', 'set(r.result["checkpoints"][0]["never_varied"])', TP, "input_shares"),
    # what is not the pilot
    (PILOT, 'need(run.filed["config_sha"] == given.filed["files"]["pilot.json"]["sha"],', "need(True,", TP, "not_4_3s"),
    (PILOT, 'need(run.filed["seed"] == seed and ', "need(", TP, "not_4_3s"),
    (PILOT, ' and files.get(run.filed["config"]) == run.filed["config_sha"],', ",", TP, "not_4_3s"),
    (PILOT, 'need(files[TRAIN] == given.result["train_py"],', "need(True,", TP, "not_4_3s"),
    (PILOT, 'len(pairs) == len(config["curve_worlds"]) * len(config["curve_seeds"]) and ', "", TP, "not_4_3s"),
    (PILOT, ' and len(records) == len(played)\n', "\n", TP, "not_4_3s"),
    (PILOT, "\n         and played.keys() == {(k, *p) for k in CHECKPOINTS for p in pairs}", "", TP, "not_4_3s"),
    (PILOT, "[(*k, sha[k[0]]) for k in played]", '[(*k, p["files"]["checkpoint.pt"]) for k, p in zip(played, lines(run, "arm_process.jsonl"), strict=True)]',
     TP, "not_4_3s"),
    (PILOT, 'need(not any(e["held_input_days"] for e in records),', "need(True,", TP, "not_4_3s"),
    (PILOT, 'e["world_sha256"]) == e["world_sha256"],', 'e["world_sha256"]),', TP, "not_4_3s"),
    (PILOT, 'need(all(e["world_sha256"] == version for e in there.values() if e),', "need(True,", TP, "whole_or_not"),
    (PILOT, 'need(r.result["files"] == trained[0].result["files"],', "need(True,", TP, "whole_or_not"),
    (PILOT, "for r in trained] == SEEDS,", "for r in trained] >= [0],", TP, "whole_or_not"),
    (PILOT, ' and len(runs) == 6, "beside', ', "beside', TP, "whole_or_not"),
    (PILOT, "trained = sorted((r for r in runs if \"train_seed\" in r.result), key=", "trained = (lambda x, key: list(x))((r for r in runs if \"train_seed\" in r.result), key=",
     TP, "noise_term"),
    # a training made twice (7.1)
    (PILOT, "for name in a.keys() | b.keys() if a.get(name)", "for name in a.keys() & b.keys() if a.get(name)", TP, "other_files"),
    (PILOT, 'run.result.items() if k != "seconds"}', "run.result.items()}", TP, "two_runs_of_one_seed"),
    (PILOT, 'if k not in ("run_id", "campaign")}', "}", TP, "two_runs_of_one_seed"),
    (PILOT, 'if a.what == "same" and result["differ"]:', "if False:", TP, "other_files"),
    (PILOT, 'if name not in ("arm_process.jsonl", "stdout.log")}', 'if name not in ("arm_process.jsonl", "stdout.log") and not name.startswith("blobs/")}', TP, "other_files"),
    (PILOT, 'if name not in ("arm_process.jsonl", "stdout.log")}', 'if name != "arm_process.jsonl"}', TP, "two_runs_of_one_seed"),
    (PILOT, "need(len({r.id for r in runs}) == len(runs) == 2,", "need(len(runs) == 2,", TP, "named_twice"),
]


def judge(broken, old, new, file, names):
    """pytest's exit status and the tests that failed, in a copy of the checkout in which new stands for old in that file."""
    with tempfile.TemporaryDirectory(prefix="breaks_t35c_") as copy:
        for f in ("experiments", "src", "tests", "scripts", "analysis", "configs", "prompts", "tools"):
            shutil.copytree(ROOT / f, Path(copy, f), ignore=shutil.ignore_patterns("__pycache__", "sft"))
        for f in ("h", "pyproject.toml"):
            shutil.copy(ROOT / f, copy)
        text = Path(copy, broken).read_text()
        Path(copy, broken).write_text(text.replace(old, new))
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-rf", "-p", "no:cacheprovider", file, "-k", names],
                           cwd=copy, capture_output=True, text=True, timeout=1800, check=False)
    failed = [x.split(" - ")[0].partition("::")[2] for x in r.stdout.splitlines() if x.startswith("FAILED ")]
    return {"exit": r.returncode, "failed": failed, **({} if r.returncode in (0, 1) else {"said": (r.stdout + r.stderr)[-600:]})}


def main():
    if wrong := [(f, old) for f, old, *_ in BREAKS if (ROOT / f).read_text().count(old) != 1]:
        raise SystemExit(f"these texts must occur exactly once in their files: {wrong}")
    same = sorted({(file, names) for *_, file, names in BREAKS})
    with ThreadPool(int(sys.argv[1]) if sys.argv[1:] else 3) as pool:
        base = pool.starmap(judge, [(RUN, "", "", file, names) for file, names in same], 1)
        if any(r["exit"] for r in base):
            raise SystemExit(f"the unchanged copy does not pass, so no break can be judged: {[r for r in base if r['exit']]}")
        print(f"the unchanged copy passes all {len(same)} selections", flush=True)
        res = []
        for (f, old, new, *_), r in zip(BREAKS, pool.starmap(judge, BREAKS, 1), strict=True):
            res.append({"file": f, "old": old, "new": new, **r, "verdict": {0: "survived", 1: "caught"}.get(r["exit"], "error")})
            print(res[-1]["verdict"], "|", f, "|", *old.split()[:9], "->", *new.split()[:9], "|", *r["failed"], flush=True)
    count = {v: sum(r["verdict"] == v for r in res) for v in ("caught", "survived", "error")}
    Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps({
        "metrics": {"breaks": len(res), **count, "selections_passed_unchanged": len(same)},
        "sha256": {f: sha256((ROOT / f).read_bytes()).hexdigest() for f in (ARM, RUN, PILOT, CROSS, TR, TP)}, "breaks": res}, indent=1) + "\n")
    print(json.dumps(count))
    if count["survived"] or count["error"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
