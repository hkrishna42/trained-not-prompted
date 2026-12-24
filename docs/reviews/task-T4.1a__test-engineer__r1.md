<!-- task:T4.1a | reviewer: test-engineer | verdict: pass | 2026-12-24T22:45:48Z | S-0445 -->
## Evidence checked

Scratch: /private/tmp/claude-501/s/266707906230/scratchpad/test-engineer-T4.1a/. It is a `git archive` of 6a3c602 with its own .venv (`uv sync --locked --no-editable --offline`). Every command ran under `sandbox-exec` with outbound IP denied, OPENROUTER_API_KEY unset and one test process at a time. The live sender ran only against a patched urlopen, with an obvious test value as the key. No uv in the main checkout and no edits to the repository.

**What I read.**
- The package; the answers docs/review_responses/T4.1a.md; the expected file and docs/review_responses/T4.1a-runs.md; D-0223, D-0226 and D-0227.
- `git diff 72a7c3d 6a3c602 -- experiments` for llm_client.py and test_llm_client.py, read in full, and breaks_t41.py's driver changes.
- Blob hashes: llm_client.py 9ac4d37f, test_llm_client.py 586fbc86 and breaks_t41.py 18eedd87 are the same at a1105cc, 6a3c602 and b8c2232 (package weak point 7: no effect).

**The runs from main (6a3c602, dirty false):**
- R-20261224-211332-df1b12: "153 passed in 4.71s", exit 0, stdout.log only.
- R-20261224-211349-ff6c45 (MOCK): stdout line as expected; 8 lines of 40 keys; checked in Python, field for field equal to R-20261224-195822-15f125 except ts, latency_s and run_id; result.json equal.
- R-20261224-211401-8421c5: base "153 passed in 4.93s"; breaks 94, caught 93, errors []; only "M2: merge_result with a fixed temporary name" survived, as expected; code_status [].
  - Checked from its breaks.json against T4.1 r1's cited break run: none of the 76 earlier breaks is missing, and none changed its verdict.
  - Each of the 18 new breaks is caught by the tests written for it: the key tests, the table tests, the falsy-sender tests, the budget tests, the merge tests and the inside-a-call test.

**In my copy.**
- `pytest experiments/tests/test_llm_client.py`: 153 passed.
- **Fail-first:** the same 153 cases against 72a7c3d's client (sha256 e2fd4c27...) give **28 failed, 125 passed**, all 28 new cases. Among them is test_without_a_key_a_live_client_is_refused_before_anything_is_booked, which covers acceptance (1). The table-cost tests, covering acceptance (2), fail too: the dearer-reasoning case, the 6 missing or invalid reasoning-count cases, and the table-never-above-reserve case.
- **Breaks:** I reran, one at a time, with pytest's reasons (`--tb=line`) kept:
  - the base: 153 passed;
  - the 18 new breaks: all caught;
  - "M2: no turn lock": caught, both race tests failing;
  - the expected survivor: survived.

  Every failure is an assertion failure or pytest's DID NOT RAISE, or else an exception that is the break itself:
  - "an invalid reasoning count used as given": a TypeError when the string "40" is used in the arithmetic;
  - "a reasoning that is not an object accepted": a TypeError from `"max_tokens" in 2000`;
  - the m1 break: a falsy mock sender swapped for the live one, which the mock run then refuses;
  - "the run left marked as held": later calls refused;
  - the m3 break: the thread still waiting after the test's 10 s.

  My round-2 rerun had already covered the 76 earlier breaks for the right reasons. In the registered run their verdicts and failed-test sets are unchanged, so I did not run them again on this loaded machine.
- **The acceptance items, read against the code:**
  - (1) `Client.__init__` calls `_key()` whenever the sender is `openrouter`, before any file is opened. With no key, or one holding \r, \n, a tab, a space or curly quotes, the client is refused, the folder stays empty, and the message never shows the value (tests, and the "value shown" break caught).
  - (2) The table cost is request + prompt_tokens × prompt + completion_tokens × completion + r × max(internal_reasoning − completion, 0), with r = completion_tokens when no valid count is reported. Under D-0226's reading (a reasoning token billed in place of an output token) it is never below the table's charge: the difference is r × max(0, completion − internal_reasoning) ≥ 0.
  - (3) As above.
  - (4) r2 m1, m2 and m3 are fixed. A reasoning.max_tokens that is a bool, 0, negative, a float, a string or null is refused, and so is a reasoning that is not an object.
