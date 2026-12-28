"""The logged model client (T4.1): one code path for every model, through OpenRouter's chat completions
(D-0015; protocol 9.1, 9.4, 9.6, 10.5). Decisions: D-0192 (the log), D-0226 (the cost booked; supersedes
D-0221, D-0208 and D-0193), D-0227 (the budget stop and the key; supersedes D-0222, D-0207 and D-0194), D-0223
(senders and params; supersedes D-0210 and D-0195), D-0209 (what a call counts as after a failed retry).

    c = Client("<model id>", provider="<provider slug>", prices=<OpenRouter pricing>, cap_usd=..., max_tokens=...,
               params={...}, served=("<model as served>", "<provider as served>"))
    rec = c.call(messages, context={...}, outcome=lambda reply: parse_outcome(parse_reply(reply, obs, space)[1]))

Routing. Every request names one provider in provider.order with allow_fallbacks false, require_parameters
true, data_collection "deny" and zdr true (zero data retention). params may set only what protocol 9.5 lets a
tuning attempt change, temperature and reasoning (the output limit is max_tokens). reasoning must be an object,
and its max_tokens, if set, a whole number from 1 to max_tokens.

Events (protocol 9.4). call() makes one attempt, and a second 30 s after a transport error. It returns the last
attempt's line. rec["event"] is that attempt's event:
  ok          a reply came; rec["reply"] is its text, or None if the message had none or held text that is
              not valid Unicode (a lone surrogate, which only a JSON escape gives)
  refusal     message.refusal set, finish_reason "content_filter" or native_finish_reason "refusal"
  transport   an HTTP error status, a refused or dropped connection, or a 200 whose body has a non-null error,
              has no choice, has an error in the choice, ends with finish_reason "error" or is not JSON
  timeout     sent, and no complete reply within 600 s; never retried
rec["counted_as"] is what the runner acts on and counts: the event, except that a retry which times out after
a transport error counts as transport (D-0209). Whether a reply parses is the runner's
(storegym.text.parse_reply); outcome(reply), run on an ok reply, puts its result in the same line.

The budget stop (protocol 10.5). cap_usd must be a finite number above 0, every price a finite number of at
least 0 with some price above 0, and max_tokens a whole number of at least 1; anything else refuses the run.
A live client also refuses to start unless OPENROUTER_API_KEY is set to printable ASCII with no space, so
nothing is ever booked for a request that cannot be sent, and no error message can carry the key. Calls of one
run take turns: call() holds an exclusive lock on the run's log for its whole
length, so clients in other threads or processes of the run wait, and each check sees every earlier call. A
call from inside a call to the same run in the same thread (an outcome hook calling a client) is refused,
since it would wait for ever; a hook that starts another thread and waits for it can still deadlock. Before
each attempt the client reads the run's spend from the log. Unless that plus the attempt's reserve is at
most cap_usd (a NaN fails), or if the run has stopped before, it writes a budget_stop line, sends nothing and
raises BudgetExceeded; every later call in the run does the same. The reserve is an upper bound on the
attempt's cost: the request price, plus prompt_bytes (the UTF-8 bytes of json.dumps(messages,
ensure_ascii=False); each token is at least one byte) at the prompt price, plus max_tokens at the dearer of
the completion and reasoning prices. After the attempt it books the cost the provider reports, if that is a
finite number of at least 0. If the provider reports no cost, it books the table cost: the request price, plus
the reported prompt tokens at the prompt price, the completion tokens at the completion price, and for each
reasoning token the amount by which the reasoning price exceeds the completion price, if it does. Every
completion token counts as reasoning when no valid reasoning count is reported. OpenRouter counts reasoning
inside completion_tokens, and its model list gives every model with a reasoning price one equal to or below
its completion price, so a reasoning token is read as billed at its own price in place of the completion price
(D-0226). A table cost is never above the reserve. Otherwise, including a reported cost that is not such a number, it books the reserve when the
request was sent, else 0. So the run's spend stays within the cap unless a reply costs more than its reserve
(a provider whose max_tokens does not bound reasoning, or a wrong table); then that one reply is booked in
full and the run stops.

The log. One JSON line per attempt, and per refused call, appended to $HARNESS_RUN_DIR/llm_calls.jsonl, and
flushed and fsynced before call() returns. After every line, and before every request (the attempt in flight
counted at its reserve), result.json gets api_calls (attempts made), cost_usd (the run's booked spend; 0 in a
mock run, whose costs are scripted), cost_kind "api" and llm (calls, charged_usd, reported_usd, reserved_usd,
budget_stop, mock), merged into what the file holds. The wrapper books cost_usd to the lab's API budget even
if the run crashes or is killed. A context that is not JSON is refused before any request. A runner that
writes result.json merges into it too (merge_result, which locks the run folder). Every line has these keys,
null where they do not apply:
  ts, latency_s              UTC start of the attempt; seconds until it ended
  run_id, mock               HARNESS_RUN_ID; true in a mock run (HARNESS_MOCK=1)
  call, attempt, context     the run's call number, 1 or 2, and the caller's labels (episode, day, purpose)
  model, request             the model ID exactly as requested; the body as sent, without messages
  prompt_sha256, prompt_bytes, prompt_tokens_wrapper
                             SHA-256 of the messages' canonical JSON (prompt_sha256(): sorted keys, no spaces),
                             the reserve's prompt_bytes (above; not the canonical form), and
                             storegym.text.count_tokens of each message's content (D-0179)
  event, counted_as, sent, http_status, error
                             counted_as only on a call's last line
  request_id                 the provider's ID for the generation (OpenRouter's "id")
  served_model, served_provider, served_mismatch
                             as the reply names them; true if they differ from served, null if served is None
  finish_reason, native_finish_reason, refusal
  input_tokens, output_tokens, reasoning_tokens, cached_tokens
                             as the provider reports them (usage.prompt_tokens, .completion_tokens,
                             .completion_tokens_details.reasoning_tokens, .prompt_tokens_details.cached_tokens)
  cost_usd, cost_source      the attempt's cost and "provider" or "table"; null if unknown
  reserve_usd, charged_usd, run_charged_usd, cap_usd
                             the reserve, what was booked, the run's spend after it, the cap
  reply, reply_sha256, reply_tokens_wrapper
                             the reply's text, its SHA-256 (UTF-8) and its count_tokens
  response                   the provider's body exactly as received (JSON, or text if it is not JSON)
  outcome, outcome_error     outcome(reply), or the error it raised

Calls from file (protocol 10.4). resume(calls) gives the client the calls of an earlier run of the same episode, which the
runner has copied into this run's log. call() then hands them down one after the other, each as the last line of that call,
before it sends anything: no request, no wait and no new line, but outcome(reply) runs as it did then. A prompt that has not
the logged prompt_sha256 raises instead. on_file() says which calls of a log are handed down. Their lines keep the ID of the
run that made each call. cost_usd, charged_usd and run_charged_usd are 0 in them, since that run has booked the cost
(response still has what the provider reported). So api_calls and llm.calls count them, and the spend and the cap do not.

Senders and mock runs. send=None means the live sender; any other value, even a falsy one, is the sender itself.
Outside a mock run only the live sender, openrouter, may run. In a mock run (HARNESS_MOCK
is "1", which ./h run exec sets only for --mock runs) only a sender whose mock attribute is True may run, such as
Scripted, the test double, which itself refuses to start outside a mock run. The harness marks mock runs,
never lets them be official and never lets them be cited. A model call outside ./h run exec (no
HARNESS_RUN_DIR) is refused.

`python -m experiments.llm_client` is the smoke check: the double through the real wrapper, played until the
budget stop (main()).
"""
from __future__ import annotations

