"""The days that were played stand (T3.5b; protocol 10.4, 10.5 and 9.4 as the supplement to T2.9b leaves them), for the arms that call
a model: what is on file is the call log. The interface stands at the top of test_days_on_file.py. Written before the code: every
test here is red on the runner of 9520776.

The model is a double in the live sender's place, in "official" runs of llm-A in a throwaway lab (labkit.py). Its plan has one letter
for each day on which it is asked: o a reply, r a transport error and then a reply, t a timeout, f two transport errors, l a transport
error and then a timeout, x a refusal, p a reply that is prose, m a reply of another model, k the end of the runner by a signal while
it waits for the answer. After the plan every answer is a reply. A reply orders the number of its run on every SKU, and a fallback
day orders nothing (env_spec 14.2), so the orders of an episode show which run each day is from. Its notes count the replies that
the arm has read, so the first new message shows whether the arm was given those on file."""
import hashlib
import json

import pytest
import simkit as K
from labkit import Lab, rid, zeros
from test_arm_process import ROOT, lines

T = 30  # so an outage begins with the fourth transport fallback: 10.4's limit is a tenth of the days
WORLD = K.make_world(n=2, t=T, family="dev", world_id="dev-calls", q_max=64)
CONFIG = json.loads((ROOT / "configs/llm/scripted.json").read_text()) | {"event_names": ["Event one", "Event two"]}
OWN, LOG = "configs/llm/llm-A.json", "llm_calls.jsonl"
CODE = ("experiments/arms/llm.py", "experiments/evaluate.py", "experiments/llm_client.py", "src/storegym/text.py")
WITH_DOUBLE = """
import itertools, json, os, re, signal, sys
from experiments import evaluate, llm_client
from experiments.llm_smoke import Double

ATTEMPTS = {"o": ["one case"], "r": ["drop", "one case"], "t": ["late"], "f": ["drop", "drop"], "l": ["drop", "late"], "x": ["refusal"],
            "p": ["prose"], "m": ["other model"], "k": ["killed"]}
plan, order, asked = sys.argv[1:4]


class Planned(Double):
    def __call__(self, body, timeout_s):
        noted = re.search(r"mornings noted: (\\d+)$", body["messages"][1]["content"])
        with open(asked, "a") as f:
            f.write(json.dumps(int(noted[1]) if noted else 0) + "\\n")
        kind = next(kinds)
        if kind == "killed":
            os.kill(os.getpid(), signal.SIGKILL)
        self.plan = iter([kind])
        back = super().__call__(body, timeout_s)
        reply = back["choices"][0]["message"]
        reply["content"] = reply["content"] and reply["content"].replace('"order": 1', f'"order": {order}')
        return back


kinds = itertools.chain((x for day in plan for x in ATTEMPTS[day]), itertools.repeat("one case"))
llm_client.openrouter = Planned([])
evaluate.main(sys.argv[4:], sleep=lambda s: None)
"""


class Calls(Lab):
    def __init__(self, folder):
        super().__init__(folder, WORLD)
        (self.tree / OWN).write_text(json.dumps(CONFIG))
        self.freeze("arm:llm-A", OWN, "prompts/llm.md", *CODE)
        self.sha = {"config": OWN, "config_sha": hashlib.sha256((self.tree / OWN).read_bytes()).hexdigest()}

    def plays(self, n, plan="", *, cap="1000", extra=(), **other):
        """Run n of llm-A with this plan; asked has for each request the replies that the arm had read before."""
        asked = self.notes / f"asked{n}"
        run = self.run(n, arm="llm-A", extra=("--cap-usd", cap, *extra), how=("-c", WITH_DOUBLE, plan, str(n), str(asked)),
                       env={"HARNESS_CONFIG": OWN, "HARNESS_MOCK": "0"} | dict(other.pop("env", {})), **self.sha, **other)
        run.asked, run.calls = lines(asked), lines(run.folder / LOG)
        return run

    def broke(self, n, log, result, **other):
        """Run n made by hand: it broke off with this call log and this result.json."""
        self.earlier(n, arm="llm-A", extra=("--cap-usd", "1000"), left={LOG: log, "result.json": json.dumps(result)}, **self.sha, **other)

    def notes_the_end_of(self, n, result, **said):
        """The note that cites run n, with the cause that its result.json shows, or a lost machine."""
        said = ({"cause": "provider-outage", "shown": "infrastructure_failure"} if "infrastructure_failure" in result else {}) | said
        return self.note(n, arm="llm-A", **said)


