"""T4.2, the prompted arm (experiments/arms/llm.py), its calls through the runner (experiments/evaluate.py) and
its prompt (prompts/llm.md): protocol 9.2 to 9.4, 4.7, 5.1 and 10.4; its official runs and the program that rebuilds
the logged prompts (experiments/llm_replay.py; T4.2a); every arm's run against the ledger's record of it (T4.2b). No test makes a network call: every reply comes from the
scripted double (experiments/llm_smoke.py), in a mock run or, for official runs, in the live sender's place."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np
import pytest
import simkit as K

import experiments.evaluate as ev
from experiments import llm_client as L
from experiments import llm_replay
from experiments.llm_smoke import CONFIG, EVERY_EVENT, Double
from storegym import text

PROMPT = (ev.ROOT / "prompts" / "llm.md").read_text()
GIVEN = CONFIG | {"prompt_text": PROMPT}  # what the runner gives the arm and keeps in result.json
FALLBACKS = ("fallback_days_transport", "fallback_days_timeout", "fallback_days_refusal", "fallback_days_parse")


# ------------------------------------------------------------------ the arm alone, with a scripted call()
class Calls:
    """The runner's call(messages, read) as the arm sees it: a str or None is an ok reply, anything in a
    1-tuple is an event that brought no reply to parse."""

    def __init__(self, *script):
        self.script, self.messages = iter(script), []

    def __call__(self, messages, read):
        self.messages.append(messages)
        item = next(self.script)
        if isinstance(item, tuple):
            return item[0]
        read(item)
        return "ok"


@pytest.fixture
def day():
    env = K.env_for(K.make_world(n=3, t=6, q_max=K.Q_KIT))
    obs, _ = env.reset(seed=0)
    for _ in range(2):  # prices off list, so that "yesterday's price" is not list
        obs, *_ = env.step({"price": np.array([2, 4, 5]), "order": np.array([1, 1, 1])})
    return env, obs


def arm(env, *script):
    call = Calls(*script)
    return ev.load_arm("llm-A").make(env.observation_space, env.action_space, 0, call=call, config=GIVEN), call


def reply(obs, notes="n", **skus):
    entries = {f"S{i + 1:02d}": {"price": f"{p:.2f}", "order": 2} for i, p in enumerate(obs["list_price"])}
    return json.dumps({"skus": entries | skus} | ({} if notes is None else {"notes": notes}))


def notes_sent(messages):
    return messages[1]["content"].split("\nYour notes:\n")[1]


def test_a_day_is_one_call_with_the_frozen_prompt_the_whole_observation_and_yesterdays_notes(day):
    env, obs = day
    act, call = arm(env, reply(obs, "first"), reply(obs, "second"))
    a = act(obs)
    act(obs)
    assert np.array_equal(a["price"], [5, 5, 5]) and np.array_equal(a["order"], [2, 2, 2])
    assert call.messages == [[{"role": "system", "content": PROMPT + "\n" + text.RULES},
                              {"role": "user", "content": text.render(obs) + "\nYour notes:\n" + notes}]
                             for notes in ("", "first")]


def test_event_names_come_from_the_configuration(day):
    env, obs = day
    call = Calls(reply(obs))
    ev.load_arm("llm-A").make(env.observation_space, env.action_space, 0, call=call,
                              config=GIVEN | {"event_names": ["Easter", "LaborDay"]})(obs)
    assert call.messages[0][1]["content"].startswith(text.render(obs, ["Easter", "LaborDay"]))


@pytest.mark.parametrize("item, field", [(("transport",), "fallback_days_transport"), (("timeout",), "fallback_days_timeout"),
                                         (("refusal",), "fallback_days_refusal"), ("I would rather not say.", "fallback_days_parse"),
                                         (None, "fallback_days_parse")])
def test_an_event_without_a_usable_reply_is_a_whole_day_fallback_counted_once_and_keeps_the_notes(day, item, field):
    """9.4: every SKU keeps yesterday's price and orders 0, under the event's own name only. The model wrote no
    notes that day, so the last ones it wrote stand."""
    env, obs = day
    act, call = arm(env, reply(obs, "keep me"), item, reply(obs))
    act(obs)
    a = act(obs)
    act(obs)
    assert np.array_equal(a["price"], [2, 4, 5]) and np.array_equal(a["order"], [0, 0, 0])
    assert {k for k, v in act.counts.items() if v} == {field} and act.counts[field] == 1
    assert notes_sent(call.messages[2]) == "keep me"


def test_unusable_fields_and_set_downs_are_counted_on_the_day_they_happen(day):
    env, obs = day
    act, _ = arm(env, reply(obs, S01={"price": "1.74 (x0.70)", "order": 1.5}, S02={"price": "5.00"},
                            S03={"price": "0.99", "order": 10**12}))
    a = act(obs)
    assert np.array_equal(a["price"], [2, 4, 5]) and np.array_equal(a["order"], [0, 0, K.Q_KIT])
    assert {k: v for k, v in act.counts.items() if v} == {"fallback_sku_fields": 3, "order_qmax_setdowns": 1}


@pytest.mark.parametrize("notes", ["word " * 3000, "1,2;3 " * 3000, "é" * 9000, "a" * 9000, " \n" * 9000])
def test_notes_over_the_cap_are_cut_to_the_longest_start_that_fits(day, notes):
    env, obs = day
    act, call = arm(env, reply(obs, notes), reply(obs))
    act(obs)
    act(obs)
    kept = notes_sent(call.messages[1])
    assert notes.startswith(kept) and text.count_tokens(kept) <= 2000 < text.count_tokens(notes)
    assert text.count_tokens(notes[:len(kept) + 1]) > 2000 and act.counts["notes_truncations"] == 1


def test_notes_at_the_cap_are_whole_and_missing_notes_are_empty(day):
    env, obs = day
    at_cap = "a " * 1999 + "a"
    assert text.count_tokens(at_cap) == 2000
    act, call = arm(env, reply(obs, at_cap), reply(obs, None), reply(obs))
    for _ in range(3):
        act(obs)
    assert notes_sent(call.messages[1]) == at_cap and notes_sent(call.messages[2]) == ""
    assert act.counts["notes_truncations"] == 0


def test_notes_with_half_an_emoji_do_not_stop_the_episode(day):
    r"""A JSON escape can give a lone surrogate, which UTF-8 cannot hold: the client could neither count nor hash
    it. It reaches the next message as "?"."""
    env, obs = day
    act, call = arm(env, reply(obs, "sold out \ud83d again"), reply(obs))
    act(obs)
    act(obs)
    assert notes_sent(call.messages[1]) == "sold out ? again" and act.counts["notes_truncations"] == 0


# ------------------------------------------------------------------ the prompt (9.2, env_spec 11 and 14.2)
def test_the_prompt_states_no_number_but_the_notes_cap():
    """No parameter value, episode length, date or level can be stated without a digit or a number word."""
    assert re.findall(r"\d[\d,.]*\d|\d", PROMPT) == ["2,000"]
    words = r"\b(two|three|four|five|six|seven|eight|nine|ten|twelve|twenty|thirty|fifty|ninety|hundred|thousand|half|twice|double)\b"
    assert not re.findall(words, PROMPT, re.IGNORECASE)


def test_the_prompt_names_nothing_that_is_hidden_from_every_arm():
    hidden = (r"episode", r"horizon", r"simulat", r"days? (left|remaining)", r"last day", r"final", r"\bend of (the|your)",
              r"\bM5\b", r"walmart", r"california|texas|wisconsin", r"\btest", r"\btrain", r"\bdev\b", r"shift", r"window",
              r"world", r"benchmark", r"experiment", r"oracle", r"score", r"poisson|binomial", r"seed")
    assert [h for h in hidden if re.search(h, PROMPT, re.IGNORECASE)] == []


def test_the_rules_text_is_the_wrappers_and_not_a_copy_that_tuning_could_change():
    assert not set(filter(None, text.RULES.splitlines())) & set(PROMPT.splitlines())


def test_the_prompt_gives_the_margin_tie_that_the_other_arms_designers_may_build_in():
    """env_spec 11, protocol 4.8 (prof-rl r1): the chain's estimate of an item's elasticity can be read off its
    list price and unit cost, so the prompt says how and never that it is unavailable. The rule in the prompt is
    checked against the kit's worlds, whose costs follow env_spec 5.2 at r = 1."""
    flat = " ".join(PROMPT.split())
    assert "the list price divided by (list price minus unit cost)" in flat and "not shown" not in flat
    skus = K.make_world(n=5)["skus"]
    for p, c, beta in zip(skus["list_price"], skus["unit_cost"], skus["elasticity"], strict=True):
        assert p / (p - c) == pytest.approx(-beta, rel=0.02)  # the unit cost is rounded to the cent


