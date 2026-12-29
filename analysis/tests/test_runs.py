"""What comes from the ledger and not from an episode: the attempts of an arm's tuning loop, the training runs and the retries. The answers are in sections 6
and 15 of docs/review_responses/T3.7d-expected.md, written before this file and before the code."""
import datetime as dt
from types import SimpleNamespace

import constructed as C
import pytest
from campaigns import ATTEMPT_0, DEV, PAIRS, as_a_run, ended, on_dev, trained, tuned
from test_inputs import found, of, waits

from analysis import confirm as A
from analysis import describe as D
from analysis import records as R

W1, W2 = C.WORLDS
OTHER = "b" * 64
SECOND = "attempts that only the second keep condition refused"
UNNAMED = "the configuration names no run as its attempt 0 (4.2)"


@pytest.fixture
def lab(tmp_path):
    """The lists of blocks 1 to 3, of which nothing was played."""
    lab = C.Lab(tmp_path)
    C.lists(lab)
    return lab


def loaded(lab):
    return SimpleNamespace(log=R.load(lab.ledger, lab.runs, lab.save(), constructed=True))


# ------------------------------------------------------------------------------------------------- 6. the tuning attempts
def loop(lab, first="tune", files=(ATTEMPT_0, ATTEMPT_0), **more):
    """Three runs of heuristic: attempt 0 and two more, of which the last failed. The harness booked 0, 0 and 1.25 USD."""
    d = lab.decision(f"Attempt 0 of heuristic is the file with the sha256 {ATTEMPT_0}.")
    runs = [tuned(lab, kind=first, files=files, **more), tuned(lab), tuned(lab, fails_in=1, cost=1.25)]
    lab.config["attempts"] = {"heuristic": {"decision": d, "hash": ATTEMPT_0, "attempt_0": runs[:1], "stale": {}, "no_attempt": {}}}
    return runs


def attempts(lab, arm="heuristic"):
    row, = of(found(D.from_ledger, loaded(lab)), "attempts", arm=arm)
    return row


ROW = {"arm": "heuristic", "budget": 30, "attempt_0": 1, "attempts": 2, "failed": 1, "unused": 28, "stale": 0, "no_attempt": 0, "cost_usd": "1.25",
       "counted": "from the ledger", "store-days": "not on record", "tokens": "", SECOND: "not on record"}


@pytest.mark.parametrize("first", ["tune", "dev"])
def test_the_attempts_of_a_loop(lab, first):
    loop(lab, first)
    assert attempts(lab) == ROW
    assert waits(found(D.from_ledger, loaded(lab))) == {f"the attempts of {arm}": UNNAMED for arm in ("pto", "ppo", "pac-A", "llm-A")}


def test_a_run_of_the_loop_that_is_no_attempt(lab):
    loop(lab)
    fit = tuned(lab, cost=0.5)
    assert attempts(lab) == ROW | {"attempts": 3, "unused": 27, "cost_usd": "1.75"}, "nothing names it"
    lab.config["attempts"]["heuristic"]["no_attempt"] = {fit: lab.decision("It is one of the three fits behind the fitting noise.")}
    assert attempts(lab) == ROW | {"no_attempt": 1, "cost_usd": "1.75"}
    lab.config["attempts"]["heuristic"]["no_attempt"] = {fit: "D-9999"}
    with pytest.raises(R.Refused, match="D-9999"):
        attempts(lab)


def test_a_dev_run_that_nothing_names_is_no_attempt(lab):
    loop(lab)
    tuned(lab, kind="dev", cost=0.5)
    assert attempts(lab) == ROW


def test_an_entry_without_attempt_0(lab):
    loop(lab)
    lab.config["attempts"]["heuristic"]["attempt_0"] = []
    assert waits(found(D.from_ledger, loaded(lab)))["the attempts of heuristic"] == UNNAMED


def test_a_stale_attempt(lab):
    _, second, _ = loop(lab)
    lab.config["attempts"]["heuristic"]["stale"] = {second: lab.decision("The simulator had a fault (10.6).")}
    assert attempts(lab) == ROW | {"attempts": 1, "unused": 29, "stale": 1}


