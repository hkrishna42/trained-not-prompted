# D-0519: T2.9c, two additions of the lead to U25: after a late raise the abstract also names a model that is ahead on all pairs played where H1's test does not distinguish it, and a directional title needs H1's test on at least six pairs for every model on the list

- Date: 2026-12-28T19:17:48Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Both gaps were named and left open in docs/review_responses/T2.9c-round3.md (commit 7efc1288). Neither reviewer has asked for a rule on them. The lead has ruled that both go in, because both lean towards our own arm. No world of the study exists, no arm has a score and no model has been called.

## Options considered

For the abstract: (a) add 13.2's sentence on the secondary comparison for a model that is not distinguished, if the 95% interval on all pairs played lies wholly on its side; (b) leave that finding to the results. For the title: (c) the clause names six pairs; (d) it points to 7.2's rule without a number; (e) any test counts as made, also one that could not reject.

## Decision

(a) and (c). 13.2: after a late raise of the cap the same sentence is added for each model that is not distinguished, if the interval of the secondary comparison on all pairs played lies wholly on the model's side. 13.4: the test of H1 was made against every model on 7.5's list with at least six pairs left for each (7.2).

## Why

(b) is prof-stats' fourth finding of round 3 in its next case: a finding against us would leave the abstract because the test was held to fewer pairs after a decision made with scores known. (e) treats five pairs other than none, although neither can answer. (c) is right because the number does not depend on the case: 7.2's smallest p-value is 1/2^n, which is 1/32 at five pairs and 1/64 at six; H1 tests each model at 0.025, in both directions, whether the list has two models or three. It goes beside D-0517, whose choices stay true. Leans: against our own claim, both of them. It is his because it touches what the paper says of H1 and the title.

## How we would know it was wrong

H1's level for one model or the test of 7.2 changes, so that six is no longer the first number at which it can reject; or a directional title stands although a model on the list was tested on fewer than six pairs.
