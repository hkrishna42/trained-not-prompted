"""The days that were played stand (T3.5b; protocol 10.4, 10.5, 10.8, 9.4 and 7.1 as the supplement to T2.9b leaves them), for the
arms that call no model. test_calls_on_file.py has those that do. Written before the code, apart from point 8 below: on the runner of
9520776 every test here is red, but for the last, which shows that dev and smoke runs stay as they are.

THE INTERFACE (D-0412). The text leaves these open, and a test needs one answer to each. No more is fixed than the tests ask. The words
marked (a), (b) and (c) are the lead's rulings on what D-0412 left open (event 4216). Their reasons stand in
docs/review_responses/T3.5b-tests.md, which also says which test holds which point.
1. The file of the days played is blobs/<world_id>__seed<eval_seed>.jsonl in the run's folder, named as the episode's trajectory is,
   in official runs only. It has one line of JSON for each day, in order from day 0, {"day": 0, "action": {"price": [...],
   "order": [...]}}, with the action as the trajectory keeps it and nothing else. For an arm that calls a model the file is its
   call log, llm_calls.jsonl. (b) oracle, oracle-list and hindsight leave one wherever the runner receives their answers day by
   day, as every arm does: the code has no exception for them. They never play from it, so one of theirs that is absent or changed
   stops nothing.
   episode() takes the path of the file from its caller as days_file, as it takes run_dir, and writes none if it is given none. main()
   gives the name above. An official training run plays a pair once for each of its checkpoints, so experiments/ppo/run.py puts the
   checkpoint's number in front: blobs/<KK>__<world_id>__seed<eval_seed>.jsonl (event 4036). That call changes with T3.5b's code.
2. The runner learns from the ledger what a run plays from file, as 9.4 says for policy-as-code: from run-operator's note in 7.1's
   form that serves the run. There is no argument for it, because 7.1's stop 9 lets a command differ from its line in the episodes
   and the cap alone. In the note's `files` a file has its path in the run's folder as its name.
   (a) For an arm that plays several episodes in a run, the latest run, not stale, that has a file of the episode decides. If it broke
   the episode off, its file is played; if it finished it, the episode is played anew. So an episode that run 1 finished and run 2 broke
   off comes from run 2's file. A finished episode comes from file in two cases, both 10.4's: its run is set aside, or it is a model's and
   its run was lost after the record was written.
3. A run that takes the place of one that is set aside is started with ./h run exec --decision D-<n>, and that decision's choice
   names the run that is set aside within its first 400 characters, which are what the ledger keeps. A further run finds it
   through the run that its note cites. The runner does not ask whether the decision was reviewed and approved (event 4216).
4. An earlier run is stale if C4 of ./h check has it so: a freeze that its arm uses has another tree now. Today's C4 counts every
   freeze that the run recorded; T0.10's patch leaves out those of other arms and the freezes analysis, realism and fit. The builder
   took the patch's form (D-0460), and the tests hold what both have.
5. --anew: nothing comes from file, and no note serves the run (10.8). Round 2 (D-0539, 3): an official run of an arm that calls a model
   is refused with it, and the result.json of another has `anew`: true.
6. result.json of every official run has `note_seq`, the sequence number of the note that serves it, or null, and `from_file`, a list
   with one object for each episode that has days from file: world_id, eval_seed, first_attempt (the ID of the run whose file was
   played), days (their number) and otherwise (on how many of them the arm now answered otherwise). (c) For an arm that calls a model
   otherwise is null: no action of the first attempt is on file there, and a prompt that has not the logged hash ends the run. Its
   result.json also has calls_from_file, the number of lines in its own call log that are from file. None of this goes into the
   episode record, which 10.4 and 10.8 compare field by field. Round 2 (D-0539): each object of `from_file` also has `not_played`, the number
   of days with an answer in the episode's file, as far as it can be read, that did not come from file. An episode of which no day comes
   from file has an object too, with days 0, if not_played is above 0.
7. The runner refuses a file by ending with another exit status than 0 before it starts an arm's process. Its message names the file,
   and it leaves no episodes.jsonl, so that the refused run is no attempt (7.1). If it is an earlier run's episodes.jsonl that cannot be
   read, the message has that run's ID too, since every run has a file of that name. Of a file that counts as lost from some day on
   (7.1: `files=lost:<day>,...`) whatever stands from that day on refuses nothing. Before that day none may be missing, and the
   sha256 of the whole file has to be on record as ever.
8. The builder's decisions, which the text allows, with tests that came after his code. The runner refuses a run in the same way if the
   latest earlier attempt at one of its episodes did not end ok, or has no end on record, and no note that counts serves the run
   (D-0459). Its message has the ID of that earlier run. An earlier attempt that ended ok refuses nothing for an arm that calls no model
   (D-0539, 4: for one that calls a model it refuses, test_second_draw.py). On declared test and shift
   worlds the runs of every campaign are earlier attempts, elsewhere those of the same campaign and version of the arm: the tree of
   its freeze or, if a run records none, the hash of its configuration (D-0460). And if the harness cannot read a line of the
   ledger, no official run that asks it for earlier runs plays; the message has "line <n>" (event 4248).

Policy-as-code's part, its fallback days and the ends of its process, is T4.6's. Its tests belong beside these, in a file of their
own on the same Lab: the note and the file of the days have the same form there, with a line for each fallback day."""
import json
import os
import shutil
import subprocess

