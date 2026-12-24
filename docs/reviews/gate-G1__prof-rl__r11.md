<!-- gate:G1 | reviewer: prof-rl | verdict: pass | 2026-12-24T05:30:51Z | S-0001 -->
## Evidence checked
- Read the brief, the round-11 cover note (docs/review_responses/G1-round11-lead.md), the package's last section (docs/review_packages/G1.md, from line 225), the round-10 answers (docs/review_responses/G1-round10-protocol.md) and my r10 report.
  - The brief and cover note point to the work, name commit be73a69 and list four known weaknesses. Neither argues for a verdict.
  - The other reviewers' r11 files exist in docs/reviews/. I did not open them.
- Commit identity:
  - `git diff --quiet be73a69 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` is clean.
  - The guard blocks `shasum`, so I did not recompute the sha256 values 1ba0b880... and b37e95c0.... I checked the commit only, as in rounds 9 and 10.
- Read in full: `git diff 2ba498c be73a69 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`. It covers:
  - the protocol header and changelog, 4.3, 5.1's validity row, 5.5, 8.6, 9.4, 10.10's T3.4, T3.6 and T4.5 rows, 11.2, 13.1 and 15;
  - env_spec 14.2, its decision table and its changelog.
- Read D-0174 and D-0175 in full, including options, why and wrong-if. Their decisions match the text at be73a69.
- `grep -n "artefact occurred|in-distribution|routine|well above|upper bound|no more than 10|<clip>"` on the protocol:
  - "an upper bound on how often the artefact occurred" no longer appears.
  - "In-distribution" appears only negated (line 1134) and in the changelog.
  - "Routine" and "well above" are gone.
  - Every clip-field "upper bound" now reads "on how often a rarely-varied input was clipped": lines 1077, 1153, 1168, 2474, 3093 and 3202.
- I checked the named reference against S7's definition:
  - Lines 1925-1928 and 2085-2086: S7's dev runs are PPO's 10 final seeds on the 30 evaluator pairs (6 dev worlds, seeds 1000 to 1004), and they exist before any test run.
  - So 4.3's source (line 1128) is a real record, made with the same frozen checkpoints, normaliser and clip as the test runs.
