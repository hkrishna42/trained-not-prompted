"""No second draw of a day that was played (T3.5b, round 2; D-0539, protocol 10.4 and 7.1). The kit and the form of the runs are those of
test_days_on_file.py, for the arm that calls no model, and of test_calls_on_file.py, for llm-A with the scripted double. Written before
the code: docs/review_responses/T3.5b-tests.md, "Round 2", says which case was red on main and why. What these tests add to the interface
(points 5, 6 and 8 in test_days_on_file.py) stands there."""
import json

import pytest
from labkit import Lab, day_lines, rid, zeros
from test_calls_on_file import LOG, Calls, again, run_of
from test_calls_on_file import T as CALL_DAYS
from test_days_on_file import WORLD, T, refused

ARMS = ["planned", "llm-A"]


@pytest.fixture(scope="module")
def seven(tmp_path_factory):
    """The log of a run of llm-A with seven replies, days 0 to 6, each with the order 1, which was then ended by a signal."""
    log = run_of(tmp_path_factory, "o" * 7 + "k")[0][:7]
    assert [json.loads(x)["context"]["day"] for x in log] == list(range(7))
    return log


def copied(log, run_id=None):
    """These lines of a log as a further run has them: with a charge of 0, or as calls that run run_id made itself."""
    more = {"run_id": run_id} if run_id else {"charged_usd": 0.0, "cost_usd": 0.0, "run_charged_usd": 0.0}
    return [json.dumps(json.loads(x) | more) + "\n" for x in log]


def unrecorded(lab, n, code, *, arm, log=(), orders="", finished=(), **other):
    """Run n made by hand, whose episodes.jsonl is gone before the harness records its end with this exit code."""
    if arm == "llm-A":
        lab.broke(n, "".join(log), {"api_calls": len(log)}, code=None, **other) if log else lab.earlier(n, arm=arm, extra=("--cap-usd", "1000"), code=None, **lab.sha)
    else:
        lab.earlier(n, {0: orders} if orders else None, finished=finished, code=None, **other)
    (lab.folder(n) / "episodes.jsonl").unlink()
    lab.ends(n, code)


def lab_of(tmp_path, arm):
    return Calls(tmp_path) if arm == "llm-A" else Lab(tmp_path, WORLD)


def play(lab, n, arm, **other):
    return lab.plays(n, **other) if arm == "llm-A" else lab.run(n, "2" * T, **other)


# ------------------------------------------------------------------ 1: days on record without a record of the episode
@pytest.mark.parametrize("code", [1, None], ids=["exit 1", "no exit"])
@pytest.mark.parametrize("arm", ARMS)
def test_an_ended_run_with_days_on_record_and_no_record_of_episodes_needs_a_note(tmp_path, seven, arm, code):
    """10.4: "The days that were played stand". The call log, or the file of the days, is on record, so the run is an attempt (D-0539, 1)."""
    lab = lab_of(tmp_path, arm)
    unrecorded(lab, 1, code, arm=arm, log=seven, orders="11111")
    run = play(lab, 2, arm)
    assert refused(run, rid(1)), run.said


@pytest.mark.parametrize("code", [1, None], ids=["exit 1", "no exit"])
@pytest.mark.parametrize("arm", ARMS)
def test_with_a_note_the_days_of_such_a_run_come_from_file(tmp_path, seven, arm, code):
    lab = lab_of(tmp_path, arm)
    unrecorded(lab, 1, code, arm=arm, log=seven, orders="11111")
    note = lab.note(1, arm=arm)
    run = play(lab, 2, arm)
    assert run.exit == 0, run.said
    days, last, t = (7, "2", CALL_DAYS) if arm == "llm-A" else (5, "2", T)
    assert lab.orders(2) == "1" * days + last * (t - days)
    assert run.result["note_seq"] == note
    assert [(x["first_attempt"], x["days"]) for x in run.result["from_file"]] == [(rid(1), days)]
    if arm == "llm-A":
        assert len(run.asked) == t - days


@pytest.mark.parametrize("noted", [False, True], ids=["no note", "a note"])
@pytest.mark.parametrize("arm", ARMS)
def test_a_run_that_ended_ok_and_lacks_its_record_is_not_followed_by_another(tmp_path, seven, arm, noted):
    """D-0539, 1: "Ended ok and without its record: refused." No note serves a run after one that ended ok (7.1)."""
    lab = lab_of(tmp_path, arm)
    unrecorded(lab, 1, 0, arm=arm, log=seven, orders="11111")
    if noted:
        lab.note(1, arm=arm)
    run = play(lab, 2, arm)
    assert refused(run, rid(1)), run.said


