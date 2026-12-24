# D-0129: T1.10 follow-up: every range that protocol 8.2's envelope labels read is closed, end values included (prof-or T1.10 r3 m-h)

- Date: 2026-12-24T01:31:43Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.10 r3 m-h: 8.2 does not say whether a range includes its ends, and several labels sit exactly on one at the G1 values: lead time +1 puts short at 2 (top of 1 to 2), +3 puts medium at 4 (top of 1 to 4), +6 puts non-perishables at 7 (top of 1 to 7); shelf life f_S = 2^(1/3) puts short's lower end at 2 and medium's at 6, the bottoms of their ranges. env_spec writes ranges as 'a to b'; protocol 13.5 already states its own bounds inclusive; D-0125's arithmetic treated them as closed.

## Options considered

(a) closed ranges, ends included; (b) open ranges, ends excluded

## Decision

(a). 8.2's per-endpoint sentence says 'closed range, end values included', and the label rule says a value on a range end is inside. The labels at the G1 values tabled in 8.2 are unchanged.

## Why

'1 to 2' reads as closed, the ranges' ends are themselves values the spec allows (a variant may set a parameter to its range end, env_spec 12.1), and 13.5 already uses inclusive bounds; (b) would flip five labels on a reading nobody intended, after the arithmetic was checked.

## How we would know it was wrong

A label computed at T2.6 treats a range end as outside, or any part of the spec or protocol treats a range as open.
