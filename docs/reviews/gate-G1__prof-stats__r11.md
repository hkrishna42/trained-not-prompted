<!-- gate:G1 | reviewer: prof-stats | verdict: pass | 2026-12-24T05:26:34Z | S-0001 -->
## Evidence checked
- The package `docs/review_packages/G1.md` ("Rounds 5 to 11" section, line 229) names commit be73a69. I also read the lead's round-11 cover note `docs/review_responses/G1-round11-lead.md`, the answers `docs/review_responses/G1-round10-protocol.md`, D-0174 and D-0175 in full, and my round-10 report `docs/reviews/gate-G1__prof-stats__r10.md`.
- Commit identity. `git log 2ba498c..HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` shows one commit, be73a69. At be73a69 and at HEAD the protocol blob is 7e5edad0 and the env_spec blob is 80d88bc5; at 2ba498c they were ea319235 and ad8de61f. `git status --short` on both documents is clean. As in earlier rounds, I rely on git blob identity and not on the quoted sha256 values, because the guard does not let me run `shasum`.
- I read the whole protocol diff, `git diff 2ba498c be73a69 -- docs/RESEARCH_PROTOCOL.md`: header, changelog, 4.3 (the clip-field wording, "at most at 10", the S8 check by cause, the share list, "The reference, and how it is read", the C2.1 clip sentence, T3.6's freeze check), 5.1's validity row, 5.5, 8.6, 9.4, 10.10 (T3.4, T3.6, T4.5), 11.2, 13.1 and section 15. I also read the whole env_spec diff (header, decision table, changelog, 14.2).
- Against the source of the reference:
  - S7 (lines 1925 to 1928) gives the 10 final seeds on the same dev pairs;
  - line 2085 and line 2844 give the 30 dev pairs (6 dev worlds, seeds 1000 to 1004);
  - lines 976 to 977, line 3046 and D-0095 give the frozen arm as the final checkpoints of seeds 100 to 109, with no checkpoint selection and no early stopping.
  So "the same frozen checkpoints, normaliser and clip run there as at test" is correct, and the reference is like for like.
- Against 10.6 (line 2929 on), for the S8 route: every official run is redone, and tuning is stale unless a decision reviewed by prof-rl says otherwise. The new S8 text matches this.
- `grep -i "routine|in-distribution|well above|occurred"` on the protocol finds only "not in-distribution" (lines 86 and 1134). The response's claim that "routine" is gone is true.
- `grep order_clips|price_clips`: the two counts are reported as secondary validity metrics (5.5, 9.4, H*'s clip rate in 4.10). No hypothesis, test or exclusion rule reads them, so D-0178's redefinition changes no confirmatory quantity.
- `./h check`: 16 PASS, no FAIL (C2: 178 decisions; C3: 97 reviews; C4: 50 runs). `./h run list` shows no run since round 10; the last three are the T2.3b smokes. No number in the diff comes from a run. T3.4 and T3.5 have not started, so the clip ceiling binds attempt 0 before any attempt-0 hash exists.
- `./h gate status` lists no round-11 report yet, and I opened no other reviewer's round-11 report.
- About the brief. The cover note points to the diff and the answers, and lists four known weaknesses. "One decisive change to close the clip-count question" describes what the lead asked of the author. It does not ask me for a verdict, and I judged from the artefacts.

## Findings
Round 10 items, each checked in the text:
- M1 is closed. 4.3's "The source" bullet fixes `<dev share>` everywhere, the C2.1 sentences and 8.6's curves included. It is the frozen arm's share on S7's dev pairs (6 dev worlds, seeds 1000 to 1004, training seeds 100 to 109), pooled and per training seed. The pilot is reported but "never the reference". 8.6, 11.2, 13.1 and section 15 cite the same source. D-0174's wrong-if names the failure exactly: a reference taken from the pilot or from pooled runs.
- M2 is closed through option (a):
  - 4.3 now says that dev is the train stores on a later, disjoint window with a new draw, that it is not in-distribution, and that the dev share can itself contain the artefact;
  - a test share near the dev share means only "no more clipping at test than on that held-out window", and it "does not separate the artefact from clipping training saw";
  - no threshold is set, and both shares are printed with the per-seed range.
  This is what the comparison can support. Declining option (b) is acceptable, because the text no longer makes the inference that (b) would support.
- m1 is closed. 4.3, 8.6, 13.1, 11.2 and section 15 now bound "how often a rarely-varied input was clipped", and they add that moves inside the clip are not counted. The ceiling of 10 normalised units, tested in T3.4 and checked at T3.6's freeze, removes the case in which a loose clip makes both fields 0 by construction. The C2.1 sentence prints `<clip>`.
- m2 is closed. A fault in the observation follows 10.6 in full, and the fixed sentence says that every official run was redone. A fault in the mapping or the runner has its own route and sentence, and it is listed as a deviation.

New items:
- [minor] n1. "It may lean low ... the comparison then errs towards reporting test clipping as excess" assumes a direction that the design does not establish. Tuning selected configurations on NS, not on clip share, and the final seeds are fresh training seeds. The lean could be in either direction or absent. The sentence is hedged ("may"), and the descriptive rule draws no conclusion from it, so nothing depends on it. "May differ from a fresh window's" would be exact.
- [minor] n2. At a shift level, the excess over the unshifted dev share mixes the new store and window with the shift itself. The text says so ("the new store and window, or the shift level"). Each curve prints the share at every level, level 0 included, so the reader can separate the two. No change is needed. I note it so that the analysis (T3.8) does not attribute the whole excess to the shift.

No hypothesis, test, alpha, seed, arm, metric or comparison count changes in this diff. The reference comparison is descriptive and untested, so it adds nothing to the multiplicity count.

## Questions
None that block. For the record, and to be carried into T3.8's brief: the per-seed dev and test shares should be printed paired by training seed (100 to 109), not as two separate ranges, since each seed's dev and test values come from the same frozen checkpoint.

## Verdict
pass. Both round-10 majors are closed in the text:
- `<dev share>` now has one registered source, the frozen arm on S7's 30 dev pairs, per training seed. It uses the same checkpoints, normaliser and clip as at test, and the pilot is excluded by name.
- The reading rule claims only what a comparison with a held-out window of the train stores can show, with no threshold and no "routine".
The minors are fixed as well: the narrower wording with the inside-clip disclosure, a fixed clip ceiling that is tested and checked at the freeze, and S8 routed to 10.6 in full. The two new minors are wording notes on hedged, non-confirmatory sentences. The commit under review, be73a69, is identical in both documents to HEAD, `./h check` is clean, and no run produced any number in the diff. On the statistical design I would put my name to protocol v1.6.5 and env_spec 1.3.6 at be73a69.
