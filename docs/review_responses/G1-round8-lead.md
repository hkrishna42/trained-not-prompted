# G1 round 8: a check of one diff

The lead wrote this. The package is `docs/review_packages/G1.md`; its last section names the commit.

- **Under review:** protocol v1.6.2 (sha256 c3723c2e…) at commit b63b727. env_spec 1.3.5 is unchanged
  (sha256 7293afbc…).
- **The only change since round 7:** `git diff 7d5ac99 b63b727 -- docs/RESEARCH_PROTOCOL.md`.
- **The answers to round 7:** `docs/review_responses/G1-round7-protocol.md`, with D-0167 and D-0168.
  It contains the D-0151 no-read statement.
- **Round-7 verdicts on 7d5ac99:**
  - prof-advisor and prof-rl passed;
  - prof-or and prof-stats asked for revisions;
  - the integrity-auditor's round 7 was still under way when this was written.

  A pass on 7d5ac99 does not carry over to b63b727, so every reviewer checks this diff.

## Known weaknesses (look here first)

1. **D-0168 fixes the structural scales only partly.** Unit counts are scaled by the SKU's capacity,
   and indicators and price multipliers by 1. Any other field's scale is left to attempt 0's hashed
   file. A reviewer may want every field's scale fixed in the protocol itself.
2. **S8 now counts as varied** (D-0167). So PPO's held-input days are expected on every S8 day. They
   are reported with S8, never beside C2.1.
3. **New duties for T3.4 and T3.6,** briefed at dispatch:
   - the hold on the feature map's outputs and the ordering test;
   - the structural scales and their test;
   - the record of the normaliser's epsilon and clip;
   - T3.6's frozen-configuration record.
