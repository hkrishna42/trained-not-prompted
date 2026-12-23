# D-0063: Protocol RQ3 v3: H4 support means 'fell below delta', and needs C2.1's estimate of at least delta; envelope = median over data SKUs; extension keeps existing levels; shelf-life visibility worded per env_spec 11

- Date: 2026-12-23T03:18:05Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0055

## Context

T1.5 r2. prof-stats N-M3: H4 is titled break-even but can be supported in category N (A_J below delta yet positive); condition 1 needs only ppo ahead, so 'fell below delta' can describe an advantage never of practical size; delta is in NS units normalised per level. N-M4: an envelope taken as the maximum over SKUs is set by the worst-identified SKU, and replacing levels with three spread out to it loses resolution near nominal. env_spec T1.6 r2: Q7 (band-edge SKUs), Q8 (a shorter shelf life shows only when a unit reaches its true last day unsold).

## Options considered

N-M3: require C2.1's estimate >= delta, or only print a flag when it is below; add a sentence for supported-and-N. N-M4: median, 80th percentile or maximum over SKUs; replace levels vs keep them and add levels beyond.

## Decision

H4 support means the advantage existed at a practical size, declined, and fell below delta by the outermost level; never 'reached zero'. Condition 1 now also requires Delta-bar(C2.1) >= delta; when C2.1 is supported but below delta, H4 cannot be supported and the paper prints a fixed sentence before the descriptive curves. Categories key on C2.1's classification alone. New fixed sentence for supported-and-N. The paper prints the mean oracle gap in currency at j = 0 and J. Envelope: per-SKU widest of the three ranges, then the median over data-source SKUs (band-edge and wrong-sign SKUs have r = 1); T2.4 also reports the 80th percentile and maximum. Extension keeps existing levels and adds at most three beyond at the same x spacing until the envelope end is covered, and the new outermost becomes J; beyond that the outermost is labelled 'the envelope extends beyond the grid'. Only 3.5's draw-limit widening rescales the whole grid. Shelf-life visibility worded per env_spec 11. Band-edge SKUs noted in the elasticity argument. Everything else in D-0055 stands.

## Why

Requiring a nominal advantage of at least delta makes 'fell below delta' a real decline rather than a re-description of a small advantage. The median describes a typical SKU's uncertainty instead of the worst one's. Keeping levels preserves resolution where a break-even is most likely and keeps the spread rule's anchor fixed.

## How we would know it was wrong

C2.1 turns out positive but below delta, so H4 is untestable (that is reported, not repaired); or the median envelope is narrower than the fixed grid in every family, making the extension rule idle (acceptable).