def test_a_model_is_not_asked_anew_in_place_of_a_run_without_its_record_that_is_set_aside(tmp_path, seven):
    """10.4, on a run that is set aside: an episode whose record does not lie in a file with its hash is played anew only "if the arm's
    answers repeat. Otherwise it is missing"."""
    lab = Calls(tmp_path)
    unrecorded(lab, 1, 0, arm="llm-A", log=seven)
    run = lab.plays(2, decision=lab.sets_aside(1))
    assert refused(run, rid(1)) and run.asked == [], run.said


def test_an_arm_whose_answers_repeat_is_played_anew_in_place_of_such_a_run(tmp_path):
    """[holds today] 10.4: "Any other episode is played anew if the arm's answers repeat." The refusals above must not close this."""
    lab = Lab(tmp_path, WORLD)
    unrecorded(lab, 1, 0, arm="planned", orders="11111")
    run = lab.run(2, "2" * T, decision=lab.sets_aside(1))
    assert run.exit == 0, run.said
    assert lab.orders(2) == "2" * T


@pytest.mark.parametrize("code", [0, 1, None], ids=["ok", "exit 1", "no exit"])
@pytest.mark.parametrize("arm", ARMS)
def test_an_ended_run_with_no_file_of_days_and_no_record_is_no_attempt(tmp_path, arm, code):
    """[holds today] 7.1: "A run that ended without an episodes.jsonl played nothing". It did, if no day of it is on record either."""
    lab = lab_of(tmp_path, arm)
    unrecorded(lab, 1, code, arm=arm)
    run = play(lab, 2, arm)
    assert run.exit == 0, run.said
    assert (run.result["note_seq"], run.result["from_file"]) == (None, [])


@pytest.mark.parametrize("noted", [False, True], ids=["no note", "a note"])
@pytest.mark.parametrize("arm", ARMS)
def test_an_ended_run_whose_own_files_show_a_played_day_is_an_attempt(tmp_path, arm, noted):
    """By llm-engineer, before the line that it holds (D-0544). The call log or the file of the days, and episodes.jsonl, were gone before the end
    was recorded, so none is on record. But result.json has six calls, or the episode has its trajectory. A note that says files=lost opens it."""
    lab = lab_of(tmp_path, arm)
    left = {"result.json": json.dumps({"api_calls": 6})} if arm == "llm-A" else {f"trajectories/{lab.days_file(1).stem}.npz": "a day was played"}
    lab.earlier(1, arm=arm, extra=("--cap-usd", "1000") if arm == "llm-A" else (), left=left, code=None, **getattr(lab, "sha", {}))
    (lab.folder(1) / "episodes.jsonl").unlink()
    lab.ends(1, 1)
    note = lab.note(1, arm=arm, files="lost") if noted else None
    run = play(lab, 2, arm)
    if not noted:
        assert refused(run, rid(1)), run.said
        return
    assert run.exit == 0, run.said
    assert lab.orders(2) == "2" * (CALL_DAYS if arm == "llm-A" else T)
    assert (run.result["note_seq"], run.result["from_file"]) == (note, [])


def test_an_ended_run_whose_result_shows_no_call_is_no_attempt(tmp_path):
    """[holds today] D-0544's other side, by test-engineer: the sign is api_calls above 0, not a result.json. A run that died before its first
    call, and left no file of days and no record, asks for no note."""
    lab = Calls(tmp_path)
    lab.earlier(1, arm="llm-A", extra=("--cap-usd", "1000"), left={"result.json": json.dumps({"api_calls": 0})}, code=None, **lab.sha)
    (lab.folder(1) / "episodes.jsonl").unlink()
    lab.ends(1, 1)
    run = lab.plays(2)
    assert run.exit == 0, run.said
    assert (run.result["note_seq"], len(run.asked)) == (None, CALL_DAYS)


