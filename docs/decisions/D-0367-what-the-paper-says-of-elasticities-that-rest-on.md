# D-0367: What the paper says of elasticities that rest on their department, and what it leaves out for groups of one to four SKUs

- Date: 2026-12-28T05:44:09Z
- Actor: lead
- Session: S-0445
- Task: T2.9b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.4a's fourth simulated set has prices that seldom move. The criterion was committed before the first run (D-0336). Over 200 such sets the 95% interval holds the truth for 82.5% of the items whose estimate rests mainly on their department, with a root mean square z of 2.59, against at least 87% and at most 1.7 (run R-20261228-022355-b90a78, scratch, simulated; T2.4's report takes its figures from the run made again from main). So the standard error is probably too small there. prof-stats ruled in event 3188. The exact text is X9 in docs/review_responses/T2.9b-amendment-draft.md at 1920f860bf6223ddd69ebf8650c2b692ba2a0a7a, and it has passed prof-stats and the integrity-auditor (events 3258 and 3256; prof-or's 3259 for the store's side). Hari's approval is ledger event 3466. No M5 sales or price value has been read. T2.9b's acceptance says that its text holds up neither T2.4 nor the signing of the earlier texts.

## Options considered

(a) Another rule for the standard error, for instance with the error of omega in it. (b) More simulated sets until one passes. (c) The rule stays, and fixed sentences in the paper say where the standard error is probably too small, with the number of such SKUs. (d) Leave the text as it is.

## Decision

(c), word for word as in the draft, with D-0329 for groups of one to four SKUs. X9 is in force before T2.4 reads M5, so T2.4 waits for T2.9b's text. This changes that part of T2.9b's acceptance.

## Why

A rule chosen after one hard set would be untested (a), and looking for a set that passes is no test (b). Under (d) env_spec 5.2 would say more about these SKUs than the data support, and a caveat added after the read of M5 is a deviation. The sentences make our calibration look weaker, so they lean against us.

## How we would know it was wrong

A later check with known truth shows the standard error right for SKUs that rest on their department; or a number that D-0329 keeps closed can be worked out from what the sentences print.
