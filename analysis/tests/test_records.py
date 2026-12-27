"""Protocol 7.1's checks on constructed runs. Every expected answer is a row of section 7 or 8 of
docs/review_responses/T3.7b-expected.md, written before analysis/records.py existed."""
import json
import subprocess
import sys

import constructed as C
import pytest

from analysis import records as R

W1, W2 = C.WORLDS
FIRST = ("heuristic", W1)
LLM = ("llm-A", W1, 0)


def ep(s, arm="heuristic", w=W1, k=None):
    """The place `s` of an episode, as a note of the ledger writes it, with its arm."""
    return f"{arm}/{w}/{s}/{'-' if k is None else k}"


def check(lab, blocks=(1, 3)):
    config = lab.save()
    return R.check(R.load(lab.ledger, lab.runs, config, constructed=True), blocks)


def stops(checked):
    return {s["stop"] for s in checked.open}


def cases(checked, n):
    return {e for s in checked.open if s["stop"] == n for e in s["episodes"]}


def llm(lab, **kw):
    return lab.run("llm-A", W1, (0,), campaign="llm-v1", **kw)


def tries(checked, key):
    return len(checked.attempts[key])


def key(s, arm="heuristic", w=W1, k=None):
    return (arm, w, s, k)


# ------------------------------------------------------------------------------------------------ the base campaign
def test_the_base_campaign_has_no_stop_and_no_missing_or_extra_record(tmp_path):
    c = check(C.base(tmp_path))
    assert stops(c) == set() and c.missing == {} and c.closed == {1: None, 3: None}
    assert len(c.records) == 8 * (5 + 10 + 1) and all(len(v) == 1 for v in c.attempts.values())
    assert {s["stop"] for s in c.listed} == {4}, "block 2 was never played, and its case stops nothing"


def test_the_kit_writes_the_runners_fields():
    """The constructed record has exactly the fields that experiments/evaluate.py writes, so the tests read its format.
    static_profit is the one exception until T3.3b moves it to by_sku.jsonl (D-0308, V17)."""
    import simkit as K

    import experiments.evaluate as ev
    w = K.make_world(n=2, t=5)
    env = K.env_for(w)
    K.rollout(env, K.random_policy(0), 0, 5)
    real = ev.summarize(env.episode_record(), w, arm="random", kind="dev", run_id="R-x", campaign=None)
    lab = C.Lab.__new__(C.Lab)
    lab.moved, lab.profit = {W1: dict(C.PLAIN)}, C.profit
    assert set(lab.record("naive", W1, 0, None, "R-x", "c", "test", "test")) - {"constructed"} == set(real) - {"static_profit"}


# ------------------------------------------------------------------------- arms that may play several episodes in a run
def again(at, *, note=True, how="lost", change=None, **kw):
    """The heuristic's run on the first world is lost in the episode at place `at`, and played again."""
    def play(lab):
        run = lab.run("heuristic", fails_in=at, how=how)
        if note:
            lab.retry(run)
        lab.run("heuristic", change=change, **kw)
    return play


def test_a_run_lost_in_its_first_episode_is_retried(tmp_path):
    c = check(C.base(tmp_path, swap={FIRST: again(0)}))
    assert stops(c) == set() and c.missing == {}
    assert [tries(c, key(s)) for s in range(4)] == [2, 1, 1, 1]
    last = c.attempts[key(0)][-1]
    assert {c.records[key(s)]["run_id"] for s in range(4)} == {last["run"].id}


def test_a_replay_that_comes_back_identical_is_no_stop(tmp_path):
    assert stops(check(C.base(tmp_path, swap={FIRST: again(2)}))) == set()


@pytest.mark.parametrize("factor, near", [(1 + 1 / 150, False), (1 + 1e-12, True)])
def test_a_replay_that_differs_is_stop_8(tmp_path, factor, near):
    def change(records, skus):
        records[0]["profit"] *= factor
    c = check(C.base(tmp_path, swap={FIRST: again(2, change=change)}))
    assert stops(c) == {8} and cases(c, 8) == {ep(0)}
    assert ("within 1e-9" in c.open[0]["what"]) == near


