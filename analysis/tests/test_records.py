"""Protocol 7.1's checks on constructed runs. Every expected answer is a row of section 7, 8, 10.8 or 12.10 of
docs/review_responses/T3.7b-expected.md, written before the code that it tests."""
import json
import shutil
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


def met_the_cap(lab):
    """The last episode of block 3 met the cap and was played again."""
    run = lab.run("llm-A", W2, (3,), campaign="llm-v1", fails_in=0, how="budget")
    lab.retry(run, "REPLAY 10.5", cause="budget-stop", answer=lab.ask())
    lab.run("llm-A", W2, (3,), campaign="llm-v1")


def runs_of(lab, arm="heuristic"):
    return [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == arm]


def tries(checked, key):
    return len(checked.attempts.get(key, ()))


def key(s, arm="heuristic", w=W1, k=None):
    return (arm, w, s, k)


# ------------------------------------------------------------------------------------------------ the base campaign
def test_the_base_campaign_has_no_stop_and_no_missing_or_extra_record(tmp_path):
    c = check(C.base(tmp_path))
    assert stops(c) == set() and c.missing == {} and c.closed == {1: None, 3: None}
    assert len(c.records) == 8 * (5 + 10 + 1) and all(len(v) == 1 for v in c.attempts.values())
    assert {s["stop"] for s in c.listed} == {4}, "block 2 was never played, and its case stops nothing"


def test_the_kit_writes_the_runners_fields():
    """The constructed record has exactly the fields of protocol 5.1 as amended, and experiments/evaluate.py writes them, so the tests read
    its format. Some are still on the move: each task takes the first set away and brings the second. Its line goes when it is merged."""
    import simkit as K

    import experiments.evaluate as ev
    moves = {"T3.1": ({"estimation_fallbacks_by_class"}, {"unstocked_sku_days_by_class"}),  # B1
             "T3.3b": ({"static_profit", "reference_report"}, {"world_sha256"}),  # D-0322; the first two go to by_sku.jsonl
             "T4.2d": (set(), {"profit_before_tail"})}  # X3.8 of T2.9b, not in force: the kit writes it when this line goes
    w = K.make_world(n=2, t=5)
    env = K.env_for(w)
    K.rollout(env, K.random_policy(0), 0, 5)
    real = set(ev.summarize(env.episode_record(), w, arm="random", kind="dev", run_id="R-x", campaign=None))
    for goes, comes in moves.values():
        if goes <= real and not comes & real:  # not merged yet
            real = real - goes | comes
    lab = C.Lab.__new__(C.Lab)
    lab.moved, lab.profit = {W1: dict(C.PLAIN)}, C.profit
    assert set(lab.record("naive", W1, 0, None, "R-x", "c", "test", "test")) - {"constructed"} | {"profit_before_tail"} == real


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
    for stop in (4, "10.4"):
        lab = C.base(tmp_path / str(stop), swap=swap, close=(1,))
        d = lab.decision("The model was withdrawn before this episode was played.")
        lab.config["decisions"].append({"id": d, "stop": stop, "runs": [], "episode": ep(1, "llm-A"), "outcome": "the episode is missing",
                                        "known": False, "reason": "it was no longer served"})
        lab.close(3, f"{ep(1, 'llm-A')}:other+{d}")
        c = check(lab)
        assert stops(c) == {4} and cases(c, 4) == {ep(1, "llm-A")}, "F2: no decision covers an episode without an attempt"


@pytest.mark.parametrize("cause", ["not-run", "budget-stop"])
@pytest.mark.parametrize("fault", [None, "nobody", "lead", "unsigned", "block", "early", "late"])
def test_after_a_budget_stop_hari_has_to_decline(tmp_path, cause, fault):
    """10.3: an episode is excused once Hari has declined, in a signed note that names the block, to raise the cap."""
    more = {"lead": {"actor": "lead"}, "unsigned": {"signer": None}, "block": {"text": "The cap is not raised for block 13."}}.get(fault, {})

    def later(lab):
        if fault == "early":
            lab.decline(3)
        if cause == "budget-stop":
            llm(lab, fails_in=0, how="budget")
        else:  # another episode of the block met the cap and was played again, and this one was never started
            met_the_cap(lab)
        if fault not in ("nobody", "early", "late"):
            lab.decline(3, **more)
    lab = C.base(tmp_path, swap={LLM: None} | ({("llm-A", W2, 3): None} if cause == "not-run" else {}), later=later, close=(1,))
    lab.close(3, f"{ep(0, 'llm-A')}:{cause}")
    if fault == "late":
        lab.decline(3)
    c = check(lab)
    if fault:
        assert stops(c) == {4} and cases(c, 4) == {ep(0, "llm-A")}
    else:
        assert stops(c) == set() and c.missing == {key(0, "llm-A"): (cause, None)} and c.closed[3] is None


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
    """On a test or shift world alone: 7.1's stops do not apply to the other official runs (X8)."""
    cmd = ["env", "HARNESS_SEED=1", *C.Lab.command("heuristic", [C.path_of(W1)], C.SEEDS, "tier1-v1")]
    c = check(C.base(tmp_path, swap={FIRST: lambda lab: lab.run("heuristic", cmd=cmd)}))
    assert stops(c) == {9} and any("HARNESS_" in s["what"] for s in c.open)


