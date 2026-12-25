<!-- task:T4.2a | reviewer: test-engineer | verdict: revise | 2026-12-25T03:23:01Z | S-0445 -->
## Evidence checked

First look by test-engineer. I wrote none of this task's tests and none of `tests/runner`. Everything marked *scratch* ran on `git archive e821498` under my scratch folder, has no run ID and must not be cited. No model was called, no key was read, and nothing in the repository was edited.

**Independence.** integrity-auditor's round 2 report was filed before mine. I did not open it, nor D-0272, which the lead recorded after it. While reading the ledger's notes on this task I did read the lead's note seq 2192, also later than that report. It says T4.7's command sets no HARNESS_ variable. Probe H below follows from it. The other probes do not.

**The four cited runs** (`./h run show`, stdout.log, result.json, jq)
- All at e821498, dirty false, by run-operator, status ok. `git diff --stat e821498 HEAD` over the code, tests, prompts and configs is empty. The three non-test logs I read show the package rebuilt first where I looked (R-20261225-030329-07f116).
- R-20261225-030414-04fc87: 275 passed. My own run of the same four targets (*scratch*): 275 passed in 149 s.
- R-20261225-030329-07f116: 182 lines, 182 equal, no day missing. R-20261225-030347-321853: 42 of 42 (4 and 38).
- R-20261225-030358-066d26 against R-20261225-015449-d1e6f8: call logs without `ts`, `latency_s` and `run_id` have the same digest, f5c1c3d762b3516d...; episode records equal but for `run_id`; result.json equal but for the wall time.
- My recount of R-20261225-015449-d1e6f8's log: 182 lines, 180 final, 180 days; ok 177, transport 1, timeout 1, refusal 1; 23.25 USD booked by the double.
- `./h check`: 16 PASS. API spend 0.00 USD. Non-null `static_profit` in all of `results/*/episodes.jsonl`: 0.

**An independent replay** (*scratch*; answers weakness 8 for this log). My own program imports nothing from `experiments`: it reads the prompt from `prompts/llm.md`, cuts the notes one character at a time, computes the hash by hand and calls `parse_reply` directly. The guard keeps Python away from `results/`, so I ran it on my own scratch run of `experiments.llm_smoke`, whose call log has the same digest as the registered one. Result: 182 of 182 equal, 180 days.

**Fail-first** (*scratch*). The official-run tests at 5ce2ad5: 11 failed, 3 passed, as the response says.