import pytest
import simkit as K
from labkit import Lab, day_lines, days, rid, zeros
from test_arm_process import REFERENCE, ROOT, add, lines, model_run, plant
from test_arm_process import WORLD as MONTH
from test_arm_process import run as plain_run

T = 12
WORLD = K.make_world(n=2, t=T, family="dev", world_id="dev-on-file", q_max=64)


@pytest.fixture
def lab(tmp_path):
    return Lab(tmp_path, WORLD)


def of_seed(run, seed=0):
    """What result.json says of this seed's days from file: the run they are from and their number, or None."""
    got = [(x["first_attempt"], x["days"]) for x in run.result["from_file"] if (x["world_id"], x["eval_seed"]) == ("dev-on-file", seed)]
    return got[0] if got else None


def refused(run, word):
    """Whether the runner refused this run, as point 7 has it, with this word in its message."""
    return run.exit and run.started == 0 and run.episodes is None and word in run.said


# ------------------------------------------------------------------ the file
def test_each_answer_is_on_disk_before_the_arm_hears_the_next_morning(lab):
    """10.4: "In an official run the runner keeps, on disk and day by day, every answer it has received in the episode that is being
    played, … and no profit." On the sixth morning the arm ends the runner, the episode's process and itself at once."""
    run = lab.run(1, "31415K")
    assert run.exit == -9 and lab.played(1) == days("31415")


def test_there_is_one_file_for_each_episode_and_it_stays_with_the_run(lab):
    """10.4: "There is one file for each episode, and it stays with the run." The harness has recorded both when the run ends. Nothing was
    played before, so result.json names no note and no days from file."""
    run = lab.run(1, "314159265358", "271828182845", seeds=(0, 7))
    assert run.exit == 0, run.said
    assert [lab.played(1, seed) for seed in (0, 7)] == [days("314159265358"), days("271828182845")]
    recorded = lab.harness.build_state()["runs"][rid(1)]["files"]
    assert {str(lab.days_file(1, seed).relative_to(run.folder)) for seed in (0, 7)} <= recorded.keys()
    assert (run.result["note_seq"], run.result["from_file"]) == (None, [])


# The curve of a training run in little: one pair again and again into one folder, twice with a path from the caller and once without.
CURVE = """
import os
import sys
from pathlib import Path

from experiments import evaluate

run_dir = Path(os.environ["HARNESS_RUN_DIR"])
(run_dir / "blobs").mkdir()
for name in ("01__dev-on-file__seed0.jsonl", "02__dev-on-file__seed0.jsonl", None):
    given = {"days_file": run_dir / "blobs" / name} if name else {}
    evaluate.episode("planned", Path(sys.argv[4]).resolve(), 0, None, run_dir, **given)
"""


def test_the_caller_of_episode_says_where_the_file_goes(lab):
    """10.4: "There is one file for each episode". An official training run plays one pair once for each checkpoint, through episode(), so a
    name made of the world and the seed would bring its episodes together in one file. Two of them leave two whole files here, and a
    third, for which the caller gives no path, leaves none (event 4036)."""
    run = lab.run(1, "1" * T, "2" * T, "3" * T, how=("-c", CURVE))
    assert run.exit == 0, run.said
    assert {f.name: lines(f) for f in run.folder.rglob("*.jsonl")} == {
        "01__dev-on-file__seed0.jsonl": days("1" * T), "02__dev-on-file__seed0.jsonl": days("2" * T)}


# ------------------------------------------------------------------ the retry
@pytest.mark.parametrize("ends", ["the arm's process", "the whole group", "the whole group, closed by hand"])
def test_a_retry_plays_the_days_on_file_and_then_the_arms_answers(lab, ends):
    """10.4: "A retry of such an episode gives the arm the same mornings from day 0, so that its state is rebuilt, but up to the last
    day with an answer … on file it plays what is on file, whatever the arm answers now. From the next day on it plays the arm's
    answers." The first attempt is the runner's own. If the arm's process alone was ended, the harness has recorded the end and the
    ledger holds the file's sha256. If the whole group was, the note gives it. Or the run-operator has closed the run (T0.10): then the
    ledger holds it, with an end that has no exit code."""
    lab.run(1, "11111" + ("k" if ends == "the arm's process" else "K"))
    if ends == "the whole group, closed by hand":
        lab.ends(1, None)
    note = lab.note(1, files=lab.hashes(1) if ends == "the whole group" else "ledger")
    run = lab.run(2, "2" * T)
    assert run.exit == 0, run.said
    assert lab.orders(2) == "11111" + "2" * 7
    assert run.heard == lab.mornings(2)
    assert run.result["note_seq"] == note
    assert run.result["from_file"] == [{"world_id": "dev-on-file", "eval_seed": 0, "first_attempt": rid(1), "days": 5, "otherwise": 5, "not_played": 0}]
    assert lab.played(2) == days("11111" + "2" * 7), "the retry's own file has the days from file too"


def test_the_result_counts_the_days_on_which_the_arm_now_answers_otherwise(lab):
    """10.4: "The result gives … the number of those on which the arm now answered otherwise." On day 1 the arm orders 3 and not 1, and
    on day 3 it orders the same at another price. After the days on file nothing is compared."""
    lab.earlier(1, "111111")
    lab.note(1)
    run = lab.run(2, "131$11" + "2" * 6)
    assert run.exit == 0, run.said
    assert lab.orders(2) == "111111222222"
    assert [x["otherwise"] for x in run.result["from_file"]] == [2]


