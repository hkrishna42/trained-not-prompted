<!-- task:T4.2a | reviewer: integrity-auditor | verdict: revise | 2026-12-25T02:05:56Z | S-0445 -->
## Evidence checked

This report reviews the package docs/review_packages/T4.2.md (T4.2 round 2); it is filed under T4.2a because the harness lists only prof-rl as T4.2's reviewer and refused it there, and a task cannot be amended to add a reviewer (Q-024).

**Not done.** I ran no Python: the guard refuses it for board members (Q-030). So I did not rerun the tests, rerun a sample of runs in a clean clone, or replay the prompts. The match with the author's earlier runs (below) shows determinism on one machine; it is not an independent reproduction. I saw that prof-rl's round 2 file exists and did not open it. The brief gave no hint of a wanted verdict.

**Integrity checks**
- `./h check --deep`: 16 PASS, no FAIL. `./h scan --all`: 66 MED, no HIGH. The 8 hits in T4.2's own files are the words "mock" or "synthetic" describing the test double. I waived nothing.
- `./h budget show`: API spend 0.00 USD. No `results/*/llm_calls.jsonl` line has `mock` other than true. The ledger has no run started under an `llm` or `pac` arm.
- D-0103's scan (protocol 10.10): 18 `episodes.jsonl` files in `results/`, 0 records with a non-null `static_profit`. `tests/runner/test_runner.py` asserts null for `llm-A` in all five run kinds.

**Trace, all four cited runs, not a sample**
- `./h run show`: R-20261225-015118-64a006 is at 0df5569; R-20261225-015449-d1e6f8, R-20261225-015502-826007 and R-20261225-015514-8a1ca9 are at c037af7. All are mock, dirty false, by run-operator. c037af7 is an ancestor of the local `origin/main` ref.
- `git diff --stat` from each of those commits to HEAD over the arm, runner, client, smoke script, tests, `prompts`, `configs`, `src`, `pyproject.toml` and `uv.lock`: empty. The runs are of the code under review. From the merge a443324 the only change is `evaluate.py`, for `heuristic`'s fallback counts.
- `diff -rq` of `src/storegym` and the package installed in the runs' environment: identical now. Each stdout.log I read shows the package being rebuilt first, except those of the two runs that failed as intended, which open with the traceback.
- `prompts/llm.md` has SHA-256 ee985f05...6336f, equal to D-0249, to `prompt_file_sha256` in the three episode runs, and to my hash of the `prompt_text` each one stored.

**Recount from the raw call logs with jq**
- R-20261225-015449-d1e6f8: 182 lines, 180 calls, 180 days. Counted as: ok 177, transport 1 (day 4), timeout 1 (day 6), refusal 1 (day 8). One ok reply does not parse (day 10). 3 unusable fields, 1 set-down, notes over the cap on day 1 only (3,750 tokens), 23.25 USD booked, 3,836,670 input and 164,022 output tokens, 0 mismatches. Each equals `episodes.jsonl`. `price_clips` and `order_clips` cannot be recounted from this log.
- R-20261225-015502-826007: 4 lines, the last served by lab/other with `counted_as` ok and `served_mismatch` true; empty `episodes.jsonl`; no metrics.
- R-20261225-015514-8a1ca9: 38 lines, 19 days of two transport attempts, days 0 to 18; empty `episodes.jsonl`; no metrics; `budget_stop` false.
- Against the author's runs R-20261225-002604-d2d543, -002611-cfb326 and -002616-5e2328: call logs identical apart from `run_id`, `ts` and `latency_s`; the one episode record identical apart from `run_id`.
- R-20261225-015118-64a006 stdout.log: 236 passed.

**Read:** the arm, the runner, the client, `text.py`, the smoke script, both test files, the prompt and its diff since round 1, D-0242, D-0244, D-0248 to D-0250, the decisions in D-0146, D-0209 and D-0246, prof-rl r1 and its answers, the expected-outcome file, the T4.2 ledger notes, protocol 4.2, 4.7, 4.8, 5.1, 7.1, 9.1 to 9.6, 10.4, 10.5, 10.10, env_spec 5.1, 10, 11, 14.2, 14.5, and the run, citation and check code in `tools/harness.py`.

**History.** The tests of d790c06 were changed after the fix in two places: the prompt-edit test starts from another text, and one test was added. Both make the tests stricter, and the response discloses both.

**D-0249's open question to me: is the margin rule a coefficient under 9.2?** No. It is a formula over two fields the message prints and states no value. env_spec 11 names the Lerner rule as designer knowledge that may go into these arms' prompts.

I found no fabrication, no substitution and no number that disagrees with its source.

## Findings