def test_a_replayed_line_of_by_sku_that_differs_is_stop_8(tmp_path):
    """D-0308, V17: static_profit stands in by_sku.jsonl, one list for each SKU in naive's official episodes."""
    def change(records, skus):
        assert "static_profit" not in records[0] and len(skus[0]["static_profit"]) == 2
        skus[0]["static_profit"] = [[None, None, *range(8), 9], skus[0]["static_profit"][1]]

    def play(lab):
        lab.retry(lab.run("naive", fails_in=2))
        lab.run("naive", change=change)
    c = check(C.base(tmp_path, swap={("naive", W1): play}))
    assert stops(c) == {8} and cases(c, 8) == {ep(0, "naive")} and "static_profit" in c.open[0]["what"]


def test_a_replay_without_its_note(tmp_path):
    c = check(C.base(tmp_path, swap={FIRST: again(2, note=False)}))
    assert stops(c) == {1, 4} and cases(c, 1) == cases(c, 4) == {ep(0), ep(1), ep(2)}
    assert key(3) in c.records and key(0) not in c.records


def test_a_run_lost_twice_in_different_episodes(tmp_path):
    def play(lab):
        for at in (1, 3):
            lab.retry(lab.run("heuristic", fails_in=at))
        lab.run("heuristic")
    c = check(C.base(tmp_path, swap={FIRST: play}))
    assert stops(c) == set() and c.missing == {}


def test_an_episode_that_failed_twice_is_missing_and_the_others_are_played(tmp_path):
    def play(lab):
        lab.retry(lab.run("heuristic", fails_in=1))
        lab.retry(lab.run("heuristic", fails_in=1), plays=f"all-but:{W1}/1/-")
        lab.run("heuristic", seeds=(0, 2, 3))
    c = check(C.base(tmp_path, swap={FIRST: play}, excused={1: f"{ep(1)}:machine-lost"}))
    assert stops(c) == set() and c.missing == {key(1): ("machine-lost", None)} and c.closed[1] is None


def test_a_copy_of_a_world_file_and_another_order_are_stop_9(tmp_path):
    c = check(C.base(tmp_path / "copy", swap={FIRST: again(0, path=f"/tmp/{W1}.json")}))
    assert stops(c) == {9}
    assert stops(check(C.base(tmp_path / "order", swap={FIRST: lambda lab: lab.run("heuristic", seeds=(1, 0, 2, 3))}))) == {9}


def crash(plays, seeds):
    def play(lab):
        run = lab.run("heuristic", fails_in=1, how="crash")
        lab.retry(run, "REPLAY 9.4", plays, "programming-error", broke=f"{W1}/1/-")
        lab.run("heuristic", seeds=seeds)
    return play


def test_after_a_programming_error_the_other_episodes_are_played(tmp_path):
    c = check(C.base(tmp_path, swap={FIRST: crash(f"all-but:{W1}/1/-", (0, 2, 3))}, excused={1: f"{ep(1)}:programming-error"}))
    assert stops(c) == set() and c.missing == {key(1): ("programming-error", None)} and c.closed[1] is None


def test_a_note_holds_only_the_episodes_it_names(tmp_path):
    c = check(C.base(tmp_path / "a", swap={FIRST: crash(f"all-but:{W1}/1/-", C.SEEDS)}))
    assert stops(c) == {1, 4} and cases(c, 1) == {ep(0), ep(1)} and cases(c, 4) == {ep(0)}
    c = check(C.base(tmp_path / "b", swap={FIRST: crash("all", C.SEEDS)}))
    assert stops(c) == {1} and cases(c, 1) == {ep(1)}


def test_a_run_without_an_end_or_a_folder_is_an_attempt_at_every_episode(tmp_path):
    def play(lab):
        lab.retry(lab.run("heuristic", fails_in=1, ended=False, folder=False), files="lost")
        lab.run("heuristic")
    c = check(C.base(tmp_path, swap={FIRST: play}))
    assert stops(c) == set() and [tries(c, key(s)) for s in range(4)] == [2] * 4


def test_a_run_that_ended_without_records_played_nothing(tmp_path):
    def play(lab):
        lab.run("heuristic", fails_in=0, written=False)
        lab.run("heuristic")
    c = check(C.base(tmp_path, swap={FIRST: play}))
    assert stops(c) == set() and [tries(c, key(s)) for s in range(4)] == [1] * 4


