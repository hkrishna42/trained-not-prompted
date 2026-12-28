# D-0530: The extension rule of protocol 8.2 adds lead time +5 and +6 and no other level: 30 shift levels, 360 shift worlds

- Date: 2026-12-28T22:11:05Z
- Actor: lead
- Session: S-0445
- Task: T2.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.6 has written the worlds with the run R-20261228-220945-e7697a (474 worlds, index sha256 e76640b25db67e04bc67e263ae4a884870b09d495b1f854c82ac7aceb58e0e66), and both sets are frozen (events 4859, 4860). Protocol 8.2 asks for the result of its rule as a decision, sealed with the shift worlds before G2. The ends come from the fit R-20261228-151524-51529e and from T2.5's recorded ranges.

## Options considered

None: the rule fixes the result. (1) record what the rule gives; (2) add levels by judgement, which 8.2 does not allow

## Decision

(1). Elasticity, demand level, shelf life and unit cost keep three levels in each direction, lead time has +1 to +6. The outermost level, J in 8.4 and 8.5, is the third in each direction of the four families and +6 for lead time. The labels are those of worlds/index.json, field levels: inside the statistical calibration envelope are s_b.down1 and s_D.down1; inside the assumed range are d_L.up1, f_S.down1 and f_S.up1; d_L.up2 and up3 are beyond it for short SKUs, d_L.up4 to up6 for short and medium SKUs; every other level is beyond.

## Why

In the shift size x the envelope ends at 0.237 up and 0.712 down for elasticity, whose outermost level is 1.099, and at 0.116 up and 0.280 down for demand level, whose outermost level is 0.693, so neither gains a level. Lead time's range ends at +6 days and the grid at +4. The lead worked this out from the fit's public record before the run (event 4852), and the index shows the same. H4's nine family-directions and its alpha are unchanged. 7.1's row-count check reads 30 levels.

## How we would know it was wrong

a level's label in the index differs from the one that 8.2's rules give when a second person works it out from the fit's record