# ------------------------------------------------------------------ through the runner
@pytest.fixture
def play(tmp_path, monkeypatch):
    """play(plan, seeds, world) runs evaluate.main with the double, and gives the double and the run folder."""
    def go(plan, seeds=(0,), world=None, cap="50", tag="a", arm="llm-A", config=None):
        rd = tmp_path / f"run-{tag}"
        rd.mkdir()
        (tmp_path / "w.json").write_text(json.dumps(world or K.make_world(n=3, t=21)))
        (tmp_path / "llm.json").write_text(json.dumps(CONFIG | (config or {})))
        for k, v in {"RUN_DIR": rd, "RUN_ID": "R-t", "RUN_KIND": "dev", "WORLDS": "dev", "MOCK": "1", "SEED": "",
                     "CONFIG": tmp_path / "llm.json"}.items():
            monkeypatch.setenv(f"HARNESS_{k}", str(v))
        double = plan if isinstance(plan, Double) else Double(plan)
        go.rd = rd
        ev.main(["--arm", arm, "--world", str(tmp_path / "w.json"), "--seeds", *map(str, seeds),
                 *(["--cap-usd", cap] if cap else [])], send=double, sleep=lambda s: None)
        return double, rd
    return go


def jsonl(path):
    return [json.loads(x) for x in path.read_text().splitlines()]


def result(rd):
    return json.loads((rd / "result.json").read_text())


def check_messages(double, calls, world):
    """Protocol 9.2, 9.3 on every attempt of every day: the messages sent are the frozen prompt, the rendering of
    the observation that a second simulator gives for the replies in the log, and the notes those replies left."""
    for body, (c, messages) in zip(double.bodies, llm_replay.prompts(GIVEN, world, 0, calls), strict=True):
        assert body["messages"] == messages, c["context"]


def check_every_event(e, calls, days):
    """The episode record against the plan EVERY_EVENT and against the log it came from."""
    assert {k: e[k] for k in FALLBACKS} == dict.fromkeys(FALLBACKS, 1) and e["fallback_days_exception"] == 0
    assert (e["fallback_sku_fields"], e["order_qmax_setdowns"], e["notes_truncations"]) == (3, 1, 1)
    assert e["price_clips"] == 1 and e["order_clips"] >= 2 and e["served_model_mismatches"] == 0
    assert e["api_calls"] == len(calls) == days + 2  # two retries after a transport error
    assert e["input_tokens"] == sum(c["input_tokens"] or 0 for c in calls) > 0
    assert e["output_tokens"] == sum(c["output_tokens"] or 0 for c in calls) > 0
    assert e["cost_usd"] == pytest.approx(sum(c["charged_usd"] for c in calls)) and e["cost_usd"] > 0


def test_an_episode_with_every_event_of_9_4_fills_the_record_every_other_arm_has(play):
    _, rd = play(EVERY_EVENT)
    [e], calls = jsonl(rd / "episodes.jsonl"), jsonl(rd / "llm_calls.jsonl")
    check_every_event(e, calls, 21)
    other = ev.play("naive", K.make_world(n=3, t=21), 0, kind="dev", run_id="R-t", campaign=None)["summary"]
    assert list(e) == list(other) and (e["arm"], e["days_run"], e["run_id"]) == ("llm-A", 21, "R-t")
    res = result(rd)
    assert res["metrics"] == {"episodes": 1, "store_days": 21} and res["api_calls"] == e["api_calls"]
    assert res["cost_usd"] == 0 and res["llm"]["charged_usd"] == pytest.approx(e["cost_usd"])  # a mock run books nothing
    assert res["llm_config"] == GIVEN and res["prompt_file_sha256"] == L._sha(PROMPT)
    assert res["playing"] is None and res["not_started"] == []


def test_the_log_holds_what_the_parser_made_of_each_reply_and_the_message_can_be_rebuilt(play):
    """One line per attempt, labelled by world, seed and day; the outcome in the reply's own line (D-0192); and
    the logged hash is that of the frozen prompt, the day's rendered observation and the notes."""
    double, rd = play(["ok", "drop", "ok", "fields"])
    calls = jsonl(rd / "llm_calls.jsonl")
    assert [(c["context"]["day"], c["attempt"]) for c in calls][:5] == [(0, 1), (1, 1), (1, 2), (2, 1), (3, 1)]
    assert {(c["context"]["world_id"], c["context"]["seed"], c["context"]["purpose"]) for c in calls} == {("small-0", 0, "daily")}
    assert calls[0]["outcome"]["parsed"] and calls[1]["outcome"] is None
    assert calls[3]["outcome"]["price_unusable"] == ["S01"] and calls[3]["outcome"]["order_unusable"] == ["S02", "S03"]
    obs, _ = K.env_for(K.make_world(n=3, t=21)).reset(seed=0)
    msgs = [{"role": "system", "content": PROMPT + "\n" + text.RULES},
            {"role": "user", "content": text.render(obs) + "\nYour notes:\n"}]
    assert calls[0]["prompt_sha256"] == L.prompt_sha256(msgs) and double.bodies[0]["messages"] == msgs


