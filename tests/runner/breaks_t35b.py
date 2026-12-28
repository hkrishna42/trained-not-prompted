"""Deliberate breaks for T3.5b (test-engineer). Not a test module: pytest does not collect it. Run from the repository root, under
./h run exec, with PYTHONDONTWRITEBYTECODE=1 in the command (event 3692):

    env PYTHONDONTWRITEBYTECODE=1 uv run --locked --no-editable python tests/runner/breaks_t35b.py [WORD ...]

Each break is a list of exact text replacements in a copy of the checkout, whose texts must each occur exactly once there, and names
the tests that must turn red. A text of None stands for the whole file: (file, None, "") makes it, (file, None, None) takes it away. A
break is caught when every test it names passes on the unchanged copy and fails on the broken one. With WORDs only the breaks run
whose name holds one of them. Two at a time. Writes result.json into $HARNESS_RUN_DIR.

BREAKS are for tests that were green before T3.5b's code existed. TO_COME are for that code: what it then does wrong and which tests
must say so. Its author writes the replacements into docs/review_responses/T3.5b-breaks.md, each under its break's name, and there too the
new text of any break of BREAKS that the code moves; test-engineer puts them here. A break that still has None waits, and the program ends
with 1 as long as one waits or survives. The replacements for what the builder decided himself (D-0459 to D-0461) and for events 4248 and
4416 are test-engineer's own."""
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
RUNNER, CLIENT, REFDP, REFMIP = (f"experiments/{name}.py" for name in ("evaluate", "llm_client", "refdp", "refmip"))
REPORTS, CHECKPOINTS, COMPILED, COUNTS, DAYS, CALLS = (f"tests/runner/test_{name}.py::test_" for name in (
    "reference_reports", "checkpoints", "bytecode", "arm_process", "days_on_file", "calls_on_file"))
