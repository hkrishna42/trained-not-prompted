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
DOUBLED, INPUT, INPUT_TOO = ("test_where_e_was_doubled_the_three_scores_are_still_the_pilots", "test_the_pilots_trainings_are_inputs_where_e_was_doubled",
                             "test_and_where_it_was_not")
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
AGAIN_0, ON_FILE, NO_REPEAT = ("test_attempt_0_run_again_late_is_judged_against_the_version_kept_by_then", "test_the_verdicts_on_file_before_it_stay",
                               "test_an_attempt_0_that_started_late_and_is_no_repeat")
Q4, Q5, Q6 = ("test_reading_Q4_attempt_0s_runs_on_both_sides_of_a_later_attempt", "test_reading_Q5_ppos_attempt_0_run_again_late",
              "test_reading_Q6_one_that_was_broken_off_is_no_third_crash")
IMPORTED = "test_a_run_that_was_imported_stands_where_it_started"
HOLES, STALE_NUMBER = "test_numbers_that_no_repeat_explains", "test_a_stale_attempt_keeps_its_number_until_its_repeat"
BROKEN, BETWEEN, BROKEN_0, CALLED = ("test_a_run_that_was_broken_off_waits", "test_one_between_crashes_ends_the_row",
                                     "test_an_attempt_0_that_was_broken_off_is_not_said_to_have_crashed", "test_what_may_stand_under_crashes")
HELD, HELD_0, ALL_HELD, UNSCORED = ("test_the_pilots_trainings_are_held_to_the_bound", "test_the_one_with_seed_0_too_where_e_was_doubled",
                                    "test_all_of_them_are_counted_where_e_was_doubled", "test_the_pilot_is_read_and_held_before_a_version_is_scored")
STALE = "test_a_stale_training_of_the_pilot_feeds_no_threshold"
CODE_PPO, CODE_PILOT, CODE_PTO = ("test_a_version_of_ppo_with_other_code", "test_a_training_of_the_pilot_with_other_code", "test_a_version_of_pto_with_other_code_in_one_episode")
SIM, SIM_REFERENCE = "test_a_run_under_another_freeze_of_the_simulator", "test_a_reference_arm_under_another_freeze_of_the_simulator"
EACH, USED, NAIVE, OTHER_FREEZE = ("test_each_later_training_is_held_against_the_pilots_configuration", "test_a_training_that_used_more_than_e",
                                   "test_a_reading_beside_another_run_of_naive", "test_a_fit_after_the_freeze_of_another_arm_alone")
LEFT, LEFT_PPO, NAMED = ("test_every_run_of_the_arm_that_is_no_attempt_is_listed", "test_the_pilots_other_trainings_are_listed_as_what_they_are",
                         "test_a_decision_names_the_run_and_the_arm")
AUDIT, TOO_EARLY, STOPPED, FROZEN = ("test_the_loop_waits_for_an_audit_until_a_decision_has_closed_it", "test_a_decision_before_the_run_ended_closes_nothing",
                                     "test_three_crashes_stop_the_loop_until_a_decision_has_closed_them", "test_no_attempt_starts_while_the_arm_is_frozen")
AS_IT_WAS = "test_the_pilots_own_mode_stays_as_it_was"
KEYS, ARM, EVIDENCE = "test_the_configuration_of_a_loop", "test_the_arm_is_named_for_a_loop_and_for_nothing_else", "test_a_constructed_loop_is_no_evidence"