def test_the_same_actions_give_the_same_record_as_any_other_arm(play):
    """The double orders one case of everything at list; a rollout of that policy gives the same aggregates."""
    _, rd = play(["one case"] * 21)
    w = K.make_world(n=3, t=21)
    env = K.env_for(w)
    K.rollout(env, K.const_policy(5, 1), 0, 21)
    want = ev.summarize(env.episode_record(), w, arm="llm-A", kind="dev", run_id="R-t", campaign=None)
    [e] = jsonl(rd / "episodes.jsonl")
    # the rollout declares no worlds and reads no world file
    model = {*ev.MODEL_COUNTS, "cost_usd", "order_qmax_setdowns", "declared_worlds", "world_sha256"}
    assert {k: v for k, v in e.items() if k not in model} == {k: v for k, v in want.items() if k not in model}


def test_nothing_passes_from_one_episode_to_the_next(play, monkeypatch):
    """4.7: the second episode's records and prompts are those of the same episode played alone, and the arm's
    process holds neither the run folder nor the API key."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "not-a-key")
    envs, popen = [], subprocess.Popen
    monkeypatch.setattr(ev.subprocess, "Popen", lambda cmd, env=None, **kw: ("--episode" in cmd and envs.append(env))
                        or popen(cmd, env=env, **kw))  # the runner also asks ./h what it is, which is no episode
    _, both = play([], seeds=(0, 1), tag="both")
    _, alone = play([], seeds=(1,), tag="alone")
    assert jsonl(both / "episodes.jsonl")[1] == jsonl(alone / "episodes.jsonl")[0]
    sha = [[c["prompt_sha256"] for c in jsonl(rd / "llm_calls.jsonl")] for rd in (both, alone)]
    assert len(sha[0]) == 42 and sha[0][21:] == sha[1]
    assert len(envs) == 3 and not any({"HARNESS_RUN_DIR", "OPENROUTER_API_KEY"} & set(e) for e in envs)


def test_the_prompt_and_the_configuration_played_are_the_ones_recorded_even_if_the_files_change(play, tmp_path):
    """prof-rl r1: both files are read once. An edit between two episodes changes neither what the second one
    plays nor what result.json says was played."""
    prompt = tmp_path / "prompt.md"
    prompt.write_text("The first prompt.")

    class Editor(Double):
        def __call__(self, body, timeout_s):
            if len(self.bodies) == 10:  # during the first episode
                prompt.write_text("Another prompt.")
                (tmp_path / "llm.json").write_text(json.dumps(config | {"event_names": ["Easter", "LaborDay"]}))
            return super().__call__(body, timeout_s)

    config = CONFIG | {"prompt": str(prompt)}
    double, rd = play(Editor([]), seeds=(0, 1), config=config)
    assert prompt.read_text() == "Another prompt." and len(double.bodies) == 42
    assert {b["messages"][0]["content"] for b in double.bodies} == {"The first prompt.\n" + text.RULES}
    assert not any("LaborDay" in b["messages"][1]["content"] for b in double.bodies)
    assert result(rd)["prompt_file_sha256"] == L._sha("The first prompt.")
    assert result(rd)["llm_config"] == config | {"prompt_text": "The first prompt."}


def test_a_reply_from_another_model_ends_the_run_as_an_infrastructure_failure_not_a_fallback_day(play, tmp_path):
    """9.4, 10.4: the reply is neither played nor replaced by a fallback. The finished episode stands, the failed
    one has no record, and result.json says what happened and which episodes were never started."""
    with pytest.raises(ev.InfrastructureFailure, match="10.4"):
        play(["ok"] * 24 + ["other model"], seeds=(0, 1, 2, 3))
    assert [e["eval_seed"] for e in jsonl(play.rd / "episodes.jsonl")] == [0]
    res, w = result(play.rd), str(tmp_path / "w.json")
    assert "metrics" not in res and res["api_calls"] == 25
    assert res["infrastructure_failure"] == {
        "cause": "served-model mismatch (protocol 9.4, 10.4)", "world_id": "small-0", "seed": 1, "day": 3,
        "served_model_mismatches": 1, "frozen": CONFIG["served"], "served": ["lab/other", CONFIG["served"][1]]}
    assert res["playing"] == {"world": w, "seed": 1}
    assert res["not_started"] == [{"world": w, "seed": 2}, {"world": w, "seed": 3}]
    assert jsonl(play.rd / "llm_calls.jsonl")[-1]["served_mismatch"] is True


@pytest.mark.parametrize("days, limit", [(180, 18), (30, 3)])
def test_a_provider_outage_is_an_infrastructure_failure_from_the_first_day_past_the_limit(play, days, limit):
    """10.4: transport fallbacks on more than 18 of 180 days, a tenth of an episode of another length (D-0264). At
    the limit the episode is an ordinary one. Past it the runner stops there, so no profit exists to look at. The
    days need not be consecutive, and a retry that brings a reply is no fallback."""
    w = K.make_world(n=3, t=days)
    failing = ["drop", "drop", "drop", "ok"]  # a transport fallback, then a day saved by its retry
    _, rd = play(failing * limit, world=w, tag="at-the-limit", cap="99")
    [e] = jsonl(rd / "episodes.jsonl")
    assert (e["days_run"], e["fallback_days_transport"]) == (days, limit) and "infrastructure_failure" not in result(rd)
    with pytest.raises(ev.InfrastructureFailure, match="outage"):
        play(failing * (limit + 1), world=w, tag="past-it", cap="99")
    res = result(play.rd)
    assert res["infrastructure_failure"] == {"cause": "provider outage (protocol 10.4)", "world_id": "small-0", "seed": 0,
                                             "day": 2 * limit, "fallback_days_transport": limit + 1, "days": days}
    assert "metrics" not in res and not jsonl(play.rd / "episodes.jsonl")


def test_timeouts_refusals_and_unreadable_replies_are_never_an_outage(play):
    """10.4: they are the model's behaviour, however many there are. A retry that times out is transport (D-0209)."""
    _, rd = play(["late"] * 60 + ["refusal"] * 30 + ["prose"] * 30 + ["drop", "late"] * 18, world=K.make_world(n=3, t=180), cap="99")
    [e] = jsonl(rd / "episodes.jsonl")
    assert {k: e[k] for k in FALLBACKS} == {"fallback_days_transport": 18, "fallback_days_timeout": 60,
                                            "fallback_days_refusal": 30, "fallback_days_parse": 30}


