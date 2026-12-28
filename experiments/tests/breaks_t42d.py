"""Deliberate breaks of the arm's own process in experiments/evaluate.py (T4.2d). Not a test module: pytest does not collect it.
Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/breaks_t42d.py

Each break is an exact text replacement, whose text must occur exactly once, in a copy of the checkout. The tests named beside it
run against that copy up to the first failure, and against an unchanged copy, which must pass. A break is caught when a test
fails (pytest exit 1). Three breaks are tried at a time. Writes result.json, with the tests that failed, into $HARNESS_RUN_DIR."""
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
RUNNER = "experiments/evaluate.py"
AP, EV, RR = "tests/runner/test_arm_process.py", "experiments/tests/test_evaluate.py", "tests/runner/test_run_record.py"
TEXTS = "for x in (*cmd, *env.values(), *sys.orig_argv)"
FEATURES = "        if train:\n            days.append(np.asarray(train.features(obs)))         # the raw inputs, before the arm acts on them\n"
ACTS = '        say({"action": act(obs)})\n'
RECORD = '                out.write(json.dumps(e, allow_nan=False) + "\\n")\n                out.flush()\n'
PROCESS = '''                if "process" in d:                               # these two first, so a run that dies leaves no record without them
                    with open(run_dir / "arm_process.jsonl", "a") as f:
                        f.write(json.dumps({"world_id": e["world_id"], "eval_seed": e["eval_seed"], **d["process"]}) + "\\n")
'''
SKUS = '''                if "by_sku" in d:
                    with open(run_dir / "by_sku.jsonl", "a") as f:
                        f.write(json.dumps(d["by_sku"], allow_nan=False) + "\\n")
'''
BREAKS = [  # old text, new text, test file, the names of the tests that should notice
    # how a process that the runner started is spoken to and how it ends
    ("            p.kill()\n            raise\n", "            raise\n", EV, "outlive"),
    ("if status < 0 else", "if False else", EV, "only_a_signal"),
    ("            with contextlib.suppress(BrokenPipeError):           # it has ended", "            if True:  # it has ended", AP, "the_system_ends"),
    ("    if p.returncode:\n        raise ended(p.returncode)\n", "", EV, "only_a_signal"),
    ("            if not isinstance(back, dict):\n", "            if False:\n", EV, "only_a_signal"),
    ("    os.dup2(2, 1)\n", "", AP, "kept_as_a_log"),
    ("reconfigure(line_buffering=True)", "reconfigure(line_buffering=False)", EV, "signal_ended"),
    # the arm's process
    (FEATURES + ACTS, ACTS + FEATURES, EV, "raw_inputs"),
    ("loaded_files(set(sys.modules) - before)]", "loaded_files(())]", AP, "static_check_still"),
    ("{world['world_key']}|{seed}", "{world['world_id']}|{seed}", AP, "arms_seed_is"),
    ('"seed": arm_seed(world, seed)})', '"seed": seed})', AP, "cannot_tell"),
    ("arm_seed(world, seed), privileged=", "seed, privileged=", EV, "reference_arms_report"),
    # what it is given, and the check before the start
    ('"PYTHONHASHSEED": "0"', '"PYTHONHASHSEED": "1"', AP, "string_hashing"),
    ('"OMP_NUM_THREADS": "1"', '"OMP_NUM_THREADS": "2"', EV, "may_start"),
    ('{"PYTHONPATH": f"{ROOT}{os.pathsep}', '{k: v for k, v in os.environ.items() if k[:8] != "HARNESS_"} | {"PYTHONPATH": f"{ROOT}{os.pathsep}',
     AP, "variable_of_the_shell"),
    ("faults = [] if (cmd, env) == arm_start(arm, tmp) else", "faults = [] if True else", EV, "may_start"),
    (TEXTS, "for x in (*env.values(), *sys.orig_argv)", EV, "may_start"),
    (TEXTS, "for x in (*cmd, *sys.orig_argv)", EV, "may_start"),
    (TEXTS, "for x in (*cmd, *env.values())", EV, "may_start"),
    ("in secrets.items() if secret\n", "in secrets.items() if True\n", EV, "may_start"),
    ("if faults := start_faults(cmd, env, arm, tmp, secrets):", "if faults := []:", AP, "no_arm_is_started"),
    ('"the world file\'s path": str(a.world[0]), ', "", AP, "no_arm_is_started"),
    ('"the world file\'s sha256": digest, ', "", AP, "no_arm_is_started"),
    ('"the world ID": world["world_id"],', "", AP, "no_arm_is_started"),
    ('"the run ID": run_id}', "}", AP, "no_arm_is_started"),
    ("write_bytes(text.encode())", 'write_text(text + "\\n")', AP, "prompt_and_configuration"),
    ("cmd, cwd=tmp, env=env, stderr=log)", "cmd, env=env, stderr=log)", AP, "prompt_and_configuration"),
    ("cmd, cwd=tmp, env=env, stderr=log)", "cmd, cwd=tmp, env=env)", AP, "kept_as_a_log"),
    # nothing but that: its messages, arguments, variables, folder and open files, and the check of its file before it starts
    ("a = act(obs, info)", 'a = act(obs, {**info, "unit_cost": storegym.load_world(world).true.c})', AP, "each_morning_the_arm_hears"),
    ('morning = {"obs": obs, "info": info}', 'morning = {"obs": obs, "info": info, "day": context["day"]}', AP, "each_morning_the_arm_hears"),
    ('"seed": arm_seed(world, seed)})', '"seed": arm_seed(world, seed), "unit_cost": world["skus"]["unit_cost"]})', AP, "the_first_message_is"),
    ('"-P", "-m", "experiments.evaluate", "--arm-process"', '"-m", "experiments.evaluate", "--arm-process"', AP, "arguments_and_variables"),
    ('"PYTHONDONTWRITEBYTECODE": "1",', "", AP, "arguments_and_variables"),
    ("{os.pathsep}{ROOT / 'src'}", "", AP, "arguments_and_variables"),
    ("cmd, cwd=tmp, env=env, stderr=log)", "cmd, cwd=tmp, env=env, stderr=log, close_fds=False)", AP, "arguments_and_variables"),
    ("            Path(tmp, name).write_bytes(text.encode())\n",
     '            Path(tmp, name).write_bytes(text.encode())\n        Path(tmp, "more").touch()\n', AP, "arms_folder_holds"),
    ("    check_files(arm, [path])\n", "", AP, "imports_the_runner_or_the_harness"),
    # the episode's own process, in which the three reference arms play
    ('PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0"', 'PYTHONDONTWRITEBYTECODE="1"', AP, "changes_the_store"),
    ('PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0"', 'PYTHONHASHSEED="0"', AP, "changes_the_store"),
    # the record of it
    ('"parent_command": sys.orig_argv', '"parent_command": sys.argv', AP, "runners_record"),
    ('if context["day"] == 0:', "if True:", AP, "runners_record or own_record"),
    ('"day": -1, "days"', '"day": 0, "days"', AP, "a_calls_world_seed"),
    ("files[name] = sha256(code[name].read_bytes())", "pass", EV, "raw_inputs"),
    (PROCESS + SKUS + RECORD, SKUS + RECORD + PROCESS, EV, "without_its_line_by_sku"),
    # what comes back
    ("                    check_files(arm, [code[name]])\n", "", AP, "static_check_still"),
    ('if not set(last["code"]) <= code.keys():', "if False:", EV, "not_repeated"),
    ("if back.keys() != keys:", "if False:", EV, "not_repeated"),
    ("gives another answer than {sorted(keys)}", "gives another answer than {sorted(keys)}: {sorted(back)}", EV, "not_repeated"),
    ("if not (whole(counts) and set(counts) == set(names)):", "if False:", EV, "5_1s_names"),
    ("return type(x) is int and x >= 0 or", "return isinstance(x, (int, float)) and x >= 0 or", EV, "5_1s_names"),
    ("return type(x) is int and x >= 0 or", "return isinstance(x, int) and x >= 0 or", EV, "5_1s_names"),
    ("if said := log.read():", "if (said := log.read()) is not None:", EV, "without_a_score"),
    ('"arm.log", "ab")', '"arm.log", "wb")', AP, "kept_as_a_log"),
    ("stderr=log if arm in PRIVILEGED else err)", "stderr=err)", EV, "in_no_error"),
    ("        finally:\n            log.seek(0)\n", "        else:\n            log.seek(0)\n", AP, "kept_as_a_log"),
    ("train_seed=a.train_seed, secrets=", "train_seed=None, secrets=", AP, "input_counts_are_what"),
    # the three reference arms and the clean process
    ("if arm in PRIVILEGED and not again else None", "if arm in PRIVILEGED else None", AP, "changes_the_store and demand"),
    ('        rec["privileged"] = again["privileged"]', "        pass", AP, "plays_as_it_did and oracle"),
    ("            check_modules(arm, set(sys.modules) - loaded)", "            pass", EV, "imported_later"),
    ('one(again=d.pop("again")) != d:', 'not one(again=d.pop("again")):', AP, "changes_the_store"),
    ('one(again=d.pop("again")) != d:', 'one(again=d.pop("again"))["record_sha256"] != d["record_sha256"]:', AP, "changes_the_store and summary"),
    ('one(again=d.pop("again")) != d:', 'one(again=d.pop("again"))["summary"] != d["summary"]:', AP, "changes_the_store and figures"),
    # profit_before_tail, and the run's folder by its true path
    ("TAIL = 28 ", "TAIL = 27 ", AP, "profit_before_tail"),
    ('rec["reward"][:-TAIL].sum()', 'rec["reward"][:TAIL].sum()', AP, "profit_before_tail"),
    ("if T > TAIL else None", "if T >= TAIL else None", AP, "profit_before_tail"),
    ('true_path(run_dir), true_path(lab / "results")', 'run_dir.resolve(), (lab / "results").resolve()', RR, "second_name"),
    ("    if not folder.exists(): ", "    if False: ", AP, "honest_run_is_not_refused"),
]