# --------------------------------------------------------------------------------- arms that play one episode in a run
def test_a_second_completed_episode_is_never_used(tmp_path):
    def twice(cite):
        def play(lab):
            run = llm(lab)
            if cite:
                lab.retry(run)
            llm(lab)
        return play
    for cite in (False, True):
        c = check(C.base(tmp_path / str(cite), swap={LLM: twice(cite)}))
        tried = c.attempts[key(0, "llm-A")]
        assert stops(c) == {1} and cases(c, 1) == {ep(0, "llm-A")}
        assert c.records[key(0, "llm-A")]["run_id"] == tried[0]["run"].id


def test_a_note_that_cites_the_same_budget_stop_twice(tmp_path):
    def play(lab):
        run, answer = llm(lab, fails_in=0, how="budget"), lab.ask()
        for _ in range(2):
            lab.retry(run, "REPLAY 10.5", cause="budget-stop", answer=answer)
            llm(lab)
    c = check(C.base(tmp_path, swap={LLM: play}))
    tried = c.attempts[key(0, "llm-A")]
    assert stops(c) == {1} and c.records[key(0, "llm-A")]["run_id"] == tried[1]["run"].id


OUTAGE, BUDGET = ("outage", "RETRY 10.4", "provider-outage"), ("budget", "REPLAY 10.5", "budget-stop")


@pytest.mark.parametrize("fails, expected", [
    ([OUTAGE], set()), ([BUDGET], set()), ([OUTAGE, OUTAGE], {3}), ([BUDGET, OUTAGE], set()),
    ([("outage", "REPLAY 10.5", "budget-stop")], {2})])
def test_retries_and_replays_of_one_episode(tmp_path, fails, expected):
    def play(lab):
        for how, kind, cause in fails:
            run = llm(lab, fails_in=0, how=how)
            lab.retry(run, kind, cause=cause, **({"answer": lab.ask()} if kind == "REPLAY 10.5" else {}))
        llm(lab)
    assert stops(check(C.base(tmp_path, swap={LLM: play}))) == expected


@pytest.mark.parametrize("fault", ["agent", "late", "cause", "arm", "kind"])
def test_a_note_that_does_not_count_is_no_note(tmp_path, fault):
    def play(lab):
        run = llm(lab, fails_in=0, how="outage")
        if fault == "late":
            llm(lab)
        lab.retry(run, cause={"cause": "tired", "kind": "budget-stop"}.get(fault, "provider-outage"),
                  arm="llm-B" if fault == "arm" else None, actor="llm-engineer" if fault == "agent" else "run-operator")
        if fault != "late":
            llm(lab)
    c = check(C.base(tmp_path, swap={LLM: play}))
    assert stops(c) == {1, 4} and cases(c, 1) == cases(c, 4) == {ep(0, "llm-A")}


def test_a_note_after_a_budget_stop_names_an_answer_on_file(tmp_path):
    def play(lab):
        run = llm(lab, fails_in=0, how="budget")
        lab.retry(run, "REPLAY 10.5", cause="budget-stop", answer=lab.ask(answered=False))
        llm(lab)
    assert stops(check(C.base(tmp_path, swap={LLM: play}))) == {1, 4}


def test_the_cap_of_a_run_that_calls_a_model(tmp_path):
    assert stops(check(C.base(tmp_path / "low", swap={LLM: lambda lab: llm(lab, cap=1.0)}))) == {9}
    assert stops(check(C.base(tmp_path / "high", swap={LLM: lambda lab: llm(lab, cap=9.0)}))) == {9}

    def raised(answered):
        def play(lab):
            run = llm(lab, fails_in=0, how="budget")
            lab.retry(run, "REPLAY 10.5", cause="budget-stop", answer=lab.ask(answered))
            llm(lab, cap=9.0)
        return {LLM: play, ("llm-A", W1, 1): lambda lab: lab.run("llm-A", W1, (1,), campaign="llm-v1", cap=9.0)}
    assert stops(check(C.base(tmp_path / "yes", swap=raised(True)))) == set()
    assert stops(check(C.base(tmp_path / "no", swap=raised(False)))) == {1, 4, 9}


