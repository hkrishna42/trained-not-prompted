<!-- task:T3.5c | reviewer: prof-rl | verdict: pass | 2026-12-28T23:45:11Z | S-0445 -->
## Evidence checked

**Read.** The round 2 section of the package; docs/review_responses/T3.5c-round1.md; section 6 of the page with the draft of T3.5's first decision; D-0514; events 4618 and 4636; `git diff 7dc207db HEAD` for pilot.py, run.py, test_ppo_pilot.py, test_ppo_run.py and breaks_t35c.py. I have not opened the other report of this round. The log shows that one is filed.

**Unchanged.** ppo.py, train.py and crosscheck.py have the git IDs of 7dc207db. `git diff b470e2e8 HEAD -- experiments src uv.lock` is empty, so the runs below used the code that is on main now. The expected values were committed at 18:34 and 18:55 UTC, before the first run of this round at 21:04. `./h check` shows nothing but PASS.

**The new runs,** all by run-operator, clean, exit 0:
- Run 1, R-20261228-210431-3db5b3: 218 passed.
- Run 2, R-20261228-211358-846b79: 115 caught, 0 survived, 0 errors, 40 selections passed unchanged.
- Runs 7 and 9, R-20261228-211338-f5c735 and R-20261228-211348-32fa26: I compared each result.json with that of round 1. They are equal once the key side_by_side is renamed, with `E` 38,860,000 and 430,000.
- Run 4 again, R-20261228-231114-beab57: its 20 checkpoints have the hashes and rollouts of R-20261228-171750-ac5d7c. Of the files that it used, only run.py and evaluate.py have changed.

**The code change.** budget now wants the training seeds 0, 1 and 2, each once. Together with the demand that all three went on at one moment, this also refuses a set put together from two measurements that did not overlap. naive or oracle with a pair twice is refused, and so is one run named twice in `same`. No formula of 4.2 or 4.3 has changed. The new tests put a value on the windows of the flatness rule and on what the two clocks measure, which no test held before. The change of run.py acts in official runs only and belongs to T3.5b.

## Findings

No blocking and no major finding. The four below are for T3.5's first decision and its plan. None asks for a change of code here.

**400 rollouts: I agree.** It meets my finding of round 1. By the draft's own figures one minute at half speed then costs 1.3% of `E` and not 5.0%, and the training is long enough to show some of the warming of the computer. 500 would buy 0.3 points more for ten minutes. I would not go below 300.

**The rule on the load: I agree, with one addition,** the first finding. Looks about once a minute, a limit of two cores fixed beforehand, all three made again together, every measurement reported and a stop after three are what I asked for. The load that the limit lets through makes `E` smaller, which leans against ppo.

- [minor] **A gap between looks has no consequence.** The note gives the longest gap, but point 5 lists all reasons for a disturbed measurement and a gap is not among them. If the looks stop for twenty minutes of the training, condition c says nothing about those minutes and the measurement still counts. Add a reason: a gap of more than five minutes between two looks during the training. The number is my proposal; what matters is that one is fixed before the first timed run.
- [minor] **The planning figures come from a loaded computer, and there is now a better one.** Run 4 made again trained in 99.5 s and played its curve in 40.7 s. In round 1, beside a second training and four other runs, it was 137.5 s and 66.2 s. That is 4.1 against 5.7 s for a rollout and 2.0 against 3.3 s for an episode. By hand, `E` could then be nearer 13 or 14 million store-days than 9.6. Give both in step 6, as a range. Three at once may be slower than one.
- [minor] **"Nobody has measured" how much other load slows a training is no longer the whole story.** The same pair shows the same training taking 38% longer in the busier hour. It is one comparison, the load was not recorded, and evaluate.py changed between the two, which can matter for the curve and not for the training. It does show that a count of cores is no assurance, and it is a reason for the rule. Say so in the draft's "Why".
- [minor] **The machine and the list of finished trainings are checked by hand** (D-0514). I accept that, because the host name that the harness records changes with the network. Both checks have a command and a named person. The second decision should quote their output and not only say that they were made.

**What this pass covers.** T3.5c's code as it is on main now. T3.5b will change run.py and evaluate.py once more. Runs 1, 2 and 4 are then made again, as the lead says, before `E` is measured. If run 4's checkpoints or a count of runs 1 and 2 differ, this pass does not cover the result, and I want to see it. One official training at a small size stays a condition of step 1.

Nothing here says that ppo learns on the study's stores.

## Questions

None that has to be answered before this verdict. For T3.5's first decision: from how long a gap between two looks is a measurement disturbed?

## Verdict

pass. The acceptance text is met, as in round 1, and the round closes real gaps: an `E` from fewer than three runs is refused, and tests now hold the windows of the flatness rule and the seconds from which `E` is worked out. The results of round 1 come out unchanged, and the same seed gives the same checkpoints on the code after T3.5b's merge. The two open proposals are sound; the rule on the load needs a limit on the gap between looks before the first timed run.

**Not checked.** I ran no test, planted fault or no-peek test. I did not compare the two pilot.json files byte by byte: the guard refused `cmp`, so that rests on the lead's comparison. It also refused `shasum`, and I used git's IDs, which I had asked for in the same command. I did not review T3.5b's change of evaluate.py, nor look at what else ran beside the new run 4. Files under blobs/ stayed closed. The six core-count and sleep facts of the draft are the lead's and the author's.
