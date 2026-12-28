# D-0399: S10 to S14 in the copy for a first closing note, and which of their figures are claims

- Date: 2026-12-28T09:21:07Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Two points that came up when T3.7d's part and T3.7e's ran in one program (analysis/confirm.py). (1) 10.3 has the outcomes under a block's first closing note printed beside those under its last. That copy runs every module again on the records as they stood then. A refusal of analysis/products.py there took the whole copy away, the outcomes of H1 and H2 included. (2) 13.2 lets a number into the paper only as a claim of a run, and ./h check fails one that somebody types. Percentages and other figures in this part's sentences stood in no table and had no key.

## Options considered

(1) (a) A refusal takes the whole copy away, as it was. (b) It takes this part alone away, and the copy's table of what waits has the reason. (c) As (b), but an item above its bound passes there if a decision has made its run stale since, as T3.7d's D44 has it for a whole episode; confirm.py would have to hand this part the later configuration. (2) (d) Each figure of an open sentence is a claim, as the sentence prints it. (e) Each sentence is one claim as a whole, as T3.7d's D45 has it for the sentences of H1 to H5. (f) None.

## Decision

(1) (b). In the run itself the same refusal ends the program, as before. (2) (d), under keys that begin with 'sentences.'. A row or sentence that still says that a model arm's fallback days are not counted again gives no claim (event 3760, D43).

## Why

(1) 10.3 asks for the outcomes of the tests, and S10 to S14 decide none. (c) would show more, but the case is rare and needs another change in a file that is not this task's. (2) 13.2 speaks of the fields of a sentence that are filled from claims, and these sentences are the text's own with fields. A figure that is held back gives no key either way.

## How we would know it was wrong

prof-stats asks for S10 to S14 under the first note where an item was repaired since (row E47 of docs/review_responses/T3.7e-expected.md), or the paper's author cannot build a sentence from its fields without mixing them up; then each sentence gets one more key, as a whole.