def test_the_copy_is_whole_before_the_first_day(lab):
    """10.4: "Before its first day it copies what it will play from file into its own file, so that a further run finds all of it, however
    early this one ends." This one ends on its first morning."""
    lab.earlier(1, "11111")
    lab.note(1)
    lab.run(2, "K")
    assert lab.played(2) == days("11111")


@pytest.fixture(scope="module")
def watched(tmp_path_factory):
    """A retry with five days from file: its own file when it has ended, and how many lines that file held each time that it was opened for
    writing under its own name, and each time that os.fsync flushed it to the disk."""
    lab = Lab(tmp_path_factory.mktemp("watched"), WORLD)
    lab.earlier(1, "11111")
    lab.note(1)
    what = lab.watches(lab.days_file(2).name)
    run = lab.run(2, "2" * T, env={"PYTHONPATH": str(lab.tree)})
    assert run.exit == 0, run.said
    return lab.played(2), *what()


def test_the_copy_is_made_in_one_step(watched):
    """The supplement, Y5: "A retry's copy is made in one step, so that half of it never stands as a file." So the file is never opened for
    writing under its own name while it lacks one of the five days."""
    held, opened, _ = watched
    assert held == days("11111" + "2" * 7) and min(opened, default=5) >= 5


def test_each_day_is_flushed_to_the_disk(watched):
    """10.4 keeps the days "on disk", and what it speaks of first is "loss of the machine", which takes with it what is only in the
    machine's memory. So os.fsync follows each new day, as it follows each line of the client's log."""
    assert set(range(6, T + 1)) <= set(watched[2])


# ------------------------------------------------------------------ further runs
def five_of_two_runs(lab):
    lab.earlier(1, "111")
    lab.note(1)
    lab.earlier(2, "11122")
    lab.second_note(2)


def ended_before_it_had_a_file(lab):
    lab.earlier(1, "111")
    lab.note(1)
    lab.earlier(2)
    lab.second_note(2)


def whose_sha256_is_in_the_first_note(lab):
    lab.earlier(1, "111", code=None)
    lab.note(1, files=lab.hashes(1))
    lab.earlier(2)
    lab.second_note(2)


def neither_has_a_file(lab):
    lab.earlier(1)
    lab.note(1)
    lab.earlier(2)
    lab.second_note(2)


def the_one_before_is_stale(lab):
    lab.earlier(1, "111", freezes={"sim": "another", "test-worlds": "another", "arm:planned": "another"})
    lab.earlier(2)
    lab.note(2)


def its_folder_is_gone(lab):
    five_of_two_runs(lab)
    lab.folder(2).rename(lab.tree / "gone")
    lab.second_note(2, files="lost")


def no_file_is_left(lab):
    its_folder_is_gone(lab)
    lab.days_file(1).unlink()


def lost_from_day_4(lab):
    five_of_two_runs(lab)
    lab.second_note(2, files="lost:4," + lab.hashes(2))


def lost_from_day_4_with_later_days_on_file(lab):
    days_and_a_note(lab, lambda x: "".join([*x[:4], *x[5:]]))


def lost_from_day_4_with_zeros_from_there_on(lab):
    days_and_a_note(lab, lambda x: zeros(x, 4, 5))


def days_and_a_note(lab, damage):
    """The machine was lost in run 2, after seven days; its file is what the damage leaves of them. The note calls it lost from day 4 on."""
    lab.earlier(1, "111")
    lab.note(1)
    lab.earlier(2, left={f"blobs/{lab.days_file(2).name}": damage(day_lines("1112233").splitlines(keepends=True))}, code=None)
    lab.second_note(2, files="lost:4," + lab.hashes(2))


def cut_in_the_middle(lab):
    lab.earlier(1, "111")
    lab.note(1)
    whole = day_lines("11122")
    lab.earlier(2, left={f"blobs/{lab.days_file(2).name}": whole[:-20]})
    lab.second_note(2)


def the_first_was_a_budget_stop(lab):
    lab.earlier(1, "111")
    lab.asks_hari()
    lab.event("answer", "hari", id="Q-001", text="Yes.")
    lab.note(1, "REPLAY 10.5", cause="budget-stop", answer="Q-001")
    lab.earlier(2, "11122")
    lab.note(2)


#                                 the orders from file, and the run whose file they are from
FROM = {five_of_two_runs: ("11122", 2), ended_before_it_had_a_file: ("111", 1), whose_sha256_is_in_the_first_note: ("111", 1),
        neither_has_a_file: ("", None), the_one_before_is_stale: ("", None), its_folder_is_gone: ("111", 1), no_file_is_left: ("", None),
        lost_from_day_4: ("1112", 2), lost_from_day_4_with_later_days_on_file: ("1112", 2), lost_from_day_4_with_zeros_from_there_on: ("1112", 2),
        cut_in_the_middle: ("1112", 2), the_first_was_a_budget_stop: ("11122", 2)}


