# G1 round 9: a check of one diff

The lead wrote this. The package is `docs/review_packages/G1.md`; its last section names the commit
under review.

- **Under review:** protocol v1.6.3 (sha256 7cb59764…) at commit 0584c85. env_spec 1.3.5 is unchanged
  (sha256 7293afbc…).
- **The only change since round 8:** `git diff b63b727 0584c85 -- docs/RESEARCH_PROTOCOL.md`.
- **The answers to round 8:** `docs/review_responses/G1-round8-protocol.md`, with D-0170. It contains
  the D-0151 no-read statement.
- **Round-8 verdicts on b63b727:**
  - prof-advisor, prof-or and prof-stats passed;
  - prof-rl asked for revisions;
  - the integrity-auditor asked for revisions, on Hari's items only.

  A pass on b63b727 does not carry over, so every reviewer checks this diff.

## Known weaknesses (look here first)

1. **Rarely-varied inputs are handled by disclosure plus a count,** not a floor on every input's
   spread. `clip_input_days` measures how often an input sits at the clip, not how much that changes
   an action, and nothing bounds that size by design. The protocol-author rejected the floor because
   it would rescale every input in training by a multiple that nothing before the pilot can inform.
2. **Attempt 0's design is constrained slightly.** It must clip wherever its normaliser divides by an
   estimated spread.
3. **New duties, briefed at dispatch:**
   - T3.4: one checkpoint evaluator for both PPO implementations, `C_run` up to each checkpoint, the
     listed scales, and `clip_input_days` with the required clip.
   - T2.8: the runner writes `clip_input_days`.
