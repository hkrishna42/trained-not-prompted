# D-0336: T2.4a: the fourth recovery set, in which prices seldom move, and the repeat over 200 sets that judges s_i there

- Date: 2026-12-28T02:54:28Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats' first review (major 1): in the three recovery sets every item's own prices carry at least 0.59 of its estimate, so no run had tested s_i, the loading or the label `weak` where the department carries it. The lead asked for a fourth set with its limits committed first, and for a report instead of a tuned rule if s_i is too small there.

## Options considered

(1) What judges s_i: (a) the one set; (b) the set, and the primary fit of its form repeated on 200 sets with their own draws. (2) Promotions: 0.2% to 0.4% of the weeks, or 0 to 0.3%. (3) The spread between items: 0.7, 1.2 or 1.5. (4) Depths: also 30% and 40%, or 10% and 20% only. (5) The limits: from the fit's own errors, or from fits with omega held at its true value. (6) Where the study's script lies: in analysis/calibration, or in tests/calibration.

## Decision

(1b), 0 to 0.3%, 1.5, 10% and 20% only, limits from omega held at its true value, and tests/calibration/seldom_t24a.py. The rule, committed in da8bb41 before the first run: s_i holds there if, over the 200 sets, its 95% interval holds the truth for at least 87% of the items that rest on their department and the root mean square z is at most 1.7. Omega, the departments' elasticities and the agreement of sources have no limit in the one set.

## Why

One set gives three values of omega and some 26 items that rest on their department, too few to tell a right s_i from a wrong one. With the chosen promotions and spread about half of the items rest on their department and some are `weak`. Without deep discounts no true lift reaches the cap of 8, so nothing but s_i is tested. Limits from the fit's own errors would have passed whatever it does. The script gives no number to T2.4, so it does not belong in the folder that is frozen.

## How we would know it was wrong

Another seed of the same form gives another verdict; or M5's prices turn out to move so differently that neither this set nor the first three says anything about them. The set is a hard case on purpose and no guess at M5.