@pytest.mark.parametrize("before", FROM, ids=lambda x: x.__name__)
def test_a_third_run_plays_from_the_right_file(lab, before):
    """10.4, on a run after two failures: its note cites the second. "If that run's files show that it ended before it had such a file for
    the episode, the latest run before it, not stale, that has one takes its place; if none has, the episode is played from day 0".
    "If the file is lost, the latest run before it, not stale, that still has one takes its place, … if none has, the retry is played
    from day 0." Where the harness recorded no end of a run, the file's sha256 is in "the note that cites the file's run", which need not be
    the note that serves the new one. A file can count as lost from some day on (7.1: `files=lost:<day>,…`; the later of two notes
    counts), "and not before it": after a loss of power a later line can be there without an earlier one, or zeros in the place of some
    (event 4416), and the days before still stand. A line cut off in the middle is no answer (event 3619). And a budget stop is 10.5's, so the failure after it is the episode's
    first "under 10.4", and its note names no decision (7.1)."""
    before(lab)
    orders, first = FROM[before]
    run = lab.run(3, "3" * T)
    assert run.exit == 0, run.said
    assert lab.orders(3) == orders + "3" * (T - len(orders))
    assert of_seed(run) == (first and (rid(first), len(orders)))


# ------------------------------------------------------------------ an arm that plays several episodes in a run
def test_a_finished_episode_is_played_anew_and_the_one_that_broke_off_is_not(lab):
    """10.4: "Finished episodes of an arm that plays several in a run are not played from file when the run is played again after a failure;
    they are played anew". Of ppo's three episodes the first was finished, the second broke off after five days and the third had not
    begun. With 10.4's test for the trained arm of event 3619: "a finished ppo episode is played anew"."""
    lab.trains("ppo", "ppo")
    lab.freeze("arm:ppo", "experiments/arms/ppo.py", "checkpoints/ppo")
    of_104 = {"arm": "ppo", "seeds": (0, 1, 2), "extra": ("--train-seed", "104")}
    lab.earlier(1, {0: "1" * T, 1: "11111"}, finished=(0,), **of_104)
    lab.note(1, arm="ppo")
    run = lab.run(2, *["2" * T] * 3, **of_104)
    assert run.exit == 0, run.said
    assert [lab.orders(2, seed) for seed in (0, 1, 2)] == ["2" * T, "11111" + "2" * 7, "2" * T]
    assert [of_seed(run, seed) for seed in (0, 1, 2)] == [None, (rid(1), 5), None]


def test_the_days_of_an_episode_stand_when_a_further_run_breaks_off_in_an_earlier_one(lab):
    """10.4: the episode in which a run broke off keeps its days "however early" a further run ends. The first run finished seed 0 and
    broke off in seed 1 after five days. The second broke off in seed 0, before it came to seed 1. Its note cites the second, whose
    files show no file for seed 1, so "the latest run before it … that has one takes its place". Of seed 0 the second run has a file and
    broke the episode off, so its two days are played, although the first run had finished it (ruling (a), event 4216)."""
    lab.earlier(1, {0: "1" * T, 1: "11111"}, finished=(0,), seeds=(0, 1))
    lab.note(1)
    lab.earlier(2, {0: "22"}, seeds=(0, 1))
    lab.note(2)
    run = lab.run(3, "3" * T, "3" * T, seeds=(0, 1))
    assert run.exit == 0, run.said
    assert [lab.orders(3, seed) for seed in (0, 1)] == ["22" + "3" * 10, "11111" + "3" * 7]
    assert [of_seed(run, seed) for seed in (0, 1)] == [(rid(2), 2), (rid(1), 5)]


def test_an_episode_that_the_latest_run_finished_is_played_anew(lab):
    """Ruling (a) (event 4216), the other way round: "if it finished it, the episode is played anew". The first run broke off in seed 0 after
    three days. The second played these from file, finished seed 0 and broke off in seed 1. So nothing of seed 0 comes from file any
    more, not from the first run's file either."""
    lab.earlier(1, "111", seeds=(0, 1))
    lab.note(1)
    lab.earlier(2, {0: "111" + "2" * 9, 1: "22222"}, finished=(0,), seeds=(0, 1))
    lab.note(2)
    run = lab.run(3, "3" * T, "3" * T, seeds=(0, 1))
    assert run.exit == 0, run.said
    assert [lab.orders(3, seed) for seed in (0, 1)] == ["3" * T, "22222" + "3" * 7]
    assert [of_seed(run, seed) for seed in (0, 1)] == [None, (rid(2), 5)]


def test_after_a_programming_error_the_other_episodes_are_played_anew(lab):
    """10.4: after a programming error "a new run plays all its episodes but the one that failed, with its ledger note first. This is not
    a retry of the failed episode." So nothing of it comes from file."""
    lab.earlier(1, {0: "1" * T, 1: "11111"}, finished=(0,), seeds=(0, 1, 2))
    note = lab.note(1, "REPLAY 9.4", plays="all-but:dev-on-file/1/-", cause="programming-error", shown="exit:1", broke="dev-on-file/1/-")
    run = lab.run(2, "2" * T, "2" * T, seeds=(0, 2))
    assert run.exit == 0, run.said
    assert [lab.orders(2, seed) for seed in (0, 2)] == ["2" * T] * 2
    assert (run.result["note_seq"], run.result["from_file"]) == (note, [])