import datetime as dt
import fcntl
import hashlib
import http.client
import itertools
import json
import math
import os
import re
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from storegym.text import count_tokens

URL = "https://openrouter.ai/api/v1/chat/completions"
TIMEOUT_S = 600.0  # protocol 9.4
RETRY_WAIT_S = 30.0  # protocol 9.4
PARAMS = {"temperature", "reasoning"}  # protocol 9.5's call parameters; the output limit is max_tokens (D-0223)
FLAGS = ("fallback", "price_unusable", "order_unusable", "order_set_down")
_HELD = threading.local()  # per thread: the run logs whose lock this thread holds in a call
KEYS = ("ts", "latency_s", "run_id", "mock", "call", "attempt", "context", "model", "request", "prompt_sha256",
        "prompt_bytes", "prompt_tokens_wrapper", "event", "counted_as", "sent", "http_status", "error", "request_id",
        "served_model", "served_provider", "served_mismatch", "finish_reason", "native_finish_reason", "refusal",
        "input_tokens", "output_tokens", "reasoning_tokens", "cached_tokens", "cost_usd", "cost_source",
        "reserve_usd", "charged_usd", "run_charged_usd", "cap_usd", "reply", "reply_sha256", "reply_tokens_wrapper",
        "response", "outcome", "outcome_error")


