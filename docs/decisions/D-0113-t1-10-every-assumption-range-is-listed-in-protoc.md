# D-0113: T1.10: every assumption range is listed in protocol 13.1 as run (by which item) or not run (with a reason); no new sensitivity runs (prof-or T2.5 r1 B1)

- Date: 2026-12-24T00:55:04Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T2.5 r1 B1 (docs/reviews/task-T2.5__prof-or__r1.md): the T2.5 file says 'Sensitivity only' for P33, P34, P37, P39, P40, P41 and 'Robustness option' for P43, but no registered run varies those ranges, and protocol v1.5.4 13.1 names only P43 and the lower ends of the cost ranges as not run. env_spec section 0 says 'the range is what sensitivity checks vary' and 15.2 says the design values' 'ranges are for sensitivity checks', so a reader would believe sensitivities exist. No run of any kind exists; G1 has not passed.

## Options considered

(a) register variant worlds (env_spec 12.1, protocol S9) for P33, P34, P37, P39, P40, P41 and P43; (b) one protocol table listing every ASSUMPTION parameter of env_spec 15 with the registered item that varies its range (S8, S9, S12, the 8.2 envelope, the 8.1 grid) or 'not run' and a reason, and reword env_spec 0 and 15.2 so that a range bounds what a sensitivity may vary rather than implying one is run; (c) leave the documents and fix only the T2.5 file's transfer_study fields

## Decision

(b). The table goes in protocol 13.1 and covers P01-P08, P21, P25, P27, P30-P47 and P50-P54. Run: P31, P32, P45 at their S9 upper ends; P42's perishable value at 12 (S9); P44 and P46 by S12 re-scoring; P47 by S8; P35, P36 and P38 through the 8.2 envelopes; P30 through the unit-cost envelope, for the cost half only; P50-P54 by the 8.1 grid. Not run: P33, P34, P37, P39 (T2.8's capacity rule may still revise its default), P40, P41, P43, the 15.2 design values, P42's non-perishable value, and the lower ends of P31, P32, P42 and P45. The paper's limitations list every not-run range. The T2.5 file's transfer_study fields quote the table (calibration-analyst).

## Why

(a) adds about seven variant campaigns of 60 pairs per frozen arm for parameters the design does not need, and two of them cannot be variants as env_spec 12.1 defines them: P37 changes which SKUs are perishable and so each SKU's margin band and elasticity source, which are fixed before T2.4 reads M5 sales (env_spec 5.2 step 0), so its variant is not the same calibrated store; P43 is not in the observation, so a variant would hide a change from the arms, which 12.1 forbids. A range that is not run is honest when the paper says so; a range described as a sensitivity that never ran is not. (c) leaves the spec and protocol implying sensitivities that do not exist.

## How we would know it was wrong

The paper or a reviewer describes an operating range as tested that no registered run varies; or a G2 check (T2.5a's share check, T2.8's capacity check) shows that a not-run parameter decides whether many SKUs can be stocked at a profit, so its range matters for the ranking.