def test_what_the_harness_booked_later_for_a_run(lab):
    """A spend entry names the run, whoever filed it, and one that names none is of no arm."""
    zero, *_ = loop(lab)
    for run, usd in ((zero, 0.25), (zero, 0.5), (None, 7.0), ("R-unknown", 9.0)):
        lab.event("spend", "lead", {"kind": "gpu", "usd": usd, "note": "", "run": run})
    assert attempts(lab)["cost_usd"] == "2.00"


def test_more_attempts_than_the_budget_has(lab, monkeypatch):
    loop(lab)
    monkeypatch.setitem(D.BUDGET, "heuristic", 1)
    assert attempts(lab)["unused"] == "1 over the budget"


def test_an_arm_without_a_loop(lab):
    assert attempts(lab, "naive") == ROW | {"arm": "naive", "budget": 0, "attempt_0": 0, "attempts": 0, "failed": 0, "unused": 0, "cost_usd": "0.00", "store-days": "", SECOND: ""}
    tuned(lab, "naive")
    assert attempts(lab, "naive")["unused"] == "1 over the budget"


def test_the_budgets_are_those_of_the_plan():
    assert D.BUDGET == {**dict.fromkeys(("heuristic", "pto", "ppo", "pac-A", "pac-B"), 30), **dict.fromkeys(("llm-A", "llm-B", "llm-C", "sft-small"), 8)}


def test_an_arm_of_the_fine_tuning_tier_has_no_attempt_0(tmp_path):
    lab = C.Lab(tmp_path)
    for arm in ("sft-small", "sft-base"):
        lab.line(6, arm, W1, (0,), campaign="sft-v1", cap=5.0)
    C.lists(lab)
    lab.write_list(6)
    for _ in range(3):
        tuned(lab, "sft-small")
    row = attempts(lab, "sft-small")
    assert [row[x] for x in ("budget", "attempt_0", "attempts", "unused", "tokens")] == [8, 0, 3, 5, "not on record"]
    assert attempts(lab, "sft-base")["budget"] == 0


def test_what_a_decision_records(lab):
    loop(lab)
    d = lab.decision("The budgets of heuristic (T3.6).")
    lab.config["recorded"] = {"heuristic": {"store-days": d, SECOND: d}}
    assert attempts(lab) == ROW | {"store-days": f"recorded in {d}", SECOND: f"recorded in {d}"}
    lab.config["recorded"]["heuristic"][SECOND] = "D-9999"
    with pytest.raises(R.Refused, match="D-9999"):
        attempts(lab)


def test_the_tokens_of_an_arm_whose_loop_calls_a_model(lab):
    d = lab.decision(f"Attempt 0 of pac-A is the file with the sha256 {ATTEMPT_0}, and the loop's tokens are here.")
    lab.config["attempts"] = {"pac-A": {"decision": d, "hash": ATTEMPT_0, "attempt_0": [tuned(lab, "pac-A", files=[ATTEMPT_0] * 2)]}}
    assert attempts(lab, "pac-A")["tokens"] == "not on record"
    lab.config["recorded"] = {"pac-A": {"tokens": d}}
    assert attempts(lab, "pac-A")["tokens"] == f"recorded in {d}"


@pytest.mark.parametrize("files", [(OTHER, OTHER), (ATTEMPT_0, OTHER)])
def test_attempt_0_with_another_file(lab, files):
    zero, *_ = loop(lab, files=files)
    with pytest.raises(R.Refused, match=f"{zero} .*does not show the hash"):
        attempts(lab)


def test_a_hash_that_no_decision_held_before(lab):
    early = lab.decision("It holds no hash.")
    zero, *_ = loop(lab)
    own = lab.config["attempts"]["heuristic"]
    late = lab.decision(f"Attempt 0 of heuristic is the file with the sha256 {ATTEMPT_0}.")
    for d in (early, late):
        own["decision"] = d
        with pytest.raises(R.Refused, match=f"{d} .*{zero}"):
            attempts(lab)
    lab.config["attempts"]["heuristic"] = own | {"hash": ""}
    with pytest.raises(R.Refused, match="no hash"):
        attempts(lab)


