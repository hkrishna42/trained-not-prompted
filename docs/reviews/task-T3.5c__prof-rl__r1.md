<!-- task:T3.5c | reviewer: prof-rl | verdict: pass | 2026-12-28T18:05:01Z | S-0445 -->
## Evidence checked

**Code and page.** The 11 file IDs in section 3 of docs/review_responses/T3.5c-expected.md equal HEAD (7dc207db). The page was last committed at 15:59 UTC (580f4e02), before run 1 at 16:26. `git diff` shows no change in experiments/ppo, the arm, experiments/tests, evaluate.py, src/storegym, uv.lock or tests/runner between runs 1 and 2 and HEAD. I read ppo.py, run.py, train.py, pilot.py with its change (D-0472), test_ppo_run.py, test_ppo_pilot.py, study_t35c.py, the list of planted faults, D-0263, D-0416 to D-0418, D-0430, D-0471 and D-0472. `./h check` shows no FAIL. The list of official runs is empty.

**The 15 runs.** All ended with exit 0 and are recorded as clean. Starts, ends and commits are as the package says.
- Run 1, R-20261228-162625-bdd6b8: 198 passed.
- Run 2, R-20261228-164131-2786b0: 96 caught, 0 survived, 0 errors, 35 selections passed unchanged.
- Run 3, R-20261228-164111-a84b14: the 11 hashes that the page fixes are the same.
- Run 6, R-20261228-172132-533b0d: 23 files compared, 0 differ, at the study's size of a store on this Mac.
- Runs 4, 5, 8a to 8c and 10 to 12: 20 checkpoints with 20 different sha256 each. The counts are those of the table in section 5, and the store-days and episodes by world add up to the totals.
- The word "profit" is in no file at the top level of runs 4, 5 and 8a to 8c.

**Compared by me, with jq, not taken from the package.**
- The checkpoints of runs 4 and 8a equal those of the rehearsals. The two checkpoints that each pair of 8a to 8c and 10 to 12 shares are equal, and so are the first 30 lines of diagnostics.jsonl for each seed. Seeds 0 and 1 differ from each other, so the comparison can fail.
- In run 10 each of the 100 lines of arm_process.jsonl names the sha256 of its own checkpoint, 20 different ones in all.
- From the episode records of runs 10 to 14, without pilot.py: dev scores 0.82829, 0.82193 and 0.82175, drifts 0.0455, 0.0179 and 0.0439, variance 1.384e-05, clipped share 0.5578. These are run 15's figures (R-20261228-180111-383f08).
- held_input_days is 0 in all 300 episodes. The highest NS of a pair at any checkpoint is 0.931, so nothing is above the oracle.
- `E` by hand for run 8a at 0.15 hours: the budget of 430,000 predicts 537 s, and run 10 took 518 s.

**The new check of the worlds.** I traced where the index gets its families. scripts/worlds.py writes only the 36 and 6 base worlds under train and dev; shifted train worlds (8.8) are made later by other tasks and are not in the index. So neither the command of step 5 nor the check lets a shifted world in.

## Findings

**The three majors of event 4297 are closed.**
- M1: the measurement rule is a draft with my conditions A and B, and budget stops on timed runs that did not overlap.
- M2: D-0471 withdraws the sentence.
- M3: budget and read compare worlds by sha256 with the index and want the seeds 1000 to 1004. Ten planted faults hold M1 and M3.
The four minors are answered too.

**The six readings.** I sign all six. Readings 1 and 3 hold with the draft of section 6. Reading 4 holds with D-0471, also at the 0.558 of run 15: the share by seed is 0.46 to 0.69, it does not grow over training, and it is 0.2% of the input-days of on_hand/capacity. On constructed stores it is no reason to change attempt 0.

**The numbers of the measurement rule.** I accept one minute, 60 seconds and three measurements. I accept two cores subject to the first two findings below. Those two belong in T3.5's first decision, which I will check when it is drafted for filing; they are not faults of T3.5c's code.

- [minor] **The load is looked at too rarely where it matters most.** Training speed sets nearly all of `E`, and by runs 4 and 5 (5.7 s a rollout) 100 rollouts are under ten minutes of training. The rule looks when that phase starts and when it ends. A disturbance between the two goes unseen unless it is a registered run. Add looks during the training, one a minute for example; the lead did about that for runs 10 to 12.
- [minor] **"The trainings not at all" is not shown.** The draft says that two cores of other load leave the trainings as fast as before. That holds only if this Mac has enough fast cores for the three trainings and the other load together. I could not read the number of fast and slow cores. State it in the decision, or drop the claim and the "under 2%".
- [minor] **The straight line is long.** By hand from runs 4 and 5, `E` would be near 9.6 million store-days, about 47 times the 204,800 of the timed run. In the small case the short run was 6% slower per rollout than the long one (1.51 against 1.42 s), which errs towards a smaller `E`. A longer timed training, 300 to 500 rollouts, costs about 20 to 40 minutes once and also gives more looks at the load.
- [minor] **The planning times in step 6 are out of date.** They are 10 s a rollout and 6 s an episode, from runs under nice. Runs 4 and 5 give 5.7 and 3.3 s, beside four other runs.
- [minor] **Step 3 of section 6 still describes the clip by the rehearsal.** There one field carried all the clipping, on 43% of the days. In run 15 it is 56%, and spoiled_hist/capacity is clipped too. Quote run 15, which can be cited.
- [minor] **An official training run has been made only in a test.** The branch that writes the 600 trajectories ran in test_ppo_run.py and in no run from main, and T3.5b will change it. T3.5b's evidence should include one official-mode training at a small size before the pilot, which runs once.
- [minor] **Three dev scores say little about the training noise.** The variance is 1.4e-05 here and was 0.034 in the rehearsal at a quarter of the budget. The rule is the protocol's and stands. T3.5's report should print the three scores beside the noise term.

Nothing here is evidence that ppo learns on the study's stores. Two of the three small curves were still rising, and the page rightly calls none converged.

## Questions

None that has to be answered before this verdict. For T3.5's first decision:
1. How many fast cores does this Mac have, and do three trainings with two cores of other load fit on them?
2. How many rollouts does the timed run train, and how often is the load looked at while it trains?

## Verdict

pass. The acceptance text is met point by point. The arm plays the file it is given and each record names it. One command trains one seed and leaves everything that 4.3, 5.1 and 7.1 ask for. The budget, the flatness reading, the doubling and the noise term follow the protocol, and my own calculation from the raw records gives the same figures. The held list is compared with T2.6's form in both directions. Two trainings with one seed are the same byte for byte. train.py is the file that passed T3.4's cross-check. The expected values were on record before the runs. My three majors are closed, two by decision and draft and one in code with planted faults. What remains concerns how `E` will be measured, which T3.5 decides.

**Not checked.** I ran no test, no planted fault and no no-peek test; T3.4's stands for the unchanged train.py. Files under blobs/ stayed closed, so the training episodes were not compared with the counts, and the search for scores did not cover blobs/. I did not read test_train_seed.py or D-0095. The looks at the computer's load are the lead's word. The guard refused one command, sysctl, for the number of cores, and I left it.
