"""10.3's rules on the cause of a missing episode and on more than one closing note. The answers are in sections 2 and 3 of
docs/review_responses/T3.7f-expected.md, worked out by hand before this file and before the code. Every campaign here is constructed."""
import csv
import json

import constructed as C
import numpy as np
import pytest
from arms import data
from campaigns import checked

from analysis import confirm as A
from analysis import records as R

W1, W2 = C.WORLDS
SENS = {name: {"mde": 0.1, "power": 0.5, "n": 8} for name in ("C2.1", "C2.2", "llm-A")}
OWN, LOST, GONE = "programming-error", "machine-lost", "file-removed"
AHEAD, UNCLEAR = "these policies ahead of model-a-1", "these policies not distinguished from model-a-1"
WITH_A_RECORD = f"heuristic/{W1}/0/-:machine-lost"  # an entry on an episode that has its record, so the block is not closed under its note


@pytest.fixture(autouse=True)
def eight_pairs(monkeypatch):
    monkeypatch.setattr(A, "TEST_WORLDS", 2)
    monkeypatch.setattr(A, "TEST_SEEDS", 4)


def mean_of(mean, first, k):
    """A pair's NS by training seed: `first` in seed 100, and the other nine so that the mean is `mean`."""
    return first if k == 0 else (10 * mean - first) / 9


def far(arm, i, k=0):
    """3.1 and 3.2: 0.60 against 0.50 on every pair, and ppo's lowest NS, -0.10, on the first."""
    ns = {"ppo": mean_of(0.60, -0.10, k) if i == 0 else 0.60, "llm-A": 0.50}.get(arm)
    return C.profit(arm, i, k) if ns is None else 100 + 100 * ns


def close_by(arm, i, k=0):
    """3.8: ppo's lowest NS is 0.45 on pair 1, the model's highest 0.65 on pair 2, and each of them keeps the difference 0.10."""
    ns = {"ppo": mean_of(0.60, 0.45, k) if i == 0 else 0.75 if i == 1 else 0.60, "llm-A": 0.65 if i == 1 else 0.50}.get(arm)
    return C.profit(arm, i, k) if ns is None else 100 + 100 * ns


class Notes:
    """Block 1 and 3 of the base campaign, in which ppo and the model lost the seeds given on the second world, and a decision left each retry out. So no note of
    7.1 gives a cause, and what a closing note says of it stands alone. In its lists ppo's runs on that world are cut so that each lost episode has its own."""

    def __init__(self, root, profit, ppo=(), model=(), stale=()):
        self.ppo, self.model, whole = ppo, model, tuple(s for s in C.SEEDS if s not in ppo)

        def listed(lab):
            for k in C.PPO:
                lab.line(1, "ppo", W1, C.SEEDS, campaign="tier1-v1", tseed=k)
                for seeds in (whole, *((s,) for s in ppo)):
                    lab.line(1, "ppo", W2, seeds, campaign="tier1-v1", tseed=k)
            C.lists(lab, ppo=())

        def second_world(k):
            def play(lab):
                lab.run("ppo", W2, whole, tseed=k)
                for s in ppo:
                    lab.run("ppo", W2, (s,), tseed=k, fails_in=0)
            return play
        swap = {(k, W2): second_world(k) for k in C.PPO} | {
            ("llm-A", W2, s): lambda lab, s=s: lab.run("llm-A", W2, (s,), campaign="llm-v1", fails_in=0) for s in model}
        self.lab = C.base(root, swap=swap, listed=listed, close=(), profit=profit)
        self.d = self.lab.decision("The retries are left out (10.4).")
        for name in [x for s in ppo for x in self.of("ppo", s)] + [x for s in model for x in self.of("llm-A", s)]:
            self.lab.config["decisions"].append({"id": self.d, "stop": "10.4", "runs": [], "episode": name, "outcome": R.MISSING, "known": False})

    @staticmethod
    def of(arm, seed):
        return [f"{arm}/{W2}/{seed}/{k}" for k in (C.PPO if arm == "ppo" else ("-",))]

    def excused(self, causes, *more):
        """causes: {(arm, seed): the cause}."""
        return ",".join([*(f"{name}:{cause}+{self.d}" for (arm, seed), cause in causes.items() for name in self.of(arm, seed)), *more]) or "none"

    def close(self, block, causes, *more, read=None):
        """read: None for the block's first note, else what the decision that a later one names says of it."""
        after = None if read is None else self.lab.decision("What the note before had wrong.")
        return self.lab.close(block, self.excused(causes, *more), after=after, read=bool(read)), after

    def analysis(self, exit=0, says="", mode="tests", block=1):
        """A run of kind analysis with a run of the block among its inputs. exit: None if it has no end."""
        lab, arm = self.lab, "ppo" if block == 1 else "llm-A"
        lab.made += 1
        name = f"R-20270302-000000-{lab.made:06x}"
        inputs = [next(e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == arm)]
        lab.event("run_start", "stats-analyst", {"run_id": name, "arm": "analysis", "kind": "analysis", "inputs": inputs, "worlds": None, "campaign": None,
                                                 "freezes": {}, "cmd": ["python", "-m", "analysis.confirm", mode]})
        (lab.runs / name).mkdir()
        log = lab.runs / name / "stdout.log"
        log.write_text(f"read\n{says}\n")
        if exit is not None:
            lab.event("run_end", "stats-analyst", {"run_id": name, "exit": exit, "seconds": 1.0, "metrics": None,
                                                   "files": {"stdout.log": {"sha": C.sha(log.read_bytes()), "bytes": 1}}})
        return log


