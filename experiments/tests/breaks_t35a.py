"""Deliberate breaks of T3.5a's conditions in experiments/evaluate.py, made and judged as breaks_t42d.py says. Not a test module.
Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/breaks_t35a.py"""
from multiprocessing.pool import ThreadPool

import breaks_t42d as kit

TS, TC = "experiments/tests/test_train_seed.py", "experiments/tests/test_compiled.py"
TB, AP = "tests/runner/test_bytecode.py", "tests/runner/test_arm_process.py"
NEEDED = "if (a.arm in TRAINED) != (a.train_seed is not None):"
GIVEN = "        if checkpoint:\n            Path(tmp, CHECKPOINT).write_bytes(checkpoint)\n"
HASHED = '''        own, (cmd, env) = arm_path(arm), arm_start(arm, tmp)
        files = {str(own.relative_to(ROOT)): own, **{f.name: f for f in Path(tmp).iterdir()}}
        files = {name: sha256(f.read_bytes()) for name, f in files.items()}
'''
LISTED = '(state, name) == ("intact", f"arm:{arm}")'
PLACE = "sys.pycache_prefix if arm in PRIVILEGED else None"
THREADS = 'OMP_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", TMPDIR=tmp)'
kit.AP, kit.EV, kit.RR = TS, TC, TB  # result.json gives the sha256 of these
kit.ThreadPool = lambda _: ThreadPool(2)
kit.BREAKS = [  # old text, new text, test file, the names of the tests that should notice
    (NEEDED, "if a.arm not in TRAINED and a.train_seed is not None:", TS, "does_not_play_without"),
    (NEEDED, "if a.arm in TRAINED and a.train_seed is None:", TS, "no_other_arm"),
    (NEEDED, "if (a.arm in TRAINED) != bool(a.train_seed):", TS, "no_other_arm"),
    # the checkpoint of that seed, under the fixed name, with its sha256
    (GIVEN, "", TS, "seed_that_the_run_names"),
    ('CHECKPOINT = "checkpoint.pt"', 'CHECKPOINT = "7.pt"', TS, "seed_that_the_run_names"),
    (GIVEN + HASHED, HASHED + GIVEN, TS, "seed_that_the_run_names"),
    ('return folder / f"{train_seed}.pt"', 'return max(folder.glob("*.pt"))', TS, "seed_that_the_run_names"),
    ("""folder /= f"{shift['factor']}={shift['value']:g}\"""", "pass", TS, "worlds_shift_level"),
    ("={shift['value']:g}", "", TS, "worlds_shift_level"),
    # another seed in the file: no episode starts
    ("    if stored != train_seed:\n", "    if False:\n", TS, "stores_another_seed"),
    ("for w, f in files.items() if f.is_file()}", "for w, f in [*files.items()][:1] if f.is_file()}", TS, "stores_another_seed"),
    ("weights_only=True", "weights_only=False", TS, "without_running_code"),
    # the runs of the lab
    ("if not test and (gone :=", "if False and (gone :=", TS, "checkpoint_is_missing"),
    ('if filed.get("kind") == "official" and (faults :=', "if False and (faults :=", TS, "freeze_holds"),
    ('    if filed.get("kind") == "official" and lab != ROOT:', "    if False:", TS, "freeze_holds and worktree"),
    (LISTED, 'name == f"arm:{arm}"', TS, "freeze_holds and replaced"),
    (LISTED, 'state == "intact"', TS, "freeze_holds and another_arm"),
    ("            if not any(f.is_relative_to(x) for x in frozen)]", "            if not frozen]", TS, "freeze_holds and code_alone"),
    ("any(f.is_relative_to(x) for x in frozen)", "any(f.parent.is_relative_to(x.parent) for x in frozen)", TS, "freeze_holds and another_seed"),
    ("any(f.is_relative_to(x) for x in frozen)", "f in frozen", TS, "plays_the_frozen"),
    # the checkpoints of a training run
    ("d = one(given=given, checkpoint=checkpoint and base64.b64encode(checkpoint).decode(), ", "d = one(given=given, ", TS, "training_run"),
    # what Python plays is what the sources hold: an arm's, and the runner's own, each where the process that loads them looks
    (f"or other_code(files, {PLACE}))", "or [])", TB, "other_code and own and not date"),
    (PLACE, "sys.pycache_prefix", TB, "other_code and such"),
    (PLACE, "None", TC, "reference_arms"),
    ("own = [here, *Path(", "own = [*Path(", TC, "runners_own_files_are"),
    ('*Path(storegym.__file__).parent.rglob("*.py"), ', "", TB, "other_code and installed"),
    (', *([here.with_name("llm_client.py")] if arm in MODEL_ARMS else [])]', "]", TB, "other_code and client"),
    ('else [here, *(ROOT / "src" / "storegym")', 'else [*(ROOT / "src" / "storegym")', TB, "other_code and elsewhere and not such"),
    ("*other_code(own, sys.pycache_prefix), *other_code(its)}", "*other_code(own, sys.pycache_prefix)}", TB, "other_code and src"),
    ("*other_code(own, sys.pycache_prefix), ", "*other_code(own), ", TC, "runners_own_files_are"),
    ("    if other := compiled_faults(a.arm): ", '    if os.environ.get("HARNESS_RUN_KIND") == "official" and (other := compiled_faults(a.arm)): ',
     TC, "any_kind"),
    ('if not same_code((x := SourceFileLoader("x", str(f))).get_code("x"), x.source_to_code(f.read_bytes(), str(f)))]',
     'if (x := SourceFileLoader("x", str(f))).get_code("x").co_code != x.source_to_code(f.read_bytes(), str(f)).co_code]', TC, "looks_for_it"),
    ("    sys.pycache_prefix, sys.dont_write_bytecode = prefix, True ", "    sys.pycache_prefix = prefix ", TB, "leaves_none and nothing"),
    ("        sys.pycache_prefix, sys.dont_write_bytecode = mine\n", "        pass\n", TC, "looks_for_it"),
    ("    if sys.flags.optimize:\n", "    if False:\n", TB, "asserts"),
    # one thread, in the arm's process and in the episode's
    ('"VECLIB_MAXIMUM_THREADS": "1", ', "", AP, "arguments_and_variables"),
    (THREADS, 'OMP_NUM_THREADS="1", TMPDIR=tmp)', AP, "one_thread"),
    (THREADS, 'VECLIB_MAXIMUM_THREADS="1", TMPDIR=tmp)', AP, "one_thread"),
]

if __name__ == "__main__":
    kit.main()