**Probes of official runs** (*scratch*; the author's throwaway lab with the real `./h`)

| Probe | Outcome |
|---|---|
| B. `static_profit` in a non-mock official `llm-A` episode (D-0103) | null |
| C. The freeze names only the folders `configs/llm` and `prompts` | refused, 0 calls |
| D. `configs/llm/llm-A.json` replaced by a link to another model's file | refused, 0 calls |
| E. All of `llm-A`'s files frozen, but under `arm:llm-B` | refused, 0 calls |
| F. Another model's configuration named `llm-A.json` in another folder | refused, 0 calls |
| G. The freeze lifted | refused, 0 calls |
| J. A served-model mismatch on the episode's last day | fails; 0 records, 0 trajectories |
| A. The frozen `src/storegym/text.py` differs from the installed one | **accepted**, see major 2 |
| L. Filed with `--arm llm-A`, played with `--arm llm-B` | **accepted**, see major 1 |
| H. `-- env HARNESS_CONFIG=<other file>` | refused |
| H. The same with `HARNESS_RUN_KIND=dev` added | **accepted**, see major 1 |

**Breakages** (*scratch*; 23, one at a time, my own list): 19 caught, 4 survived (minor 1). Caught: changed freeze taken as intact, worlds not counted, configuration's place, worktree, code files, prompt and configuration each not required, a fault ignored, `static_profit` in every official run, mismatch played on, outage never stopping, four faults in the replay, and four in the arm's `parse` and `kept`. The last four matter because `check_messages` now shares those two functions with the arm; the arm's own tests still catch faults in them.

**Read:** the three code files, the client, the double, `test_llm_arm.py` and its diff, `tests/runner`, the response, the expected-outcome file, D-0103, D-0147, D-0209, D-0242, D-0248, D-0250, D-0257, D-0260, D-0264, D-0265, protocol 4.7, 5.1, 7.1, 9.1 to 9.5, 10.1 to 10.6 and 10.10, env_spec 14.7, and the run, freeze and citation code of `tools/harness.py`.

**Acceptance, item by item**
1. Met. The rule is D-0264, the runner enforces it, and the tests fail without it. The gap of weakness 4 is real, disclosed and has a rule fixed in advance.
2. Met for the runner's own `--arm` and for the files in the repository. Not met for the ledger's label, nor for the rules text that is part of the prompt (majors 1 and 2).
3. Met.
4. Met. Each question and minor of round 1 has a written answer, and ledger notes 2114 to 2116 exist.
5. This review. The D-0103 control holds.

**Not checked:** a live call; a real configuration, freeze or key (none exists); the refusals inside `uv run` (my runs used a prepared environment); the full test suite; T4.9's replay on test worlds.

## Findings

- [major] **An official run filed as `llm-A` can play `llm-B`, finish and carry a claim, and the runner could refuse it before any call.** Weakness 3 discloses the gap and leaves it to T3.7a. Probe L took it through the real `./h`: run filed with `--arm llm-A`, both arms frozen, exit 0, the record's arm `llm-B`, and `./h claim add` on an analysis of it accepted.
  - Acceptance (2) says "an official run of llm-A ... is refused before any call". The ledger's label decides which run is an official run of `llm-A`: the harness's check that the arm is frozen and its once-per-arm count of test campaigns (C14) both read it. A misfiled run spends `llm-A`'s test evaluation and leaves `llm-B`'s uncounted.
  - D-0265 rejects a comparison after the run because it "finds a swap after the money is spent". Leaving this to T3.7a does exactly that.
  - The harness writes `run_start` before it starts the command. In probe L, `./h run show $HARNESS_RUN_ID`, called inside the run before any call, already gave `"arm": "llm-A"`. The runner calls `./h freeze verify` at that same point.
  - The same record holds the run's kind and configuration. Under an official `./h run exec`, a command that began `env HARNESS_CONFIG=<unfrozen file> HARNESS_RUN_KIND=dev` skipped both rules, played another prompt, exited 0 and backed a claim, while the ledger kept `llm-A.json`'s `config_sha`. That takes a deliberate command, which the ledger's `cmd` shows, so I rank it below the label.
  - What would resolve it: the runner refuses, before any call, when the ledger's arm, kind or configuration for this run is not what it is about to play, with a test for the label. Or a recorded decision that says why this waits for T3.7a although it can be checked first, and who checks `cmd`.

- [major] **The runner checks that `src/storegym/text.py` is frozen, but plays the installed `storegym`, and nothing compares the two.** In probe A the frozen file in the lab held other rules than the installed package. The official run was accepted and finished, and its system message held the installed rules, not the frozen ones.
  - Protocol 9.3 defines the system message as "the frozen prompt, including the rules text". So a part of the prompt can differ from the frozen one, which acceptance (2) forbids.
  - result.json names no version, path or hash of `storegym` or of the rules text. Only a later replay with the right package would show the difference, after the money is spent.
  - The protection today is that `uv run` rebuilds the package when a source changes (D-0147). It holds only if every official command goes through `uv run` with its sync. `--no-sync`, or the environment's own python, bypasses it. I have no sign that any cited run did.
  - What would resolve it: a comparison of the imported file with the frozen one before any call, with a test. Or a recorded rule on how official commands start, with a named check of `cmd`. The same gap exists for every arm under the `sim` freeze, which is for T3.7's brief and not for this task.

- [minor] **Four breakages pass the tests; the code itself is right in each case.**
  - Any arm's freeze accepted in place of `arm:<arm>`.
  - The configuration compared by file name only, so `elsewhere/llm-A.json` naming another model would pass.
  - The replay passing an empty log. This matters only when no episode finished, since a finished one then shows days missing.
  - The replay reading only the first of several inputs. R-20261225-030347-321853 shows that it reads both.
  - The first two are the substance of "the frozen ones for that label". Probes E and F are one parametrised case each.
- [minor] The replay does not notice a lost line of a first attempt. With one such line removed, it reported 22 of 22 equal and exited 0, while result.json's `api_calls` said 23. For T4.9, comparing the two counts would close this.
- [minor] D-0264's rule 7 speaks of a process or harness that is "lost". If the last write of result.json fails (I simulated a full disk), the runner itself exits non-zero with one record on file and `playing` still naming that episode. The rule should name this case, and T3.7a must count such a run as one attempt, not two.

## Questions

1. For major 1: is there a reason not to ask the harness for the run's own record at the point where `official_faults` already asks it for the freeze?
2. For major 2: which exact command will start T4.7's runs, and who confirms from the ledger's `cmd` that each one went through `uv run` with its sync?
3. Will both be settled before T4.4? `experiments/evaluate.py` freezes with the first model arm, and a later change makes the runs under that freeze stale.

## Verdict

revise. The work is sound and the evidence is what the package says it is. The refusals and the one-episode rule do what D-0264 and D-0265 state, the tests failed first and catch 19 of my 23 breakages, and an independent replay gives the same 182 of 182.

I withhold the pass on acceptance (2) only. An official run in the ledger under one label can play another, and the rules text in the prompt is not tied to the frozen file. I would pass on either of these for each major: a refusal before any call with a test that fails without it, or a recorded decision that gives the reason and names who checks it and when. The minors do not hold up a pass. No result about any model is claimed here.