def test_the_arms_freeze(tmp_path):
    assert stops(check(C.base(tmp_path / "a", swap={FIRST: lambda lab: lab.run("heuristic", freezes={})}))) == {10}
    other = {"arm:ppo": "tree-other", "test-worlds": "tree-worlds"}
    assert stops(check(C.base(tmp_path / "b", swap={(109, W1): lambda lab: lab.run("ppo", tseed=109, freezes=other)}))) == {10}
    lab = C.base(tmp_path / "c", later=lambda lab: lab.run("heuristic", campaign="other", freezes={}))
    assert 10 in stops(check(lab, (1,))), "an official run of no block is read whatever the blocks are"


def test_an_attempt_at_an_episode_of_a_closed_block(tmp_path):
    lab = C.base(tmp_path / "a", swap={("llm-A", W1, 1): None, ("llm-A", W2, 3): None}, excused={3: f"{ep(1, 'llm-A')}:not-run"},
                 later=lambda lab: (met_the_cap(lab), lab.decline(3)))
    assert stops(check(lab)) == set() and check(lab).closed[3] is None
    lab.run("llm-A", W1, (1,), campaign="llm-v1")
    c = check(lab)
    assert stops(c) == {11} and cases(c, 11) == {ep(1, "llm-A")}


REPAIRED = {"arm:heuristic": "tree-heuristic", "test-worlds": C.TREE, "sim": "tree-new"}  # 10.6: a new freeze of the simulator


def test_a_rerun_after_a_simulator_bug(tmp_path):
    lab = C.base(tmp_path / "a")
    old = next(e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == "heuristic")
    lab.config["stale"][old] = lab.decision("A fault in the simulator; the run is stale (10.6).")
    lab.run("heuristic")
    c = check(lab)
    assert stops(c) == set() and c.closed[1] and c.records[key(0)]["run_id"] != old and [r.id for r in c.stale] == [old]
    lab.close(1, after=lab.config["stale"][old])
    assert check(lab).closed[1] is None
    lab.config["stale"]["R-20270301-000000-ffffff"] = lab.config["stale"][old]
    with pytest.raises(R.Refused, match="R-20270301-000000-ffffff"):
        check(lab)

    lab = C.base(tmp_path / "b", close=(3,))
    old = next(e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == "heuristic")
    lab.run("heuristic", freezes=REPAIRED)
    lab.config["stale"][old] = lab.decision("The same, but filed after the new run.")
    lab.close(1)
    assert 1 in stops(check(lab)), "a decision that came later does not count the attempts afresh"


def test_the_ten_training_seeds(tmp_path):
    nine = {(109, W1): None, (109, W2): None}
    c = check(C.base(tmp_path / "a", swap=nine, listed=lambda lab: C.lists(lab, ppo=C.PPO[:9])))
    assert stops(c) == {12}
    c = check(C.base(tmp_path / "b", swap=nine))
    assert stops(c) == {4, 12} and len(cases(c, 4)) == 8 and cases(c, 12) == {"ppo/-/0/109"}


def test_the_training_seeds_are_checked_for_each_pair_and_only_where_ppo_is_read(tmp_path):
    """Stop 12 as 7.1 has it now (F1), with prof-rl's question: blocks 3 or 6 alone hold no episode of ppo."""
    whole = C.base(tmp_path / "whole", close=(1, 3))
    for blocks in ((1,), (3,), (6,), (1, 3)):
        c = check(whole, blocks)
        assert stops(c) == set() and 12 not in {s["stop"] for s in c.listed}
    lab = C.base(tmp_path / "gone", swap={(105, W1): None, (105, W2): None})
    for blocks in ((3,), (6,)):
        c = check(lab, blocks)
        assert stops(c) == set() and 12 not in {s["stop"] for s in c.listed}
    c = check(lab, (1,))
    assert stops(c) == {4, 12} and len(cases(c, 4)) == 8 and cases(c, 12) == {"ppo/-/0/105"}

    def one_short(lab):
        for w in C.WORLDS:
            for k in C.PPO:
                lab.line(1, "ppo", w, C.SEEDS[1:] if (w, k) == (W2, 107) else C.SEEDS, campaign="tier1-v1", tseed=k)
        C.lists(lab, ppo=())
    c = check(C.base(tmp_path / "pair", listed=one_short, swap={(107, W2): lambda lab: lab.run("ppo", W2, C.SEEDS[1:], tseed=107)}))
    assert stops(c) == {12} and cases(c, 12) == {f"ppo/{W2}/0/-"}


def test_a_training_seed_with_episodes_on_other_worlds_only(tmp_path):
    """In block 1 only P_test counts, and in block 4 only the shift levels."""
    s8, s9, shifted = f"{W1}.constrained", f"{W1}.p_7", f"{W1}.s_D.up1"
    kinds = {s8: {"base_world_id": W1, "pricing_regime": "constrained"}, s9: {"base_world_id": W1, "variant": "p=7"},
             shifted: {"base_world_id": W1, "shift_family": "s_D", "shift_level": 1.0}}

    def listed(lab):
        for k in C.PPO:
            lab.line(1, "ppo", s8, C.SEEDS, campaign="tier1-v1", tseed=k, **kinds[s8])
            for w, family in ((s9, "variant"), (shifted, "shift")):
                lab.line(4, "ppo", w, C.SEEDS, campaign="shift-v1", tseed=k, family=family, **kinds[w])
        C.lists(lab)
        lab.write_list(4)

    def later(lab):
        for k in C.PPO:
            lab.run("ppo", s8, tseed=k)
            for w, family in ((s9, "variant"), (shifted, "shift")):
                if (w, k) != (shifted, 105):
                    lab.run("ppo", w, campaign="shift-v1", declared="shift", family=family, tseed=k)
    lab = C.base(tmp_path, listed=listed, later=later, swap={(105, W1): None, (105, W2): None}, close=(1, 4))
    for blocks, n in (((1,), 8), ((4,), 4)):
        c = check(lab, blocks)
        assert stops(c) == {4, 12} and cases(c, 12) == {"ppo/-/0/105"} and len(cases(c, 4)) == n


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


