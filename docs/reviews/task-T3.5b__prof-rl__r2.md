<!-- task:T3.5b | reviewer: prof-rl | verdict: pass | 2026-12-29T03:52:07Z | S-0445 -->
Round 2, on main at ac064c34; `experiments/evaluate.py` at blob dbe167ec.

## Evidence checked

**Read.** The package. T3.5b-round1.md and T3.5b-expected.md section 11 as far as 11.10. The whole diff of `evaluate.py` since my round 1 (`git diff c83277a6 HEAD`; `llm_client.py` has none). `test_gone_files.py` whole; of `test_second_draw.py` the names only. D-0539, D-0542, D-0544, D-0545. Protocol 10.6 and 12; 7.1 and 10.4 as I read them for round 1. The harness's code on freezes, stale runs and imported runs. The answers page and D-0539 quote the other reviewer's findings of round 1. I did not open that report or the tracker's entry.

**Registered runs of round 2.** Six, one start each by run-operator at 4df48159, clean, exit 0. Logs: 391, 396 and 279 passed. `metrics`: 157 faults caught of 157; 17 runs, 33 episodes, 0 differences; run 7 with 20 of 20 checkpoints, 100 episodes, 0 differences, 4 of 4 faults noticed. Nothing under src, experiments, configs, prompts, tests/runner or tools has changed from 4df48159 to HEAD. `./h check` prints no line that is not PASS.

**Run by me,** unregistered, in a copy of HEAD under scratch `prof-rl-T3.5b-r2` with a new environment from `uv.lock`; simulated stores, the scripted double, no model called:

1. The four test files of days, calls, second draws and gone files, without the two dev/smoke cases, which need git history: 166 passed.
2. My round 1 cases on a model:
   - Power loss in run 2's copy, note `lost:3`: 7 days from file, 23 asked (27 in round 1). With `files=lost`: the same 7 and 23.
   - `--anew`: refused, nothing asked.
   - A second run after one that ended ok: refused, nothing asked.
   - Counts over the chain of three: requests 6, 3, 26; `api_calls` 6, 6, 31; `calls_from_file` 0, 3, 5; `cost_usd` 1.25, 0.625, 3.25. As in round 1, and right.
3. `naive`, `basestock`, `heuristic`, `pto` and `random` as a third run: run 1 has 17 days, run 2's file is lost from day 9 on. All five equal the unbroken episode in every field but `run_id`, in every array, and in the file of the days; `otherwise` is 0.
4. Three attempts deep for a model, which 11.7 says no test has: run 3 lost from day 3, run 2 from day 6, run 1 whole with 9 days. 9 days from file, 21 asked. Right.
5. New ways to a second draw: the two major findings.

## Findings

My blocking finding and both major findings of round 1 are repaired in the code. No blocking finding is left.

- [major] **After a shared freeze is made again, a model's played days are drawn anew, without a note, a refusal or a word in the result.** `Past` drops every run whose freezes have another tree now. That is the harness's rule for stale runs, and it holds for `protocol` and `worlds-gitignore` as for the simulator. I froze each of the two again with other files between two runs of `llm-A`.
  - After a finished episode: exit 0, 30 calls, `note_seq` null, `from_file` empty.
  - After an episode with seven replies on file: the same.
  - With a valid RETRY 10.4 note on file for that broken episode, tried with `protocol`: the same again. The note is passed over in silence.
  - The tests and D-0539 name a stale finished run, with a repair under 10.6 in mind. Nobody names an amendment of the text, and this protocol has been amended often, with another amendment planned. Section 12 has only the runs "affected by the change" made again. 7.1 counts attempts afresh only if 10.6's decision and board review were on file before the first new run. The runner asks neither.
  - Not blocking, because the lab's rule does call such runs stale, a freeze is lifted only with a decision, and the analysis is to list stale runs. But the analysis comes after the model has been paid and a score can be seen.
  - What I ask for: for an arm that calls a model, a stale earlier attempt at the episode refuses the run unless the run was started with a decision that names it. At the least, `result.json` lists the stale attempts and any note that was passed over. And the lead's written word on what an amendment during a campaign does to the episodes of models.
- [major] **The runner has proof that a model's days are missing from a file, and asks for them again.** Three cases, all of which need a wrong note:
  - *A copy cut short at the end of a line.* Run 1 has seven replies, whole. Run 2's copy has three lines, and its `result.json` says `api_calls` 7. The note gives the hash or `ledger` and speaks of no loss. Run 3 plays 3 days and asks 27, days 3 to 6 among them. `not_played` says 0, which is false: the loop stops at "a whole file has all that the ones before it had" and never looks at run 1.
  - *The same with one earlier run:* `api_calls` 7 against three lines; 3 days from file, 27 asked, `not_played` 0.
  - *`files=lost` for a log that is whole and has the ledger's hash:* 30 asked. `not_played` says 8, so here it can at least be seen (the package's weakness 8).
  - 10.4 gives the comparison of `api_calls` with the log to the integrity-auditor before the retry starts, and that is why this is not blocking. But the runner reads all three facts anyway, and a refusal costs only a new note. What I ask for, for models: refuse if `api_calls` is above the number of attempts in a log that no note calls lost, if an earlier usable log has more days than the one that is played, and if `files=lost` is said of a log whose hash is the ledger's.
- [minor] When days come from two files, `first_attempt` names one run only. In my three-deep case it names run 3, though days 3 to 8 are run 1's. A model's log has each call's run; for the other arms nothing says it.
- [minor] The lists 5, 6 and `breaks_t33b.py` have not been run on this code, and run 1d (R-20261229-033345-f2c0e7) had started and not ended when I last looked. A fault that survives there reopens this for me.

**On the brief.** It points to the package and asks me to check against the code. It hints at no verdict.

## Questions

1. Do the repairs of the two major findings go into T4.2e? It changes the same places, and D-0539 lets no official run of a model start before it closes. If they are declined, on what evidence?
2. Which freezes does an episode of a model really rest on? If `protocol` and `worlds-gitignore` stay among them, who checks before each amendment which broken episodes would lose their days?
3. D-0539's bar on official runs of models before T4.2e is enforced by no code. Where will the brief of the first campaign state it?

## Verdict

pass. The acceptance is met: days are kept before they are played, a retry goes on from them, a lost file is made good from an earlier one, and calls and cost are counted right. The five real arms that I replayed come back identical through two broken attempts, so for arms whose answers repeat I put my name to this runner. For arms that call a model I put it with one condition, which D-0539 already carries: none starts officially before T4.2e is closed, and by then both major findings are repaired or answered with evidence. Each needs a changed freeze or a wrong note, and the protocol sets another check behind each; neither is a fault in the ordinary course of a retry. I did not play `ppo` myself and read run 7's result for it. I did not review `official_ppo_t35b.py`, the flush to the drive, policy-as-code, a live model or a sealed world.
