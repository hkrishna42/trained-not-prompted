<!-- gate:G1 | reviewer: prof-or | verdict: revise | 2026-12-24T04:19:16Z | S-0001 -->
## Evidence checked
- **Read:**
  - docs/review_packages/G1.md (last section: commit 7d5ac99, protocol v1.6.1, env_spec 1.3.5);
  - docs/review_responses/G1-round7-lead.md;
  - docs/review_responses/G1-round6-protocol.md in full;
  - my round-6 report, docs/reviews/gate-G1__prof-or__r6.md;
  - decisions D-0159 and D-0160 in full; D-0161 to D-0163 exist on file.
- **The diff:** `git diff 9536045 7d5ac99 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`, every changed line read (258 added, 103 removed). `git diff --stat 7d5ac99 HEAD` on both files is empty (HEAD 7ab16ad), so the working documents are the ones named. The only dirty files are the ledger, the session logs and status.html.
- **`./h check`:** 16 PASS, no FAIL. C1: 825 events, chain intact. C2: 163 decisions. C3: 73 reviews. C4: 40 runs. C6: 0 freezes.
- **Checking `C`'s members at the G1 values against the spec:**
  - Order of events, env_spec section 3. Arrivals (step 1) come before the observation (step 2), so at L = 1 every `pipeline` bin is empty at every observation, whatever the actions.
  - `lead_time` is the book value (section 10). P38 is never varied (15.3), and a lead-time shift moves only the true value (section 12). So `lead_time` moves in no world at all.
  - `order_fee`, `holding_rate` and `disposal_rate` are the book values of P32, P31 and P45 (section 10). They move only in 12.1's variant worlds, whose parameters are P31, P32, P42 and P45.
  - P47 (`pricing_regime`) is **not** a 12.1 variant parameter. P47's rule says "whether the constrained regime is run is the protocol's call". Protocol 7.5 runs S8 "on `P_test` under the constrained regime, inside campaign `tier1-v1`" (lines 1767 to 1769, and line 724). In those episodes 5.1's `variant` is null by definition (only the S9 parameter goes there), `shift_family` is null, and `world_family` is test.
  - The data- and action-dependent fields named in the round-7 cover note: under the shared per-SKU layout (4.1, protocol line 705), `list_price`, `unit_cost`, `capacity`, `shelf_life`, `case_pack` and every `on_hand` bin vary across positions. A non-perishable can fill bin 60 in a 180-day episode. So none of them can enter `C` under the new rule.
- **Round-6 items, rechecked at 7d5ac99:**
  - 4.3 (lines 890 to 962).
  - 5.1, the preamble and the validity row.
  - 7.3.
  - 7.5: S8 at line 1771, S9 at lines 1786 to 1792.
  - 8.3 and 8.6 (lines 2103 to 2112, 2223 to 2260).
  - 8.9.
  - The 10.10 rows for T2.4, T2.6, T2.8, T3.4 and T3.6.
  - 11.1 and 11.2.
  - 13.1.
  - 13.5 (lines 3152 to 3170).
  - 15 and 16.1.
  - env_spec 5.1 and L20.
- **13.5's "why no direction" paragraph against my round-6 hand arithmetic** (g = 1/b; markdown lift 0.8^(1-b); profit loss from a move off list). Its component signs agree:
  - clearance is worth less at a higher margin;
  - a move off list costs less there;
  - upward rationing is worth slightly more.
- **Not checked:**
  - The sha256 values. The guard blocks `shasum` for board members, so I relied on git for content identity.
  - The other reviewers' round-7 reports. I did not read them.

## Findings
- [blocking] **B1. S8 runs the unshifted, unvaried test worlds with `pricing_regime` = 1. That contradicts 4.3's definition of `C`, and it makes 4.3's fixed "bug" consequence fire on the primary campaign by design.**
  - **The definition.** 4.3 puts an input in `C` if "env_spec's rules fix it at one value on every observation, for every action sequence, of ... every unshifted, unvaried world (train, dev and test)". The rules do not fix P47: running it is "the protocol's call". The protocol sets it to constrained on `P_test` in S8. Read literally, `pricing_regime` is not in `C`. Yet 4.3, D-0159 and 7.5 list it as a member, and 7.5 asserts "`pricing_regime` is fixed at 0 in every unshifted, unvaried world" (line 1771). That is false as the protocol itself runs things.
  - **The consequence.** If `pricing_regime` is held, as the list intends, every `ppo` S8 episode in `tier1-v1` has `held_input_days` = 180. 4.3 says: "A held-input day on an unshifted, unvaried world is a bug ... Found in `tier1-v1`, it is reported beside C2.1 with this sentence ... It is listed as a deviation." D-0159's own wrong-if ("`held_input_days` is non-zero on any unshifted, unvaried world") fires as well.
  - **The other reading.** If `pricing_regime` is not held, as the literal definition implies, it is in `C_run`. Then `untrained_input_days` = 180 in every S8 episode. The untrained-input sentence beside C2.1 fires ("When the share is non-zero in `tier1-v1`"), and round 5's normaliser artefact returns in S8.
  - **Either way** a fixed sentence lands beside H2's primary comparison because of S8 runs, not the free-regime runs C2.1 reads. Deciding at analysis time which clause "really" applies would be a forking path. After the freeze, fixing it is a deviation.
  - **The episode record cannot settle it.** Only 5.1's outcome field `pricing_regime` separates S8 episodes from C2.1's, and 4.3 does not say to scope by it.
  - **What would clear it.** A clause in 4.3 and in 11.2's row, recorded by a decision or a ledger note against D-0159. It would say:
    - for this rule, an "unvaried" world also means the free regime, so S8's constrained-regime runs count as varied and `pricing_regime` is in `C` by rule;
    - the `tier1-v1` consequences, shares and both C2.1 sentences read only the free-regime episodes that C2.1 reads;
    - S8's held-input days are expected on every day and are reported with S8.

    T2.6's list and T3.6's check should cite the same clause. D-0159's wrong-if needs the same scope.
  - The fix is a few sentences. I mark it blocking because it is a definition and a fixed consequence in the pre-registration that disagree on the primary campaign, which is exactly what the freeze would otherwise lock in.
