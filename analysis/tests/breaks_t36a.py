"""Deliberate breaks for the mode `loop` of analysis/pilot.py (T3.6a). Not a test module: pytest does not collect it. Run it under ./h run exec, from a checkout
whose code and tests are committed:

    uv run --locked --no-editable python analysis/tests/breaks_t36a.py [--jobs N]

Each break takes one rule of docs/review_responses/T3.6a-expected.md out of the program, in a clone of the last commit, and names the tests of test_loop.py that
must turn red. The first column is the point of the task's acceptance, or "program". The runner is T2.4a's (tests/calibration/breaks_t24a.py): a break is caught
when all of its tests pass on the unchanged clone and fail on the break. $HARNESS_RUN_DIR/result.json lists every break."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2] / "tests" / "calibration"))
import breaks_t24a as runner

P = "pilot.py"
HEURISTIC, PTO, PPO = "test_the_heuristics_loop_goes_on_from_the_pilots", "test_ptos_loop", "test_ppos_loop"
WHOLE, LAST = "test_an_episode_of_pto_is_held_to_the_bound_as_a_whole", "test_an_episode_of_ppos_last_checkpoint_above_the_bound"
EARLIER, COUNTED, OTHER_WORLD = ("test_reading_Q1_an_earlier_checkpoint_above_the_bound", "test_every_checkpoint_is_counted_as_held",
                                 "test_an_earlier_checkpoint_on_another_world_file")
LINES, ONCE = "test_the_heuristic_still_needs_its_lines_by_item", "test_a_training_whose_checkpoints_were_not_all_played_once_from_their_own_file"
DOUBLED, INPUT = "test_where_e_was_doubled_the_three_scores_are_still_the_pilots", "test_the_pilots_training_is_an_input_where_e_was_doubled"
NEW_RUN, SAME_RUN, NEW_FILE = ("test_which_run_attempt_0_is", "test_which_run_attempt_0_is_where_e_was_not_doubled", "test_the_new_attempt_0_trained_the_pilots_file")
OTHERWISE, CONTENT, SIDE = ("test_an_attempt_that_was_trained_otherwise_than_the_pilot", "test_a_file_of_the_configuration_with_another_content",
                            "test_how_many_episodes_were_played_side_by_side_does_not_matter")
READING, ANCHORS, OFFICIAL, SMOKE = ("test_the_run_that_read_the_pilot", "test_a_reading_beside_other_runs_of_the_reference_arms", "test_a_pilot_that_was_official",
                                     "test_a_smoke_run_is_no_attempt_0")
THREE, TWO, AFTER, NONE = ("test_the_three_fits_of_the_frozen_version_decide_nothing", "test_which_two_fits_may_stand_there", "test_the_fits_are_made_after_the_freeze",
                           "test_ppo_has_no_further_fits")
ENDS, OVER, CRASHES, EVERY = ("test_the_loop_ends_with_30_attempts", "test_reading_Q2_a_31st_attempt_is_refused", "test_three_crashes_in_a_row",
                              "test_every_attempt_that_ended_is_read")
PLACE, ALONE, SEEDS = ("test_the_first_version_that_is_scored_takes_the_place_of_an_attempt_0_that_crashed", "test_attempt_0_crashed_and_nothing_else_has_run",
                       "test_a_ppo_whose_attempt_0_crashed_for_one_of_its_seeds")
LATE, WAITS, NUMBERS = ("test_an_attempt_that_is_run_again_late_keeps_its_number", "test_a_number_waits_for_the_run_that_is_made_again", "test_the_numbers_that_may_be_given")
KEYS, ARM, EVIDENCE = "test_the_configuration_of_a_loop", "test_the_arm_is_named_for_a_loop_and_for_nothing_else", "test_a_constructed_loop_is_no_evidence"

BREAKS = [  # (point, what, file, old, new, tests that must turn red)
    ("1", "pto and ppo need no line by item", P, "need(line or run.arm not in products.FIVE,", "need(line,", [PTO, PPO]),
    ("1", "the arms that write one still do", P, "need(line or run.arm not in products.FIVE,", "need(True,", [LINES]),
    ("1", "each episode is held as a whole", P, "    describe.hold(c, DEV, f)\n", "", [WHOLE, LAST]),
    ("1", "the bounds by item are for those that have items", P, "replace(c, records={k: r for k, r in c.records.items() if k in items})", "c", [PTO, PPO]),
    ("1", "the earlier checkpoints are held too", P, "        hold_the_curves(f, log, c, constructed)\n", "        pass\n", [EARLIER, COUNTED, OTHER_WORLD]),
    ("1", "on hindsight's world file", P, 'if r["world_sha256"] != top["world_sha256"]:', "if False:", [OTHER_WORLD]),
    ("1", "the last one is held once", P, '            if r["checkpoint"] == LAST:\n', "            if False:\n", [COUNTED]),
    ("2", "the last checkpoint is scored", P, "LAST = ppo_pilot.CHECKPOINTS[-1]", "LAST = ppo_pilot.CHECKPOINTS[0]", [PPO]),
    ("2", "and it alone", P, 'if r["checkpoint"] == LAST] if ppo', "] if ppo", [PPO]),
    ("2", "every checkpoint was played once, from its own file", P, "        ppo_pilot.curve_records(run)\n", "        pass\n", [ONCE]),
    ("2", "T3.5c's check ends in a refusal", P, "    except SystemExit as e:\n", "    except KeyError as e:\n", [ONCE]),
    ("2", "a version is read without its training seed", P, "key = names[run.id], *R.place(r)[:2], None", "key = names[run.id], *R.place(r)", [PPO]),
    ("3", "c has the training noise of three seeds", P, "    return [*scores.values()]\n", "    return [*scores.values()][:1] * 3\n", [PPO, DOUBLED, SEEDS]),
    ("3", "the term is printed", P, '{"training_noise_term": told["metrics"]["training_noise_term"]}', '{"training_noise_term": told["metrics"]["sigma2_train"]}', [PPO, SEEDS]),
    ("3", "the reading of the pilot is named and an input", P, "    if read not in log.runs:\n", "    if False:\n", [READING]),
    ("3", "it is a run of `read`", P, 'if "sigma2_train" not in told["metrics"]:', "if False:", [READING]),
    ("3", "it is a run of kind analysis, and a training is no smoke run", P, 'if (kind := every[name].start["kind"]) not in beside[name]:', "if False:", [READING, SMOKE]),
    ("3", "neither is stale", P, '        if name in config.get("stale", {}):\n', "        if False:\n", [READING]),
    ("3", "it rests on the same reference runs", P, 'and run.id not in told["inputs"]]', "and False]", [ANCHORS]),
    ("3", "dev_records is not asked for the reading", P, "[x for x in inputs if x not in beside]", "inputs", [PPO, OFFICIAL]),
    ("3", "nor for a training", P, ' or x in every and every[x].arm == "ppo"}', "}", [OFFICIAL]),
    ("3", "the pilot's training is an input", P, "    if first not in log.runs:\n", "    if False:\n", [INPUT]),
    ("3", "which run attempt 0 is", P, "if start and (start == first) == doubled:", "if False:", [NEW_RUN, SAME_RUN]),
    ("3", "a new one where E was doubled", P, "if start and (start == first) == doubled:", "if start and start != first and not doubled:", [NEW_RUN]),
    ("3", "the pilot's where it was not", P, "if start and (start == first) == doubled:", "if start and start == first and doubled:", [SAME_RUN]),
    ("3", "where E was doubled the pilot's training is no version", P, "        log.runs.pop(first)\n", "        pass\n", [DOUBLED]),
    ("3", "the new one trained the pilot's file", P, 'if run.id == start and own["files"]', 'if False and own["files"]', [NEW_FILE]),
    ("3", "E from now on", P, 'told["metrics"]["E_from_now_on"]', 'told["metrics"]["E"]', [DOUBLED]),
    ("3", "every version was trained with it", P, 'if own["config"]["store_days"] != E:', "if False:", [OTHERWISE]),
    ("3", "and with the pilot's configuration", P, "if ours.get(k) != theirs.get(k)):", "if False):", [OTHERWISE, CONTENT]),
    ("3", "by content", P, "[files.get(x) for x in (v if isinstance(v, list) else [v])]", "None", [CONTENT]),
    ("3", "but for how many play side by side", P, 'if k not in ("store_days", "side_by_side")', 'if k != "store_days"', [SIDE]),
    ("3", "no threshold before a version is scored", P, 'if arm == "ppo" and (scored or own.get("pilot"))', 'if arm == "ppo"', [ALONE]),
    ("4", "the paired form for heuristic and pto", P, 'own.get("pilot")) else keep.PAIRED', 'own.get("pilot")) else [0.40, 0.42, 0.47]', [HEURISTIC, PTO]),
    ("4", "the fits have the seeds 1 and 2", P, "if fits and (fits.keys()", "if False and (fits.keys()", [TWO]),
    ("4", "each a run of its own", P, ' or fits["1"] == fits["2"]):', "):", [TWO]),
    ("4", "of kind dev", P, 'if run.arm != arm or run.start["kind"] != "dev":', "if run.arm != arm:", [TWO]),
    ("4", "of this arm", P, 'if run.arm != arm or run.start["kind"] != "dev":', 'if run.start["kind"] != "dev":', [TWO]),
    ("4", "and an input", P, "if gone := [name for name in fits.values() if name not in log.runs]:", "if gone := []:", [TWO]),
    ("4", "made after a freeze", P, "if not freeze or not run.follows(freeze[0]):", "if freeze and not run.follows(freeze[0]):", [AFTER]),
    ("4", "and not before it", P, "if not freeze or not run.follows(freeze[0]):", "if not freeze:", [AFTER]),
    ("4", "after the last freeze", P, 'f"arm:{arm}"][-1:]', 'f"arm:{arm}"][:1]', [AFTER]),
    ("4", "they are no attempts", P, "verdicts(page, log, tried, rows, pairs, c_of)", "verdicts(page, log, tried | fits, rows, pairs, c_of)", [THREE]),
    ("4", "and stand in no other table", P, "(*REFERENCES, *scored), pairs", "(*REFERENCES, *scored, *fits), pairs", [THREE]),
    ("4", "the version kept is the fit with seed 0", P, "(kept, *fits), pairs", "(*fits, kept), pairs", [THREE]),
    ("4", "ppo has none", P, '"ppo": OF_ATTEMPT_0 | {"pilot"}', '"ppo": OF_ATTEMPT_0 | {"pilot", "fits"}', [NONE]),
    ("5", "a 31st attempt is refused", P, "if n > describe.BUDGET[arm]:", "if False:", [OVER, NUMBERS]),
    ("5", "and the 30th is not", P, "if n > describe.BUDGET[arm]:", "if n >= describe.BUDGET[arm]:", [ENDS]),
    ("5", "three crashes and no fewer", P, "if len(crashes) > 2 and None", "if None", [CRASHES, ALONE]),
    ("5", "attempt 0 is one of the three", P, "if len(crashes) > 2 and None", "if len(crashes) > 3 and None", [CRASHES]),
    ("5", "every attempt that ended is read", P, "named(log, REFERENCES, scored | fits)", "named(log, REFERENCES, {k: v for k, v in (scored | fits).items() if v[0].id in log.runs})", [EVERY]),
    ("6", "one crashed seed makes attempt 0 a crash", P, "if all(run.ok for run in runs)}", "if any(run.ok for run in runs)}", [SEEDS]),
    ("6", "the crashed run says how it ended", P, "next(run for run in runs if not run.ok)", "runs[0]", [SEEDS]),
    ("6", "the row says that it takes attempt 0's place", P, 'SAYS["place"] if crashes and kept is None else ""', '""', [PLACE]),
    ("6", "and only that row", P, 'SAYS["place"] if crashes and kept is None else ""', 'SAYS["place"] if kept is None else ""', [PTO]),
    ("7", "the number that is given", P, "n = given.get(run.id) or next(free)", "n = next(free)", [LATE]),
    ("7", "is nobody else's", P, "if n not in given.values())", "if True)", [LATE, WAITS]),
    ("7", "no two attempts have one", P, 'if before := tried.get(name := f"{arm}, attempt {n}"):', 'name = f"{arm}, attempt {n}"\n        if before := []:', [NUMBERS]),
    ("7", "a whole number from 1 on", P, " or type(n) is not int or n < 1]:", "]:", [NUMBERS]),
    ("7", "for a run of this loop", P, 'if run not in found["attempts"] | found["no_attempt"] or', "if", [NUMBERS]),
    ("7", "also for one that the fault ended", P, 'if run not in found["attempts"] | found["no_attempt"] or', 'if run not in found["attempts"] or', [WAITS]),
    ("7", "judged in the order of the runs, not of the numbers", P, "        tried[name] = [run]\n    return tried\n", "        tried[name] = [run]\n    return dict(sorted(tried.items()))\n", [LATE]),
    ("program", "an unknown key is refused", P, "if odd := sorted(own.keys() - LOOPS[arm]):", "if odd := []:", [KEYS, NONE]),
    ("program", "--arm belongs to loop", P, 'if (a.mode == "loop") != bool(a.arm):', "if False:", [ARM]),
    ("program", "loop is a run of kind analysis", P, '"loop": ("analysis",)', '"loop": ("analysis", "dev")', [ARM]),
    ("program", "a constructed result.json is no evidence", P, "return R.evidence([json.loads(file.read_text())], file, constructed)[0]", "return json.loads(file.read_text())", [EVIDENCE]),
]

if __name__ == "__main__":
    runner.CODE, runner.TESTS, runner.BREAKS = "analysis", "analysis/tests/test_loop.py", BREAKS
    runner.main(sys.argv[1:])
