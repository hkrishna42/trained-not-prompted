<!-- task:T4.1 | reviewer: test-engineer | verdict: revise | 2026-12-24T09:17:10Z | S-0001 -->
## Evidence checked

Everything below was run by me. Scratch: /private/tmp/claude-501/s/266707906230/scratchpad/test-engineer-T4.1/ (git archive of 5bfda7a, its own .venv from `uv sync --locked --no-editable --offline`). Every Python run was under `sandbox-exec` with outbound IP denied (checked: a connect to 1.1.1.1:443 gives "Operation not permitted") and with OPENROUTER_API_KEY unset. No live call, no key read, no uv in the main checkout.

- Code read at 5bfda7a: experiments/llm_client.py (sha256 809e2b80..., the same in my scratch copy before and after every break), experiments/tests/test_llm_client.py, experiments/tests/conftest.py. Decisions D-0192 to D-0195. Protocol 9 and 10.5 at be73a69 (unchanged on main). docs/review_responses/T4.1-expected.md.
- Trees at the three run commits: `git rev-parse <c>:experiments <c>:src <c>:uv.lock <c>:pyproject.toml` gives b14cf25d 8493afb7 27a29b46 a840d172 at 5bfda7a, e620f72 and ebbb71b. So the runs exercised the merged code.
- Run 1, R-20261224-084951-c502ed: stdout.log ends "43 passed in 2.50s", exit 0, folder holds stdout.log only. Reproduced: `.venv/bin/python -m pytest -q -p no:cacheprovider experiments/tests` in scratch, sandboxed: 43 passed in 3.14s.
- Run 2, R-20261224-085011-2afabd (MOCK): stdout line identical to the expected line. llm_calls.jsonl: 8 lines. Lines 1-7: call 1-7, ok, mock true, sent, cost 0.125 from provider, reserve 0.25, run_charged 0.125k, served_mismatch false, prompt_sha256 308e8becf103..., prompt_bytes 38. Line 8: budget_stop, sent false, charged 0.0, run_charged 0.875. Field for field equal to scratch run R-20261224-084112-bd9a72 except ts, latency_s and run_id (checked in Python; result.json also equal). The sum of charged_usd over the log, 0.875, equals llm.charged_usd. result.json: api_calls 7, cost_usd 0, llm and metrics as expected.
- Run 3, R-20261224-085043-5b0421: failed, exit 1, stdout.log ends with "RuntimeError: the test double runs only in a mock run (HARNESS_MOCK=1, ./h run exec --mock)", no llm_calls.jsonl, no result.json.
- Citation path: harness.py `run_is_citable` refuses a mock run and, recursively, an analysis whose inputs include one. Line 714 refuses an official mock run. The harness sets HARNESS_MOCK from --mock alone (line 758 overrides the inherited environment).
- Q-029: I ran `build_state()` read-only (imported harness.py with system python3 -I). The ledger's run_end for run 2 (seq 1196) carries api_calls 7 and cost_usd 0. The run record that build_state makes from it has no api_calls key: lines 359-361 copy only status, ended, exit, seconds, files and metrics. C4's predicate (line 1066) reads r.get("api_calls") from that record. Applied to run 2's record with kind official and arm llm-A, it returns True, i.e. the run is flagged. **Both observations are true**: run-operator read the event, the author read the record. Q-029 is a correct harness finding. It is not a T4.1 defect, and it blocks T4.7 as stated.
- `./h check`: every check PASS, no FAIL.
- Tested the tests: 35 deliberate breaks, one at a time, sandboxed (scratch mutate.py; output mutate.out). 25 caught, 10 survived (listed under M1).
- Probed the unmodified code's behaviour (scratch probes.py, race.py; output probes.out, race.out). Results under Findings.
- OpenRouter's docs, read today: model-fallbacks says `models` "lets you automatically try other models", and "any error can trigger a fallback"; the request is "priced using the model that was ultimately used". The parameters page says `max_completion_tokens` "shares `max_tokens` semantics".

## Findings

