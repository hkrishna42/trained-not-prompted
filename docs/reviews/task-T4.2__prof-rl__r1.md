<!-- task:T4.2 | reviewer: prof-rl | verdict: revise | 2026-12-24T23:57:06Z | S-0445 -->
## Evidence checked

**Read in full:** `experiments/arms/llm.py`, `experiments/evaluate.py`, `experiments/llm_client.py`, `experiments/llm_smoke.py`, `experiments/tests/test_llm_arm.py`, `configs/llm/scripted.json`, `prompts/llm.md`, `src/storegym/text.py`, D-0242 to D-0246, `docs/review_responses/T4.2-expected.md`, and the T4.2 ledger notes. Read in part: `docs/RESEARCH_PROTOCOL.md` 4.1, 4.2, 4.4 to 4.10, 5.1, 7.1, 9.1 to 9.6, 10.3 to 10.5, 10.10, 11.2; `docs/env_spec.md` 5.1, 5.2, 11, 14.2.

**Commands and what they showed**
- `./h check`: 16 PASS, no FAIL. C14 passes.
- `./h run show R-20261224-234755-dd8db1`: mock, dirty false, commit 1fbbfc7, exit 0.
- `git diff --stat 1fbbfc7 HEAD` on the arm, runner, client, smoke script, its test, `prompts`, `configs`, `src` and `tests`: empty. The cited runs are of the code under review.
- `sha256sum prompts/llm.md`: b3942b69...e551ad, equal to D-0245 and to both `result.json` files.
- I recounted R-20261224-234755-dd8db1 from the raw `llm_calls.jsonl` with `jq`, not from the author's comparison. 180 calls on 180 distinct days, 182 attempts. Transport day 4, timeout day 6, refusal day 8, unparsed day 10. 3 unusable fields, 1 set-down, notes over the cap on day 1 only, 23.25 booked, 0 mismatches. Every one equals `episodes.jsonl`. The system message has one token count (1600) on every day.
- Day 2 shows a failed attempt then a reply, and no fallback: the 9.4 retry is right. Day 6 has one attempt: a timeout is not retried.
- R-20261224-234808-f59b69: four log lines, only the last a mismatch; `episodes.jsonl` is 0 bytes; no `metrics`; `infrastructure_failure` is present.
- R-20261224-234536-fc199c `stdout.log`: 245 passed.

**Leakage, by reading.** The arm receives only the arm view's observation, the reply and its own notes. World ID and seed go in the call's log label, not in the messages. The arm's process has neither the run folder nor the key, and each episode is a new process. I found no leak.

**What I could not do.** I did not run the no-peek test or the test suite myself. The guard refused `mkdir` in the scratch folder, an inline script that names `results/`, and any command starting with an environment assignment, which is how the brief's interpreter has to be run. I did not work around it. So the statement on leakage rests on reading the code, on the registered test run and on the log, not on an independent replay.

## Findings

- [major] **The prompt tells the model that elasticity is unavailable, when the spec says it can be read off.** `prompts/llm.md` lines 13 to 14 say the power "is not shown to you". env_spec 11 says the opposite of the implied message: "One parameter can be read off the observation, by design", from list price and unit cost, and it names the Lerner rule (5.2) as designer knowledge that prompts may use. Answering D-0245's two questions:
  - 9.2 does not forbid (d). "List price is a sensible everyday price" is a consequence of 5.2, not a parameter value.
  - 4.8 permits (c) and does not require it. But the present text gives the conclusion (stay at list), withholds the reason, and says the information is missing. The model cannot tell which items are price-sensitive, and is steered off the draw-driven gains that `pto` and `ppo` can learn (protocol 4.10). That error lowers the prompted arm and so **favours H1**, our own hypothesis.
  - What would resolve it: before attempt 0's hash is recorded, either state the tie in words (for example, that regular prices are set so that a thinner margin goes with more price-sensitive customers), or correct the "not shown" sentence and record why the tie is withheld, with the direction of the bias stated for the paper.

