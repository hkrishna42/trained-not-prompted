"""Which runs are attempts, which notes count and which failures: the counting code reads a run's folder as the runner does (7.1, 10.4; D-0539, D-0542,
D-0544 to D-0546). The answers are in section 10 of docs/review_responses/T3.7f-expected.md, written before this file. Every campaign is constructed."""
import json

import constructed as C
import pytest

from analysis import records as R

W1, W2 = C.WORLDS
LLM, KEY, NAME = ("llm-A", W1, 0), ("llm-A", W1, 0, None), f"llm-A/{W1}/0/-"
LOG, ZERO = "llm_calls.jsonl", "0" * 64


def check(lab):
    config = lab.save()
    return R.check(R.load(lab.ledger, lab.runs, config, constructed=True), (1, 3))


def stops(c, episode=NAME):
    return {s["stop"] for s in c.open if episode in s["episodes"]}


def llm(lab, **kw):
    return lab.run("llm-A", W1, (0,), campaign="llm-v1", **kw)


def leaves(name):
    def put(folder):
        (folder / name).parent.mkdir(exist_ok=True)
        (folder / name).write_text(json.dumps({"constructed": True}) + "\n")
    return put


def result(calls):
    return lambda answer: answer.update(api_calls=calls)


# ------------------------------------------------------------------------------------------------- the signs of a played day
CALL_LOG, RECORDS = {"leaves": leaves(LOG), "gone": (LOG,)}, {"written": True, "gone": ("episodes.jsonl",)}


@pytest.mark.parametrize("left, attempt", [
    (CALL_LOG, True), ({"says": result(3)}, True), ({"leaves": leaves(f"trajectories/{W1}__seed0.npz")}, True), (RECORDS, True),
    ({"says": result(0)}, False), ({}, False)], ids=["call log", "api_calls", "trajectory", "episodes.jsonl gone", "no call", "nothing"])
def test_an_ended_run_that_shows_a_played_day_is_an_attempt(tmp_path, left, attempt):
    def play(lab):
        llm(lab, fails_in=0, **{"written": False, **left})
        llm(lab)
    c = check(C.base(tmp_path, swap={LLM: play}))
    assert len(c.attempts[KEY]) == 1 + attempt
    assert (1 in stops(c)) == (KEY not in c.records) == attempt


def test_with_its_note_the_retry_counts(tmp_path):
    def play(lab):
        lab.retry(llm(lab, fails_in=0, written=False, leaves=leaves(LOG)))
        llm(lab)
    c = check(C.base(tmp_path, swap={LLM: play}))
    assert stops(c) == set() and len(c.attempts[KEY]) == 2 and KEY in c.records


def test_a_file_of_the_days_makes_a_run_an_attempt_at_all_its_episodes(tmp_path):
    def play(lab):
        lab.run("heuristic", fails_in=0, written=False, leaves=leaves(f"blobs/{W1}__seed2.jsonl"))
        lab.run("heuristic")
    c = check(C.base(tmp_path, swap={("heuristic", W1): play}))
    assert [len(c.attempts["heuristic", W1, s, None]) for s in C.SEEDS] == [2] * 4
    assert all(1 in stops(c, f"heuristic/{W1}/{s}/-") for s in C.SEEDS)


# ------------------------------------------------------------------------------------------------- the notes
def test_a_note_that_says_from_which_day_a_file_is_lost_counts(tmp_path):
    def play(lab):
        run = llm(lab, fails_in=0, ended=False)
        lab.retry(run, files="lost:5," + ",".join(f"sha256:{f.name}:{C.sha(f.read_bytes())}" for f in sorted((lab.runs / run["run_id"]).glob("*.json*"))))
        llm(lab)
    c = check(C.base(tmp_path, swap={LLM: play}))
    assert stops(c) == set() and len(c.attempts[KEY]) == 2 and c.notes[0].files.keys() == {"episodes.jsonl", "result.json"}


