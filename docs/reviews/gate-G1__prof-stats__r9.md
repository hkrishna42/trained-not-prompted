<!-- gate:G1 | reviewer: prof-stats | verdict: pass | 2026-12-24T04:55:14Z | S-0001 -->
## Evidence checked
- The package `docs/review_packages/G1.md`, last section "Round 8 to round 9", which names commit 0584c85 (protocol v1.6.3, env_spec 1.3.5 unchanged). The lead's cover note `docs/review_responses/G1-round9-lead.md`, the answers `docs/review_responses/G1-round8-protocol.md`, and my round-8 report `docs/reviews/gate-G1__prof-stats__r8.md`.
- Commit identity. `git log b63b727..0584c85 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` shows the one commit, 0584c85. Protocol blob 0225c743 at 0584c85 and at HEAD (2916031). env_spec blob ad8de61f at b63b727, 0584c85 and HEAD, so env_spec is unchanged. `git status --short` on both documents is clean. As in round 8, I rely on git blob identity, not on the quoted sha256 values.
- I read the whole diff, `git diff b63b727 0584c85 -- docs/RESEARCH_PROTOCOL.md`: header, changelog rows, 4.3 (scope sentence, the hold, the scale list, the dev-checkpoint evaluator, rarely-varied inputs, the S8 check, consequences, both shares, both fixed sentences beside C2.1, "Part of the arm"), 5.1's preamble and validity row, 7.5 S8, 8.6, 10.10 (T2.6, T2.8, T3.4), 11.2, 13.1, 13.5's tails, section 15's row and 16.1.
- D-0170, read in full. The ledger note at seq 868 (protocol-author, T1.8) that corrects D-0167's context, which answers my round-8 m3.
- The scale list against env_spec 10's field table (lines 1000 to 1045), P06's grid (indices 0 to 7, line 787), P36 (top 30 days, line 1681) and `day_of_year` (1 to 366, line 1014).
- `./h check`: 16 PASS, no FAIL (C2: 170 decisions; C4: 47 runs; C6: 0 freezes; C14: test seal clean).
- `./h run list`: 47 runs, the same as in round 8. No run has been made since b63b727, none is official, and none involves PPO. `./h task show T3.4`: no PPO code exists yet. The diff contains no number from any run.
- About the brief: the cover note points to the artefacts and lists known weaknesses. It reports the round-8 verdicts, all of which were filed, and says that a pass on b63b727 does not carry over. It does not ask for a verdict or hint at one.

## Findings
My round-8 minors are resolved:
- m1: seeds are labelled "training seeds 100 to 109" and "evaluation seeds 0 to 9" in 4.3, 8.6 and 11.2.
- m2: the scope sentence now covers "this protocol and env_spec", and section 15's row cites D-0167, D-0168 and D-0170.
- m3: corrected by the ledger note at seq 868, with the accurate statement.
- m4: 4.3 lists a scale per field, and T3.4's row requires it.

D-0170, checked as a statistician:
- **The dev-checkpoint evaluator (option a).** It uses only training observations up to checkpoint k, so no checkpoint reads the future. One rule produces every flatness point, the pilot's attempt-0 dev score, every tuning score and both cross-check implementations. That removes a hidden change of evaluator between checkpoint 19 and 20, and between the two PPO implementations in the TOST, which would have confounded Delta_flat and the equivalence test. This is an improvement to the analysis plan, not a change to it.
- **Nothing in the analysis plan changes.** No hypothesis, test, alpha, seed list, metric or arm changes. The new count and its fixed sentence are descriptive, so the number of comparisons stays as it was: k = 2 for H2 and k = 9 for H4.
- **Disclosure plus a count (option ii) is defensible for a pre-registration.** Option (i) would fix, before the pilot, a training-time multiple with no evidence and an unsigned effect on H2. The cost of (ii) is stated in 13.1 and in the package.

- [minor] m1. **The clip-input share is an upper bound on the rarely-varied-input artefact, not a measure of it, and it may saturate.** `clip_input_days` counts a day if any normalised input outside `C` sits at the clip. That includes routine clipping of inputs that varied often, such as heavy-tailed `sales_hist` lags of slow sellers under a running-spread normaliser. With 50 SKUs and H = 28 lags, "any input on the day" can approach 1 on every world, dev included, and then it says nothing about the artefact that prof-rl's major targeted. D-0170's "whatever its cause" admits this. 13.1's wording, "measures the artefact they can cause", is stronger than the count supports. Two fixes would help, with the next text change or by ledger note at T1.9:
  - say "bounds how often" in 13.1 and 4.3, as the untrained share's text already does;
  - print the dev evaluations' clip-input share, which is already computed, beside the C2.1 sentence as the in-distribution reference, and break `<inputs>` down by field.
- [minor] m2. **5.1's preamble names the wrong checkpoint for pre-freeze runs.** It says the three counts compare observations with "the frozen checkpoint's `C`, `C_run` and normaliser". The shares are also reported for the T3.5 pilot and S7's dev runs, which come before any freeze, and D-0170's evaluator at checkpoint k uses `C_run_k`. "The evaluated checkpoint's" would match 4.3.
- [minor] m3. **The list does not quite cover "every field".** A currency field takes "the SKU's observed `list_price`", which is undefined for the store-level currency field `order_fee`. `lead_time` (days) is not listed. Both are probably in `C` under env_spec's rules: every book lead time is 1 day (L20), and the order fee is a book value. If so, neither can enter `C_run`, and nothing is lost. T2.6's list will settle it. Say so in T3.4's record, or add a row to the list.

No blocking or major findings.

## Questions
None that block. It would help if the answer to m1 to m3 says whether each is fixed in the text before the freeze or by ledger note at T1.9.

## Verdict
pass. The diff answers prof-rl's two round-8 majors in ways that tighten the analysis plan without moving it:
- One stated evaluator now produces every dev checkpoint, the pilot score, every tuning score and both cross-check implementations. So Delta_flat, the attempt-0 dev score and the TOST are each computed under a single rule fixed before any PPO run.
- The rarely-varied-input artefact is disclosed and counted. It is not hidden, and the arm is not redesigned on no evidence.

My round-8 minors are all closed, the D-0167 record is corrected, and the per-field scales are listed and checked against env_spec 10. No hypothesis, test, alpha, seed, metric or arm changed. env_spec is unchanged, the commit is clean, and no run has been made since round 8. The three minors are about wording and how informative a descriptive count is. None affects a confirmatory comparison. I would put my name to protocol v1.6.3 at 0584c85 as the pre-registration for G1.