@pytest.mark.parametrize("its_file", ["kept", "absent", "changed"])
@pytest.mark.parametrize("arm", ["oracle", "oracle-list", "hindsight"])
def test_a_reference_arm_is_retried_from_day_0(lab, arm, its_file):
    """10.4: "`oracle`, `oracle-list` and `hindsight` are retried from day 0". They never play from the first attempt's file, so one that is
    absent or changed stops nothing (ruling (b), event 4216). The retry leaves a file for each episode as every arm's run does, with each
    day once, though a clean process plays the same actions again (T4.2d)."""
    add(lab.tree, arm.replace("-", "_"), REFERENCE.replace("AT_IMPORT", "").replace("ON_DAY_3", "pass"))
    lab.earlier(1, "99999", arm=arm, seeds=(0, 7))
    if its_file == "absent":
        lab.days_file(1).unlink()
    if its_file == "changed":
        changed(lab)
    note = lab.note(1, arm=arm)
    run = lab.run(2, arm=arm, seeds=(0, 7))
    assert run.exit == 0, run.said
    assert [lab.orders(2, seed) for seed in (0, 7)] == ["1" * T] * 2
    assert [lab.played(2, seed) for seed in (0, 7)] == [[{"day": day, "action": {"price": [5, 5], "order": [1, 1]}} for day in range(T)]] * 2
    assert (run.result["note_seq"], run.result["from_file"]) == (note, [])


# ------------------------------------------------------------------ which file may be played
def changed(lab, seed=0):
    file = lab.days_file(1, seed)
    text = file.read_text()
    assert "[1, 1]" in text
    file.write_text(text.replace("[1, 1]", "[7, 7]", 1))


def changed_after_the_harness_recorded_it(lab):
    lab.earlier(1, "11111")
    changed(lab)
    lab.note(1)


def changed_after_the_note(lab):
    lab.earlier(1, "11111", code=None)
    lab.note(1, files=lab.hashes(1))
    changed(lab)


def recorded_nowhere(lab):
    lab.earlier(1, "11111", code=None)
    lab.note(1, files=lab.hashes(1, "episodes.jsonl"))


def gone_and_not_noted_as_lost(lab):
    lab.earlier(1, "11111")
    lab.days_file(1).unlink()
    lab.note(1)


def without_the_line_of_day_2(lab, files=lambda lab: "ledger", code=1):
    first, second, _, *rest = day_lines("11111").splitlines(keepends=True)
    lab.earlier(1, left={f"blobs/{lab.days_file(1).name}": "".join([first, second, *rest])}, code=code)
    lab.note(1, files=files(lab))


def without_the_line_of_day_2_and_lost_from_day_4(lab):
    without_the_line_of_day_2(lab, lambda lab: "lost:4," + lab.hashes(1), None)


def changed_after_a_note_that_calls_it_lost_from_day_4(lab):
    lab.earlier(1, "1111111", code=None)
    lab.note(1, files="lost:4," + lab.hashes(1))
    changed(lab)


@pytest.mark.parametrize("before", [changed_after_the_harness_recorded_it, changed_after_the_note, recorded_nowhere, gone_and_not_noted_as_lost,
                                    without_the_line_of_day_2, without_the_line_of_day_2_and_lost_from_day_4,
                                    changed_after_a_note_that_calls_it_lost_from_day_4], ids=lambda x: x.__name__)
def test_a_file_that_is_not_what_the_first_attempt_left_is_refused(lab, before):
    """10.4: "The runner plays from a file only if its sha256 is the one in the ledger or in the note that cites the file's run, and stops
    if it is not." 7.1 counts "a file that is absent … as different". And "a day that is missing before one that is on file, is not what
    a failure of the machine leaves behind": the runner refuses such a file too (event 3773). A note that calls the file lost from day 4 on
    changes neither: it is lost from there on "and not before it" (7.1). A run that is refused left no episodes.jsonl, so it "played
    nothing and is no attempt" (7.1)."""
    before(lab)
    run = lab.run(2, "2" * T)
    assert refused(run, lab.days_file(1).name), run.said


def test_a_record_that_cannot_be_read_stops_the_run(lab):
    """10.4 has an episode that was finished played anew, and one that broke off played from its file. A loss of power left zeros in the
    record, so it does not say which of the two this one is."""
    lab.earlier(1, "11111", finished=(0,), code=None)
    record = lab.folder(1) / "episodes.jsonl"
    record.write_text(zeros(record.read_text().splitlines(keepends=True), 0, 0))
    lab.note(1, files=lab.hashes(1))
    run = lab.run(2, "2" * T)
    assert refused(run, "episodes.jsonl") and rid(1) in run.said, run.said


# ------------------------------------------------------------------ which note counts
def that_nobody_filed(lab):
    pass


def of_somebody_else(lab):
    lab.note(1, actor="lead")


def for_another_arm(lab):
    lab.note(1, arm="naive")


def for_other_episodes(lab):
    lab.note(1, plays="all-but:dev-on-file/0/-")


def that_served_a_run_before(lab):
    lab.note(1)
    lab.earlier(2, "11122")


def that_a_run_still_under_way_uses(lab):
    lab.note(1)
    lab.earlier(2, "11122", code=None)


def on_a_run_before_the_last(lab):
    that_served_a_run_before(lab)
    lab.second_note(1)


def filed_before_that_run_had_ended(lab):
    lab.note(1)
    lab.earlier(2, "11122", code=None)
    lab.second_note(2, files=lab.hashes(2))
    lab.ends(2, 1)


def on_a_second_failure_without_a_decision(lab):
    that_served_a_run_before(lab)
    lab.note(2)


