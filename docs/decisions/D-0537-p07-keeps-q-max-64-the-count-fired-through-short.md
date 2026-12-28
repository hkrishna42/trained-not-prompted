# D-0537: P07 keeps Q_max = 64: the count fired through short covers that the bound does not cause

- Date: 2026-12-28T22:56:46Z
- Actor: lead
- Session: S-0445
- Task: T2.6b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

P07 asks for a decision before G2 if a share is above 5% unshifted or a cover is below 10 days. The count R-20261228-224022-f85174 says p07_fires, through the cover alone: the smallest cover unshifted is 6.3 days on train and 6.9 on dev worlds. No share is above 5% unshifted, no opening stock is cut, and no SKU-world-seed whose capacity the bound sets has a cover below 10 days. The page T2.6b-expected.md, section 6, said before the run what then may be decided.

## Options considered

(1) keep 64; (2) a larger Q_max within 32 to 128, and all worlds written again; (3) another capacity rule (D_cap, P39)

## Decision

(1). The value stays 64 and no world is changed for it. The board gets the count at G2 with this decision. The paper says beside the demand-up results that at the outermost level the bound touches 5.9% of the expected sales value on train worlds and 4.2% on dev worlds. T2.8 reports, for the SKU-worlds with a cover below 10 days, how often capacity binds and what they lose, so that P39's D_cap is judged on evidence and not here.

## Why

A larger Q_max would change none of the short covers: they come from the other term of the capacity rule, 21 days of the mean demand before the window, where demand in the window is about three times as high. prof-or calls keeping 64 sound (event 4904).

## How we would know it was wrong

T2.8 or the red team finds SKU-worlds in which the bound on an order, and not the shelf, decides the result; or the short covers turn out to drive the naive-to-oracle gap