OLD_CHECK = 'if (x := SourceFileLoader("x", str(f))).get_code("x") != x.source_to_code(f.read_bytes(), str(f))]'
IN_ONE_THING = f"{COMPILED}a_run_is_refused_for_a_planted_file_that_differs_in_one_thing_alone"
OUR_OWN_COUNTS = f"{COUNTS}counts_that_are_no_whole_numbers_under_all_of_5_1s_names_fail_the_run"
AS_BEFORE = [f"{DAYS}a_dev_run_and_a_smoke_run_leave_what_they_left_before[{run}]" for run in ("naive-dev", "llm-A-smoke")]
SKU_KEYS = '("bound", "dual", "incumbent", "method", "status")}'
# name, [(file, text, what stands in its place)], [the tests that must turn red]
BREAKS = [
    # ---- what the reference planners report (T3.3b's review, m4 to m6)
    ("the count of re-plans stays 0", [(REFDP, "                self.replans += 1\n", "")],
     [f"{REPORTS}each_re_plan_is_counted_and_listed_with_its_sku_and_day[three days forgotten-{arm}]" for arm in ("oracle", "oracle-list")]),
    ("the count of re-plans starts at 1", [(REFDP, "self.replan_log = None, None, 0, 0, []", "self.replan_log = None, None, 0, 1, []")],
     [f"{REPORTS}each_re_plan_is_counted_and_listed_with_its_sku_and_day[no plan forgets-{arm}]" for arm in ("oracle", "oracle-list")]),
    ("a re-plan's day is always 0", [(REFDP, '{"sku": i, "day": self.t, "method"', '{"sku": i, "day": 0, "method"')],
     [f"{REPORTS}each_re_plan_is_counted_and_listed_with_its_sku_and_day[three days forgotten-{arm}]" for arm in ("oracle", "oracle-list")]),
    ("hindsight's status is always 0", [(REFMIP, SKU_KEYS + " for r", SKU_KEYS + ' | {"status": 0} for r')],
     [f"{REPORTS}hindsights_status_is_the_solvers"]),
    ("hindsight's plan value is its bound", [(REFMIP, SKU_KEYS + " for r", SKU_KEYS + ' | {"incumbent": r["bound"]} for r')],
     [f"{REPORTS}hindsights_plan_value_is_what_its_plan_earns"]),
    ("main() writes no line by SKU", [(RUNNER, 'if "by_sku" in d:', 'if "by_sku" in d and kind is None:')],
     [f"{REPORTS}a_reference_arms_run_of_every_kind_writes_its_line_by_sku[{kind}]" for kind in ("smoke", "dev", "tune", "analysis", "official")]),
    ("main() drops the line by SKU in tune and analysis runs", [(RUNNER, 'if "by_sku" in d:', 'if "by_sku" in d and kind not in ("tune", "analysis"):')],
     [f"{REPORTS}a_reference_arms_run_of_every_kind_writes_its_line_by_sku[{kind}]" for kind in ("tune", "analysis")]),
    ("ppo and ppo-ref write lines by SKU too", [(RUNNER, "    if arm in BY_SKU:\n", "    if arm in (*BY_SKU, *TRAINED):\n")],
     [f"{REPORTS}an_arm_that_5_1_does_not_name_writes_no_line_by_sku[{arm}]" for arm in ("ppo", "ppo-ref")]),
    ("llm-B and llm-C write lines by SKU too", [(RUNNER, "    if arm in BY_SKU:\n", '    if arm in (*BY_SKU, "llm-B", "llm-C"):\n')],
     [f"{REPORTS}an_arm_that_5_1_does_not_name_writes_no_line_by_sku[{arm}]" for arm in ("llm-B", "llm-C")]),
    # ---- the counts of a trained arm (events 3638 and 3647)
    ("a trained arm's counts may lack a name", [(RUNNER, "assert set(counts) == set(INPUT_COUNTS),", "assert set(counts) <= set(INPUT_COUNTS),")],
     [f"{OUR_OWN_COUNTS}[ppo-a name missing]"]),
    # ---- the checkpoints (T3.5a's review: Y1 and Y2; event 3773)
    ("only the first world's checkpoint has to be there", [(RUNNER, "for f in files.values() if not f.is_file()]", "for f in [*files.values()][:1] if not f.is_file()]")],
     [f"{CHECKPOINTS}a_run_on_two_levels_is_refused_if_only_the_first_ones_checkpoint[is there]"]),
    ("only the first world's checkpoint has to be frozen", [(RUNNER, "checkpoint_faults(a.arm, files.values(), lab)", "checkpoint_faults(a.arm, [*files.values()][:1], lab)")],
     [f"{CHECKPOINTS}a_run_on_two_levels_is_refused_if_only_the_first_ones_checkpoint[is frozen]"]),
    ("ppo too plays the file of a shift level's folder", [(RUNNER, 'if arm == "ppo-ref" and (shift := ', "if (shift := ")],
     [f"{CHECKPOINTS}ppo_plays_its_one_checkpoint_on_a_shifted_world_too"]),
    # ---- compiled files (T3.5a's review: Y3 to Y8, and D-0400's own sign of being wrong)
    ("of several files of an arm only the first is compared", [(RUNNER, "or other_code(files, sys", "or other_code(files[:1], sys")],
     [f"{COMPILED}a_run_is_refused_if_python_would_play_other_code_than_the_source_holds[the second module that it imports]"]),
    ("the episode's process does not compare its own files", [(RUNNER, "    if other := compiled_faults(a.arm): ", "    if not job and (other := compiled_faults(a.arm)): ")],
     [f"{COMPILED}an_episode_that_is_played_without_main_is_refused_too"]),
    ("of the installed storegym only access.py is compared", [(RUNNER, '*Path(storegym.__file__).parent.rglob("*.py")', '*Path(storegym.__file__).parent.rglob("access.py")')],
     [f"{COMPILED}the_refusal_names_every_file_of_the_runner_and_of_both_storegyms"]),
    ("of src/storegym only access.py is compared", [(RUNNER, '(ROOT / "src" / "storegym").rglob("*.py")]\n    return', '(ROOT / "src" / "storegym").rglob("access.py")]\n    return')],
     [f"{COMPILED}the_refusal_names_every_file_of_the_runner_and_of_both_storegyms"]),
    ("names and constants are compared, but no instruction", [(RUNNER, OLD_CHECK, ('if (x := SourceFileLoader("x", str(f))) and (flat := lambda c: (c.co_names, '
      '[flat(k) if hasattr(k, "co_code") else k for k in c.co_consts]))(x.get_code("x")) != flat(x.source_to_code(f.read_bytes(), str(f)))]'))],
     [f"{IN_ONE_THING}[another operator]"]),
    ("a reference arm's run is refused for a file that no process of it plays", [(RUNNER, "its = [] if arm in PRIVILEGED else [here", "its = [here")],
     [f"{COMPILED}a_reference_arms_run_stands_on_a_planted_file_that_no_process_of_it_plays"]),
    ("the bytes of the compiled file are compared, with the path where it was made and whether Python would take it or not", [(RUNNER, OLD_CHECK, (
      'if (c := Path(importlib.util.cache_from_source(f))).is_file() and c.read_bytes()[16:] != __import__("marshal").dumps('
      'SourceFileLoader("x", str(f)).source_to_code(f.read_bytes(), str(f)))]'))],
     [f"{COMPILED}a_run_stands_on_bytecode_that_changes_nothing_and_leaves_none_of_its_own[{what}]" for what in ("their own", "an older version's")]),
    # ---- counts that no test had with all the names beside them (event 3640), and runs that are not official
    ("a count may be a number of any kind", [(RUNNER, "return type(x) is int or ", "return isinstance(x, int | float) or ")],
     [f"{OUR_OWN_COUNTS}[{arm}-{what}]" for arm in ("ppo", "llm-A") for what in ("one half", "a truth value")]),
    ("result.json has an entry on the note in every run", [(RUNNER, '"harness_seed": os.environ.get("HARNESS_SEED") or None,', '"harness_seed": os.environ.get("HARNESS_SEED") or None, "note_seq": None,')], AS_BEFORE),
    ("every run keeps a file in blobs/", [(RUNNER, '                e = d["summary"]\n', ('                e = d["summary"]\n                (run_dir / "blobs").mkdir(exist_ok=True)\n'
      '                (run_dir / "blobs" / f"{w.stem}__seed{s}.jsonl").write_text("{}")\n'))], AS_BEFORE),
]
RETRY = [f"{DAYS}a_retry_plays_the_days_on_file_and_then_the_arms_answers[{ends}]" for ends in ("the arm's process", "the whole group", "the whole group, closed by hand")]
THIRD, REFUSED, NOTE = (f"{DAYS}{x}" for x in ("a_third_run_plays_from_the_right_file", "a_file_that_is_not_what_the_first_attempt_left_is_refused",
                                               "a_broken_episode_is_not_played_again_without_a_note_that_counts"))
