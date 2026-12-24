# D-0127: T1.10 r3: env_spec carries P38's label as CITED, as D-0124 set it in T2.5; counts become 14 DATA, 1 CITED, 33 ASSUMPTION; P38's range stays as the lead-time envelope (prof-or T1.10 r2 m-g)

- Date: 2026-12-24T01:23:28Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0124 (calibration-analyst, T2.5) relabels P38 CITED at 1, 1 and 1 days in configs/params/operating_t25.json, from broekmeulen2019quantifying (short and medium) and vandonselaar2007ordering (non-perishable), keeps its range as protocol 8.2's envelope, and counts 14 DATA, 1 CITED, 33 ASSUMPTION. env_spec 1.2 still says ASSUMPTION and counts 0 CITED, 34 ASSUMPTION. env_spec section 0 and D-0036: an ASSUMPTION becomes CITED only in T2.5, with a decision record and a verified ref; G1 freezes each parameter's label, source and range; G2 freezes values; the paper's table is generated from the parameter file. T2.5 round 2 is under prof-or's review.

## Options considered

(a) carry the CITED label, its two refs and the new counts into env_spec, with the range kept; (b) leave env_spec at ASSUMPTION and say the parameter file governs labels; (c) leave both and let the board decide

## Decision

(a). env_spec section 0's count, 15.3's heading, preamble and P38 row, 15.4's count and L16 say P38 is CITED (D-0124), with its sources and their limits (European DC-supplied chains, no US source). Protocol 8.2 says the lead-time envelope is P38's recorded range, which D-0124 keeps; 13.1's P38 row says so. If T2.5's review rejects D-0124 before the freeze, these rows revert by a superseding decision.

## Why

G1 freezes labels, so the frozen spec must carry the label the file carries, or the loader's file and the pre-registration disagree on the day of the freeze. D-0124 meets section 0's rule exactly: T2.5, a decision, two verified refs, the value taken from them. (b) would make a frozen document wrong about a field it claims to fix. (c) leaves the disagreement prof-or found in text about to be frozen.

## How we would know it was wrong

prof-or's T2.5 review or the G1 board rejects D-0124, so env_spec carries a label the file does not; or the label counts in env_spec and in the parameter file's registered check run differ at the freeze.
