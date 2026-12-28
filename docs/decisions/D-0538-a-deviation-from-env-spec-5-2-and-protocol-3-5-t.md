# D-0538: A deviation from env_spec 5.2 and protocol 3.5: the check on corners fired and the elasticity draws are not narrowed

- Date: 2026-12-28T23:01:45Z
- Actor: lead
- Session: S-0445
- Task: T2.6e
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

T2.6e's check gives 33% corners among the data SKU-worlds, limit 10% (R-20261228-223052-a00cd1). The rule asks for a narrower draw limit and for every world to be written again. The calculations of D-0534 and D-0536 and the advice of prof-or (event 4904) and prof-stats (event 4917) are on file.

## Options considered

(A) follow the rule; (B) keep the limit and the worlds, and record a deviation; (C) reword what a corner is; (D) a finer price grid. docs/review_responses/T2.6e-options.md says what each does

## Decision

(B), in the words of docs/review_responses/T2.6e-deviation.md, sha256 35e1e139bb63964c007d50c5feffc13188989d1bb4a913f25479c07d8f7ed517. That page holds the record that protocol 12 asks for, the paper's text, and two checks fixed now that bear on what the paper may claim. The check's verdict stays 'fired'. The analysis of S13's quantity on the dev pairs also gives the number of pairs left out because D is zero or below (prof-or's wish). It takes effect with Hari's approval and only if no arm has played a world of the study by then.

## Why

Following the rule would leave out about a third of the stated elasticity uncertainty of the 11 SKUs that carry any, to remove a price gain of 0.10% of a store's static profit. The gain leans towards H2, and the paper says so and shows its size. Rewording the check after its result would make a fired check read as a passed one. prof-stats (event 4919) agrees if its changes are in, and they are; prof-or agrees with the final text (the note after it).

## How we would know it was wrong

the calculation of the gain has a fault that makes it several times larger, or an arm turns out to have played a world of the study before the approval; then the draws are taken up again before any arm plays