@pytest.mark.parametrize("order, expected", [("note run import", set()), ("run note import", {1, 4}), ("run import note", {1, 4})])
def test_an_imported_run_is_later_than_a_note_on_both_clocks(tmp_path, order, expected):
    """7.1: the note's number is lower than the import's, and the time in the run ID is later than the note's."""
    made = {}

    def play(lab):
        made["lost"] = lab.run("heuristic", fails_in=1)
        steps = {"note": lambda: made.update(note=lab.retry(made["lost"])), "run": lambda: made.update(away=lab.run("heuristic", imported=True)),
                 "import": lambda: lab.file_import(made["away"])}
        for step in order.split():
            steps[step]()
    lab = C.base(tmp_path, swap={FIRST: play})
    c = check(lab)
    assert stops(c) == expected
    if not expected:
        filed = next(e for e in lab.events if e["type"] == "run_start" and e["data"]["run_id"] == made["away"]["run_id"])
        row, = R.report(c)["notes"]
        assert (row["counts_for"], row["note"], row["import"]) == (made["away"]["run_id"], made["note"]["seq"], filed["seq"])
        assert row["note_time"] == made["note"]["ts"] < row["run_id_time"] < filed["ts"]


def test_a_clock_that_runs_ahead_does_not_make_an_imported_run_later(tmp_path):
    """Imported before the note was filed, with a later time in its run ID: only one of the two holds."""
    def play(lab):
        lost, now = lab.run("heuristic", fails_in=1), lab.now
        lab.now += C.dt.timedelta(hours=5)
        away = lab.run("heuristic", imported=True)
        lab.now = now
        lab.file_import(away)
        lab.retry(lost)
    c = check(C.base(tmp_path, swap={FIRST: play}))
    assert stops(c) == {1, 4} and [n.serves for n in c.notes] == [None]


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
    lab.close(1, right, after=None if fault == "none" else lab.decision("What the first closing note had wrong. No score had been read."))
    assert check(lab).closed[1] is None


def test_a_retry_that_the_budget_prevented_needs_a_decision(tmp_path):
    """10.12: Hari's note covers what was never played or met the cap. The retry of a failed attempt is left out by a decision alone (10.4)."""
    def later(lab):
        llm(lab, fails_in=0, how="outage")
        met_the_cap(lab)
        lab.decline(3)
    lab = C.base(tmp_path, swap={LLM: None, ("llm-A", W2, 3): None}, later=later, close=(1,))
    lab.close(3, f"{ep(0, 'llm-A')}:provider-outage")
    c = check(lab)
    assert stops(c) == {4} and cases(c, 4) == {ep(0, "llm-A")}
    d = lab.decision("The retry is left out: the budget had run out (10.4). No score was on file.")
    lab.config["decisions"].append({"id": d, "stop": "10.4", "runs": [], "episode": ep(0, "llm-A"),
                                    "outcome": "the episode is missing", "known": False})
    lab.close(3, f"{ep(0, 'llm-A')}:provider-outage+{d}", after=d)
    c = check(lab)
    assert stops(c) == set() and c.closed[3] is None and c.missing == {key(0, "llm-A"): ("provider-outage", d)}


def test_an_episode_left_out_by_a_decision_keeps_its_last_cause(tmp_path):
    lab = C.base(tmp_path, close=(1,), swap={LLM: lambda lab: llm(lab, fails_in=0, how="outage")})
    d = lab.decision("The retry is left out (10.4).")
    lab.config["decisions"].append({"id": d, "stop": "10.4", "runs": [], "episode": ep(0, "llm-A"),
                                    "outcome": "the episode is missing", "known": False})
    lab.close(3, f"{ep(0, 'llm-A')}:provider-outage+{d}")
    c = check(lab)
    assert stops(c) == set() and c.closed[3] is None and c.missing == {key(0, "llm-A"): ("provider-outage", d)}
    lab.config["decisions"][0]["stop"] = 4
    assert stops(check(lab)) == {4}, "a decision on stop 4 itself resolves nothing"


def test_a_decision_on_another_stop_covers_the_episode(tmp_path):
    lab = C.base(tmp_path, close=(1,), swap={FIRST: again(2, note=False)})
    run = [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == "heuristic"][1]
    d = lab.decision("The episodes are missing.")
    lab.config["decisions"] += [{"id": d, "stop": 1, "runs": [run], "episode": ep(s), "outcome": "the episode is missing", "known": True} for s in range(3)]
    assert 4 not in stops(check(lab)) and {k: v[1] for k, v in check(lab).missing.items()} == {key(s): d for s in range(3)}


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
def undeclared(root, *, early=False, actor="integrity-auditor", names=True, **kw):
    """The heuristic's first run declares dev and loads a test world. The auditor's report on it is on file. early: it ran before G2."""
    made = {}

    def play(lab):
        made["run"] = lab.run("heuristic", declared="dev", **kw)["run_id"]

    def listed(lab):
        C.lists(lab)
        if early:
            play(lab)
    lab = C.base(root, swap={FIRST: None if early else play}, listed=listed)
    lab.config["family_reports"][made["run"]] = lab.note(f"How the loader let {made['run'] if names else 'the run'} through. Constructed.", actor)["seq"]
    return lab, made["run"]