@pytest.fixture
def lab(tmp_path):
    return Calls(tmp_path)


def run_of(tmp_path_factory, plan, **kw):
    """A first attempt as the runner leaves it: its call log, line by line, its result.json and the run itself."""
    lab = Calls(tmp_path_factory.mktemp("first"))
    run = lab.plays(1, plan, **kw)
    return (run.folder / LOG).read_text().splitlines(keepends=True), run.result, run


# ------------------------------------------------------------------ from which day on the calls are new
@pytest.fixture(scope="module")
def outage(tmp_path_factory):
    """A run that a provider outage ended on day 10, with its fourth transport fallback. Its log cut after some line is what a run leaves
    that was ended by a signal there."""
    log, result, run = run_of(tmp_path_factory, "ortfoxpftlf")
    assert run.exit and result["infrastructure_failure"]["day"] == 10 and len(log) == 16, run.said
    return log, result


#             the first attempt's last day on file is          its lines  the calls are new from day  lines from file
CUTS = {"a reply": (1, 1, 1),
        "a call that ended between its two tries": (2, 1, 1),
        "a second try that brought a reply": (3, 2, 3),
        "a timeout": (4, 3, 4),
        "a transport fallback": (6, 3, 4),
        "a reply after a transport fallback": (7, 5, 7),
        "a refusal": (8, 6, 8),
        "a reply that is prose": (9, 7, 9),
        "a timeout after a transport fallback": (12, 9, 12),
        "a second try that timed out": (14, 9, 12),
        "a call that ended between its two tries, after a transport fallback": (15, 9, 12),
        "the outage": (16, 9, 12)}


@pytest.mark.parametrize("last", CUTS)
def test_the_calls_are_new_from_the_day_that_10_4_names(lab, outage, last):
    """10.4: "A day is on file once its call has ended as 9.4 counts it: with a reply, or as a timeout or a transport error for which no
    reply came. The runner hands that outcome to the arm's code without a call … A day whose call had not ended is asked anew. …
    After any other end of a run, a provider outage … included, they are new from the first of the last transport fallbacks, those that
    no reply and no timeout (as 9.4 counts it) followed, and if there are none, from the first day that is not on file. The fallbacks
    before them stand, and no day with a reply is asked again." `otherwise` is null for a model, because no action is on file (ruling (c),
    event 4216)."""
    log, result = outage
    cut, new, carried = CUTS[last]
    result = result if last == "the outage" else {k: v for k, v in result.items() if k != "infrastructure_failure"} | {"api_calls": cut}
    lab.broke(1, "".join(log[:cut]), result)
    note = lab.notes_the_end_of(1, result)
    run = lab.plays(2)
    assert run.exit == 0, run.said
    assert (lab.orders(2), len(run.asked)) == ("110010000"[:new] + "2" * (T - new), T - new)
    assert run.asked[0] == sum(x in "or" for x in "ortfoxpft"[:new]), "the arm had read the replies on file before its first new call"
    assert (run.result["note_seq"], run.result["calls_from_file"]) == (note, carried)
    held = sum(bool(json.loads(x)["counted_as"]) for x in log[:cut])     # days with an answer on file (round 2, D-0539)
    assert run.result["from_file"] == [{"world_id": "dev-calls", "eval_seed": 0, "first_attempt": rid(1), "days": new, "otherwise": None,
                                        "not_played": held - new}]


def test_a_line_cut_off_in_the_middle_is_no_answer(lab, outage):
    """Event 3619. The eighth line, day 5's refusal, was not whole when the run ended."""
    log = outage[0]
    lab.broke(1, "".join(log[:7]) + log[7][:-40], {"api_calls": 8})
    lab.note(1, arm="llm-A")
    run = lab.plays(2)
    assert run.exit == 0, run.said
    assert lab.orders(2) == "11001" + "2" * 25
    assert run.result["calls_from_file"] == 7


