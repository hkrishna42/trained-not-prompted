"""Deliberate breaks for the program on the ten final learning curves (T3.14a). Not a test module: pytest does not collect it. Run it under ./h run exec,
from a checkout whose code and tests are committed:

    uv run --locked --no-editable python analysis/tests/breaks_t314a.py [--jobs N]

Each break takes one rule out of analysis/learning_curves.py, in a clone of the last commit, and names the tests that must turn red. Its item is the point
of the acceptance. The runner is T2.4a's (tests/calibration/breaks_t24a.py): a break is caught when all of its tests pass on the unchanged clone and fail
on the break. $HARNESS_RUN_DIR/result.json lists every break."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[2] / "tests" / "calibration"))
import breaks_t24a as runner

F = "learning_curves.py"
READ, POINTS, SAID, REFUSED = ("test_each_seeds_drift_and_reading_on_the_limits_and_beside_them", "test_the_points_of_a_curve", "test_the_sentence_is_one_of_two_and_is_one_claim",
                               "test_curves_that_are_not_the_ten_final_ones_are_refused")
STARTS, NO_NS, SHARES, SHOWN = ("test_the_starts_of_each_seed", "test_a_pair_without_ns_is_left_out_and_listed", "test_the_input_shares_stand_beside_each_point",
                                "test_a_drift_is_printed_so_that_it_shows_its_reading")
BOUND, WORDS = "test_under_the_fallback_the_bound_ends_the_gap", "test_the_words_beside_converged_under_the_fallback"
INPUTS, NO_OTHER = "test_the_inputs_are_all_that_is_read", "test_the_inputs_hold_no_other_run"
ONLY_LINE, OTHER, TWO, GONE = ("test_only_the_line_says_which_anchors_are_read", "test_another_decision_cannot_bring_other_anchors", "test_two_decisions_with_the_line_stop_it",
                               "test_a_superseded_decision_stops_it")
WHOLE, OF_ARM, LATE, NO_LINE = ("test_the_line_is_whole_and_fits_the_runs", "test_a_run_in_the_line_is_of_the_arm_that_it_stands_for", "test_a_line_after_all_trainings_is_late",
                                "test_without_the_line_it_stops")
CLOSED, FIRST, OPEN = ("test_any_training_of_a_final_seed_closes_the_time_for_a_correction", "test_the_first_line_comes_before_any_training_of_a_final_seed", "test_other_runs_close_nothing")
ANY_NAME, NOT_PPO = "test_a_training_closes_the_time_whatever_it_is_filed_as", "test_a_completed_official_training_filed_as_another_arm_stops_it"
STUDY, NO_BOUND, NO_BOUND_HERE = ("test_the_check_wants_the_studys_worlds_and_seeds_in_the_configuration", "test_a_bound_that_is_not_there_stops_the_check",
                                  "test_a_bound_that_is_not_there_stops_the_analysis")
KEYS, STALE, STALE_ELSEWHERE = "test_the_configuration_names_stale_runs_and_nothing_else", "test_a_stale_run_stops_it", "test_a_stale_run_that_is_not_read_does_not"
CAUSE, NO_CAUSE, CORRECTED, SAME_WORLD = ("test_a_mismatch_with_a_cause_leaves_the_curves_in_use_and_is_printed", "test_a_mismatch_that_no_decision_explains_stops_it",
                                          "test_a_cause_that_was_mistyped_can_be_corrected", "test_dev_v1_was_played_on_the_same_version_of_a_world")
IS_THE_LEDGERS, NO_HASH, SPREAD = ("test_a_file_that_is_read_is_the_one_that_the_ledger_has", "test_a_file_without_a_hash_in_the_ledger_is_not_read", "test_the_spread_of_a_drift_over_the_pairs")
CORRECTION, TOO_LATE, NONE_BACK, TAKEN_BACK = ("test_a_line_can_be_corrected_before_the_first_training", "test_a_line_cannot_be_corrected_after_all_trainings",
                                               "test_of_two_lines_none_can_be_taken_back_after_the_first_training", "test_a_line_that_was_only_taken_back_leaves_none")
HOLDS, WRONG, CHECK_FILES, CHECK_FORCE, CHECK_RUN = ("test_the_check_says_that_the_line_holds", "test_the_check_says_what_is_wrong", "test_the_check_reads_the_files_that_the_ledger_has",
                                                     "test_the_check_finds_the_line_in_force", "test_the_check_is_an_analysis_run_of_the_two_anchors")
EVERY_DEV, CONSTRUCTED = "test_every_completed_run_of_dev_v1_agrees", "test_a_constructed_file_is_no_evidence"
NS = 'by_pair.append([(now[pair]["profit"] - low) / d for'
ONE = 'T.need(len(done) == 1 and done[0].campaign == CAMPAIGN and'
SAME = 'T.need(all(r.result[k] == first.result[k] for k in ("files", "config")),'
RECORD = 'r.result["train_seed"] == seed and r.result["files"].get(r.filed["config"]) == r.filed["config_sha"]'
VERSION = 'of_world.setdefault(e["world_id"], e["world_sha256"])'
HASH = 'T.need(R.sha(run.folder / file) == filed if there else file == "arm_process.jsonl" and not filed,'
HELD, FITS, CUT = 'T.need(len(held) == 1,', 'T.need(run in runs and runs[run].arm == arm,', 'if all(r.follows(e) for r in final_trainings(runs))]'
AT_HAND = 'T.need(pair in explained,'

BREAKS = [  # (point of the acceptance, what is taken out, file, old, new, tests that must turn red)
    ("1", "the last point counts", F, 'flatness([x["ns"] for x in curve])', 'flatness([x["ns"] for x in curve[:-1]])', [READ]),
    ("1", "flat is below the limit and not on it", F, '**flatness([x["ns"] for x in curve])', '**{**(f := flatness([x["ns"] for x in curve])), "reading": "flat" if abs(f["delta_flat"]) < 0.0251 else f["reading"]}', [READ]),
    ("1", "beside the limit is flat", F, '**flatness([x["ns"] for x in curve])', '**{**(f := flatness([x["ns"] for x in curve])), "reading": "flat" if abs(f["delta_flat"]) < 0.0224 else "rising" if f["delta_flat"] > 0 else "falling"}', [READ]),
    ("1", "the count has all three", F, '("rising", "flat", "falling")}', '("rising", "falling", "flat")[:2]}', [READ]),
    ("1", "each seed has its own row", F, "for k, s in seeds.items()],\n", "for k, s in list(seeds.items())[1:]],\n", [READ, STARTS]),
    ("1", "a printed drift shows its reading", F, "(abs(float(text)) < DELTA / 2) == (abs(drift) < DELTA / 2) and ", "", [SHOWN]),
    ("1", "a printed drift is 0 only if it is", F, " and (float(text) == 0) == (drift == 0)", "", [SHOWN]),
    ("1", "pairs without NS are listed", F, '"pairs_without_ns": without,', '"pairs_without_ns": [],', [NO_NS]),
    ("2", "converged takes all ten", F, 'count["flat"] == len(SEEDS)', 'count["flat"] >= len(SEEDS) - 1', [SAID]),
    ("2", "a falling curve is not converged", F, 'count["flat"] == len(SEEDS)', 'not count["rising"]', [SAID]),
    ("2", "a rising curve is not converged", F, 'count["flat"] == len(SEEDS)', 'not count["falling"]', [SAID]),
    ("2", "the three numbers in their places", F, "rising for {{rising}}, flat for {{flat}} and falling for {{falling}}", "rising for {{falling}}, flat for {{flat}} and falling for {{rising}}", [SAID]),
    ("2", "the label", F, 'ON = "development worlds"', 'ON = "test worlds"', [READ, SAID]),
    ("2", "the sentence is a claim", F, '"where": "results", "text": sentence}])', '"where": "results", "text": sentence}][:0])', [SAID]),
    ("3", "no more than one completed run", F, ONE, "T.need(done and done[0].campaign == CAMPAIGN and", [REFUSED]),
    ("3", "of train-v1", F, ONE, "T.need(len(done) == 1 and", [REFUSED]),
    ("3", "one set of files", F, 'for k in ("files", "config")),', 'for k in ("config",)),', [REFUSED]),
    ("3", "one configuration", F, 'for k in ("files", "config")),', 'for k in ("files",)),', [REFUSED]),
    ("3", "all ten are compared", F, SAME, SAME.replace("all(", "seed == 103 or all("), [REFUSED]),
    ("3", "the seed on record", F, RECORD, RECORD.split(" and ")[1], [REFUSED]),
    ("3", "the configuration on record", F, RECORD, RECORD.split(" and ")[0], [REFUSED]),
    ("3", "the study's dev worlds and seeds", F, "        T.on_the_studys_worlds(r, index)\n", "", [REFUSED]),
    ("3", "one version of a world, and not of a pair", F, VERSION, 'of_world.setdefault((e["world_id"], e["eval_seed"]), e["world_sha256"])', [REFUSED]),
    ("3", "in all ten runs", F, "first, played, of_world, versions = trained[SEEDS[0]], {}, {}, {}\n    for seed, r in trained.items():\n", "first, played, versions = trained[SEEDS[0]], {}, {}\n    for seed, r in trained.items():\n        of_world = {}\n", [REFUSED]),
    ("3", "no input is left out", F, "T.need(set(inputs) == wanted,", "T.need(set(inputs) >= wanted,", [NO_OTHER]),
    ("3", "and none is too many", F, "T.need(set(inputs) == wanted,", "T.need(set(inputs) <= wanted,", [INPUTS]),
    ("3", "every input is official", F, 'T.need(run.filed["kind"] == "official",', "T.need(True,", ["test_an_anchor_is_an_official_run_that_ended_ok"]),
    ("3", "a constructed configuration is no evidence", F, 'R.evidence([json.loads(Path(env["CONFIG"]).read_text())], env["CONFIG"], constructed)[0]', 'json.loads(Path(env["CONFIG"]).read_text())', [CONSTRUCTED]),
    ("3", "nor a constructed ledger", F, 'R.evidence(harness["read_events"](), "the ledger", constructed)', 'harness["read_events"]()', [CONSTRUCTED]),
    ("3", "nor a constructed run", F, '    R.evidence([run.result, *T.lines(run, "episodes.jsonl")], name, constructed)\n', "", [CONSTRUCTED]),
    ("3", "a run of kind analysis", F, 'T.need(env["RUN_KIND"] == "analysis",', "T.need(True,", ["test_official_records_are_read_only_by_a_run_of_kind_analysis"]),
    ("4", "nothing after its own start is read", F, "events = events[:1 + next(", "events = events[:len(events) + next(", [STARTS]),
    ("5", "it is the last checkpoint that is compared", F, "        last |= {(seed", "        now = {k[1:]: e for k, e in played[seed].items() if k[0] == 1}\n        last |= {(seed", [READ]),
    ("5", "training seed 0 is no input", F, ".get(R.TRAIN_SEED, [\"\"])[0] in map(str, SEEDS)]", ".get(R.TRAIN_SEED, [\"\"])[0]]", [READ]),
    ("6", "the shares are those of the checkpoint", F, "of = T.shares(list(now.values()))", "of = T.shares(list(played[seed].values()))", [SHARES]),
    ("1", "a pair has its own gap", F, NS, 'by_pair.append([(now[pair]["profit"] - low) / 400 for', [READ, POINTS]),
    ("1", "naive is zero", F, NS, 'by_pair.append([now[pair]["profit"] / d for', [POINTS]),
    ("1", "the score is the mean over the pairs", F, "float(np.mean(by_pair[-1]))", "float(np.median(by_pair[-1]))", [NO_NS]),
    ("1", "the checkpoints are 1 to 20 in order", F, 'T.need([c["checkpoint"] for c in r.result["checkpoints"]] == list(T.CHECKPOINTS),', "T.need(True,", [REFUSED]),
    ("1", "the spread is that of the two windows", F, "np.mean(by_pair[-10:-5], axis=0)", "np.mean(by_pair[:-5], axis=0)", [SPREAD]),
    ("1", "with n - 1", F, "np.std(drifts, ddof=1)", "np.std(drifts)", [SPREAD]),
    ("1", "the highest point", F, 'A.num(max(x["ns"] for x in s["curve"]))', 'A.num(max(x["ns"] for x in s["curve"][-10:]))', [POINTS]),
    ("1", "the pairs with and without NS stand in the table", F, '"pairs_with_ns": len(versions) - len(without), "pairs_without_ns": len(without), "dev_v1"',
     '"pairs_with_ns": len(versions), "pairs_without_ns": 0, "dev_v1"', [NO_NS]),
    ("2", "5.4's words beside converged", F, ' So neither a stronger reference planner nor a weaker naive rule is conservative everywhere.")', '")', [SAID, WORDS]),
    ("2", "with 5.4's condition", F, 'were larger by "\n             "the same factor on every pair of world and evaluation seed, every', 'were larger, "\n             "every', [SAID, WORDS]),
    ("2", "what flat means stands beside converged", F, "seeds were flat.{MEANS} If", "seeds were flat. If", [SAID, WORDS]),
    ("2", "and beside the count", F, "falling for {{falling}}.{MEANS}", "falling for {{falling}}.", [SAID]),
    ("2", "the words under the fallback", F, "for old, new in UNDER_THE_BOUND.items() if fallback else ():", "for old, new in ():", [WORDS]),
    ("2", "and only there", F, "for old, new in UNDER_THE_BOUND.items() if fallback else ():", "for old, new in UNDER_THE_BOUND.items():", [SAID]),
    ("2", "the line alone switches the fallback on", F, 'fallback = line["top"] == "hindsight"', 'fallback = any(r.arm == "hindsight" for r in R.started(events).values())', [ONLY_LINE]),
    ("3", "the line is whole", F, "T.need(fields or gone, f", "fields = fields or re.match(re.escape(mark), first)\n            T.need(True, f", [WHOLE]),
    ("3", "nothing stands behind it", F, 'fields, gone = re.fullmatch(', 'fields, gone = re.match(', [WHOLE]),
    ("3", "a run in the line is of its arm", F, FITS, "T.need(run in runs,", [OF_ARM]),
    ("3", "and is on record", F, FITS, "T.need(run not in runs or runs[run].arm == arm,", [WHOLE]),
    ("3", "the line's configuration is the ten runs'", F, 'T.need({runs[x].filed["config_sha"] for x in trained.values()} == {line["config"]},', "T.need(True,", [WHOLE]),
    ("3", "the configuration has no other key", F, 'T.need(config.keys() - {"constructed"} == {"stale"},', 'T.need("stale" in config,', [KEYS]),
    ("3", "and has that one", F, 'T.need(config.keys() - {"constructed"} == {"stale"},', 'config.setdefault("stale", {})\n    T.need(config.keys() - {"constructed"} == {"stale"},', [KEYS]),
    ("3", "a stale run stops it", F, 'if gone := sorted(wanted & config["stale"].keys()):', "if gone := []:", [STALE]),
    ("3", "an anchor and dev-v1 too", F, 'if gone := sorted(wanted & config["stale"].keys()):', 'if gone := sorted({*trained.values()} & config["stale"].keys()):', [STALE]),
    ("3", "only a run that is read", F, 'if gone := sorted(wanted & config["stale"].keys()):', 'if gone := sorted(config["stale"].keys()):', [STALE_ELSEWHERE]),
    ("3", "the files are the ledger's", F, HASH, "T.need(not filed or there,", [IS_THE_LEDGERS]),
    ("3", "a file without a hash is not read", F, HASH, 'T.need(not filed or R.sha(run.folder / file) == filed,', [NO_HASH]),
    ("5", "dev-v1 is compared", F, "    differ = beside_dev(last, trained, [runs[x] for x in dev], explained)\n", "    differ = []\n", [REFUSED, EVERY_DEV, CAUSE, SAME_WORLD]),
    ("5", "to the last digit", F, "if other != profit:", "if abs(other - profit) > 1e-6:", [REFUSED]),
    ("5", "every completed run there", F, "in there[seed, world, s]:", "in there[seed, world, s][:1]:", [EVERY_DEV, SAME_WORLD]),
    ("5", "a pair that it lacks stops", F, "        T.need((seed, world, s) in there, f\"{at}has no completed episode of it\")\n", "        there.setdefault((seed, world, s), [])\n", [REFUSED, NO_CAUSE]),
    ("5", "on the same version of the world", F, "T.need(its == version,", "T.need(True,", [SAME_WORLD]),
    ("5", "a mismatch without a cause stops", F, AT_HAND, "explained.setdefault(pair, (RULE, None))\n                T.need(True,", [REFUSED, EVERY_DEV, NO_CAUSE]),
    ("5", "the cause is for this run of dev-v1", F, AT_HAND, "explained.update({(pair[0], pair[1]): v for k, v in list(explained.items()) if k[0] == pair[0]})\n                T.need(pair in explained,", [NO_CAUSE]),
    ("5", "and for this training", F, AT_HAND, "explained.update({(pair[0], pair[1]): v for k, v in list(explained.items()) if k[1] == pair[1]})\n                T.need(pair in explained,", [NO_CAUSE]),
    ("5", "a superseded cause is none", F, 'in carried(events, "DIFFERS 7.1") if not gone}', 'in carried(events, "DIFFERS 7.1")}', [NO_CAUSE]),
    ("5", "a mistyped cause can be corrected", F, "T.need(fields or gone, f", "T.need(fields, f", [CORRECTED]),
    ("5", "the difference is printed", F, 'differ.append({"training_seed": seed,', '[].append({"training_seed": seed,', [CAUSE]),
    ("3", "that ended ok", F, 'r.start["kind"] == "official" and r.ok and seed in final_seeds(r)]', 'r.start["kind"] == "official" and seed in final_seeds(r)]', [REFUSED, STARTS]),
    ("3", "and is official", F, 'r.start["kind"] == "official" and r.ok and seed in final_seeds(r)]', 'r.ok and seed in final_seeds(r)]', [REFUSED, STARTS]),
    ("4", "a start that failed counts", F, 'Counter(s for r in trainings for s in final_seeds(r))', 'Counter(s for r in trainings if r.ok for s in final_seeds(r))', [STARTS]),
    ("4", "a start of any kind counts", F, 'Counter(s for r in trainings for s in final_seeds(r))', 'Counter(s for r in trainings if r.start["kind"] == "official" for s in final_seeds(r))', [STARTS]),
    ("3", "one line is in force", F, HELD, "held = held[-1:]\n    T.need(held,", [TWO]),
    ("3", "and not none", F, HELD, "held = held or [(found[0][0]['data']['id'], found[0][1])] if found else [('', carried(events, 'CURVES 4.3')[0][1])]\n    T.need(True,", [TAKEN_BACK, NO_LINE]),
    ("3", "the line's index is the one given", F, 'T.need(ev.sha256(text) == line["index"],', "T.need(True,", [WHOLE, WRONG]),
    ("3", "the check: its inputs are the two anchors", F, "    these_inputs(inputs, set(anchors.values()))\n", "", [CHECK_RUN]),
    ("3", "the check says so", F, 'print(f"the line holds: {decision}, with', 'print(f"{decision}, with', [HOLDS, CHECK_FORCE]),
    ("3", "a training closes the time: any kind but official", F, CUT, 'if all(r.follows(e) for r in final_trainings(runs) if r.start["kind"] == "official")]', [CLOSED, FIRST]),
    ("3", "a training closes the time: dev", F, CUT, 'if all(r.follows(e) for r in final_trainings(runs) if r.start["kind"] != "dev")]', [CLOSED, FIRST]),
    ("3", "a training closes the time: smoke", F, CUT, 'if all(r.follows(e) for r in final_trainings(runs) if r.start["kind"] != "smoke")]', [CLOSED, FIRST]),
    ("3", "a training closes the time: tune", F, CUT, 'if all(r.follows(e) for r in final_trainings(runs) if r.start["kind"] != "tune")]', [CLOSED, FIRST]),
    ("3", "a training closes the time: official and failed", F, CUT, 'if all(r.follows(e) for r in final_trainings(runs) if r.ok or r.start["kind"] != "official")]', [CLOSED, FIRST]),
    ("3", "a training closes the time: broken off", F, CUT, 'if all(r.follows(e) for r in final_trainings(runs) if r.end)]', [CLOSED, FIRST]),
    ("3", "a training closes the time: one that is not of train-v1", F, CUT, 'if all(r.follows(e) for r in final_trainings(runs) if r.campaign == CAMPAIGN)]', [CLOSED, FIRST]),
    ("3", "other runs of ppo close nothing", F, CUT, "if all(r.follows(e) for r in runs.values() if r.arm.startswith('ppo'))]", [OPEN]),
    ("3", "a line can be corrected", F, "for e, line, gone in found if not gone]", "for e, line, gone in found]", [CORRECTION, TAKEN_BACK, CHECK_FORCE, OPEN]),
    ("3", "but not after the first training", F, "T.need(not late,", "T.need(True,", [GONE, LATE, TOO_LATE, NONE_BACK, CLOSED, FIRST]),
    ("3", "the output names both decisions and what changed", F, """for k, (old, new) in x["changed"].items())""", "for k, (old, new) in ())", [CORRECTION]),
    ("3", "and so does the result", F, '"replaced_lines": replaced,', '"replaced_lines": [],', [CORRECTION]),
    ("3", "only the fields that changed", F, "for k in old | new if old.get(k) != new.get(k)}", "for k in old | new}", [CORRECTION]),
    ("3", "the old one first", F, "{k: [old.get(k), new.get(k)]", "{k: [new.get(k), old.get(k)]", [CORRECTION]),
    ("3", "a field that is gone", F, "for k in old | new if", "for k in new if", [CORRECTION]),
    ("3", "a line that cannot be read is given whole", F, "    if not (old and new):", "    old, new = old or {}, new or {}\n    if False:", [CORRECTION]),
    ("2", "the bound ends the gap under the fallback", F, "return [A.as_planner(e) for e in rows]", "return rows", [BOUND]),
    ("2", "an episode without a bound stops it", F, 'T.need(not gone, f"{run.id} of hindsight', 'T.need(True, f"{run.id} of hindsight', [NO_BOUND, NO_BOUND_HERE]),
    ("3", "the check: that too", F, "            bounds(run)\n", "            pass\n", [NO_BOUND]),
    ("3", "the check: only for hindsight", F, '        if arm == "hindsight":\n            bounds(run)', '        if arm != "naive":\n            bounds(run)', [HOLDS, CHECK_FORCE]),
    ("3", "the check: the configuration of the trainings", F, 'T.need(R.sha(config) == line["config"],', "T.need(True,", [WRONG]),
    ("3", "the check: the study's worlds and seeds", F, '    T.on_the_studys_worlds(SimpleNamespace(id=str(config), result={"config": study, "files": files}), worlds)\n', "", [STUDY]),
    ("3", "the check: a world that the index has", F, '.resolve(), "not in the index")', '.resolve(), "sha of " + Path(w).stem.replace("3", "2"))', [STUDY]),
    ("3", "the check: every dev pair", F, 'T.need(not gone, f"{decision}: {name} of', 'T.need(True, f"{decision}: {name} of', [WRONG]),
    ("3", "the check: on the version of the index", F, '- {(e["world_sha256"], e["eval_seed"])', '- {("sha of " + e["world_id"], e["eval_seed"])', [WRONG]),
    ("3", "the check: the dev worlds alone", F, 'if w["family"] == "dev" for s in T.DEV_SEEDS}', "for s in T.DEV_SEEDS}", [HOLDS, CHECK_FORCE]),
    ("3", "the check: finished official runs with the ledger's files", F, "run = opened(name, folder, constructed)", "run = SimpleNamespace(id=name, folder=folder / name)", [WRONG, CHECK_FILES]),
    ("3", "the check: a configuration of a training", F, 'T.need(not gone, f"{config} is no', 'T.need(True, f"{config} is no', [STUDY]),
    ("3", "a new line without a change says so", F, 'or "no field"))', 'or ""))', [OPEN]),
    ("4", "an evaluation is no training", F, ' and "experiments.evaluate" not in run.start["cmd"]', "", [STARTS, OPEN]),
    ("4", "filed as smoke", F, 'cmd, seeds = " ".join(run.start["cmd"]), {run.start["seed"]}', 'cmd, seeds = " ".join(run.start["cmd"]) * (run.arm != "smoke"), {run.start["seed"]}', [STARTS, ANY_NAME]),
    ("4", "filed as ppo-ref", F, 'cmd, seeds = " ".join(run.start["cmd"]), {run.start["seed"]}', 'cmd, seeds = " ".join(run.start["cmd"]) * (run.arm != "ppo-ref"), {run.start["seed"]}', [STARTS, ANY_NAME, NOT_PPO]),
    ("4", "the trainer by its file", F, r"(\.ppo\.run|/ppo/run\.py)", r"(\.ppo\.run)", [ANY_NAME]),
    ("4", "filed as ppo under another command", F, ' or run.arm == "ppo" and "experiments.evaluate" not in run.start["cmd"]', "", [ANY_NAME]),
    ("4", "another program is no training", F, 'or run.arm == "ppo" and', 'or run.arm in ("ppo", "smoke") and', [OPEN]),
    ("4", "the seed in the command", F, 'if "HARNESS_SEED" in cmd:', "if False:", [STARTS, ANY_NAME]),
    ("4", "each seed of a loop", F, r'r"(?<!\d)10\d(?!\d)"', r'r"HARNESS_SEED=(10\d)(?!\d)"', [STARTS, ANY_NAME]),
    ("4", "a number elsewhere is no seed", F, 'if "HARNESS_SEED" in cmd:', "if True:", [OPEN]),
    ("4", "the seed in the record", F, '{run.start["seed"]}\n', "set()\n", [STARTS, CLOSED, ANY_NAME]),
    ("4", "only the final seeds", F, "return seeds & set(SEEDS)", "return seeds", [OPEN]),
    ("3", "a run that is read is filed as ppo", F, ' and done[0].arm == "ppo"', "", [NOT_PPO]),
    ("3", "a second one under another name counts", F, "and seed in final_seeds(r)]", 'and r.arm == "ppo" and seed in final_seeds(r)]', [NOT_PPO]),
    ("3", "a line filed by then is not simply left out", F, "for e, line, gone in now if (e, line, gone) not in found}", "for e, line, gone in now if gone and (e, line, gone) not in found}", [LATE, FIRST]),
    ("3", "nor one taken back by then", F, "for e, line, gone in now if (e, line, gone) not in found}", "for e, line, gone in now if e not in [x[0] for x in found]}", [GONE, NONE_BACK]),
    ("3", "the new decision is named once", F, "if gone or name not in late.values()]", "]", [CLOSED, TOO_LATE]),
]

if __name__ == "__main__":
    runner.CODE, runner.TESTS, runner.BREAKS = "analysis", "analysis/tests/test_learning_curves.py", BREAKS
    runner.main(sys.argv[1:])