def test_the_hash_stands_in_the_title_of_the_decision(lab):
    d = lab.decision("The arm as first written.", title=f"Attempt 0 of heuristic is {ATTEMPT_0}")
    lab.config["attempts"] = {"heuristic": {"decision": d, "hash": ATTEMPT_0, "attempt_0": [tuned(lab, files=[ATTEMPT_0] * 2)]}}
    assert attempts(lab)["attempts"] == 0


@pytest.mark.parametrize("arm, more", [("ppo", {"config_sha": ATTEMPT_0}), ("llm-A", {"says": lambda answer: answer.update(prompt_file_sha256=ATTEMPT_0)}), ("ppo", {})])
def test_what_shows_the_hash_where_no_process_wrote_it_down(lab, arm, more):
    d = lab.decision(f"Attempt 0 of {arm} is the file with the sha256 {ATTEMPT_0}.")
    lab.config["attempts"] = {arm: {"decision": d, "hash": ATTEMPT_0, "attempt_0": [tuned(lab, arm, **more)]}}
    if more:
        assert attempts(lab, arm)["attempt_0"] == 1
    else:
        with pytest.raises(R.Refused, match="does not show the hash"):
            attempts(lab, arm)


def test_an_empty_file_of_attempt_0_shows_no_hash(lab):
    zero, *_ = loop(lab)
    file = lab.runs / zero / "arm_process.jsonl"
    file.write_text("")
    next(e["data"] for e in lab.events if e["type"] == "run_end" and e["data"]["run_id"] == zero)["files"][file.name] = {"sha": R.sha(file), "bytes": 0}
    with pytest.raises(R.Refused, match=f"{zero} .*does not show the hash"):
        attempts(lab)


def test_a_file_of_attempt_0_that_is_not_the_one_in_the_ledger(lab):
    zero, *_ = loop(lab)
    (lab.runs / zero / "arm_process.jsonl").write_text(f'{{"constructed": true, "files": {{"x": "{ATTEMPT_0}"}}}}\n')
    with pytest.raises(R.Refused, match=f"{zero}: 1 files differ"):
        attempts(lab)


def test_a_run_that_the_configuration_names_wrongly(lab):
    _, second, _ = loop(lab)
    own, d = lab.config["attempts"]["heuristic"], lab.decision("It is no attempt.")
    for wrong in ({second: d, "R-unknown": d}, {tuned(lab, "pto"): d}, {own["attempt_0"][0]: d}):
        own["no_attempt"] = wrong
        with pytest.raises(R.Refused, match=f"`attempts` names {[*wrong][-1]} for heuristic"):
            attempts(lab)


# --------------------------------------------------------------------------------------------------- 15. the training runs
FAULT = "The simulator had a fault (10.6)."


def first_was(run, stale=None):
    """What a second look says of the run that completed first (event 3760)."""
    return f"{run} completed first" + (f" and was made stale only afterwards ({stale})" if stale else "")


def training(lab):
    """[(status, the mark of a second look)], in the order of the starts."""
    return [(r["status"], r["second_look"]) for r in R.training_runs(loaded(lab).log)]


@pytest.mark.parametrize("first, second, again", [
    ({"exit": 1}, {}, False), ({"exit": None}, {}, False), ({}, {}, True), ({}, {"config": "2" * 64}, False), ({}, {"days": 2_000_000}, False), ({}, {"seed": 104}, False),
    ({}, {"tree": "tree-repaired"}, False), ({}, {"campaign": "train-v2"}, False), ({"days": None}, {"days": None}, True), ({}, {"exit": 1}, False),
    ({}, {"arm": "ppo-ref"}, False)],
    ids=["exit 1", "no end", "both completed", "two configurations", "other store-days", "two seeds", "two freezes", "two campaigns", "no store-days", "the second failed",
         "two arms"])