def test_a_family_that_was_not_declared(tmp_path):
    """W19: the run counts if all four conditions hold, and is a stop otherwise."""
    lab, run = undeclared(tmp_path / "a")
    c = check(lab)
    assert stops(c) == set() and [d["run"] for d in c.deviations] == [run] and c.records[key(0)]["run_id"] == run
    for config in ({"family_reports": {}}, {"test_worlds": {}}, {"test_worlds": C.FROZEN | {C.path_of("S3-100-1"): C.bytes_of("S3-100-1")}}):
        kept = {k: lab.config[k] for k in config}
        lab.config |= config
        assert stops(check(lab)) == {"family"}, config
        lab.config |= kept
    assert stops(check(lab)) == set()

    def elsewhere(records, skus):
        records[1]["world_sha256"] = C.bytes_of("S3-100-1")
    for name, kw in {"early": {"early": True}, "agent": {"actor": "lead"}, "unnamed": {"names": False}, "tree": {"freezes": {
            "arm:heuristic": "tree-heuristic", "test-worlds": "tree-other"}}, "bytes": {"seeds": (0, 1, 2, 3), "change": elsewhere}}.items():
        if name == "bytes":
            with pytest.raises(R.Refused, match="world_sha256"):
                check(undeclared(tmp_path / name, **kw)[0])
        else:
            c = check(undeclared(tmp_path / name, **kw)[0])
            assert stops(c) == {"family"} and c.deviations == [], name


def test_a_world_file_that_is_not_frozen(tmp_path):
    """The path is that of a frozen file, and the bytes are not."""
    def other(records, skus):
        for r in records:
            r["world_sha256"] = "f" * 64
    lab, _ = undeclared(tmp_path, change=other)
    for e in lab.events:
        f = lab.runs / e["data"].get("run_id", "-") / "episodes.jsonl"
        if e["type"] == "run_end" and f.is_file() and C.bytes_of(W1) in f.read_text():
            f.write_text(f.read_text().replace(C.bytes_of(W1), "f" * 64))
            e["data"]["files"]["episodes.jsonl"]["sha"] = C.sha(f.read_bytes())
    c = check(lab)
    assert stops(c) == {"family"} and "is not under the freeze" in c.open[0]["what"]


def test_the_auditors_report_comes_before_any_comparison_that_reads_the_run(tmp_path):
    lab, run = undeclared(tmp_path)
    report = lab.events.pop()
    assert report["seq"] == lab.config["family_reports"][run]
    begun = {"run_id": "R-20270302-000000-aaaaaa", "arm": "analysis", "kind": "analysis", "inputs": [run], "worlds": None, "campaign": None, "freezes": {}}
    for mode, expected in (("checks", set()), ("tests", {"family"})):
        kept = list(lab.events)
        lab.event("run_start", "stats-analyst", begun | {"cmd": ["python", "-m", "analysis.confirm", mode]})
        lab.config["family_reports"][run] = lab.note(report["data"]["text"], "integrity-auditor")["seq"]
        assert stops(check(lab)) == expected
        lab.events = kept


def test_a_record_that_does_not_say_which_file_it_played(tmp_path):
    def bare(records, skus):
        del records[2]["world_sha256"]
    c = check(C.base(tmp_path / "a", swap={FIRST: lambda lab: lab.run("heuristic", change=bare)}))
    assert stops(c) == {"family"} and "world_sha256" in c.open[0]["what"]

    def other(records, skus):
        records[2]["world_sha256"] = "f" * 64
    with pytest.raises(R.Refused, match="two values of world_sha256"):
        check(C.base(tmp_path / "b", swap={FIRST: lambda lab: lab.run("heuristic", change=other)}))
    lab = C.base(tmp_path / "c", swap={FIRST: lambda lab: lab.run("heuristic", change=other)}, close=(3,))
    old = next(e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == "heuristic")
    lab.config["stale"][old] = lab.decision("The run is stale (10.6).")
    lab.run("heuristic")
    lab.close(1)
    assert stops(check(lab)) == set(), "a stale run may have played another file"


