# D-0273: T3.1 r2: D-0261's condition on erratic demand is restored beside D-0268, with a fixed check of the Poisson count before attempt 0 plays a dev world

- Date: 2026-12-25T03:14:45Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T3.1 r2 M2. D-0261 named a way to be wrong that D-0268 did not carry: if fitted dispersion sizes are well under 1, a Poisson count breaks even too low for short lives, so class H* would buy perishables at a loss, and it would read sold-out days lower than now. Every run so far assumes size 2. No fitted size exists: T2.4 has not run. The arithmetic run R-20261225-031346-bf7202 (assumed rates, lives and cases of the smoke configuration, 15 perishables a class, one size for every SKU, no episode) gives the share of SKUs the arm would order at their true rate although no allowed price pays for a case under the true count, and the median long-run reading of the true rate at 1 a day or more on a shelf that sells out on at most 20% of days. Short: size 0.25, 13.3% and 0.54; 0.5, 6.7% and 0.75; 1, 6.7% and 0.86; 2, 0% and 0.91; 5, 0% and 0.97. Medium: 6.7% (one SKU at x = 0.5647, on the break-even) at every size, and 0.54, 0.72, 0.84, 0.92, 0.97. The worst SKU in the gap loses 36 an episode at size 0.5 and 74 at 0.25.

## Options considered

(1) State the risk as a limit with no check. (2) prof-or's check alone: a limit on the share of SKUs between the two break-evens. (3) That share, and a second limit on what a sold-out day reads. (4) Change the count now to a negative binomial with a class constant or an estimated size, before any fitted size is known.

## Decision

(3). WHEN: after T2.4, as soon as T2.6's train and dev nominal worlds exist, and before attempt 0 plays a dev world; a registered run of experiments/tests/dispersion_t31.py on those worlds. It plays no episode and computes no score. WHO: calibration-analyst or run-operator, not H*'s tuning author, because it reads true parameters (4.8); the author receives only the two shares, the two medians and the yes or no. WHAT: for each perishable class, pooled over those worlds, (i) the share of SKUs in the gap: the arm's own rule orders the SKU at its true rate, and no allowed index pays for a case at the SKU's fitted size and zero share, with its own margin, life and case; this is prof-or's band of x, taken per SKU, at the book elasticity in both counts so that only the count differs; (ii) the median long-run reading as above. TRIGGER: in either class, a share above 10%, or a median reading below 0.80. IF IT FIRES: a new decision before attempt 0 plays a dev world, reviewed by prof-or, that weighs keeping the count with the measured figures as a limit, a class constant size, and a size estimated from the SKUs' own stocked days as pto does. No world's true or fitted value may enter the arm. IF IT DOES NOT: the count stays, and the four figures are written beside the class's limits in 4.10. The decision that records the merged arm's hash cites this one. D-0268 stands unchanged.

## Why

10%: it is the limit I set before the first run for the opposite error, paying SKUs dropped (T3.1-round1.md section 1, rule 2), so the case rule may not err more by buying than by dropping. In a class of 15 SKUs it is the first count that is not one SKU sitting on the break-even. It was committed (babe291) before the script had produced any share. 0.80: the share alone would not fire at size 0.5, the very case prof-or raised, because the band is narrow and few SKUs fall in it, while the reading has already dropped. The version of the class that prof-or and I both took as starved read 0.616 and the accepted one 0.921 on the second comparison; 0.80 lies between them, nearer the accepted one, and is crossed between sizes 0.5 and 1, where D-0261's words 'well under 1' begin. Disclosure: this second limit was set (37026dc) after I had seen the arithmetic at assumed sizes (R-20261225-031254-c9f1ac), though before any fitted value exists. Not (4): the size would be a guess now, and the arm has no evidence for one.

## How we would know it was wrong

Neither limit fires and the pilot (T3.3a) still shows short-life write-offs concentrated in SKUs with x under about 1, or short-life stockout days well above the 21% of the development configuration. Or a class has fewer than 20 SKUs in those worlds, so that one or two SKUs decide the share: then the count of SKUs is reported and prof-or rules. Or fitted sizes differ so much between SKUs that a median hides a third of them reading under 0.80: the share under 0.80 is to be reported beside the median.