def whose_decision_was_filed_after_it(lab):
    that_served_a_run_before(lab)
    lab.note(2, decision="D-0001")
    assert lab.decides("The machine was lost, for the second time.") == "D-0001"


def whose_question_somebody_else_answered(lab):
    lab.asks_hari()
    lab.event("answer", "lead", id="Q-001", text="Yes.")
    lab.note(1, "REPLAY 10.5", cause="budget-stop", answer="Q-001")


def whose_question_hari_answered_after_it(lab):
    lab.asks_hari()
    lab.note(1, "REPLAY 10.5", cause="budget-stop", answer="Q-001")
    lab.event("answer", "hari", id="Q-001", text="Yes.")


def that_says_that_a_finished_episode_broke(lab):
    lab.earlier(2, "11122", seeds=(7, 0), finished=(7,))
    lab.note(2, "REPLAY 9.4", plays="all-but:dev-on-file/7/-", cause="programming-error", shown="exit:1", broke="dev-on-file/7/-")


def that_plays_what_a_programming_error_broke(lab):
    lab.note(1, "REPLAY 9.4", cause="programming-error", shown="exit:1", broke="dev-on-file/0/-")


@pytest.mark.parametrize("before", [
    that_nobody_filed, of_somebody_else, for_another_arm, for_other_episodes, that_served_a_run_before, that_a_run_still_under_way_uses,
    on_a_run_before_the_last, filed_before_that_run_had_ended, on_a_second_failure_without_a_decision, whose_decision_was_filed_after_it,
    whose_question_somebody_else_answered, whose_question_hari_answered_after_it, that_says_that_a_finished_episode_broke,
    that_plays_what_a_programming_error_broke], ids=lambda x: x.__name__)
def test_a_broken_episode_is_not_played_again_without_a_note_that_counts(lab, before):
    """7.1: "Every attempt after the first needs a ledger note made before it started", and "An attempt without its note is never used, even
    where no earlier attempt completed". So the runner refuses it and names the run that wants a note (D-0459). "A note counts only if
    all of these hold": it was filed by run-operator; "The harness records the cited run as failed, with its end before the note"; and
    the cited run "is the latest earlier run of that arm, not stale, that holds the episode in its command". It names the arm and exactly
    the run's episodes, and "One note serves one run", the first later one. "RETRY 10.4 adds `decision=D-<number>` if the failure that it
    cites is an episode's second"; "The question that `answer` names has Hari's answer before the note is filed, the decision that
    `decision` names … is in the ledger before the note, and the episode that `broke` names is one at which the cited run failed".
    REPLAY 9.4 is for a run that failed "in another of its episodes": what broke by a programming error is not played again (10.4)."""
    lab.earlier(1, "11111")
    before(lab)
    run = lab.run(3, "3" * T)
    assert refused(run, rid(2 if lab.folder(2).exists() else 1)), run.said


def in_another_campaign(lab):
    lab.earlier(1, "11111", campaign="pilot-v1")
    return {}


def by_another_version(lab):
    lab.earlier(1, "11111", freezes={}, config_sha="0" * 64)
    return {"freezes": {}}


def before_a_run_that_ended_ok(lab):
    lab.earlier(1, "11111")
    lab.note(1)
    lab.earlier(2, "1" * T, finished=(0,), code=0)
    lab.note(2)
    return {}


@pytest.mark.parametrize("broken", [in_another_campaign, by_another_version, before_a_run_that_ended_ok], ids=lambda x: x.__name__)
def test_a_run_that_takes_up_no_broken_episode_needs_no_note(lab, broken):
    """7.1, off the test and shift worlds: "each of its campaigns holds one completed episode for each arm, version (by its hash) and pair".
    So an episode that broke off in another campaign, or was played by another version of the arm, is another episode (D-0460). Nor is a
    run refused after one that ended ok: whether its episode may be played again is asked by 7.1's stop 1 (D-0459), and a note counts
    only if "The harness records the cited run as failed". Each plays from day 0, and nothing of an earlier run comes from file."""
    run = lab.run(3, "3" * T, **broken(lab))
    assert run.exit == 0, run.said
    assert (lab.orders(3), run.result["note_seq"], run.result["from_file"]) == ("3" * T, None, [])


def test_on_test_worlds_the_runs_of_every_campaign_are_earlier_attempts(lab):
    """7.1: "For each key the analysis reads every official run in the ledger, ended or not, in any campaign." Both runs declare test worlds
    here, but the world is the constructed one of family dev. If the runner did not refuse the second run, the seal would when the
    episode starts (env_spec 14.7), with no word of the first one."""
    lab.earlier(1, "11111", worlds="test", campaign="shift-v1")
    run = lab.run(2, "2" * T, worlds="test", env={"HARNESS_WORLDS": "test"})
    assert refused(run, rid(1)), run.said


def test_a_line_of_the_ledger_that_cannot_be_read_stops_the_run(lab):
    """The lead's condition (event 4248): the runner "reads the ledger once, in its own process, and stops if a line of it cannot be read".
    The line here is the start of the run that broke off. A runner that passed it over would take the episode for a new one and draw days
    anew that somebody may have seen."""
    lab.earlier(1, "11111")
    file = lab.harness.LEDGER
    text = file.read_text().splitlines(keepends=True)
    [n] = [i for i, line in enumerate(text) if '"run_start"' in line]
    text[n] = text[n][:-20] + "\n"
    file.write_text("".join(text))
    run = lab.run(2, "2" * T)
    assert refused(run, f"line {n + 1}"), run.said


