"""T4.1, the logged model client (experiments/llm_client.py).

Acceptance: each call records request ID, model ID, tokens, cost and hashes of prompt and reply; a hard budget
stop exists; the test double marks its runs as mock so they can never be cited. Also protocol 9.4's call-level
events (one retry 30 s after a transport error; none after a timeout or a refusal) and what T4.3 needs for
D-0179's and D-0185's wrong-if checks: the reply text, the parser's outcome, and the token counts as the
provider reports them.

No test makes a network call or reads an API key: the live sender runs against a patched
urllib.request.urlopen and a patched _key."""
import hashlib
import http.client
import io
import itertools
import json
import os
import subprocess
import sys
import threading
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import numpy as np
import pytest

import storegym
from experiments import llm_client as L
from scripts.bench import timing_world
from storegym import text

MODEL, PROVIDER, SERVED = "maker/model-x", "maker", ("maker/model-x", "Maker")
PRICES = {"prompt": "0.000001", "completion": "0.000004"}  # USD per token, as OpenRouter lists prices; set for the tests
MSGS = [{"role": "system", "content": "rules"}, {"role": "user", "content": "today's observation"}]


def ok(content="{}", **kw):
    return L.response(content, **({"model": SERVED[0], "provider": SERVED[1], "cost": 0.01} | kw))


@pytest.fixture
def run(tmp_path, monkeypatch):
    monkeypatch.delenv("HARNESS_RUN_KIND", raising=False)
    monkeypatch.setenv("HARNESS_RUN_DIR", str(tmp_path))
    monkeypatch.setenv("HARNESS_RUN_ID", "R-test")
    monkeypatch.setenv("HARNESS_MOCK", "1")
    return tmp_path


def client(script, waits=None, **kw):
    args = {"provider": PROVIDER, "prices": PRICES, "cap_usd": 10.0, "max_tokens": 1000, "served": SERVED,
            "params": {"temperature": 0.0}} | kw
    return L.Client(MODEL, send=L.Scripted(script), sleep=(waits if waits is not None else []).append, **args)


def lines(run_dir):
    return [json.loads(x) for x in (run_dir / "llm_calls.jsonl").read_text().splitlines()]


def result(run_dir):
    return json.loads((run_dir / "result.json").read_text())