@pytest.mark.parametrize("reserves, ends", [(38, "InfrastructureFailure"), (37, "BudgetExceeded")])
def test_a_full_outage_ends_as_one_if_the_cap_leaves_38_reserves_for_it(play, reserves, ends):
    """Each failed attempt that was sent books its reserve (D-0226), 0.25 USD here, and 19 days fail twice each."""
    with pytest.raises(RuntimeError) as e:
        play(["drop"] * 40, world=K.make_world(n=3, t=180), cap=str(reserves * 0.25))
    assert type(e.value).__name__ == ends and not jsonl(play.rd / "episodes.jsonl")


def test_mismatches_are_null_when_no_served_name_is_frozen_yet(play):
    _, rd = play(["other model"], config={"served": None})
    assert jsonl(rd / "episodes.jsonl")[0]["served_model_mismatches"] is None


def test_the_budget_stop_ends_the_run_and_finished_episodes_stand(play):
    """10.5. Each call books 0.125 and reserves 0.25, so 3.0 pays for one 21-day episode and 2 or 3 calls more."""
    with pytest.raises(L.BudgetExceeded):
        play([], seeds=(0, 1), cap="3.0")
    res = result(play.rd)
    assert len(jsonl(play.rd / "episodes.jsonl")) == 1 and "metrics" not in res and res["llm"]["budget_stop"] is True
    assert res["playing"]["seed"] == 1 and "infrastructure_failure" not in res


def test_an_arms_own_error_is_in_its_log_and_the_run_says_where(play):
    """What an arm prints, its traceback too, can show single items of a store built from M5. So it stays out of the run's
    output, which git keeps (D-0307)."""
    with pytest.raises(RuntimeError, match="ended early") as e:
        play([], config={"event_names": ["only one name"]})
    said, log = "".join(e.value.__notes__), (play.rd / "blobs" / "arm.log").read_text()
    assert log.startswith("== w.json, seed 0\n") and "D-0143" in log and "D-0143" not in said and "blobs/arm.log" in said
    assert not jsonl(play.rd / "episodes.jsonl")


@pytest.mark.parametrize("kw, error", [({"cap": None}, "cap-usd"), ({"arm": "llm-A-practice"}, "not built")])
def test_a_run_without_a_cap_or_of_an_arm_not_built_yet_is_refused_before_any_call(play, capfd, kw, error):
    with pytest.raises((SystemExit, RuntimeError)) as e:
        play([], **kw)
    said = "".join(getattr(e.value, "__notes__", [])) + capfd.readouterr().err
    assert error in said and not (play.rd / "llm_calls.jsonl").exists()


def test_a_world_with_real_events_is_refused_without_the_event_names(play):
    """D-0143: only the small configurations print E1..E_cat; codes in a real store's text would weaken the arm."""
    with pytest.raises(RuntimeError, match="ended early") as e:
        play([], world=K.make_world(n=3, t=21, family="dev", world_id="dev-x"))
    assert "event_names" in "".join(e.value.__notes__)


def test_a_180_day_episode_at_the_reference_size_with_every_event(play):
    w = K.official_size_world()
    double, rd = play(EVERY_EVENT, world=w)
    [e], calls = jsonl(rd / "episodes.jsonl"), jsonl(rd / "llm_calls.jsonl")
    assert (e["days_run"], e["sku_days"]) == (180, 9000)
    check_every_event(e, calls, 180)
    check_messages(double, calls, w)  # every day, so nothing is ever cut or added
    # The double's notes count its mornings, from day 2 (day 1's long notes hold no count) to day 178, the last
    # whose notes are sent, less the 4 whole-day fallbacks, which wrote none and lost none.
    assert notes_sent(double.bodies[-1]["messages"]) == f"mornings noted: {178 - 1 - 4}"


# ------------------------------------------------------------------ official runs (T4.2a; D-0264, D-0265, D-0274)
OWN, OTHER, ELSEWHERE = "configs/llm/llm-A.json", "configs/llm/other.json", "configs/llm-A.json"
CODE = ("experiments/arms/llm.py", "experiments/evaluate.py", "experiments/llm_client.py", "src/storegym/text.py")
CODE_ROOT = ev.ROOT


def h(lab, *args, ok=True):
    out = subprocess.run([lab / "h", *map(str, args)], cwd=lab, capture_output=True, text=True, check=False)
    assert (out.returncode == 0) is ok, out.stdout + out.stderr
    return out.stdout


def append(lab, event, **data):
    """An event written straight into the throwaway lab's ledger."""
    subprocess.run([sys.executable, "-c", "import harness, json, sys; harness.append(sys.argv[1], 'lead', json.loads(sys.argv[2]))",
                    event, json.dumps(data)], cwd=lab / "tools", check=True)


@pytest.fixture
def lab(tmp_path, monkeypatch):
    """A throwaway lab: the real harness with a ledger of its own (as tests/harness makes one), src, the model arms' code
    and naive's, the prompt, llm-A's and llm-B's configurations and another model's, once under llm-A's file name in another folder."""
    lab = (tmp_path / "lab").resolve()
    for d in ("tools", "harness", "src"):
        shutil.copytree(ev.ROOT / d, lab / d, ignore=shutil.ignore_patterns("ledger", "state.json", "status.html", ".*", "__pycache__"))
    for d in ("harness/ledger", "configs/llm", "docs"):
        (lab / d).mkdir(parents=True)
    for f in ("h", ".gitignore", "prompts/llm.md", "configs/llm/scripted.json", "experiments/arms/naive.py", *CODE,  # .gitignore: event 3692
              "experiments/__init__.py", "experiments/llm_smoke.py"):  # a package of its own (D-0406), so nothing of ours comes from the checkout
        (lab / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ev.ROOT / f, lab / f)
    for f in (OWN, "configs/llm/llm-B.json"):
        (lab / f).write_text(json.dumps(CONFIG))
    for f in (OTHER, ELSEWHERE):
        (lab / f).write_text(json.dumps(CONFIG | {"model": "lab/other", "served": ["lab/other", "Scripted"]}))
    (lab / "prompts/other.md").write_text("Another prompt.")
    for k, v in {"HARNESS_HOME": lab, "HARNESS_KEY_FILE": lab / "none", "PYTHONPATH": CODE_ROOT, "OPENROUTER_API_KEY": "not-a-key"}.items():
        monkeypatch.setenv(k, str(v))
    h(lab, "init", "--actor", "lead")
    return lab