# 7.1: "The uniqueness key … For each (arm, world, eval seed, training seed, …) there is exactly one completed official episode." So days that
# another arm, or ppo with another training seed, played on the same world and evaluation seed are days of another episode.
@pytest.fixture
def ppo(lab):
    """The lab with ppo's checkpoints of two training seeds; ppo(104) is what its runs of that seed are started with."""
    lab.trains("ppo", "ppo", seeds=(104, 105))
    lab.freeze("arm:ppo", "experiments/arms/ppo.py", "checkpoints/ppo")
    return lambda seed: {"arm": "ppo", "extra": ("--train-seed", str(seed))}


def test_a_note_serves_the_training_seed_that_it_names_and_no_other(lab, ppo):
    """7.1: a note serves the first later run that "holds exactly those episodes", and an episode is written "<world ID>/<evaluation
    seed>/<training seed, or ->". Here a run of 105 comes between the run of 104 that broke off and its retry. It plays nothing from
    file, and the note then still serves the retry."""
    lab.earlier(1, "11111", **ppo(104))
    note = lab.note(1, arm="ppo")
    other, retry = lab.run(2, "2" * T, **ppo(105)), lab.run(3, "3" * T, **ppo(104))
    assert (other.exit, retry.exit) == (0, 0), other.said + retry.said
    assert (lab.orders(2), lab.orders(3)) == ("2" * T, "11111" + "3" * 7)
    assert (other.result["note_seq"], other.result["from_file"], retry.result["note_seq"]) == (None, [], note)


def test_a_run_that_was_refused_does_not_use_up_the_note(lab):
    """7.1: "A run that ended without an `episodes.jsonl` played nothing and is no attempt", and a note "serves the first later run of that arm
    that is an attempt". If the refused run counted, the next one would play from day 0 what somebody may have seen."""
    lab.earlier(1, "11111")
    note = lab.note(1)
    lab.starts(2, "planned", lab.argv("planned", (0,)))
    lab.ends(2, 2)
    run = lab.run(3, "3" * T)
    assert run.exit == 0, run.said
    assert lab.orders(3) == "11111" + "3" * 7
    assert (run.result["note_seq"], of_seed(run)) == (note, (rid(1), 5))


def test_only_an_official_run_of_the_same_episode_takes_the_place_of_one_without_a_file(lab, ppo):
    """10.4: "the latest run before it, not stale, that has one takes its place", which means a file for the episode. The later files here are of
    another training seed and of another arm. 7.1 "reads every official run", so the dev run after the note neither uses it up nor
    counts as the latest. Nor does the official training run after it, though it played the same pair with a checkpoint: a run's episodes
    "are read from its recorded command", which here has none, and "All that a run plays, its dev checkpoints included, belongs to it"."""
    lab.earlier(1, "11111", **ppo(104))
    lab.note(1, arm="ppo")
    lab.earlier(2, "222222", **ppo(105))
    lab.earlier(3, "333333", arm="naive")
    lab.earlier(4, **ppo(104))
    lab.second_note(4, arm="ppo")
    lab.earlier(5, finished=(0,), code=0, kind="dev", **ppo(104))
    lab.earlier(6, finished=(0,), code=0, left={"blobs/01__dev-on-file__seed0.jsonl": day_lines("666666")}, seed=104,
                cmd=["uv", "run", "--locked", "--no-editable", "python", "-m", "experiments.ppo.run"], **ppo(104))
    run = lab.run(7, "7" * T, **ppo(104))
    assert run.exit == 0, run.said
    assert lab.orders(7) == "11111" + "7" * 7
    assert of_seed(run) == (rid(1), 5)


def test_a_note_filed_after_the_run_began_does_not_count(lab):
    """9.4: "a RETRY 10.4 note (7.1), filed before the run began"; 7.1: "Before means a lower sequence number in the ledger than the new
    run's start." So the run has no note and is refused (D-0459)."""
    lab.earlier(1, "11111")
    run = lab.run(2, "2" * T, after_start=lambda: lab.note(1))
    assert refused(run, rid(1)), run.said


def test_with_the_argument_of_10_8_nothing_comes_from_file(lab):
    """10.8: "A rerun plays every day anew, from day 0, and nothing from file (10.4), also where the run that it repeats was a retry or a
    replay." The clone's ledger has the note, and here even one that would serve the rerun."""
    lab.earlier(1, "11111")
    lab.note(1)
    run = lab.run(2, "2" * T, extra=("--anew",))
    assert run.exit == 0, run.said
    assert (lab.orders(2), run.result["note_seq"], run.result["from_file"]) == ("2" * T, None, [])


# ------------------------------------------------------------------ a run that is set aside
@pytest.fixture(scope="module")
def ended_ok(tmp_path_factory):
    """A run of two episodes that ended ok, which the tests below copy."""
    lab = Lab(tmp_path_factory.mktemp("ended-ok"), WORLD)
    run = lab.run(1, "1" * T, "1" * T, seeds=(0, 7))
    assert run.exit == 0, run.said
    return run


