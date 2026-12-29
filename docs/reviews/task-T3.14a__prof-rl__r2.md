<!-- task:T3.14a | reviewer: prof-rl | verdict: revise | 2026-12-29T18:13:41Z | S-0445 -->
Round 2. I read the package, docs/review_responses/T3.14a-round1.md, the page T3.14a-expected.md, D-0576, D-0598, the notes on T3.14 (events 5106, 5320), all of analysis/learning_curves.py, parts of its tests, and protocol 4.3, 4.5, 5.4, 7.1 and 10.6. The task's tracker entry and prof-stats' report of this round stayed closed. Every figure below comes from constructed ledgers and is no result.

## Evidence checked
- **Runs from main.** R-20261229-180024-1f23e2: 118 passed, exit 0. R-20261229-180053-217936: `breaks` 97, `caught` 97, `red_without_a_break` 0, `not_caught` empty. Both at 5b92e4d7, not dirty. `git diff --stat 5b92e4d7 HEAD` names no file under analysis/, experiments/ or src/ (only files of tests/redteam in the part I printed).
- **My own copy** (`git archive HEAD`, scratch folder prof-rl-T3.14a-r2): the author's tests, 118 passed.
- **`./h check`:** no FAIL; one WARN, on C4, waived by the integrity-auditor.
- **The ledger today:** no `ppo` run start with a seed from 100 to 109, among 29 `ppo` starts.
- **Order in git:** page 6a1fd38c, red tests e2dde9f6, code 66e8e0b3; for D-0598 page 23aba7bb, red tests 0e388b42, code 6a00ecb7. As stated.
- **Round 1's probes again:**
  - A (another decision with a gap five times larger): 10 rising, as it should be. Closed.
  - I (superseded decision): stops. Closed.
  - B, run named under `stale`: stops. B, run called stale only in a decision: "converged" without a word; section 9 gives this to a person.
  - H (oracle repaired after the trainings): stops and names D-0576.
  - E (ten curves that collapse before point 11): "converged", with `highest_point` 9.000 beside it.
- **New probes on D-0598:**
  - J: a line is filed; a training of seed 100 of kind `dev` ends ok and shows a rising curve; a second decision supersedes the line and names an oracle with a gap five times larger; then the ten official trainings run, all rising by 0.04. The program says 0 rising, 10 flat, "PPO converged". The same with kind `smoke`. The only trace is `starts` = 2 for seed 100 and the line that D-0002 replaced D-0001 "before the first official training".
  - J0: the same, with the dev run before any line. Also "converged".
  - K (an official failed run of `pilot-v1` with seed 100, then a correction): stops. M (a failed run made elsewhere whose ID is earlier than the correction, imported after it): stops. N (two lines): stops. L (a chain of three lines before the first training): reads the last, prints both replacements. P (a seed trained again): stops.
- **What closes J.** In memory in my copy I let `in_force()` use all of `final_trainings(runs)` and not only the official ones. J dev, J smoke and J0 then stop, and the author's 118 tests still pass. So no present test tells the two apart.
- **`--check-line`:** Q, a configuration whose `curve_worlds` hold one of the two dev worlds and whose `curve_seeds` hold one seed: "the line holds". S, a `hindsight` anchor without any `hindsight_bound`: "the line holds"; in the analysis one such pair ends in a TypeError.
- **Not checked:** the 97 planted faults were not run again by me; the lead's 1758 tests are not registered and I did not repeat them; no file under blobs/ or worlds/ was opened.

## Findings
- [blocking] **A choice made after a curve of a final seed exists can still turn "rising" into "converged" (probe J), and D-0598 opened it for a line already filed.** Only official trainings close the time for a correction (`in_force()`, the filter on `kind`). Under D-0576 a second line stopped the program. The author lists the weakness and the note of event 5320 forbids such runs, but this is the fault of round 1 by another door: the program has the run in its hands, counts it as a start, and then prints that the line was replaced before the first official training. A training with a final seed shows the same curve whatever its kind is called. Resolution: a training of a final seed of any kind closes the time, for the first line as for a correction (J0); one constructed case for each, and a planted fault that puts the filter back. D-0598's text and the page's sections 4a and 9 have to say so. It costs nothing today, since no such run exists.
- [major] **D-0576's rule does not reach every case that 4.5 and 10.6 foresee.** (a) Case 2 lets the new line differ "in the run of that anchor alone"; 4.5 has every reference arm that the fault touches made again, and a fault in code that `naive` and `oracle` share touches both. (b) Under 10.6, and under 4.5 where PPO's tuning decisions come out differently, PPO's loop restarts and may keep another configuration; a repair of the simulator may also change the index. Case 1 lets the files differ by the commit alone, and case 2 lets the line differ in an anchor alone, so neither allows a new `config` or `index`. The program stops in all of these, so no wrong sentence comes out. But the rule would have to be written after the curves exist, which D-0576 was made to avoid. Extend it now, in a decision: a new line may differ in exactly the fields that the decision under 10.6 or 4.5 shows to be touched, and in no other.
- [minor] `--check-line` does not compare the configuration's `train_worlds`, `curve_worlds` and `curve_seeds` with the index (probe Q). `on_the_studys_worlds()` does, but only after ten trainings have been paid for, and no reading of them would then be possible. The check has both files in hand.
- [minor] A `hindsight` anchor without its proven bound passes `--check-line` and later ends in a TypeError that names no run and no pair (probe S).
- [minor] A run called stale only in a decision still gives the sentence without a word. Section 9 answers my round 1 finding in writing, and I accept a person there. The review of the analysis run has to show the output of that search for each input.
- [minor] The table with `highest_point` has to be printed wherever the "converged" sentence is, or a reader cannot see a collapse before point 11. A line for T3.14 is enough.

**The package's questions.**
1. *The two sentences:* I sign both, word for word, and the fallback's words. They match 4.3's limits and 5.4's condition, and claim no more than flatness.
2. *Can a later choice still change what the program says?* Yes, by probe J, and by leaving a stale run unnamed, which a person checks.
3. *D-0598:* it opens a choice that D-0576 had closed. With the blocking finding repaired I accept the correction: what is filed before any curve of a final seed exists cannot follow from one.
4. *D-0576's three cases:* case 1 is right, with 7.1's demand that the decision shows which seeds are affected, so that nobody picks them by their curves. Case 3 is right. Case 2 is too narrow (the major finding).
5. *What counts as a start:* every `ppo` training with the seed, of any kind and however it ended. That is right, and the same definition should close the time for the line.
6. *A missing dev pair:* I accept that `--check-line` refuses it. If the reviewers want such an anchor, the decision on `train-v1` has to say so, because event 5320 lets no training start before the check has passed.

## Questions
1. Is there a legitimate training of `ppo` with a seed from 100 to 109 that is not official and precedes the line? If not, why should the filter on the kind stay?
2. Which fields of the line may change after a repair under 10.6 that restarts PPO's tuning, and after a fault that touches both anchors?

## Verdict
revise. The blocking finding of round 1 is repaired for the cases I gave: the program finds its decision by itself, and the configuration can only stop it. The tests and planted faults support that, and both sentences can stand. But the correction allowed by D-0598 lets a line be changed after a curve of a final seed has been seen, and ten rising curves then read "PPO converged". A note that forbids the run is not enough where the program already sees it. I pass when a training of any kind closes the time, with its tests and planted fault, and the major finding is answered in a decision, both before the first run of `train-v1`.
