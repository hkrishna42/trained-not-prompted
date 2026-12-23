# D-0039: Protocol RQ3: graded shift grid (3 levels per side, lead time +1 to +4), widen-only extension rule, break-even categories B/N/R/U/M with fixed sentences, train worlds narrower than the innermost shift, shifts include the prehistory (adopts D-0032 option c)

- Date: 2026-12-23T02:30:22Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Lead's brief: fix the shift range and grid in advance; 'no break-even in range' reportable with fixed wording; include a reverse crossing (prof-advisor T1.2 r2). related_work sec. 5 item 4: the nearest precedent (Verma 2612.00913 Sec. 6.6) found no break-even at elasticity x0.5-x1.5 and demand +-20%. env_spec sec. 11-12: book values observed, shifts move true values from the prehistory on (D-0032 c); demand level, lead time and shelf life are inferable from the store's own history at day 0, cost never, elasticity only after a price change; spoilage is deterministic, so that family is a shelf-life divisor.

## Options considered

Range: (a) v0's 2-5 levels near nominal; (b) a fixed graded grid now, widened only if T2.4/T2.5 uncertainty exceeds it; (c) set the range from T2.4 alone after calibration. Shift timing: D-0032 (c) prehistory shifted, or (b) shift at day 0 so that no shift is visible at day 0. Train spread: unrestricted draws, or draws truncated inside the innermost shift level.

## Decision

(b): elasticity scale 3^(j/3), demand level 2^(j/3), shelf-life divisor 2^(j/3), unit cost (10/7)^(j/3), j=-3..3, lead time +1..+4 days (no down direction); 28 levels on the 12 test worlds; nine family-directions in H4. Categories B (break-even), N (none in range), R (reverse crossing), U (no advantage at zero shift), M (non-monotone), located by point-estimate interpolation with bootstrap intervals. D-0032 (c) adopted; option (b) not needed. Parameter draws of every world truncated inside the innermost shift levels; each shift level labelled inside or beyond the calibration's stated uncertainty and inside or outside the train-world spread. ppo-ref retrained at the outermost level of each family-direction, seeds 200-202.

## Why

(a) repeats the precedent's range, where no break-even is the likely result; (c) lets the range be chosen once the fits are seen. Log-symmetric graded levels let a crossing be located between levels; the elasticity range crosses unit elasticity for every SKU with 1/3<=|beta|<=3, and unit cost x1.43 puts cost above list price at the spec's default Foods margin, so the best policy changes inside the range. Option (c) of D-0032 models a real store whose own history reflects its true values; the families it leaves invisible at day 0 (elasticity, cost) are exactly the price-response and cost errors trace replay cannot supply. Truncating draws keeps RQ3 a transfer test, not an interpolation test.

## How we would know it was wrong

T6.4 finds a family whose extreme levels change neither the oracle's prices nor its orders; or T2.4's intervals exceed the grid so far that the extension rule dominates; or truncating draws visibly understates calibration uncertainty in the realism report (T2.10).