def test_a_log_counts_as_lost_from_the_day_that_the_note_gives(lab, outage):
    """10.4: a log that lacks a call "counts as lost from the first such day on, and a new note, filed before the retry starts, says so
    (7.1)": `files=lost:<day>,sha256:<name>:<hash>,...`."""
    log, result = outage
    lab.broke(1, "".join(log), result)
    lab.notes_the_end_of(1, result)
    lab.notes_the_end_of(1, result, files="lost:5," + lab.hashes(1, LOG))
    run = lab.plays(2)
    assert run.exit == 0, run.said
    assert lab.orders(2) == "11001" + "2" * 25
    assert run.result["calls_from_file"] == 7


#            what a loss of power left of the outage's 16 lines  lost from day  the orders that stand  lines from file
POWER_LOSS = {"day 5 is gone": (lambda log: [*log[:7], *log[8:]], 5, "11001", 7),
              "zeros for days 5 and 6": (lambda log: [zeros(log, 7, 8)], 5, "11001", 7),
              "day 4 is gone, after a transport fallback": (lambda log: [*log[:6], *log[7:]], 4, "110", 4)}


@pytest.mark.parametrize("what", POWER_LOSS)
def test_what_stands_behind_the_day_from_which_a_log_is_lost_does_not_matter(lab, outage, what):
    """7.1: "A file that counts as lost from some day on, and not before it". After a loss of power a later line can be there without an
    earlier one, or zeros in the place of some (event 4416). The log is then what stands before that day, so "the first of the last
    transport fallbacks" (10.4) is looked for there: day 3's is asked anew if the reply of day 4 is lost."""
    damage, day, orders, carried = POWER_LOSS[what]
    log, result = outage
    result = {k: v for k, v in result.items() if k != "infrastructure_failure"}
    lab.broke(1, "".join(damage(log)), result, code=None)
    lab.notes_the_end_of(1, result, files=f"lost:{day}," + lab.hashes(1, LOG))
    run = lab.plays(2)
    assert run.exit == 0, run.said
    assert (lab.orders(2), len(run.asked)) == (orders + "2" * (T - len(orders)), T - len(orders))
    assert run.result["calls_from_file"] == carried


def test_transport_fallbacks_from_the_first_day_on_are_all_asked_anew(lab):
    """10.4: the calls "are new from the first of the last transport fallbacks", and here that is day 0. So no day is from file. (Corrected in
    round 2: `from_file` was [] here. D-0539 has it say how many days with an answer on file were not played, and the two fallbacks are.)"""
    first = lab.plays(1, "ffk")
    assert [c["counted_as"] for c in first.calls] == [None, "transport"] * 2, first.said
    note = lab.note(1, arm="llm-A", shown="exit:-9")
    run = lab.plays(2)
    assert run.exit == 0, run.said
    assert (lab.orders(2), len(run.asked)) == ("2" * T, T)
    assert (run.result["note_seq"], run.result["calls_from_file"]) == (note, 0)
    assert [(x["days"], x["not_played"]) for x in run.result["from_file"]] == [(0, 2)]


@pytest.mark.parametrize("plan, orders, carried", [("ofm", "10", 3), ("m", "", 0)], ids=["on day 2", "on day 0"])
def test_after_a_served_model_mismatch_the_calls_are_new_from_its_day(lab, plan, orders, carried):
    """10.4: "After a served-model mismatch the calls are new from the day of the mismatch on." The transport fallback on the day before
    it stands, though no reply and no timeout followed it."""
    first = lab.plays(1, plan)
    assert first.result["infrastructure_failure"]["day"] == len(orders), first.said
    lab.note(1, arm="llm-A", cause="served-mismatch", shown="infrastructure_failure")
    run = lab.plays(2)
    assert run.exit == 0, run.said
    assert (lab.orders(2), len(run.asked)) == (orders + "2" * (T - len(orders)), T - len(orders))
    assert run.result["calls_from_file"] == carried