- [major] **A finished episode of a stopped run "stands", but the harness will not let it back a claim.** D-0248 rule 1 says a finished episode stands and is never replayed; protocol 10.5 says the same after a budget stop. A mismatch, an outage or a budget stop makes the runner exit non-zero, and the harness then records the whole run as `failed`. `run_is_citable` in `tools/harness.py` (lines 837 to 853) refuses any run whose status is not ok, and any analysis with such a run among its inputs. `./h claim add` and `./h paper` refuse it, and C7 fails.
  - So in an official run of several episodes, one stop on the last episode makes every earlier one unusable. The ways out would then be to replay finished episodes, which 7.1 calls a second look, or to drop them. Either would be chosen after their scores are on file.
  - Neither D-0248, the response, the package's weaknesses nor any ledger note or question I searched mentions this. The same holds for any arm whose multi-episode run crashes.
  - What would resolve it: a recorded rule, fixed before any official run, under which no finished episode sits in a failed run (for example one episode per official run), or a harness change by Hari; and the rule named in T4.7's and T3.7's briefs.

- [major] **Nothing ties the label `llm-A` to its frozen model, prompt and settings.** The model, provider, served names, parameters and prompt path all come from `--config`. For an official test run the harness checks that `arm:llm-A` is frozen and that the frozen paths are unchanged. It does not check that the `--config` given is among those paths. The runner does not check either: `main()` accepts any configuration for any of the three labels.
  - A committed configuration naming another model, or a prompt file outside the freeze, would run officially as `llm-A`. `served_model_mismatches` would be 0, because the served names come from that same file. `prompts/` is outside `code_paths`, so an uncommitted prompt file would not be refused either.
  - `episodes.jsonl`, which 7.1's analysis reads, holds no model ID, configuration hash or prompt hash. The facts are in `result.json` (`llm_config`, `prompt_file_sha256`) and in the ledger (`config_sha`), so a swap could be traced afterwards, but no code or task text I found compares them.
  - This is the substitution INTEGRITY.md section 2 item 3 names. I have no sign that it has happened: no real configuration exists yet.
  - What would resolve it: a mechanical check, with a test, that an official run's configuration and prompt are the frozen ones for its label; or the same check written into the analysis code's row checks (T3.7a) and T4.9's audit by a recorded decision.

- [minor] **The outage rule can now void an episode partly because of timeouts.** Under D-0209 a retry that times out after a transport error counts as transport, and D-0248 stops the run on that count. Protocol 9.4 and 10.4 say a timeout never counts towards an infrastructure failure. D-0209 states the ambiguity and is on the amendment list, but it predates the stop. The package does not list the combination. The amendment must settle it before T4.4's freeze.
- [minor] **`cost_usd` in an episode record is what was booked, not what was billed.** In R-20261225-015449-d1e6f8 it is 23.25, of which 22.25 was reported by the double and 1.00 is reserves for failed attempts. The record does not show the split; `result.json` does, per run. A per-episode cost in the paper, and T4.9's comparison with the provider export, must use the reported cost or show both.
- [minor] **Unregistered checks are not all labelled.** The response's "8 failed, 28 passed", "371 passed, 1 failed" and "All 8 are now caught" have no run ID and are not called scratch. Package weakness 8 names two other scratch checks only.
- [minor] **Ledger note seq 2058 names the wrong test.** It says `test_the_log_holds_what_the_parser_made_of_each_reply_and_the_message_can_be_rebuilt` rebuilds every day's message. That test rebuilds day 0. The one that covers all 180 days is `test_a_180_day_episode_at_the_reference_size_with_every_event`, through `check_messages`.
- [minor] The call log keeps a hash of each prompt, not its text. No registered check rebuilds the prompts of a finished run from its folder and compares all hashes; the author's 182-hash replay was scratch. T4.9 will need that program.

## Questions

1. An official `llm-A` run plays 24 episodes and the provider fails in the 24th. By which exact steps do the first 23 reach a registered claim, given `run_is_citable`? If the answer is one episode per run, where is that recorded and who enforces it?
2. What stops `./h run exec --kind official --arm llm-A --config <a committed file naming another model>` once `arm:llm-A` is frozen? Show the test, or the decision that assigns the check.
3. Which paths will `arm:llm-A`'s freeze name? I expect at least the arm file, the prompt, the configuration, the runner, the client and `text.py`, unless another freeze covers them.
4. Will the lab make this a registered run? Read the `llm_calls.jsonl`, `world.json` and `result.json` of R-20261225-015449-d1e6f8. Build the simulator from `world.json` with seed 0. For each logged attempt, rebuild the messages from `llm_config.prompt_text`, a newline, `RULES`, the rendered observation and the notes left by the logged replies, cut by the arm's own rule. Step the simulator with the parsed or fallback action. Write the count of attempts whose `prompt_sha256` equals the logged one; I expect 182 of 182. It would also serve T4.9.
5. Does the retry-timeout reading of D-0209 still hold now that the count stops a run? Record the answer beside the amendment item.

## Verdict

revise. The four runs trace cleanly to committed code, my recount of the raw logs agrees with every count I could check, no model was called and no money was spent. The arm does what the acceptance text asks: one call a day, capped notes, 180 days, and fallbacks that follow 9.4 without regard to the score.

I withhold the pass because of two gaps in what the runner leaves for official use. Neither has caused harm yet, and neither is on record: finished episodes of a stopped run cannot be cited although D-0248 says they stand, and nothing checks that `llm-A` is the frozen model and prompt. I would pass on a written answer to questions 1 and 2 with a recorded rule or a test for each, and a short answer to questions 3 to 5. No result about any model is claimed here, and none should be inferred.