def second_failure(decision, files="ledger", third=True):
    """Two failures of one episode, each with its note, and a run after them."""
    def play(lab):
        lab.retry(llm(lab, fails_in=0, how="outage"), cause="provider-outage", files=files)
        run = llm(lab, fails_in=0)
        lab.retry(run, files=files, **({"decision": lab.decision("Its cause: the machine was lost.") if decision == "there" else "D-0999"} if decision else {}))
        if third:
            llm(lab)
    return play


@pytest.mark.parametrize("decision, counts", [("there", True), ("not there", False), (None, False)])
def test_from_the_second_failure_on_the_note_names_a_decision(tmp_path, decision, counts):
    c = check(C.base(tmp_path, swap={LLM: second_failure(decision)}))
    assert (KEY in c.records) == counts and (1 in stops(c)) != counts


def test_of_two_notes_on_one_run_the_later_one_counts(tmp_path):
    def play(lab):
        run = lab.run("ppo", W1, tseed=103, fails_in=1)
        lab.retry(run, cause="disk")
        lab.retry(run, cause="machine-lost")
        lab.run("ppo", W1, tseed=103)
    c = check(C.base(tmp_path, swap={(103, W1): play}))
    assert c.open == [] and [(n.cause, bool(n.serves), n.why_not) for n in c.notes] == [
        ("disk", False, "a later note on the same run counts"), ("machine-lost", True, None)]


def hashes(lab, run):
    return ",".join(f"sha256:{f.name}:{C.sha(f.read_bytes())}" for f in sorted((lab.runs / run["run_id"]).glob("*.json*")))


def test_the_later_of_two_notes_says_which_episode_broke(tmp_path):
    def play(lab):
        run = lab.run("heuristic", fails_in=1, how="crash")
        lab.retry(run)
        lab.retry(run, "REPLAY 9.4", cause="programming-error", broke=f"{W1}/1/-")
        lab.run("heuristic")
    c = check(C.base(tmp_path, swap={("heuristic", W1): play}))
    assert [1 in stops(c, f"heuristic/{W1}/{s}/-") for s in C.SEEDS] == [False, True, False, False]


def test_the_later_of_two_notes_gives_the_hashes(tmp_path):
    def play(lab):
        run = llm(lab, fails_in=0, ended=False)
        right = hashes(lab, run)
        lab.retry(run, files=right.replace(right.split(",")[0].split(":")[-1], ZERO))
        lab.retry(run, files=right)
        llm(lab)
    assert stops(check(C.base(tmp_path, swap={LLM: play}))) == set()


@pytest.mark.parametrize("notes", [lambda lab, run: [{"files": f"lost:5,{hashes(lab, run)}"}],
                                   lambda lab, run: [{}, {"cause": "served-mismatch"}]], ids=["lost from day 5 on", "the later note says a mismatch"])
def test_two_failures_that_draw_days_anew_and_a_third_attempt(tmp_path, notes):
    def play(lab):
        for i in range(2):
            run = llm(lab, fails_in=0, ended=False)
            more = {"decision": lab.decision("The cause of this failure.")} if i else {}
            for note in notes(lab, run):
                lab.retry(run, **{"files": hashes(lab, run)} | note | more)
        llm(lab)
    assert stops(check(C.base(tmp_path, swap={LLM: play}))) == {3}


def test_an_answer_that_is_signed_counts_whoever_filed_it(tmp_path):
    def play(signed):
        def of(lab):
            run, q = llm(lab, fails_in=0, how="budget"), lab.ask(answered=False)
            lab.event("answer", "lead", {"id": q, "text": "yes", **({"signed": "constructed"} if signed else {})})
            lab.retry(run, "REPLAY 10.5", cause="budget-stop", answer=q)
            llm(lab)
        return of
    assert stops(check(C.base(tmp_path / "a", swap={LLM: play(True)}))) == set()
    assert 1 in stops(check(C.base(tmp_path / "b", swap={LLM: play(False)})))