class TransportError(Exception):
    """Protocol 9.4's transport error. sent: the request may have reached the provider, so it may be billed."""

    def __init__(self, msg, *, sent, status=None, body=None):
        super().__init__(msg)
        self.sent, self.status, self.body = sent, status, body


class BudgetExceeded(RuntimeError):
    """The run's spend plus the next attempt's reserve passes the cap (protocol 10.5). Nothing was sent."""


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def prompt_sha256(messages) -> str:
    return _sha(json.dumps(messages, sort_keys=True, ensure_ascii=False, separators=(",", ":")))


def _get(x, *path):
    for k in path:
        try:
            x = x[k]
        except (KeyError, IndexError, TypeError):
            return None
    return x


def _usd(x):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and x >= 0 else None


def _number(x, what, *, positive=False, text=False):
    """x as a float, or ValueError unless it is a finite number at least 0 (above 0 if positive). A string is
    read only if text (OpenRouter lists prices as strings)."""
    v = math.nan
    if isinstance(x, (int, float)) and not isinstance(x, bool) or text and isinstance(x, str):
        try:
            v = float(x)
        except ValueError:
            pass
    if not (math.isfinite(v) and (v > 0 if positive else v >= 0)):
        raise ValueError(f"{what} must be a finite number {'above' if positive else 'of at least'} 0, not {x!r}")
    return v


def _text(x):
    """x if it is a str that UTF-8 can hold, else None. A lone surrogate, which only a JSON escape gives, cannot
    be hashed or counted, and as no reply it parses as a whole-day fallback."""
    if not isinstance(x, str):
        return None
    try:
        x.encode()
    except UnicodeEncodeError:
        return None
    return x


def on_file(lines, lost=None, whole=False):
    """The calls in an earlier run's log that a further run of the episode is not to make anew (protocol 10.4): for each day from day 0 on
    the lines of its call, with a cost of 0. lines: an iterator over what the log's lines say. A call without counted_as had not ended.
    After a served-model mismatch the calls are new from its day on, and after any other end of that run from the first of the last
    transport fallbacks on. lost: the day from which the log counts as lost; no line behind the call before it is asked for, since a loss of
    power can leave anything there. whole: the run ended ok, and every fallback stands."""
    calls, tries = [], []
    while len(calls) != lost and (c := next(lines, None)) is not None:
        if c["event"] != "budget_stop":
            tries.append(c)
        if c["counted_as"]:                                      # the last line of its call
            calls.append(tries)
            tries = []
    if [c[-1]["context"]["day"] for c in calls] != list(range(len(calls))):
        raise ValueError("lacks a day before one that it has")
    mismatch = [day for day, c in enumerate(calls) if c[-1]["served_mismatch"]]
    calls = calls[:min([*mismatch, len(calls)])]
    while calls and not (whole or mismatch) and calls[-1][-1]["counted_as"] == "transport":
        calls.pop()
    return [[c | {"cost_usd": 0.0, "charged_usd": 0.0, "run_charged_usd": 0.0} for c in call] for call in calls]


def merge_result(run_dir, **keys):
    """Set keys in run_dir/result.json, keeping the rest. It holds a lock on the run folder, so writers in other
    threads or processes lose no update, and writes a temporary file of its own that it renames, so the file is
    never half written. A merge that fails (a value JSON cannot hold, a full disk) removes its temporary file, since
    ./h run exec records every file in the run folder."""
    path, folder = Path(run_dir) / "result.json", os.open(run_dir, os.O_RDONLY)
    try:
        fcntl.flock(folder, fcntl.LOCK_EX)
        data = json.loads(path.read_text()) if path.exists() else {}
        fd, tmp = tempfile.mkstemp(dir=run_dir, prefix="result.json.", suffix=".tmp")
        try:
            with os.fdopen(fd, "w") as f:
                f.write(json.dumps(data | keys, indent=1))
            os.replace(tmp, path)
        except BaseException:
            Path(tmp).unlink(missing_ok=True)
            raise
    finally:
        os.close(folder)  # releases the lock


