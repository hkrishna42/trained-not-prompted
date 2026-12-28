<!-- task:T3.3b | reviewer: test-engineer | verdict: revise | 2026-12-28T04:50:03Z | S-0445 -->
## Evidence checked

**What I tested.** A scratch clone holding main 43de6d6, T3.1's branch (c065f84), cf54dfd, the four amendment texts (protocol 5fd9ab90) and this branch at dd24c54. The runner's sha256 is 7526f94f, the same as in the author's runs. The interpreter is the one the package names for this branch, and its storegym equals src/storegym file for file. One Mac, busy with other work, at most two processes. None of my runs is registered and none is a result.

| What I ran | What it gave |
|---|---|
| pytest on test_evaluate.py, test_llm_arm.py and tests/runner | 208 passed in 435.56 s; 38, 132 and 38 tests, as the page says |
| compare_t33b.py against the same merge without this branch | 17 runs, 33 episodes, 0 differences, exit 0 |
| the new tests at the commits that brought them in | 7ceb12e: 15 failed. 63ed2f0, only -k static in test_evaluate.py: 1 failed. 2f0d260, -k world_sha256: 1 failed. So the tests came first |
| pytest analysis/tests/test_records.py | 100 passed, 1 failed: test_the_kit_writes_the_runners_fields, the one that section 2 of the page announces |
| the reverts of section 6, all three rows | each applies without a conflict; I ran no test after them |
| ./h check | no FAIL |

**My own checks,** written from 5.1 and env_spec 14.3 and not from the runner's constants:

1. **Real plays.** The eight arms that have a file (llm.py aside), in each of the harness's five run kinds, on three small worlds (cost shift, order-fee variant, constrained prices) and two seeds: 240 episodes through the runner's own processes. Nothing was wrong.
   - Every record has exactly 5.1's 62 fields. by_sku.jsonl exists for the five arms and for no other, with one line for each record, in the same order, and the 14 identity fields equal.
   - Each SKU's profit equals the one rebuilt from the official trajectory at true costs, and they add up to the episode's profit within 1e-8.
   - static_profit is there only in naive's official lines, equals env_spec 14.3's sum, and is null outside the allowed range.
   - The planners' reports hold what 5.1 names. hindsight_bound is the sum of the report's bounds. world_sha256 is that of the file.
   - Apart from static_profit, a line does not depend on the run's kind.
   - None of the 120 SKU-episodes of the five arms earned more than hindsight's bound at the same position. With the report's SKUs reversed, 56 would, so the check can fail.
2. **Random worlds.** by_sku() against each SKU's profit rebuilt from units, on 600 random worlds and policies: all five shift factors, three variants, both price regimes. No difference.
3. **Killing the runner** (SIGKILL) at the moment a line by SKU lands, 20 times: no record without its line, and 11 lines whose record was not written yet. With the order of writing swapped on purpose, 12 of 20 records had no line.
4. **The record** of each of these eight arms, as dev and as official, holds no list, so no figure by SKU.

**Breaks.** 14 that the author's 20 leave out. For each I ran the tests that read these fields; a search found no other test that does. Three turn a test red: pto added to the arms that write the file, llm-A added, and static_profit's price indexes reversed. Eleven leave every test green (M1 and m1).

**The author's changes to tests.** Every assertion that was removed has one in its place that is as strict or stricter.

**T4.2d.** On its branch (3666716) the body of by_sku() and the line that calls it are the same text.

**The page.** I recomputed the world's sha256 and the digest of the filed run from the filed files. Both are as printed.

**Not done**
- Run 3's command. The guard refused my script because it named the results folder, and I did not try another form.
- Ledger events by number. The guard refused an inline script that read them. I read the notes in the session log, which cuts them short, so I have not seen the whole of 3015, 3210 or 3282.
- The whole test suite; ppo and ppo-ref, which have no arm file; a solver that stops at its time limit.

## Findings

- [blocking] **B1. The comparison from main does not exist yet.** The acceptance asks for it. This is by plan and no fault of the work. It closes when the three runs from main come out as docs/review_responses/T3.3b-expected.md says.

- [major] **M1. No test holds what static_profit and the planners' reports say, only their shape.** The code is right today. But these five breaks leave every test green:
  - static_profit with its SKUs in reverse order;
  - static_profit with every value doubled;
  - the report's SKUs in reverse order;
  - the oracles' report without each value's error;
  - hindsight's report without the solver's status.

  The tests look at the null pattern of the middle SKU of three, and at the number of SKUs in a report. The stand-in's report has the same entry for every SKU, so an order cannot show. 5.4, 8.4 and S13 read these fields by SKU, and 10.4 reads the status. The comparison from main catches both reversals (I ran it on them), but it is made once, and the runner stays open to changes until T4.4. The gap in static_profit is older than this task.
  **What closes it:** tests that go red on these breaks, or a written reason for leaving one out. Two that would do most of it: static_profit against the simulator's record, SKU by SKU, and no SKU's profit above hindsight's bound at the same position.

- [minor] **m1. Smaller conditions of 5.1 without a test.** Each break leaves every test green.
  - Of any kind: the three reference arms write the file in dev and official runs only. The comparison does not see this either (I ran it).
  - No other arm: ppo and ppo-ref write it too, or llm-B and llm-C. The stand-in test for ppo and ppo-ref reads only the record. A test that holds BY_SKU to the five names in 5.1's own sentence would cover all four.
  - The runner's own check that the profits add up is removed.
  - The line of a shifted or variant world names no shift and no variant. The comparison catches this one (I ran it).
  - A language-model arm's record has no world_sha256; test_llm_arm.py leaves the field out. T4.2d's branch adds a test that compares it (read, not run).

- [minor] **m2. The comparison takes its list of arms from the runner that it checks.** With heuristic taken out of BY_SKU, and again with pto added, it reports 0 differences and exits 0. The test suite catches both, so nothing is hidden today. But section 4 of the page says that the script counts this. Give the script a list of its own before the run from main.

- [minor] **m3. The commit after run 3 will be stopped.** Its folder holds a by_sku.jsonl, and scripts/ops/itemcheck.py stops that file name until the run stands in docs/ops/looked_at_runs.txt (its self-check has this case). The page should say so.

## Questions

1. T4.2d's branch changes test_evaluate.py too. Do the tests for M1 go on this branch before the merge, or on that one?
2. Does anything forbid an official run of naive that declares dev or train worlds? I see no refusal in the harness's code (read, not tried). Its lines would hold static_profit for stores that authors tune on, and 10.1's rule speaks of dev runs. This is older than the task, and the move out of episodes.jsonl makes it better.

**The package's questions**
- *Is the acceptance met by the code, apart from the runs?* Yes.
- *Does every arm that 5.1 names write its line, and no other?* Yes, for every arm I could play.
- *Can a record stand without its line?* Not when the process dies. After a power cut it could, because neither file is forced to disk. Such a run has no recorded end, so 10.4 replays it whole.
- *Can a line hold something that an author may not see?* The whole file is what 10.1 keeps from authors. The record, which they may read, holds no figure by SKU.
- *Is there a condition in 5.1 that no test holds?* Yes: M1 and m1.

## Verdict

**revise.** I found nothing wrong in the runner. The code does what 5.1 says for every arm I could play, in every run kind, and I would not hold up the merge for it.

It becomes a pass when:
1. the three runs from main come out as the page says (B1);
2. M1 is answered in writing, with tests that go red on its breaks or with a reason.