def test_an_episode_that_no_run_played(tmp_path):
    swap = {("llm-A", W1, 1): None}
    c = check(C.base(tmp_path / "a", swap=swap))
    assert stops(c) == {4} and cases(c, 4) == {ep(1, "llm-A")}
    lab = C.base(tmp_path / "b", swap=swap, close=(1,))
    d = lab.decision("The model was withdrawn before this episode was played.")
    lab.config["decisions"].append({"id": d, "stop": 4, "runs": [], "episode": ep(1, "llm-A"), "outcome": "the episode is missing",
                                    "known": False, "reason": "it was no longer served"})
    lab.close(3, f"{ep(1, 'llm-A')}:other+{d}")
    c = check(lab)
    assert stops(c) == set() and c.missing == {key(1, "llm-A"): ("other", d)} and c.closed[3] is None


# ------------------------------------------------------------------------------------------ what a run's record must say
def test_the_arm_the_configuration_the_prompt_and_the_live_model(tmp_path):
    def other_arm(records, skus):
        records[0]["arm"] = "pto"
    assert stops(check(C.base(tmp_path / "5", swap={FIRST: lambda lab: lab.run("heuristic", change=other_arm)}))) == {5}
    assert stops(check(C.base(tmp_path / "6", swap={LLM: lambda lab: llm(lab, config_sha="e" * 64)}))) == {6}
    lab = C.base(tmp_path / "6b")
    lab.config["models"]["llm-A"]["prompt"] = "e" * 64
    assert stops(check(lab)) == {6}
    assert stops(check(C.base(tmp_path / "7", swap={LLM: lambda lab: llm(lab, live=False)}))) == {7}


def test_commands_and_files_that_are_not_the_recorded_ones(tmp_path):
    extra = C.Lab.command("heuristic", [C.path_of(W1)], C.SEEDS, "tier1-v1") + ["--fast"]
    assert stops(check(C.base(tmp_path / "cmd", swap={FIRST: lambda lab: lab.run("heuristic", cmd=extra)}))) == {9}
    assert stops(check(C.base(tmp_path / "world", later=lambda lab: lab.run("heuristic", "S3-100-1")))) == {9}
    lab = C.base(tmp_path / "file")
    run = next(e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == "heuristic")
    f = lab.runs / run / "episodes.jsonl"
    f.write_text(f.read_text() + "\n")
    assert stops(check(lab)) == {9}
    f.write_text(f.read_text()[:-1])
    assert stops(check(lab)) == set()
    next((lab.runs / run / "trajectories").iterdir()).unlink()
    assert stops(check(lab)) == {9}


def test_an_official_run_that_sets_a_harness_variable(tmp_path):
    cmd = ["env", "HARNESS_SEED=1", *C.Lab.command("heuristic", ["configs/dev/S3-100-1.json"], C.SEEDS, "other")]
    lab = C.base(tmp_path, later=lambda lab: lab.run("heuristic", "S3-100-1", campaign="other", declared="dev", family="dev", cmd=cmd))
    assert stops(check(lab)) == {9}


def test_the_arms_freeze(tmp_path):
    assert stops(check(C.base(tmp_path / "a", swap={FIRST: lambda lab: lab.run("heuristic", freezes={})}))) == {10}
    other = {"arm:ppo": "tree-other", "test-worlds": "tree-worlds"}
    assert stops(check(C.base(tmp_path / "b", swap={(109, W1): lambda lab: lab.run("ppo", tseed=109, freezes=other)}))) == {10}
    lab = C.base(tmp_path / "c", later=lambda lab: lab.run("heuristic", campaign="other", freezes={}))
    assert 10 in stops(check(lab, (1,))), "an official run of no block is read whatever the blocks are"


def test_an_attempt_at_an_episode_of_a_closed_block(tmp_path):
    lab = C.base(tmp_path / "a", swap={("llm-A", W1, 1): None}, excused={3: f"{ep(1, 'llm-A')}:not-run"})
    assert stops(check(lab)) == set() and check(lab).closed[3] is None
    lab.run("llm-A", W1, (1,), campaign="llm-v1")
    c = check(lab)
    assert stops(c) == {11} and cases(c, 11) == {ep(1, "llm-A")}


