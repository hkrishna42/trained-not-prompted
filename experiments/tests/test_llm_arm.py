"""T4.2, the prompted arm (experiments/arms/llm.py), its calls through the runner (experiments/evaluate.py) and
its prompt (prompts/llm.md): protocol 9.2 to 9.4, 4.7, 5.1 and 10.4; its official runs and the program that rebuilds
the logged prompts (experiments/llm_replay.py; T4.2a). No test makes a network call: every reply comes from the
scripted double (experiments/llm_smoke.py), in a mock run or, for official runs, in the live sender's place."""
import json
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
    model = {*ev.MODEL_COUNTS, "cost_usd", "order_qmax_setdowns", "declared_worlds"}  # the rollout declares no worlds
    assert {k: v for k, v in e.items() if k not in model} == {k: v for k, v in want.items() if k not in model}


def test_nothing_passes_from_one_episode_to_the_next(play, monkeypatch):
    """4.7: the second episode's records and prompts are those of the same episode played alone, and the arm's
    process holds neither the run folder nor the API key."""
    monkeypatch.setenv("OPENROUTER_API_KEY", "not-a-key")
    envs, popen = [], subprocess.Popen
    monkeypatch.setattr(ev.subprocess, "Popen", lambda *a, env=None, **kw: envs.append(env) or popen(*a, env=env, **kw))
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
    """10.4: transport fallbacks on more than 18 of 180 days, a tenth of an episode of another length (D-0248). At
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


def test_an_error_in_the_episodes_process_shows_its_own_traceback(play):
    with pytest.raises(RuntimeError, match="ended early") as e:
        play([], config={"event_names": ["only one name"]})
    assert "D-0143" in "".join(e.value.__notes__) and not jsonl(play.rd / "episodes.jsonl")


@pytest.mark.parametrize("kw, error", [({"cap": None}, "cap-usd"), ({"arm": "llm-A-practice"}, "not built")])
def test_a_run_without_a_cap_or_of_an_arm_not_built_yet_is_refused_before_any_call(play, capfd, kw, error):
    with pytest.raises((SystemExit, FileNotFoundError)) as e:
        play([], **kw)
    assert error in str(e.value) + capfd.readouterr().err and not (play.rd / "llm_calls.jsonl").exists()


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


# ------------------------------------------------------------------ official runs (T4.2a; D-0260, D-0261)
OWN, OTHER = "configs/llm/llm-A.json", "configs/llm/other.json"
CODE = ("experiments/arms/llm.py", "experiments/evaluate.py", "experiments/llm_client.py", "src/storegym/text.py")
CODE_ROOT = ev.ROOT


def h(lab, *args, ok=True):
    out = subprocess.run([lab / "h", *map(str, args)], cwd=lab, capture_output=True, text=True, check=False)
    assert (out.returncode == 0) is ok, out.stdout + out.stderr
    return out.stdout


@pytest.fixture
def lab(tmp_path, monkeypatch):
    """A throwaway lab: the real harness with a ledger of its own (as tests/harness makes one), the model arms' code, the
    prompt, llm-A's configuration and another model's."""
    lab = (tmp_path / "lab").resolve()
    for d in ("tools", "harness"):
        shutil.copytree(ev.ROOT / d, lab / d, ignore=shutil.ignore_patterns("ledger", "state.json", "status.html", ".*", "__pycache__"))
    for d in ("harness/ledger", "configs/llm", "docs"):
        (lab / d).mkdir(parents=True)
    for f in ("h", "prompts/llm.md", "configs/llm/scripted.json", *CODE):
        (lab / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ev.ROOT / f, lab / f)
    (lab / OWN).write_text(json.dumps(CONFIG))
    (lab / OTHER).write_text(json.dumps(CONFIG | {"model": "lab/other", "served": ["lab/other", "Scripted"]}))
    (lab / "prompts/other.md").write_text("Another prompt.")
    for k, v in {"HARNESS_HOME": lab, "HARNESS_KEY_FILE": lab / "none", "PYTHONPATH": CODE_ROOT, "OPENROUTER_API_KEY": "not-a-key"}.items():
        monkeypatch.setenv(k, str(v))
    h(lab, "init", "--actor", "lead")
    return lab


@pytest.fixture
def official(lab, tmp_path, monkeypatch):
    """official(plan) is an official run of llm-A in the throwaway lab, by default with arm:llm-A frozen there. The double
    stands in the live sender's place, because outside a mock run the client takes no other sender."""
    monkeypatch.setattr(ev, "ROOT", lab)

    def go(plan=(), seeds=(0,), worlds=1, arm="llm-A", config=OWN, prompt="prompts/llm.md", frozen=(OWN, "prompts/llm.md"),
           code=CODE, after=lambda lab: None, rd="lab/results/R-t"):
        go.rd, go.double = tmp_path / rd, Double(plan)
        go.rd.mkdir(parents=True)
        files = [tmp_path / f"w{i}.json" for i in range(worlds)]
        for i, f in enumerate(files):
            f.write_text(json.dumps(K.make_world(n=3, t=21, world_id=f"small-{i}")))
        (lab / OWN).write_text(json.dumps(CONFIG | {"prompt": prompt}))
        for k, v in {"RUN_DIR": go.rd, "RUN_ID": "R-t", "RUN_KIND": "official", "WORLDS": "dev", "MOCK": "0", "SEED": "",
                     "CONFIG": config}.items():
            monkeypatch.setenv(f"HARNESS_{k}", str(v))
        if frozen:
            h(lab, "freeze", "add", "arm:llm-A", "--actor", "lead", "--paths", *frozen, *code)
        after(lab)
        monkeypatch.setattr(L, "openrouter", go.double)
        ev.main(["--arm", arm, "--world", *map(str, files), "--seeds", *map(str, seeds), "--cap-usd", "50"], sleep=lambda s: None)
        return go.rd
    return go