# ------------------------------------------------------------------ 2: a file lost from a day on, and an earlier one that has those days
def two_runs(lab, arm, first, copy, lost):
    """Run 1 left `first`, the lines of its file. Run 2, a retry of it, left `copy` and no end, and a second note calls it lost from day
    `lost` on."""
    name = LOG if arm == "llm-A" else f"blobs/{lab.days_file(2).name}"
    if arm == "llm-A":
        lab.broke(1, "".join(first), {"api_calls": len(first)})
    else:
        lab.earlier(1, left={name: "".join(first)})
    lab.note(1, arm=arm)
    if arm == "llm-A":
        lab.broke(2, "".join(copy), {"api_calls": len(copy)}, code=None)
    else:
        lab.earlier(2, left={name: "".join(copy)}, code=None)
    files = lab.hashes(2, *[name, "episodes.jsonl"])
    return lab.second_note(2, arm=arm, files=f"lost:{lost},{files}")


def planned_lines(orders):
    return day_lines(orders).splitlines(keepends=True)


@pytest.mark.parametrize("arm", ARMS)
def test_the_days_that_a_lost_file_lacks_come_from_the_earlier_file_that_has_them(tmp_path, seven, arm):
    """10.4: "If the file is lost, the latest run before it, not stale, that still has one takes its place", and "no day with a reply is
    asked again". prof-rl's case: the copy is zeros from line 4 on, so days 0 to 2 stand in it, and run 1 has days 0 to 6."""
    lab = lab_of(tmp_path, arm)
    first = seven if arm == "llm-A" else planned_lines("1" * 7)
    copy = copied(seven) if arm == "llm-A" else first
    note = two_runs(lab, arm, first, [zeros(copy, 3, 6)], 3)
    run = play(lab, 3, arm)
    assert run.exit == 0, run.said
    t = CALL_DAYS if arm == "llm-A" else T
    assert lab.orders(3) == "1" * 7 + ("3" if arm == "llm-A" else "2") * (t - 7)
    [entry] = run.result["from_file"]
    assert (run.result["note_seq"], entry["days"], entry["not_played"]) == (note, 7, 0)
    if arm == "llm-A":
        assert len(run.asked) == t - 7 and run.asked[0] == 7, "the model is asked from day 7 on, after it has read all seven replies"
        assert [c["run_id"] for c in run.calls] == [rid(1)] * 7 + [rid(3)] * (t - 7)
        [e] = run.episodes
        assert (run.result["calls_from_file"], run.result["api_calls"], e["api_calls"]) == (7, t, t)
        assert e["cost_usd"] == run.result["cost_usd"] == 0.125 * (t - 7)


@pytest.mark.parametrize("arm", ARMS)
def test_two_files_that_differ_on_a_day_that_both_have_are_refused(tmp_path, seven, arm):
    """D-0539, 2. The answer of day 2, the last before the lost day, is not the same in the two files."""
    lab = lab_of(tmp_path, arm)
    if arm == "llm-A":
        first, one = seven, '\\"order\\": 1'
        assert one in first[2]
        copy = copied([*first[:2], first[2].replace(one, '\\"order\\": 9', 1), *first[3:]])
    else:
        first, copy = planned_lines("1111111"), planned_lines("1191111")
    two_runs(lab, arm, first, copy, 3)
    run = play(lab, 3, arm)
    name = LOG if arm == "llm-A" else lab.days_file(1).name
    assert refused(run, name), run.said


def test_an_earlier_log_that_is_shorter_leaves_the_later_days_to_the_later_log(tmp_path, seven):
    """[holds today] Run 1 had two replies. Run 2 copied them, made three calls of its own and lost what stood from day 3 on."""
    lab = Calls(tmp_path)
    two_runs(lab, "llm-A", seven[:2], [*copied(seven[:2]), *copied(seven[2:5], rid(2))], 3)
    run = lab.plays(3)
    assert run.exit == 0, run.said
    assert (lab.orders(3), len(run.asked), run.result["calls_from_file"]) == ("111" + "3" * (CALL_DAYS - 3), CALL_DAYS - 3, 3)
    assert [c["run_id"] for c in run.calls[:4]] == [rid(1), rid(1), rid(2), rid(3)]