# ------------------------------------------------------------------ what one line records
def test_a_call_logs_request_id_model_tokens_cost_and_hashes_of_prompt_and_reply(run):
    reply = '{"skus": {}, "notes": "n"}'
    resp = ok(reply, cost=0.0123, request_id="gen-abc", prompt_tokens=812, completion_tokens=301,
              reasoning_tokens=200, cached_tokens=5)
    rec = client([resp]).call(MSGS, context={"purpose": "daily", "day": 3})
    [line] = lines(run)
    assert line == rec
    assert line["request_id"] == "gen-abc"
    assert line["model"] == MODEL and (line["served_model"], line["served_provider"]) == SERVED
    assert line["served_mismatch"] is False
    assert (line["input_tokens"], line["output_tokens"], line["reasoning_tokens"], line["cached_tokens"]) == (812, 301, 200, 5)
    assert (line["cost_usd"], line["cost_source"], line["charged_usd"]) == (0.0123, "provider", 0.0123)
    canon = json.dumps(MSGS, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    assert line["prompt_sha256"] == hashlib.sha256(canon.encode()).hexdigest() == L.prompt_sha256(MSGS)
    assert line["reply"] == reply and line["reply_sha256"] == hashlib.sha256(reply.encode()).hexdigest()
    assert line["prompt_tokens_wrapper"] == [text.count_tokens(m["content"]) for m in MSGS]
    assert line["reply_tokens_wrapper"] == text.count_tokens(reply)
    assert line["response"] == resp  # the reply exactly as the provider sent it
    assert (line["event"], line["mock"], line["run_id"]) == ("ok", True, "R-test")
    assert (line["call"], line["attempt"], line["context"]) == (1, 1, {"purpose": "daily", "day": 3})
    assert datetime.fromisoformat(line["ts"]).utcoffset().total_seconds() == 0 and line["latency_s"] >= 0


def test_the_request_pins_the_provider_with_no_fallbacks_or_retention_and_the_log_keeps_it_without_messages(run):
    c = client([ok()], max_tokens=500, params={"temperature": 0.2, "reasoning": {"effort": "high"}})
    c.call(MSGS)
    [body] = c.send.bodies
    assert body == {"model": MODEL, "max_tokens": 500, "temperature": 0.2, "reasoning": {"effort": "high"}, "messages": MSGS,
                    "provider": {"order": [PROVIDER], "allow_fallbacks": False, "require_parameters": True,
                                 "data_collection": "deny", "zdr": True}}
    assert lines(run)[0]["request"] == {k: v for k, v in body.items() if k != "messages"}


@pytest.mark.parametrize("key", ["model", "messages", "max_tokens", "provider", "stream",
                                 # round 1, M4: anything outside 9.5's call parameters, an allowlist
                                 "models", "route", "n", "max_completion_tokens", "plugins", "tools", "tool_choice",
                                 "web_search_options", "seed", "top_p", "reasoning_effort", "usage", "transforms"])
def test_params_may_set_only_the_temperature_and_the_reasoning_setting(run, key):
    with pytest.raises(ValueError):
        client([], params={key: 1})


def test_a_reasoning_budget_above_max_tokens_is_refused(run):
    client([], max_tokens=1000, params={"reasoning": {"max_tokens": 1000}})
    with pytest.raises(ValueError):
        client([], max_tokens=1000, params={"reasoning": {"max_tokens": 1001}})


@pytest.mark.parametrize("reasoning", ["high", ["effort", "high"], 2000])
def test_a_reasoning_setting_that_is_not_an_object_is_refused(run, reasoning):  # T4.1a: OpenRouter takes an object
    with pytest.raises(ValueError):
        client([], params={"reasoning": reasoning})


@pytest.mark.parametrize("budget", [True, False, 0, -5, 1.5, "10", None])  # T4.1a: a bool or a count below 1
def test_a_reasoning_budget_that_is_not_a_whole_number_of_at_least_1_is_refused(run, budget):
    client([], max_tokens=1000, params={"reasoning": {"max_tokens": 1}})
    with pytest.raises(ValueError):
        client([], max_tokens=1000, params={"reasoning": {"max_tokens": budget}})


@pytest.mark.parametrize("prices", [{"prompt": "-1", "completion": "-1"}, {"completion": "0.1"}, {"prompt": "0.1"}])
def test_a_price_table_without_prompt_and_completion_or_with_a_negative_price_is_refused(run, prices):
    with pytest.raises(ValueError):
        client([], prices=prices)


# ------------------------------------------------------------------ round 1, B1: the stop's inputs are checked
@pytest.mark.parametrize("cap", [float("nan"), float("inf"), -1.0, 0.0, 0, True, "1.0", None])
def test_a_cap_that_is_not_a_finite_positive_number_is_refused(run, cap):
    with pytest.raises(ValueError):
        client([], cap_usd=cap)


@pytest.mark.parametrize("prices", [
    {"prompt": "nan", "completion": "0.000004"}, {"prompt": "0.000001", "completion": "inf"},
    {"prompt": "0.000001", "completion": "0.000004", "request": "nan"},
    {"prompt": "0.000001", "completion": "0.000004", "internal_reasoning": "-0.1"},
    {"prompt": True, "completion": "0.000004"}, {"prompt": "abc", "completion": "0.000004"},
    {"prompt": 0, "completion": 0},  # every term 0: the reserve could not bound any call
])
def test_a_price_that_is_not_finite_and_non_negative_or_a_zero_reserve_is_refused(run, prices):
    with pytest.raises(ValueError):
        client([], prices=prices)


@pytest.mark.parametrize("max_tokens", [0, -1, -100000, 1.5, True, None, "1000"])
def test_a_max_tokens_that_is_not_a_positive_integer_is_refused(run, max_tokens):
    with pytest.raises(ValueError):
        client([], max_tokens=max_tokens)


def test_a_nan_that_reaches_the_cap_check_stops_the_call_instead_of_passing_it(run):
    c = client([ok()])
    c.cap = float("nan")  # past the constructor's checks: the comparison itself must fail closed
    with pytest.raises(L.BudgetExceeded):
        c.call(MSGS)
    assert c.send.bodies == []


# ------------------------------------------------------------------ the parser's outcome (D-0185's wrong-if; D-0178)
def test_the_parsers_outcome_and_the_raw_reply_go_into_the_calls_line(run):
    env = storegym.StoreEnv(world=timing_world(n=3, t=6))
    obs, _ = env.reset(seed=0)
    reply = json.dumps({"skus": {"S01": {"price": f"{obs['list_price'][0]:.2f}", "order": 999},
                                 "S02": {"price": "0.001", "order": 1}}, "notes": "keep S01 stocked"})
    tilde = "~~~\n{}\n~~~"

    def outcome(r):
        return L.parse_outcome(text.parse_reply(r, obs, env.action_space)[1])

    c = client([ok(reply), ok(tilde)])
    first, second = c.call(MSGS, outcome=outcome), c.call(MSGS, outcome=outcome)
    assert first["outcome"] == {"parsed": True, "fallback": ["S02", "S03"], "price_unusable": ["S02", "S03"],
                                "order_unusable": ["S03"], "order_set_down": ["S01"],
                                "notes_tokens": text.count_tokens("keep S01 stocked")}
    assert second["outcome"] == {"parsed": False, "fallback": ["S01", "S02", "S03"],
                                 "price_unusable": ["S01", "S02", "S03"], "order_unusable": ["S01", "S02", "S03"],
                                 "order_set_down": [], "notes_tokens": 0}
    assert [(x["reply"], x["outcome"]) for x in lines(run)] == [(reply, first["outcome"]), (tilde, second["outcome"])]


def _broken_hook(_):
    raise ValueError("hook broke")


@pytest.mark.parametrize("hook,error", [(_broken_hook, ValueError), (lambda _: {"labels": {"S01"}}, TypeError)])
def test_a_call_whose_outcome_hook_fails_or_gives_no_json_is_still_logged_and_booked(run, hook, error):
    with pytest.raises(error):
        client([ok()]).call(MSGS, outcome=hook)
    [line] = lines(run)
    assert line["event"] == "ok" and line["outcome_error"] and line["outcome"] is None
    assert result(run)["api_calls"] == 1


def test_a_context_that_is_not_json_is_refused_before_anything_is_sent(run):
    c = client([ok()])
    with pytest.raises(TypeError):
        c.call(MSGS, context={"day": {3}})
    assert c.send.bodies == [] and not (run / "llm_calls.jsonl").exists()


# ------------------------------------------------------------------ protocol 9.4's events
def test_a_transport_error_is_retried_once_after_30_seconds(run):
    waits = []
    busy = L.TransportError("HTTP 429", sent=True, status=429, body={"error": {"code": 429, "message": "rate limited"}})
    rec = client([busy, ok(request_id="gen-2")], waits).call(MSGS)
    first, second = lines(run)
    assert (first["attempt"], first["event"], first["http_status"], first["response"]) == (1, "transport", 429, busy.body)
    assert (second["attempt"], second["event"], second["request_id"]) == (2, "ok", "gen-2")
    assert first["call"] == second["call"] == 1 and rec == second and waits == [30.0]


def test_a_second_transport_error_ends_the_call_without_a_third_attempt(run):
    c = client([L.TransportError("dropped", sent=True), L.TransportError("dropped", sent=True), ok()])
    assert c.call(MSGS)["event"] == "transport"
    assert len(c.send.bodies) == 2 and [x["attempt"] for x in lines(run)] == [1, 2]


@pytest.mark.parametrize("item,event", [
    (TimeoutError("no complete reply within 600 s"), "timeout"),
    (ok(refusal="I can't help with that"), "refusal"),
    (ok(finish_reason="content_filter"), "refusal"),
    (ok(native_finish_reason="refusal"), "refusal"),
])
def test_a_timeout_or_a_refusal_is_not_retried(run, item, event):
    waits = []
    c = client([item, ok()], waits)
    assert c.call(MSGS)["event"] == event
    assert len(c.send.bodies) == 1 and waits == [] and len(lines(run)) == 1


def test_a_200_reply_with_an_error_body_or_no_choices_is_a_transport_error(run):
    c = client([{"id": "gen-err", "error": {"code": 502, "message": "provider failed"}}, {"id": "gen-x", "choices": []}])
    assert c.call(MSGS)["event"] == "transport"
    assert [(x["event"], x["request_id"]) for x in lines(run)] == [("transport", "gen-err"), ("transport", "gen-x")]


@pytest.mark.parametrize("served,flag", [(SERVED, False), (("maker/model-x-0301", "Maker"), True),
                                         (("maker/model-x", "Other"), True)])
def test_a_reply_served_by_another_model_or_provider_is_flagged(run, served, flag):
    rec = client([ok(model=served[0], provider=served[1])]).call(MSGS)
    assert rec["served_mismatch"] is flag and (rec["served_model"], rec["served_provider"]) == served


def test_without_a_frozen_served_pair_the_flag_is_unknown_and_an_official_run_refuses(run, monkeypatch):
    assert client([ok()], served=None).call(MSGS)["served_mismatch"] is None
    monkeypatch.setenv("HARNESS_RUN_KIND", "official")
    with pytest.raises(RuntimeError, match="served"):
        client([], served=None)


# ------------------------------------------------------------------ the hard budget stop (protocol 10.5)
def test_the_budget_stop_refuses_a_call_whose_reserve_would_pass_the_cap_and_sends_nothing_after(run):
    # Reserve 0.25 a call (the request price; tokens priced 0); each reply reports 0.125; cap 1.00. Call k goes
    # out while 0.125 (k - 1) + 0.25 <= 1.00: calls 1 to 7 (0.875 spent), and call 8 is stopped unsent.
    c = client(itertools.repeat(ok(cost=0.125)), prices={"prompt": 0, "completion": 0, "request": 0.25}, cap_usd=1.0)
    returned = 0
    with pytest.raises(L.BudgetExceeded):
        for _ in range(20):  # bounded, so a broken stop fails here instead of looping
            c.call(MSGS)
            returned += 1
    assert returned == len(c.send.bodies) == 7
    log = lines(run)
    assert [x["event"] for x in log] == ["ok"] * 7 + ["budget_stop"]
    assert (log[-1]["call"], log[-1]["sent"], log[-1]["charged_usd"]) == (8, False, 0.0)
    assert sum(x["charged_usd"] for x in log) == 0.875  # within the cap of 1.00
    with pytest.raises(L.BudgetExceeded):
        c.call(MSGS)
    assert len(c.send.bodies) == 7
    r = result(run)
    assert (r["api_calls"], r["llm"]["charged_usd"], r["llm"]["budget_stop"]) == (7, 0.875, True)
    assert r["cost_usd"] == 0  # a mock run books nothing to the lab's API budget


def test_spend_driven_past_the_cap_by_a_call_dearer_than_its_reserve_is_booked_in_full_and_stops_the_run(run):
    # Reserve 0.01 a call, but each reply reports 0.40: the third call takes spend from 0.80 to 1.20, past the
    # cap of 1.00. It is booked as reported, and the fourth call is refused unsent.
    c = client(itertools.repeat(ok(cost=0.40)), prices={"prompt": 0, "completion": 0, "request": 0.01}, cap_usd=1.0)
    for _ in range(3):
        c.call(MSGS)
    with pytest.raises(L.BudgetExceeded):
        c.call(MSGS)
    log = lines(run)
    assert [x["charged_usd"] for x in log] == [0.40, 0.40, 0.40, 0.0] and log[3]["event"] == "budget_stop"
    assert log[2]["run_charged_usd"] == pytest.approx(1.2) and result(run)["llm"]["charged_usd"] == pytest.approx(1.2)
    assert len(c.send.bodies) == 3


def test_a_cost_the_provider_does_not_report_is_booked_at_the_reserve_whenever_the_request_was_sent(run):
    prices = {"prompt": "0.000001", "completion": "0.000004", "request": "0.002", "internal_reasoning": "0.000005"}
    no_cost, no_usage = ok(prompt_tokens=100, completion_tokens=50), ok()
    del no_cost["usage"]["cost"], no_usage["usage"]
    c = client([TimeoutError(), L.TransportError("refused", sent=False), L.TransportError("HTTP 502", sent=True, status=502),
                no_cost, no_usage], prices=prices)
    for _ in range(4):
        c.call(MSGS)
    # an upper bound: every token is at least one byte of the messages' JSON, and the output is at most max_tokens
    reserve = 0.002 + len(json.dumps(MSGS, ensure_ascii=False).encode()) * 1e-6 + 1000 * 5e-6
    table = 0.002 + 100 * 1e-6 + 50 * 4e-6  # the reply reports 0 reasoning tokens, so none is priced at 5e-6
    log = lines(run)
    assert [(x["event"], x["sent"], x["cost_source"]) for x in log] == [
        ("timeout", True, None), ("transport", False, None), ("transport", True, None), ("ok", True, "table"), ("ok", True, None)]
    assert [x["reserve_usd"] for x in log] == pytest.approx([reserve] * 5)
    assert [x["charged_usd"] for x in log] == pytest.approx([reserve, 0.0, reserve, table, reserve])
    assert log[3]["cost_usd"] == pytest.approx(table)
    r = result(run)["llm"]
    assert (r["reported_usd"], r["reserved_usd"]) == (pytest.approx(table), pytest.approx(3 * reserve))


def test_a_new_client_in_the_same_run_resumes_its_spend_and_its_stop(run):
    prices = {"prompt": 0, "completion": 0, "request": 0.1}
    a = client(itertools.repeat(ok(cost=0.5)), prices=prices, cap_usd=1.0)
    a.call(MSGS)
    client(itertools.repeat(ok(cost=0.5)), prices=prices, cap_usd=1.0).call(MSGS)  # 0.5 + 0.1 <= 1.0
    with pytest.raises(L.BudgetExceeded):
        a.call(MSGS)  # a reads b's 0.5 from the log: 1.0 + 0.1 > 1.0
    with pytest.raises(L.BudgetExceeded):
        client([ok()], cap_usd=100.0).call(MSGS)  # once stopped, the run sends nothing more
    assert [(x["call"], x["event"]) for x in lines(run)] == [(1, "ok"), (2, "ok"), (3, "budget_stop"), (4, "budget_stop")]
    assert result(run)["api_calls"] == 2


def test_an_attempt_in_flight_is_booked_at_its_reserve_so_a_run_killed_mid_request_still_books_it(run):
    seen = []

    def send(body, timeout_s):  # reads result.json while the request is out, as a kill at that moment would leave it
        seen.append(result(run))
        return ok(cost=0.01)

    send.mock = True
    c = L.Client(MODEL, send=send, provider=PROVIDER, prices={"prompt": 0, "completion": 0, "request": 0.25},
                 cap_usd=1.0, max_tokens=10)
    c.call(MSGS)
    assert (seen[0]["api_calls"], seen[0]["llm"]["charged_usd"], seen[0]["llm"]["reserved_usd"]) == (1, 0.25, 0.25)
    r = result(run)
    assert (r["api_calls"], r["llm"]["charged_usd"], r["llm"]["reserved_usd"]) == (1, 0.01, 0.0)


def test_result_json_keeps_the_runners_keys_and_carries_the_running_totals_after_every_call(run):
    (run / "result.json").write_text(json.dumps({"metrics": {"days": 2}}))
    c = client([ok(cost=0.25), ok(cost=0.5)])
    c.call(MSGS)
    assert (result(run)["api_calls"], result(run)["metrics"]) == (1, {"days": 2})
    c.call(MSGS)
    r = result(run)
    assert (r["metrics"], r["api_calls"], r["cost_usd"], r["cost_kind"]) == ({"days": 2}, 2, 0, "api")
    assert r["llm"] == {"mock": True, "calls": 2, "charged_usd": 0.75, "reported_usd": 0.75, "reserved_usd": 0.0,
                        "budget_stop": False}


# ------------------------------------------------------------------ the double runs only in mock runs
def test_the_double_refuses_to_run_outside_a_mock_run(run, monkeypatch):
    monkeypatch.setenv("HARNESS_MOCK", "0")
    with pytest.raises(RuntimeError, match="mock"):
        L.Scripted([ok()])
    monkeypatch.delenv("HARNESS_MOCK")
    with pytest.raises(RuntimeError, match="mock"):
        L.Scripted([ok()])
    monkeypatch.setenv("HARNESS_MOCK", "1")
    double = L.Scripted([ok()])
    monkeypatch.setenv("HARNESS_MOCK", "0")
    with pytest.raises(RuntimeError, match="mock"):
        L.Client(MODEL, send=double, provider=PROVIDER, prices=PRICES, cap_usd=1.0, max_tokens=10)
    assert not (run / "llm_calls.jsonl").exists()


def test_a_mock_run_cannot_reach_the_live_sender(run, monkeypatch):
    monkeypatch.setattr(L.urllib.request, "urlopen", lambda *a, **k: pytest.fail("a request was made"))
    with pytest.raises(RuntimeError, match="mock"):
        L.Client(MODEL, provider=PROVIDER, prices=PRICES, cap_usd=1.0, max_tokens=10)


def test_no_run_folder_no_client(run, monkeypatch):
    monkeypatch.delenv("HARNESS_RUN_DIR")
    with pytest.raises(RuntimeError, match="HARNESS_RUN_DIR"):
        client([ok()])


# ------------------------------------------------------------------ the live sender, against a patched urlopen
class Reply:
    """What urlopen returns: a context manager whose read1 gives the body in the chunks listed."""

    def __init__(self, *chunks):
        self.chunks = list(chunks)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read1(self, n=-1):
        return self.chunks.pop(0) if self.chunks else b""


@pytest.fixture
def live(run, monkeypatch):
    monkeypatch.setenv("HARNESS_MOCK", "0")
    monkeypatch.setattr(L, "_key", lambda: "unit-test-value")
    sent = []

    def answer_with(item):
        def urlopen(req, timeout):
            sent.append((req, timeout))
            if isinstance(item, BaseException):
                raise item
            return item

        monkeypatch.setattr(L.urllib.request, "urlopen", urlopen)
        return sent

    return answer_with


def test_the_live_sender_posts_the_body_to_openrouter_and_the_reported_cost_is_booked(run, live):
    sent = live(Reply(json.dumps(ok(cost=0.03, request_id="gen-live")).encode()))
    rec = L.Client(MODEL, provider=PROVIDER, prices=PRICES, cap_usd=1.0, max_tokens=100, served=SERVED).call(MSGS)
    [(req, timeout)] = sent
    assert (req.full_url, req.get_method(), timeout) == ("https://openrouter.ai/api/v1/chat/completions", "POST", 600.0)
    assert json.loads(req.data) == {**rec["request"], "messages": MSGS}
    assert req.get_header("Authorization") == "Bearer unit-test-value"
    assert (rec["mock"], rec["request_id"], rec["event"]) == (False, "gen-live", "ok")
    assert (result(run)["cost_usd"], result(run)["api_calls"]) == (0.03, 1)  # the wrapper books it to the API budget
    log = (run / "llm_calls.jsonl").read_text()
    assert "unit-test-value" not in log and "Authorization" not in log and "Bearer" not in log


def _http_error(code, body):
    return urllib.error.HTTPError(L.URL, code, "error", {}, io.BytesIO(json.dumps(body).encode()))


RATE = {"error": {"code": 429, "message": "rate limited"}}


@pytest.mark.parametrize("raised,sent,status,body", [
    (_http_error(429, RATE), True, 429, RATE),
    (urllib.error.URLError(ConnectionRefusedError(61, "refused")), False, None, None),
    (urllib.error.URLError(TimeoutError("connect")), False, None, None),
    (http.client.RemoteDisconnected("closed"), True, None, None),
    (ConnectionResetError(54, "reset"), True, None, None),
])
def test_the_live_sender_maps_failures_to_protocol_9_4s_transport_error(live, raised, sent, status, body):
    live(raised)
    with pytest.raises(L.TransportError) as e:
        L.openrouter({"model": MODEL}, 600.0)
    assert (e.value.sent, e.value.status, e.value.body) == (sent, status, body)


def test_the_live_sender_reports_a_timeout_when_no_complete_reply_comes_in_time(live, monkeypatch):
    live(TimeoutError("timed out"))  # sent, and no response within the socket timeout
    with pytest.raises(TimeoutError):
        L.openrouter({}, 600.0)
    clock = iter([0.0, 10.0, 700.0])  # the reply is still arriving after 600 s
    monkeypatch.setattr(L, "_clock", lambda: next(clock))
    live(Reply(b'{"id": "gen-1",', b' "choices": []}'))
    with pytest.raises(TimeoutError):
        L.openrouter({}, 600.0)


def test_a_200_reply_that_is_not_json_is_a_transport_error(live):
    live(Reply(b"<html>bad gateway</html>"))
    with pytest.raises(L.TransportError) as e:
        L.openrouter({}, 600.0)
    assert (e.value.sent, e.value.body) == (True, "<html>bad gateway</html>")


def test_without_a_key_the_live_sender_stops_before_any_request(run, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr(L.urllib.request, "urlopen", lambda *a, **k: pytest.fail("a request was made"))
    with pytest.raises(RuntimeError, match="OPENROUTER_API_KEY"):
        L.openrouter({}, 600.0)


# ------------------------------------------------------------------ round 1, B2: the mock gate trusts no default
def _sender(declared):
    def send(body, timeout_s):
        return ok(cost=0.01, request_id="gen-local")

    if declared != "undeclared":
        send.mock = declared
    return send


@pytest.mark.parametrize("kind", [None, "dev", "official"])
@pytest.mark.parametrize("declared", ["undeclared", False, True])
def test_outside_a_mock_run_every_sender_but_the_live_one_is_refused(run, monkeypatch, kind, declared):
    monkeypatch.setenv("HARNESS_MOCK", "0")
    if kind:
        monkeypatch.setenv("HARNESS_RUN_KIND", kind)
    with pytest.raises(RuntimeError, match="mock"):
        L.Client(MODEL, send=_sender(declared), provider=PROVIDER, prices=PRICES, cap_usd=1.0, max_tokens=10, served=SERVED)
    assert not (run / "llm_calls.jsonl").exists() and not (run / "result.json").exists()


@pytest.mark.parametrize("declared", ["undeclared", False, None, 1])
def test_in_a_mock_run_a_sender_must_declare_mock_true(run, declared):
    with pytest.raises(RuntimeError, match="mock"):
        L.Client(MODEL, send=_sender(declared), provider=PROVIDER, prices=PRICES, cap_usd=1.0, max_tokens=10)


# ------------------------------------------------------------------ round 1, M1: breaks that survived r1's set
@pytest.mark.parametrize("prices,out_price", [
    ({"prompt": "0.000001", "completion": "0.000004"}, 4e-6),  # no reasoning price
    ({"prompt": "0.000001", "completion": "0.000004", "internal_reasoning": "0.000002"}, 4e-6),  # completion dearer
    ({"prompt": "0.000001", "completion": "0.000004", "internal_reasoning": "0.000005"}, 5e-6),  # reasoning dearer
])
def test_the_reserve_prices_max_tokens_at_the_dearer_output_price_and_counts_utf8_bytes(run, prices, out_price):
    msgs = [{"role": "user", "content": "Größe 5 €, Brötchen"}]  # ö, ö and ß take 2 bytes, € 3
    rec = client([TimeoutError()], prices=prices).call(msgs)
    n = len(json.dumps(msgs, ensure_ascii=False).encode())
    assert n == len(json.dumps(msgs, ensure_ascii=False)) + 5 and rec["prompt_bytes"] == n
    assert rec["reserve_usd"] == pytest.approx(n * 1e-6 + 1000 * out_price) and rec["charged_usd"] == rec["reserve_usd"]


@pytest.mark.parametrize("cost", [-5.0, float("nan"), float("inf"), True, "0.1", [0.1]])
def test_a_reported_cost_that_is_not_a_finite_non_negative_number_is_booked_at_the_reserve(run, cost):
    rec = client([ok(cost=cost, prompt_tokens=100, completion_tokens=50)]).call(MSGS)
    assert (rec["cost_usd"], rec["cost_source"]) == (None, None)
    assert rec["charged_usd"] == rec["reserve_usd"] > 100 * 1e-6 + 50 * 4e-6  # the reserve, not the table cost
    assert result(run)["llm"]["reserved_usd"] == rec["reserve_usd"]


@pytest.mark.parametrize("body", [
    ok() | {"error": {"code": 502, "message": "provider failed"}},  # a top-level error beside the choices
    ok() | {"choices": [ok()["choices"][0] | {"error": {"code": 502, "message": "provider failed"}}]},  # in the choice
    ok(finish_reason="error"),
])
def test_an_error_beside_the_choices_in_the_choice_or_as_the_finish_reason_is_a_transport_error(run, body):
    rec = client([body, ok(request_id="gen-2")]).call(MSGS)
    assert [x["event"] for x in lines(run)] == ["transport", "ok"] and rec["request_id"] == "gen-2"


def test_a_good_reply_with_a_null_error_field_is_ok_and_sent_once(run):  # round 1, m1
    c = client([ok() | {"error": None}, ok()])
    assert c.call(MSGS)["event"] == "ok" and len(c.send.bodies) == 1


@pytest.mark.parametrize("raised", [http.client.IncompleteRead(b'{"id":'), ConnectionResetError(54, "reset")])
def test_a_drop_while_the_reply_is_read_counts_as_sent_and_is_booked_at_the_reserve(run, live, raised):
    class Drops(Reply):
        def read1(self, n=-1):
            raise raised

    live(Drops())
    with pytest.raises(L.TransportError) as e:
        L.openrouter({}, 600.0)
    assert e.value.sent is True
    rec = L.Client(MODEL, provider=PROVIDER, prices=PRICES, cap_usd=1.0, max_tokens=100, served=SERVED,
                   sleep=[].append).call(MSGS)
    assert (rec["event"], rec["sent"]) == ("transport", True) and rec["charged_usd"] == rec["reserve_usd"] > 0


def test_every_line_is_fsynced_before_the_call_returns(run, monkeypatch):
    synced, fsync = [], L.os.fsync
    monkeypatch.setattr(L.os, "fsync", lambda fd: (synced.append(fd), fsync(fd)))
    client([L.TransportError("dropped", sent=True), ok()]).call(MSGS)
    assert len(synced) == len(lines(run)) == 2


# ------------------------------------------------------------------ round 1, M2: clients of one run take turns
def _slow(body, timeout_s):
    time.sleep(0.2)
    return ok(cost=0.6)


_slow.mock = True
RACE = {"provider": PROVIDER, "prices": {"prompt": 0, "completion": 0, "request": 0.6}, "cap_usd": 1.0, "max_tokens": 1,
        "served": SERVED}  # reserve 0.6, each reply 0.6, cap 1.0: one call fits, two do not


def test_two_threads_of_one_run_calling_at_once_never_both_pass_the_cap(run):
    gate = threading.Barrier(2)

    def go():
        c = L.Client(MODEL, send=_slow, **RACE)
        gate.wait()
        try:
            c.call(MSGS)
            return "sent"
        except L.BudgetExceeded:
            return "stopped"

    with ThreadPoolExecutor(2) as pool:
        out = [f.result() for f in [pool.submit(go) for _ in range(2)]]  # a crash in either thread raises here
    assert sorted(out) == ["sent", "stopped"]
    assert sum(x["charged_usd"] for x in lines(run)) == 0.6 == result(run)["llm"]["charged_usd"]


CHILD = """
import sys, time
from experiments import llm_client as L
def slow(body, timeout_s):
    time.sleep(0.3)
    return L.response("{}", model="maker/model-x", provider="Maker", cost=0.6)
slow.mock = True
c = L.Client("maker/model-x", send=slow, provider="maker", prices={"prompt": 0, "completion": 0, "request": 0.6},
             cap_usd=1.0, max_tokens=1, served=("maker/model-x", "Maker"))
while time.time() < float(sys.argv[1]):
    pass
try:
    c.call([{"role": "user", "content": "obs"}])
    print("sent")
except L.BudgetExceeded:
    print("stopped")
"""


def test_two_processes_of_one_run_calling_at_once_never_both_pass_the_cap(run):
    go, root = str(time.time() + 2.0), Path(L.__file__).resolve().parents[1]
    procs = [subprocess.Popen([sys.executable, "-c", CHILD, go], cwd=root, env=dict(os.environ), text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(2)]
    out = [p.communicate(timeout=120) for p in procs]
    assert sorted(o.strip() for o, _ in out) == ["sent", "stopped"], out
    assert sum(x["charged_usd"] for x in lines(run)) == 0.6 == result(run)["llm"]["charged_usd"]


def test_merging_into_result_json_from_four_threads_loses_no_update(run):
    keys = ("a", "b", "c", "d")

    def go(key):
        for i in range(300):
            L.merge_result(run, **{key: i})

    with ThreadPoolExecutor(len(keys)) as pool:
        for f in [pool.submit(go, k) for k in keys]:
            f.result()  # a crash in any thread raises here
    assert [result(run)[k] for k in keys] == [299] * len(keys)
    assert sorted(p.name for p in run.iterdir()) == ["result.json"]  # no temporary file left behind


# ------------------------------------------------------------------ round 1, M3: what a call counts as (9.4)
TRANSPORT = L.TransportError("HTTP 429", sent=True, status=429)


@pytest.mark.parametrize("script,events,counted", [
    ([ok()], ["ok"], "ok"),
    ([TimeoutError()], ["timeout"], "timeout"),
    ([ok(refusal="no")], ["refusal"], "refusal"),
    ([TRANSPORT, ok()], ["transport", "ok"], "ok"),
    ([TRANSPORT, TRANSPORT], ["transport", "transport"], "transport"),
    ([TRANSPORT, TimeoutError()], ["transport", "timeout"], "transport"),  # the retry failed: no reply came
    ([TRANSPORT, ok(refusal="no")], ["transport", "refusal"], "refusal"),  # a reply came: the model refused
])
def test_what_a_call_counts_as_after_a_failed_retry(run, script, events, counted):
    rec = client(script).call(MSGS)
    log = lines(run)
    assert [x["event"] for x in log] == events and rec["counted_as"] == log[-1]["counted_as"] == counted
    assert all(x["counted_as"] is None for x in log[:-1])


# ------------------------------------------------------------------ round 1, m2: a reply that is not valid Unicode
def test_a_reply_that_is_not_valid_unicode_is_logged_as_no_reply(run):
    content = '{"skus": {}, "notes": "\ud800"}'  # a lone surrogate, which only a JSON escape can produce
    seen = []
    rec = client([ok(content)]).call(MSGS, outcome=lambda r: seen.append(r) or "hook ran")
    [line] = lines(run)
    assert (rec["event"], rec["reply"], rec["reply_sha256"], rec["outcome"], seen) == ("ok", None, None, "hook ran", [None])
    assert line["response"]["choices"][0]["message"]["content"] == content and result(run)["api_calls"] == 1


# ------------------------------------------------------------------ T4.1a (1): no key, no client
def test_without_a_key_a_live_client_is_refused_before_anything_is_booked(run, monkeypatch):
    monkeypatch.setenv("HARNESS_MOCK", "0")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr(L.urllib.request, "urlopen", lambda *a, **k: pytest.fail("a request was made"))
    with pytest.raises(RuntimeError, match="OPENROUTER_API_KEY"):
        c = L.Client(MODEL, provider=PROVIDER, prices=PRICES, cap_usd=1.0, max_tokens=10, served=SERVED)
        c.call(MSGS)
    assert list(run.iterdir()) == []  # no result.json, so the wrapper books nothing


# ------------------------------------------------------------------ T4.1a (1): a key a header cannot carry
@pytest.mark.parametrize("value", [  # test values, not keys
    "test-value-not-a-key\r", "test-value-not-a-key\n", "test-value-not-a-key\t", "test-value not-a-key",
    "\u201ctest-value-not-a-key\u201d", ""])
def test_a_key_a_header_cannot_carry_refuses_the_client_without_showing_it(run, monkeypatch, value):
    # on a6500fa a trailing \r or \n reached http.client, whose ValueError printed the whole Authorization value
    monkeypatch.setenv("HARNESS_MOCK", "0")
    monkeypatch.setenv("OPENROUTER_API_KEY", value)
    monkeypatch.setattr(L.urllib.request, "urlopen", lambda *a, **k: pytest.fail("a request was made"))
    with pytest.raises(RuntimeError, match="OPENROUTER_API_KEY") as e:
        L.Client(MODEL, provider=PROVIDER, prices=PRICES, cap_usd=1.0, max_tokens=10, served=SERVED)
    assert "not-a-key" not in str(e.value) and list(run.iterdir()) == []


def test_a_key_of_printable_ascii_without_spaces_is_accepted(run, monkeypatch):
    monkeypatch.setenv("HARNESS_MOCK", "0")
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-value-not-a-key")
    monkeypatch.setattr(L.urllib.request, "urlopen", lambda *a, **k: pytest.fail("a request was made"))
    L.Client(MODEL, provider=PROVIDER, prices=PRICES, cap_usd=1.0, max_tokens=10, served=SERVED)
    assert list(run.iterdir()) == []  # making the client sends nothing and books nothing


# ------------------------------------------------------------------ T4.1a (2): the table cost prices reasoning tokens
TABLE = {"prompt": "0.000001", "completion": "0.000004", "internal_reasoning": "0.00001"}  # reasoning dearer


def _uncosted(reasoning="absent"):
    """A reply of 100 prompt and 50 completion tokens that reports no cost, with the reasoning count given."""
    resp = ok(prompt_tokens=100, completion_tokens=50)
    del resp["usage"]["cost"]
    if reasoning == "absent":
        del resp["usage"]["completion_tokens_details"]
    else:
        resp["usage"]["completion_tokens_details"]["reasoning_tokens"] = reasoning
    return resp


@pytest.mark.parametrize("reasoning_price", [
    1e-5,  # dearer than completion: those 40 tokens cost 1e-5 each, in place of 4e-6
    4e-6,  # equal, as every model OpenRouter lists with a reasoning price but one has it: the formula is unchanged
    2e-6,  # cheaper (one model listed): no discount is booked, so the cost stays at the completion price
])
def test_the_table_cost_prices_reported_reasoning_tokens_at_the_reasoning_price_in_place_of_completion(run, reasoning_price):
    # OpenRouter counts reasoning inside completion_tokens (D-0226): a reasoning token is billed at its own price
    # instead of the completion price, so the booked cost adds the difference when the reasoning price is dearer
    rec = client([_uncosted(40)], prices=TABLE | {"internal_reasoning": reasoning_price}).call(MSGS)
    replaced = 100 * 1e-6 + (50 - 40) * 4e-6 + 40 * reasoning_price
    booked = 100 * 1e-6 + 50 * 4e-6 + 40 * max(reasoning_price - 4e-6, 0)
    assert rec["cost_source"] == "table" and rec["charged_usd"] == pytest.approx(booked) and booked >= replaced - 1e-12
    assert rec["charged_usd"] <= rec["reserve_usd"]


@pytest.mark.parametrize("reasoning", ["absent", None, -3, "40", True, float("nan")])
def test_a_reply_with_no_valid_reasoning_count_is_priced_as_if_every_output_token_were_reasoning(run, reasoning):
    rec = client([_uncosted(reasoning)], prices=TABLE).call(MSGS)
    assert rec["cost_source"] == "table" and rec["charged_usd"] == pytest.approx(100 * 1e-6 + 50 * 1e-5)  # all at 1e-5


def test_a_table_cost_is_never_above_the_reserve(run):
    msgs = [{"role": "user", "content": "x"}]
    n = len(json.dumps(msgs, ensure_ascii=False).encode())
    resp = ok(prompt_tokens=n, completion_tokens=1000)  # a token for every byte, and max_tokens of output
    del resp["usage"]["cost"], resp["usage"]["completion_tokens_details"]  # so every output token may be reasoning
    rec = client([resp], prices=TABLE | {"request": "0.001"}).call(msgs)
    assert rec["cost_source"] == "table" and rec["charged_usd"] == pytest.approx(rec["reserve_usd"])


# ------------------------------------------------------------------ T4.1a (4), r2 m1: an empty sender is still a sender
class Falsy(list):
    """A callable sender that is falsy, as an empty list is."""

    def __call__(self, body, timeout_s):
        return ok()


def test_a_falsy_sender_outside_a_mock_run_is_refused_not_swapped_for_the_live_one(run, monkeypatch):
    monkeypatch.setenv("HARNESS_MOCK", "0")
    monkeypatch.setattr(L, "_key", lambda: "unit-test-value")
    monkeypatch.setattr(L.urllib.request, "urlopen", lambda *a, **k: pytest.fail("a request was made"))
    with pytest.raises(RuntimeError, match="mock"):
        L.Client(MODEL, send=Falsy(), provider=PROVIDER, prices=PRICES, cap_usd=1.0, max_tokens=10, served=SERVED)


def test_a_falsy_sender_in_a_mock_run_is_the_one_used(run):
    send = Falsy()
    send.mock = True
    rec = L.Client(MODEL, send=send, provider=PROVIDER, prices=PRICES, cap_usd=1.0, max_tokens=10, served=SERVED).call(MSGS)
    assert (rec["event"], rec["mock"]) == ("ok", True)


# ------------------------------------------------------------------ T4.1a (4), r2 m2: a failed merge leaves no file
def test_a_merge_that_cannot_be_serialised_leaves_no_temporary_file(run):
    L.merge_result(run, metrics={"days": 2})
    with pytest.raises(TypeError):
        L.merge_result(run, metrics={"days": np.int64(2)})  # numpy integers are not JSON
    assert sorted(p.name for p in run.iterdir()) == ["result.json"] and result(run)["metrics"] == {"days": 2}


def test_a_merge_whose_rename_fails_leaves_no_temporary_file(run, monkeypatch):
    def refuse(src, dst):
        raise OSError("disk full")

    monkeypatch.setattr(L.os, "replace", refuse)
    with pytest.raises(OSError, match="disk full"):
        L.merge_result(run, metrics={"days": 2})
    assert list(run.iterdir()) == []


# ------------------------------------------------------------------ T4.1a (4), r2 m3: a call inside a call is refused
def test_a_call_made_from_inside_a_call_to_the_same_run_is_refused_not_left_waiting(run):
    c, out = client([ok(), ok()]), {}

    def go():
        try:
            c.call(MSGS, outcome=lambda _: c.call(MSGS))  # the inner call needs the run's lock, which this thread holds
        except RuntimeError as e:
            out["error"] = str(e)

    t = threading.Thread(target=go, daemon=True)  # daemon, so a call left waiting cannot hold up the test run
    t.start()
    t.join(timeout=10)
    assert not t.is_alive() and "same run" in out.get("error", "")
    [line] = lines(run)
    assert "same run" in line["outcome_error"] and len(c.send.bodies) == 1