def h1_of(notes, families=("H1",)):
    c = checked(notes.lab, families)
    res = A.results(c, families, SENS)
    return res, res.studies["C1 llm-A"], c


def at(note):
    """How the sentence names a note of a day that has another: with the time."""
    return f"{note['ts'][:10]} {note['ts'][11:16]} UTC"


# ------------------------------------------------------------------------------------------------- 2. an own error stays the cause
def crashed(lab, again=True):
    """2a: the own error in episode 3, the replay of the others, and a third run by mistake that is lost in the same episode."""
    run = lab.run("ppo", W1, tseed=103, fails_in=2)
    lab.retry(run, "REPLAY 9.4", f"all-but:{W1}/2/103", OWN, broke=f"{W1}/2/103")
    lab.run("ppo", W1, (0, 1, 3), tseed=103)
    if again:
        lab.run("ppo", W1, tseed=103, fails_in=2)


def third_run_not_used(lab):
    d, third = lab.decision("The third run is not used."), [e["data"] for e in lab.events if e["type"] == "run_start" and e["data"]["cmd"][-1] == "103"][2]
    for s in (0, 1, 2):
        lab.config["decisions"].append({"id": d, "stop": 1, "runs": [third["run_id"]], "episode": f"ppo/{W1}/{s}/103", "outcome": R.UNUSED, "known": False})


@pytest.mark.parametrize("cause, why", [
    (LOST, f"the closing note gives ppo/{W1}/2/103 the cause machine-lost, and the runs show programming-error"), (OWN, None)])
def test_an_own_error_stays_the_cause_whatever_came_after_it(tmp_path, cause, why):
    lab = C.base(tmp_path, swap={(103, W1): crashed}, later=third_run_not_used, excused={1: f"ppo/{W1}/2/103:{cause}"})
    c = checked(lab, ("H2",))
    assert c.closed[1] == why and c.open == []
    if not why:
        s = A.results(c, ("H2",), SENS).studies["C2.1"]
        assert s.main.up.lost == {"ppo": 1} and c.missing["ppo", W1, 2, 103] == (OWN, None)


def test_an_own_error_in_a_run_that_a_repair_made_stale_does_not_count(tmp_path):
    """2c."""
    lab = C.base(tmp_path, swap={(103, W1): lambda lab: crashed(lab, again=False)}, close=(3,))
    old = [e["data"]["run_id"] for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] == "ppo"]
    d, new = lab.decision("A fault in the feature map; every run of ppo is stale (10.6)."), {"arm:ppo": "tree-new", "test-worlds": C.TREE}
    lab.config["stale"] = dict.fromkeys(old, lab.reviewed(d))
    for w in C.WORLDS:
        for k in C.PPO:
            if (k, w) == (103, W1):
                lab.retry(lab.run("ppo", w, tseed=k, fails_in=2, freezes=new))
                again = lab.run("ppo", w, tseed=k, fails_in=2, freezes=new)
                lab.retry(again, plays=f"all-but:{w}/2/{k}", decision=lab.leave_out(f"ppo/{w}/2/{k}"))
                lab.run("ppo", w, (0, 1, 3), tseed=k, freezes=new)
            else:
                lab.run("ppo", w, tseed=k, freezes=new)
    lab.close(1, f"ppo/{W1}/2/103:machine-lost")
    c = checked(lab, ("H2",))
    assert c.closed[1] is None and A.results(c, ("H2",), SENS).studies["C2.1"].main.up.own == {}