def test_a_rerun_after_a_simulator_bug(tmp_path):
    lab = C.base(tmp_path / "a")
    old = next(e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == "heuristic")
    lab.config["stale"][old] = lab.decision("A fault in the simulator; the run is stale (10.6).")
    lab.run("heuristic")
    c = check(lab)
    assert stops(c) == set() and c.closed[1] and c.records[key(0)]["run_id"] != old and [r.id for r in c.stale] == [old]
    lab.close(1)
    assert check(lab).closed[1] is None
    lab.config["stale"]["R-20270301-000000-ffffff"] = lab.config["stale"][old]
    with pytest.raises(R.Refused, match="R-20270301-000000-ffffff"):
        check(lab)

    lab = C.base(tmp_path / "b", close=(3,))
    old = next(e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == "heuristic")
    lab.run("heuristic")
    lab.config["stale"][old] = lab.decision("The same, but filed after the new run.")
    lab.close(1)
    assert 1 in stops(check(lab)), "a decision that came later does not count the attempts afresh"


def test_the_ten_training_seeds(tmp_path):
    nine = {(109, W1): None, (109, W2): None}
    c = check(C.base(tmp_path / "a", swap=nine, listed=lambda lab: C.lists(lab, ppo=C.PPO[:9])))
    assert stops(c) == {12}
    c = check(C.base(tmp_path / "b", swap=nine))
    assert stops(c) == {4, 12} and len(cases(c, 4)) == 8


def test_a_run_that_started_before_its_list_was_on_record(tmp_path):
    lab = C.base(tmp_path / "a", before=lambda lab: lab.run("heuristic"), swap={FIRST: None})
    assert stops(check(lab)) == {9}

    def one_list_late(lab):
        C.lists(lab)
        lab.config["lists"].pop("2")
        lab.run("heuristic")
        lab.write_list(2)
        first = next(e for e in lab.events if "block 2" in str(e["data"].get("choice")))
        first["data"]["choice"] = "withdrawn"
    assert stops(check(C.base(tmp_path / "b", listed=one_list_late, swap={FIRST: None}))) == {9}


@pytest.mark.parametrize("sku, expected", [(0, set()), (1, {8})])
def test_hindsight_at_its_solvers_time_limit(tmp_path, sku, expected):
    def limit(records, skus):
        skus[0]["reference_report"]["skus"][0]["status"] = 1

    def other(records, skus):
        limit(records, skus)
        skus[0]["reference_report"]["skus"][sku]["bound"] += 1
        skus[0]["reference_report"]["bound"] += 1
        records[0]["hindsight_bound"] += 1

    def play(lab):
        lab.retry(lab.run("hindsight", fails_in=2, change=limit))
        lab.run("hindsight", change=other)
    c = check(C.base(tmp_path, swap={("hindsight", W1): play}))
    assert stops(c) == expected
    assert bool(c.time_limit) == (sku == 0)


@pytest.mark.parametrize("late", [False, True])
def test_an_imported_run_starts_at_the_time_in_its_run_id(tmp_path, late):
    def play(lab):
        lost = lab.run("heuristic", fails_in=1)
        if not late:
            lab.retry(lost)
        away = lab.run("heuristic", imported=True)
        if late:
            lab.retry(lost)
        lab.file_import(away)
    c = check(C.base(tmp_path, swap={FIRST: play}))
    assert stops(c) == ({1, 4} if late else set())


def test_a_remote_run_that_left_no_manifest(tmp_path):
    def play(lab):
        away = lab.run("heuristic", imported=True, folder=False)
        d = lab.decision("The remote machine was lost with the run's folder.")
        lab.config["lost_remote"].append({k: away[k] for k in ("run_id", "arm", "campaign", "worlds", "cmd")} | {"decision": d})
        lab.retry(away, files="lost")
        lab.run("heuristic")
    c = check(C.base(tmp_path, swap={FIRST: play}))
    assert stops(c) == set() and [tries(c, key(s)) for s in range(4)] == [2] * 4


# ------------------------------------------------------------------------------------------- blocks, closing and inputs
def test_a_stop_in_a_block_that_is_not_read(tmp_path):
    def twice(lab):
        llm(lab)
        llm(lab)
    lab = C.base(tmp_path, swap={LLM: twice})
    c = check(lab, (1,))
    assert stops(c) == set() and 1 in {s["stop"] for s in c.listed} and stops(check(lab)) == {1}


