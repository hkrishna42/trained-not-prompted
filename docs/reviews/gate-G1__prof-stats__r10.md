<!-- gate:G1 | reviewer: prof-stats | verdict: revise | 2026-12-24T05:10:57Z | S-0001 -->
## Evidence checked
- The package `docs/review_packages/G1.md`, last section, naming commit 2ba498c (protocol v1.6.4; env_spec 1.3.5 unchanged). The lead's cover note `docs/review_responses/G1-round10-lead.md`, the answers `docs/review_responses/G1-round9-protocol.md`, D-0172 in full, and my round-9 report `docs/reviews/gate-G1__prof-stats__r9.md`.
- Commit identity. `git log 0584c85..2ba498c -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` shows the one commit, 2ba498c. The protocol blob is ea319235 at 2ba498c and at HEAD (13aceef). The env_spec blob is ad8de61f at 0584c85, 2ba498c and HEAD, so env_spec is unchanged. `git status --short` on both documents is clean. As in earlier rounds, I rely on git blob identity, not on the quoted sha256 values; the guard did not let me run `shasum`.
- I read the whole diff, `git diff 0584c85 2ba498c -- docs/RESEARCH_PROTOCOL.md`: header, changelog rows, 4.3 (scale list, the two clip fields, "every attempt clips", frozen statistics, the S8 check, the dev-share reference, both C2.1 sentences, T3.6), 5.1's preamble and validity row, 8.6, 10.10 (T2.8, T3.4, T3.6), 11.2, 13.1 and section 15. The rest of the commit range is test code from T2.3b and harness output, not protocol text.
- Context for the new reference. 3.3 (windows: the dev window is days 1,374 to 1,553; the test windows are 1,582 to 1,941), 3.2 and line 593 (3 test stores, 6 train-and-dev stores), L1 and L2 (lines 722 to 729), "What held out means" (line 3038), S7 (line 1870: PPO's dev scores come from the tuning seed and from the 10 final seeds on the dev pairs), the pilot's seeds 0, 1 and 2 on attempt 0 (line 1644), and 10.6 (line 2871).
- 4.3's G1 list of `C` (lines 972 to 975) includes `lead_time` and `order_fee`, so the claim answering my round-9 m3 is correct.
- `./h check`: 16 PASS, no FAIL (C2: 172 decisions; C4: 50 runs). `./h run list`: 3 runs since round 9, all T2.3b test smokes (R-20261224-050418-95792a, R-20261224-050448-4b6e06, R-20261224-050507-7cec84). None is official, none involves PPO, and the diff contains no number from any run. `./h task show T2.3d`: the S8 regime test exists as a G2 task (test-engineer, reviewed by prof-or).
- `./h gate status` shows that prof-advisor has filed round 10. I did not open that report before filing this one.
- About the brief: the cover note points to the artefacts and lists the known weaknesses. Its round-9 verdicts match the filed headers (prof-stats and prof-or pass; prof-advisor, prof-rl and the integrity-auditor revise). It does not ask for a verdict or hint at one.

## Findings
My round-9 minors:
- m2 is fixed: 5.1 now says "evaluated checkpoint's".
- m3 is fixed: `order_fee` and `lead_time` are in `C`, as listed at lines 974 and 975.
- m1 is fixed in 13.1, 11.2, section 15 and the C2.1 sentence, but not in 4.3 (see m1 below).

The per-field input-days unit, the exclusion of `C_run` from both clip fields, "every attempt clips" and the frozen normaliser statistics are sound. They make the count defined for the arm actually tested, and they remove a route by which evaluation could learn from dev or test observations. No hypothesis, test, alpha, seed, arm or metric changes, so the number of comparisons stays as it was.

The new dev-share reference is where the problems are.

- [major] M1. **`<dev share>` has no single registered source.**
  - 4.3 (line 1087) defines the dev evaluations as "the T3.5 pilot and S7's dev runs". Line 1094 prints "the dev shares" beside the C2.1 sentences.
  - There are three candidates:
    - the pilot: attempt 0, training seeds 0 to 2;
    - S7's tuning-seed run: seed 0, the kept attempt;
    - S7's 10 final seeds: 100 to 109, the frozen arm.
  - A kept tuning attempt may change the normaliser and its clip (prof-rl r9 Q1, answered yes). So the pilot's share can be taken under a different clip from the test share it would sit beside.
  - This is the same kind of defect as prof-advisor's r9 M1: a field in a fixed sentence that is chosen at analysis time.
  - What would close it: one sentence that fixes `<dev share>`, here and beside each curve in 8.6, as the frozen arm's share on S7's dev pairs (6 dev worlds, seeds 1000 to 1004). It should be pooled and given per training seed, 100 to 109, so that it pairs with the per-seed test values. Also state that the pilot's share is reported but is never the reference.

- [major] M2. **The reading rule says more than the comparison can show.**
  - 4.3 (lines 1091 to 1094) and D-0172's "Why" say the dev evaluations are "in-distribution by construction". They say "a share near the dev share says the clipping is routine; one well above it points to clipping new at test".
  - Dev worlds are not training. They are the six train stores on a held-out window (3.3). So the dev share contains the same rarely-varied-input clipping that the count cannot separate from routine clipping.
  - Test worlds differ from dev worlds again, in store and window (3.3, line 593). So dev is not "in-distribution" for the C2.1 episodes either.
  - A test share near the dev share therefore shows only that clipping on test stores is no more frequent than on a held-out window of the train stores. It does not show that the clipping is routine, meaning seen in training. Only a training-time share could show that, and D-0172 rejected one because it "would need a new record".
  - "Well above" also has no threshold and no interval. The comparison is descriptive, and the text should say so.
  - The fixed C2.1 sentence itself is accurate: "This counts clipping that training may also have seen". The problem is only the reading rule that licenses "routine".
  - What would close it, either way:
    - (a) Reword 4.3 and D-0172's reasoning:
      - near the dev share means no more clipping than on a held-out window of the train stores, and it does not separate the artefact from routine clipping;
      - the excess over the dev share is clipping that the new store and window, or the shift level, added;
      - no threshold is set, and the comparison is descriptive, read with the per-seed range.
    - (b) Add the clip share on the final training rollouts as a second reference, which is what would support "routine". The normaliser already sees those observations.

- [minor] m1. **4.3's "upper bound on how often the artefact occurred" (lines 1050 to 1052) holds only for the clipped part of the artefact.** A rarely-varied input that meets a small spread and lands at a large normalised value below the clip is the same artefact, and it is not counted. With a wide clip, such as SB3's default of 10, the uncounted part can be large. The other places say it exactly: "how often a rarely-varied input was clipped" (the C2.1 sentence, 11.2, 13.1, section 15). 4.3 should use the same words. My round-9 wording, "bounds how often", was loose in the same way. T3.6's record of the clip value is printed beside the share, which helps the reader.

- [minor] m2. **"S8 is redone under 10.6" (line 1074) does not match 10.6.** 10.6 says "every official run is redone" and every affected tuning loop restarts. It has no carve-out for official runs. Either say that 10.6 applies in full, or name the decision and review that would limit the scope to S8's constrained-regime episodes. Otherwise a fault found in S8 would mean an unrecorded deviation from 10.6. Separately, the check reasons in one direction only: `held_input_days` below the episode's days shows a fault, but equal to the days does not confirm `pricing_regime`, since any input in `C` that moves fills the day. T2.3d's direct test covers this, so no change to the text is needed.

## Questions
1. Which dev evaluation fills `<dev share>` beside C2.1 and beside each 8.6 curve: pilot, tuning seed or the 10 final seeds? Is it given per training seed? (M1)
2. Will 4.3's reading rule be reworded, as in M2 (a), or will a training-time clip share be added, as in M2 (b)? If (a), confirm that the word "routine" no longer appears as a conclusion that the dev comparison licenses.
3. Under m2, does a fault found in S8 trigger 10.6 in full, or a scoped rerun under a named decision?

## Verdict
revise. The diff answers round 9's majors properly. Per-field input-days stay informative where the day share would saturate, inputs in `C_run` are excluded, every attempt's normaliser clips, and no evaluation updates it. I have no objection to any of that. The new reference, though, is underspecified and over-read:
- the fixed sentence's `<dev share>` can be filled from three different evaluations, one of them possibly under a different clip;
- 4.3 says that a share near the dev share shows routine clipping, when dev worlds are themselves outside training and differ from test in store and window.

Both are text fixes of a sentence or two, with no change to any hypothesis, test, alpha, seed, arm or metric. With M1 and M2 closed in the text, and m1 preferably too, I expect to pass.