def test_the_tree_of_the_frozen_files_is_the_harnesss(tmp_path, monkeypatch):
    from tools import harness as H
    monkeypatch.setattr(H, "ROOT", tmp_path)
    for name in ("w/a-b/x.json", "w/a/x.json", "w/a.json", "w/B.json", "w/a/é.json"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(name)
    files = {f.relative_to(tmp_path).as_posix(): R.sha(f) for f in (tmp_path / "w").rglob("*") if f.is_file()}
    assert R.tree_of(files) == H.tree_hash(["w"])[0] and R.tree_of(C.FROZEN) == C.TREE


# ------------------------------------------------------------------------- T4.3's decision before the lists of tier1-v1 (F15)
def order_of(lab, *steps, release=False):
    """Block 1's and block 2's lists, T4.3's decision and a run of the heuristic, in this order."""
    if release:
        lab.config["release"] = lab.decision("tier1-v1 is released before T4.3's decision (10.1).")
    C.lists(lab, write=False)
    for step in steps:
        if step == "cost":
            lab.config["cost_decision"] = lab.decision("The models and the comparisons that stay (T4.3).")
        elif step == "run":
            lab.run("heuristic")
        else:
            lab.write_list(int(step))
    lab.write_list(3)


@pytest.mark.parametrize("release, steps, expected", [
    (False, "cost 1 2 run", set()), (False, "1 cost 2 run", None), (False, "1 2 cost run", None), (False, "cost 1 run 2", {9}),
    (True, "1 cost 2 run", set()), (True, "1 run cost 2", set()), (True, "1 2 cost run", None), (True, "1 run", set()), (False, "1 run", None)])
def test_t43s_decision_comes_before_the_lists(tmp_path, release, steps, expected):
    lab = C.base(tmp_path, listed=lambda lab: order_of(lab, *steps.split(), release=release), swap={FIRST: None})
    if expected is None:
        with pytest.raises(R.Refused, match="T4.3"):
            check(lab)
    else:
        assert stops(check(lab)) == expected


# ------------------------------------------------------------------------------------------ the planned order of starts (W22)
def started(lab, order, away=()):
    """The eight lines of llm-A in this order of starts, numbered from 1 as on the list."""
    every = [(w, s) for w in C.WORLDS for s in C.SEEDS]
    for n in order:
        w, s = every[n - 1]
        run = lab.run("llm-A", w, (s,), campaign="llm-v1", imported=n in away)
        if n in away:
            lab.file_import(run)


@pytest.mark.parametrize("order, late", [
    ((1, 2, 3, 4, 5, 6, 7, 8), {}), ((1, 3, 2, 4, 5, 6, 7, 8), {3: 2}), ((2, 3, 4, 5, 6, 7, 8), dict.fromkeys(range(2, 9), 1)),
    ((8, 1, 2, 3, 4, 5, 6, 7), {8: 1})])
def test_first_attempts_that_started_out_of_order(tmp_path, order, late):
    swap = {("llm-A", w, s): None for w in C.WORLDS for s in C.SEEDS}
    c = check(C.base(tmp_path, swap=swap, later=lambda lab: started(lab, order)))
    names = [f"llm-A.{w}.{s}.None" for w in C.WORLDS for s in C.SEEDS]
    assert {x["line"]: x["before"] for x in c.out_of_order} == {names[i - 1]: names[j - 1] for i, j in late.items()}
    assert stops(c) == ({4} if 1 not in order else set()), "they stop nothing"


def test_a_retry_is_no_first_attempt_and_an_imported_run_starts_at_the_time_in_its_id(tmp_path):
    def retried(lab):
        run = llm(lab, fails_in=0, how="outage")
        started(lab, range(2, 9))
        lab.retry(run, cause="provider-outage")
        llm(lab)
    swap = {("llm-A", w, s): None for w in C.WORLDS for s in C.SEEDS}
    c = check(C.base(tmp_path / "a", swap=swap, later=retried))
    assert stops(c) == set() and c.out_of_order == []
    c = check(C.base(tmp_path / "b", swap=swap, later=lambda lab: started(lab, (1, 3, 2, 4, 5, 6, 7, 8), away=(3,))))
    row, = c.out_of_order
    assert row["imported"] and row["started"] == R.in_id(row["run"]) and row["line"] == f"llm-A.{W1}.2.None"


def test_the_training_runs_that_were_started(tmp_path):
    """W21: each final seed of ppo, ppo-ref at each of its levels, and sft-small."""
    lab = C.base(tmp_path)
    for arm, seed, more in (("ppo", 100, ""), ("ppo", 100, ""), ("ppo", 101, ""), ("ppo", 7, ""), ("ppo-ref", 200, "s_D=1.0"), ("ppo-ref", 200, "s_D=0.5"),
                            ("sft-small", 0, "")):
        lab.event("run_start", "rl-engineer", {"run_id": f"R-train-{len(lab.events)}", "arm": arm, "kind": "train", "seed": seed, "inputs": [],
                                               "cmd": ["python", "-m", "experiments.train", *more.split()]})
    rows = R.report(check(lab))["training_runs_started"]
    assert [(r["seed"], r["n"]) for r in rows if r["arm"] == "ppo"] == [(100, 2), (101, 1), *((k, 0) for k in range(102, 110))]
    assert [(r["seed"], r["n"], r["cmd"].split()[-1]) for r in rows if r["arm"] == "ppo-ref"] == [(200, 1, "s_D=0.5"), (200, 1, "s_D=1.0")]
    assert [(r["seed"], r["n"]) for r in rows if r["arm"] == "sft-small"] == [(0, 1)] and len(rows) == 13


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
    """12.10 (A6, A7): by pricing regime, and the levels by family-direction."""
    levels = {"s_b down": 3, "s_b up": 3, "s_D down": 3, "s_D up": 3, "d_L up": 6, "f_S down": 3, "f_S up": 3, "s_c down": 3, "s_c up": 3}
    n = R.expected_counts(levels, 10, 24)
    for arm, each in (("naive", 120), ("heuristic", 120), ("pac-A", 120), ("ppo", 1200)):
        assert n["tier1-v1", arm, "free"] == n["tier1-v1", arm, "constrained"] == each
    assert n["tier1-v1", "oracle-list", "free"] == 120 and ("tier1-v1", "oracle-list", "constrained") not in n
    assert n["llm-v1", "llm-A", "free"] == n["shift-v1", "llm-A", "free"] == 24
    assert n["shift-v1", "heuristic", "free"] == 30 * 12 * 10 + 4 * 12 * 5 == 3840 and n["shift-v1", "ppo", "free"] == 38400
    assert n["shift-v1", "ppo-ref", "free"] == 9 * 12 * 10 * 3 == 3240
    cut = R.expected_counts({x: j for x, j in levels.items() if x != "s_b down"}, 10, 24)
    assert (cut["shift-v1", "heuristic", "free"], cut["shift-v1", "ppo-ref", "free"]) == (3480, 2880)
    assert {campaign for campaign, _, _ in R.expected_counts()} == {"tier1-v1"}, "without the two decisions only 7.1's own counts are known"


# ------------------------------------------------------------------------ where the code did less than the text (12.10)
@pytest.mark.parametrize("left_out", [False, True])
@pytest.mark.parametrize("declined", [False, True])
def test_a_failed_episode_whose_retry_met_the_cap_needs_hari_and_the_decision(tmp_path, declined, left_out):
    """A4: 10.3 asks for Hari's note after a budget stop, and 10.5 for 10.4's decision where the episode had already failed once."""
    def play(lab):
        lab.retry(llm(lab, fails_in=0, how="outage"), cause="provider-outage")
        llm(lab, fails_in=0, how="budget")
        if declined:
            lab.decline(3)
    lab, d = C.base(tmp_path, swap={LLM: play}, close=(1,)), None
    if left_out:
        d = lab.decision("The retry is left out (10.4).")
        lab.config["decisions"].append({"id": d, "stop": "10.4", "runs": [], "episode": ep(0, "llm-A"), "outcome": "the episode is missing", "known": False})
    lab.close(3, f"{ep(0, 'llm-A')}:budget-stop{f'+{d}' if d else ''}")
    c = check(lab)
    if declined and left_out:
        assert stops(c) == set() and c.closed[3] is None and c.missing == {key(0, "llm-A"): ("budget-stop", d)}
    else:
        assert stops(c) == {4} and cases(c, 4) == {ep(0, "llm-A")}


@pytest.mark.parametrize("again, expected", [(False, {4, 9}), (True, {1, 4, 9})])
def test_a_run_that_ended_ok_and_whose_folder_is_missing(tmp_path, again, expected):
    """A5: it counts as an attempt at every episode in its command (7.1), so a second run without a note is not the first."""
    def play(lab):
        shutil.rmtree(lab.runs / lab.run("heuristic")["run_id"])
        if again:
            lab.run("heuristic")
    c = check(C.base(tmp_path, swap={FIRST: play}))
    assert [tries(c, key(s)) for s in range(4)] == [1 + again] * 4 and not any(key(s) in c.records for s in range(4))
    assert stops(c) == expected and cases(c, 1) == ({ep(s) for s in range(4)} if again else set())


def test_what_playing_says_is_a_cross_check(tmp_path):
    """A8: result.json names the episode that the run was playing. A difference is listed and stops nothing."""
    def lost(says):
        def play(lab):
            lab.retry(llm(lab, fails_in=0, how="outage", says=says), cause="provider-outage")
            llm(lab)
        return play
    file = C.path_of(W1)
    for name, play, expected in (
            ("same", lost(None), []), ("other", lost(lambda answer: answer["playing"].update(seed=3)), [(f"{file}/3", f"{file}/0")]),
            ("ok", lambda lab: llm(lab, says=lambda answer: answer.update(playing={"world": file, "seed": 0})), [(f"{file}/0", None)]),
            ("without", lambda lab: llm(lab, says=lambda answer: answer.pop("playing")), [])):
        c = check(C.base(tmp_path / name, swap={LLM: play}))
        assert stops(c) == set(), name
        assert [(x["playing"], x["first_without_a_record"]) for x in R.report(c)["playing_differs"]] == expected, name


def test_attempts_are_counted_afresh_by_arm(tmp_path):
    """A11, for an arm whose runs are all stale."""
    every = {ep(s, w=w) for w in C.WORLDS for s in C.SEEDS}
    lab = C.base(tmp_path / "after")
    old = runs_of(lab)
    d = lab.decision("A fault in the simulator; both runs are stale (10.6).")
    lab.config["stale"] = dict.fromkeys(old, d)
    for w in C.WORLDS:
        lab.run("heuristic", w, freezes=REPAIRED)
    lab.close(1, after=d)
    c = check(lab)
    assert stops(c) == set() and c.closed[1] is None and {R.show(k) for k, r in c.records.items() if k[0] == "heuristic" and r["run_id"] not in old} == every

    lab = C.base(tmp_path / "before", close=(3,))
    old = runs_of(lab)
    lab.run("heuristic", freezes=REPAIRED)
    d = lab.decision("The same, filed after the first new run.")
    lab.config["stale"] = dict.fromkeys(old, d)
    lab.run("heuristic", W2, freezes=REPAIRED)
    lab.close(1)
    assert cases(check(lab), 1) == every, "one new run came before the decision, so nothing of this arm is counted afresh"


def test_a_lost_run_is_an_old_one(tmp_path):
    """12.12: it records no freezes, and the configuration has to name it all the same."""
    def remote(lab):
        away = lab.run("heuristic", imported=True, folder=False)
        d = lab.decision("The remote machine was lost with the run's folder.")
        lab.config["lost_remote"].append({k: away[k] for k in ("run_id", "arm", "campaign", "worlds", "cmd")} | {"decision": d})
        lab.retry(away, files="lost")
        lab.config["stale"] = {lab.run("heuristic")["run_id"]: lab.decision("The second run is stale (10.6). Nothing is said of the lost one.")}
        lab.config["named"] = away["run_id"]
    lab = C.base(tmp_path, swap={FIRST: remote})
    lost, d = lab.config.pop("named"), next(iter(lab.config["stale"].values()))
    with pytest.raises(R.Refused, match=f"{lost}.*{d}"):
        check(lab)


def test_an_old_run_is_named_as_stale_or_as_standing(tmp_path):
    """A11: F lost an episode, G played F's episodes again, both in the old simulator, and only G is called stale."""
    lab = C.base(tmp_path / "unnamed", swap={FIRST: again(2)})
    f, g, _ = runs_of(lab)
    d = lab.decision("The second run is stale (10.6). Nothing is said of the first.")
    lab.config["stale"] = {g: d}
    with pytest.raises(R.Refused, match=f"{f}.*{d}"):
        check(lab)
    for cited in (False, True):
        lab = C.base(tmp_path / f"standing, {cited}", swap={FIRST: again(2, note=False)}, close=(3,))
        f, g, _ = runs_of(lab)
        d = lab.decision("The second run is stale (10.6), and the first stands.")
        lab.config |= {"stale": {g: d}, "standing": {f: d}}
        if cited:
            lab.retry({"run_id": f, "arm": "heuristic"})
        lab.run("heuristic", freezes=REPAIRED)
        lab.close(1)
        c = check(lab)
        assert tries(c, key(0)) == 2 and stops(c) == (set() if cited else {1, 4}) and cases(c, 1) == (set() if cited else {ep(0), ep(1), ep(2)})
    unknown = "R-20270301-000000-ffffff"
    for stale, standing, named in (({f: d}, {f: d}, f), ({}, {unknown: d}, unknown), ({unknown: d}, {}, unknown), ({}, {f: "D-0099"}, "D-0099"),
                                   ({f: "D-0099"}, {}, "D-0099")):
        lab.config |= {"stale": stale, "standing": standing}
        with pytest.raises(R.Refused, match=named):
            check(lab)


# ------------------------------------------------------------------------------------------ readings that are now the text
def test_an_attempt_that_stop_1_refuses_is_not_one_of_the_two_failures(tmp_path):
    """Reading 2."""
    lab = C.base(tmp_path, swap={LLM: lambda lab: [llm(lab, fails_in=0, how="outage") for _ in range(2)]})
    assert stops(check(lab)) == {1, 4}
    d = lab.decision("What becomes of the second attempt.")
    for outcome, expected in (("the record is not used", {4}), ("the episode is missing", set())):
        lab.config["decisions"] = [{"id": d, "stop": 1, "runs": [runs_of(lab, "llm-A")[1]], "episode": ep(0, "llm-A"), "outcome": outcome, "known": False}]
        assert stops(check(lab)) == expected


def test_a_pair_on_the_list_for_no_training_seed_at_all(tmp_path):
    """Reading 3: stop 12 asks about every pair of the list, whichever arm plays it."""
    def without(lab):
        for w in C.WORLDS:
            for k in C.PPO:
                lab.line(1, "ppo", w, C.SEEDS[1:] if w == W2 else C.SEEDS, campaign="tier1-v1", tseed=k)
        C.lists(lab, ppo=())
    c = check(C.base(tmp_path, listed=without, swap={(k, W2): lambda lab, k=k: lab.run("ppo", W2, C.SEEDS[1:], tseed=k) for k in C.PPO}))
    assert stops(c) == {12} and cases(c, 12) == {f"ppo/{W2}/0/-"}


def test_broke_is_an_episode_at_which_the_cited_run_failed(tmp_path):
    """Reading 4: the run failed in episode 1, and the note says 0, which it had finished."""
    def play(lab):
        lab.retry(lab.run("heuristic", fails_in=1, how="crash"), "REPLAY 9.4", f"all-but:{W1}/0/-", "programming-error", broke=f"{W1}/0/-")
        lab.run("heuristic", seeds=(1, 2, 3))
    c = check(C.base(tmp_path, swap={FIRST: play}))
    assert cases(c, 1) == {ep(1)}


@pytest.mark.parametrize("fault", [None, "without", "unknown", "later"])
def test_a_later_closing_note_names_the_decision_that_it_follows(tmp_path, fault):
    """Reading 5: `| after=D-nnnn`, filed before that note."""
    lab = C.base(tmp_path)
    assert check(lab).closed == {1: None, 3: None}
    after = {"without": None, "unknown": "D-0099", "later": f"D-{sum(e['type'] == 'decision' for e in lab.events) + 1:04d}"}.get(fault, "")
    lab.close(1, after=lab.decision("The first note's words are corrected.") if fault is None else after)
    if fault == "later":
        assert lab.decision("Filed after the note that names it.") == after
    c = check(lab)
    assert bool(c.closed[1]) == bool(fault) and c.closed[3] is None and stops(c) == set()


def test_an_episode_that_was_never_played_needs_a_run_that_the_guard_stopped(tmp_path):
    """Reading 6: Hari's note excuses it only after a budget stop, or where the runner's record shows that the guard refused a start."""
    never = ",".join(f"{ep(s, 'pto', w)}:not-run" for w in C.WORLDS for s in C.SEEDS)
    c = check(C.base(tmp_path / "a", swap={("pto", w): None for w in C.WORLDS}, later=lambda lab: lab.decline(1), excused={1: never}))
    assert stops(c) == {4} and len(cases(c, 4)) == 8
    keys = [(w, s) for w in C.WORLDS for s in C.SEEDS]
    causes = ",".join(f"{ep(s, 'llm-A', w)}:{'not-run' if i else 'budget-stop'}" for i, (w, s) in enumerate(keys))
    c = check(C.base(tmp_path / "b", swap={("llm-A", *k): None for k in keys} | {LLM: lambda lab: llm(lab, fails_in=0, how="budget")},
                     later=lambda lab: lab.decline(3), excused={3: causes}))
    assert stops(c) == set() and c.closed[3] is None and len(c.missing) == 8


# -------------------------------------------------------------------- official runs outside the test and shift worlds (X8)
DEV = {"campaign": "dev-v1", "declared": "dev", "family": "dev", "path": "worlds/open/dev/S3-100-1.json"}


def not_inputs(checked):
    used = {r["run_id"] for r in checked.records.values()}
    return [r["why"] for r in R.other_runs(checked, used, used) if r["campaign"] in ("dev-v1", "pilot-v1")]


def test_an_official_run_on_a_dev_world_belongs_to_no_block(tmp_path):
    """Neither 7.1's key nor its stops apply to it. A second look is reported and never used."""
    def twice(lab):
        lab.run("heuristic", "S3-100-1", freezes={}, **DEV)
        cmd = ["env", "HARNESS_SEED=1", *C.Lab.command("heuristic", [DEV["path"]], C.SEEDS, "dev-v1")]
        lab.run("heuristic", "S3-100-1", freezes={}, cmd=cmd, **DEV)
    c = check(C.base(tmp_path / "twice", later=twice))
    assert stops(c) == set() and {s["stop"] for s in c.listed} == {4} and c.extra == [] and c.closed == {1: None, 3: None}
    first, second = not_inputs(c)
    assert "belongs to no block" in first and "second look" not in first and "HARNESS_" not in first
    assert "belongs to no block" in second and "a second look at 4 of its episodes" in second and "HARNESS_" in second

    c = check(C.base(tmp_path / "two versions", later=lambda lab: [lab.run("heuristic", "S3-100-1", freezes={"arm:heuristic": tree}, **DEV)
                                                                   for tree in ("tree-heuristic", "tree-repaired")]))
    assert stops(c) == set() and len(not_inputs(c)) == 2 and not any("second look" in why for why in not_inputs(c))
    c = check(C.base(tmp_path / "sealed", later=lambda lab: lab.run("heuristic", "S3-100-1", **DEV | {"family": "test"})))
    assert stops(c) == {9, "family"}, "declared dev, and what it loaded is a test world"


@pytest.mark.parametrize("change, expected", [
    ({"declared": "test"}, {9}), ({"path": C.path_of("S3-100-1")}, {9}), ({"world": W1, "path": "worlds/open/dev/S1-100-1.json"}, {1, 9}), ({}, set())],
    ids=["its entry in the ledger", "its command", "the list", "nothing"])
def test_on_which_worlds_a_run_without_a_record_is(tmp_path, change, expected):
    """12.12: each of the three ways alone puts an official run that left no record under the stops."""
    c = check(C.base(tmp_path, later=lambda lab: lab.run("heuristic", fails_in=0, **{"world": "S3-100-1"} | DEV | change)))
    assert stops(c) == expected and cases(c, 1) == ({ep(0)} if 1 in expected else set())
    assert len(not_inputs(c)) == 1 and ("belongs to no block" in not_inputs(c)[0]) == (not expected)


def test_the_same_episodes_in_two_campaigns_are_no_second_look(tmp_path):
    """12.12: X8 counts by campaign."""
    c = check(C.base(tmp_path, later=lambda lab: [lab.run("heuristic", "S3-100-1", **DEV | {"campaign": x}) for x in ("dev-v1", "pilot-v1")]))
    assert stops(c) == set() and len(not_inputs(c)) == 2 and not any("second look" in why for why in not_inputs(c))


def test_the_runs_that_7_8s_records_are_made_from(tmp_path):
    """A9: official, tuning or dev runs that ended ok, and no second look among the official ones."""
    lab = C.Lab(tmp_path)
    official, tune, dev, second = (lab.run("heuristic", "S3-100-1", kind=kind, **DEV)["run_id"] for kind in ("official", "tune", "dev", "official"))
    lost = lab.run("heuristic", "S3-100-1", fails_in=2, **DEV)["run_id"]
    smoke = lab.run("heuristic", "S3-100-1", kind="smoke", **DEV)["run_id"]  # 12.12
    lab.save()
    for run in (official, tune, dev):
        assert [r["eval_seed"] for r in R.dev_records(lab.ledger, lab.runs, [run], constructed=True)] == [0, 1, 2, 3]
    for run, why in ((second, "second look"), (lost, "ended ok"), (smoke, "no official, tuning or dev run")):
        with pytest.raises(R.Refused, match=f"{run}.*{why}"):
            R.dev_records(lab.ledger, lab.runs, [run], constructed=True)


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