@pytest.mark.parametrize("fault", ["none", "agent", "hash", "excuse", "other", "cause"])
def test_a_block_that_is_not_closed(tmp_path, fault):
    lab = C.base(tmp_path, close=(3,), swap={FIRST: crash(f"all-but:{W1}/1/-", (0, 2, 3))})
    right = f"{ep(1)}:programming-error"
    assert check(lab).closed[1]
    if fault != "none":
        lab.close(1, {"excuse": "none", "other": f"{ep(1)}:other", "cause": f"{ep(1)}:machine-lost"}.get(fault, right),
                  actor="lead" if fault == "agent" else "integrity-auditor", listed="0" * 64 if fault == "hash" else None)
        assert check(lab).closed[1]
    lab.close(1, right)
    assert check(lab).closed[1] is None


def test_an_episode_left_out_by_a_decision_keeps_its_last_cause(tmp_path):
    lab = C.base(tmp_path, close=(1,), swap={LLM: lambda lab: llm(lab, fails_in=0, how="outage")})
    d = lab.decision("The retry is left out (10.4).")
    lab.config["decisions"].append({"id": d, "stop": 4, "runs": [], "episode": ep(0, "llm-A"),
                                    "outcome": "the episode is missing", "known": False})
    lab.close(3, f"{ep(0, 'llm-A')}:provider-outage+{d}")
    c = check(lab)
    assert stops(c) == set() and c.closed[3] is None and c.missing == {key(0, "llm-A"): ("provider-outage", d)}


def test_a_line_of_a_list_never_changes(tmp_path):
    lab = C.base(tmp_path)
    lab.lines[1][0] = lab.lines[1][0] | {"label": "changed"}
    lab.write_list(1, "block1-v2.jsonl")
    with pytest.raises(R.Refused, match="line"):
        check(lab)


def test_the_inputs_are_the_runs_whose_records_enter(tmp_path):
    lab = C.base(tmp_path, swap={FIRST: again(1)})
    c = check(lab)
    used = {r["run_id"] for r in c.records.values()}
    rows = R.other_runs(c, used, used)
    assert [(r["status"], r["records"]) for r in rows] == [("failed", 1)]
    with pytest.raises(R.Refused, match="not an input"):
        R.other_runs(c, used, used - {min(used)})
    with pytest.raises(R.Refused, match="did not end ok"):
        R.other_runs(c, used, used | {rows[0]["run_id"]})


def test_the_ledger_is_read_up_to_the_analysis_runs_own_start(tmp_path):
    lab = C.base(tmp_path)
    me = lab.event("run_start", "stats-analyst", {"run_id": "R-20270302-000000-aaaaaa", "arm": "analysis", "kind": "analysis",
                                                  "inputs": ["R-x"], "cmd": [], "worlds": None, "campaign": None, "freezes": {}})
    llm(lab)
    log = R.load(lab.ledger, lab.runs, lab.save(), until="R-20270302-000000-aaaaaa", constructed=True)
    assert log.last == (me["seq"], me["hash"]) and {s["stop"] for s in R.check(log, (1, 3)).open} == set()
    assert stops(check(lab)) == {1, 11}


# ------------------------------------------------------------------------------------- the declared family, and decisions
def test_a_family_that_was_not_declared(tmp_path):
    def play(lab):
        lab.run("heuristic", declared="dev")
    c = check(C.base(tmp_path / "a", swap={FIRST: play}))
    assert stops(c) == set() and len(c.deviations) == 1 and key(0) in c.records

    def early(lab):
        C.lists(lab)
        lab.run("heuristic", declared="dev")
    assert stops(check(C.base(tmp_path / "b", listed=early, swap={FIRST: None}))) == {"family"}
    lab = C.base(tmp_path / "c", swap={FIRST: play})
    next(e for e in lab.events if e["type"] == "freeze")["data"]["paths"] = ["configs/elsewhere"]
    assert stops(check(lab)) == {"family"}


def test_a_decision_cannot_allow_what_7_1_forbids(tmp_path):
    def twice(lab):
        llm(lab)
        llm(lab)
    for name, swap in (("a", {LLM: twice}), ("b", {FIRST: again(2, note=False)})):
        lab = C.base(tmp_path / name, swap=swap)
        run = [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start"
               and e["data"]["arm"] == ("llm-A" if name == "a" else "heuristic")][1]
        d = lab.decision("The record is to count.")
        lab.config["decisions"].append({"id": d, "stop": 1, "runs": [run], "episode": ep(0, "llm-A" if name == "a" else "heuristic"),
                                        "outcome": "the record counts", "known": False})
        with pytest.raises(R.Refused, match="7.1 forbids"):
            check(lab)