def test_a_second_training_run(lab, first, second, again):
    one, _ = trained(lab, **first), trained(lab, **second)
    status = {0: "ok", 1: "failed", None: "no end"}
    assert training(lab) == [(status[first.get("exit", 0)], ""), (status[second.get("exit", 0)], first_was(one) if again else "")]


def test_two_failed_starts_before_the_one_that_completed(lab):
    for code in (1, 1, 0):
        trained(lab, exit=code)
    assert training(lab) == [("failed", ""), ("failed", ""), ("ok", "")]


def test_a_row_of_the_table(lab):
    one, two = trained(lab), trained(lab, days=None)
    row = {"run_id": one, "arm": "ppo", "campaign": "train-v1", "training_seed": 103, "status": "ok", "code": "tree-ppo", "config": "1" * 64, "store_days": 1_000_000,
           "second_look": "", "decision": "", "stale": ""}
    assert R.training_runs(loaded(lab).log) == [row, row | {"run_id": two, "store_days": "not on file"}]
    failed = trained(lab, exit=1)
    assert R.training_runs(loaded(lab).log)[-1] == row | {"run_id": failed, "status": "failed", "store_days": ""}


def test_the_one_that_completed_first(lab):
    one = trained(lab, exit=None)
    two = trained(lab)
    ended(lab, one)
    assert training(lab) == [("ok", first_was(two)), ("ok", "")]


def test_two_ends_within_one_second(lab):
    """The ledger's clock counts seconds. Its order says which of the two came first."""
    one, two = trained(lab, exit=None), trained(lab, exit=None)
    now = lab.now
    for run in (two, one):
        lab.now = now
        ended(lab, run)
    assert len({e["ts"] for e in lab.events[-2:]}) == 1 and training(lab) == [("ok", first_was(two)), ("ok", "")]


@pytest.mark.parametrize("minutes, first", [(0, "the other machine"), (90, "this one")])
def test_a_run_that_was_made_elsewhere(lab, minutes, first):
    """It is imported after the end of the one that ran here, whichever of the two ended first."""
    began = lab.now + dt.timedelta(minutes=minutes)
    here = trained(lab)
    away = trained(lab, began=began)
    looks = {r["run_id"]: r["second_look"] for r in R.training_runs(loaded(lab).log)}
    assert looks == ({here: first_was(away), away: ""} if first == "the other machine" else {here: "", away: first_was(here)})


def test_a_stale_run_is_no_look_for_one_that_started_after_that_decision(lab):
    one = trained(lab)
    lab.config["stale"] = {one: lab.decision(FAULT)}
    two, three = trained(lab), trained(lab)
    assert [(r["run_id"], r["second_look"], r["stale"]) for r in R.training_runs(loaded(lab).log)] == [
        (one, "", lab.config["stale"][one]), (two, "", ""), (three, first_was(two), "")]


def test_a_stale_run_is_still_a_look_for_one_that_had_started_before(lab):
    """Event 3760: nobody can train twice, see both and then take the mark away."""
    one, two = trained(lab), trained(lab)
    d = lab.decision(FAULT)
    lab.config["stale"] = {one: d}
    assert training(lab) == [("ok", ""), ("ok", first_was(one, d))]
    trained(lab)
    assert training(lab) == [("ok", ""), ("ok", first_was(one, d)), ("ok", first_was(two))]


def test_a_run_made_elsewhere_follows_that_decision_only_on_both_clocks(lab):
    one, began = trained(lab), lab.now + dt.timedelta(minutes=1)
    lab.now += dt.timedelta(hours=1)
    d = lab.decision(FAULT)
    trained(lab, began=began)
    lab.config["stale"] = {one: d}
    assert training(lab) == [("ok", ""), ("ok", first_was(one, d))]


def test_a_second_look_that_is_stale_itself(lab):
    one, two = trained(lab), trained(lab)
    lab.config["stale"] = {two: lab.decision(FAULT)}
    assert [(r["second_look"], r["stale"]) for r in R.training_runs(loaded(lab).log)] == [("", ""), (first_was(one), lab.config["stale"][two])]