# ------------------------------------------------------------------------------------------------- 3.1 and 3.2
def corrected(tmp_path, read=False, between=lambda notes: None, after=lambda notes: None):
    """The case of event 3566: ppo's last pair is an own error in the first note and a machine's in the second."""
    notes = Notes(tmp_path, far, ppo=(3,))
    notes.close(3, {})
    first, _ = notes.close(1, {("ppo", 3): OWN})
    between(notes)
    last, d = notes.close(1, {("ppo", 3): LOST}, read=read)
    after(notes)
    return notes, first, last, d


def test_a_later_closing_note_cannot_turn_a_no_into_a_yes(tmp_path):
    notes, first, last, d = corrected(tmp_path, read=True)
    res, s, c = h1_of(notes)
    assert (s.main.n, s.main.up.p, s.main.up.own) == (7, 1 / 128, {}), "the figures are those of the last note"
    assert s.main.lead == "neither" and res.verdicts["H1"] == "not supported: model-a-1 is not distinguished"
    under = [x.main for x in s.under.values()]
    assert [(o.up.p, o.up.own, o.lead) for o in under] == [(1 / 128, {"ppo": 128 / 256}, "neither"), (1 / 128, {}, "ahead")]
    said = (f"The record of missing episodes was corrected after a score or a profit had been read ({d}). Under the closing note of {at(first)} the result is "
            f"{UNCLEAR}, and under that of {at(last)} it is {AHEAD}. We claim only what holds under every note.")
    for where in ("results", "abstract"):
        assert said in [x["text"] for x in res.sentences if x["where"] == where]
    rows = [r for r in A.tables_of(res, c)["closing_notes"] if r["comparison"] == "C1 llm-A"]
    assert [(r["result"], r["p_ahead_own_errors"]) for r in rows] == [("not distinguished", "ppo: 0.50000"), ("ppo ahead", "")]


def test_a_note_that_was_corrected_before_anything_was_read_binds_nothing(tmp_path):
    res, s, c = h1_of(corrected(tmp_path)[0])
    assert s.main.lead == "ahead" and s.under == {} and res.verdicts["H1"] == "supported"
    assert not any("closing note" in x["text"] for x in res.sentences) and A.tables_of(res, c)["closing_notes"] == []


REFUSAL = "refused: block 1 is not closed"


@pytest.mark.parametrize("between, after, binds", [
    ({"mode": "checks"}, None, False), ({}, None, True), ({"exit": 1, "says": REFUSAL}, None, False), ({"exit": 1, "says": "KeyError"}, None, True),
    ({"exit": None}, None, True), (None, {}, False)], ids=["checks", "tests", "refused", "failed", "no end", "later"])
def test_the_ledger_shows_that_a_score_had_been_read(tmp_path, between, after, binds):
    """3.2: the decision says no each time."""
    def run(what):
        return lambda notes: None if what is None else notes.analysis(**what)
    _, s, _ = h1_of(corrected(tmp_path, between=run(between), after=run(after))[0])
    assert (s.main.lead, bool(s.under)) == (("neither", True) if binds else ("ahead", False))


def test_a_refusal_counts_only_in_the_log_that_the_ledger_has(tmp_path):
    """U10."""
    notes = corrected(tmp_path, between=lambda notes: notes.analysis(exit=1, says="KeyError").write_text(REFUSAL))[0]
    assert h1_of(notes)[1].main.lead == "neither"


def test_the_configuration_says_for_each_correction_whether_a_score_had_been_read(tmp_path):
    notes, *_, d = corrected(tmp_path)
    del notes.lab.config["corrected"]
    assert checked(notes.lab, ("H1",)).closed[1] == f"the configuration's `corrected` does not say whether {d} has a score or a profit read (10.3)"


# ------------------------------------------------------------------------------------------------- 3.3, 3.4 and 3.8
def two_entries(tmp_path, **config):
    notes = Notes(tmp_path, close_by, ppo=(2, 3))
    notes.close(3, {})
    first, _ = notes.close(1, {("ppo", 2): OWN, ("ppo", 3): OWN}, WITH_A_RECORD)
    last, _ = notes.close(1, {("ppo", 2): LOST, ("ppo", 3): LOST}, read=True)
    note = notes.lab.note("The runs of the last seed show a lost machine.", "integrity-auditor")["seq"]
    notes.lab.config |= {k: v(note) for k, v in config.items()}
    return notes, first, last