- [major] **An outage is not flagged, so whether it is retried depends on who looks, and when.** Protocol 10.4 makes transport fallbacks on more than 18 of 180 days an infrastructure failure, on the same footing as a served-model mismatch. The runner writes `infrastructure_failure` for the mismatch and nothing for the outage; the run ends ok. No code under `experiments/`, `scripts/` or `tools/` applies the 18-day rule. A retry is optional ("may"), and by then the profit is in `episodes.jsonl`. A rule applied by hand after the score is visible is a forking path.
  - D-0243 says an outage "is known only from the whole count". That is not so: the count never falls, so the failure is certain at the 19th transport day. D-0243's own argument against paying for the rest of a void episode then applies here too.
  - The two failures also get confused. The client books the full reserve for each failed sent attempt, HTTP 429 included, and the reserve prices bytes as tokens (largest prompt 47,529 bytes against 23,250 wrapper tokens). A long outage can therefore end as a 10.5 budget stop, which goes to Hari, instead of a 10.4 failure, which allows one retry.
  - What would resolve it: the runner writes the flag mechanically, per episode, without reference to profit, with a test at 18 and at 19 days. Whether it also stops there is the author's decision to record.

- [major] **The recorded prompt hash does not prove which prompt was played.** `evaluate.py` line 359 hashes the prompt file once, at the start of the run. `llm.py` line 22 reads the file again in every episode's process, and `model_config()` re-reads the configuration too. An edit between episodes changes the prompt while `result.json` keeps the old hash. The harness does not mark `prompts/` dirty (weakness 8) and the log keeps only a hash of each whole message, so nothing would report it. T4.4 is where this bites: attempts edit this very file, and real episodes will be long. A tuning score could then be credited to the wrong attempt.
  - What would resolve it: the runner reads the prompt and configuration once and passes them on, or each episode refuses to start if the hash differs; with a test that edits the file between two episodes.

- [major] **The protocol requires two more reviewers for this runner.** The 10.10 row for D-0103 names "the language-model arms' runner (T4.x, llm-engineer)" with reviewers test-engineer and integrity-auditor, and says protocol reviewers are added to the task's own. The review request (ledger seq 1931) and the task list prof-rl only. The same row says T2.2's `static_profit` test gates T4.x, but `tests/runner/test_runner.py` line 20 still has `ARMS = ["naive", "random"]`. By reading, the code writes null for `llm-*`; no test asserts it for an official run. Needs those reviews, or a recorded decision on why not.

- [minor] The full-message check covers day 0 by hash and every 30th day by parsing back. Checking all 180 days, with the expected notes, costs nothing with the double and would be the no-peek test for this arm.
- [minor] A reply cut off by our own `max_tokens` counts as `fallback_days_parse`, which reads as the model's failure. The log has `finish_reason`. T4.3 should report the count of "length" per model, so that a limit we chose is not reported as model behaviour.
- [minor] `fallback_sku_fields` counts fields, so an omitted SKU counts twice. Acceptable as D-0244 records it; the paper's table must say "fields".
- [minor] D-0244's rule that notes stand on a fallback day is the right reading. Emptying them would charge the model for the provider's fault. Keep it on the amendment list.
- [minor] T4.3's task text says a dev episode; protocol 9.5 and 9.6 say a train world. The lead has noted it (seq 1932). It must be a train world, or attempt 0 is no longer clean.

## Questions

1. Which wording will attempt 0 use on price sensitivity, and why does it not handicap the prompted arm against `pto` and `ppo`?
2. At the 19th transport-fallback day, does the episode stop or play on? Where is the flag written, and which code reads it before any score is read?
3. If `prompts/llm.md` changes between episodes 1 and 2 of a run, what detects it? Show the test.
4. When do test-engineer and integrity-auditor review the runner, and where is `static_profit` asserted null for a language-model arm in an official run?
5. After a mismatch stops a multi-episode run, how are the episodes not yet played run and recorded, given that they are first attempts and not retries under 10.4 and 7.1?

## Verdict

revise. The core is sound: one call a day, the whole observation, capped notes, fresh processes, and fallbacks that follow 9.4 without favouring a good-looking result. The event counts match my own recount of the raw log. I am not passing it because three gaps would matter as soon as a real model is called: a prompt sentence that handicaps the arm we hope to beat, an outage rule left to someone's eye after the score exists, and a prompt hash that does not establish what was played. The fourth is a review duty the protocol sets and the request missed. I would pass on a corrected or justified prompt sentence, a mechanical outage flag with its boundary test, a per-episode guard on the prompt with its test, and the two added reviews requested or a decision explaining their absence. No result about any model is claimed here, and none should be inferred: every reply came from a scripted double.