LOST = [f"{THIRD}[lost_from_day_4_with_{what}]" for what in ("later_days_on_file", "zeros_from_there_on")]
POWER_LOSS = f"{CALLS}what_stands_behind_the_day_from_which_a_log_is_lost_does_not_matter"
POWER = [f"{POWER_LOSS}[{x}]" for x in ("day 5 is gone", "zeros for days 5 and 6", "day 4 is gone, after a transport fallback")]
NO_NOTE, LATE = f"{DAYS}a_run_that_takes_up_no_broken_episode_needs_no_note", f"{DAYS}a_note_filed_after_the_run_began_does_not_count"
SEALED = f"{DAYS}on_test_worlds_the_runs_of_every_campaign_are_earlier_attempts"
ASIDE, NEW = f"{DAYS}the_episodes_of_a_run_that_is_set_aside_are_played_from_file_to_their_last_day", f"{CALLS}the_calls_are_new_from_the_day_that_10_4_names"
SEED = f"{DAYS}a_note_serves_the_training_seed_that_it_names_and_no_other"
MISMATCH = f"{CALLS}after_a_served_model_mismatch_the_calls_are_new_from_its_day"
BUDGET = [f"{CALLS}an_episode_that_a_budget_stop_broke_off_keeps_its_days[{who}]" for who in ("Hari", "the lead, on an event that Hari signed")]
GONE, HALF = f"{CALLS}an_episode_whose_answers_are_gone_is_not_asked_anew", "a call that ended between its two tries, after a transport fallback"
WHOLE = [f"{CALLS}an_episode_of_a_run_that_is_set_aside_is_played_to_its_last_day_without_a_call[{x}]" for x in (
    "the first replay", "ended before it had copied the log", "ended after it had copied the log")]


def theirs(what):
    """The test of the three reference arms, with their earlier file kept, absent or changed."""
    return [f"{DAYS}a_reference_arm_is_retried_from_day_0[{arm}-{what}]" for arm in ("oracle", "oracle-list", "hindsight")]