def test_two_entries_of_a_note_without_an_outcome_bind_together(tmp_path):
    notes, first, last = two_entries(tmp_path)
    res, s, c = h1_of(notes)
    assert (s.main.n, s.main.up.p, s.main.lead) == (6, 1 / 64, "neither")
    assert [(o.main.n, o.main.up.p, o.main.up.own) for o in s.under.values()] == [(6, 1 / 64, {"ppo": 10 / 256}), (6, 1 / 64, {})]
    assert any(f"With the entries of the closing note of {at(first)} the result is {UNCLEAR}, and under that of {at(last)} it is {AHEAD}." in x["text"]
               for x in res.sentences)
    row, = A.tables_of(res, c)["closing_notes_without_outcome"]
    assert (row["block"], row["closing_note"]) == (1, at(first)) and "excuses 21 episodes, and 20" in row["why"]


def test_an_entry_on_an_episode_with_a_record_binds_nothing(tmp_path):
    """The first note excuses the heuristic's episode on pair 1, which has a record that counts (10.3): C2.1 keeps its six pairs under both notes."""
    res, _, _ = h1_of(two_entries(tmp_path)[0], ("H2", "H1"))
    assert [o.main.n for o in res.studies["C2.1"].under.values()] == [6, 6]


def test_an_entry_that_the_records_contradict_is_left_out(tmp_path):
    names = [x for x in Notes.of("ppo", 3)]
    _, s, _ = h1_of(two_entries(tmp_path, contradicted=lambda note: dict.fromkeys(names, note))[0])
    assert [o.main.up.own for o in s.under.values()] == [{"ppo": 2 / 128}, {}] and s.main.lead == "ahead"


def test_nothing_but_the_search_contradicts_a_removed_file(tmp_path):
    notes = Notes(tmp_path, close_by, model=(3,))
    notes.close(1, {})
    notes.close(3, {("llm-A", 3): GONE}, f"llm-A/{W1}/0/-:machine-lost")
    notes.close(3, {("llm-A", 3): LOST}, read=True)
    notes.lab.config["contradicted"] = {Notes.of("llm-A", 3)[0]: notes.lab.note("A lost machine.", "integrity-auditor")["seq"]}
    with pytest.raises(R.Refused, match="file-removed"):
        h1_of(notes)


def test_every_combination_of_the_notes_of_two_blocks(tmp_path):
    """3.4: each block's first note alone leaves the claim, and both together take it away."""
    notes = Notes(tmp_path, close_by, ppo=(2,), model=(3,))
    notes.close(1, {("ppo", 2): OWN})
    notes.close(3, {("llm-A", 3): GONE})
    notes.close(1, {("ppo", 2): LOST}, read=True)
    notes.close(3, {("llm-A", 3): LOST}, read=True)
    res, s, _ = h1_of(notes, ("H2", "H1"))
    found = [(o.main.n, {arm: float(p) for arm, p in o.main.up.own.items()}, sorted(map(float, o.main.up.more.values())), o.main.lead) for o in s.under.values()]
    own, both = {"ppo": 2 / 128}, [2 / 128, 10 / 256]
    assert sorted(found, key=str) == sorted([(6, own, both, "neither"), (6, own, [], "ahead"), (6, {}, [2 / 128], "ahead"), (6, {}, [], "ahead")], key=str)
    assert s.main.lead == "neither" and len(res.studies["C2.1"].under) == 2, "H2 reads block 1 alone"


# ------------------------------------------------------------------------------------------------- 3.7
@pytest.mark.parametrize("ppo_too, binds", [(False, True), (True, False)])
def test_what_binds_of_a_note_before_a_repair(tmp_path, ppo_too, binds):
    notes = Notes(tmp_path, far, ppo=(3,))
    lab = notes.lab
    notes.close(3, {})
    first, _ = notes.close(1, {("ppo", 3): OWN})
    d, arms = lab.reviewed(lab.decision("A fault that the repair removes (10.6).")), ("heuristic", *(("ppo",) if ppo_too else ()))
    lab.config["stale"] = {e["data"]["run_id"]: d for e in lab.events if e["type"] == "run_start" and e["data"]["arm"] in arms}
    for w in C.WORLDS:
        lab.run("heuristic", w, freezes={"arm:heuristic": "tree-new", "test-worlds": C.TREE})
        for k in C.PPO if ppo_too else ():
            for seeds in ((0, 1, 2), (3,)) if w == W2 else (C.SEEDS,):
                lab.run("ppo", w, seeds, tseed=k, freezes={"arm:ppo": "tree-new", "test-worlds": C.TREE}, fails_in=0 if seeds == (3,) else None)
    last = lab.close(1, notes.excused({("ppo", 3): LOST}), after=d, read=True)
    res, s, _ = h1_of(notes)
    assert (s.main.lead, len(s.under)) == (("neither", 2) if binds else ("ahead", 0))
    if binds:
        assert next(iter(s.under.values())).main.up.own == {"ppo": 128 / 256}
        assert any(f"With the entries of the closing note of {at(first)}" in x["text"] and at(last) in x["text"] for x in res.sentences)


