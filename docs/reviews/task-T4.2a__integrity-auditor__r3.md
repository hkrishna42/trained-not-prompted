<!-- task:T4.2a | reviewer: integrity-auditor | verdict: pass | 2026-12-25T04:27:11Z | S-0445 -->
## Evidence checked

**Not done.** I ran no Python and no tests, and did not try to (Q-030). The refusals are judged from the code, the test text and the registered runs. The 23 breakages, the "23 failed" count and the 561-test run are scratch results that I did not reproduce. I read test-engineer's filed report of round 2, which the package lists as evidence, and no round 3 report. The brief gave no hint of a wanted verdict.

**Integrity checks**
- `./h check --deep`: 16 PASS, no FAIL. `./h scan --all`: 85 MED, no HIGH.
- API spend 0.00 USD; no logged call has `mock` other than true. T4.2 is still in review, as D-0260 requires.
- D-0103's scan: 22 `episodes.jsonl` files, 0 records with a non-null `static_profit`.

**What changed since my round 2 pass** (`git diff e821498 HEAD`): in this task's files, `evaluate.py`, `llm_replay.py` and `test_llm_arm.py` only. The arm, the client, the smoke script, `src`, `prompts` and `configs` are unchanged. I read the whole diff.

**Trace, all five cited runs**
- All are at df435a5, dirty false, by run-operator. `git diff --stat` from df435a5 and from the merge 81b2bfe to HEAD over the code, test, prompt and configuration paths is empty, and the worktree has no change there. The installed `storegym` equals `src/storegym` now.
- The expected-outcome file was last committed at 9e2f7d5 (04:09:30Z), before the first cited run (04:17:45Z).
- R-20261225-041840-34319d: 295 passed.
- R-20261225-041745-5999c7: 182 of 182 prompts equal, 0 lines lost, no day missing.
- R-20261225-041757-9fc797: 4 of 4 and 38 of 38, 0 lines lost. The three line counts equal those I made from the raw logs in round 1.
- R-20261225-041809-bc2fe0 against R-20261225-015449-d1e6f8, by my own `jq` and `shasum`: call logs equal without `ts`, `latency_s` and `run_id` (digest f5c1c3d762b3516d...), episode records equal without `run_id`, `result.json` equal without the wall time.
- R-20261225-041829-638f90: exit 2, "the ledger has kind smoke, not dev"; the folder holds `stdout.log` and `world.json` only.

**Does the round 2 pass stand on the changed runner?** Yes.
- Every refusal I passed is still there. Whether they apply is now decided by the ledger's kind, not the environment's.
- The checks still run before the client is made and before anything is written to the run folder.
- They fail closed: no record, or an answer from `./h` that cannot be read, ends the run.
- The older tests of the refusals are kept. One test of the author's was changed, the isolation test. It now counts the episodes' processes only, since the runner also starts `./h`. It still asserts three of them, and none with a run folder or a key.

**Are my minors of round 2 closed?**
- *Minor 2, a mock flag set inside an official command:* **closed.** The runner compares `HARNESS_MOCK` with the ledger's flag and refuses both directions. The check I asked for is a case of the test under the real `./h`: a command beginning `env HARNESS_MOCK=1` with the double is refused, with only `stdout.log` in the folder. It ran in R-20261225-041840-34319d. R-20261225-041829-638f90 shows the same mechanism in the real ledger, for the kind.
- *Minor 4, the installed `storegym`:* **closed** for the model arms. Every `.py` file of the imported package is compared with `src/storegym`, missing files included, before any call. The episode's process uses the same interpreter and path order. For other arms the check runs only when the environment says official (weakness 10).
- *Minors 1 and 3:* closed by D-0272, filed under T3.7a, with a test required for each of its seven checks. *Minor 5* asked for no change.

I found no fabrication, no substitution and no number that disagrees with its source.

## Findings

- [minor] **The runner does not compare the declared worlds or the campaign with the ledger, and its docstring says more than it does.** `evaluate.py` says that "a HARNESS_ variable set inside the command ... ends the run". `HARNESS_WORLDS` is not among the values compared, and neither D-0274, the response nor the package says so. The gap was already there in round 2 and I missed it.
  - *What it allows, by reading.* The seal in `src/storegym/world.py` reads `HARNESS_WORLDS` from the environment. An official run filed with `--worlds dev`, whose command sets `HARNESS_WORLDS=test`, would be served a test world. The harness asks for gate G2, a campaign name and the once-per-arm limit only when the ledger says test, and C14 counts only such runs. So C14 would pass over a look at a test world. Protocol 7.1's own check would pass too, since `declared_worlds` in the record comes from the same variable.
  - *The campaign.* The record's `campaign` comes from the runner's own `--campaign`, typed separately from the one given to `./h run exec`. An operator can leave it out or mistype it by accident, and nothing compares the two.
  - *Why minor.* The worlds case needs a deliberate command. The runner still requires the arm's intact freeze, so nothing can be tuned this way without a recorded lift. D-0272 forbids such a command, the ledger's `cmd` shows it, and I am named to read every `cmd` (note seq 2263). I ranked the mock flag the same way in round 2. No test world and no official run exists.
  - *What would close it:* `worlds` and `campaign` added to the values compared, with a test case for each, or the docstring corrected and the gap recorded. Either has to come before `evaluate.py` is frozen with the first model arm (T4.4).
- [minor] **For the other arms the same gap is wider, and the note for T3.7 does not name it.** Note seq 2266 says their kind comes from the environment and their record is not compared. The consequence should be written there: a `tune` or `dev` run of any other arm whose command sets both `HARNESS_RUN_KIND=official` and `HARNESS_WORLDS=test` would open the seal, while the ledger shows a tuning run and C14 passes. This is outside T4.2a's acceptance.

## Questions

Neither blocks this pass.

1. Will `worlds` and `campaign` join the compared values before T4.4's freeze? If not, which record says why?
2. Will T3.7's brief name the seal case in the second finding, and give the other arms the comparison with the ledger's record?

**A check I wanted and could not make,** for a registered run: in the lab fixture of `test_llm_arm.py`, file an official `llm-A` run through the real `./h` with `--worlds dev`, a command beginning `env HARNESS_WORLDS=test`, and a world built by the test kit with family test. Report whether the episode is played, the record's `declared_worlds`, and what C14 says. I expect it to be played, "test", and PASS, which would confirm the first finding.

## Verdict

pass. My round 2 pass stands on the changed runner. The change only adds refusals, bases them on the ledger's own record, and leaves what an accepted run sends and records unchanged: the 180-day episode is identical but for times and run ID. Minors 2 and 4 are closed for the model arms, with tests and registered runs. The remaining gap on the declared worlds is real and undisclosed, but it lies outside the acceptance text, exposes nothing today, and must be settled before the runner is frozen. This pass covers the runner with a scripted double and says nothing about any model. D-0260 still holds T4.2 and T4.3 until test-engineer has passed too.