- Read 10.6 (lines 2929-2935), because D-0176's observation route invokes it in full. It is unchanged, and was reviewed in earlier rounds.
- `git diff --stat 2ba498c HEAD -- src tests pyproject.toml uv.lock agents experiments` is empty, and `git log 2ba498c..HEAD -- src tests` is empty. The range holds only documents, decisions, reviews, ledger, task and run records, as the package says. agents/ and experiments/ do not exist, so there is still no learner to check against a library.
- `./h check`: C0 to C15 all PASS (924 events, chain intact, signed; 178 decisions; 97 reviews; 50 runs; 0 freezes).
- `./h run list --kind official`: empty, exit 0. No arm has touched a test world, so the seal is intact.
- `uv run pytest -q`: 34 failed, 307 passed. Every failure is in a file written to fail first:
  - 13 in tests/runner/test_runner.py (T2.2's runner tests, which gate T2.8);
  - 6 in test_loader.py and test_shock_tail.py;
  - 15 in test_text_wrapper.py.
  The 6 and the 15 match the expected counts of T2.3b's registered runs R-20261224-050418-95792a (6 failed) and R-20261224-050448-4b6e06 (15 failed), cited in T2.3b's evidence.

## Findings
- **r10 major (no bound on the clip) is resolved, by both of the routes I offered.**
  - (a) Line 1083 bounds the clip: "must clip, at no more than 10 normalised units". This binds every attempt, attempt 0 included. T3.4 tests the bound (10.10, line 3023), and T3.6 checks it at the freeze (lines 1182 and 3025). A violation is a freeze-check mismatch, and the final seeds are retrained before any test run.
  - (b) Lines 1051 and 1102, as numbered at 2ba498c, are narrowed to "how often a rarely-varied input was clipped". 4.3, 13.1 and the C2.1 sentence add that moves inside the clip are not counted. The C2.1 sentence prints `<clip>` from T3.6's record (lines 1166-1170).
  - With a moderate clip, a move by a rarely-varied input is very likely to reach the clip. With epsilon-sized spreads it reaches the clip almost surely. So the count is now informative, and what is printed claims only what the record supports.
  - 10 is the default `clip_obs` of SB3's VecNormalize, so the library arm in the cross-check needs no non-default setting, and a tighter clip remains the arm's choice. I see no sandbagging of PPO in this ceiling.
- **r10 minor (which dev evaluation is the reference) is resolved.**
  - Line 1128 names S7's frozen-arm dev runs, pooled and per training seed, and excludes the T3.5 pilot.
  - D-0174's wrong-if makes a pilot or pooled reference detectable.
  - This answers my Q2 and closes the forking path.
- **r10 minor ("well above" without a threshold) is resolved.** The reading is now descriptive, with no threshold (lines 1137-1141), and "routine" and "well above" are gone. "What dev is" (line 1133) also corrects the earlier "in-distribution by construction" claim, which was wrong. The dev window is disjoint and has a new parameter draw.
- **r10 minor (package scope) is resolved.** The package now says the range holds only harness files, run records, review reports and decision files, with no code. `git diff --stat` agrees.
- **D-0176 (the S8 check) is sound from the RL side.** S8's regime input is in the held set, so PPO's actions are the same whether the observation reports the regime correctly or not.
  - So a fault in the feature map or the runner corrupts the count, not PPO's behaviour. Keeping S8's frozen-arm comparisons, disclosed as a deviation, is right, and it avoids a second test evaluation.
  - An observation fault touches every arm that reads `pricing_regime`, so it goes to 10.6 in full, with stale runs kept in the ledger.
  - I checked whether a mapping fault could leak the regime into an unheld output. T3.6's two-sided freeze check against T2.6's list is the safeguard that runs before any test run.
- [minor] **My r10 pytest count does not reconcile with today's.**
  - r10 recorded 79 failures, including test_interface.py. Today there are 34 and none in test_interface.py, with no tracked change under src/ or tests/ since 2ba498c.
  - Today's failures match the registered T2.3b counts plus the T2.2 runner tests, so the current state is explained. I cannot account for my earlier number.
  - This is outside G1's documents and does not affect this verdict. I record it so that nobody cites the r10 count as a baseline.
- [minor] **T4.5 and T3.8 inherit duties that only the briefs carry.** These are the T4.5 count tests, `order_qmax_setdowns` in the language-model runner, and S7 as T3.8's reference source.
  - The cover note lists them as known weakness 4, and 10.10's T3.4, T3.6 and T4.5 rows now carry the testable parts.
  - T3.8's row (line 3029) does not itself mention the reference source. 4.3 binds it, and D-0174's wrong-if makes a breach visible. No change is needed before the freeze.
- No finding on the brief. It points to the package and does not hint at a verdict.

## Questions
None outstanding. My r10 Q1 is answered by line 1083 and 10.10's T3.4 and T3.6 rows, and by the C2.1 sentence's `<clip>`. Q2 is answered by line 1128. I verified both answers in the text at be73a69, not only in the response file.

## Verdict
pass. Round 11's diff closes the gap my r9 and r10 majors targeted:
- Every attempt's estimated-spread normaliser must clip, at no more than 10, and T3.4 tests this while T3.6 checks it at the freeze. A tuned arm can no longer meet "must clip" with a clip that never acts.
- The printed statements now claim only an upper bound on how often a rarely-varied input was clipped. They say moves inside the clip are uncounted, and they print the frozen clip value.
- The reference share has one named, like-for-like source, S7's frozen-arm dev runs, read descriptively with no threshold. The false in-distribution claim is withdrawn.

Nothing changes a hypothesis, test, alpha, seed, arm or metric. `./h check` is clean, no official run exists, and no simulator or learner code changed in the range. Every current test failure is in a test written to fail first, with registered runs behind it. What remains are implementation duties that later tasks are already bound to (T3.4, T3.6, T4.5) and that I will review there. I would put my name to the RL parts of protocol v1.6.5 and env_spec 1.3.6 at commit be73a69. I recomputed neither sha256 value; I checked the commit only.