# what T3.5b's code then does wrong, its replacements (None until the code exists), [the tests that must turn red]
TO_COME = [
    # ---- the file of the days played
    ("the answers are written when the episode is over", None, [f"{DAYS}each_answer_is_on_disk_before_the_arm_hears_the_next_morning"]),
    ("a line of the file has the day's profit too", None, [f"{DAYS}each_answer_is_on_disk_before_the_arm_hears_the_next_morning"]),
    ("the run has one file for all its episodes", None, [f"{DAYS}there_is_one_file_for_each_episode_and_it_stays_with_the_run"]),
    ("the days are not flushed to the disk", None, [f"{DAYS}each_day_is_flushed_to_the_disk"]),
    ("episode() names the file itself, by the world and the seed", None, [f"{DAYS}the_caller_of_episode_says_where_the_file_goes"]),
    ("episode() writes a file though its caller gives no path", None, [f"{DAYS}the_caller_of_episode_says_where_the_file_goes"]),
    # ---- the retry
    ("on the days from file the arm's own answers are played", None, RETRY),
    ("the arm does not hear the mornings of the days from file", None, RETRY),
    ("a day counts as answered otherwise only if the orders differ", None, [f"{DAYS}the_result_counts_the_days_on_which_the_arm_now_answers_otherwise"]),
    ("a day from file is copied when it is played, not before the first day", None, [f"{DAYS}the_copy_is_whole_before_the_first_day"]),
    ("the copy is written line by line under its own name", None,
     [f"{DAYS}the_copy_is_made_in_one_step", f"{CALLS}the_copy_of_the_log_is_made_in_one_step_before_the_first_day"]),
    # ---- whose file
    ("only the run that the note cites is looked at", None, [f"{THIRD}[ended_before_it_had_a_file]", f"{THIRD}[its_folder_is_gone]",
     f"{DAYS}the_days_of_an_episode_stand_when_a_further_run_breaks_off_in_an_earlier_one", f"{DAYS}a_further_run_of_an_episode_that_is_set_aside_does_the_same"]),
    ("the first run that has a file is taken and not the latest", None, [f"{THIRD}[five_of_two_runs]"]),
    ("a stale run's file is played", None, [f"{THIRD}[the_one_before_is_stale]"]),
    ("a file's sha256 is looked for in the note that serves the run alone", None, [f"{THIRD}[whose_sha256_is_in_the_first_note]"]),
    ("a run stops if no run before it has a file", None, [f"{THIRD}[neither_has_a_file]"]),
    ("a file that the note calls lost stops the run", None, [f"{THIRD}[its_folder_is_gone]", f"{THIRD}[no_file_is_left]"]),
    ("the day in files=lost:<day> is not read", None, [f"{THIRD}[lost_from_day_4]", f"{CALLS}a_log_counts_as_lost_from_the_day_that_the_note_gives"]),
    ("the days are read behind the day from which the file counts as lost too", [
        (RUNNER, "return days_on_file(itertools.islice(lines, lost))", "return days_on_file(lines)[:lost]")], LOST),
    ("the log is read behind the day from which it counts as lost too", [
        (CLIENT, "while len(calls) != lost and (c := next(lines, None)) is not None:", "while (c := next(lines, None)) is not None:"),
        (CLIENT, "calls = calls[:min([*mismatch, len(calls)])]", "calls = calls[:min([*mismatch, len(calls) if lost is None else lost])]")], POWER),
    ("a transport fallback stands if the day after it is lost", [(CLIENT, "while calls and not (whole or mismatch) and", "while calls and not (whole or mismatch or lost) and")],
     [f"{POWER_LOSS}[day 4 is gone, after a transport fallback]"]),
    ("a gap is passed over if the file counts as lost from a later day on", [
        (RUNNER, "return days_on_file(itertools.islice(lines, lost))", 'return [d["action"] for d in itertools.islice(lines, lost)] if lost else days_on_file(lines)'),
        (CLIENT, '    if [c[-1]["context"]["day"] for c in calls]', '    if lost is None and [c[-1]["context"]["day"] for c in calls]')],
     [f"{REFUSED}[without_the_line_of_day_2_and_lost_from_day_4]",
      f"{CALLS}a_log_that_is_not_what_the_first_attempt_left_is_refused[a day missing before the one from which it is lost]"]),
    ("a file that counts as lost from some day on is played whatever its sha256", [
        (RUNNER, "data is not None and sha256(data) == sha else None", "data is not None and (sha256(data) == sha or n and n.lost) else None")],
     [f"{REFUSED}[changed_after_a_note_that_calls_it_lost_from_day_4]"]),
    ("a record that cannot be read ends the run with no word on whose it is", [
        (RUNNER, 'raise Refused(f"line {i} of {name} of {run.id} cannot be read") from None', "raise")], [f"{DAYS}a_record_that_cannot_be_read_stops_the_run"]),
    ("a line that was cut off in the middle stops the run", None, [f"{THIRD}[cut_in_the_middle]", f"{CALLS}a_line_cut_off_in_the_middle_is_no_answer"]),
    ("a finished episode comes from file too", None,
     [f"{DAYS}a_finished_episode_is_played_anew_and_the_one_that_broke_off_is_not", f"{DAYS}after_a_programming_error_the_other_episodes_are_played_anew"]),
    ("an episode that an earlier run finished is played anew, though the latest run broke it off", None,
     [f"{DAYS}the_days_of_an_episode_stand_when_a_further_run_breaks_off_in_an_earlier_one"]),
    ("an episode that the latest run finished is played from the file of an earlier run that broke it off", None,
     [f"{DAYS}an_episode_that_the_latest_run_finished_is_played_anew"]),
    ("oracle, oracle-list and hindsight play from file too", None, theirs("kept")),
    ("the runs of oracle, oracle-list and hindsight leave no file of the days", None, theirs("kept")),
    ("the clean process that plays a reference arm's actions again writes its days once more", None, theirs("kept")),
    ("a reference arm's earlier file stops its retry if it is absent or changed", None, theirs("absent") + theirs("changed")),
    # ---- which file may be played, and by which note
    ("no sha256 is compared", None, [f"{REFUSED}[changed_after_the_harness_recorded_it]", f"{REFUSED}[changed_after_the_note]",
                                     f"{CALLS}a_log_that_is_not_what_the_first_attempt_left_is_refused[changed]"]),
    ("a file whose sha256 stands nowhere is played", None, [f"{REFUSED}[recorded_nowhere]"]),
    ("a file that is gone counts as lost though the note does not say so", None, [f"{REFUSED}[gone_and_not_noted_as_lost]"]),
    ("a gap in the days is passed over", None, [f"{REFUSED}[without_the_line_of_day_2]", f"{CALLS}a_log_that_is_not_what_the_first_attempt_left_is_refused[a day missing]"]),
    ("a note of anybody counts", None, [f"{NOTE}[of_somebody_else]"]),
    ("a note on any arm counts", None, [f"{NOTE}[for_another_arm]"]),
    ("a note counts whatever episodes it plays", None, [f"{NOTE}[for_other_episodes]"]),
    ("a note serves every later run", None, [f"{NOTE}[that_served_a_run_before]"]),
    ("a note counts whichever earlier run it cites", None, [f"{NOTE}[on_a_run_before_the_last]"]),
    ("a note counts whether the cited run failed or ended ok", None, [f"{NO_NOTE}[before_a_run_that_ended_ok]"]),
    ("a cited run whose end has no exit code is taken for one that has not failed", None, RETRY[2:]),
    ("a note counts though the cited run ended after it", None, [f"{NOTE}[filed_before_that_run_had_ended]"]),
    ("a note counts whatever training seed it is about", None, [SEED]),
    ("a note serves the arm's next run, whatever its training seed", None, [SEED]),
    ("a run that was refused uses up the note", None, [f"{DAYS}a_run_that_was_refused_does_not_use_up_the_note"]),
    ("an earlier file counts whatever training seed it is of", None, [f"{DAYS}only_an_official_run_of_the_same_episode_takes_the_place_of_one_without_a_file"]),
    ("an earlier file counts whatever arm it is of", None, [f"{DAYS}only_an_official_run_of_the_same_episode_takes_the_place_of_one_without_a_file"]),
    ("a training run counts as an attempt at the pairs of its curve", None, [f"{DAYS}only_an_official_run_of_the_same_episode_takes_the_place_of_one_without_a_file"]),
    ("a dev run counts as an attempt", None, [f"{DAYS}only_an_official_run_of_the_same_episode_takes_the_place_of_one_without_a_file"]),
    ("all lines of a note are read and not the first alone", None, [*RETRY, f"{THIRD}[its_folder_is_gone]"]),
    ("a note counts that was filed after the run began", None, [LATE]),
    ("--anew is taken and changes nothing", None, [f"{DAYS}with_the_argument_of_10_8_nothing_comes_from_file"]),
    # ---- what stops a run before it plays (D-0459 to D-0461, event 4248), and what does not
    ("a line of the ledger that cannot be read is passed over", [(RUNNER, ('        if lost := [e["_corrupt"] for e in events if "_corrupt" in e]:\n'
      '            raise Refused(f"line {lost[0]} of the ledger cannot be read, so it does not say what was played before")\n'),
      '        events = [e for e in events if "_corrupt" not in e]\n')], [f"{DAYS}a_line_of_the_ledger_that_cannot_be_read_stops_the_run"]),
    ("a broken episode is played from day 0 if no note counts", [(RUNNER, "        if broken and not self.note:  ", "        if broken and False:  ")], [
        LATE, SEALED, *(f"{NOTE}[{x}]" for x in ("that_nobody_filed", "of_somebody_else", "for_another_arm", "for_other_episodes",
        "that_served_a_run_before", "that_a_run_still_under_way_uses", "on_a_run_before_the_last", "filed_before_that_run_had_ended",
        "on_a_second_failure_without_a_decision", "whose_decision_was_filed_after_it", "whose_question_somebody_else_answered",
        "whose_question_hari_answered_after_it", "that_says_that_a_finished_episode_broke", "that_plays_what_a_programming_error_broke"))]),
    ("a run that is still under way is no attempt", [(RUNNER, 'return run.ended is None or "episodes.jsonl" in run.files', 'return "episodes.jsonl" in run.files')],
     [f"{NOTE}[that_a_run_still_under_way_uses]"]),
    ("a run after one that ended ok is refused too", [(RUNNER, "(r := self.latest(e)) and r.exit != 0), None)", "(r := self.latest(e))), None)")],
     [f"{NO_NOTE}[before_a_run_that_ended_ok]"]),
    ("outside the test worlds too the runs of every campaign count", [(RUNNER, 'return d.get("campaign"), (d.get("freezes")', 'return (d.get("freezes")')],
     [f"{NO_NOTE}[in_another_campaign]"]),
    ("outside the test worlds the runs of every version of the arm count", [(RUNNER, 'return d.get("campaign"), (d.get("freezes") or {}).get(f"arm:{a.arm}") or d.get("config_sha")',
      'return d.get("campaign")')], [f"{NO_NOTE}[by_another_version]"]),
    ("on the test worlds only the runs of the same campaign count", [(RUNNER, '(sealed or work(r.start) == work(start["data"]))', 'work(r.start) == work(start["data"])')], [SEALED]),
    ("a second failure needs no decision", [(RUNNER, 'if n.kind == "RETRY 10.4" and not n.field and any(', "if False and any(")],
     [f"{NOTE}[on_a_second_failure_without_a_decision]"]),
    ("a budget stop counts as a failure under 10.4", [(RUNNER, 'replays = [m.failed for m in self.notes if m.kind != "RETRY 10.4"]', "replays = []")],
     [f"{THIRD}[the_first_was_a_budget_stop]"]),
    ("a decision or an answer may come after the note", [(RUNNER, 'if e["seq"] < n.seq and e["data"].get("id") == n.names}', 'if e["data"].get("id") == n.names}')],
     [f"{NOTE}[whose_decision_was_filed_after_it]", f"{NOTE}[whose_question_hari_answered_after_it]"]),
    ("anybody may answer Hari's question", [(RUNNER, ' and (told["answer"]["actor"] == "hari" or "signed" in told["answer"]["data"])', "")],
     [f"{NOTE}[whose_question_somebody_else_answered]"]),
    ("an answer that the lead files on Hari's signed event is not his", [(RUNNER, ' or "signed" in told["answer"]["data"]', "")],
     [f"{CALLS}an_episode_that_a_budget_stop_broke_off_keeps_its_days[the lead, on an event that Hari signed]"]),
    ("a note may say of any episode that a programming error broke it", [(RUNNER, "n.names in n.but and n.names in self.failed_at(run)", "n.names in n.but")],
     [f"{NOTE}[that_says_that_a_finished_episode_broke]"]),
    ("what a programming error broke may be played again", [(RUNNER, "n.names in n.but and n.names in self.failed_at(run)", "n.names in self.failed_at(run)")],
     [f"{NOTE}[that_plays_what_a_programming_error_broke]"]),
    # ---- a run that is set aside
    ("the episodes of a run that is set aside are played anew", None, [
        *(f"{ASIDE}[{x}]" for x in ("a trajectory", "one episode's answers", "one answer changed")), *WHOLE]),
    ("a changed file stops the run that plays an episode again", None, [f"{ASIDE}[one answer changed]"]),
    ("a changed file of a run that is set aside is played", None, [f"{ASIDE}[one answer changed]", f"{GONE}[changed]"]),
    ("an episode is played from file though its record is gone", None, [f"{ASIDE}[the records]"]),
    ("only the run that the decision started plays the episode to its last day", None, [f"{DAYS}a_further_run_of_an_episode_that_is_set_aside_does_the_same", *WHOLE[1:]]),
    ("a model is asked anew for an episode whose answers are gone", None, [f"{GONE}[gone]", f"{GONE}[changed]"]),
    # ---- from which day on a model's calls are new
    ("the last day on file is asked anew, though it has a reply", None, [f"{NEW}[a reply]", f"{NEW}[a second try that brought a reply]"]),
    ("they are new from the first day that is not on file, after transport fallbacks too", None, [
        f"{NEW}[a transport fallback]", f"{NEW}[a second try that timed out]", f"{NEW}[{HALF}]", f"{NEW}[the outage]",
        *BUDGET, f"{CALLS}a_run_lost_after_its_record_asks_only_its_last_fallbacks_anew"]),
    ("they are new from the first transport fallback of the episode", None, [f"{NEW}[{x}]" for x in (
        "a reply after a transport fallback", "a refusal", "a reply that is prose", "a timeout after a transport fallback", HALF, "the outage")]),
    ("a call that has not ended hides the transport fallback before it", None, [f"{NEW}[{HALF}]"]),
    ("a timeout is taken for a transport fallback", None, [f"{NEW}[a timeout]", f"{NEW}[a timeout after a transport fallback]"]),
    ("a second try that timed out is taken for a timeout", None, [f"{NEW}[a second try that timed out]", f"{NEW}[{HALF}]", f"{NEW}[the outage]"]),
    ("a call is on file when its first try has ended", None, [f"{NEW}[a call that ended between its two tries]"]),
    ("day 0 is taken for no day at all", None, [f"{CALLS}transport_fallbacks_from_the_first_day_on_are_all_asked_anew", f"{MISMATCH}[on day 0]"]),
    ("the reply of another model stands", None, [f"{MISMATCH}[on day 2]", f"{MISMATCH}[on day 0]"]),
    ("the transport fallback before a mismatch is asked anew", None, [f"{MISMATCH}[on day 2]"]),
    ("whether it was a mismatch is read from the note that serves the run", None, [f"{CALLS}a_mismatch_is_one_of_the_run_whose_log_is_played"]),
    ("the first run's budget stop stops the second run", None, BUDGET),
    ("transport fallbacks from file do not count towards the outage", None, [f"{CALLS}transport_fallbacks_from_file_count_towards_the_outage"]),
    ("the prompt is not compared with the logged one", None, [f"{CALLS}the_runner_stops_at_a_prompt_that_is_not_the_logged_one"]),
    ("otherwise is a number for an arm that calls a model", None, [f"{NEW}[a reply]"]),
    # ---- what a model's retry books
    ("the lines from file get the retry's ID", None, [f"{CALLS}a_retrys_log_has_the_lines_from_file_with_the_run_that_made_each_call"]),
    ("the lines from file keep their charge", None, [f"{CALLS}a_retrys_log_has_the_lines_from_file_with_the_run_that_made_each_call"]),
    ("api_calls has the new calls only", None, [f"{CALLS}calls_and_tokens_count_the_lines_from_file_and_the_cost_does_not", *WHOLE]),
    ("cost_usd has what the first run booked too", None, [f"{CALLS}calls_and_tokens_count_the_lines_from_file_and_the_cost_does_not"]),
    ("a run that asks nothing does not say that its model was a live one", None, WHOLE),
    # ---- counts, arguments, compiled files
    ("a set of counts may lack a name", None, [f"{OUR_OWN_COUNTS}[llm-A-a name missing]"]),
    ("a count may be below zero", None, [f"{OUR_OWN_COUNTS}[{x}]" for x in ("ppo-one below zero", "ppo-one below zero by field", "llm-A-one below zero")]),
    ("a shortened argument is taken", None, [f"{CHECKPOINTS}a_shortened_argument_is_refused"]),
    ("only an arm that calls a model or was trained has to start from the main checkout", None,
     [f"{CHECKPOINTS}an_official_run_of_any_arm_starts_from_the_main_checkout"]),
    ("the instructions are not compared as they are stored", None, [f"{IN_ONE_THING}[an instruction as Python stores it]"]),
    ("the stack size is not compared", None, [f"{IN_ONE_THING}[another stack size]"]),
    ("the kinds of the names are not compared", None, [f"{IN_ONE_THING}[a plain name for a cell]"]),
    ("only the outermost code object is compared in this way", None, [f"{IN_ONE_THING}[{x}]" for x in (
        "an instruction as Python stores it", "another stack size", "a plain name for a cell")]),
    ("experiments/ is no package of its own", None, [f"{COMPILED}a_package_of_our_name_in_the_environment_does_not_play_in_place_of_ours"]),
]


