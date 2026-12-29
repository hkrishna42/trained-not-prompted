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
SECOND = "tests/runner/test_second_draw.py::test_"
IN_ONE_THING = f"{COMPILED}a_run_is_refused_for_a_planted_file_that_differs_in_one_thing_alone"
OUR_OWN_COUNTS = f"{COUNTS}counts_that_are_no_whole_numbers_under_all_of_5_1s_names_fail_the_run"
AS_BEFORE = [f"{DAYS}a_dev_run_and_a_smoke_run_leave_what_they_left_before[{run}]" for run in ("naive-dev", "llm-A-smoke")]
SKU_KEYS = '("bound", "dual", "incumbent", "method", "status")}'
# texts of the code that several breaks replace, or that are long (llm-engineer's, T3.5b-breaks.md)
SHA = 'return data if data is not None and sha256(data) == sha else None'
WALK = "        for run in reversed(self.runs if self.note else []):\n"
CARRY = '    return [[c | {"cost_usd": 0.0, "charged_usd": 0.0, "run_charged_usd": 0.0} for c in call] for call in calls]\n'
POP = '    while calls and not (whole or mismatch) and calls[-1][-1]["counted_as"] == "transport":\n        calls.pop()\n'
LINES = 'enumerate(data.split(b"\\n")[:-1], 1)'
GAP = '    if [c[-1]["context"]["day"] for c in calls] != list(range(len(calls))):\n'
SAYS = '''                while "day" in msg:                              # an answer; the episode goes on once it is on the disk
                    print(encode(msg), file=days, flush=True)
                    to_drive(days)
                    msg = ask({})
                return msg
'''
COPY = '''        if kept:
            put(days_file, [encode({"day": day, "action": a}) for day, a in enumerate(kept)])
'''
OPENS = 'open(days_file, "a" if kept else "x")'
PLACE = '''    if days_file:
        days_file.parent.mkdir(exist_ok=True)
'''
STEP = '''    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    with os.fdopen(fd, "w") as f:
        f.writelines(line + "\\n" for line in lines)
        f.flush()
        to_drive(f)
    os.replace(tmp, path)
'''
NAME = "run_dir / days_name(ids[w], s) if ids and not client else None"
THEIRS = '''        if self.arm in PRIVILEGED:                               # their planners know the parameters, and 10.8 checks that they repeat
            return None
'''
FINISHED = '''            if lost != 0 and (run.exit == 0 or not model and episode in finished(run, self.read(run, "episodes.jsonl") or b"")):
                break                                            # finished there, so played anew
'''
SKIPS = '''            if episode not in run.episodes:
                continue
'''
ENDS = "        return (first or held[min(left)], what, len(left)) if what or left else None\n"
READS = "            data = None if lost == 0 else self.read(run, name)\n"
LATEST = "        if any(self.latest(e) is not run for e in mine):\n"
SAME = "        if sorted([*mine, *n.but]) != sorted(run.episodes):\n"
BOTH = "        for run in (self.this, *reversed(self.runs)):\n"
STALE = "attempt(r) and not stale(r.start) and"
CARED = "            if model:                                            # its answers do not repeat, so the episode is missing\n"
KINDS = '("_co_code_adaptive", "co_stacksize", "co_varnames", "co_cellvars", "co_freevars")'
CODE = 'if not same_code((x := SourceFileLoader("x", str(f))).get_code("x"), x.source_to_code(f.read_bytes(), str(f)))]'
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
    # The old text still stands there, but the arm's process is now stopped before it. So the rule goes at both places.
    ("a trained arm's counts may lack a name", [(RUNNER, "assert set(counts) == set(INPUT_COUNTS),", "assert set(counts) <= set(INPUT_COUNTS),"),
     (RUNNER, "if not (whole(counts) and set(counts) == set(names)):", "if not (whole(counts) and set(counts) <= set(names)):")],
     [f"{OUR_OWN_COUNTS}[ppo-a name missing]"]),
    # ---- the checkpoints (T3.5a's review: Y1 and Y2; event 3773)
    ("only the first world's checkpoint has to be there", [(RUNNER, "for f in files.values() if not f.is_file()]", "for f in [*files.values()][:1] if not f.is_file()]")],
     [f"{CHECKPOINTS}a_run_on_two_levels_is_refused_if_only_the_first_ones_checkpoint[is there]"]),
    ("only the first world's checkpoint has to be frozen", [(RUNNER, "checkpoint_faults(a.arm, files.values())", "checkpoint_faults(a.arm, [*files.values()][:1])")],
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
    ("of src/storegym only access.py is compared", [(RUNNER, '*(ROOT / "src" / "storegym").rglob("*.py"), *package]', '*(ROOT / "src" / "storegym").rglob("access.py"), *package]')],
     [f"{COMPILED}the_refusal_names_every_file_of_the_runner_and_of_both_storegyms"]),
    ("names and constants are compared, but no instruction", [(RUNNER, CODE, ('if (x := SourceFileLoader("x", str(f))) and (flat := lambda c: (c.co_names, '
     '[flat(k) if hasattr(k, "co_code") else k for k in c.co_consts]))(x.get_code("x")) != flat(x.source_to_code(f.read_bytes(), str(f)))]'))],
     [f"{IN_ONE_THING}[another operator]"]),
    ("a reference arm's run is refused for a file that no process of it plays", [(RUNNER, "its = [] if arm in PRIVILEGED else [here", "its = [here")],
     [f"{COMPILED}a_reference_arms_run_stands_on_a_planted_file_that_no_process_of_it_plays"]),
    ("the bytes of the compiled file are compared, with the path where it was made and whether Python would take it or not", [(RUNNER, CODE, (
     'if (c := Path(importlib.util.cache_from_source(f))).is_file() and c.read_bytes()[16:] != __import__("marshal").dumps('
     'SourceFileLoader("x", str(f)).source_to_code(f.read_bytes(), str(f)))]'))],
     [f"{COMPILED}a_run_stands_on_bytecode_that_changes_nothing_and_leaves_none_of_its_own[{what}]" for what in ("their own", "an older version's")]),
    # ---- counts that no test had with all the names beside them (event 3640), and runs that are not official
    ("a count may be a number of any kind", [(RUNNER, "return type(x) is int and x >= 0 or ", "return isinstance(x, int | float) and x >= 0 or ")],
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

UNNOTED, NOTED = f"{SECOND}an_ended_run_with_days_on_record_and_no_record_of_episodes_needs_a_note", f"{SECOND}with_a_note_the_days_of_such_a_run_come_from_file"
ENDED_OK, LATER = f"{SECOND}a_run_that_ended_ok_and_lacks_its_record_is_not_followed_by_another", f"{SECOND}a_models_finished_episode_stays_finished_after_a_run_without_an_end"
LACKS, DIFFER = f"{SECOND}the_days_that_a_lost_file_lacks_come_from_the_earlier_file_that_has_them", f"{SECOND}two_files_that_differ_on_a_day_that_both_have_are_refused"
GONE_DAYS, NO_SIGN = f"{SECOND}a_file_of_days_that_is_gone_without_a_word_is_refused", f"{SECOND}without_a_sign_of_a_played_day_a_missing_file_stops_nothing"
DAYS_LEFT, CALLS_LEFT = f"{SECOND}from_file_says_how_many_days_on_file_were_not_played", f"{SECOND}from_file_says_how_many_replies_on_file_were_not_played"


def each(test, cases=("exit 1", "no exit")):
    """The test for both arms of round 2, with each of these cases or, for None, without any."""
    return [f"{test}[{arm}{'' if case is None else f'-{case}'}]" for arm in ("planned", "llm-A") for case in cases or [None]]

# read()'s condition on the note that serves the run, and the tables of gone files
OF_WHOSE = "(self.note.lost != 0 or self.arm in MODEL_ARMS) and "
TABLE = "tests/runner/test_gone_files.py::test_every_set_of_gone_"
ONE_OF_A_MODEL, TWO_OF_A_MODEL = f"{TABLE}files_of_one_earlier_run_of_a_model", f"{TABLE}logs_of_two_earlier_runs_of_a_model"


# what T3.5b's code then does wrong, its replacements (None until the code exists), [the tests that must turn red]
TO_COME = [
    # ---- the file of the days played
    ("the answers are written when the episode is over", [(RUNNER, SAYS, '''                later = []
                while "day" in msg:
                    later.append(encode(msg))
                    msg = ask({})
                if later:
                    print(*later, sep="\\n", file=days, flush=True)
                return msg
''')], [f"{DAYS}each_answer_is_on_disk_before_the_arm_hears_the_next_morning"]),
    # Not as on llm-engineer's page: the arm's view returns no reward, so his edit ended the run with a TypeError before the test could see a
    # profit. The line is written before the day is played, so this is the profit of the days before.
    ("a line of the file has the day's profit too", [(RUNNER, 'keep({"day": day, "action": a})', 'keep({"day": day, "action": a, "profit": env._reward[:day].sum()})')],
     [f"{DAYS}each_answer_is_on_disk_before_the_arm_hears_the_next_morning"]),
    ("the run has one file for all its episodes", [(RUNNER, NAME, 'run_dir / "blobs" / "days.jsonl" if ids and not client else None'), (RUNNER, OPENS, 'open(days_file, "a")')], [f"{DAYS}there_is_one_file_for_each_episode_and_it_stays_with_the_run"]),
    ("the days are not flushed to the disk", [(RUNNER, "                    to_drive(days)\n", "")], [f"{DAYS}each_day_is_flushed_to_the_disk"]),
    ("episode() names the file itself, by the world and the seed", [(RUNNER, PLACE,
     '    days_file = days_file and run_dir / days_name(json.loads(world_path.read_bytes())["world_id"], seed)\n' + PLACE)], [f"{DAYS}the_caller_of_episode_says_where_the_file_goes"]),
    ("episode() writes a file though its caller gives no path", [(RUNNER, PLACE,
     '    days_file = days_file or run_dir / days_name(json.loads(world_path.read_bytes())["world_id"], seed)\n' + PLACE)], [f"{DAYS}the_caller_of_episode_says_where_the_file_goes"]),
    # ---- the retry
    ("on the days from file the arm's own answers are played", [(RUNNER, "                a = kept[day]\n", "")], RETRY),
    ("the arm does not hear the mornings of the days from file", [(RUNNER, "            a = act(obs, info)\n",
     "            a = kept[len(actions)] if len(actions) < len(kept) else act(obs, info)\n")], RETRY),
    ("a day counts as answered otherwise only if the orders differ", [(RUNNER,
     "otherwise += {k: np.asarray(v).tolist() for k, v in a.items()} != kept[day]", 'otherwise += np.asarray(a["order"]).tolist() != kept[day]["order"]')], [f"{DAYS}the_result_counts_the_days_on_which_the_arm_now_answers_otherwise"]),
    ("a day from file is copied when it is played, not before the first day", [(RUNNER, COPY, ""), (RUNNER, OPENS, 'open(days_file, "x")'),
     (RUNNER, "                a = kept[day]\n", '                a = kept[day]\n                keep({"day": day, "action": a})\n')], [f"{DAYS}the_copy_is_whole_before_the_first_day"]),
    ("the copy is written line by line under its own name", [(RUNNER, STEP, '''    for line in lines:
        with open(path, "a") as f:
            f.write(line + "\\n")
''')],
     [f"{DAYS}the_copy_is_made_in_one_step", f"{CALLS}the_copy_of_the_log_is_made_in_one_step_before_the_first_day"]),
    # ---- whose file
    # The second edit is for the run that is set aside, which the runner finds through the decision of the run that the note cites.
    ("only the run that the note cites is looked at", [
     (RUNNER, WALK, "        for run in [r for r in self.runs if self.note and r.id == self.note.failed]:\n"),
     (RUNNER, "                for old in reversed(self.runs):\n", "                for old in [r for r in self.runs if not self.note or r.id == self.note.failed]:\n")], [f"{THIRD}[ended_before_it_had_a_file]", f"{THIRD}[its_folder_is_gone]",
     f"{DAYS}the_days_of_an_episode_stand_when_a_further_run_breaks_off_in_an_earlier_one", f"{DAYS}a_further_run_of_an_episode_that_is_set_aside_does_the_same"]),
    ("the first run that has a file is taken and not the latest", [(RUNNER, WALK, "        for run in (self.runs if self.note else []):\n")], [f"{THIRD}[five_of_two_runs]"]),
    # If the stale run counted everywhere, the note without a decision would not count, and the run would be refused for that.
    ("a stale run's file is played", [
     (RUNNER, "        self.notes = [n for e", "        self.all = [r for r in runs.values() if r.episodes and attempt(r)]\n        self.notes = [n for e"),
     (RUNNER, WALK, "        for run in reversed(self.all if self.note else []):\n")], [f"{THIRD}[the_one_before_is_stale]"]),
    ("a file's sha256 is looked for in the note that serves the run alone", [(RUNNER, "file, n = self.results / run.id / name, self.told(run)",
     'file, n = self.results / run.id / name, getattr(self, "note", None)')], [f"{THIRD}[whose_sha256_is_in_the_first_note]"]),
    ("a run stops if no run before it has a file", [(RUNNER, ENDS,
     '        if self.note and not (what or left):\n            raise Refused(f"no run before this one has {name}")\n' + ENDS)], [f"{THIRD}[neither_has_a_file]"]),
    ("a file that the note calls lost stops the run", [(RUNNER, READS, READS.replace("None if lost == 0 else ", "")),
     (RUNNER, f"if data is None and {OF_WHOSE}(on_record", "if data is None and (on_record")], [f"{THIRD}[its_folder_is_gone]", f"{THIRD}[no_file_is_left]"]),
    ("the day in files=lost:<day> is not read", [(RUNNER, 'n.lost = 0 if n.files == "lost" else n.day and int(n.day)', 'n.lost = 0 if n.files == "lost" else None')], [f"{THIRD}[lost_from_day_4]", f"{CALLS}a_log_counts_as_lost_from_the_day_that_the_note_gives"]),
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
    ("a line that was cut off in the middle stops the run", [(RUNNER, LINES, "enumerate(data.splitlines(), 1)")], [f"{THIRD}[cut_in_the_middle]", f"{CALLS}a_line_cut_off_in_the_middle_is_no_answer"]),
    ("a finished episode comes from file too", [(RUNNER, FINISHED, "            if lost != 0 and run.exit == 0:\n                break\n")],
     [f"{DAYS}a_finished_episode_is_played_anew_and_the_one_that_broke_off_is_not", f"{DAYS}after_a_programming_error_the_other_episodes_are_played_anew"]),
    ("an episode that an earlier run finished is played anew, though the latest run broke it off", [(RUNNER, WALK,
     '        if not model and any(episode in finished(r, self.intact(r, "episodes.jsonl") or b"") for r in self.runs):\n            return None\n' + WALK)],
     [f"{DAYS}the_days_of_an_episode_stand_when_a_further_run_breaks_off_in_an_earlier_one"]),
    ("an episode that the latest run finished is played from the file of an earlier run that broke it off", [(RUNNER, FINISHED,
     FINISHED.replace("break                                            # finished there, so played anew", "continue"))],
     [f"{DAYS}an_episode_that_the_latest_run_finished_is_played_anew"]),
    ("oracle, oracle-list and hindsight play from file too", [(RUNNER, THEIRS, "")], theirs("kept")),
    ("the runs of oracle, oracle-list and hindsight leave no file of the days", [(RUNNER, NAME, NAME.replace("not client", "not client and a.arm not in PRIVILEGED"))], theirs("kept")),
    ("the clean process that plays a reference arm's actions again writes its days once more", [(RUNNER, 'one(again=d.pop("again"))', 'one(again=d.pop("again"), keep=bool(days_file))')], theirs("kept")),
    ("a reference arm's earlier file stops its retry if it is absent or changed", [(RUNNER, THEIRS, '''        if self.arm in PRIVILEGED:
            for run in self.runs if self.note else []:
                self.read(run, name)
            return None
''')], theirs("absent") + theirs("changed")),
    # ---- which file may be played, and by which note
    ("no sha256 is compared", [(RUNNER, SHA, "return data")], [f"{REFUSED}[changed_after_the_harness_recorded_it]", f"{REFUSED}[changed_after_the_note]",
                                     f"{CALLS}a_log_that_is_not_what_the_first_attempt_left_is_refused[changed]"]),
    ("a file whose sha256 stands nowhere is played", [(RUNNER, SHA, "return data if data is not None and sha in (None, sha256(data)) else None")], [f"{REFUSED}[recorded_nowhere]"]),
    ("a file that is gone counts as lost though the note does not say so", [(RUNNER, f"if data is None and {OF_WHOSE}(on_record or n and name in n.hashes):", "if False:")], [f"{REFUSED}[gone_and_not_noted_as_lost]"]),
    # ---- files that are gone (round 2's last change; llm-engineer's proposals)
    ("the serving note speaks for an earlier run of a model", [(RUNNER, OF_WHOSE, "self.note.lost != 0 and ")], [TWO_OF_A_MODEL]),
    ("a file that is gone stops an arm that calls no model although the serving note says lost", [(RUNNER, OF_WHOSE, "")], [f"{THIRD}[no_file_is_left]"]),
    ("a trajectory is no sign of a lost call log", [(RUNNER, 'any(folder.glob("trajectories/*.npz")) or ', "")], [ONE_OF_A_MODEL]),
    ("a record is no sign of a lost call log", [(RUNNER, ' or (folder / "episodes.jsonl").is_file() and b"\\n" in (folder / "episodes.jsonl").read_bytes()', "")], [ONE_OF_A_MODEL]),
    ("an empty episodes.jsonl is a sign", [(RUNNER, ' and b"\\n" in (folder / "episodes.jsonl").read_bytes()', "")],
     [f"{NO_SIGN}[a model, {x}]" for x in ("api_calls 0", "no result.json")]),
    ("a gap in the days is passed over", [(RUNNER, 'if [d["day"] for d in days] != list(range(len(days))):', "if False:"),
     (CLIENT, 'if [c[-1]["context"]["day"] for c in calls] != list(range(len(calls))):', "if False:")], [f"{REFUSED}[without_the_line_of_day_2]", f"{CALLS}a_log_that_is_not_what_the_first_attempt_left_is_refused[a day missing]"]),
    ("a note of anybody counts", [(RUNNER, 'event["type"] == "note" and event["actor"] == "run-operator" and', 'event["type"] == "note" and')], [f"{NOTE}[of_somebody_else]"]),
    ("a note on any arm counts", [(RUNNER, "        if n.arm != self.arm:\n", "        if False:\n")], [f"{NOTE}[for_another_arm]"]),
    ("a note counts whatever episodes it plays", [(RUNNER, SAME, "        if False:\n")], [f"{NOTE}[for_other_episodes]"]),
    # The cited run has to be the latest only of those before the note.
    ("a note serves every later run", [(RUNNER, LATEST, "        if any(next((r for r in reversed(self.runs) if e in r.episodes and r.seq < n.seq), None) is not run for e in mine):\n")], [f"{NOTE}[that_served_a_run_before]"]),
    # Only a run after the note uses it up. A later run before the note does not matter.
    ("a note counts whichever earlier run it cites", [(RUNNER, LATEST, "        if any(r.seq > n.seq and {*r.episodes} & {*mine} for r in self.runs):\n")], [f"{NOTE}[on_a_run_before_the_last]"]),
    # Without the second edit the rule on an episode's second failure takes the finished run for a failure and refuses the note for that.
    ("a note counts whether the cited run failed or ended ok", [(RUNNER, '        if run.exit == 0:\n            return f"cites {run.id}, which ended ok"\n', ""),
     (RUNNER, 'if n.kind == "RETRY 10.4" and not n.field and any(', 'if n.kind == "RETRY 10.4" and not n.field and run.exit != 0 and any(')], [f"{NO_NOTE}[before_a_run_that_ended_ok]"]),
    ("a cited run whose end has no exit code is taken for one that has not failed", [(RUNNER, '        if run.exit == 0:\n            return f"cites',
     '        if run.ended and not run.exit:\n            return f"cites')], RETRY[2:]),
    ("a note counts though the cited run ended after it", [(RUNNER, "        if run.ended and run.ended > n.seq:\n", "        if False:\n")], [f"{NOTE}[filed_before_that_run_had_ended]"]),
    # The cited run is still the latest of its own episodes.
    ("a note counts whatever training seed it is about", [
     (RUNNER, SAME, '        if sorted(e.rsplit("/", 1)[0] for e in [*mine, *n.but]) != sorted(e.rsplit("/", 1)[0] for e in run.episodes):\n'),
     (RUNNER, LATEST, "        if any(r.seq > run.seq and {*r.episodes} & {*run.episodes} for r in self.runs):\n")], [SEED]),
    ("a note serves the arm's next run, whatever its training seed", [(RUNNER, LATEST, "        if any(r.seq > run.seq for r in self.runs):\n")], [SEED]),
    ("a run that was refused uses up the note", [(RUNNER, STALE, "not stale(r.start) and")], [f"{DAYS}a_run_that_was_refused_does_not_use_up_the_note"]),
    ("an earlier file counts whatever training seed it is of", [(RUNNER, SKIPS,
     SKIPS.replace("episode not in run.episodes", 'episode.rsplit("/", 1)[0] not in [e.rsplit("/", 1)[0] for e in run.episodes]'))], [f"{DAYS}only_an_official_run_of_the_same_episode_takes_the_place_of_one_without_a_file"]),
    # The second edit takes the episode of an arm without a training seed for the same one, and no other training seed's.
    ("an earlier file counts whatever arm it is of", [(RUNNER, 'and d["kind"] == "official" and d["arm"] == a.arm:', 'and d["kind"] == "official":'),
     (RUNNER, SKIPS, SKIPS.replace("episode not in run.episodes", 'not {episode, episode.rsplit("/", 1)[0] + "/-"} & {*run.episodes}'))], [f"{DAYS}only_an_official_run_of_the_same_episode_takes_the_place_of_one_without_a_file"]),
    # Its command names no episode (7.1), so the fault reads them from its records.
    ("a training run counts as an attempt at the pairs of its curve", [(RUNNER, 'episodes=recorded(d.get("cmd") or [], paths),',
     'episodes=recorded(d.get("cmd") or [], paths) or sorted(finished(None, f.read_bytes() if (f := self.results / d["run_id"] / "episodes.jsonl").exists() else b"")),')], [f"{DAYS}only_an_official_run_of_the_same_episode_takes_the_place_of_one_without_a_file"]),
    ("a dev run counts as an attempt", [(RUNNER, 'and d["kind"] == "official" and d["arm"] == a.arm:', 'and d["arm"] == a.arm:')], [f"{DAYS}only_an_official_run_of_the_same_episode_takes_the_place_of_one_without_a_file"]),
    ("all lines of a note are read and not the first alone", [(RUNNER, 'NOTE.fullmatch(event["data"]["text"].split("\\n")[0])', 'NOTE.fullmatch(event["data"]["text"])')], [*RETRY, f"{THIRD}[its_folder_is_gone]"]),
    ("a note counts that was filed after the run began", [(RUNNER, "self.notes = [n for e in self.before if", "self.notes = [n for e in events if")], [LATE]),
    ("--anew is taken and changes nothing", [(RUNNER, "        if filed and not a.anew:", "        if filed:")], [f"{DAYS}with_the_argument_of_10_8_nothing_comes_from_file"]),
    # ---- what stops a run before it plays (D-0459 to D-0461, event 4248), and what does not
    ("a line of the ledger that cannot be read is passed over", [(RUNNER, ('        if lost := [e["_corrupt"] for e in events if "_corrupt" in e]:\n'
      '            raise Refused(f"line {lost[0]} of the ledger cannot be read, so it does not say what was played before")\n'),
      '        events = [e for e in events if "_corrupt" not in e]\n')], [f"{DAYS}a_line_of_the_ledger_that_cannot_be_read_stops_the_run"]),
    ("a broken episode is played from day 0 if no note counts", [(RUNNER, "        if broken and not self.note:  ", "        if broken and False:  ")], [
        LATE, SEALED, *(f"{NOTE}[{x}]" for x in ("that_nobody_filed", "of_somebody_else", "for_another_arm", "for_other_episodes",
        "that_served_a_run_before", "that_a_run_still_under_way_uses", "on_a_run_before_the_last", "filed_before_that_run_had_ended",
        "on_a_second_failure_without_a_decision", "whose_decision_was_filed_after_it", "whose_question_somebody_else_answered",
        "whose_question_hari_answered_after_it", "that_says_that_a_finished_episode_broke", "that_plays_what_a_programming_error_broke"))]),
    ("a run that is still under way is no attempt", [(RUNNER, "return run.ended is None or not files", "return not files")],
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
    ("the episodes of a run that is set aside are played anew", [(RUNNER, "        if old := self.aside(episode):\n", "        if old := None:\n")], [
        *(f"{ASIDE}[{x}]" for x in ("a trajectory", "one episode's answers", "one answer changed")), *WHOLE]),
    ("a changed file stops the run that plays an episode again", [(RUNNER, CARED, "            if True:\n")], [f"{ASIDE}[one answer changed]"]),
    # The first of the two edits on llm-engineer's page. The second let an empty line pass, which the test's changed log no longer has.
    ("a changed file of a run that is set aside is played", [
     (RUNNER, 'record, data = self.intact(old, "episodes.jsonl"), self.intact(old, name)',
      'record, data = self.intact(old, "episodes.jsonl"), (f := self.results / old.id / name).is_file() and f.read_bytes() or None')], [f"{ASIDE}[one answer changed]", f"{GONE}[changed]"]),
    ("an episode is played from file though its record is gone", [(RUNNER, "if record is not None and data is not None and episode in finished(old, record):", "if data is not None:")], [f"{ASIDE}[the records]"]),
    ("only the run that the decision started plays the episode to its last day", [(RUNNER, BOTH, "        for run in (self.this,):\n")], [f"{DAYS}a_further_run_of_an_episode_that_is_set_aside_does_the_same", *WHOLE[1:]]),
    ("a model is asked anew for an episode whose answers are gone", [(RUNNER, CARED, "            if False:\n")], [f"{GONE}[gone]", f"{GONE}[changed]"]),
    # ---- from which day on a model's calls are new
    ("the last day on file is asked anew, though it has a reply", [(CLIENT, CARRY, CARRY.replace("for call in calls]", "for call in calls[:-1]]"))], [f"{NEW}[a reply]", f"{NEW}[a second try that brought a reply]"]),
    ("they are new from the first day that is not on file, after transport fallbacks too", [(CLIENT, POP, "")], [
        f"{NEW}[a transport fallback]", f"{NEW}[a second try that timed out]", f"{NEW}[{HALF}]", f"{NEW}[the outage]",
        *BUDGET, f"{CALLS}a_run_lost_after_its_record_asks_only_its_last_fallbacks_anew"]),
    ("they are new from the first transport fallback of the episode", [(CLIENT, POP,
     '    while calls and not (whole or mismatch) and any(c[-1]["counted_as"] == "transport" for c in calls):\n        calls.pop()\n')], [f"{NEW}[{x}]" for x in (
        "a reply after a transport fallback", "a refusal", "a reply that is prose", "a timeout after a transport fallback", HALF, "the outage")]),
    # The call that had not ended is left out only after the last fallbacks were looked for.
    ("a call that has not ended hides the transport fallback before it", [(CLIENT, GAP, "    calls += [tries] if tries else []\n" + GAP),
     (CLIENT, CARRY, CARRY.replace("for call in calls]", 'for call in calls if call[-1]["counted_as"]]'))], [f"{NEW}[{HALF}]"]),
    ("a timeout is taken for a transport fallback", [(CLIENT, POP, POP.replace('== "transport"', 'in ("transport", "timeout")'))], [f"{NEW}[a timeout]", f"{NEW}[a timeout after a transport fallback]"]),
    ("a second try that timed out is taken for a timeout", [(CLIENT, POP, POP.replace('["counted_as"]', '["event"]'))], [f"{NEW}[a second try that timed out]", f"{NEW}[{HALF}]", f"{NEW}[the outage]"]),
    ("a call is on file when its first try has ended", [(CLIENT, GAP, "    calls += [tries] if tries else []\n" + GAP)], [f"{NEW}[a call that ended between its two tries]"]),
    ("day 0 is taken for no day at all", [(CLIENT, "calls = calls[:min([*mismatch, len(calls)])]", "calls = calls[:min([*mismatch, len(calls)]) or None]"),
     (CLIENT, POP, POP.replace("while calls and", "while calls[1:] and"))], [f"{CALLS}transport_fallbacks_from_the_first_day_on_are_all_asked_anew", f"{MISMATCH}[on day 0]"]),
    ("the reply of another model stands", [(CLIENT, "calls = calls[:min([*mismatch, ", "calls = calls[:min([*(day + 1 for day in mismatch), ")], [f"{MISMATCH}[on day 2]", f"{MISMATCH}[on day 0]"]),
    ("the transport fallback before a mismatch is asked anew", [(CLIENT, POP, POP.replace("not (whole or mismatch)", "not whole"))], [f"{MISMATCH}[on day 2]"]),
    ("whether it was a mismatch is read from the note that serves the run", [
     (CLIENT, "def on_file(lines, lost=None, whole=False):", 'def on_file(lines, lost=None, whole=False, cause="served-mismatch"):'),
     (CLIENT, 'if c[-1]["served_mismatch"]]', 'if c[-1]["served_mismatch"] and cause == "served-mismatch"]'),
     (RUNNER, "return on_file(lines, lost, whole)", "return on_file(lines, lost, whole, self.note.cause)")], [f"{CALLS}a_mismatch_is_one_of_the_run_whose_log_is_played"]),
    ("the first run's budget stop stops the second run", [(CLIENT, "    calls, tries = [], []\n", "    calls, tries, stop = [], [], []\n"),
     (CLIENT, '        if c["event"] != "budget_stop":\n            tries.append(c)\n', '        (stop if c["event"] == "budget_stop" else tries).append(c)\n'),
     (CLIENT, CARRY, CARRY.replace("for c in call]", "for c in [*stop, *call]]"))], BUDGET),
    ("transport fallbacks from file do not count towards the outage", [(RUNNER, 'outages += rec["counted_as"] == "transport"',
     'outages += rec["counted_as"] == "transport" and rec["run_id"] == os.environ["HARNESS_RUN_ID"]')], [f"{CALLS}transport_fallbacks_from_file_count_towards_the_outage"]),
    ("the prompt is not compared with the logged one", [(CLIENT, 'if prompt_sha256(messages) != rec["prompt_sha256"]:', "if False:")], [f"{CALLS}the_runner_stops_at_a_prompt_that_is_not_the_logged_one"]),
    ("otherwise is a number for an arm that calls a model", [(RUNNER, '"days": len(found[1]), "otherwise": None,', '"days": len(found[1]), "otherwise": 0,')], [f"{NEW}[a reply]"]),
    # ---- what a model's retry books
    ("the lines from file get the retry's ID", [(CLIENT, CARRY, CARRY.replace('{"cost_usd"', '{"run_id": os.environ.get("HARNESS_RUN_ID"), "cost_usd"'))], [f"{CALLS}a_retrys_log_has_the_lines_from_file_with_the_run_that_made_each_call"]),
    ("the lines from file keep their charge", [(CLIENT, CARRY, CARRY.replace(' "charged_usd": 0.0,', ""))], [f"{CALLS}a_retrys_log_has_the_lines_from_file_with_the_run_that_made_each_call"]),
    ("api_calls has the new calls only", [(CLIENT, "            self.attempts += 1\n", '            self.attempts += rec["run_id"] == os.environ.get("HARNESS_RUN_ID")\n')], [f"{CALLS}calls_and_tokens_count_the_lines_from_file_and_the_cost_does_not", *WHOLE]),
    # The lines keep their charge of 0, and the client's own total takes what the provider had reported for them.
    ("cost_usd has what the first run booked too", [(CLIENT, "        self.kept = list(calls)\n        self._sync()\n",
     '        self.kept = list(calls)\n        self._sync()\n        self.charged += sum(_usd(_get(c["response"], "usage", "cost")) or 0 for call in calls for c in call)\n')], [f"{CALLS}calls_and_tokens_count_the_lines_from_file_and_the_cost_does_not"]),
    ("a run that asks nothing does not say that its model was a live one", [(CLIENT,
     "        self._book()                                             # a run that asks nothing new says too that its model is a live one\n", "")], WHOLE),
    # ---- counts, arguments, compiled files
    ("a set of counts may lack a name", [(RUNNER, "if not (whole(counts) and set(counts) == set(names)):", "if not (whole(counts) and set(counts) <= set(names)):")], [f"{OUR_OWN_COUNTS}[llm-A-a name missing]"]),
    ("a count may be below zero", [(RUNNER, "return type(x) is int and x >= 0 or ", "return type(x) is int or ")], [f"{OUR_OWN_COUNTS}[{x}]" for x in ("ppo-one below zero", "ppo-one below zero by field", "llm-A-one below zero")]),
    ("a shortened argument is taken", [(RUNNER, "allow_abbrev=False", "allow_abbrev=True")], [f"{CHECKPOINTS}a_shortened_argument_is_refused"]),
    ("only an arm that calls a model or was trained has to start from the main checkout", [(RUNNER, 'if filed.get("kind") == "official" and lab != ROOT:',
     'if filed.get("kind") == "official" and lab != ROOT and a.arm in (*MODEL_ARMS, *TRAINED):')],
     [f"{CHECKPOINTS}an_official_run_of_any_arm_starts_from_the_main_checkout"]),
    ("the instructions are not compared as they are stored", [(RUNNER, KINDS, KINDS.replace('"_co_code_adaptive", ', ""))], [f"{IN_ONE_THING}[an instruction as Python stores it]"]),
    ("the stack size is not compared", [(RUNNER, KINDS, KINDS.replace('"co_stacksize", ', ""))], [f"{IN_ONE_THING}[another stack size]"]),
    ("the kinds of the names are not compared", [(RUNNER, KINDS, '("_co_code_adaptive", "co_stacksize")')], [f"{IN_ONE_THING}[a plain name for a cell]"]),
    ("only the outermost code object is compared in this way", [(RUNNER,
     '\n            and all(same_code(x, y) for x, y in zip(a.co_consts, b.co_consts, strict=True) if hasattr(x, "co_code")))\n', ")\n")], [f"{IN_ONE_THING}[{x}]" for x in (
        "an instruction as Python stores it", "another stack size", "a plain name for a cell")]),
    ("experiments/ is no package of its own", [("experiments/__init__.py", None, None)], [f"{COMPILED}a_package_of_our_name_in_the_environment_does_not_play_in_place_of_ours"]),
    # ---- no second draw (round 2, D-0539; llm-engineer's)
    # 1: days on record without a record of the episode
    ("an ended run without an episodes.jsonl is no attempt, whatever else is on record", [(RUNNER, 'files = {"episodes.jsonl", LOG, *', 'files = {"episodes.jsonl"} or {*')],
     [*each(UNNOTED), *each(NOTED), *each(ENDED_OK, ("no note", "a note")), f"{SECOND}a_model_is_not_asked_anew_in_place_of_a_run_without_its_record_that_is_set_aside"]),
    ("a call log alone makes an ended run no attempt", [(RUNNER, 'files = {"episodes.jsonl", LOG, *', 'files = {"episodes.jsonl", *')],
     [f"{UNNOTED}[llm-A-{x}]" for x in ("exit 1", "no exit")]),
    ("a file of the days alone makes an ended run no attempt", [(RUNNER, "LOG, *(days_name(*e.rsplit", "LOG, *(e or days_name(*e.rsplit")],
     [f"{UNNOTED}[planned-{x}]" for x in ("exit 1", "no exit")]),
    ("an ended run is no attempt though its own files show a played day", [(RUNNER, " or any(self.shows(run, f) for f in files)", "")],
     [f"{SECOND}an_ended_run_whose_own_files_show_a_played_day_is_an_attempt[{arm}-{x}]" for arm in ("planned", "llm-A") for x in ("no note", "a note")]),
    ("every ended run is an attempt", [(RUNNER, "return run.ended is None or not files.isdisjoint(run.files) or", "return True or")],
     [f"{SECOND}an_ended_run_with_no_file_of_days_and_no_record_is_no_attempt[{arm}-{x}]" for arm in ("planned", "llm-A") for x in ("ok", "exit 1", "no exit")]),
    ("a run that ended ok without its record is followed by another", [(RUNNER, 'and (a.arm in MODEL_ARMS or "episodes.jsonl" not in done.files)', "and a.arm in MODEL_ARMS")],
     [f"{ENDED_OK}[planned-{x}]" for x in ("no note", "a note")]),
    # 2: a file that is lost from a day on
    ("the latest file decides, though it is lost from a day on", [(RUNNER, "            if lost is None: ", "            if True: ")], each(LACKS, None)),
    ("an earlier file takes the place of the days that the later one has", [(RUNNER, "what + theirs[len(what):]", "theirs")],
     [f"{SECOND}an_earlier_log_that_is_shorter_leaves_the_later_days_to_the_later_log", f"{THIRD}[lost_from_day_4]"]),
    ("two files that differ are not compared", [(RUNNER, "enumerate(zip(what, theirs, strict=False)) if x != y]", "enumerate(zip(what, theirs, strict=False)) if False]")], each(DIFFER, None)),
    ("a day that was asked again after a transport fallback is a difference", [
        (CLIENT, POP, "")],
     [f"{SECOND}a_day_that_was_asked_again_after_a_transport_fallback_is_no_difference"]),
    # 3: --anew
    ("a model takes --anew", [(RUNNER, "            if a.anew:\n                faults.append", "            if False:\n                faults.append")],
     [f"{SECOND}anew_is_refused_for_an_arm_that_calls_a_model[{x}]" for x in ("no note", "a note")]),
    ("the result does not say that --anew was used", [(RUNNER, '            said["anew"] = True\n', "            pass\n")], [f"{SECOND}the_result_says_that_anew_was_used"]),
    # 4: a model's finished episode
    ("a model's finished episode is played again", [(RUNNER, 'and (a.arm in MODEL_ARMS or "episodes.jsonl" not in done.files)', 'and "episodes.jsonl" not in done.files')],
     [f"{SECOND}a_models_episode_that_ended_ok_is_not_played_again", LATER]),
    ("only the latest attempt can have finished a model's episode", [(RUNNER, "and (r.exit == 0 or a.arm not in MODEL_ARMS)), None)", "), None)")], [LATER]),
    ("a model's finished episode is refused though its run is stale", [(RUNNER, "done = next((r for r in reversed(self.runs) if", "done = next((r for r in reversed([*runs.values()]) if")],
     [f"{SECOND}a_models_episode_of_a_stale_run_that_ended_ok_is_played"]),
    ("what ended ok is refused though it is set aside", [(RUNNER, "not in done.files) and not self.aside(e):", "not in done.files):")],
     [*WHOLE, f"{SECOND}an_arm_whose_answers_repeat_is_played_anew_in_place_of_such_a_run"]),
    # 5: a file that is gone without a word
    ("a file that is gone counts as never made, though the run's own files show a played day", [(RUNNER, " or not folder.is_dir() or self.shows(run, name)", " or not folder.is_dir()")],
     [f"{GONE_DAYS}[llm-A-api_calls]", f"{GONE_DAYS}[planned-a trajectory]"]),
    ("a run that made no call has lost its call log", [(RUNNER, '.get("api_calls", 0) > 0', '.get("api_calls", 0) >= 0')], [f"{NO_SIGN}[a model, api_calls 0]", f"{SECOND}an_ended_run_whose_result_shows_no_call_is_no_attempt"]),
    ("a run without a result.json has lost its call log", [(RUNNER, 'return (folder / "result.json").is_file() and', 'return not (folder / "result.json").is_file() or')],
     [f"{NO_SIGN}[a model, no result.json]"]),
    ("a run without a trajectory has lost its file of the days", [(RUNNER, 'Path(name).with_suffix(".npz").name).exists()', 'Path(name).with_suffix(".npz").name).name')],
     [f"{NO_SIGN}[no model]"]),
    # 6: the days on file that were not played from it
    ("not_played is always 0", [(RUNNER, '"not_played": found[2]}', '"not_played": 0}')], [f"{DAYS_LEFT}[lost]", f"{DAYS_LEFT}[lost from day 3]", f"{CALLS_LEFT}[lost]"]),
    ("not_played counts the days from file too", [(RUNNER, "left = held.keys() - range(len(what))", "left = held.keys()")], [f"{DAYS_LEFT}[plain]", f"{CALLS_LEFT}[plain]", *RETRY]),
    ("an episode without a day from file has no entry", [(RUNNER, ENDS, ENDS.replace("if what or left", "if what"))],
     [f"{DAYS_LEFT}[lost]", f"{CALLS_LEFT}[lost]", f"{CALLS}transport_fallbacks_from_the_first_day_on_are_all_asked_anew"]),
    ("the days of a file that the note calls lost are not counted", [(RUNNER, "answered(file.read_bytes(), model) if file.is_file()", "answered(file.read_bytes(), model) if data is not None")],
     [f"{DAYS_LEFT}[lost]", f"{CALLS_LEFT}[lost]"]),
    ("a call that had not ended counts as an answer on file", [(RUNNER, 'if not model or d["counted_as"]:', "if True:")], [f"{NEW}[a call that ended between its two tries]"]),
    ("a line that cannot be read ends the count with an error", [(RUNNER, "contextlib.suppress(ValueError, KeyError, TypeError)", "contextlib.nullcontext()")], each(LACKS, None)),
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