def set_aside(lab, ended_ok, gone=None):
    """The run in this lab, with this file of it gone, or else with one answer of seed 7's changed, and the decision that sets it aside; its
    ID. Its files of the days played are written here, so that these tests are about the replay and not about who wrote the files."""
    files = {f.relative_to(ended_ok.folder): f.read_bytes() for f in ended_ok.folder.rglob("*") if f.is_file()}
    files |= {lab.days_file(1, seed).relative_to(lab.folder(1)): day_lines("1" * T).encode() for seed in (0, 7)}
    lab.starts(1, "planned", lab.argv("planned", (0, 7)))
    for name, data in files.items():
        (lab.folder(1) / name).parent.mkdir(exist_ok=True)
        (lab.folder(1) / name).write_bytes(data)
    lab.ends(1, 0)
    if gone:
        (lab.folder(1) / gone).unlink()
    else:
        changed(lab, 7)
    return lab.sets_aside(1)


@pytest.mark.parametrize("gone, orders", [("trajectories/dev-on-file__seed0.npz", "11"), ("blobs/dev-on-file__seed7.jsonl", "12"), (None, "12"),
                                          ("episodes.jsonl", "22")], ids=["a trajectory", "one episode's answers", "one answer changed", "the records"])
def test_the_episodes_of_a_run_that_is_set_aside_are_played_from_file_to_their_last_day(lab, ended_ok, gone, orders):
    """10.4: "An episode whose record and answers lie in files that still have their hash is played from file, as in a retry but to its last
    day … Any other episode is played anew if the arm's answers repeat." So a file that somebody changed, which stops a retry, stops nothing
    here. The new record of one from file agrees with the old one in every field but `run_id`."""
    decision = set_aside(lab, ended_ok, gone)
    run = lab.run(2, "2" * T, "2" * T, seeds=(0, 7), decision=decision)
    assert run.exit == 0, run.said
    assert [lab.orders(2, seed) for seed in (0, 7)] == [x * T for x in orders]
    assert [of_seed(run, seed) for seed in (0, 7)] == [(rid(1), T) if x == "1" else None for x in orders]
    for old, new, x in zip(ended_ok.episodes, run.episodes, orders, strict=True):
        assert x == "2" or old | {"run_id": rid(2)} == new


def test_a_further_run_of_an_episode_that_is_set_aside_does_the_same(lab, ended_ok):
    """10.4: "A further run of such an episode does the same, however the one before it ended." The first replay ended before it had a file,
    so the note of the second finds the days in the run that is set aside."""
    lab.earlier(2, seeds=(0, 7), decision=set_aside(lab, ended_ok, "trajectories/dev-on-file__seed0.npz"))
    lab.note(2)
    run = lab.run(3, "3" * T, "3" * T, seeds=(0, 7))
    assert run.exit == 0, run.said
    assert [lab.orders(3, seed) for seed in (0, 7)] == ["1" * T] * 2 and [of_seed(run, seed) for seed in (0, 7)] == [(rid(1), T)] * 2


# ------------------------------------------------------------------ dev and smoke runs
BEFORE = "9520776fd4bc596f62ebaf8fa2405971e8f80424"  # a commit whose runner keeps no days
REPOSITORY = os.environ.get("LAB_REPOSITORY", ROOT)  # breaks_t35b.py runs this test in a copy without git


def left_by(run, tree):
    """Every file and folder of a run, by its name, without what no two runs share: clock times, and the paths of the tree and of the
    arm's folder."""
    out = {}
    for f in run.rglob("*"):
        out[str(f.relative_to(run))] = "a folder"
        if f.is_file():
            text = f.read_text().replace(str(tree), "TREE")
            if f.name == "llm_calls.jsonl":
                text = [{k: v for k, v in json.loads(x).items() if k not in ("ts", "latency_s")} for x in text.splitlines()]
            elif f.name == "arm_process.jsonl":
                [folder] = {json.loads(x)["environment"]["TMPDIR"] for x in text.splitlines()}
                text = text.replace(folder, "ITS FOLDER")
            out[str(f.relative_to(run))] = text
    return out


@pytest.mark.parametrize("arm, kind", [("naive", "dev"), ("llm-A", "smoke")])
def test_a_dev_run_and_a_smoke_run_leave_what_they_left_before(tmp_path, arm, kind):
    """T3.5b (6): "In dev and smoke runs nothing changes". The runner of the commit before plays the same episode from its own files. This test
    is green from the start; breaks_t35b.py has what turns it red. A later task that changes a dev or a smoke run on purpose moves
    BEFORE to its own last commit and says so here."""
    left = []
    for when in ("before", "now"):
        (tmp_path / when).mkdir()
        tree = plant(tmp_path / when)
        if when == "before":
            shutil.rmtree(tree / "experiments")
            files = subprocess.run(["git", "archive", BEFORE, "experiments", "src", "tools", "configs", "prompts", "h"], cwd=REPOSITORY, capture_output=True, check=True)
            subprocess.run(["tar", "-x", "-C", str(tree)], input=files.stdout, check=True)
        out, _, rd, *_ = model_run(tree, MONTH, plan="EVERY_EVENT", kind=kind) if arm == "llm-A" else plain_run(tree, arm, MONTH, kind=kind)
        assert out.returncode == 0, out.stderr
        left.append(left_by(rd, tree))
    assert left[0].keys() == left[1].keys() and left[0]["episodes.jsonl"].count("\n") == 1
    assert [name for name in left[0] if left[0][name] != left[1][name]] == []