def judge(edits, tests):
    """pytest's exit status and those of these tests that failed, in a copy of the checkout with these edits."""
    with tempfile.TemporaryDirectory(prefix="breaks_t35b_") as copy:
        for f in ("experiments", "src", "tests", "configs", "prompts", "tools", "docs", "harness"):
            shutil.copytree(ROOT / f, Path(copy, f), ignore=shutil.ignore_patterns("__pycache__", "sft", "ledger"))
        for f in ("h", "pyproject.toml", ".gitignore"):
            shutil.copy(ROOT / f, copy)
        for file, old, new in edits:
            if new is None:
                Path(copy, file).unlink()
                continue
            text = Path(copy, file).read_text() if old is not None else ""
            if old is not None and text.count(old) != 1:
                raise ValueError(f"{file}: {old!r} occurs {text.count(old)} times, not once")
            Path(copy, file).write_text(text.replace(old, new) if old is not None else new)
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rf", "-p", "no:cacheprovider", *tests], cwd=copy, capture_output=True,
                           text=True, timeout=1800, check=False, env=os.environ | {"LAB_REPOSITORY": str(ROOT)})
    failed = [x.removeprefix("FAILED ").split(" - ")[0] for x in r.stdout.splitlines() if x.startswith("FAILED ")]
    return {"exit": r.returncode, "failed": failed, **({} if r.returncode in (0, 1) else {"said": (r.stdout + r.stderr)[-1500:]})}


