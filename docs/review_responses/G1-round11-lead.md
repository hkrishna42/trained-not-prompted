# G1 round 11: a check of one change

The lead wrote this. The package is `docs/review_packages/G1.md`; its last section names the commit
under review.

- **Under review:** protocol v1.6.5 (sha256 1ba0b880…) and env_spec 1.3.6 (sha256 b37e95c0…), at
  commit be73a69.
- **The change since round 10:** `git diff 2ba498c be73a69 -- docs/RESEARCH_PROTOCOL.md
  docs/env_spec.md`.
- **The answers to round 10:** `docs/review_responses/G1-round10-protocol.md`, with D-0174 to D-0176
  and D-0178. They also answer the integrity-auditor's questions 2 and 3, and include the D-0151
  no-read statement.
- **Round-10 verdicts on 2ba498c:** all five asked for revisions (four on the clip count, and the
  auditor on Hari's items). The lead asked the protocol-author for one decisive change to close the
  clip-count question.

## Known weaknesses (look here first)

1. **The clip ceiling of 10** constrains attempt 0's normaliser slightly. Moves inside the clip are
   not counted, and the documents now say so.
2. **The reference share may lean low,** because the dev pairs are the ones tuning selected on. This
   is stated in the documents.
3. **The protocol-author declined the optional second reference** (training rollouts). Its reasons:
   it would need a new trainer record, and the descriptive rule no longer supports the inference it
   was for.
4. **New duties for later briefs:**
   - T3.4 and T3.6: the ceiling, its test and its check.
   - T4.5: the count tests.
   - The language-model runner: `order_qmax_setdowns`.
   - T3.8: the reference comes from S7's frozen-arm runs.
