# D-0558: T2.10 reads the recorded sales once more, for the five comparisons of the frozen realism program and nothing else

- Date: 2026-12-29T14:30:43Z
- Actor: lead
- Session: S-0445
- Task: T2.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The recorded M5 sales are not read again before a decision names what is computed. T2.10's program and definitions are T2.10a's (docs/review_responses/T2.10a-definitions.md), written before any sale was read and frozen as realism; the fit it uses is R-20261228-151524-51529e, the count of its error rates R-20261228-121759-274aa8, the worlds those of R-20261228-220945-e7697a. Hari approved the worlds as they are (event 5098) and that results pooled over at least ten items may be public (event 4742).

## Options considered

(a) one run of the frozen program as docs/ops/merge_day/brief_T2.10.md, section 2, has it; (b) add comparisons that the definitions do not have; (c) leave the report out

## Decision

(a): one run, of kind analysis, by run-operator from main. It computes the five comparisons of the definitions, section 2: daily sales, zero days, weekday pattern, price response and high days, and nothing else is worked out from the sales. The integrity-auditor looks at environment and checkout before and after. If the run stops with an error, the task is blocked with the error and nothing is started a second time without a new decision.

## Why

The definitions were fixed before anybody had seen a sale, so the report cannot be fitted to its result. A second start after an error would be a second look.

## How we would know it was wrong

the run's record names another tree of the frozen program, or a figure of the report is not in the definitions