@pytest.mark.parametrize("hours, stops", [(0, set()), (5, {1, 4})], ids=["imported after the note", "by its clock it ended after the note"])
def test_a_note_that_cites_a_failed_run_from_another_machine(tmp_path, hours, stops):
    """7.1: such a run ended at the time in its run ID plus its seconds, whenever it was imported."""
    def play(lab):
        now = lab.now
        lab.now += dt.timedelta(hours=hours)
        away = lab.run("heuristic", W1, imported=True, fails_in=1)
        lab.now = now + dt.timedelta(minutes=2)
        steps = [lambda: lab.retry(away), lambda: lab.file_import(away)]
        for step in reversed(steps) if hours else steps:
            step()
        lab.now += dt.timedelta(hours=hours + 1)
        lab.run("heuristic", W1)
    c = R.check(loaded(C.base(tmp_path, swap={("heuristic", W1): play})).log, (1, 3))
    note, = c.notes
    assert {s["stop"] for s in c.open} == stops and bool(note.serves) == (not stops)
    assert not stops or note.why_not == "the run it cites had not failed when it was filed"


@pytest.mark.parametrize("decided", ["never", "between the two", "after both"])
def test_a_second_look_on_a_development_world(tmp_path, decided):
    """D42: the same rule and the same mark as for a training run."""
    made = []

    def play(lab):
        for step in ("the first", "between the two", "the second", "after both"):
            if step.startswith("the "):
                made.extend(r["run_id"] for r in on_dev(lab, "pto", "dev-v1", worlds=DEV[:1]))
            elif step == decided:
                lab.config["stale"] = {made[0]: lab.decision(FAULT)}
    lab = C.base(tmp_path, later=play)
    found = {r["run_id"]: r["why"] for r in R.other_runs(R.check(loaded(lab).log, (1, 3)), set(), [])}
    one, two = (found[x].partition("; ")[2] for x in made)
    looked = f"a second look at 2 of its episodes: {first_was(made[0], lab.config['stale'].get(made[0]))}"
    assert (one, two) == ("", "" if decided == "between the two" else looked)


def test_two_arms_with_one_version_on_a_development_world(tmp_path):
    """7.1 counts by arm, version and pair."""
    made = []

    def play(lab):
        for arm in ("heuristic", "pto"):
            made.extend(r["run_id"] for r in on_dev(lab, arm, "dev-v1", worlds=DEV[:1], freeze="tree-of-both"))
    found = {r["run_id"]: r["why"] for r in R.other_runs(R.check(loaded(C.base(tmp_path, later=play)).log, (1, 3)), set(), [])}
    assert len(made) == 2 and [found[x].partition("; ")[2] for x in made] == ["", ""]


def test_what_7_8s_run_may_read(tmp_path):
    """The same rule for an input of mode `sensitivity`, whose configuration names the stale runs too."""
    lab = C.Lab(tmp_path)

    def read(run, stale):
        lab.save()
        return len(R.dev_records(lab.ledger, lab.runs, [run], constructed=True, stale=stale))
    one, two = (on_dev(lab, "pto", "dev-v1", worlds=DEV[:1])[0]["run_id"] for _ in range(2))
    d = lab.decision(FAULT)
    three = on_dev(lab, "pto", "dev-v1", worlds=DEV[:1])[0]["run_id"]
    assert read(one, {}) == 2 and read(three, {one: d, two: d}) == 2, "played anew after the decision"
    for run, stale, why in ((two, {}, "is a second look at 2 episodes"), (two, {one: d}, "is a second look at 2 episodes"), (three, {one: d}, "is a second look at 2 episodes"),
                            (one, {one: d}, f"is an input, and is stale by {d}")):
        with pytest.raises(R.Refused, match=f"{run} {why}"):
            read(run, stale)


