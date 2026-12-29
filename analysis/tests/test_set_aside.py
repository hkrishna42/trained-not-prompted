"""A run that 10.4 sets aside, and a run under a waiver of the harness. The answers are in section 11 of docs/review_responses/T3.7f-expected.md, written before
this file and before the code. Every campaign is constructed."""
import constructed as C
import pytest
from test_attempts import KEY, LLM, LOG, NAME, W1, check, leaves, llm, stops

from analysis import records as R

PPO = [("ppo", W1, s, 103) for s in C.SEEDS]


def set_aside(lab, run, decide=True):
    if decide:
        lab.config.setdefault("set_aside", {})[run["run_id"]] = lab.decision(f"{run['run_id']} is set aside: a file of it is gone (10.4).")


def replaced(decide, early=False):
    def play(lab):
        old = lab.run("ppo", W1, tseed=103, gone=("episodes.jsonl",))
        if not early:
            set_aside(lab, old, decide)
        lab.run("ppo", W1, tseed=103)
        if early:
            set_aside(lab, old)
    return play


@pytest.mark.parametrize("decide, early, expected", [(False, False, {1, 9}), (True, False, set()), (True, True, {1})])
def test_a_new_run_takes_the_place_of_one_that_is_set_aside(tmp_path, decide, early, expected):
    lab = C.base(tmp_path, swap={(103, W1): replaced(decide, early)})
    c = check(lab)
    assert {s["stop"] for s in c.open} - {4, 12} == expected
    if not expected:
        new = [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["cmd"][-1] == "103"][1]
        assert c.open == [] and {c.records[k]["run_id"] for k in PPO} == {new}


def test_after_the_block_was_closed_the_decision_opens_it(tmp_path):
    lab = C.base(tmp_path, swap={(103, W1): lambda lab: lab.run("ppo", W1, tseed=103, gone=("episodes.jsonl",))})
    old = next(e["data"] for e in lab.events if e["type"] == "run_start" and e["data"]["cmd"][-1] == "103")
    set_aside(lab, old)
    lab.run("ppo", W1, tseed=103)
    assert "older than the end of" in check(lab).closed[1]
    lab.close(1, after=lab.config["set_aside"][old["run_id"]])
    c = check(lab)
    assert c.open == [] and c.closed[1] is None


@pytest.mark.parametrize("field, factor, expected", [("cost_usd", 2.0, set()), ("profit", 1.01, {8})])
def test_the_new_record_has_to_agree_with_what_is_still_on_file(tmp_path, field, factor, expected):
    def of(value):
        def change(records, skus):
            records[0][field] = (records[0][field] or 1.0) * value
        return change

    def play(lab):
        set_aside(lab, llm(lab, leaves=leaves(LOG), gone=(LOG,), change=of(1.0)))
        llm(lab, change=of(factor))
    c = check(C.base(tmp_path, swap={LLM: play}))
    assert stops(c) == expected and c.records[KEY]["profit"]


@pytest.mark.parametrize("gone, on_file", [(LOG, 1), ("episodes.jsonl", 0)])
def test_without_a_new_run_the_episode_is_missing_and_a_result_with_its_hash_is_on_file(tmp_path, gone, on_file):
    def play(lab):
        set_aside(lab, llm(lab, leaves=leaves(LOG), gone=(gone,)))
        lab.leave_out(NAME)
    lab = C.base(tmp_path, swap={LLM: play}, excused={3: f"{NAME}:file-removed"})
    c = check(lab)
    assert c.open == [] and c.missing[KEY] == ("file-removed", lab.left_out[NAME]) and KEY not in c.records and len(c.on_file[KEY]) == on_file


@pytest.mark.parametrize("decide", [False, True])
def test_a_run_under_a_waiver_does_not_count(tmp_path, decide):
    def play(lab):
        old = llm(lab)
        lab.event("waive", "integrity-auditor", {"finding": old["run_id"], "reason": "A file was changed by a sync program."})
        if decide:
            set_aside(lab, old)
            llm(lab)
    lab = C.base(tmp_path, swap={LLM: play})
    c = check(lab)
    old = next(iter(c.attempts[KEY]))["run"].id
    assert [(x["run"], x["reason"], x["set_aside"]) for x in R.report(c, {})["waived"]] == [
        (old, "A file was changed by a sync program.", lab.config.get("set_aside", {}).get(old))]
    if decide:
        assert c.open == [] and c.records[KEY]["run_id"] != old
    else:
        assert KEY not in c.records and "waiver" in stops(c)
        assert any("a waiver" in s["what"] for s in c.open)


def test_a_configuration_that_sets_an_unknown_run_aside_is_refused(tmp_path):
    lab = C.base(tmp_path)
    lab.config["set_aside"] = {"R-20270101-000000-000000": lab.decision("A run that is not there.")}
    with pytest.raises(R.Refused, match="sets aside"):
        check(lab)
