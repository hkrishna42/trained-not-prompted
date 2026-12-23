<!-- gate:G1 | reviewer: prof-stats | verdict: pass | 2026-12-23T05:52:12Z | S-0001 -->
## Evidence checked
- The round-4 section of `docs/review_packages/G1.md` (e1d04d5).
- `git diff 2d8b7f2 0aebf89 -- docs/RESEARCH_PROTOCOL.md` (v1.5.1 to v1.5.4) and `git diff 9d48d23 0aebf89 -- docs/env_spec.md`, both read in full.
- `git diff --stat 4ffc462 0aebf89 -- docs/env_spec.md` is empty, and so is `git diff --stat 0aebf89 HEAD` for both documents. The pair under review is therefore protocol 0aebf89 and spec 4ffc462 (= 0aebf89).
- Decision files D-0098 to D-0102 exist.
- `./h check`: 15 PASS, no FAIL. `./h run list`: 4 runs, all smoke.
- I recomputed the new arithmetic. It is all labelled as arithmetic on assumed values, and all of it reproduces.
  - **Spec 5.1, the hurdle example** (k = 1, b_hat = 4, λ = 1 at list). The hurdle mean is (1-π)(1+λ). λ(1.20) = 1.2^-4 = 0.482, so the profit ratio is 0.45 × 1.482 / (0.25 × 2) = 1.33, as stated. The zero-inflated NB mean (1-π)λ is proportional to λ for a price-free π, so the Lerner tie holds for both remaining candidates.
  - **Protocol 4.10, the reorder table, non-perishable row:** CR = 0.25 / (0.25 + 0.25 × 0.75 / 365) = 0.99795, z = 2.87; μ_L = 20, σ_L = 6.0, s = 37.2; EOQ = √(2 × 0.5 × 5 / (0.25 × 2 / 365)) = √3650 = 60.4; S = 97.6; v1.5.1's s = 37.2 − 60.4 = −23.2.
  - **The perishable row:** CR = 0.625, z = 0.32; σ_L = √20 = 4.47, s = 21.4; EOQ = √7300 = 85.4, q = min(85.4, 50) = 50; cap = 1 × 10 × 6 = 60, S = max(21.4, min(71.4, 60)) = 60; v1.5.1's s = −28.6. All match.
- About the brief: it says what changed and where the diffs are, with no verdict requested. I judged from the diffs.

## Findings
Effect on the statistics, checked change by change:
- **The candidate set drops to 24 (D-0099).** It is still fixed before T2.4 reads data, on a structural ground rather than a fit: a hurdle form's price-free zero share breaks the Lerner tie of 5.2. The criterion, the holdout, the tie rule and the suspect-run rule are unchanged. T2.4 still chooses nothing. Excluding a candidate before data is a design choice, not a forking path.
- **The sold-out flag at zero opening stock (D-0100).** The censoring indicator the arms see is now correct on stocked-out days. H*'s estimation days never treat a sold-out day as a demand observation (D-0102), and the carry-forward rule stops a long stockout from lowering its own estimate. The low bias from dropping sold-out days was already stated as a limit. This concerns arm design and touches no analysis rule.
- **S13 (D-0098, D-0100, D-0101) is secondary and decides nothing.** It is a reference quantity computed from each world's true parameters, with no arm read. It adds no run and no privileged reader. `static_profit` is written only in naive's official episodes and is null elsewhere, so no tuning author sees a true-parameter quantity on dev. Γ does not depend on the seed. SG divides it by each pair's own D, excluding undefined pairs as 5.4 says, and is summarised with 7.3's descriptive bootstrap and S10's split. This is sound.
- **H*'s capacity-clip rate and fallback counts** are report-only ("What it changes: nothing"). They are recorded per version in the pilot, which is the right place.
- **Nothing confirmatory changed:** no hypothesis, family, α, test, seed list, cut rule or fixed sentence of 13.2. The 13.1 and 15 additions are reporting rows only.

Remaining, none blocking:
- [minor] q1. S13's fixed sentence says that a policy setting each SKU at its best static grid price "would gain about `<SG>` of the naive-to-oracle gap". Γ is an expected gain with stock not limiting and inventory costs ignored, while D is a realised episode gap, so "would gain" reads more firmly than the quantity supports. Add "with stock not limiting and ignoring inventory costs" after "computed from the worlds' true parameters".
- [minor] q2. The same sentence ends with "C2.1's difference was `<Δ̄>`", which invites the reader to subtract. The protocol's own "What it is not" bullet, that SG is not an estimate of how much of C2.1's difference came from pricing, should be in the sentence itself, for example "it is not a decomposition of that difference".
- [minor] q3. The stale D-0096 citations noted in round 3 are now written "as carried by D-0102", which resolves them. There is nothing further to do.

## Questions
None.

## Verdict
pass. The edits since my round-3 pass touch the heuristic arm's formulas, one calibration candidate family, and the episode record. They add one secondary quantity, S13, which is computed without any arm and decides nothing.
- Every confirmatory element is unchanged: H2 primary, the families and alphas, the sign-flip test, the sensitivity records, the cut timing, and 13.2's sentences.
- The calibration rules stay fixed before data, on a smaller candidate set excluded for a structural reason.
- The arithmetic in both documents reproduces.
- The ledger still holds only 4 smoke runs.
q1 and q2 are wording in S13's fixed sentence. They can be made before the signed commit without re-review by me, or left with my agreement. Neither affects any test.