def on_a_curve(lab, checkpoints=range(1, 21), tseed=103, arm="ppo"):
    """Section 13 of docs/review_responses/T3.7f-expected.md: one official run whose record has a line for each of these checkpoints and each of two pairs."""
    def each(records, skus):
        records[:] = [r | ({"checkpoint": k} if k else {}) for k in checkpoints for r in records]
    lab.moved |= {DEV[0]: dict(C.PLAIN)}
    return lab.run(arm, DEV[0], (1000, 1001), campaign="train-v1", declared="train", family="dev", tseed=tseed, path=f"worlds/open/dev/{DEV[0]}.json",
                   freezes={f"arm:{arm}": f"tree-{arm}"}, change=each)["run_id"]


def read_back(lab, *runs):
    lab.save()
    return len(R.dev_records(lab.ledger, lab.runs, list(runs), constructed=True))


def test_a_training_with_twenty_checkpoints_is_no_second_look_at_itself(tmp_path):
    lab = C.Lab(tmp_path)
    assert read_back(lab, on_a_curve(lab), on_a_curve(lab, tseed=104)) == 80


@pytest.mark.parametrize("first, second", [(range(1, 21), range(1, 21)), ((None,), (None,)), (range(1, 21), (None,))])
def test_two_runs_of_ppo_on_the_same_pairs_are_a_second_look(tmp_path, first, second):
    """Two trainings, two evaluations, and an evaluation after a training. The number is that of the pairs."""
    lab = C.Lab(tmp_path)
    one, two = on_a_curve(lab, first), on_a_curve(lab, second)
    assert read_back(lab, one) == 2 * len(first)
    with pytest.raises(R.Refused, match=f"{two} is a second look at 2 episodes"):
        read_back(lab, two)


@pytest.mark.parametrize("arm, checkpoints", [("pto", (None, None)), ("ppo", (1, 2, 2))])
def test_a_run_with_two_records_of_one_episode_is_still_refused(tmp_path, arm, checkpoints):
    lab = C.Lab(tmp_path)
    run = on_a_curve(lab, checkpoints, tseed=103 if arm == "ppo" else None, arm=arm)
    with pytest.raises(R.Refused, match=f"{run} has more than one record of an episode"):
        read_back(lab, run)


def test_7_8_takes_no_training_for_an_evaluation(tmp_path):
    """dev_records() lets a training through, and 7.8 needs one episode of each pair."""
    lab = C.Lab(tmp_path)
    run = on_a_curve(lab)
    lab.save()
    rows = R.dev_records(lab.ledger, lab.runs, [run], constructed=True)
    with pytest.raises(R.Refused, match="was played twice in the runs given"):
        A.sensitivity_records(rows, ["H2"], {})


def test_the_program_reads_the_stale_runs_in_that_mode_too(tmp_path, monkeypatch):
    lab = C.Lab(tmp_path)
    one = on_dev(lab, "pto", "dev-v1", worlds=DEV[:1])[0]["run_id"]
    lab.config["stale"] = {one: lab.decision(FAULT)}
    with pytest.raises(R.Refused, match=f"{one} is an input, and is stale"):
        A.main(["sensitivity", *as_a_run(lab, monkeypatch, tmp_path / "out", [one]), "--families", "H2"], constructed=True)


def test_only_training_campaigns_have_training_runs(lab):
    trained(lab, campaign="dev-v1")
    trained(lab, campaign=None)
    assert training(lab) == []


def without_a_freeze(lab, *codes):
    """Completed training runs without a freeze, each after a decision that holds the hash of its code, or without one if that is None."""
    runs, lab.config["training_runs"] = [], {}
    for code in codes:
        d = code and lab.decision(f"The code of ppo has the hash {code} (T3.6).")
        runs.append(trained(lab, tree=None))
        if code:
            lab.config["training_runs"][runs[-1]] = {"code": code, "decision": d}
    return runs


def test_the_code_of_a_run_without_a_freeze(lab):
    without_a_freeze(lab, "c" * 40, "d" * 40)
    assert training(lab) == [("ok", ""), ("ok", "")]
    assert [r["code"] for r in R.training_runs(loaded(lab).log)] == ["c" * 40, "d" * 40]


