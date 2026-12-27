# D-0270: T3.1 r1: the check of H*'s sales correction on elasticities drawn away from book uses s = 0.5 and w = 0, and can change only a coding fault

- Date: 2026-12-25T02:54:34Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

R-20261225-023730-287b11 compared versions of class H* with every true elasticity equal to the book value the arm corrects sales with, so it does not test that correction. The coordinator asked for the same run on drawn elasticities. env_spec 5.2 step 4 and protocol 3.5 fix how a world draws them: true size = book size times r, ln r normal with sd s_i truncated to (-ln(3)/3, ln(3)/3), so r lies in (0.693, 1.442), with a department loading w_i. s_i and w_i are P28, DATA from T2.4, which has not run.

## Options considered

(1) wait for T2.4; (2) s = 0.5, w = 0, one fresh world draw per seed; (3) r uniform on the log scale up to the limit; (4) every SKU at a limit; (5) shift worlds' x3 scale

## Decision

(2). s = 0.5 is the largest s_i a data SKU may have (5.2 step 2, s_max), and w = 0 is what 5.2 uses when the fit gives no department correlation. Both are ASSUMED. One draw of 50 ratios per seed, ten in all, the same for every variant. Only a coding fault changes the class: no constant, rule or theta is tuned on this run, and profit changes nothing. What it shows of the correction's error becomes a stated limit in the response and in the 4.10 amendment.

## Why

It is the widest spread the documents allow a data SKU, so it errs towards showing the correction's error, not hiding it; it uses the spec's own draw. (3) is nearly the same draw but not the spec's form; (4) is not how worlds are drawn; (5) belongs to the transfer study, whose elasticity shift no arm is told. w moves a department's SKUs together and leaves each SKU's own error distribution alone, so w = 0 costs little for errors per SKU, but it understates how far a whole world can move.

## How we would know it was wrong

T2.4's fitted s_i are mostly above 0.5 (weak SKUs) or its loadings are well above 0; then the per-SKU error here is close to the limit's anyway, but the spread of profit between worlds is understated and the run should be repeated with the fitted values.