def test_an_official_run_plays_its_one_episode_with_the_frozen_files_of_its_label(official):
    rd = official()
    [e] = jsonl(rd / "episodes.jsonl")
    assert (e["arm"], e["days_run"], e["api_calls"]) == ("llm-A", 21, 21) and len(official.double.bodies) == 21
    assert [f.name for f in (rd / "trajectories").iterdir()] == ["small-0__seed0.npz"]
    assert result(rd)["llm_config"] == GIVEN and result(rd)["metrics"]["episodes"] == 1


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
    ({"rd": "elsewhere/results/R-t"}, "main checkout"),  # as from a git worktree, whose files the harness does not check
], ids=["two seeds", "two worlds", "another configuration", "another label", "prompt outside the freeze",
        "configuration not frozen", "no freeze", "code not frozen", "edited after the freeze", "worktree"])
def test_an_official_run_is_refused_before_any_call(official, capfd, case, says):
    """T4.2a (1) and (2)."""
    with pytest.raises(SystemExit) as e:
        official(**case)
    assert e.value.code == 2 and says in capfd.readouterr().err
    assert official.double.bodies == [] and not list(official.rd.iterdir())


def test_under_the_real_harness_a_finished_official_episode_backs_a_claim_and_a_swap_is_refused(lab, tmp_path):
    """integrity-auditor's questions 1 and 2, with ./h itself: the episode's run and an analysis of it carry a claim. A
    committed configuration naming another model, and a run of two episodes, end before any call."""
    world = tmp_path / "w.json"
    world.write_text(json.dumps(K.make_world(n=3, t=21)))
    (lab / "docs/protocol.md").write_text("protocol")
    for args in (["init"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-m", "lab"]):
        subprocess.run(["git", *args], cwd=lab, capture_output=True, check=True)
    for name, *paths in (("protocol", "docs/protocol.md"), ("sim", "src"), ("test-worlds", "docs/protocol.md"), ("arm:llm-A", OWN, "prompts/llm.md", *CODE)):
        h(lab, "freeze", "add", name, "--actor", "lead", "--paths", *paths)
    play = """if True:
        import sys
        from experiments import evaluate, llm_client
        from experiments.llm_smoke import Double
        llm_client.openrouter = Double([])
        evaluate.main(sys.argv[1:])"""

    def run(config, *seeds, ok):
        rid = h(lab, "run", "exec", "--actor", "run-operator", "--arm", "llm-A", "--kind", "official", "--worlds", "dev", "--config", config,
                "--", sys.executable, "-c", play, "--arm", "llm-A", "--world", world, "--seeds", *seeds, "--cap-usd", "50", ok=ok).split()[0]
        return rid, (lab / "results" / rid / "stdout.log").read_text()

    rid, _ = run(OWN, 0, ok=True)
    claims = "import json, os; json.dump({'days': '21'}, open(os.environ['HARNESS_RUN_DIR'] + '/claims.json', 'w'))"
    analysis = h(lab, "run", "exec", "--actor", "stats-analyst", "--arm", "analysis", "--kind", "analysis", "--inputs", rid,
                 "--", sys.executable, "-c", claims).split()[0]
    h(lab, "claim", "add", "--actor", "stats-analyst", "--id", "C-days", "--run", analysis, "--key", "days", "--text", "days played")
    for config, seeds, says in ((OTHER, (0,), "its --config is " + OWN), (OWN, (0, 1), "one episode, not 2")):
        rid, log = run(config, *seeds, ok=False)
        assert says in log and [f.name for f in (lab / "results" / rid).iterdir()] == ["stdout.log"]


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
    def go(rd, *argv):
        out = tmp_path / f"replay-{rd.name}"
        out.mkdir()
        for k, v in {"RUN_DIR": out, "RUN_KIND": "analysis", "INPUTS": rd.name}.items():
            monkeypatch.setenv(f"HARNESS_{k}", str(v))
        go.out = out
        llm_replay.main(list(argv))
        return result(out)["metrics"]
    return go


def test_every_logged_prompt_of_a_run_is_rebuilt_from_its_folder(play, replay):
    double, rd = play(Awkward(EVERY_EVENT), seeds=(0, 1))
    shutil.copy(rd.parent / "w.json", rd / "world.json")
    assert "\ud83d" not in double.bodies[-1]["messages"][1]["content"] and len(double.bodies) == 44
    assert replay(rd) == {"log_lines": 44, "prompts_equal": 44, "episodes": 2, "episodes_with_days_missing": 0}


@pytest.mark.parametrize("plan, cap, lines", [(["ok"] * 3 + ["other model"], "50", 4), (["drop"] * 6, "50", 6), ([], "0.8", 6)])
def test_the_prompts_of_a_stopped_run_are_rebuilt_too(play, replay, plan, cap, lines):
    """A mismatch, an outage and a budget stop, whose last line is of a prompt that was not sent."""
    with pytest.raises(RuntimeError):
        play(plan, cap=cap)
    got = replay(play.rd, "--world", str(play.rd.parent / "w.json"))
    assert got == {"log_lines": lines, "prompts_equal": lines, "episodes": 0, "episodes_with_days_missing": 0}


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


@pytest.mark.parametrize("change, want", [
    (other_notes, {"log_lines": 21, "prompts_equal": 20, "episodes": 1, "episodes_with_days_missing": 0}),
    (other_prompt, {"log_lines": 21, "prompts_equal": 0, "episodes": 1, "episodes_with_days_missing": 0}),
    (last_day_gone, {"log_lines": 20, "prompts_equal": 20, "episodes": 1, "episodes_with_days_missing": 1})])
def test_the_replay_fails_when_a_run_folder_does_not_give_its_prompts(play, replay, change, want):
    _, rd = play([])
    change(rd)
    with pytest.raises(SystemExit):
        replay(rd, "--world", str(rd.parent / "w.json"))
    assert result(replay.out)["metrics"] == want
