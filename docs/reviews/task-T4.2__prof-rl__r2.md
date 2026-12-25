<!-- task:T4.2 | reviewer: prof-rl | verdict: pass | 2026-12-25T02:02:50Z | S-0445 -->
## Evidence checked

**Read in full:** `experiments/arms/llm.py`, `experiments/evaluate.py`, `experiments/llm_client.py`, `experiments/llm_smoke.py`, `experiments/tests/test_llm_arm.py`, `tests/runner/test_runner.py`, `prompts/llm.md`, `src/storegym/text.py`, D-0248, D-0249, D-0250, my round 1 report, `docs/review_responses/T4.2-round1.md`, `docs/review_responses/T4.2-expected.md`, and ledger notes seq 1995, 2048 and 2050. Read in part: protocol 4.7, 4.8, 4.10, 5.1, 7.1, 9.1 to 9.7, 10.2 to 10.6, 10.10; env_spec 5.1, 5.2, 11, 14.2; the elasticity lines of `experiments/arms/pto.py` and D-0252.

**Commands and what they showed**
- `./h check`: 16 PASS, no FAIL, C14 included. `./h run list --kind official`: no rows. `./h budget show`: API spend 0.
- `git diff --stat` from 0df5569 to c037af7 and from c037af7 to HEAD, on experiments, src, prompts, configs, tests and uv.lock: both empty. The four cited runs are of the code now on main. `git diff a443324 HEAD -- experiments/evaluate.py`: only `heuristic`'s fallback count.
- `git show --stat d790c06` and `08e8c20`: the tests were committed before the fix.
- `./h run show` on the four runs: mock, dirty false; exit 0, 0, 1, 1. R-20261225-015118-64a006 `stdout.log`: 236 passed.
- `sha256sum prompts/llm.md`: ee985f05...e726336f, equal to D-0249 and to `prompt_file_sha256` in the three smoke runs. A `diff` of `llm_config.prompt_text` in R-20261225-015449-d1e6f8 against the file: same.
- My own recount of that run's raw `llm_calls.jsonl` with `jq`: 182 attempts, 180 calls on 180 days. Transport fallback day 4, timeout day 6, refusal day 8, unparsed day 10; day 2 recovered on its retry; 3 unusable fields; 1 set-down; notes over the cap on day 1; 0 mismatches; 23.25 booked; 3836670 input and 164022 output tokens. All equal `episodes.jsonl`.
- R-20261225-015502-826007: 4 lines, only the last a mismatch; no metrics; `infrastructure_failure` and `playing` present; `episodes.jsonl` 0 bytes.
- R-20261225-015514-8a1ca9: 38 lines on 19 days (0 to 18), 19 transport fallbacks, `budget_stop` false, 9.5 booked, no metrics, `episodes.jsonl` 0 bytes.

**Leakage.** `check_messages` requires every message of a 180-day, 50-SKU episode, retries included, to equal the prompt, the rendering of a second simulator's observation, and the notes left by the logged replies. Equality leaves no room for anything else, so it serves as this arm's no-peek test. It passed inside the registered test run.

**What I did not do.** The guard refuses board members' Python, so I ran neither the tests nor a replay. Test results rest on the registered log and on reading the tests. The scratch checks in the package (byte-identical files for other arms, the killed run, the 8 breakages) are the author's word. I have not read the other reviewers' reports. The brief and package did not steer the verdict.

## Findings

**Round 1's majors**
- Prompt: resolved. The rule is a relation between two printed fields, which env_spec 11 names as readable by design. I read 9.2 as allowing it: it is neither a coefficient nor a world's true value. `pto` centres its elasticity prior on the same quantity (D-0252), so the tie itself is now at parity.
- Outage: resolved. The runner stops on the first day past the limit, reads only the call's event, and writes no record. Tested at 18 and 19 of 180 and at 3 and 4 of 30, and again by test-engineer.
- Prompt hash: resolved by construction. Both files are read once and sent to each episode; the test edits both during episode 1.
- Reviewers and `static_profit`: resolved. Request seq 2057 names both reviewers. `test_runner.py` asserts null for `llm-A` in all five run kinds, official included.

**New**
- [major] **An unrecorded retry is now invisible to the check that protocol 7.1 relies on.** This is for T3.7a and T4.7, not a defect in T4.2's code. 7.1's uniqueness key counts completed official episodes, and a second one without a prior note is a second look. Under D-0248 a failed episode leaves no completed record. A retry with no note, or a second or third retry, therefore ends with exactly one completed episode, and the key passes. C14 counts campaigns, so it does not see it either. D-0248's rules are sound and the runner writes what is needed (`playing`, `not_started`, `infrastructure_failure`), but no code reads those fields and T3.7a's acceptance text does not mention them.
  - What resolves it: before any official language-model run, the analysis counts attempts per (arm, world, seed) from `playing` and the finished records of every official run, and lists any attempt after the first that lacks a prior note, and any third attempt. It needs a test on constructed run folders, and a place in T3.7a's brief and on the amendment list.
- [minor] **The advice on price trials may lead the model to chase noise.** The prompt says to try a price "for several days" and "keep the price that earns more". By arithmetic on assumed values: an item selling 1 unit a day has, over 5 days, a Poisson relative error near 45%, while a 10% price move at elasticity 4 shifts demand by about a third. The prompt elsewhere says to judge an item by many days. On slow items this advice could cost the prompted arm profit, which would favour H1. Consider tying the length of a trial to the item's sales before attempt 0's hash is recorded at T4.4.
- [minor] **The paper's sentence on what is withheld should include the spread.** `pto` carries a prior spread around the book elasticity (`elasticity_sd` 0.2); the prompt says only "higher or lower". A search of `pto.py` and `heuristic.py` found no use of the margin band, so that part of D-0249's stated bias is not exploited by either arm as built.
- [minor] With `served` null, a change of model is recorded as null and does not stop the run; the client refuses this only for official runs. T4.4's tuning runs should set `served` from T4.3's observed names, or a tuning score could belong to another model.
- [minor] Nothing checks that `--cap-usd` leaves 38 reserves. T4.7's run brief should show the calculation. The error is safe: the run stops with no score, and the case goes to Hari.
- [minor] A crash of the episode's process leaves neither `infrastructure_failure` nor `budget_stop`, only `playing`. Whether it was memory loss (10.4) or an error in our code (no retry) is then a person's reading. The retry note should quote the error text.
- [minor] T4.3's task text still says a dev episode; protocol 9.5 says a train world. Carried over from round 1.

## Questions

1. Who builds the attempt count described in the major finding, in which task, and which test shows that a retry without a note, and a third attempt, are both listed? A written answer is due before T4.7, not before this task closes.
2. Will attempt 0 keep "several days" for price trials? If so, why, given slow items?
3. Will T4.4's tuning runs set `served`?

## Verdict

pass. The acceptance text is met: one call a day as protocol 9.3 fixes it, capped notes, a context that held for 180 days at 50 SKUs, prompts under `prompts/`, and fallbacks that follow 9.4 and 10.4 without reading a score. Each of my four round 1 majors is closed by code with a test, or by the added review requests, and the counts match my own recount of the raw logs. The new major concerns analysis code that does not exist yet. The runner already writes the fields that code needs, so it does not hold this task, but it must be answered in writing before any official language-model run. This verdict covers the machinery only. Every reply came from a scripted double, so nothing here says how any real model behaves, scores or costs.