def test_a_mismatch_is_one_of_the_run_whose_log_is_played(lab):
    """10.4, the same rule in a third run. The second ended before it had a log, so "the latest run before it … that has one takes its place",
    and that one ended with the mismatch. The note that serves the third run cites the second, whose machine was lost."""
    lab.plays(1, "om")
    lab.note(1, arm="llm-A", cause="served-mismatch", shown="infrastructure_failure")
    lab.earlier(2, arm="llm-A", extra=("--cap-usd", "1000"), **lab.sha)
    lab.second_note(2, arm="llm-A")
    run = lab.plays(3)
    assert run.exit == 0, run.said
    assert (lab.orders(3), len(run.asked)) == ("1" + "3" * (T - 1), T - 1)
    assert run.result["calls_from_file"] == 1


@pytest.mark.parametrize("filed_by, more", [("hari", {}), ("lead", {"signed": 1})], ids=["Hari", "the lead, on an event that Hari signed"])
def test_an_episode_that_a_budget_stop_broke_off_keeps_its_days(lab, filed_by, more):
    """10.5: "one that was broken off keeps the days that were played (10.4)", and 10.4: "a budget stop included", the calls are new from the
    first of the last transport fallbacks. The first run's cap ends on day 2, after a reply and a fallback. The stop is the first run's:
    the second one has a cap of its own and is not stopped. Hari answers the question himself, or as T0.10's harness has it: the lead
    files the answer with the number of the event that Hari signed, which that harness checks."""
    first = lab.plays(1, "of", cap="0.8")
    assert first.result["llm"]["budget_stop"] and len(first.calls) == 4, first.said
    lab.asks_hari()
    lab.event("answer", filed_by, id="Q-001", text="Yes, to 1000.", **more)
    lab.note(1, "REPLAY 10.5", arm="llm-A", cause="budget-stop", answer="Q-001")
    run = lab.plays(2)
    assert run.exit == 0, run.said
    assert (lab.orders(2), len(run.asked)) == ("1" + "2" * 29, 29)
    assert (run.result["calls_from_file"], run.result["llm"]["budget_stop"]) == (1, False)


def test_transport_fallbacks_from_file_count_towards_the_outage(lab, outage):
    """10.4: "Transport fallbacks from file go on counting towards the outage limit above, so that no scored episode has more than a tenth
    of its days lost in this way." Two stand on file, so with two more the retry ends too."""
    log, result = outage
    lab.broke(1, "".join(log), result)
    lab.notes_the_end_of(1, result)
    run = lab.plays(2, "ff")
    assert run.exit and run.episodes == []
    failure = run.result["infrastructure_failure"]
    assert (failure["day"], failure["fallback_days_transport"]) == (10, 4)


# ------------------------------------------------------------------ which log may be played
def test_the_runner_stops_at_a_prompt_that_is_not_the_logged_one(lab, outage):
    """10.4: "The runner … checks that the prompt has the logged hash, and stops if it has not." The log is the one that the ledger holds, but
    its third day was asked something else. Nothing is asked and nothing is recorded."""
    log, result = outage
    call = json.loads(log[3])
    lab.broke(1, "".join([*log[:3], json.dumps(call | {"prompt_sha256": "0" * 64}) + "\n", *log[4:]]), result)
    lab.notes_the_end_of(1, result)
    run = lab.plays(2)
    assert run.exit and (run.episodes, run.asked) == ([], [])


def changes_day_0(lab):
    """The first reply in run 1's log gets another order. Every line can still be read, so only the sha256 tells."""
    file, one, nine = lab.folder(1) / LOG, '\\"order\\": 1', '\\"order\\": 9'
    text = file.read_text()
    assert one in text.split("\n")[0]
    file.write_text(text.replace(one, nine, 1))


