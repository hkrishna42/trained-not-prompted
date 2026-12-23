<!-- gate:G1 | reviewer: prof-stats | verdict: pass | 2026-12-23T05:00:52Z | S-0001 -->
## Evidence checked
- The round-2 section of `docs/review_packages/G1.md` (dfe28ad); `docs/review_responses/G1-round1.md`; `G1-round1-protocol.md` (the prof-stats rows, and v1.4.1 and v1.4.2); and the spec-side answer in `env_spec.md` §5.3.
- `git diff --stat b011d10 HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` is empty, so the documents I reviewed are the committed pair. The protocol header reads v1.4.2.
- Protocol v1.4.2, read in place: §1 (H4a and H4b), §7.5, §7.7, §7.8, §10.1, §10.9, §10.10, §11.1, §13.2 and §13.5. env_spec §5.3, items 1 to 6, in full.
- D-0081, read in full. `./h task show` for T3.3a, T3.5, T3.6, T3.7, T3.7a and T3.8. T3.7a exists, with `deps [T2.12]`, prof-stats as reviewer, and acceptance text that names 7.2, the families and alphas, the section-13 sentences and the constructed-data tests. T3.7 still has `deps [T3.3, T3.6]`. T3.5, T3.6 and T3.8 still carry their old texts and dependencies. The harness has no task-amend command, and Q-024 asks Hari for one.
- `./h check`: 15 PASS, no FAIL. `./h run list`: 4 runs, all smoke. No dev, tune or official data exist, so every rule below is still fixed before data.
- I checked the new formulas myself. z_0.9875 + z_0.80 = 2.241 + 0.842 = 3.08, which matches 7.8's MDE constant. For a true difference of zero, P(both one-sided TOST tests reject) = 2Φ(δ√n/σ − z_{1−α}) − 1, which matches 7.8's power expression. For §5.3, Poisson P(no sale in L days) = e^(−μL) < 0.01 exactly when L > ln(100)/μ, which matches the suspect-run rule. Dropping zero-sales days on which demand is censored is the same as censoring them at zero, because P(D ≥ 0) = 1. So "drops ... treating them as censored" is exact.
- About the brief: the coordinator lists where each answer lives and names D-0081, T3.7a and §5.3 as the answers. Those are pointers, not a requested verdict. I judged from the files.

## Findings
Round-1 items, checked against the text:
- **B1: resolved, by binding rule rather than by the task graph.** The dependencies are unchanged, because the harness cannot amend tasks. That is Hari's to fix (Q-024), and I do not hold it against the gate. What now makes the order binding:
  - The protocol, which is to be frozen, states every ordering in 10.1. That covers T3.3a after T2.12 and T2.9 and before T3.5 and T3.6, T3.7 after T3.7a, and the analysis and arms frozen before any official run.
  - 7.7 names T3.7a and gives the replacement texts for T3.7a and T3.8. 10.10 assigns T3.5 its real duties ("There is no seed rule: K = 10 is fixed").
  - D-0081 says the protocol governs where a task's text differs, and that every dispatch brief quotes the controls.
  - A dispatch out of order would be a deviation under 12, visible from ledger timestamps.
  - The risk I raised, analysis code written after the test data exist, is closed in the pre-registered text. My T3.8 review will be against 7.2 and 7.5, not against the old acceptance text.
- **M1: resolved.** 7.8 records C2.1 and C2.2's MDE and the TOST power at δ, from S7's 30 dev pairs, before T3.7. The table is printed as a function of σ_d. The text says plainly that the clustered reference variance can make the real sensitivity lower. The record is on section 12's list and in 13.2's not-distinguished sentence.
- **M2: resolved.** 10.9 now has a timing table: every cut must come before the first official run of its campaign, after which whatever ran is analysed as pre-registered. A cut decision must state that no official run existed, and the integrity-auditor checks that. 11.1 has the row.
- **M3: resolved.** env_spec §5.3 fixes, before T2.4 reads M5 sales:
  - listed days only, which separates delisting from stockout;
  - a stated suspect-run rule, with the primary fit treating those days as censored and the second fit serving the envelope;
  - the holdout, which is the dev window, fitted on days up to T−568 and scored on the listed non-suspect days;
  - a closed set of 36 candidates, including the zero-inflated and hurdle NB forms;
  - one criterion, the mean log predictive probability per holdout observation, with a fixed tie rule.
  T2.4 is left with no choice to make.
- **m1 to m4: resolved.** The pilot NS carries a within-world interval and the winner's-curse label, and the point-estimate trigger is stated (10.1, 13.5). PS is labelled as this planner's, with NS_h and the exact-DP share beside it, and prof-stats is added to T3.3a. α is stated per direction, 0.05 in all, and the count is of comparisons, not tests (7.5). The split outcome and the 97.5% labels are in 13.2.
- **New in v1.4, checked:** H4a is the direction-free slope test, sign-flip on γ_p at 0.025/9 per direction. Its lower side is the same test as H4b's condition 2, so it adds only the upper side, and the error statement in §1 is correct. The 7.5 table and count include it.

Remaining, none blocking. All are wording or task text, to be fixed before T1.9 freezes the signed commit:
- [minor] n1. The 13.5 little-headroom sentence prints `<NS_dev>` without the interval that 10.1 now records and that 7.6 requires beside every number. Add "(`<NS_dev>`, interval `<lo>` to `<hi>`, the best of six ...)".
- [minor] n2. §5.3 item 2 says a suspect run is one "a Poisson process at rate mu_bar would produce with probability below 1%". That is the probability per run start. Over the hundreds of listed days in a series, the chance of at least one such run under the null is much higher. Say "per run", and add series-level multiplicity to the over-flagging sentence. It changes no rule.
- [minor] n3. Add one check to the T3.7 duty row in 10.10 (integrity-auditor): the ledger shows the `analysis` freeze and every `arm:*` freeze recorded before the first `tier1-v1` official run. 10.1 requires the order, but no row names the check that verifies it.
- [minor] n4. T3.7a has `deps [T2.12]`, but its 7.8 duty needs S7's dev runs of the frozen arms, which come after T3.6. When Q-024 lands, T3.7a should depend on T3.6. Until then, enforce it at dispatch under D-0081.
- [minor] n5. These are carried open:
  - the package's three known protocol wording items (13.1's band trigger, 4.9's restated P05 default, the register row's title);
  - my round-1 m6: PLAN.md §4, line 75, still says "Reported as interquartile mean with bootstrap intervals", with no pointer to 7.2;
  - the spec's status line (line 21) says "protocol v1.4" where the signed commit should be named (16.5).

## Questions
None that block. I ask for n1 to n5 to be done before the freeze, with a pointer to the commit. They need no re-review by me unless they change a rule.

## Verdict
pass. The acceptance text is met from the statistician's side. The protocol and spec are complete, and every analysis choice that can move a pre-registered claim is fixed before any data exist:
- the primary comparison and its test, at stated alphas per direction;
- the sensitivity of the primary hypothesis;
- the timing of scope cuts;
- the calibration rules that feed the source counts and the envelope.
The ledger holds 4 smoke runs and nothing else, so no result has informed any of this. The task graph still shows the old dependencies because the harness cannot amend them. I accept the protocol's binding order with dispatch enforcement as the interim control, because any breach would be visible in the ledger as a deviation. I will check the order myself at T3.7a and T3.8. The remaining items are wording to settle before the freeze.
