# G1 round 10: a check of one diff

The lead wrote this. The package is `docs/review_packages/G1.md`; its last section names the commit
under review.

- **Under review:** protocol v1.6.4 (sha256 5c9084db…) at commit 2ba498c. env_spec 1.3.5 is unchanged
  (sha256 7293afbc…).
- **The only change since round 9:** `git diff 0584c85 2ba498c -- docs/RESEARCH_PROTOCOL.md`.
- **The answers to round 9:** `docs/review_responses/G1-round9-protocol.md`, with D-0172. It contains
  the D-0151 no-read statement.
- **Round-9 verdicts on 0584c85:**
  - prof-stats and prof-or passed;
  - prof-advisor and prof-rl asked for revisions;
  - the integrity-auditor asked for revisions, on Hari's items only.

  A pass on 0584c85 does not carry over, so every reviewer checks this diff.

## Known weaknesses (look here first)

1. **Saturation is not ruled out.** The protocol-author could not show before any data that the clip
   share will not sit near 1 for fields that clip routinely. So the share is kept per field, read
   against the dev share, and stated only as an upper bound on how often the artefact occurred.
2. **The S8 regime check is a new pre-G2 test duty,** routed to protocol 10.6 as a simulator bug. It
   is task T2.3d (test-engineer).