@pytest.mark.parametrize("what", ["changed", "a day missing", "a day missing before the one from which it is lost"])
def test_a_log_that_is_not_what_the_first_attempt_left_is_refused(lab, outage, what):
    """10.4: the runner "stops" if the sha256 is not the one in the ledger, and "a day that is missing before one that is on file, is not
    what a failure of the machine leaves behind". A log can count as lost from day 5 on "and not before it" (7.1)."""
    log, result = outage
    lab.broke(1, "".join(log if what == "changed" else [*log[:3], *log[4:]]), result)
    if what == "changed":
        changes_day_0(lab)
    lab.notes_the_end_of(1, result, files="lost:5," + lab.hashes(1, LOG) if what.endswith("lost") else "ledger")
    run = lab.plays(2)
    assert run.exit and run.started == 0 and run.episodes is None and run.asked == []
    assert LOG in run.said


# ------------------------------------------------------------------ what a retry books
@pytest.fixture(scope="module")
def third(tmp_path_factory, outage):
    """The second run plays the first five days from file, gets one reply and is ended by a signal in the next call. The third plays the
    six days from the second's file and goes on. Both runs, and the seven lines of the first."""
    lab = Calls(tmp_path_factory.mktemp("third"))
    log, result = outage[0][:7], {"api_calls": 7}
    lab.broke(1, "".join(log), result)
    lab.note(1, arm="llm-A")
    second = lab.plays(2, "ok")
    lab.second_note(2, arm="llm-A", shown="exit:-9")
    run = lab.plays(3)
    assert run.exit == 0, run.said
    return list(map(json.loads, log)), second, run


SAID = ("prompt_sha256", "event", "counted_as", "reply", "request_id", "served_model", "input_tokens", "output_tokens")


def test_a_retrys_log_has_the_lines_from_file_with_the_run_that_made_each_call(third):
    """10.4: "The retry's own call log carries the lines from file too, each with a charge of 0 and the ID of the run that made the call."
    The second run is there before its first new call has ended, and the third has the first run's lines from the second's log."""
    first, second, run = third
    assert [(c["run_id"], c["context"]["day"]) for c in run.calls] == (
        [(rid(1), day) for day in (0, 1, 1, 2, 3, 3, 4)] + [(rid(2), 5)] + [(rid(3), day) for day in range(6, T)])
    assert [[c[k] for k in SAID] for c in run.calls[:7]] == [[c[k] for k in SAID] for c in first]
    assert [c["charged_usd"] for c in run.calls[:8]] == [0] * 8 and [c["charged_usd"] for c in second.calls] == [0] * 7 + [0.125]


def test_calls_and_tokens_count_the_lines_from_file_and_the_cost_does_not(third):
    """10.4: "`api_calls` and the tokens count them, `calls_from_file` in `result.json` says how many they are, and `cost_usd` is what the
    retry itself booked." One reply costs 0.125, and the third run made 24 calls. The client's own totals agree with that."""
    _, _, run = third
    [e], result = run.episodes, run.result
    assert (len(run.asked), e["api_calls"], result["api_calls"]) == (24, 32, 32)
    assert result["calls_from_file"] == 8
    assert e["cost_usd"] == result["cost_usd"] == result["llm"]["charged_usd"] == 3.0
    assert result["llm"]["reported_usd"] + result["llm"]["reserved_usd"] == 3.0
    assert [e[k] for k in ("input_tokens", "output_tokens")] == [sum(c[k] or 0 for c in run.calls) for k in ("input_tokens", "output_tokens")]


def test_the_copy_of_the_log_is_made_in_one_step_before_the_first_day(lab, outage):
    """10.4: "Before its first day it copies what it will play from file into its own file"; the supplement, Y5: "in one step, so that half
    of it never stands as a file." So the log is never opened for writing while it lacks one of the seven lines."""
    lab.broke(1, "".join(outage[0][:7]), {"api_calls": 7})
    lab.note(1, arm="llm-A")
    what = lab.watches(LOG)
    run = lab.plays(2, env={"PYTHONPATH": str(lab.tree)})
    assert run.exit == 0, run.said
    assert [c["run_id"] for c in run.calls[:8]] == [rid(1)] * 7 + [rid(2)] and min(what()[0], default=7) >= 7