def test_a_day_that_was_asked_again_after_a_transport_fallback_is_no_difference(tmp_path, tmp_path_factory, seven):
    """[holds today] 10.4 has the last transport fallbacks asked anew. Run 1 ended with two, on days 5 and 6, and run 2 got a reply for
    each, so the two logs differ on these days as the protocol has it. A refusal here could be opened by no note."""
    ended = run_of(tmp_path_factory, "o" * 5 + "ffk")[0]
    first = [x for x in ended if json.loads(x)["counted_as"]]
    assert [json.loads(x)["counted_as"] == "transport" for x in first] == [False] * 5 + [True] * 2
    lab = Calls(tmp_path)
    two_runs(lab, "llm-A", ended[:9], [*copied(ended[:5]), *copied(seven[5:7], rid(2))], 7)
    run = lab.plays(3)
    assert run.exit == 0, run.said
    assert (lab.orders(3), len(run.asked)) == ("1" * 7 + "3" * (CALL_DAYS - 7), CALL_DAYS - 7)


@pytest.mark.parametrize("arm", ARMS)
def test_a_note_on_the_earlier_run_opens_the_refusal_over_its_file_that_is_gone(tmp_path, seven, arm):
    """By llm-engineer, after the code that it holds (D-0542 c, D-0544). Run 2's file is lost from day 3 on, and run 1's, which had the later days,
    is gone. The note on run 1 serves no run and says only that its file is lost. The refused run 3 played nothing and is no attempt."""
    lab = lab_of(tmp_path, arm)
    first = seven if arm == "llm-A" else planned_lines("1" * 7)
    two_runs(lab, arm, first, [zeros(copied(seven) if arm == "llm-A" else first, 3, 6)], 3)
    name = LOG if arm == "llm-A" else f"blobs/{lab.days_file(1).name}"
    (lab.folder(1) / name).unlink()
    run = play(lab, 3, arm)
    assert refused(run, f"{name} of {rid(1)} is gone"), run.said
    lab.note(1, arm=arm, files="lost")
    run = play(lab, 4, arm)
    assert run.exit == 0, run.said
    assert lab.orders(4) == "111" + ("4" * (CALL_DAYS - 3) if arm == "llm-A" else "2" * (T - 3))
    assert [(x["first_attempt"], x["days"], x["not_played"]) for x in run.result["from_file"]] == [(rid(2), 3, 0)]


# ------------------------------------------------------------------ 3: --anew
@pytest.mark.parametrize("noted", [False, True], ids=["no note", "a note"])
def test_anew_is_refused_for_an_arm_that_calls_a_model(tmp_path, seven, noted):
    """D-0539, 3. 10.8 reruns only arms whose answers repeat, so for a model the argument only draws again."""
    lab = Calls(tmp_path)
    if noted:
        lab.broke(1, "".join(seven), {"api_calls": 7})
        lab.note(1, arm="llm-A")
    run = lab.plays(2, extra=("--anew",))
    assert refused(run, "--anew") and run.asked == [], run.said


def test_the_result_says_that_anew_was_used(tmp_path):
    """D-0539, 3: an arm that calls no model may take it (10.8), "and result.json says when it was used"."""
    lab = Lab(tmp_path, WORLD)
    lab.earlier(1, "11111")
    run = lab.run(2, "2" * T, extra=("--anew",))
    assert run.exit == 0, run.said
    assert lab.orders(2) == "2" * T and run.result.get("anew") is True


# ------------------------------------------------------------------ 4: a model's finished episode
@pytest.fixture(scope="module")
def finished_run(tmp_path_factory):
    _, _, run = run_of(tmp_path_factory, "")
    assert run.exit == 0, run.said
    return run


def test_a_models_episode_that_ended_ok_is_not_played_again(tmp_path, finished_run):
    """D-0539, 4. 7.1: "For each key ... there is exactly one completed official episode"."""
    lab = Calls(tmp_path)
    again(lab, finished_run)
    run = lab.plays(2)
    assert refused(run, rid(1)) and run.asked == [], run.said


def test_a_models_episode_of_a_stale_run_that_ended_ok_is_played(tmp_path, finished_run):
    """[holds today] D-0539, 4: the refusal is of an attempt that "is neither stale nor set aside"."""
    lab = Calls(tmp_path)
    again(lab, finished_run, freezes=dict.fromkeys(("sim", "test-worlds", "arm:llm-A"), "another"))
    run = lab.plays(2)
    assert run.exit == 0, run.said
    assert len(run.asked) == CALL_DAYS


