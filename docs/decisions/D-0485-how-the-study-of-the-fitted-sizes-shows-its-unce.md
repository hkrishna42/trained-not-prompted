# D-0485: How the study of the fitted sizes shows its uncertainty, and the two sets of very erratic sellers

- Date: 2026-12-28T16:00:05Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0445, point 8, asks for standard errors beside the errors of the fitted sizes, the stockouts of each set, and a set with many true sizes of 0.5 or below, because the five simulated sets have few. The programs are erratic_t24.py and sizes_t24.py in tests/calibration, commit 4b3c7f32. They and this record concern simulated sales only.

## Options considered

(a) Standard errors that treat item-stores as independent. (b) Standard errors clustered by item within a set. (c) A bootstrap over items. For the sets: (d) pool the very erratic ones with the five; (e) show them in rows of their own. For fits made with other fitting code: (f) accept them with a remark; (g) refuse them.

## Decision

(b), (e) and (g). The two sets erratic and erratic-stockouts share one truth, with ln k of mean -1.06 and sd 0.33, mean log level 0 and seed 20270101; the second has the stockouts of recovery-zinb. Their file lies in tests/calibration, outside the frozen folders. They are never pooled with the five. 'Many' sizes of 0.5 or below means 10% or more of a set's item-stores.

## Why

The item-stores of one item share its curve and its elasticity, so (a) would make the errors look more certain than they are. A bootstrap adds code and random numbers and gives no more here. Pooled, the erratic sets would change the figures that describe an ordinary set. A fit by other fitting code says nothing about this one.

## How we would know it was wrong

A standard error by item is far from the spread of the mean error over repeated sets, or the erratic sets turn out to have fewer than 10% of true sizes at 0.5 or below. The program stops on the second.