@pytest.fixture
def official(lab, tmp_path, monkeypatch):
    """official(plan) is an official run of llm-A in the throwaway lab, by default with arm:llm-A frozen there. The double
    stands in the live sender's place, because outside a mock run the client takes no other sender. filed changes what
    the ledger says of the run (None: it has no record), and env what the command sets for itself after that."""
    monkeypatch.setattr(ev, "ROOT", lab)

    def go(plan=(), seeds=(0,), worlds=1, arm="llm-A", config=OWN, prompt="prompts/llm.md", frozen=(OWN, "prompts/llm.md"),
           code=CODE, after=lambda lab: None, rd="lab/results/R-t", filed=(), env=(), campaign=None):
        go.rd, go.double = tmp_path / rd, Double(plan)
        go.rd.mkdir(parents=True)
        files = [tmp_path / f"w{i}.json" for i in range(worlds)]
        for i, f in enumerate(files):
            f.write_text(json.dumps(K.make_world(n=3, t=21, world_id=f"small-{i}")))
        (lab / OWN).write_text(json.dumps(CONFIG | {"prompt": prompt}))
        for k, v in {"RUN_DIR": go.rd, "RUN_ID": "R-t", "RUN_KIND": "official", "WORLDS": "dev", "MOCK": "0", "SEED": "",
                     "CONFIG": config, **dict(env)}.items():
            monkeypatch.setenv(f"HARNESS_{k}", str(v))
        if filed is not None:
            start = {"run_id": "R-t", "arm": arm, "kind": "official", "mock": False, "worlds": "dev", "campaign": None,
                     "config_sha": hashlib.sha256((lab / config).read_bytes()).hexdigest(), **dict(filed)}
            append(lab, "run_start", **start)
        if frozen:
            h(lab, "freeze", "add", "arm:llm-A", "--actor", "lead", "--paths", *frozen, *code)
        after(lab)
        mock = dict(env).get("MOCK") == "1"
        if not mock:
            monkeypatch.setattr(L, "openrouter", go.double)
        ev.main(["--arm", arm, "--world", *map(str, files), "--seeds", *map(str, seeds), "--cap-usd", "50",
                 *(["--campaign", campaign] if campaign else [])],
                sleep=lambda s: None, **({"send": go.double} if mock else {}))
        return go.rd
    return go


@pytest.mark.parametrize("after", [lambda lab: None, lambda lab: moved(lab / "results", lab.parent / "store")], ids=["", "results is a link"])
def test_an_official_run_plays_its_one_episode_with_the_frozen_files_of_its_label(official, after):
    rd = official(after=after)
    [e] = jsonl(rd / "episodes.jsonl")
    assert (e["arm"], e["days_run"], e["api_calls"]) == ("llm-A", 21, 21) and len(official.double.bodies) == 21
    assert [f.name for f in (rd / "trajectories").iterdir()] == ["small-0__seed0.npz"]
    assert result(rd)["llm_config"] == GIVEN and result(rd)["metrics"]["episodes"] == 1


@pytest.mark.parametrize("filed", [{"arm": "smoke", "kind": "smoke", "mock": True}, {"kind": "dev"}], ids=["mock", "live dev"])
def test_the_rules_of_official_runs_bind_no_other_run_and_a_mock_run_may_carry_any_label(official, filed):
    official(filed=filed, frozen=(), env={"RUN_KIND": filed["kind"], "MOCK": str(int("mock" in filed))})
    assert len(official.double.bodies) == 21


@pytest.mark.parametrize("plan, seeds", [(["ok"] * 3 + ["other model"], (0,)), (["drop"] * 6, (0,)), (["ok"] * 24 + ["other model"], (0, 1))])
def test_no_finished_episode_sits_in_an_official_run_that_ends_as_failed(official, plan, seeds):
    """T4.2a (1): the harness lets no claim rest on a failed run, nor on an analysis of one. The third run would stop
    in its second episode, so it may not start."""
    with pytest.raises((RuntimeError, SystemExit)):
        official(plan, seeds=seeds)
    assert not list(official.rd.glob("trajectories/*")) and not any(f.read_text() for f in official.rd.glob("episodes.jsonl"))


@pytest.mark.parametrize("case, says", [
    ({"seeds": (0, 1)}, "one episode"),
    ({"worlds": 2}, "one episode"),
    ({"config": OTHER}, OWN),  # committed, and naming another model
    ({"arm": "llm-B"}, "configs/llm/llm-B.json"),  # llm-A's files under another label
    ({"prompt": "prompts/other.md"}, "prompts/other.md"),  # llm-A's own configuration names a prompt outside the freeze
    ({"frozen": ("prompts/llm.md",)}, OWN),
    ({"frozen": ()}, OWN),
    ({"code": ()}, ", ".join(CODE)),
    ({"after": lambda lab: (lab / "prompts/llm.md").write_text("Edited after the freeze.")}, "prompts/llm.md"),
    # the runner of a git worktree, whose files the harness does not check; the ledger and the run's folder are the lab's
    ({"after": lambda lab: setattr(ev, "ROOT", shutil.copytree(lab, lab.parent / "worktree"))}, "main checkout"),
    ({"config": ELSEWHERE}, OWN),
    ({"frozen": (), "after": lambda lab: h(lab, "freeze", "add", "arm:llm-B", "--actor", "lead", "--paths", OWN, "prompts/llm.md", *CODE)}, OWN),
    ({"filed": {"arm": "llm-B"}}, "arm llm-B, not llm-A"),
    ({"filed": {"arm": "pilot", "kind": "dev"}, "env": {"RUN_KIND": "dev"}}, "arm pilot, not llm-A"),
    ({"filed": {"kind": "dev"}}, "kind dev, not official"),
    ({"env": {"RUN_KIND": "dev"}}, "kind official, not dev"),
    ({"env": {"RUN_KIND": "dev", "CONFIG": OTHER}}, "kind official, not dev"),
    ({"filed": {"config_sha": "0" * 64}}, "config_sha " + "0" * 64),
    ({"env": {"MOCK": "1", "RUN_ID": "R-other"}}, "mock False, not True"),  # the folder tells which run it is
    ({"filed": {"kind": "dev", "mock": True}, "env": {"RUN_KIND": "dev"}}, "mock True, not False"),  # it would spend
    ({"env": {"RUN_ID": "R-other"}}, "run_id R-t, not R-other"),
    ({"filed": None, "rd": "own"}, "run_id None, not R-t"),  # a live model never plays without a record, a test's folder or not
], ids=["two seeds", "two worlds", "another configuration", "another label", "prompt outside the freeze",
        "configuration not frozen", "no freeze", "code not frozen", "edited after the freeze", "worktree",
        "own file name in another folder", "frozen under another label", "filed under another label",
        "live dev run filed under another label", "kind raised", "kind lowered", "kind lowered and configuration changed",
        "configuration changed", "mock inside the command", "live inside the command", "run id changed", "no record"])
def test_an_official_run_is_refused_before_any_call(official, capfd, case, says):
    """T4.2a (1) and (2)."""
    with pytest.raises(SystemExit) as e:
        official(**case)
    assert e.value.code == 2 and says in capfd.readouterr().err
    assert official.double.bodies == [] and not list(official.rd.iterdir())