# ------------------------------------------------------------------------------------------------- 3.5 and 3.6, on arms alone
def small_lead(**lost):
    """3.5: +0.06 on eleven pairs, and ppo's lowest NS is 0.40 against the heuristic's 0.50."""
    ppo = np.full((12, 10), 0.56)
    ppo[0] = [0.40, *[5.2 / 9] * 9]
    return A.compare(data(ppo, [0.50] * 12, **lost), 0.0125)


def test_condition_1_needs_every_estimate_under_every_note():
    last, first = small_lead(lost=[("ppo", (11, 0, slice(None)))]), small_lead(crashed=[("ppo", (11, 0, slice(None)))])
    both = A.under_each(last, {"first": first, "last": last})
    assert last.main.lead == first.main.lead == both.main.lead == "ahead" and first.main.up.own == {"ppo": 13 / 4096}
    falling = np.repeat(np.array([[0.56, 0.52, 0.50]] * 12)[..., None], 10, 2) + np.arange(12)[:, None, None] * 1e-4
    d = data(falling, np.full((12, 3, 1), 0.50), x=(0.0, 1.0, 2.0))
    assert A.curve(d, last, "s_b", "down").main.supported and not A.curve(d, both, "s_b", "down").main.supported


def test_the_title_needs_that_no_note_puts_a_model_ahead():
    def model(**lost):
        ppo = np.array([[m] * 10 for m in (*[0.40] * 8, *[0.60] * 2, 0.4, 0.4)])
        ppo[0] = [0.20, *[3.8 / 9] * 9]
        return A.compare(data(ppo, [0.50] * 12, b="llm-A", **lost), 0.025)
    where = [("ppo", (at, 0, slice(None))) for at in (10, 11)]
    last, first, h2 = model(lost=where), model(crashed=where), A.compare(data([0.6] * 12, [0.5] * 12), 0.0125)
    assert A.title(h2, h2, {"llm-A": last}, needs_h1=False)["tuning"]
    assert not A.title(h2, h2, {"llm-A": A.under_each(last, {"first": first, "last": last})}, needs_h1=False)["tuning"]


def test_a_yes_of_a_curve_needs_every_note():
    """A decline under the last note alone: under the first the pair with a removed file takes it back (section 4)."""
    from test_lost import ALL, declining
    c21 = A.compare(data(np.full((12, 10), 0.70), [0.50] * 12), 0.0125)
    gone = [("ppo", (11, 0, ALL)), ("ppo", (11, 2, ALL))]
    last, first = (A.curve(declining(**{how: gone}), c21, "s_b", "down") for how in ("lost", "removed"))
    both = A.under_each(last, {"first": first, "last": last}, ["D-0009"])
    assert (last.main.joint, first.main.joint, both.main.joint) == ("declined", "none", "none")
    said = [x for x in both.sentences() if "The record of missing episodes was corrected" in x]
    assert len(said) == 1 and "it is a decline" in said[0]


def test_the_table_of_a_whole_run_and_its_claims(tmp_path):
    """What is written: the verdict, the claim on it and the sentence say the same."""
    notes, *_ = corrected(tmp_path / "lab", read=True)
    c = checked(notes.lab, ("H1",))
    res = A.results(c, ("H1",), SENS)
    A.write(res, c, sorted(res.used), tmp_path / "out", constructed=True)
    result = json.loads((tmp_path / "out" / "constructed_result.json").read_text())
    assert result["verdicts"]["H1"] == "not supported: model-a-1 is not distinguished"
    with open(tmp_path / "out" / "tables" / "constructed_closing_notes.csv", newline="") as f:
        assert [r["result"] for r in csv.DictReader(f) if r["comparison"] == "C1 llm-A"] == ["not distinguished", "ppo ahead"]
