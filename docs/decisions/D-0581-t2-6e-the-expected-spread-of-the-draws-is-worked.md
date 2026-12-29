# D-0581: T2.6e: the expected spread of the draws is worked out for one department and held against the found one, with a limit fixed first

- Date: 2026-12-29T16:44:08Z
- Actor: lead
- Session: S-0445
- Task: T2.6e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats' review of T2.6e finds that the calibration report prints the spread of the draws of FOODS_3 over the worlds without the value that step 4 of env_spec 5.2 should give, so the row checks nothing. The integrity-auditor ruled on the figure before anything was computed (event 5232). Nobody has worked it out.

## Options considered

(a) leave the row and say that it does not show whether the draws are right; (b) print the expected figure whatever comes out; (c) the auditor's form: a limit first, the figure only if the check holds, and a failure always said

## Decision

(c), as event 5232 has it. A small registered analysis program outside the freeze works out what step 4 gives, with the truncation and the loadings, for the standard deviation over worlds of the mean log ratio of FOODS_3; it reads no world. The limit: does the found spread lie in the range that holds 95 per cent of such spreads over 36 worlds if the draw is right? prof-stats confirms the limit and its calculation by a note before the run. If yes, the record has the figure to three decimals and the answer; if no, only the answer, the report says that the check failed, and the figure goes to the closed file and the auditor. No number of SKUs stands in code, record, log, page or test, and with fewer than five drawn SKUs the program stops without saying how many. The auditor sees the record before its first commit.

## Why

The draw of the elasticities is what the one drawn part of the worlds rests on, and G2 freezes the worlds. A check that can fail is worth more than a sentence that explains any outcome.

## How we would know it was wrong

prof-stats finds that the limit cannot tell a right draw from one that is too narrow by half, or the auditor finds the count from the figure