def judge(old, new, file, names):
    """pytest's exit status and the tests that failed, in a copy of the checkout in which new stands for old."""
    with tempfile.TemporaryDirectory(prefix="breaks_t42d_") as copy:
        for f in ("experiments", "src", "tests", "configs", "prompts", "tools", "docs", "harness"):
            shutil.copytree(ROOT / f, Path(copy, f), ignore=shutil.ignore_patterns("__pycache__", "sft"))
        for f in ("h", "pyproject.toml", ".gitignore"):
            shutil.copy(ROOT / f, copy)
        text = Path(copy, RUNNER).read_text()
        if text.count(old) != 1:
            raise ValueError(f"break {old!r}: its text occurs {text.count(old)} times, not once")
        Path(copy, RUNNER).write_text(text.replace(old, new))
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-rf", "-p", "no:cacheprovider", file, "-k", names],
                           cwd=copy, capture_output=True, text=True, timeout=1800, check=False)
    failed = [x.split(" - ")[0].partition("::")[2] for x in r.stdout.splitlines() if x.startswith("FAILED ")]
    return {"exit": r.returncode, "failed": failed, **({} if r.returncode in (0, 1) else {"said": (r.stdout + r.stderr)[-600:]})}


def main():
    text = (ROOT / RUNNER).read_text()
    if wrong := {old: text.count(old) for old, *_ in BREAKS if text.count(old) != 1}:  # before the pool, which waits for ever on an exit in it
        raise SystemExit(f"these texts must occur exactly once in {RUNNER}: {wrong}")
    same = sorted({(file, names) for *_, file, names in BREAKS})
    with ThreadPool(3) as pool:
        base = pool.starmap(judge, [("import argparse\n", "import argparse\n", file, names) for file, names in same])
        if any(r["exit"] for r in base):
            raise SystemExit(f"the unchanged copy does not pass, so no break can be judged: {[r for r in base if r['exit']]}")
        print(f"the unchanged copy passes all {len(same)} selections", flush=True)
        res = []
        for (old, new, *_), r in zip(BREAKS, pool.starmap(judge, BREAKS), strict=True):
            res.append({"old": old, "new": new, **r, "verdict": {0: "survived", 1: "caught"}.get(r["exit"], "error")})
            print(res[-1]["verdict"], "|", *old.split()[:9], "->", *new.split()[:9], "|", *r["failed"], flush=True)
    count = {v: sum(r["verdict"] == v for r in res) for v in ("caught", "survived", "error")}
    Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps({
        "metrics": {"breaks": len(res), **count, "selections_passed_unchanged": len(same)},
        "sha256": {f: sha256((ROOT / f).read_bytes()).hexdigest() for f in (RUNNER, AP, EV, RR)}, "breaks": res}, indent=1) + "\n")
    sys.exit(count["caught"] != len(res))


if __name__ == "__main__":
    main()