def parse_outcome(report) -> dict:
    """storegym.text.parse_reply's report as the log keeps it: parsed, the SKU labels under each flag, and the
    notes' count_tokens. The runner sums order_set_down into order_qmax_setdowns (D-0178) and applies 9.3's cap."""
    return {"parsed": bool(report["parsed"]), "notes_tokens": count_tokens(report["notes"]),
            **{k: [f"S{i + 1:02d}" for i, f in enumerate(report[k]) if f] for k in FLAGS}}


# ------------------------------------------------------------------ the live sender
_clock = time.monotonic


KEY = re.compile(r"[!-~]+")  # printable ASCII and no space: a value an HTTP header carries as it is


def _key() -> str:
    """The key, or RuntimeError. A line end or a non-ASCII character in it would make http.client raise with the
    whole Authorization value in its message, so such a key is refused here, and the message never shows it."""
    key = os.environ.get("OPENROUTER_API_KEY", "")
    if not KEY.fullmatch(key):
        raise RuntimeError("OPENROUTER_API_KEY is unset, empty, or holds a space, a line end or a character outside "
                           "printable ASCII (D-0015, D-0227); its value is not shown, and no request was made")
    return key


def _body(raw: bytes):
    try:
        return json.loads(raw)
    except ValueError:
        return raw.decode(errors="replace")


def openrouter(body: dict, timeout_s: float) -> dict:
    """POST body to OpenRouter; the reply's JSON, or TransportError, or TimeoutError (sent, no complete reply in
    time). The key goes in the Authorization header only, which nothing logs."""
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {_key()}", "Content-Type": "application/json"})
    deadline = _clock() + timeout_s
    try:
        r = urllib.request.urlopen(req, timeout=timeout_s)
    except urllib.error.HTTPError as e:
        try:
            raw = e.read()
        except (OSError, http.client.HTTPException):
            raw = b""
        raise TransportError(f"HTTP {e.code}", sent=True, status=e.code, body=_body(raw) if raw else None) from None
    except urllib.error.URLError as e:  # connecting or sending failed: nothing reached OpenRouter
        raise TransportError(f"not sent: {e.reason}", sent=False) from None
    except TimeoutError:
        raise
    except (OSError, http.client.HTTPException) as e:
        raise TransportError(f"dropped: {type(e).__name__}: {e}", sent=True) from None
    chunks = []
    # ponytail: the socket timeout is per read, so a stall is noticed up to timeout_s after the last byte; the
    # verdict is still exact, because any reply not complete by the deadline is a timeout.
    try:
        with r:
            while True:
                chunk = r.read1(65536)
                if _clock() > deadline:
                    raise TimeoutError(f"no complete reply within {timeout_s:g} s")
                if not chunk:
                    break
                chunks.append(chunk)
    except TimeoutError:
        raise
    except (OSError, http.client.HTTPException) as e:
        raise TransportError(f"dropped: {type(e).__name__}: {e}", sent=True) from None
    resp = _body(b"".join(chunks))
    if not isinstance(resp, dict):
        raise TransportError("a 200 reply that is not a JSON object", sent=True, status=200, body=resp)
    return resp


# ------------------------------------------------------------------ the test double
class Scripted:
    """The test double: plays the items of script in order, returning each reply (a dict in OpenRouter's shape,
    see response()) or raising each exception. It runs only when HARNESS_MOCK is "1"."""

    mock = True

    def __init__(self, script):
        if os.environ.get("HARNESS_MOCK") != "1":
            raise RuntimeError("the test double runs only in a mock run (HARNESS_MOCK=1, ./h run exec --mock)")
        self.script, self.bodies = iter(script), []

    def __call__(self, body, timeout_s):
        self.bodies.append(body)
        item = next(self.script, None)
        if item is None:
            raise RuntimeError("the double's script is used up")
        if isinstance(item, BaseException):
            raise item
        return item


def response(content, *, model, provider, cost=0.0, prompt_tokens=0, completion_tokens=0, reasoning_tokens=0,
             cached_tokens=0, finish_reason="stop", native_finish_reason=None, refusal=None, request_id="gen-0"):
    """A chat-completions reply in OpenRouter's documented shape, for the double's scripts."""
    return {"id": request_id, "object": "chat.completion", "model": model, "provider": provider,
            "choices": [{"index": 0, "finish_reason": finish_reason,
                         "native_finish_reason": native_finish_reason or finish_reason,
                         "message": {"role": "assistant", "content": content, "refusal": refusal}}],
            "usage": {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens,
                      "total_tokens": prompt_tokens + completion_tokens, "cost": cost,
                      "prompt_tokens_details": {"cached_tokens": cached_tokens},
                      "completion_tokens_details": {"reasoning_tokens": reasoning_tokens}}}


