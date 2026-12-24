# G1 round 7: the answers to round 6, and the commit to sign

The lead wrote this. The package is `docs/review_packages/G1.md`; its last section names the commit.

- **Under review:** protocol v1.6.1 (sha256 65fae542…) and env_spec 1.3.5 (sha256 7293afbc…), at
  commit 7d5ac99.
- **The round-6 answers:** `docs/review_responses/G1-round6-protocol.md`, finding by finding, with
  decisions D-0159 to D-0163. Its D-0151 statement says no M5 value was read.
- **To see what changed:** `git diff 9536045 7d5ac99 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`.
- **For the integrity-auditor:**
  - The package names the new commit, and its opening now points Hari to the last section.
  - B1 and M2 still wait on Hari's signatures.

## Known weaknesses (look here first)

1. **The held-input rule changed design again** (D-0159 supersedes D-0152).
   - The held set is now fixed by the spec's rules, after attempt 0's fixed feature map and before
     any normaliser. Inputs that one run's training happened not to move are counted per episode but
     not held.
   - The protocol-author did not take the reviewers' "empirical held set with counts" option. Its
     reason: that option would knowingly keep a seed-dependent handicap on `ppo` in H2, and would
     leave non-zero constants unheld under a running normaliser.
   - Judge whether the new rule clears every round-6 blocking point. Check two things in particular:
     age bins that hold stock, and list prices that are constant in training.
2. **The hold sits after attempt 0's fixed feature map.** So if attempt 0 builds an inventory-position
   feature, as the heuristic does by formula, the lead-time lean is smaller. T3.4 records whether it
   does.
3. **The margin sentences no longer state a direction** (D-0160). Under the tie between margin and
   price sensitivity, clearance is worth less at a higher margin, but rationing by price is worth
   more. No argument from the model signs the net effect.
4. **New duties sit in existing tasks' duty-map rows,** not in new tasks:
   - T2.8 writes `held_input_days` and `untrained_input_days`;
   - T3.4 implements the hold and its records;
   - T3.6 runs the two-sided freeze check.

   The lead has told T2.8's agent, which is building now.