def main():
    chosen = [b for b in BREAKS + TO_COME if not sys.argv[1:] or any(word in b[0] for word in sys.argv[1:])]
    waiting, chosen = [name for name, edits, _ in chosen if edits is None], [b for b in chosen if b[1] is not None]
    for name in waiting:
        print("waits for its replacements |", name)
    whole = judge([], sorted({t for *_, tests in chosen for t in tests}))
    if whole["exit"]:
        raise SystemExit(f"the unchanged copy does not pass, so no break can be judged: {whole}")
    print("the unchanged copy passes", flush=True)
    res = []
    with ThreadPool(2) as pool:
        for (name, edits, tests), r in zip(chosen, pool.imap(lambda b: judge(*b[1:]), chosen), strict=True):
            green = [t for t in tests if t not in r["failed"]]
            res.append({"name": name, "edits": edits, "must_turn_red": tests, "stayed_green": green, **r,
                        "verdict": "error" if r["exit"] not in (0, 1) else "survived" if green else "caught"})
            print(res[-1]["verdict"], "|", name, "|", *green, r.get("said", ""), flush=True)
    count = {v: sum(r["verdict"] == v for r in res) for v in ("caught", "survived", "error")}
    files = sorted({f for _, edits, _ in chosen for f, *_ in edits} | {t.split("::")[0] for *_, tests in chosen for t in tests})
    Path(os.environ["HARNESS_RUN_DIR"], "result.json").write_text(json.dumps({
        "metrics": {"breaks": len(res), **count, "waiting": len(waiting)}, "waiting": waiting, "sha256": {f: sha256((ROOT / f).read_bytes()).hexdigest() for f in files}, "breaks": res}, indent=1) + "\n")
    sys.exit(bool(waiting) or count["caught"] != len(res))


if __name__ == "__main__":
    main()