# ------------------------------------------------------------------ the client
def _event(resp) -> str:
    choice = _get(resp, "choices", 0)
    if not isinstance(choice, dict) or resp.get("error") or choice.get("error") or choice.get("finish_reason") == "error":
        return "transport"
    if _get(choice, "message", "refusal") or choice.get("finish_reason") == "content_filter" \
            or choice.get("native_finish_reason") == "refusal":
        return "refusal"
    return "ok"


class Client:
    def __init__(self, model, *, provider, prices, cap_usd, max_tokens, params=None, served=None, zdr=True,
                 send=None, sleep=time.sleep, timeout_s=TIMEOUT_S):
        self.mock = os.environ.get("HARNESS_MOCK") == "1"
        self.send = openrouter if send is None else send  # an empty (falsy) sender is still that sender
        live = self.send is openrouter
        if (live or getattr(self.send, "mock", None) is not True) if self.mock else not live:
            raise RuntimeError("in a mock run (HARNESS_MOCK=1) only a sender declaring mock = True runs, such as the "
                               "test double; outside a mock run only the live sender, openrouter (D-0223)")
        if live:
            _key()  # no key, no client: nothing may be booked for a request that cannot be sent (T4.1a)
        run_dir = os.environ.get("HARNESS_RUN_DIR")
        if not run_dir:
            raise RuntimeError("HARNESS_RUN_DIR is unset: model calls are made only inside ./h run exec (lab-runs)")
        if served is None and os.environ.get("HARNESS_RUN_KIND") == "official":
            raise RuntimeError("an official run needs the frozen served model and provider (protocol 9.4)")
        if isinstance(max_tokens, bool) or not isinstance(max_tokens, int) or max_tokens < 1:
            raise ValueError(f"max_tokens must be a whole number of at least 1, not {max_tokens!r}")
        params = dict(params or {})
        reasoning = params.get("reasoning", {})
        budget = reasoning.get("max_tokens") if isinstance(reasoning, dict) else None
        if set(params) - PARAMS or not isinstance(reasoning, dict) or "max_tokens" in reasoning and (
                isinstance(budget, bool) or not isinstance(budget, int) or not 1 <= budget <= max_tokens):
            raise ValueError(f"params may set only {sorted(PARAMS)}; reasoning is an object whose max_tokens, if set, "
                             f"is a whole number from 1 to max_tokens; not {params}")
        if not {"prompt", "completion"} <= set(prices):
            raise ValueError(f"prices need prompt and completion, not {prices}")
        self.prices = {k: _number(prices.get(k, 0), f"price {k}", text=True)  # OpenRouter's -1 (variable) refused
                       for k in ("prompt", "completion", "request", "internal_reasoning")}
        p = self.prices
        if not (p["request"] or p["prompt"] or p["completion"] or p["internal_reasoning"]):
            raise ValueError("every price is 0, so no reserve could bound a call")
        self.model, self.cap, self.max_tokens, self.served = model, _number(cap_usd, "cap_usd", positive=True), \
            max_tokens, served
        self.sleep, self.timeout_s, self.run_dir = sleep, timeout_s, Path(run_dir)
        self.request = {"model": model, "max_tokens": max_tokens, **params,
                        "provider": {"order": [provider], "allow_fallbacks": False, "require_parameters": True,
                                     "data_collection": "deny", "zdr": zdr}}
        self.log = self.run_dir / "llm_calls.jsonl"
        self._offset, self.calls, self.attempts, self.stopped, self.kept = 0, 0, 0, False, []
        self.charged = self.reported = self.reserved = 0.0

    def _sync(self):
        """Read the lines added to the run's log since the last read, by any client of this run."""
        if not self.log.exists():
            return
        with open(self.log, "rb") as f:
            f.seek(self._offset)
            new = f.read()
        self._offset += len(new)
        for rec in map(json.loads, new.splitlines()):
            self.calls = max(self.calls, rec["call"])
            if rec["event"] == "budget_stop":
                self.stopped = True
                continue
            self.attempts += 1
            self.charged += rec["charged_usd"]
            if rec["cost_usd"] is None:
                self.reserved += rec["charged_usd"]
            else:
                self.reported += rec["cost_usd"]

    def _book(self, in_flight=0.0):
        """result.json's totals; an attempt in flight counts at its reserve, so a run killed mid-request books it."""
        charged = self.charged + in_flight
        merge_result(self.run_dir, api_calls=self.attempts + (in_flight > 0), cost_usd=0 if self.mock else charged,
                     cost_kind="api", llm={"mock": self.mock, "calls": self.calls, "charged_usd": charged,
                                           "reported_usd": self.reported, "reserved_usd": self.reserved + in_flight,
                                           "budget_stop": self.stopped})

    def _write(self, rec):
        with open(self.log, "a") as f:
            f.write(json.dumps(rec) + "\n")
            f.flush()
            os.fsync(f.fileno())
        self._sync()
        self._book()

    def call(self, messages, *, context=None, outcome=None) -> dict:
        json.dumps(context)  # a line that cannot be written must fail before the request, not after it
        held, run = _HELD.__dict__.setdefault("logs", set()), os.path.realpath(self.log)
        if run in held:  # this thread holds the run's lock already (an outcome hook calling a client), so it would wait for ever
            raise RuntimeError("a call from inside a call to the same run, in the same thread, is refused (T4.1a)")
        # ponytail: one call at a time per run, so a run's calls never overlap; parallel episodes go in separate
        # runs, each with its own cap (D-0227). In-flight reserves in a shared file would allow overlap.
        with open(self.log, "a") as turn:
            fcntl.flock(turn, fcntl.LOCK_EX)
            held.add(run)
            try:
                return self._call(messages, context, outcome)
            finally:
                held.discard(run)

    def resume(self, calls):
        """From now on call() hands down these calls of on_file(), whose lines the run's log has already."""
        self.kept = list(calls)
        self._sync()
        self._book()                                             # a run that asks nothing new says too that its model is a live one

    def _call(self, messages, context, outcome) -> dict:
        self._sync()
        if self.kept:
            *_, rec = self.kept.pop(0)
            if prompt_sha256(messages) != rec["prompt_sha256"]:
                raise RuntimeError(f"the prompt is not the one that {rec['run_id']} sent for {rec['context']}, so its answer is not handed down "
                                   "(protocol 10.4)")
            if outcome is not None and rec["event"] == "ok":
                outcome(rec["reply"])
            return rec
        call = self.calls + 1
        for attempt in (1, 2):
            rec = self._attempt(messages, context, call, attempt)
            if rec["event"] != "transport" or attempt == 2:
                break
            self._write(rec)
            self.sleep(RETRY_WAIT_S)
        # 9.4: "if that fails" read as "if the retry brings no reply" (D-0209)
        rec["counted_as"] = "transport" if attempt == 2 and rec["event"] == "timeout" else rec["event"]
        if outcome is not None and rec["event"] == "ok":
            try:
                rec["outcome"] = json.loads(json.dumps(outcome(rec["reply"])))
            except Exception as e:
                rec["outcome_error"] = repr(e)
                self._write(rec)
                raise
        self._write(rec)
        return rec

    def _attempt(self, messages, context, call, attempt) -> dict:
        self._sync()
        p, prompt_bytes = self.prices, len(json.dumps(messages, ensure_ascii=False).encode())
        reserve = p["request"] + prompt_bytes * p["prompt"] + self.max_tokens * max(p["completion"], p["internal_reasoning"])
        rec = dict.fromkeys(KEYS) | {
            "ts": dt.datetime.now(dt.UTC).isoformat(timespec="milliseconds"),
            "run_id": os.environ.get("HARNESS_RUN_ID"), "mock": self.mock, "call": call, "attempt": attempt,
            "context": context, "model": self.model, "request": self.request, "prompt_sha256": prompt_sha256(messages),
            "prompt_bytes": prompt_bytes, "prompt_tokens_wrapper": [count_tokens(m.get("content") or "") for m in messages],
            "reserve_usd": reserve, "cap_usd": self.cap}
        if self.stopped or not self.charged + reserve <= self.cap:  # written so that a NaN stops the run
            self.stopped = True
            self._write(rec | {"event": "budget_stop", "sent": False, "charged_usd": 0.0, "run_charged_usd": self.charged})
            raise BudgetExceeded(f"run spend {self.charged} + reserve {reserve} > cap {self.cap} USD; nothing sent (10.5)")
        # ponytail: a kill during the request leaves it booked at its reserve but with no line; T4.9 sees api_calls
        # one above the log's attempts. A line written before sending would close that, at two lines per attempt.
        self._book(in_flight=reserve)
        t0, resp, status, sent, error = time.monotonic(), None, 200, True, None
        try:
            resp = self.send({**self.request, "messages": messages}, self.timeout_s)
            event = _event(resp)
            error = "a 200 reply with an error or no choice" if event == "transport" else None
        except TransportError as e:
            resp, status, sent, error, event = e.body, e.status, e.sent, str(e), "transport"
        except TimeoutError as e:
            status, error, event = None, str(e) or f"no complete reply within {self.timeout_s:g} s", "timeout"
        usage = _get(resp, "usage")
        inp, out, reported = _usd(_get(usage, "prompt_tokens")), _usd(_get(usage, "completion_tokens")), _get(usage, "cost")
        cost = _usd(reported)  # a reported cost that is not a finite number of at least 0 is booked at the reserve
        source = "provider" if cost is not None else None
        if reported is None and inp is not None and out is not None:
            thought = _usd(_get(usage, "completion_tokens_details", "reasoning_tokens"))
            thought = out if thought is None else thought  # no valid count: every output token may be reasoning
            # a reasoning token is billed at its price in place of the completion price (D-0226); a cheaper one is
            # not discounted, so the cost booked is never below the table
            cost = p["request"] + inp * p["prompt"] + out * p["completion"] + thought * max(p["internal_reasoning"] - p["completion"], 0)
            source = "table"
        reply = _text(_get(resp, "choices", 0, "message", "content")) if event in ("ok", "refusal") else None
        served = (_get(resp, "model"), _get(resp, "provider"))
        charged = cost if cost is not None else reserve if sent else 0.0
        return rec | {
            "latency_s": time.monotonic() - t0, "event": event, "sent": sent, "http_status": status, "error": error,
            "request_id": _get(resp, "id") if isinstance(resp, dict) else None,
            "served_model": served[0], "served_provider": served[1],
            "served_mismatch": None if self.served is None or event in ("transport", "timeout") else served != tuple(self.served),
            "finish_reason": _get(resp, "choices", 0, "finish_reason"),
            "native_finish_reason": _get(resp, "choices", 0, "native_finish_reason"),
            "refusal": _get(resp, "choices", 0, "message", "refusal"),
            "input_tokens": _get(usage, "prompt_tokens"), "output_tokens": _get(usage, "completion_tokens"),
            "reasoning_tokens": _get(usage, "completion_tokens_details", "reasoning_tokens"),
            "cached_tokens": _get(usage, "prompt_tokens_details", "cached_tokens"),
            "cost_usd": cost, "cost_source": source, "charged_usd": charged, "run_charged_usd": self.charged + charged,
            "reply": reply, "reply_sha256": _sha(reply) if reply is not None else None,
            "reply_tokens_wrapper": count_tokens(reply) if reply is not None else None, "response": resp}


