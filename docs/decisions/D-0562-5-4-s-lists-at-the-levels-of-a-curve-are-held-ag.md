# D-0562: 5.4's lists at the levels of a curve are held against the test pairs by pairs and by values; S10's scores by values, and a share that gives a pair away is held back alone

- Date: 2026-12-29T14:46:54Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Finding 1 of the integrity-auditor's second report on T3.7e (event 5073): for items that a shift leaves alone a level of a curve is the test pairs under another name, so a curve that lost a pair gives a small group's gap on that pair. Page T3.7e-expected.md, sections 3 and 8, rows E64 and E66.

## Options considered

(A) By pairs alone, as if no shift moved anything. (B) By values: the same cell where an SKU-pair's gap is the same. (C) Every small row at every level closed. (D) A tolerance on how far an item may move. Tried on five constructed campaigns, unregistered, no result: rows of small groups in both lists open at the shift levels, without any rule / A / B / A and B / C. Section 1's campaign, no pair lost: 20 / 20 / 20 / 20 / 0. The same with a pair lost on the f_S curve: 20 / 12 / 12 / 12 / 0. With a pair lost on the d_L curve: 20 / 8 / 8 / 8 / 0. The auditor's store: 10 / 0 / 0 / 0 / 0. The same with one item that moves a little: 10 / 0 / 8 / 0 / 0. S10's shares by source stay the same under all of them there: 36, 27, 27, 16 and 16.

## Decision

A and B together for the lists. For S10 the scores by values, with the share of the gap asked by A and B after the row itself; if only the share would give something away, the share alone is held back and the row stands.

## Why

B alone leaves the near case open, and D-0437 makes no difference between what follows and what nearly follows. A alone misses items that change or move in one store while no pair is lost. Together they cost nothing where no pair is lost and nothing moved in one store alone. C drops shares that 5.4 asks for at every level. D would let a figure and a threshold decide. In S10 the rows are what the split is for, so the row is kept where only its share is at fault.

## How we would know it was wrong

Somebody finds a small group's value on one store's pairs from the open files of a constructed store; or in the study a curve that lost pairs of one store closes shares that a reader needs and that give nothing away.
