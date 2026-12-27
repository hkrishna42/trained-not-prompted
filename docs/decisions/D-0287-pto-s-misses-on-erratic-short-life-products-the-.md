# D-0287: pto's misses on erratic short-life products: the text stated beside C2.2, and the count that would open D-0278's rule again, both fixed before T2.4's dispersions are read

- Date: 2026-12-25T13:21:17Z
- Actor: lead
- Session: S-0445
- Task: T3.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T3.2 r2 (prof-or, pass) findings M1 and M2. On prof-or's 20 new cases (R-20261225-111700-f8a817, made once) pto missed the bar fixed beforehand on cases 1, 2 and 18, the only three with dispersion 0.5 or less and a life of 5 days or less. The cause is untested. D-0278 forbids a third round of fixes and asks for a stated limit. The weakness leans towards our own hypothesis H2. T2.4 has not started, so no fitted dispersion has been seen, and no train or dev world exists.

## Options considered

(a) state the limit in the author's words and decide after T2.4 whether it matters; (b) prof-or's text and a trigger with numbers fixed now; (c) a third round now, which prof-or rules out as a search and not a repair: the misses go two opposite ways and neither has a tested cause.

## Decision

(b), in prof-or's terms (docs/reviews/task-T3.2__prof-or__r2.md). TEXT beside C2.2, every figure from claims: 'We compared pto with the exact optimum on 20 single-product cases that the reviewer set after its code was final, with the true demand parameters given. It missed the standard fixed beforehand, a mean of at least 0.97 and at least 0.95 of the optimum in every case. The mean over the 19 cases worth stocking was <mean>, but three fell short, at <case 1>, <case 2> and <case 18>. They are the only three with both very erratic demand (dispersion 0.5 or less) and a shelf life of five days or less. We noticed this pattern after the run, and we do not know its cause. On such products, part of any lead of ppo over pto may be the planner's own shortfall and not something that training added. They were <n> of the <N> products in the test worlds. Without them, C2.2's difference is <x> instead of <difference>. This weakness leans towards our claim: it can make a lead look larger, and it cannot explain a tie or a loss.' The figure <x> leaves the class out of both arms' profit and keeps the same denominator D; it is descriptive and decides nothing. The lead-time shift results carry the sentence in part 5 of docs/review_responses/T3.2-round1.md, and the shelf-life shift results carry one like it, because halved lives bring more products into the class. CLASS: true dispersion 0.5 or less and book life of 1 to 5 days; under a zero-inflated family the dispersion is the plain size with the same variance, (1 - pi) / (1/k + pi). COUNT: averaged over the train and dev nominal worlds of T2.6, the class's share of all SKUs and its share of expected sales value at list. TRIGGER: more than 5% of SKUs, or more than 2% of expected sales value. Then D-0278's rule against a third round is argued again, in a new decision that prof-or reviews, before attempt 0's first dev run. It does not order a third round; if one is made, someone other than the author sets new cases. WHO: calibration-analyst or run-operator counts, in a registered run. The arm's author gets the two figures only. D-0278 and D-0285 stand.

## Why

The threshold is worth something only if it is set before the data can be seen. The sales-value share matters because the store gives its shortest lives to its fastest perishables, so a small share of products can be a larger share of money. The numbers are prof-or's judgement: the three misses lost 12% on average, so 2% of value is about 0.25% of store profit. Leaving the class out of C2.2 shows the reader the size of the limit without an estimate of the shortfall.

## How we would know it was wrong

The stats-analyst finds that profit cannot be split by product from the official runs' daily records, so <x> needs new runs; or T2.4's fit makes the class turn on a dispersion it cannot tell from a neighbouring value; or the count is made after attempt 0's first dev run.