# ------------------------------------------------------------------ smoke check
def main():
    """The double through the real wrapper, until the budget stop. Each reply reports 0.125 USD and each attempt
    reserves 0.25 (the request price; tokens priced 0); the cap is 1.00, so calls 1 to 7 are sent and call 8 is
    stopped unsent. Run it as
      ./h run exec --mock --actor run-operator --arm smoke --kind smoke --task T4.1 -- \\
          uv run --locked --no-editable python -m experiments.llm_client
    Without --mock it exits non-zero before any call, because the double refuses to run."""
    model, provider = "lab/scripted", "Scripted"
    c = Client(model, provider="scripted", prices={"prompt": 0, "completion": 0, "request": 0.25}, cap_usd=1.0,
               max_tokens=1, served=(model, provider),
               send=Scripted(itertools.repeat(response("{}", model=model, provider=provider, cost=0.125))))
    try:
        for _ in range(100):  # bounded, so a broken stop ends here and says so
            c.call([{"role": "user", "content": "smoke"}], context={"purpose": "smoke"})
        print("llm_client smoke: no budget stop in 100 calls")
    except BudgetExceeded as e:
        print(f"llm_client smoke: {c.attempts} calls sent, budget stop at call {c.calls}: {e}")
    merge_result(c.run_dir, metrics={"calls_sent": c.attempts, "budget_stop_at_call": c.calls,
                                     "charged_usd": c.charged, "cap_usd": c.cap, "budget_stop": c.stopped})


if __name__ == "__main__":
    main()