# ------------------------------------------------------------------ a finished episode
@pytest.fixture(scope="module")
def whole(tmp_path_factory):
    """A run that ended ok, with transport fallbacks on its last two days."""
    _, _, run = run_of(tmp_path_factory, "o" * (T - 2) + "ff")
    assert run.exit == 0, run.said
    return run


def again(lab, whole, code=0, gone=(), **other):
    """The run in this lab, with this exit code and without these files."""
    lab.starts(1, "llm-A", lab.argv("llm-A", (0,), "--cap-usd", "1000"), **lab.sha | other)
    for f in whole.folder.rglob("*"):
        if f.is_file():
            (lab.folder(1) / f.relative_to(whole.folder)).parent.mkdir(exist_ok=True)
            (lab.folder(1) / f.relative_to(whole.folder)).write_bytes(f.read_bytes())
    lab.ends(1, code)
    for name in gone:
        (lab.folder(1) / name).unlink()


def test_a_run_lost_after_its_record_asks_only_its_last_fallbacks_anew(lab, whole):
    """10.4: "If the process is lost after the record is written and before the run ends, the run is not ok. The episode falls under this
    section": all its days are on file, and in a retry the last transport fallbacks are asked anew."""
    again(lab, whole, code=1)
    lab.note(1, arm="llm-A", shown="exit:1")
    run = lab.plays(2)
    assert run.exit == 0, run.said
    assert (lab.orders(2), len(run.asked)) == ("1" * (T - 2) + "22", 2)


def carried(whole):
    """The log that a replay has copied from this run: its lines, with a charge of 0."""
    return "".join(json.dumps(c | {"charged_usd": 0.0, "cost_usd": 0.0, "run_charged_usd": 0.0}) + "\n" for c in whole.calls)


@pytest.mark.parametrize("before", [None, "ended before it had copied the log", "ended after it had copied the log"], ids=lambda x: x or "the first replay")
def test_an_episode_of_a_run_that_is_set_aside_is_played_to_its_last_day_without_a_call(lab, whole, before):
    """10.4: "An episode whose record and answers lie in files that still have their hash is played from file, as in a retry but to its last
    day, so that no call is new. A further run of such an episode does the same, however the one before it ended." The two transport
    fallbacks at its end stand. The record agrees with the old one, "`cost_usd` … apart". And the run, though it asked nothing, says that
    its model was a live one (7.1's stop 7; event 3640)."""
    again(lab, whole, gone=["trajectories/dev-calls__seed0.npz"])
    decision = lab.sets_aside(1)
    if before:
        lab.earlier(2, arm="llm-A", extra=("--cap-usd", "1000"), decision=decision, left={LOG: carried(whole)} if "after" in before else {}, **lab.sha)
        lab.note(2, arm="llm-A")
    n = 3 if before else 2
    run = lab.plays(n, **({} if before else {"decision": decision}))
    assert run.exit == 0, run.said
    assert (lab.orders(n), run.asked) == ("1" * (T - 2) + "00", [])
    [old], [new] = whole.episodes, run.episodes
    assert old | {"run_id": rid(n), "cost_usd": 0} == new
    assert (run.result["llm"]["mock"], run.result["api_calls"], run.result["calls_from_file"], run.result["cost_usd"]) == (False, 32, 32, 0)


@pytest.mark.parametrize("what", ["gone", "changed"])
def test_an_episode_whose_answers_are_gone_is_not_asked_anew(lab, whole, what):
    """10.4, on a run that is set aside: an episode whose answers do not lie in a file with its hash is played anew only "if the arm's answers
    repeat. Otherwise it is missing". A model's do not, so the runner refuses to play it, from that file or anew. (Corrected on 28 December:
    "changed" was an empty line at the end of the log, which the runner refuses whatever the sha256.)"""
    again(lab, whole, gone=[LOG] if what == "gone" else [])
    if what == "changed":
        changes_day_0(lab)
    run = lab.plays(2, decision=lab.sets_aside(1))
    assert run.exit and run.started == 0 and run.episodes is None and run.asked == []
    assert LOG in run.said