def test_one_code_twice(lab):
    one, _ = without_a_freeze(lab, "c" * 40, "c" * 40)
    assert training(lab) == [("ok", ""), ("ok", first_was(one))]


def test_a_code_that_is_not_on_file(lab):
    one, two = without_a_freeze(lab, None, None)
    d = lab.config["training_runs"][two] = {"code": None, "decision": lab.decision("The fault in the code, and its commit (4.3).")}
    rows = R.training_runs(loaded(lab).log)
    assert [(r["code"], r["second_look"], r["decision"]) for r in rows] == [("code hash not on file", "", ""), ("code hash not on file", first_was(one), d["decision"])]


def test_a_code_that_its_decision_does_not_hold(lab):
    one, two = without_a_freeze(lab, "c" * 40, "d" * 40)
    named, late = lab.config["training_runs"], lab.decision(f"The code of ppo has the hash {'c' * 40}.")
    for run, d in ((two, named[one]["decision"]), (one, late)):  # an earlier decision that holds another hash, and one that was filed too late
        lab.config["training_runs"] = named | {run: named[run] | {"decision": d}}
        with pytest.raises(R.Refused, match=f"{d} .*{run}"):
            training(lab)


def test_a_name_that_is_no_training_run(lab):
    lab.config["training_runs"] = {trained(lab, campaign="dev-v1"): {"code": None, "decision": lab.decision("It is no training run.")}}
    with pytest.raises(R.Refused, match="no official training run"):
        training(lab)


def test_the_tables_that_show_it(tmp_path):
    """The mark stands in the table of runs that are no input, and the older count of starts stays."""
    made = []
    lab = C.base(tmp_path, later=lambda lab: made.extend([trained(lab, exit=1), trained(lab), trained(lab, tree=None), trained(lab, tree=None)]))
    lab.config["training_runs"] = {made[3]: {"code": None, "decision": lab.decision("The second campaign.")}}
    c = R.check(loaded(lab).log, (1, 3))
    why = {r["run_id"]: r["why"] for r in R.other_runs(c, set(), []) if r["run_id"] in made}
    outside = "it is on no test or shift world, so it belongs to no block (7.1)"
    decided = lab.config["training_runs"][made[3]]["decision"]
    assert [why[x] for x in made] == [outside] * 3 + [
        f"{outside}; a second look at training seed 103: {made[2]} completed first (code hash not on file; {decided})"]
    said = R.report(c)
    assert said["training_runs"] == R.training_runs(c.log) and next(r["n"] for r in said["training_runs_started"] if r["seed"] == 103) == 4


# --------------------------------------------------------------------------------------------------------- 15. the retries
SIGNAL = "experiments.evaluate.InfrastructureFailure: the arm's process ended early, by signal 11, which the runner did not send (protocol 10.4)"


def lost(lab, arm, world, seeds, *, exit=1, log="", cause=None, **more):
    """A run that failed in its first episode, with the exit and the last lines of its log as the harness has them, and `cause` as the runner writes it."""
    campaign = "llm-v1" if arm == "llm-A" else "tier1-v1"
    run = lab.run(arm, world, seeds, campaign=campaign, fails_in=0, says=lambda answer: answer.update(infrastructure_failure={"cause": cause}) if cause else None, **more)
    if more.get("ended", True):
        file, end = lab.runs / run["run_id"] / "stdout.log", lab.events[-1]["data"]
        file.write_text(f"it starts\n{log}\n")
        end["exit"], end["files"]["stdout.log"] = exit, {"sha": R.sha(file), "bytes": file.stat().st_size}
    return run


CASES = [  # how the run failed, the note's cause, and what the table calls it
    ({"cause": "provider outage (protocol 10.4)"}, "provider-outage", "an outage"), (
        {"cause": "served-mismatch"}, "served-mismatch", "a served-model mismatch"),
    ({"exit": 137}, "out-of-memory", "a signal (9)"), ({"exit": 139}, "machine-lost", "a signal (11)"), ({"exit": -9}, "machine-lost", "a signal (9)"),
    ({"log": SIGNAL}, "machine-lost", "a signal (11)"),
    ({"log": f"{SIGNAL}\nOSError: no space left on the device"}, "disk", "other"), ({"ended": False, "folder": False}, "machine-lost", "no end on record")]


