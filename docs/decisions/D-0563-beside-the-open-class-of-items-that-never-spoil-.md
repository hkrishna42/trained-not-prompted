# D-0563: Beside the open class of items that never spoil, the kind exact, the age-aware plans and s_loss are as open as what is left of the perishables

- Date: 2026-12-29T14:47:02Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Finding 2 of event 5073: at a lead time of one day the planner's public code solves every item that never spoils exactly, so the class is a part of exact, and their difference is the perishables planned exactly. Looking for more of the kind I found two: at a longer lead time the age-aware rule is for perishables only (protocol 4.5), and naive loses money nearly only by write-offs. So the store less the class less that row is the other perishables. Page T3.7e-expected.md, section 8, row E65.

## Options considered

(A) Judge exact by its perishable part, and the two others by the perishables that they leave over, where the class's row is open. (B) Hold back the class's row in the place of theirs. (C) A ruling that lets the difference out. (D) Close exact always where the class is open.

## Decision

A. A part in one store alone is held back for its pairs, and one of fewer than ten items in two stores is let out by Q-042 in cut digits, its mean in words.

## Why

It treats the part as the kind of its own that a reader can make of it, and nothing changes where no perishable is in it. B hides a class of ten items or more that Q-040 opens. C goes against Hari's answer to Q-042, which keeps a value by store in. D holds back more than it must. For s_loss the inclusion is no rule, since a holding cost alone can make a loss; it is applied only where it holds in fact.

## How we would know it was wrong

The planner's code changes which kinds it plays on items that never spoil, or another published rule says how two tables' groups overlap.