def test_a_models_finished_episode_stays_finished_after_a_run_without_an_end(tmp_path, finished_run):
    """By llm-engineer, with the code. Run 2 was started and has no end on record, so it is an attempt (7.1), and a note can serve a run after
    it. Run 1 is no longer the latest attempt, but its episode is as complete as before."""
    lab = Calls(tmp_path)
    again(lab, finished_run)
    lab.earlier(2, arm="llm-A", extra=("--cap-usd", "1000"), code=None, **lab.sha)
    lab.note(2, arm="llm-A", files=lab.hashes(2, "episodes.jsonl"))
    run = lab.plays(3)
    assert refused(run, rid(1)) and run.asked == [], run.said


# ------------------------------------------------------------------ 5: a file of the days that the note does not mention
@pytest.mark.parametrize("arm, sign", [("llm-A", "api_calls"), ("planned", "a trajectory"), ("planned", "the note's hash")])
def test_a_file_of_days_that_is_gone_without_a_word_is_refused(tmp_path, arm, sign):
    """10.4: without a recorded end the note gives the sha256 of the call log and of the file of the days "or says that they are lost".
    The cited run's own files show that a day was played, and the note does neither (D-0539, 5)."""
    lab = lab_of(tmp_path, arm)
    if arm == "llm-A":
        lab.broke(1, "", {"api_calls": 6}, code=None)
        file, name, names = lab.folder(1) / LOG, LOG, ["episodes.jsonl", "result.json"]
    else:
        lab.earlier(1, "11111" if sign == "the note's hash" else None, code=None)
        file, name = lab.days_file(1), lab.days_file(1).name
        names = ["episodes.jsonl", *([f"blobs/{name}"] if sign == "the note's hash" else [])]
        if sign == "a trajectory":                               # written before the record's line, which a loss of power can take
            (lab.folder(1) / "trajectories").mkdir()
            (lab.folder(1) / "trajectories" / name.replace(".jsonl", ".npz")).write_bytes(b"a day was played")
    files = lab.hashes(1, *names)
    file.unlink(missing_ok=True)
    lab.note(1, arm=arm, files=files)
    run = play(lab, 2, arm)
    assert refused(run, name), run.said


@pytest.mark.parametrize("arm, result", [("llm-A", {"api_calls": 0}), ("llm-A", None), ("planned", None)],
                         ids=["a model, api_calls 0", "a model, no result.json", "no model"])
def test_without_a_sign_of_a_played_day_a_missing_file_stops_nothing(tmp_path, arm, result):
    """[holds today] The run ended before its first day, so there is nothing to call lost."""
    lab = lab_of(tmp_path, arm)
    left = {"result.json": json.dumps(result)} if result else {}
    lab.earlier(1, arm=arm, extra=("--cap-usd", "1000") if arm == "llm-A" else (), left=left, code=None, **getattr(lab, "sha", {}))
    lab.note(1, arm=arm, files=lab.hashes(1, "episodes.jsonl", *left))
    run = play(lab, 2, arm)
    assert run.exit == 0, run.said


# ------------------------------------------------------------------ 6: the days on file that were not played from it
def not_played(run):
    return [(x["days"], x["not_played"]) for x in run.result["from_file"]]


@pytest.mark.parametrize("files, expected", [("ledger", (5, 0)), ("lost", (0, 5)), ("lost:3", (3, 2))], ids=["plain", "lost", "lost from day 3"])
def test_from_file_says_how_many_days_on_file_were_not_played(tmp_path, files, expected):
    """D-0539: "from_file says how many days with an answer on file were not played from it". The file is there and is the ledger's, whatever
    the note calls it. With files=lost nothing comes from it, and there is an entry all the same."""
    lab = Lab(tmp_path, WORLD)
    lab.earlier(1, "11111")
    lab.note(1, files=f"{files},{lab.hashes(1)}" if ":" in files else files)
    run = lab.run(2, "2" * T)
    assert run.exit == 0, run.said
    assert not_played(run) == [expected]


@pytest.mark.parametrize("files, expected", [("ledger", (7, 0)), ("lost", (0, 7))], ids=["plain", "lost"])
def test_from_file_says_how_many_replies_on_file_were_not_played(tmp_path, seven, files, expected):
    lab = Calls(tmp_path)
    lab.broke(1, "".join(seven), {"api_calls": 7})
    lab.note(1, arm="llm-A", files=files)
    run = lab.plays(2)
    assert run.exit == 0, run.said
    assert not_played(run) == [expected]
