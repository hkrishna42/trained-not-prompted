<!-- task:T3.5c | reviewer: test-engineer | verdict: pass | 2026-12-28T23:43:22Z | S-0445 -->
## Evidence checked

Reviewed at main 57b6c76624268e2dd06f3b54d8a4d249b1f2a116, against my round 1 (event 4629). Read: the package's round 2 section, `T3.5c-round1.md`, the second-round parts of the page, steps 7 and 10 of its section 6, its section 7 on T3.5b and point 8 of its section 8, D-0514 and note 4636, and the whole diff since 7dc207db of pilot.py, run.py, breaks_t35c.py, test_ppo_run.py and test_ppo_pilot.py. ppo.py, crosscheck.py and train.py have the git IDs of round 1.

The five runs of the table: `./h run show` gives exit 0 and not dirty for each. The code, the six test files and breaks_t35c.py at their three commits (b470e2e8, d60d6b4e, a2a53151) do not differ from HEAD.

- Run 1, R-20261228-210431-3db5b3: 218 passed, as the page expected.
- Run 2, R-20261228-211358-846b79: 115 faults, 115 caught, 0 survived, 0 errors, 40 selections, as expected. The sha256 of its six files are today's. The faults for my two blocking findings are caught by the tests written for them.
- Runs 7 and 9, R-20261228-211338-f5c735 and R-20261228-211348-32fa26: the page's four comparisons print no difference. `E` is 38,860,000 and 430,000.
- Run 4 again, R-20261228-231114-beab57: the page's command finds no difference to the 20 checkpoints of R-20261228-171750-ac5d7c. All 20 have their own hash.

My own runs, in two scratch clones of HEAD, with a storegym that is the same as src/storegym. They are scratch runs and not citable.

- test_ppo_pilot.py: 86 passed. test_ppo_run.py without its three slow tests: 35 passed.
- The 19 faults of round 1, of which 15 survived then: all 19 are caught.
- Ten new faults, none of them in breaks_t35c.py: nine caught, one survived. Caught: both windows of the flatness rule one point too wide, and the earlier one shifted by one; the training clock started before the looks at the installed storegym; the curve clock stopped after the last hashes; five more episodes at a time than asked; `budget` with one run named three times when only membership of the seeds is asked; a pair twice looked for in `naive` alone; `never_varied` of checkpoint 19. Survived: the first minor below.
- The faults in run.py ran against 35 of the 38 tests of test_ppo_run.py, those in pilot.py and crosscheck.py against all of test_ppo_pilot.py. The three faults in flatness() that survived in round 1 were set to run with test_ppo.py behind it, and test_ppo_pilot.py caught them first.
- `./h check`: no FAIL.

Finding by finding:

- Blocking 1, what the seconds measure: settled. The test has a clock that only the training, the episodes and the looks at storegym move, and asks for 700 and 80. Five faults in the two clocks turn it red.
- Blocking 2, the windows of the flatness rule: settled. One point of 0.7 at 10, 11, 15, 16 and 20, with values that I get by hand too. Six faults in the windows and the mean are caught.
- Major 1, `budget` with fewer runs: settled in the code (D-0514). One, two, one named three times, three of one seed, and a fourth are refused.
- Major 2, a pair missing at all checkpoints: settled by a case.
- Major 3, the last checkpoint's `never_varied`: settled by the fixture.
- The seven minors: six have a case or new code. The one on the limits is answered in point 8 of section 8, which says which way each error leans.
- Questions 1 and 2: step 10 names both checks, their commands and the lead. Question 3: runs 1, 2 and 4 were made again after T3.5b's merge.

No test was loosened. The two assertions that were replaced (seconds above 0; the name of the changed file) gave way to stricter ones.

## Findings

- [minor] experiments/ppo/pilot.py:78, experiments/tests/test_ppo_pilot.py, `test_a_measurement_is_three_timed_runs_with_the_seeds_0_1_and_2`. A `budget` that takes any three different seeds passes all 86 tests, because no case has another seed than 0, 1 or 2. The unchanged code refuses it. A case with the seeds 0, 1 and 3 would hold it.
- [minor] docs/review_responses/T3.5c-expected.md, section 3. The table still gives run.py as f7afa44d and evaluate.py as b22a18ec, and says that all its IDs but two hold. On main they are a5da0619 and 6d18dd19 since T3.5b. Section 7 says that the page has to be brought up to it. As run.py will change once more, the table should be set right then, before anybody checks IDs for the timed runs of T3.5.

## Questions

1. run.py changes once more with T3.5b. `test_the_training_and_the_curve_are_timed_apart` and `test_as_many_episodes_play_at_a_time_as_the_configuration_says` hold what `E` rests on. Will runs 1, 2 and 4 be made again after that change too, before `E` is measured?

## Verdict

pass. Both blocking findings and all three majors are settled in the code or by tests that I saw fail without the rule, and the acceptance is met for ppo.py, pilot.py and the training command as it stands at this commit. This is no verdict on T3.5b's changes in run.py and evaluate.py, nor on 400 rollouts and the rule on the load, which T3.5's first decision has to settle.

Not checked: the three slow tests of test_ppo_run.py, test_train_seed.py, test_compiled.py, test_ppo.py and the runner's arm test were not run by me in this round, and I rely on run 1 for them. `read` on the real files after the change of scale() was not made from main. By reading, the change only adds a stop. The author's branch run R-20261228-184222-df6cb3, which cannot be cited, is said to give the same result, and I did not compare it. The curves of run 15 I still have not worked out a second time.