def test_a_statement_that_files_are_lost_serves_no_retry_and_is_no_fault(tmp_path):
    """D-0542 (c), D-0544: a note on an earlier run opens a refusal and stands by itself."""
    def play(lab):
        first = llm(lab, fails_in=0, how="outage", ended=False, folder=False)
        lab.retry(first, cause="provider-outage", files="lost")
        second = llm(lab, fails_in=0)
        lab.retry(first, cause="provider-outage", files="lost")
        lab.retry(second, decision=lab.decision("Its cause: the machine was lost."))
        llm(lab)
    c = check(C.base(tmp_path, swap={LLM: play}))
    assert stops(c) == set() and [n.why_not for n in c.notes] == [None, "a statement that files of the run are lost, which serves no retry", None]


def test_an_arm_whose_answers_repeat_starts_from_day_0_where_no_file_is_left(tmp_path):
    def play(lab):
        lab.retry(lab.run("ppo", W1, tseed=103, fails_in=0, ended=False, written=False), files="lost")
        lab.run("ppo", W1, tseed=103)
    c = check(C.base(tmp_path, swap={(103, W1): play}))
    assert c.open == [] and [len(c.attempts["ppo", W1, s, 103]) for s in C.SEEDS] == [2] * 4 and ("ppo", W1, 0, 103) in c.records


# ------------------------------------------------------------------------------------------------- stops 3 and 4: which failures count
def failures(arm, notes, last=True, tseed=None):
    """The arm's run fails in its first episode once for each (cause, files) in notes, each with its note, which names a decision from the second on."""
    seeds = (0,) if arm == "llm-A" else C.SEEDS

    def play(lab):
        for i, (cause, files) in enumerate(notes):
            run = lab.run(arm, W1, seeds, campaign="llm-v1" if arm == "llm-A" else "tier1-v1", tseed=tseed, fails_in=0, ended=files != "lost",
                          folder=files != "lost")
            lab.retry(run, cause=cause, files=files, **({"decision": lab.decision("The cause of this failure.")} if i else {}))
        if last:
            lab.run(arm, W1, seeds, campaign="llm-v1" if arm == "llm-A" else "tier1-v1", tseed=tseed)
    return play


KEPT, LOST, MISMATCH = ("machine-lost", "ledger"), ("machine-lost", "lost"), ("served-mismatch", "ledger")


@pytest.mark.parametrize("arm, notes, expected", [
    ("llm-A", [KEPT] * 3, set()), ("llm-A", [LOST], set()), ("llm-A", [LOST] * 2, {3}), ("llm-A", [MISMATCH] * 2, {3}), ("llm-A", [LOST, KEPT], set()),
    ("llm-A", [LOST, KEPT, KEPT, LOST], {3}), ("heuristic", [KEPT] * 4, set()), ("heuristic", [LOST] * 4, set()), ("ppo", [LOST] * 3, set())])
def test_stop_3_counts_only_failures_that_draw_days_anew(tmp_path, arm, notes, expected):
    k = 103 if arm == "ppo" else None
    c = check(C.base(tmp_path, swap={LLM if arm == "llm-A" else (k or arm, W1): failures(arm, notes, tseed=k)}))
    assert {s["stop"] for s in c.open} == expected and ((arm, W1, 0, k) in c.records)


@pytest.mark.parametrize("notes, stop", [([MISMATCH] * 2, set()), ([LOST] * 2, set()), ([KEPT] * 2, {4}), ([MISMATCH, KEPT], {4}), ([MISMATCH], {4})])
def test_stop_4_is_covered_by_two_failures_that_count(tmp_path, notes, stop):
    lab = C.base(tmp_path, swap={LLM: failures("llm-A", notes, last=False)}, excused={3: f"{NAME}:{notes[-1][0]}"})
    assert stops(check(lab)) == stop


@pytest.mark.parametrize("named, stop", [(True, set()), (False, {4})])
def test_whether_the_last_failure_counts_is_read_from_the_closing_note(tmp_path, named, stop):
    def play(lab):
        lab.retry(llm(lab, fails_in=0, how="outage", ended=False, folder=False), cause="provider-outage", files="lost")
        llm(lab, fails_in=0)
    lab =C.base(tmp_path, swap={LLM: play}, close=(1,))
    d = lab.decision("The second failure: a served-model mismatch.")
    lab.close(3, f"{NAME}:served-mismatch{f'+{d}' if named else ''}")
    assert stops(check(lab)) == stop