def test_a_decision_resolves_the_stop_it_names(tmp_path):
    def twice(lab):
        llm(lab)
        llm(lab)
    lab = C.base(tmp_path, swap={LLM: twice})
    run = [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == "llm-A"][1]
    entry = {"stop": 1, "runs": [run], "episode": ep(0, "llm-A"), "outcome": "the record is not used", "known": False}
    lab.config["decisions"].append({"id": "D-0099", **entry})
    with pytest.raises(R.Refused, match="D-0099"):
        check(lab)
    lab.config["decisions"][0]["id"] = lab.decision("The second look is not used.")
    c = check(lab)
    assert stops(c) == set() and c.records[key(0, "llm-A")]["run_id"] != run


@pytest.mark.parametrize("where", ["list", "record"])
def test_one_world_id_with_two_regimes_is_refused(tmp_path, where):
    def two(lab):
        lab.line(1, "naive", W1, (9,), campaign="tier1-v1", pricing_regime="constrained")
        lab.moved[W1] = dict(C.PLAIN)
        C.lists(lab)

    def change(records, skus):
        records[0]["pricing_regime"] = "constrained"
    lab = C.base(tmp_path, listed=two) if where == "list" else C.base(
        tmp_path, swap={FIRST: lambda lab: lab.run("heuristic", change=change)})
    with pytest.raises(R.Refused, match=W1):
        check(lab)


def test_the_counts_that_the_protocol_expects():
    n = R.expected_counts(levels=30, shift_seeds=10, p_llm=24)
    assert n["tier1-v1", "naive"] == n["tier1-v1", "pac-A"] == 240 and n["tier1-v1", "oracle-list"] == 120
    assert n["tier1-v1", "ppo"] == 2400 and n["llm-v1", "llm-A"] == 24 and n["shift-v1", "llm-A"] == 24
    assert n["shift-v1", "heuristic"] == 30 * 12 * 10 + 4 * 12 * 5 == 3840 and n["shift-v1", "ppo"] == 38400
    assert n["shift-v1", "ppo-ref"] == 9 * 12 * 10 * 3


# ------------------------------------------------------------------------------------ constructed files are no evidence
def test_constructed_files_are_refused_as_evidence(tmp_path):
    lab = C.base(tmp_path)
    config = lab.save()
    with pytest.raises(R.Refused, match="constructed"):
        R.load(lab.ledger, lab.runs, config)
    file = tmp_path / "config.json"
    file.write_text(json.dumps(config))
    out = tmp_path / "out"
    out.mkdir()
    for mode in (["checks"], ["tests", "--families", "H2"]):
        env = {"PATH": "/usr/bin:/bin", "HARNESS_RUN_KIND": "analysis", "HARNESS_RUN_DIR": str(out), "HARNESS_CONFIG": str(file),
               "HARNESS_RUN_ID": "R-20270302-000000-aaaaaa", "HARNESS_INPUTS": "R-x"}
        run = subprocess.run([sys.executable, "-m", "analysis.confirm", *mode, "--ledger", str(lab.ledger), "--runs", str(lab.runs)],
                             env=env, cwd=R.ROOT, capture_output=True, text=True, check=False)
        assert run.returncode and "constructed" in run.stderr and str(file) in run.stderr and list(out.iterdir()) == []


def test_official_records_are_read_by_an_analysis_run_only(tmp_path):
    env = {"PATH": "/usr/bin:/bin", "HARNESS_RUN_KIND": "dev", "HARNESS_RUN_DIR": str(tmp_path), "HARNESS_CONFIG": "none.json",
           "HARNESS_RUN_ID": "R-20270302-000000-aaaaaa"}
    run = subprocess.run([sys.executable, "-m", "analysis.confirm", "checks", "--ledger", "none", "--runs", "none"], env=env, cwd=R.ROOT,
                         capture_output=True, text=True, check=False)
    assert run.returncode and "kind analysis" in run.stderr