- **D-0226's source.** OpenRouter's reasoning-tokens page, read today, says "Reasoning tokens are considered output tokens and charged accordingly", and tells readers to subtract reasoning_tokens from completion_tokens to get the visible output. That supports the in-place reading. The page does not mention internal_reasoning, so it remains an inference, as the package says. D-0226's wrong-if names the check (T4.3's first usage.cost for a model with a reasoning price).
- Ledger note seq 1787 carries the well-formed-but-refused key (HTTP 401) to T4.3 (package weak point 3).
- `./h check`: 16 PASS, no FAIL.

**Probes (probes.py, probes.out).** Three:
- A1: a live client whose params hold a Decimal temperature;
- A2: a price table with web_search and input_cache_write;
- A3: a reply whose reasoning count is above its completion count.

Results under Findings.

## Findings

- [minor] **A request that can never be sent is still booked when a param value is not JSON.** The docstring now says "nothing is ever booked for a request that cannot be sent". Probe A1: `params={"temperature": Decimal("0.2")}` is accepted when the client is made. Its first call books the in-flight reserve, and then `openrouter()`'s `json.dumps(body)` raises TypeError before urlopen. The folder is left with result.json `{"api_calls": 1, "cost_usd": 0.25}` and an empty log, which the wrapper books to the lab. This is the same class as acceptance (1), by another route. It fails loudly on the first call, and configs read from JSON cannot produce it. One `json.dumps(self.request)` in `__init__`, as `call()` already does for the context, closes it. Or the docstring sentence should be narrowed.
- [minor] **A reply whose reasoning count exceeds its completion count contradicts D-0226's reading, and the table still applies it.** Probe A3: prompt 10, completion 50, reasoning 200, equal prices, no cost. It is booked at 0.000210, the in-place cost. If that provider counted reasoning outside completion_tokens, the charge would be 0.001010. Under D-0226's reading the booking is never below the table, so acceptance (2) holds. But this reply shows the reading does not hold for it. Pricing r beyond completion_tokens additively, or booking the reserve, when r > completion_tokens would keep "never below" without relying on the reading. This only arises when usage.cost is missing.
- [minor] **This predates T4.1a: price fields the reserve does not use are dropped silently.** Probe A2: a table with `web_search` 0.02 and `input_cache_write` is accepted. The client keeps prompt, completion, request and internal_reasoning, and the reserve (0.000436) leaves out a single web search. No planned call uses those features: plugins are refused, cache_control is not sent, and the model ID is frozen. A model ID with OpenRouter's `:online` suffix would still bill searches outside the reserve. Refusing a table with a non-zero price the reserve does not include would fail closed.

## Questions

1. T4.3's acceptance ("One 30-day dev episode per model gives tokens and cost per simulated day and a campaign estimate ...") does not name the two checks this task hands it: D-0226's reading, by comparing the first reported usage.cost for a model with a reasoning price against the formula, and the probing call before an episode for a refused key (note seq 1787). Will the lead put both in T4.3's brief, so they are done before the first episode rather than found afterwards?

## Verdict

pass. Each acceptance item holds, checked by running:
- (1) a live client with no key, or one a header cannot carry, is refused before any file is written, so result.json gets no api_calls and no cost_usd; the test fails on 72a7c3d.
- (2) with no reported cost, the booked cost is never below the table under the recorded reading, D-0226. That decision supersedes D-0221, which superseded D-0193's formula. A reply with no or an invalid reasoning count is priced as all reasoning, and the tests fail on 72a7c3d.
- (3) breaks_t41.py has a break for each new behaviour, all 18 caught in R-20261224-211401-8421c5 and in my rerun, for the right reasons.
- (4) r2's m1 to m3 and the reasoning-budget cases are fixed, with tests.

It is merged at a1105cc, before T4.3's first live call. The three minors are at the author's discretion, and none of them weakens the acceptance.
