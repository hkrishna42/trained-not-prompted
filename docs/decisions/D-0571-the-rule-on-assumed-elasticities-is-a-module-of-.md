# D-0571: The rule on assumed elasticities is a module of its own, analysis/elasticity.py

- Date: 2026-12-29T15:57:54Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7f
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

13.5 and 8.6 ask for sentences and figures that need confirm.py's curves and products.py's split by source, and products.py belongs to T3.7e.

## Options considered

(a) a third module that confirm.py's main calls last; (b) in products.py; (c) in describe.py, which runs before the split exists

## Decision

(a). It works out no figure again. A split that is held back is said to be, with the reason that products.py gives for the row.

## Why

It leaves T3.7e's file alone and reads what that one lets out.

## How we would know it was wrong

the sentence beside H2 differs from the table of the curves
