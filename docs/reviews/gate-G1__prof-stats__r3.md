<!-- gate:G1 | reviewer: prof-stats | verdict: pass | 2026-12-23T05:20:48Z | S-0001 -->
## Evidence checked
- The round-3 section of `docs/review_packages/G1.md` (b0615fe), and the prof-stats rows of `docs/review_responses/G1-round2-protocol.md`.
- `git diff b011d10 2d8b7f2 -- docs/RESEARCH_PROTOCOL.md`, read in full, covering v1.4.2 to v1.5.1. `git diff b011d10 HEAD -- PLAN.md docs/env_spec.md`, read in full.
- `git diff --stat 2d8b7f2 HEAD` for the protocol, the spec and PLAN.md is empty, and `git status` shows none of the three modified. The pair under review is therefore exactly protocol 2d8b7f2 and spec 9d48d23.
- `./h check`: 15 PASS, no FAIL. `./h run list`: 4 runs, all smoke. No dev, tune or official data exist yet.
- I recomputed 4.10's new "safety stock on perishables" table from its own critical-ratio formula, `g / (g + (1-g)(1+d)/SL + r(1-g)/365)`, at r = 0.25 and d = 0.
  - g = 0.25: CR = 0.250, 0.500, 0.625, 0.700 and 0.875 at SL = 1, 3, 5, 7 and 21. That gives z = -0.67, 0.00, +0.32, +0.52 and +1.15.
  - g = 0.45: CR = 0.450, 0.711, 0.804, 0.851 and 0.945, giving z = -0.13, +0.55, +0.85, +1.04 and +1.60.
  - These match the table to within the holding term. The holding term itself is 0.25 × 0.75 / 365 ≈ 5.1×10⁻⁴, as stated. At d = 0.10 and g = 0.25, SL = 1, z falls by about 0.06, as stated.
  - The table is labelled as arithmetic on assumed values, not results, and that label is correct.
- About the brief: it asks whether the edits keep my pass and settle n1 to n5. That is a scope, not a requested verdict. I judged from the diffs.

## Findings
My round-2 minors, checked against the committed text:
- **n1: settled.** 13.5's little-headroom sentence now prints "(`<NS_dev>`, interval `<lo>` to `<hi>`, the best of six versions on the pairs it was chosen on)".
- **n2: settled.** env_spec 5.3 item 2 now says "per run, that is, for a run starting on a given day". The over-flagging paragraph names both causes, Poisson against an overdispersed model and series-level multiplicity. It states that both errors are carried into the envelope by the two fits, and that no rule changes.
- **n3: settled.** 10.10's T3.7 row gives the integrity-auditor the check that the `analysis` freeze and every `arm:*` freeze are in the ledger before the first `tier1-v1` official run.
- **n4: settled.** 10.1's binding orderings now include "T3.7a's H2 sensitivity record (7.8) after T3.6".
- **n5: settled.**
  - The protocol's three wording items are fixed: 13.1's band trigger, 4.9's "F days" in place of the restated default, and the register row's title.
  - PLAN.md §4 now says the summaries are descriptive and that "every confirmatory claim is decided by the protocol's sign-flip test on per-pair mean differences (protocol section 7.2)".
  - The spec's status line and section 18 now refer to "the protocol version at the commit Hari signs at G1 (D-0094)".

Edits since round 2 that bear on statistics, all checked:
- **The attempt-0 hash rule (4.2, 4.3, D-0095)** closes a forking path. Without it, attempt 0, and with it σ̂²_fit and σ̂²_train, could be re-chosen after its first dev score.
- **T3.5 runs once,** reruns only under 10.4, and T3.6's attempt 0 is T3.5's seed-0 run of the same file. So the PPO keep rule's noise term and its starting point both come from one pre-fixed run.
- **The T3.4 rerun rule** forbids a bare reseed and reports the attempt count. That is the right control for a 0.05-level equivalence check.
- **The H\* revisions (4.10, D-0097)** change the arm, not the analysis. Its 15-parameter budget, attempt-0 values and keep rule are unchanged, and the four limits stated before data include the μ̂ bias from dropping sold-out days.
- **No hypothesis, α, family, test, seed list or sentence of 13.2 changed.** The register rows that moved only change the cited decision (D-0088 to D-0095) or describe the H\* and attempt-0 changes above.

Remaining, none blocking:
- [minor] p1. The package names three lines that still cite D-0096 where D-0097 now governs: spec 5.2 line 525, and protocol 4.10 line 977 and 16.5 line 2696. Their content is accurate, and the protocol header lists D-0097 as superseding D-0096, so a reader can follow the chain. I agree they need not hold up the signature.

## Questions
None.

## Verdict
pass. I keep my round-2 pass, and n1 to n5 are all settled in the committed pair, protocol 2d8b7f2 and spec 9d48d23, with PLAN.md at HEAD.
- The edits since round 2 tighten forking-path controls (the attempt-0 hash, the single T3.5 pilot, no bare T3.4 reseed).
- They change no confirmatory hypothesis, family, α, test, seed list or fixed sentence.
- The ledger still holds only 4 smoke runs.
This is a pre-registration I would put my name to from the statistician's side. Hari's open items remain his: T0.7 to T0.9, D-0079 and D-0072, and Q-019 to Q-024.