- [blocking] B1. **The hard stop can be switched off silently by its own inputs, and no test covers this.** The cap check is `self.charged + reserve > self.cap`. A NaN anywhere makes it False for ever. The constructor checks none of the values the check depends on. Probes on the unmodified code, 10 calls offered, each reply reporting 0.5:
  - cap_usd=float("nan"): 10 sent, never stopped, 5.0 booked.
  - cap_usd=float("inf"): 10 sent, never stopped.
  - prices {"prompt": "nan", "completion": "0"} with cap 1.0: accepted, because `min(...) < 0` is False for NaN. reserve_usd is logged as NaN. 10 sent, never stopped, 5.0 booked.
  - max_tokens=-100000 with completion price 1e-5 and cap 1.0: the reserve is -1.0. Four calls that each got HTTP 400 twice were booked at -1.0 per attempt, so the run's booked spend is -8.0. A negative spend gives later real calls 8 USD of room past the cap.

  D-0194 claims spend passes the cap only when one reply costs more than its reserve. That claim does not hold for these inputs. Bad inputs are not far-fetched: inf is a common "no cap" default, and -1 is a common "unlimited" max_tokens. To change my verdict: the Client refuses a cap_usd or price that is not finite and non-negative, and a max_tokens below 1 (or refuses any non-finite or negative reserve), with a test for each that fails on 5bfda7a.

- [blocking] B2. **The mock gate trusts an attribute that defaults to "live".** The gate is `getattr(self.send, "mock", False) != self.mock`, so any sender that does not declare `mock` counts as the live sender. Probe on the unmodified code:
  - HARNESS_MOCK=0 with `send=lambda body, t: <canned reply>`: accepted. The line has mock false, event ok, request_id "gen-fake". result.json books cost_usd 0.01 to the lab's API budget.
  - The same with HARNESS_RUN_KIND=official: accepted, mock false.

  Such a run passes C4's api_calls test once Q-029 is fixed, and `run_is_citable` accepts it. Scripted itself is gated, so the acceptance's literal text holds. But its purpose, that scripted replies never reach a citable record, depends on every future fake remembering one attribute. The suite even shows the pattern (`send.mock = True` on a plain function). Nothing later catches this before T4.9's reconciliation with the provider export. To change my verdict: a sender that does not declare `mock` is refused (openrouter declares mock False), with a test that a non-mock run and an official run both refuse an undeclared sender. A future local sender for the stretch tier would then have to declare itself, which is the point.

- [major] M1. **The money paths and 9.4's classification are less tested than the evidence says.** The submission reports "22 of 22 deliberate code breaks caught". My set has 10 of 35 surviving, all with 43 passed. Survivors that matter:
  - The reserve with `max(completion, internal_reasoning)` replaced by `internal_reasoning`. For a model with no reasoning price, the reserve becomes request plus prompt only, and the output term is gone. No test has completion dearer than reasoning together with a reserve assertion.
  - `_usd` accepting negative costs. Shown under that break: one reply reporting -5.0, then 12 replies at 0.5 were sent against cap 1.0. That is 6.0 of reported cost, with 1.0 booked.
  - A connection dropped while the body is read, booked as unsent (0 instead of the reserve). This under-books a request that was processed. The unmodified code books it correctly (probe P12: transport, sent true, charged = reserve), but no test pins it.
  - The prompt measured in characters, not UTF-8 bytes. This under-reserves non-ASCII prompts, and every test message is ASCII.
  - 9.4: the top-level "error" check on a body that has choices, the choice-level "error" check, and finish_reason "error". Removing any of them is caught by no test (the only error-body test has no choices, so the no-choice branch hides the others). Each one decides transport-with-retry against ok-then-parse-fallback, which feeds fallback_days_transport and 10.4's outage rule.

  Not counted as gaps: fsync (not observable in a unit test), and `isfinite` in `_usd` (NaN already fails `x >= 0`; +inf stops the run, which is the safe direction). Needed: a test that fails for each listed survivor. The break list should go into the repository and be rerun as a registered run, as T2.3f did with breaks_t23f.py, so the "N of N caught" claim can be checked.