BREAKS = [  # (point, what, file, old, new, tests that must turn red)
    ("1", "pto and ppo need no line by item", P, "need(line or run.arm not in products.FIVE,", "need(line,", [PTO, PPO]),
    ("1", "the arms that write one still do", P, "need(line or run.arm not in products.FIVE,", "need(True,", [LINES]),
    ("1", "each episode is held as a whole", P, "    describe.hold(c, DEV, f)\n", "", [WHOLE, LAST]),
    ("1", "the bounds by item are for those that have items", P, "replace(c, records={k: r for k, r in c.records.items() if k in items})", "c", [PTO, PPO]),
    ("1", "the earlier checkpoints are held too", P, "        hold_the_curves(f, log, c, beside, constructed)\n", "        pass\n", [EARLIER, COUNTED, OTHER_WORLD, HELD, HELD_0]),
    ("1", "and the pilot's trainings beside the loop", P, 'if run.arm == "ppo"), *beside):', 'if run.arm == "ppo"),):', [COUNTED, HELD, HELD_0, ALL_HELD]),
    ("1", "at their last checkpoint too", P, 'if r["checkpoint"] == LAST and run not in beside:', 'if r["checkpoint"] == LAST:', [COUNTED, HELD_0, ALL_HELD]),
    ("1", "on hindsight's world file", P, 'if r["world_sha256"] != top["world_sha256"]:', "if False:", [OTHER_WORLD]),
    ("1", "the last one is held once", P, 'if r["checkpoint"] == LAST and run not in beside:', "if False:", [COUNTED]),
    ("2", "the last checkpoint is scored", P, "LAST = ppo_pilot.CHECKPOINTS[-1]", "LAST = ppo_pilot.CHECKPOINTS[0]", [PPO]),
    ("2", "and it alone", P, 'if r["checkpoint"] == LAST] if ppo', "] if ppo", [PPO]),
    ("2", "every checkpoint was played once, from its own file", P, "        ppo_pilot.curve_records(run)\n", "        pass\n", [ONCE]),
    ("2", "T3.5c's check ends in a refusal", P, "    except SystemExit as e:\n", "    except KeyError as e:\n", [ONCE]),
    ("2", "a version is read without its training seed", P, "key = names[run.id], *R.place(r)[:2], None", "key = names[run.id], *R.place(r)", [PPO]),
    ("3", "c has the training noise of three seeds", P, "return [*scores.values()], beside\n", "return [*scores.values()][:1] * 3, beside\n", [PPO, DOUBLED, SEEDS]),
    ("3", "the term is printed", P, '{"training_noise_term": told["metrics"]["training_noise_term"]}', '{"training_noise_term": told["metrics"]["sigma2_train"]}', [PPO, SEEDS]),
    ("3", "the reading of the pilot is named and an input", P, 'if (read := own.get("pilot")) not in log.runs:', 'if (read := own.get("pilot")) and False:', [READING]),
    ("3", "it is a run of `read`", P, 'if "sigma2_train" not in told["metrics"]:', "if False:", [READING]),
    ("3", "it is a run of kind analysis, and a training is no smoke run", P, 'if (kind := every[name].start["kind"]) not in beside[name]:', "if False:", [READING, SMOKE]),
    ("3", "neither is stale", P, '        if name in config.get("stale", {}):\n', "        if False:\n", [READING]),
    ("3", "it rests on the same reference runs", P, 'and run.id not in told["inputs"]]', "and False]", [ANCHORS, NAIVE]),
    ("3", "of naive too", P, 'if run.arm in ("naive", "oracle") and run.id', 'if run.arm in ("oracle",) and run.id', [NAIVE]),
    ("3", "none of its inputs is stale", P, 'if name in log.config["stale"] | own.get("stale", {})]:', "if False]:", [STALE]),
    ("3", "by the arm's own list either", P, 'if name in log.config["stale"] | own.get("stale", {})]:', 'if name in log.config["stale"]]:', [STALE]),
    ("3", "dev_records is not asked for the reading", P, "[x for x in inputs if x not in beside]", "inputs", [PPO, OFFICIAL]),
    ("3", "nor for a training", P, ' or x in every and every[x].arm == "ppo"}', "}", [OFFICIAL]),
    ("3", "the pilot's trainings are inputs", P, "for k, name in enumerate(trained) if name not in log.runs]", "for k, name in enumerate(trained) if False]", [INPUT, INPUT_TOO]),
    ("3", "not the one with seed 0 alone", P, "for k, name in enumerate(trained) if name not in log.runs]", "for k, name in enumerate(trained[:1]) if name not in log.runs]", [INPUT, INPUT_TOO]),
    ("3", "which run attempt 0 is", P, "if start and (start == first) == doubled:", "if False:", [NEW_RUN, SAME_RUN]),
    ("3", "a new one where E was doubled", P, "if start and (start == first) == doubled:", "if start and start != first and not doubled:", [NEW_RUN]),
    ("3", "the pilot's where it was not", P, "if start and (start == first) == doubled:", "if start and start == first and doubled:", [SAME_RUN]),
    ("3", "where E was doubled the pilot's training is no version", P, "trained[0 if doubled else 1:]]", "trained[1:]]", [DOUBLED, HELD_0, ALL_HELD]),
    ("3", "the new one trained the pilot's file", P, 'if run.id == start and made["files"]', 'if False and made["files"]', [NEW_FILE]),
    ("3", "E from now on", P, 'told["metrics"]["E_from_now_on"]', 'told["metrics"]["E"]', [DOUBLED]),
    ("3", "every version was trained with it", P, 'if made["config"]["store_days"] != E:', "if False:", [OTHERWISE]),
    ("3", "and used no more", P, 'if (used := made["metrics"]["store_days"]) > E:', "if False:", [USED]),
    ("3", "each version, and not the last alone", P, "        if odd := sorted(k for k in ours.keys() | theirs.keys()",
     '        if run is [x for x in log.runs.values() if x.arm == "ppo"][-1] and sorted(k for k in ours.keys() | theirs.keys()', [EACH]),
    ("3", "and with the pilot's configuration", P, "if ours.get(k) != theirs.get(k)):", "if False):", [OTHERWISE, EACH]),
    ("3", "its files by content", P, "for x in of.items() if x[0] not in", "for x in of.items() if False and x[0] not in", [CONTENT]),
    ("3", "but for how many play side by side", P, 'if k not in ("store_days", "side_by_side")', 'if k != "store_days"', [SIDE]),
    ("3", "no threshold before a version is scored", P, 'if arm == "ppo" and (scored or own.get("pilot"))', 'if arm == "ppo"', [ALONE]),
    ("3", "but one where the pilot is named", P, 'if arm == "ppo" and (scored or own.get("pilot"))', 'if arm == "ppo" and scored', [UNSCORED]),
    ("4", "the paired form for heuristic and pto", P, "else (keep.PAIRED, [])", "else ([0.40, 0.42, 0.47], [])", [HEURISTIC, PTO]),
    ("4", "the fits have the seeds 1 and 2", P, "if fits and (fits.keys()", "if False and (fits.keys()", [TWO]),
    ("4", "each a run of its own", P, ' or fits["1"] == fits["2"]):', "):", [TWO]),
    ("4", "of kind dev", P, 'if run.arm != arm or run.start["kind"] != "dev":', "if run.arm != arm:", [TWO]),
    ("4", "of this arm", P, 'if run.arm != arm or run.start["kind"] != "dev":', 'if run.start["kind"] != "dev":', [TWO]),
    ("4", "and an input", P, "if gone := [name for name in fits.values() if name not in log.runs]:", "if gone := []:", [TWO]),
    ("4", "made after a freeze", P, "if not freeze or not run.follows(freeze[0]):", "if freeze and not run.follows(freeze[0]):", [AFTER]),
    ("4", "and not before it", P, "if not freeze or not run.follows(freeze[0]):", "if not freeze:", [AFTER]),
    ("4", "after the last freeze", P, 'f"arm:{arm}"][-1:]', 'f"arm:{arm}"][:1]', [AFTER]),
    ("4", "of this arm", P, 'e["type"] == "freeze" and e["data"]["name"] == f"arm:{arm}"][-1:]', 'e["type"] == "freeze" and e["data"]["name"].startswith("arm:")][-1:]', [OTHER_FREEZE]),
    ("4", "they are no attempts", P, "verdicts(page, log, tried, rows, pairs, c_of, own, waits)", "verdicts(page, log, tried | fits, rows, pairs, c_of, own, waits)", [THREE]),
    ("4", "and stand in no other table", P, "(*REFERENCES, *scored), pairs", "(*REFERENCES, *scored, *fits), pairs", [THREE]),
    ("4", "the version kept is the fit with seed 0", P, "(kept, *fits), pairs", "(*fits, kept), pairs", [THREE]),
    ("4", "ppo has none", P, '"ppo": OF_A_LOOP | {"pilot"}', '"ppo": OF_A_LOOP | {"pilot", "fits"}', [NONE]),
    ("5", "a 31st attempt is refused", P, "if n > describe.BUDGET[arm]:", "if False:", [OVER, NUMBERS]),
    ("5", "and the 30th is not", P, "if n > describe.BUDGET[arm]:", "if n >= describe.BUDGET[arm]:", [ENDS]),
    ("5", "three crashes and no fewer", P, "if len(crashes) > 2 and None", "if None", [CRASHES, ALONE]),
    ("5", "attempt 0 is one of the three", P, "if len(crashes) > 2 and None", "if len(crashes) > 3 and None", [CRASHES]),
    ("5", "every attempt that ended is read", P, "named(log, REFERENCES, scored | fits)", "named(log, REFERENCES, {k: v for k, v in (scored | fits).items() if v[0].id in log.runs})", [EVERY]),
    ("6", "one crashed seed makes attempt 0 a crash", P, "if all(run.ok for run in runs)}", "if any(run.ok for run in runs)}", [SEEDS]),
    ("6", "the crashed run says how it ended", P, "failed = [run for run in runs if not run.ok]", "failed = runs", [SEEDS]),
    ("6", "the row says that it takes attempt 0's place", P, 'SAYS["place" if fell else "first"] if kept is None and not zero else ""', '""', [PLACE, AGAIN_0, BROKEN_0]),
    ("6", "and only that row", P, 'if kept is None and not zero else ""', 'if kept is None else ""', [PTO]),
    ("6", "a crash of attempt 0 is said only where there is one", P, 'SAYS["place" if fell else "first"]', 'SAYS["place"]', [AGAIN_0, BROKEN_0]),
    ("7", "the number that is given", P, "given.get(run.id) or next(free)", "next(free)", [LATE]),
    ("7", "is nobody else's", P, "if n not in given.values())", "if True)", [LATE, WAITS]),
    ("7", "no two attempts have one", P, "        if n in tried:\n", "        if False:\n", [NUMBERS]),
    ("7", "a whole number", P, "return type(n) is int and (", "return n == n and (", [NUMBERS]),
    ("7", "from 1 on for an attempt", P, 'n >= 1 if run in found["attempts"]', 'n >= 0 if run in found["attempts"]', [NUMBERS]),
    ("7", "0 for attempt 0", P, 'n == 0 if run in found["attempt_0"]', 'n >= 0 if run in found["attempt_0"]', [NUMBERS]),
    ("7", "for a run of this loop", P, "else run in aside and n >= 0)", "else n >= 0)", [NUMBERS]),
    ("7", "also for one that the fault ended", P, "else run in aside and n >= 0)", "else False)", [WAITS, AGAIN_0]),
    ("7", "and for a stale one", P, 'found["no_attempt"] | found["stale"], sorted', 'found["no_attempt"], sorted', [STALE_NUMBER, NAMED]),
    ("7", "judged in the order of the runs, not of the numbers", P, "key=lambda x: x[1][0].order):", "key=lambda x: x[0]):", [LATE, AGAIN_0, ON_FILE]),
    ("7", "by when they started, not by the ledger's order", P, 'sorted(found["attempts"].values(), key=lambda run: run.order), (n for', '[*found["attempts"].values()], (n for', [IMPORTED]),
    ("7", "attempt 0 among them", P, "key=lambda x: x[1][0].order):", "key=lambda x: (x[0] > 0, x[1][0].order)):", [AGAIN_0, ON_FILE, NO_REPEAT, Q5]),
    ("7", "a lower number is a repeat", P, "        if higher is not None and not any(", "        if False and not any(", [NO_REPEAT, HOLES]),
    ("7", "of a run that had the number", P, "if higher is not None and not any(given.get(x) == n and ", "if higher is not None and not any(", [HOLES]),
    ("7", "and started before the higher one", P, " and run.order < tried[higher][0].order for x", " for x", [NO_REPEAT]),
    ("7", "no attempt between two runs of attempt 0", P, "if zero[0].order < run.order < zero[-1].order]:", "if False]:", [Q4]),
    ("7", "ppo's attempt 0 is not judged late", P, '    if arm == "ppo" and next(iter(tried)):', "    if False:", [Q5]),
    ("7", "no number is left out", P, "    if gone := sorted(set(range(max(tried)))", "    if gone := set() and sorted(set(range(max(tried)))", [HOLES]),
    ("7", "but one that waits for its repeat", P, "- tried.keys() - set(waiting)):", "- tried.keys()):", [WAITS, STALE_NUMBER]),
    ("7", "which the loop says", P, '[SAYS["again"].format(n) for n in waiting]', "[]", [STALE_NUMBER]),
    ("7", "none starts while the arm is frozen", P, '[-1:] == ["freeze"]]:', "[-1:] == []]:", [FROZEN]),
    ("7", "after a freeze was lifted one may", P, 'if e["type"] in ("freeze", "freeze_lift") and', 'if e["type"] == "freeze" and', [FROZEN]),
    ("10.4", "a run that was broken off is no crash", P, "broken = own is not None and how.startswith(BROKEN_OFF) and run.id not in called", "broken = False", [BROKEN, Q6, BETWEEN, BROKEN_0]),
    ("10.4", "without an end", P, 'BROKEN_OFF = ("no end on record", "a signal")', 'BROKEN_OFF = ("a signal",)', [BROKEN, BETWEEN, BROKEN_0]),
    ("10.4", "or by a signal", P, 'BROKEN_OFF = ("no end on record", "a signal")', 'BROKEN_OFF = ("no end on record",)', [BROKEN, Q6, CALLED]),
    ("10.4", "it ends the row of crashes", P, "crashes.append(None if broken else how)", "crashes.extend([] if broken else [how])", [BETWEEN]),
    ("10.4", "the loop says that it waits", P, 'waits += [SAYS["broken"].format(name, run.id)] if broken else []', "waits += []", [BROKEN, Q6, BETWEEN, BROKEN_0]),
    ("10.4", "a decision can call it a crash", P, "how.startswith(BROKEN_OFF) and run.id not in called", "how.startswith(BROKEN_OFF)", [Q6, SEEDS]),
    ("10.4", "only a run that was broken off", P, 'if not run or what == "crashes" and (', 'if not run or what == "crashes" and False and (', [CALLED]),
    ("4.2", "a run that ended ok is none", P, "(run.ok or not R.shows(", "(not R.shows(", [CALLED]),
    ("4.2", "a stop stays until a decision", P, "        waits = [*waits, *asks]\n", "        waits = asks\n", [AUDIT, STOPPED]),
    ("4.2", "which closes it", P, "for run in runs if run.id in closed), None)):", "for run in runs if False), None)):", [AUDIT, STOPPED]),
    ("4.2", "and nothing else", P, "    if closed:\n        raise R.Refused(f\"`closed` names", "    if False:\n        raise R.Refused(f\"`closed` names", [STOPPED]),
    ("4.2", "filed after the run's end", P, "if what == \"closed\" and not (run.end and run.ended_before(d)):", "if False:", [TOO_EARLY]),
    ("4.2", "three crashes stay too", P, "and (own is not None or len(crashes) == len(tried)):", "and len(crashes) == len(tried):", [STOPPED, AS_IT_WAS]),
    ("4.2", "but not in the pilot's mode", P, "and (own is not None or len(crashes) == len(tried)):", "and True:", [AS_IT_WAS]),
    ("4.2", "no other code", P, "    same_code(log, arm, own, constructed)\n", "", [CODE_PPO, CODE_PILOT, CODE_PTO, SIM, SIM_REFERENCE, CONTENT]),
    ("4.2", "in any episode", P, 'for x in R.lines(run.folder / "arm_process.jsonl", constructed)]', 'for x in R.lines(run.folder / "arm_process.jsonl", constructed)[:1]]', [CODE_PTO]),
    ("4.2", "nor another simulator", P, '{("the freeze sim", run.start["freezes"].get("sim"))}', "set()", [SIM, SIM_REFERENCE]),
    ("4.2", "for the reference arms too", P, "if run.arm in (arm, *REFERENCES)), key", "if run.arm == arm), key", [SIM_REFERENCE]),
    ("4.2", "but the arm's own file", P, 'if x[0] not in (OWN[arm], run.start.get("config"))}', 'if x[0] != run.start.get("config")}', [PTO, PPO]),
    ("4.2", "and ppo's configuration file", P, 'if x[0] not in (OWN[arm], run.start.get("config"))}', "if x[0] != OWN[arm]}", [SIDE, DOUBLED]),
    ("4.2", "a decision lets other code pass", P, "if digest not in excused):", "if True):", [CODE_PPO]),
    ("4.2", "if it holds the hash", P, "if digest not in \"{title} {choice}\"", "if False and digest not in \"{title} {choice}\"", [CODE_PPO]),
    ("left out", "every run is listed", P, "    left_out(page, log, arm, own, tried, beside)\n", "", [LEFT, LEFT_PPO]),
    ("left out", "with its reason", P, 'why.get(run.id) or f"of kind', 'f"of kind', [LEFT, LEFT_PPO]),
    ("left out", "and its decision", P, '"decision": by.get(run.id, "")', '"decision": ""', [LEFT, LEFT_PPO]),
    ("left out", "a decision names the run", P, "    if run.id not in (text :=", "    if False and run.id not in (text :=", [CALLED, AUDIT]),
    ("left out", "and the arm or the run's task", P, 'and (not d["task"] or d["task"] != run.start.get("task")):', "and False:", [NAMED]),
    ("left out", "the run's own task and no other", P, 'and (not d["task"] or d["task"] != run.start.get("task")):', 'and not d["task"]:', [NAMED]),
    ("left out", "asked of each run that is set aside", P, "    for run in aside.values():\n        named_by(", "    for run in ():\n        named_by(", [NAMED]),
    ("program", "an unknown key is refused", P, "if odd := sorted(own.keys() - LOOPS[arm]):", "if odd := []:", [KEYS, NONE]),
    ("program", "--arm belongs to loop", P, 'if (a.mode == "loop") != bool(a.arm):', "if False:", [ARM]),
    ("program", "loop is a run of kind analysis", P, '"loop": ("analysis",)', '"loop": ("analysis", "dev")', [ARM]),
    ("program", "a constructed result.json is no evidence", P, "return R.evidence([json.loads(file.read_text())], file, constructed)[0]", "return json.loads(file.read_text())", [EVIDENCE]),
]

if __name__ == "__main__":
    runner.CODE, runner.TESTS, runner.BREAKS = "analysis", "analysis/tests/test_loop.py", BREAKS
    runner.main(sys.argv[1:])