def moved(path, to):
    """path moves, and a link to its new place stays behind."""
    to.parent.mkdir(parents=True, exist_ok=True)
    path.symlink_to(path.rename(to))


DIFFER = {"kind": ({"filed": {"kind": "tune"}}, "kind tune, not official"),
          "worlds": ({"env": {"WORLDS": "test"}}, "worlds dev, not test"),
          "worlds, in a dev run": ({"filed": {"kind": "dev", "worlds": "train"}, "env": {"RUN_KIND": "dev"}}, "worlds train, not dev"),
          "ended": ({"filed": {"kind": "dev"}, "env": {"RUN_KIND": "dev"},
                     "after": lambda lab: append(lab, "run_end", run_id="R-t", exit=1, seconds=0, files={})}, "the ledger has ended 20"),
          "campaign only filed": ({"filed": {"campaign": "tier1"}}, "campaign tier1, not None"),
          "campaign only played": ({"campaign": "tier1"}, "campaign None, not tier1"),
          "mock": ({"env": {"MOCK": "1"}}, "mock False, not True"),
          "run id": ({"env": {"RUN_ID": "R-other"}}, "run_id R-t, not R-other"),
          "arm": ({"filed": {"arm": "basestock"}}, "arm basestock, not "),
          "no record": ({"filed": None}, "run_id None, not R-t"),
          "no record, dev": ({"filed": None, "env": {"RUN_KIND": "dev", "WORLDS": ""}}, "run_id None, not R-t"),  # as --remote
          "no record, test worlds": ({"filed": None, "env": {"WORLDS": "test"}, "rd": "own"}, "worlds None, not test"),
          "no record, shift worlds": ({"filed": None, "env": {"WORLDS": "shift"}, "rd": "own"}, "worlds None, not shift"),
          # folders that are not the run's own; the harness files what lands in the first five under a run (T4.2b r1)
          "in the run's folder": ({"rd": "lab/results/R-t/x"}, "run_id None, not R-t"),
          "in the run's folder, mock": ({"rd": "lab/results/R-t/x", "env": {"MOCK": "1"}}, "run_id None, not R-t"),
          "in another run's, under this run's id": ({"rd": "lab/results/R-a/R-t"}, "run_id None, not R-t"),
          "in another run's, in a folder called results": ({"rd": "lab/results/R-a/results/R-t"}, "run_id None, not R-t"),
          "in the run's, by the name RESULTS": ({"rd": "lab/RESULTS/R-t/x"}, "run_id None, not R-t"),  # the same folder on macOS
          "results itself": ({"rd": "lab/results"}, "run_id None, not R-t"),
          # T4.2c: the run's own folder is in the results folder of the lab whose ledger is read, wherever links lead
          "in a results folder that is not the lab's": ({"rd": "elsewhere/results/R-t"}, "run_id None, not R-t"),
          "in the run's folder, by a link from outside": ({"rd": "own", "after": lambda lab: moved(lab.parent / "own", lab / "RESULTS/R-t/x")},
                                                          "run_id None, not R-t"),  # only the place it leads to shows the name
          "in the run's folder, itself a link to a place outside": ({"after": lambda lab: moved(lab / "results/R-t", lab.parent / "far/R-t")},
                                                                    "run_id None, not R-t"),
          "arm, where results is a link": ({"filed": {"arm": "basestock"}, "after": lambda lab: moved(lab / "results", lab.parent / "store")},
                                           "arm basestock, not "),
          "in the run's folder, by the place results links to": ({"rd": "store/R-t/x", "after": lambda lab: (lab / "results").symlink_to(lab.parent / "store")},
                                                                 "run_id None, not R-t")}


@pytest.mark.parametrize("arm", ["llm-A", "naive"])
@pytest.mark.parametrize("what", DIFFER)
def test_a_run_of_any_arm_is_refused_when_it_is_not_what_the_ledger_says(official, capfd, arm, what):
    """T4.2b (1) and (2): the seal and the harness's once-per-arm count both rest on these values."""
    case, says = DIFFER[what]
    with pytest.raises(SystemExit) as e:
        official(arm=arm, **case)
    assert e.value.code == 2 and says in capfd.readouterr().err
    assert official.double.bodies == [] and not list(official.rd.iterdir())


def test_a_run_of_another_arm_that_is_what_the_ledger_says_plays(official):
    rd = official(arm="naive", frozen=(), seeds=(0, 1), campaign="c", filed={"campaign": "c"})
    assert [(e["arm"], e["campaign"], e["declared_worlds"]) for e in jsonl(rd / "episodes.jsonl")] == [("naive", "c", "dev")] * 2


def test_no_command_opens_the_test_seal_for_a_run_filed_otherwise_under_the_real_harness(lab, tmp_path):
    """integrity-auditor's second finding on T4.2a r3: a tuning run whose command calls itself official and declares test
    worlds. A --remote run has no record while it runs, so it is refused too."""
    def run(family, *env, ok, remote=(), kind="tune"):
        (tmp_path / "w.json").write_text(json.dumps(K.make_world(n=3, t=21, family=family, world_id=f"{family}-kit")))
        rid = h(lab, "run", "exec", *remote, "--actor", "run-operator", "--arm", "naive", "--kind", kind, "--worlds", "dev", "--",
                "env", *env, sys.executable, "-m", "experiments.evaluate", "--arm", "naive", "--world", tmp_path / "w.json", "--seeds", 0,
                ok=ok).split()[0]
        return lab / "results" / rid

    assert len(jsonl(run("dev", ok=True) / "episodes.jsonl")) == 1
    for rd, says in ((run("test", "HARNESS_RUN_KIND=official", "HARNESS_WORLDS=test", ok=False), "kind tune, not official; the ledger has worlds dev, not test"),
                     (run("dev", ok=False, remote=["--remote"], kind="dev"), "run_id None, not R-")):
        assert says in (rd / "stdout.log").read_text() and {f.name for f in rd.iterdir()} <= {"stdout.log", "run_manifest.json"}