@pytest.mark.parametrize("word", ["served-mismatch", "served-model mismatch (protocol 9.4, 10.4)"], ids=["7.1's word", "the runner's words before T4.2e"])
def test_a_reply_under_another_name_has_one_label(lab, word):
    """Event 4711: result.json says it as 7.1's note does. Runs that ended before the runner changed keep their label."""
    run = lost(lab, "llm-A", W1, (0,), cause=word)
    lab.retry(run, cause="served-mismatch")
    lab.run("llm-A", W1, (0,), campaign="llm-v1")
    row, = R.retries(R.check(loaded(lab).log, (1, 3)))
    assert row["after"] == "a served-model mismatch"


def test_the_retries_by_what_the_failed_run_shows(tmp_path):
    def again(arm, world, seeds, how, cause):
        def play(lab):
            run = lost(lab, arm, world, seeds, **how)
            lab.retry(run, cause=cause, files="lost" if how.get("ended") is False else "ledger")
            lab.run(arm, world, seeds, campaign="llm-v1" if arm == "llm-A" else "tier1-v1")
        return play

    def stopped(lab):
        """What is played again after a programming error is no retry."""
        run = lab.run("pto", W1, fails_in=1, how="crash")
        lab.retry(run, "REPLAY 9.4", f"all-but:{W1}/1/-", "programming-error", broke=f"{W1}/1/-")
        lab.run("pto", W1, (0, 2, 3))
    swap = {("llm-A", w, s): again("llm-A", w, (s,), how, cause) for (w, s), (how, cause, _) in zip(PAIRS, CASES, strict=True)}
    swap |= {("heuristic", W2): again("heuristic", W2, C.SEEDS, {"exit": 137}, "machine-lost"), ("pto", W1): stopped}
    c = R.check(loaded(C.base(tmp_path, swap=swap)).log, (1, 3))
    expected = [("heuristic", "a signal (9)", 1, {"machine-lost": 1}), ("llm-A", "a served-model mismatch", 1, {"served-mismatch": 1}),
                ("llm-A", "a signal (11)", 2, {"machine-lost": 2}), ("llm-A", "a signal (9)", 2, {"machine-lost": 1, "out-of-memory": 1}),
                ("llm-A", "an outage", 1, {"provider-outage": 1}), ("llm-A", "no end on record", 1, {"machine-lost": 1}), ("llm-A", "other", 1, {"disk": 1})]
    assert [(r["arm"], r["after"], r["retries"], r["causes"]) for r in R.retries(c)] == expected and R.report(c)["retries"] == R.retries(c)
    assert len(c.notes) == 10, "with pto's replay"


@pytest.mark.parametrize("code, after", [(-9, "a signal (9)"), (1, "other"), (2, "other"), (128, "other"), (129, "a signal (1)"), (143, "a signal (15)"), (192, "a signal (64)"),
                                         (193, "other"), (255, "other")])
def test_which_exit_codes_are_signals(tmp_path, code, after):
    assert R.shows(SimpleNamespace(result=None, end={"exit": code}, folder=tmp_path)) == after


def test_a_note_that_no_run_has_used_yet_is_no_retry(tmp_path):
    lab = C.base(tmp_path, swap={("llm-A", W1, 0): lambda lab: lab.retry(lost(lab, "llm-A", W1, (0,), exit=137))})
    c = R.check(loaded(lab).log, (1, 3))
    assert [(n.kind, n.serves) for n in c.notes] == [("RETRY 10.4", None)] and R.retries(c) == []


def test_a_campaign_without_a_retry(tmp_path):
    c = R.check(loaded(C.base(tmp_path)).log, (1, 3))
    assert R.retries(c) == R.report(c)["retries"] == R.report(c)["training_runs"] == []