- [major] **M1. For an input in `C_run`, the count tells how often it moved but not how much that moved the action. 4.3's own "Why" says the effect is set by the initialisation, epsilon or the clip.**
  - 4.3 leaves the normalisation of inputs outside `C`, `C_run` included, to attempt 0. Under a running mean-and-std normaliser, an input with zero training variance is divided by sqrt(epsilon). So the first unit of stock in a never-filled deep age bin reaches the clip, and it meets first-layer weights that never received a gradient.
  - This is the round-5 artefact, now moved from held inputs to `C_run`. The demand-level-down levels are the likely place, as I argued in round 6. There `untrained_input_days` can be well above zero, and a share printed beside the curve cannot tell a reader whether the policy's orders on those days were learned or an artefact.
  - I accept that D-0159's choice not to hold `C_run` is right: holding it would blind the policy to real stock.
  - Please answer in writing, with the text that registers it, one of these:
    - whether attempt 0's hashed file must fix a scale floor in raw units for inputs in `C_run`, or a structural scale such as `capacity` for stock inputs, so that a move cannot reach the clip through epsilon;
    - if not, whether 8.6 and 13.1 will say that the share bounds frequency, not effect.
- [minor] **m1. `untrained_input_days` is per input, so it misses new combinations.**
  - Under the shared layout, at the longer-shelf-life levels a perishable's stock reaches ages beyond its book `shelf_life`. That combination never occurred in training, but each age bin did vary, through non-perishables. So the share can be 0 where the policy is outside its training distribution.
  - 13.1's limitation, or 8.6's share sentence, should say that the count measures new values of single inputs, not new combinations.
- [minor] **m2. 13.5's wording "a SKU's margin also sets its price response" runs against env_spec 5.2, where the unit cost is derived from b_hat.** "A SKU's margin and its price response are tied (each SKU's elasticity is the inverse of its margin)" says the same thing in the right order. Cosmetic.
- [minor] **Round-6 findings closed, checked in the text:**
  - **B1, the held set.**
    - `C` is structural and held before any normaliser.
    - Age bins, list price and unit cost can never be held, so the network is never blind to stock on the shelf.
    - `C_run` is counted at nominal and at every level, demand-level-down included, beside each H4 curve.
    - The freeze check is two-sided.
    - What remains is B1 above, on `pricing_regime` alone.
  - **B2, the margin sentences.** Both tails are unsigned. D-0160 withdraws D-0158's reason, and the paragraph's component signs match the arithmetic.
  - **M1, S8 and S9.** 7.5 now says what S8 and S9 measure for the trained policies, and the case-pack variant is stated as seen.
  - **m14, L20.** L20 states the capacity-clip bound, the class split and the oscillation.
  - **m15.** D-0160 states the likely outcome without a sign.
- [minor] **No change to bounds or censoring.** The delta leaves the formulas of 4.5, 4.9 and 4.10, the oracle's information and the observation's contents alone. The hold removes information from one arm at evaluation and adds none to any arm, so the bound argument and censoring parity I accepted earlier still hold.
- [minor] **On the brief.** The package and the cover note again call 7d5ac99 "the commit to sign ... unless round 7 changes a document". That is a presumption written before the verdicts. The cover note's "check two things in particular" points me to places to look; it does not summarise the work in place of the evidence. I judged from the diff and the spec.

## Questions
1. (B1) Are S8's constrained-regime episodes on `P_test` "unshifted, unvaried" worlds for 4.3? If not, where is that written? If they are, how is `pricing_regime` in `C` under 4.3's condition, and why do 4.3's `tier1-v1` consequences and D-0159's wrong-if not fire on them?
2. (B1) Do the `tier1-v1` held-input and untrained-input shares, and the two sentences beside C2.1, read only the free-regime episodes that C2.1 reads? Which line says so?
3. (M1) What bounds the effect on the action of an input in `C_run` that moves at evaluation, under attempt 0's normaliser? Will attempt 0 be required to fix a scale floor or a structural scale for such inputs, or will 8.6 and 13.1 say that the share bounds frequency and not effect?
4. (m1) Will 13.1 say that the untrained-input count detects new values of single inputs but not new combinations, such as perishable stock older than its book shelf life?

## Verdict
revise. Round 7 closes what I raised in round 6. The held set is now structural and held before any normaliser, and I verified its members against the spec's order of events, observation and variant rules. Stock on the shelf and data-dependent prices can no longer be blanked, the learner's own gaps are counted at every level, and the margin sentences no longer assert a sign that the Lerner tie contradicts. One new contradiction stands in the very rule that was rewritten. S8 runs the unshifted test worlds under the constrained regime inside `tier1-v1`, so `pricing_regime` is either outside `C` by 4.3's own condition or, if held as listed, triggers 4.3's fixed "bug, deviation, sentence beside C2.1" consequence on the primary campaign by design. A few sentences fix it: S8 counts as varied for this rule, and the C2.1 consequences read the free-regime episodes only. Leaving it would force a post-hoc choice after the freeze. I would pass on that clause, with a written answer to M1 and to the questions.
