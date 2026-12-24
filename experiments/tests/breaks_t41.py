"""Deliberate breaks of experiments/llm_client.py for T4.1 (round 1 of test-engineer's review, M1) and T4.1a (a
break for each of its behaviours; those named "(72a7c3d's)" or "(a6500fa's)" restore what the client did at
that commit). Not a test module: pytest does not collect it. Run from the repository root, under ./h run exec:

    uv run --locked --no-editable python experiments/tests/breaks_t41.py

Each break is an exact text replacement in a copy of experiments/ and scripts/ (the copy refuses an edit whose
text does not occur exactly once, and checks that experiments.llm_client imports from the copy). The client's
tests, experiments/tests/test_llm_client.py and nothing else (other suites in experiments/tests may need files
the copy does not hold, such as tests/sim), run against each copy and against an unchanged copy, the base,
which must pass. A
break is caught when the run fails tests (pytest exit 1); a collection error or a timeout is not counted as
caught. SURVIVES lists the breaks expected to pass every test, with the reason none can matter. Writes
breaks.json and result.json into $HARNESS_RUN_DIR (or the folder given as argv[1]), with the commit, the
experiments tree and code_status (git status over the code paths)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE = ("src", "experiments", "analysis", "configs", "scripts", "pyproject.toml", "uv.lock")
MAX = 'max(p["completion"], p["internal_reasoning"])'  # the reserve's price per output token (D-0227)
OUT = '(p["completion"] + p["internal_reasoning"])'  # a6500fa's
EXTRA = 'thought * max(p["internal_reasoning"] - p["completion"], 0)'  # the table's reasoning term (D-0226)
TABLE = (f'cost = p["request"] + inp * p["prompt"] + out * p["completion"] + {EXTRA}\n'
         '            source = "table"')
KEY_MESSAGE = '"printable ASCII (D-0015, D-0227); its value is not shown, and no request was made")'
BUDGET = (' or "max_tokens" in reasoning and (\n'
          '                isinstance(budget, bool) or not isinstance(budget, int) or not 1 <= budget <= max_tokens)')
TMP = ('fd, tmp = tempfile.mkstemp(dir=run_dir, prefix="result.json.", suffix=".tmp")\n        try:\n'
       '            with os.fdopen(fd, "w") as f:')
DROP = '        raise TransportError(f"dropped: {type(e).__name__}: {e}", sent=True) from None\n'
DROPPED = "    except (OSError, http.client.HTTPException) as e:\n" + DROP
TIMEOUT_PASSES = "    except TimeoutError:\n        raise\n"
COUNTED = 'rec["counted_as"] = "transport" if attempt == 2 and rec["event"] == "timeout" else rec["event"]'
GATE = 'if (live or getattr(self.send, "mock", None) is not True) if self.mock else not live:'
CHECK = 'not self.charged + reserve <= self.cap'
STOP_LINE = ('            self._write(rec | {"event": "budget_stop", "sent": False, "charged_usd": 0.0, '
             '"run_charged_usd": self.charged})\n')
SPLIT = 'self.reserved += rec["charged_usd"]\n            else:\n                self.reported += rec["cost_usd"]'
SWAPPED = 'self.reported += rec["charged_usd"]\n            else:\n                self.reserved += rec["cost_usd"]'
BREAKS = [  # (name, old, new): old must occur exactly once in llm_client.py
    # the reserve
    ("reserve: completion price dropped from the max", MAX, 'p["internal_reasoning"]'),
    ("reserve: reasoning price dropped from the max", MAX, 'p["completion"]'),
    ("reserve: the sum of the two prices, not the dearer (a6500fa's)", MAX, OUT),
    ("reserve: characters, not UTF-8 bytes", "len(json.dumps(messages, ensure_ascii=False).encode())",
     "len(json.dumps(messages, ensure_ascii=False))"),
    ("reserve: no max_tokens term", f" + self.max_tokens * {MAX}", ""),
    ("reserve: no request price", 'reserve = p["request"] + prompt_bytes', "reserve = prompt_bytes"),
    # the cost booked
    ("_usd: non-finite accepted", "math.isfinite(x) and x >= 0 else None", "x >= 0 else None"),
    ("_usd: negative accepted", "math.isfinite(x) and x >= 0 else None", "math.isfinite(x) else None"),
    ("_usd: bool accepted", "not isinstance(x, bool) and math.isfinite(x) and x >= 0", "math.isfinite(x) and x >= 0"),
    ("cost: an invalid reported cost falls to the table", "if reported is None and inp is not None",
     "if cost is None and inp is not None"),
    ("cost: table prices input at the completion price", 'inp * p["prompt"] + out * p["completion"]',
     'inp * p["completion"] + out * p["completion"]'),
    ("cost: no table", TABLE, "pass"),
    # the table cost's reasoning tokens (T4.1a, D-0226)
    ("table: reasoning tokens not priced (72a7c3d's)", f" + {EXTRA}", ""),
    ("table: reasoning priced on top of completion (a6500fa's)", EXTRA, 'thought * p["internal_reasoning"]'),
    ("table: a cheaper reasoning price discounted", f'out * p["completion"] + {EXTRA}',
     '(out - thought) * p["completion"] + thought * p["internal_reasoning"]'),
    ("table: a missing reasoning count taken as 0", "thought = out if thought is None else thought",
     "thought = 0 if thought is None else thought"),
    ("table: an invalid reasoning count used as given",
     '_usd(_get(usage, "completion_tokens_details", "reasoning_tokens"))',
     '_get(usage, "completion_tokens_details", "reasoning_tokens")'),
    ("cost: a sent attempt of unknown cost booked at 0", "charged = cost if cost is not None else reserve if sent else 0.0",
     "charged = cost if cost is not None else 0.0"),
    ("cost: an unsent attempt booked at the reserve", "charged = cost if cost is not None else reserve if sent else 0.0",
     "charged = cost if cost is not None else reserve"),
    # protocol 9.4's events
    ("_event: finish_reason error ignored", ' or choice.get("finish_reason") == "error"', ""),
    ("_event: an error in the choice ignored", ' or choice.get("error")', ""),
    ("_event: a top-level error beside choices ignored", ' or resp.get("error")', ""),
    ("_event: a null top-level error is an error (r1 m1)", 'resp.get("error")', '"error" in resp'),
    ("_event: refusal flag ignored", 'if _get(choice, "message", "refusal") or ', "if "),
    ("_event: content_filter ignored", ' or choice.get("finish_reason") == "content_filter"', ""),
    ("_event: native refusal ignored", ' \\\n            or choice.get("native_finish_reason") == "refusal"', ""),
    # the live sender
    ("sender: a failed connect counted as sent", 'raise TransportError(f"not sent: {e.reason}", sent=False)',
     'raise TransportError(f"not sent: {e.reason}", sent=True)'),
    ("sender: an HTTP error status counted as unsent", 'raise TransportError(f"HTTP {e.code}", sent=True',
     'raise TransportError(f"HTTP {e.code}", sent=False'),
    ("sender: a drop at connect counted as unsent", DROP + "    chunks = []", DROP.replace("sent=True", "sent=False") + "    chunks = []"),
    ("sender: a drop while reading counted as unsent", DROP + "    resp = _body", DROP.replace("sent=True", "sent=False") + "    resp = _body"),
    ("sender: a timeout from urlopen becomes transport", TIMEOUT_PASSES + DROPPED + "    chunks = []",
     DROPPED + "    chunks = []"),
    ("sender: a timeout while reading becomes transport", TIMEOUT_PASSES + DROPPED + "    resp = _body",
     DROPPED + "    resp = _body"),
    ("sender: no total deadline", "if _clock() > deadline:", "if False:"),
    ("sender: no socket timeout", "urlopen(req, timeout=timeout_s)", "urlopen(req)"),
    ("sender: a 200 body that is not an object accepted", 'if not isinstance(resp, dict):\n        raise TransportError("a 200',
     'if False:\n        raise TransportError("a 200'),
    # senders and mock runs (r1 B2)
    ("gate: none", GATE, "if False:"),
    ("gate: an undeclared sender counts as live (5bfda7a's gate)", GATE, 'if getattr(self.send, "mock", False) != self.mock:'),
    ("gate: any truthy mock attribute runs in a mock run", 'getattr(self.send, "mock", None) is not True',
     'not getattr(self.send, "mock", None)'),
    ("double: no gate", 'if os.environ.get("HARNESS_MOCK") != "1":\n            raise RuntimeError("the test double',
     'if False:\n            raise RuntimeError("the test double'),
    ("client: a mock run books its cost to the lab", "cost_usd=0 if self.mock else charged", "cost_usd=charged"),
    ("client: an official run without a served pair", 'if served is None and os.environ.get("HARNESS_RUN_KIND") == "official":',
     "if False:"),
    ("key: not looked for when the client is made (72a7c3d's)", "            _key()  # no key, no client",
     "            pass  # no key, no client"),
    ("key: any value that is not empty accepted (a6500fa's)", "if not KEY.fullmatch(key):", "if not key:"),
    ("key: a space accepted", 'KEY = re.compile(r"[!-~]+")', 'KEY = re.compile(r"[ -~]+")'),
    ("key: the value shown in the refusal", KEY_MESSAGE, KEY_MESSAGE[:-1] + ' + ": " + key)'),
    ("m1: a falsy sender swapped for the live one (72a7c3d's)", "self.send = openrouter if send is None else send",
     "self.send = send or openrouter"),
    # the stop's inputs (r1 B1)
    ("B1: cap not checked", '_number(cap_usd, "cap_usd", positive=True)', "float(cap_usd)"),
    ("B1: a cap of 0 accepted", '"cap_usd", positive=True', '"cap_usd", positive=False'),
    ("B1: prices not checked", '_number(prices.get(k, 0), f"price {k}", text=True)', "float(prices.get(k, 0))"),
    ("B1: infinite numbers accepted", "if not (math.isfinite(v) and (v > 0 if positive else v >= 0)):",
     "if not (v > 0 if positive else v >= 0):"),
    ("B1: bools accepted as numbers", "isinstance(x, (int, float)) and not isinstance(x, bool) or text",
     "isinstance(x, (int, float)) or text"),
    ("B1: max_tokens not checked", "if isinstance(max_tokens, bool) or not isinstance(max_tokens, int) or max_tokens < 1:",
     "if False:"),
    ("B1: max_tokens 0 accepted", "or max_tokens < 1:", "or max_tokens < 0:"),
    ("B1: all prices 0 accepted", 'if not (p["request"] or p["prompt"] or p["completion"] or p["internal_reasoning"]):',
     "if False:"),
    ("B1: a NaN passes the cap check", CHECK, "self.charged + reserve > self.cap"),
    ("stop: spend equal to the cap refused", CHECK, "not self.charged + reserve < self.cap"),
    ("stop: the reserve ignored", CHECK, "not self.charged <= self.cap"),
    ("stop: not sticky", "if self.stopped or not self.charged", "if not self.charged"),
    ("stop: no line for a refused call", STOP_LINE, ""),
    ("stop: no in-flight booking", "self._book(in_flight=reserve)", "pass"),
    # the retry
    ("retry: timeouts retried too", 'if rec["event"] != "transport" or attempt == 2:',
     'if rec["event"] not in ("transport", "timeout") or attempt == 2:'),
    ("retry: none", "for attempt in (1, 2):", "for attempt in (1,):"),
    ("retry: no 30 s wait", "self.sleep(RETRY_WAIT_S)", "pass"),
    ("retry: the failed attempt's line not written", "            self._write(rec)\n            self.sleep(RETRY_WAIT_S)",
     "            self.sleep(RETRY_WAIT_S)"),
    # routing and params (r1 M4)
    ("routing: fallbacks allowed", '"allow_fallbacks": False', '"allow_fallbacks": True'),
    ("routing: data collection allowed", '"data_collection": "deny"', '"data_collection": "allow"'),
    ("routing: zdr off", '"zdr": zdr}', '"zdr": False}'),
    ("routing: require_parameters off", '"require_parameters": True', '"require_parameters": False'),
    ("M4: params not checked", "set(params) - PARAMS or ", ""),
    ("M4: max_completion_tokens allowed", 'PARAMS = {"temperature", "reasoning"}',
     'PARAMS = {"temperature", "reasoning", "max_completion_tokens"}'),
    ("M4: reasoning budget not checked", BUDGET, ""),
    ("budget: a bool accepted (72a7c3d's)", "isinstance(budget, bool) or not isinstance(budget, int)",
     "not isinstance(budget, int)"),
    ("budget: 0 accepted (72a7c3d's)", "not 1 <= budget <= max_tokens", "not 0 <= budget <= max_tokens"),
    ("budget: any count below 1 accepted (72a7c3d's)", "not 1 <= budget <= max_tokens", "not budget <= max_tokens"),
    ("budget: a reasoning that is not an object accepted", " or not isinstance(reasoning, dict)", ""),
    # one call at a time (r1 M2)
    ("M2: no turn lock", "            fcntl.flock(turn, fcntl.LOCK_EX)\n", ""),
    ("M2: merge_result without the folder lock", "        fcntl.flock(folder, fcntl.LOCK_EX)\n", ""),
    ("M2: merge_result with a fixed temporary name", TMP,
     'tmp = path.with_name("result.json.tmp")\n        try:\n            with open(tmp, "w") as f:'),
    ("m2: a failed merge keeps its temporary file (72a7c3d's)", "            Path(tmp).unlink(missing_ok=True)\n", ""),
    # a call from inside a call (T4.1a, r2 m3)
    ("m3: a call from inside a call to the same run not refused (72a7c3d's)", "        if run in held:",
     "        if False:"),
    ("m3: the run left marked as held after a call", "                held.discard(run)", "                pass"),
    # counted_as (r1 M3)
    ("M3: counted_as is the last event", COUNTED, 'rec["counted_as"] = rec["event"]'),
    ("M3: a refusal after a transport error counted as transport", COUNTED,
     COUNTED.replace('rec["event"] == "timeout"', 'rec["event"] in ("timeout", "refusal")')),
    # the line
    ("m2: no Unicode check", 'reply = _text(_get(resp, "choices", 0, "message", "content"))',
     'reply = _get(resp, "choices", 0, "message", "content")'),
    ("line: context not checked before the request", "json.dumps(context)  # a line", "pass  # a line"),
    ("line: outcome not checked as JSON", 'rec["outcome"] = json.loads(json.dumps(outcome(rec["reply"])))',
     'rec["outcome"] = outcome(rec["reply"])'),
    ("line: a failing hook's line not written", 'rec["outcome_error"] = repr(e)\n                self._write(rec)',
     'rec["outcome_error"] = repr(e)'),
    ("line: prompt hash not canonical", "sort_keys=True, ensure_ascii=False, separators",
     "sort_keys=False, ensure_ascii=False, separators"),
    ("line: no fsync", "            os.fsync(f.fileno())\n", ""),
    ("line: served mismatch never flagged", "else served != tuple(self.served)", "else False"),
    ("line: raw response dropped", '"response": resp}', '"response": None}'),
    ("line: provider tokens dropped", '"input_tokens": _get(usage, "prompt_tokens")', '"input_tokens": None'),
    ("sync: another client's lines not read", "if not self.log.exists():\n            return",
     "if not self.log.exists() or self._offset:\n            return"),
    ("sync: reserved and reported swapped", SPLIT, SWAPPED),
]
SURVIVES = {  # break: why no test can see it, and why it cannot matter
    "M2: merge_result with a fixed temporary name":
        "merge_result renames its temporary file under the folder lock, so two writers never share the name; the "
        "unique name is a second guard that matters only if the lock is gone, and that break is caught",
}


def _copy(work, name, edit):
    dst = Path(tempfile.mkdtemp(dir=work))
    shutil.copytree(ROOT / "scripts", dst / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ROOT / "experiments", dst / "experiments", ignore=shutil.ignore_patterns("__pycache__"))
    client = dst / "experiments" / "llm_client.py"
    if edit:
        old, new = edit
        text = client.read_text()
        if text.count(old) != 1:
            raise SystemExit(f"break {name!r}: its text occurs {text.count(old)} times, not once")
        client.write_text(text.replace(old, new))
    where = subprocess.run([sys.executable, "-c", "import experiments.llm_client as m; print(m.__file__)"], cwd=dst,
                           capture_output=True, text=True, check=True).stdout.strip()
    if Path(where).resolve() != client.resolve():
        raise SystemExit(f"break {name!r}: experiments.llm_client imports from {where}, not the copy")
    return dst


def _pytest(dst):
    try:
        p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rf", "experiments/tests/test_llm_client.py"],
                           cwd=dst, capture_output=True, text=True, timeout=600, check=False)  # a failing run is the point
    except subprocess.TimeoutExpired:
        return {"exit": None, "summary": "timeout after 600 s", "failed": []}
    out = p.stdout.strip().splitlines()
    return {"exit": p.returncode, "summary": out[-1] if out else p.stderr[-300:],
            "failed": [x.split(" - ")[0].removeprefix("FAILED ") for x in out if x.startswith("FAILED ")]}


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def main():
    out = Path(os.environ.get("HARNESS_RUN_DIR") or sys.argv[1])
    work = Path(tempfile.mkdtemp(prefix="breaks_t41_"))
    base = _pytest(_copy(work, "base", None))
    print(json.dumps({"base": "checkout", **base}), flush=True)
    if base["exit"] != 0:
        raise SystemExit("the base copy does not pass its tests, so no break can be judged")

    def one(spec):
        name, old, new = spec
        r = _pytest(_copy(work, name, (old, new)))
        verdict = "caught" if r["exit"] == 1 else "survived" if r["exit"] == 0 else "error"
        return {"name": name, "verdict": verdict, **r}

    names = [b[0] for b in BREAKS]
    if len(set(names)) != len(names) or set(SURVIVES) - set(names):
        raise SystemExit("break names repeat, or SURVIVES names a break that is not listed")
    with ThreadPoolExecutor(os.cpu_count() or 4) as ex:  # each break is independent of the others
        res = list(ex.map(one, BREAKS))
    for x in res:
        print(json.dumps({k: x[k] for k in ("name", "verdict", "summary")}), flush=True)
    survived = [x["name"] for x in res if x["verdict"] == "survived"]
    status = _git("status", "--porcelain", "--", *[p for p in CODE if (ROOT / p).exists()])
    metrics = {"commit": _git("rev-parse", "HEAD"), "experiments_tree": _git("rev-parse", "HEAD:experiments"),
               "code_status": status.splitlines(), "base_summary": base["summary"], "breaks": len(res),
               "caught": sum(x["verdict"] == "caught" for x in res),
               "errors": [x["name"] for x in res if x["verdict"] == "error"], "survived": survived,
               "survived_as_expected": sorted(set(survived) & set(SURVIVES)),
               "survived_unexpected": sorted(set(survived) - set(SURVIVES)),
               "expected_survivor_caught": sorted(set(SURVIVES) - set(survived))}
    (out / "breaks.json").write_text(json.dumps({"base": base, "breaks": res, "survives": SURVIVES}, indent=1) + "\n")
    (out / "result.json").write_text(json.dumps({"metrics": metrics}, indent=1) + "\n")
    shutil.rmtree(work)
    print(json.dumps(metrics), flush=True)


if __name__ == "__main__":
    main()