- [major] M2. **Two clients of one run calling at once both get through, and can crash.** D-0194 says "several clients in one run share one total". That holds only one caller at a time. The check reads completed lines only. The in-flight reserve goes to result.json, not to the log, so no other client can see it. merge_result writes a fixed `result.json.tmp`. Race probe: reserve 0.6, replies 0.6, cap 1.0, so in sequence exactly one request is sent. Two clients started together:
  - Processes, 30 trials: 1.2 was booked against the 1.0 cap in 29. In 27 both calls returned. In 2, one crashed with FileNotFoundError on the tmp rename after its request had been sent and logged. Correct behaviour (one sent, one stopped) happened once.
  - Threads, 30 trials: 1.2 was booked in 6 (5 with both calls returning, 1 with a crash after sending). In the other 24, one client crashed with FileNotFoundError before sending.

  No reply cost more than its reserve, so the bound D-0194 states is broken. A 180-day by 24-pair campaign is an obvious candidate for parallel episodes, and T4.2's acceptance says nothing about it. Needed, either of:
  - check and book under a lock that other clients can see (in-flight reserve visible, unique tmp name), with a test that has two concurrent clients;
  - or restate D-0194 as one caller per run at a time, enforced (for example a lock held for the client's life, so a second client refuses), with that constraint carried into T4.2's acceptance.

- [major] M3. **Which count a day takes after a failed retry is undecided, and the client's answer moves days out of 10.4's outage rule.** Protocol 9.4's transport row says "one retry after 30 s; if that fails, whole-day fallback", counted as fallback_days_transport. call() returns the last attempt's line, and the docstring says rec["event"] is what the runner acts on. Probes:
  - 429 then timeout: returns "timeout".
  - dropped then refusal: returns "refusal".

  Under the client's reading, those days go to fallback_days_timeout or fallback_days_refusal. Those counts "never" make an episode an infrastructure failure (10.4), so a provider outage that ends in slow retries would not reach the 18-of-180 threshold. The other reading is defensible too, which is why it needs to be decided in advance. D-0195 does not address it, and no test pins either reading. Needed: a decision, before T4.4's freeze, that says which count such a day takes and which field carries it (for example the first attempt's event recorded next to the last), plus a test.

- [major] M4. **`params` uses a denylist, which lets keys through that undo the routing pin and the reserve's bound.** FIXED blocks only model, messages, max_tokens, provider and stream. Probe: params {"models": [...], "n": 8, "max_completion_tokens": 100000, "plugins": [...]} was accepted and sent as given. OpenRouter documents `models` as model fallbacks triggered by any error, billed at the serving model's rate. That is what 9.1 and D-0015 forbid, and served_mismatch catches it only where `served` is set, which is required only for official runs and not for prompt tuning on dev worlds. OpenRouter documents `max_completion_tokens` with max_tokens semantics, but the reserve reads max_tokens only. `tools` and `web_search_options` conflict with 9.3 (no tools) and add billed items. Needed: an allowlist matching what 9.5 lets attempts change (temperature, the reasoning setting; the output limit is max_tokens), or these keys added to FIXED, with a test.

- [minor] m1. `_event` tests for `"error" in resp` (key present) at the top level but for `choice.get("error")` (truthy) inside the choice. A good reply that also carries `"error": null` is classified as transport and retried, which is a second billed request (probe P7: events transport, transport, 2 sent). Whether OpenRouter ever sends `"error": null` on success is unknown to me.
- [minor] m2. A reply holding a lone surrogate (JSON `\ud800`) raises UnicodeEncodeError in `_sha(reply)` after the request was sent. No line is written, result.json keeps the in-flight reserve, and the run fails (probe P9). Rare. But a crashed run could be read as 10.4's "loss of the process" and retried with the same seed, which would be a second look at that day. Under 9.4 this reply should be a parse fallback.
- [minor] m3. The module docstring says prompt_bytes is "its UTF-8 bytes", right after the canonical JSON that prompt_sha256 hashes. The code measures the non-canonical dump (default separators, unsorted): 38 bytes for the smoke message, against 35 for the canonical form. The reserve is more conservative this way. The docstring and D-0192 should say which dump is measured.

## Questions

1. HTTP 400, 401, 402 and 429 are booked at the full reserve, because they count as sent. If OpenRouter rejects these before routing, a spell of rate limits books spend that was never charged. The stop is sticky, and under 10.5 the missing episodes are "not run" unless Hari raises the cap. Is booking them at the reserve intended, given that D-0193's wrong-if (reserved over 5% of booked spend) is checked only afterwards?
2. Where is it enforced that cap_usd is at most the lab's remaining API cap less the caps of runs in flight? D-0194 gives this to T4.2's runner config, and T4.2's acceptance text does not say it.
3. Will T4.2 or T4.7 run episodes in parallel inside one run, and with how many processes? M2's fix depends on the answer.
4. For Hari, not T4.1: if `./h` itself is killed, rather than the child, run_end is never written. The in-flight reserve in result.json then never reaches the ledger, and C12 cannot see it. Is that accepted?

## Verdict

revise. The log schema, the hashes, the 9.4 retry and timeout handling for single events, the sticky stop and the mock marking of Scripted runs all work as documented, and runs 1 to 3 match the expected file field for field. Q-029 is confirmed as a harness defect, not a client defect. It does not pass yet because the hard stop can be turned off by non-finite or out-of-range inputs (B1), and a non-mock or official run accepts any sender that does not declare itself mock (B2). Both fixes are small. To change my verdict to pass:
- B1 and B2 fixed, each with a test that fails on 5bfda7a;
- M1's survivors each caught by a test, and the break set committed and rerun as a registered run;
- M2 and M3 answered by a decision or by enforcement, with tests;
- M4 answered;
- run 1 repeated from main at the fixed commit.
