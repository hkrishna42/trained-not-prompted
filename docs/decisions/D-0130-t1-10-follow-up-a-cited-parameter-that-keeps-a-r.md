# D-0130: T1.10 follow-up: a CITED parameter that keeps a range we chose is labelled CITED for its value only; the range stays an assumption and every table generated from the parameter file prints it as assumed (prof-or T1.10 r3 m-i)

- Date: 2026-12-24T01:31:51Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.10 r3 m-i: env_spec section 0 attaches a range only to ASSUMPTION and gives every parameter exactly one label. P38 is CITED (D-0124) for its 1-day value, while its range (1 to 2, 1 to 4, 1 to 7) is ours (D-0116), kept as protocol 8.2's lead-time envelope. The paper's parameter table is generated from the parameter file, so 'CITED' beside '1 to 7' could read as a sourced range. The lead's instruction: P38's label is not to be touched while prof-or reviews D-0124 in T2.5.

## Options considered

(a) one rule in env_spec section 0: the label describes the value; a kept range is an assumption and is printed as such in every generated table; (b) drop P38's range (it is the lead-time envelope, protocol 8.2, so it cannot go); (c) a second label for the range (section 0 allows one label per parameter); (d) annotate P38's row only

## Decision

(a). Section 0's CITED row and rules say: a CITED parameter may keep a range chosen by us; the label applies to the value; the range is an assumption, recorded with the decision that set it (for P38, D-0116), and every table generated from the parameter file, the paper's included, prints it as 'assumed'. P38's row, label cell and range cell are not edited.

## Why

(b) would remove the lead-time envelope. (c) breaks the one-label rule that the loader and the counts rely on. (d) would edit P38's row while its label is under review, and fixes one row where the rule is general. (a) keeps one label per parameter, keeps the envelope, and makes the generated table honest about which part is sourced.

## How we would know it was wrong

The generated parameter table, or any sentence in the paper, presents P38's range as taken from a source; or the parameter file records no source and decision for a CITED parameter's range.