def test_a_sealed_world_is_played_only_in_a_live_official_run_that_declares_it(lab, tmp_path):
    """test-engineer's probes 5, 6 and 8 on T4.2b r1, with the real ./h: the episode's process started by hand, inside a
    tuning run or from a plain shell, and the runner in the folder of an official run that has ended. A live run's ID opens
    nothing for another arm or campaign than its own (T4.2b r2)."""
    (lab / "docs/protocol.md").write_text("protocol")
    for args in (["init"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-m", "lab"]):
        subprocess.run(["git", *args], cwd=lab, capture_output=True, check=True)
    for name, path in (("protocol", "docs/protocol.md"), ("sim", "src"), ("test-worlds", "docs/protocol.md"), ("arm:naive", "experiments/arms/naive.py")):
        h(lab, "freeze", "add", name, "--actor", "lead", "--paths", path)
    append(lab, "gate_pass", id="G2")
    play = ["--arm", "naive", "--world", str(tmp_path / "w.json"), "--seeds", "0", "--campaign", "c"]
    runner, by_hand = [sys.executable, "-m", "experiments.evaluate"], ["sh", "-c", 'echo "$1" | "$2" -m experiments.evaluate --episode', "sh"]
    sealed = {"HARNESS_RUN_KIND": "official", "HARNESS_WORLDS": "test"}

    def episode(*args):
        """The episode's process started without the runner: it reads what it plays (T4.2d)."""
        return [*by_hand, json.dumps({"argv": [*play, *args]}), sys.executable]

    def run(kind, worlds, *cmd, ok):
        rid = h(lab, "run", "exec", "--actor", "run-operator", "--arm", "naive", "--kind", kind, "--worlds", worlds, "--config", OWN,
                "--campaign", "c", "--", *cmd, ok=ok).split()[0]
        return lab / "results" / rid

    for family, shift in (("shift", {"factor": "s_c", "value": 3 / 7}), ("test", None)):
        (tmp_path / "w.json").write_text(json.dumps(K.make_world(n=3, t=21, family=family, world_id=f"{family}-kit", shift=shift)))
        [e] = jsonl(run("official", family, *runner, *play, ok=True) / "episodes.jsonl")
        assert (e["world_family"], e["declared_worlds"], e["days_run"]) == (family, family, 21)
    log = (run("tune", "dev", "env", *(f"{k}={v}" for k, v in sealed.items()), *episode(), ok=False) / "stdout.log").read_text()
    assert "the ledger has kind tune, not official; the ledger has worlds dev, not test" in log

    ended = run("official", "test", "false", ok=False)
    append(lab, "run_start", run_id="R-live", arm="naive", kind="official", mock=False, worlds="test", campaign="c")
    shell = {k: v for k, v in os.environ.items() if not k.startswith("HARNESS_") or k in ("HARNESS_HOME", "HARNESS_KEY_FILE")} | sealed
    for cmd, env, says in ((episode(), {}, "kind None, not official"), (episode(), {"HARNESS_WORLDS": "shift"}, "worlds None, not shift"),
                           (episode(), {"HARNESS_RUN_ID": ended.name}, "the ledger has ended 20"),
                           (episode("--arm", "heuristic"), {"HARNESS_RUN_ID": "R-live"}, "refused: the ledger has arm naive, not heuristic\n"),
                           (episode("--campaign", "d"), {"HARNESS_RUN_ID": "R-live"}, "refused: the ledger has campaign c, not d\n"),
                           (episode("--arm", "heuristic"), {"HARNESS_RUN_ID": "R-live", "HARNESS_MOCK": "1"},  # where no arm is compared
                            "refused: the ledger has mock False, not True\n"),
                           ([*runner, *play], {"HARNESS_RUN_ID": ended.name, "HARNESS_RUN_DIR": str(ended)}, "the ledger has ended 20")):
        out = subprocess.run(cmd, cwd=lab, env=shell | env, capture_output=True, text=True, check=False)
        assert (out.returncode, out.stdout) == (2, "") and says in out.stderr
    assert [f.name for f in ended.iterdir()] == ["stdout.log"]


@pytest.mark.parametrize("arm, file", [("llm-A", "text.py"), ("naive", "new.py"), ("naive", "assign.py")])
def test_an_official_run_of_any_arm_is_refused_while_the_installed_storegym_is_not_src(official, lab, capfd, arm, file):
    """The harness checks the files under src, and the runner plays the installed package: here a changed file, one that
    was never installed, and one left over in the installed package."""
    if file == "assign.py":
        (lab / "src/storegym" / file).unlink()
    else:
        with open(lab / "src/storegym" / file, "a") as f:
            f.write("# another version\n")
    with pytest.raises(SystemExit) as e:
        official(arm=arm)
    assert e.value.code == 2 and f"differs from src/storegym in {file}" in capfd.readouterr().err
    assert official.double.bodies == [] and not list(official.rd.iterdir())


def test_under_the_real_harness_a_finished_official_episode_backs_a_claim_and_a_swap_is_refused(lab, tmp_path):
    """integrity-auditor's questions 1 and 2, with ./h itself: the episode's run and an analysis of it carry a claim. These
    end before any call: a committed configuration naming another model; two episodes; llm-B played in a run filed as
    llm-A; HARNESS_ variables set inside the command, with the double, or with a test world (T4.2a r3); an older
    storegym on the path, first for both processes, then only for the episode's, which runs in a folder of its own."""
    world, sealed = tmp_path / "w.json", tmp_path / "sealed.json"
    world.write_text(json.dumps(K.make_world(n=3, t=21)))
    sealed.write_text(json.dumps(K.make_world(n=3, t=21, family="test", world_id="test-kit")))
    (lab / "docs/protocol.md").write_text("protocol")
    for args in (["init"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-m", "lab"]):
        subprocess.run(["git", *args], cwd=lab, capture_output=True, check=True)
    for name, *paths in (("protocol", "docs/protocol.md"), ("sim", "src"), ("test-worlds", "docs/protocol.md"), ("arm:llm-A", OWN, "prompts/llm.md", *CODE),
                         ("arm:llm-B", "configs/llm/llm-B.json", "prompts/llm.md", *CODE)):
        h(lab, "freeze", "add", name, "--actor", "lead", "--paths", *paths)
    play = """if True:
        import os, sys
        from experiments import evaluate, llm_client
        from experiments.llm_smoke import Double
        if os.environ["HARNESS_MOCK"] == "1":
            evaluate.main(sys.argv[1:], send=Double([]))
        else:
            llm_client.openrouter = Double([])
            evaluate.main(sys.argv[1:])"""

    def run(config, *seeds, ok, arm="llm-A", env=(), world=world):
        rid = h(lab, "run", "exec", "--actor", "run-operator", "--arm", "llm-A", "--kind", "official", "--worlds", "dev", "--config", config,
                "--", "env", *env, sys.executable, "-c", play, "--arm", arm, "--world", world, "--seeds", *seeds, "--cap-usd", "50", ok=ok).split()[0]
        return rid, (lab / "results" / rid / "stdout.log").read_text()

    rid, _ = run(OWN, 0, ok=True)
    claims = "import json, os; json.dump({'days': '21'}, open(os.environ['HARNESS_RUN_DIR'] + '/claims.json', 'w'))"
    analysis = h(lab, "run", "exec", "--actor", "stats-analyst", "--arm", "analysis", "--kind", "analysis", "--inputs", rid,
                 "--", sys.executable, "-c", claims).split()[0]
    h(lab, "claim", "add", "--actor", "stats-analyst", "--id", "C-days", "--run", analysis, "--key", "days", "--text", "days played")
    shutil.copytree(lab / "src/storegym", tmp_path / "old/storegym")
    (tmp_path / "old/storegym/text.py").write_text((lab / "src/storegym/text.py").read_text() + "# older\n")
    for config, seeds, kw, says in (
            (OTHER, (0,), {}, "its --config is " + OWN), (OWN, (0, 1), {}, "one episode, not 2"),
            ("configs/llm/llm-B.json", (0,), {"arm": "llm-B"}, "arm llm-A, not llm-B"),
            (OWN, (0,), {"env": ["HARNESS_MOCK=1"]}, "mock False, not True"),
            (OWN, (0,), {"env": ["HARNESS_RUN_KIND=dev", f"HARNESS_CONFIG={OTHER}"]}, "kind official, not dev"),
            (OWN, (0,), {"env": ["HARNESS_WORLDS=test"], "world": sealed}, "worlds dev, not test"),
            (OWN, (0,), {"env": [f"PYTHONPATH={tmp_path / 'old'}:{CODE_ROOT}"]}, "differs from src/storegym in text.py")):
        rid, log = run(config, *seeds, ok=False, **kw)
        assert says in log and [f.name for f in (lab / "results" / rid).iterdir()] == ["stdout.log"]
    rid, log = run(OWN, 0, ok=False, env=[f"PYTHONPATH=src:{tmp_path / 'old'}:{CODE_ROOT}"])
    assert "differs from src/storegym in text.py" in log and not (lab / "results" / rid / "llm_calls.jsonl").exists()
    # test-engineer's probe 2 on T4.2b r1: another arm than the one filed, without its campaign, played in a folder inside
    # the run's, whose files the harness records
    rid = h(lab, "run", "exec", "--actor", "run-operator", "--arm", "heuristic", "--kind", "official", "--worlds", "dev", "--config", OWN,
            "--campaign", "tier1", "--", "sh", "-c", 'mkdir "$HARNESS_RUN_DIR/x" && export HARNESS_RUN_DIR="$HARNESS_RUN_DIR/x" && exec "$@"', "sh",
            sys.executable, "-m", "experiments.evaluate", "--arm", "naive", "--world", world, "--seeds", 0, ok=False).split()[0]
    folder = lab / "results" / rid
    assert f"run_id None, not {rid}" in (folder / "stdout.log").read_text() and not list((folder / "x").iterdir())


# ------------------------------------------------------------------ the logged prompts, rebuilt (T4.2a (3), T4.9)
class Awkward(Double):
    """Every reply's notes also hold a lone surrogate, as a JSON escape can write one, and a refusal comes with a
    readable reply, which the arm does not play."""

    def __call__(self, body, timeout_s):
        back = super().__call__(body, timeout_s)
        message = back["choices"][0]["message"]
        message["content"] = (message["content"] or '{"skus": {}, "notes": "refused"}').replace('"notes": "', '"notes": "\\ud83d ')
        return back


@pytest.fixture
def replay(tmp_path, monkeypatch):
    def go(rd, *argv, also=()):
        out = tmp_path / f"replay-{rd.name}"
        out.mkdir()
        for k, v in {"RUN_DIR": out, "RUN_KIND": "analysis", "INPUTS": ",".join(x.name for x in (rd, *also))}.items():
            monkeypatch.setenv(f"HARNESS_{k}", str(v))
        go.out = out
        llm_replay.main(list(argv))
        return result(out)["metrics"]
    return go


def test_every_logged_prompt_of_a_run_is_rebuilt_from_its_folder(play, replay):
    double, rd = play(Awkward(EVERY_EVENT), seeds=(0, 1))
    shutil.copy(rd.parent / "w.json", rd / "world.json")
    assert "\ud83d" not in double.bodies[-1]["messages"][1]["content"] and len(double.bodies) == 44
    assert replay(rd) == {"log_lines": 44, "prompts_equal": 44, "lines_lost": 0, "episodes": 2, "episodes_with_days_missing": 0}


@pytest.mark.parametrize("plan, cap, lines", [(["ok"] * 3 + ["other model"], "50", 4), (["drop"] * 6, "50", 6), ([], "0.8", 6)])
def test_the_prompts_of_a_stopped_run_are_rebuilt_too(play, replay, plan, cap, lines):
    """A mismatch, an outage and a budget stop, whose last line is of a prompt that was not sent."""
    with pytest.raises(RuntimeError):
        play(plan, cap=cap)
    got = replay(play.rd, "--world", str(play.rd.parent / "w.json"))
    assert got == {"log_lines": lines, "prompts_equal": lines, "lines_lost": 0, "episodes": 0, "episodes_with_days_missing": 0}


def other_notes(rd):
    lines = jsonl(rd / "llm_calls.jsonl")
    lines[5]["reply"] = lines[5]["reply"].replace("mornings noted", "evenings noted")
    (rd / "llm_calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in lines))


def other_prompt(rd):
    res = result(rd)
    res["llm_config"]["prompt_text"] += " "
    (rd / "result.json").write_text(json.dumps(res))


def last_day_gone(rd):
    lines = (rd / "llm_calls.jsonl").read_text().splitlines(keepends=True)
    (rd / "llm_calls.jsonl").write_text("".join(lines[:-1]))


def first_attempt_gone(rd):
    lines = jsonl(rd / "llm_calls.jsonl")
    lines.remove(next(c for c in lines if c["counted_as"] is None))
    (rd / "llm_calls.jsonl").write_text("".join(json.dumps(c) + "\n" for c in lines))


def nothing_called(rd):
    for f in ("llm_calls.jsonl", "episodes.jsonl"):
        (rd / f).write_text("")
    (rd / "result.json").write_text(json.dumps(result(rd) | {"api_calls": 0}))


@pytest.mark.parametrize("change, plan, want", [
    (other_notes, [], (21, 20, 0, 1, 0)), (other_prompt, [], (21, 0, 0, 1, 0)), (last_day_gone, [], (20, 20, 1, 1, 1)),
    (first_attempt_gone, EVERY_EVENT, (22, 22, 1, 1, 0)), (nothing_called, [], (0, 0, 0, 0, 0))])
def test_the_replay_fails_when_a_run_folder_does_not_give_its_prompts(play, replay, change, plan, want):
    _, rd = play(plan)
    change(rd)
    with pytest.raises(SystemExit):
        replay(rd, "--world", str(rd.parent / "w.json"))
    assert result(replay.out)["metrics"] == dict(zip(("log_lines", "prompts_equal", "lines_lost", "episodes", "episodes_with_days_missing"), want, strict=True))


@pytest.mark.parametrize("change", [other_notes, nothing_called])
def test_the_replay_judges_every_input(play, replay, change):
    first, second = (play([], tag=t)[1] for t in "ab")
    change(second)
    with pytest.raises(SystemExit, match="^run-b: "):
        replay(first, "--world", str(first.parent / "w.json"), also=[second])
