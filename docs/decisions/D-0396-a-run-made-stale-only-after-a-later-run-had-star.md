# D-0396: A run made stale only after a later run had started still counts as a look at that later run, and the mark says so

- Date: 2026-12-28T09:13:43Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0391 says 'A run that is stale by 10.6 is no look'. prof-stats found the hole in that sentence (event 3760, on D42): someone could train or play a second time, see both, and then file a decision that makes the first run stale, and the second look would lose its mark. That leans towards us. This decision takes the place of that one sentence of D-0391; the rest of D-0391 stands.

## Options considered

(a) A stale run is never a look, as D-0391 has it. (b) It always is one: then every run after a repair under 10.6 would stand in the paper as a second look, which is false. (c) It is no look for a run that started after its decision, and it stays one for a run that had started before.

## Decision

(c), as ruled in event 3760. The mark reads '<run> completed first', with 'and was made stale only afterwards (<decision>)' where that holds, in the column second_look of the training runs and in the table of official runs that are no input. It holds for training runs, for episodes on development worlds and, beyond the ruling's words, for the inputs of 7.8's run (records.dev_records), which now also refuses a stale input. A second run that is stale itself keeps its mark. An arm that is left without episodes, because each was a second look, stops the run. A retry after a signal prints the signal's number, from the exit code or the last line of the log.

## Why

7.1 closes the same hole for the test worlds: attempts are counted afresh only if the decision was on file before the new run started. records.is_a_look asks that one question for all three places, on the clocks of 7.1 for a run from another machine. 7.8's run had both faults: it would have refused new runs after a repair as second looks, and would have accepted a stale input without a word.

## How we would know it was wrong

a run that started after the decision on its predecessor carries a mark, or one that had started before carries none. Both orders have a case in analysis/tests/test_runs.py, for training runs and for development episodes.
