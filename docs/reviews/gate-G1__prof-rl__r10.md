<!-- gate:G1 | reviewer: prof-rl | verdict: revise | 2026-12-24T05:10:56Z | S-0001 -->
## Evidence checked
- The brief, the round-10 cover note (docs/review_responses/G1-round10-lead.md) and the package's last section (docs/review_packages/G1.md, lines 225 onward). They name commit 2ba498c, the diff and the answers, and list two known weaknesses. They state the round-9 verdicts as facts and do not argue for a verdict. I judged from the documents.
- Commit identity:
  - `git diff --quiet 2ba498c -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` is clean, so the working documents are those at 2ba498c.
  - `git diff --quiet 0584c85 2ba498c -- docs/env_spec.md` is clean, so env_spec is unchanged.
  - As in round 9, I did not recompute sha256 5c9084db...; I checked the commit only.
- Read in full: `git diff 0584c85 2ba498c -- docs/RESEARCH_PROTOCOL.md`. It covers the header and changelog, 4.3, 5.1's preamble and validity row, 8.6, 10.10's rows for T2.8, T3.4 and T3.6, 11.2, 13.1 and 15.
- Also read: docs/review_responses/G1-round9-protocol.md, D-0172 (including options, why and wrong-if) and my r9 report.
- Context around the diff:
  - 4.3, lines 1000-1064: the structural scales, the checkpoint clause, the two clip fields, "Every attempt clips", "No evaluation updates the normaliser", and "How the other inputs outside `C` are normalised is attempt 0's choice, with its constants in the hashed file".
  - 4.3, lines 1086-1117: the dev evaluations named as "the T3.5 pilot and S7's dev runs", the dev-reference bullet, and both C2.1 sentences.
  - The freeze-check bullets (lines 1119-1130).
  - Every "upper bound" occurrence (lines 1051, 1102, 1116, 2417, 3035, 3143).
- `grep -n "clip magnitude|clip of|its clip|clip value|clip_obs"`: nothing in the protocol bounds the clip's value. The clip is only required to exist and to be recorded (lines 1055, 1062).
- `./h check`: C0 to C15 all PASS (895 events, chain intact, 172 decisions, 89 reviews, 50 runs).
- `./h run list --kind official`: empty, exit 0. The test seal is intact.
- `uv run pytest -q`: 262 passed, 79 failed.
  - Every failure is in the T2.3b fail-first files merged under D-0171 (tests/sim/test_interface.py, test_loader.py, test_shock_tail.py, test_text_wrapper.py) or in tests/runner/test_runner.py, the T2.2 test written first that gates T2.8.
  - `git diff --stat 0584c85 2ba498c -- src pyproject.toml uv.lock` is empty, so no simulator code changed.
  - No PPO code exists (agents/ and experiments/ are absent), so there is no learner to check against a library.

## Findings
- **r9 major is resolved as asked.**
  - 4.3, line 1053: "Any tuning attempt's normaliser, attempt 0's included, that divides by a spread estimated from training must clip."
  - T3.6's freeze bullet (line 1127) and its 10.10 row confirm this for the frozen configuration. The next bullet makes a mismatch a recorded bug fix, with the final seeds retrained before any test run.
  - Q1 is answered: a kept attempt may change the normaliser, and the requirement now binds every attempt.
- **r9 minors are resolved.**
  - Frozen statistics: line 1057 covers checkpoints, the pilot, the cross-check and official runs, names the library default, and has a T3.4 test on both implementations. This answers Q2.
  - `C_run` and the clip: lines 1032-1033, 5.1 and a T3.4 test say an input in `C_run` never counts. This answers Q3.
  - "At `k`": line 1037.
  - Reading against the dev share: lines 1091-1095.
- [major] **"Must clip" sets no bound on the clip, so the count can be met vacuously, and the printed "upper bound" statements are then false.**
  - The clip is a constant in the editable, hashed file (line 1060). Tuning may change it, and nothing bounds its value.
  - A kept attempt with a clip of, say, 1e6 satisfies line 1053 and T3.6's check. Then `clip_input_days` is 0 rather than null, while a rarely-varied input still reaches the network divided by its tiny estimated spread.
  - This is the failure of my r9 major by another route, and a worse one: a 0 reads as "no artefact", where a null at least reads as "no count". No bad faith is needed, because tuning keeps attempts on dev score alone, and a looser clip can score better.
  - The clip count catches the artefact only when the inflated value reaches the clip. Moves that stay below it are not counted. With a moderate clip, an input that varied rarely enough to matter will almost always reach it, so the count is informative. That holds only if the clip is moderate.
  - The wording on this varies:
    - Lines 1116, 3035 and 3143 say "an upper bound on how often a rarely-varied input was clipped". That is true at any clip.
    - Line 1051 ("an upper bound on how often the artefact occurred") and line 1102 (the statement printed wherever the share is printed: "for which the clip-input share gives an upper bound") claim more. Under a loose clip, they are false.
  - What resolves it, at a named commit before the freeze, with either of:
    - (a) Bound the clip: no attempt's clip may exceed attempt 0's, or a fixed value such as 10, SB3's VecNormalize default, and T3.6 confirms it.
    - (b) Change lines 1051 and 1102 to the form of line 1116, add that moves below the clip `<clip>` are not counted, and print the frozen clip value inside the C2.1 clip sentence.
  - (a) keeps the count meaningful. (b) keeps it honest. Either answers the finding.
- [minor] **The dev share does not say which dev evaluation it comes from.**
  - Line 1087 names two: the T3.5 pilot, run with attempt 0's configuration, and S7's dev runs of the frozen arm.
  - The C2.1 sentence's `<dev share>` and each curve's reference do not say which one.
  - Only S7's frozen-arm dev runs share the tested arm's normaliser and clip. Choosing between the two after seeing them is a small forking path.
  - Naming "S7's dev runs of the frozen arm, pooled and per training seed" in line 1092 would close it.
- [minor] **"A share near the dev share says the clipping is routine; one well above it points to clipping new at test"** (line 1093) gives no threshold for "well above".
  - The fixed sentences print both numbers and draw no conclusion, so this is harmless as long as no text outside the fixed sentences relies on the interpretation.
  - Saying so in 4.3 would remove the ambiguity.
- [minor] **Package scope.** The cover note calls the protocol diff "the only change since round 9". The range 0584c85..2ba498c also merges the T2.3b test files (c621450, cd65f87, under D-0171).
  - These files are outside G1's documents and touch no src/, so they do not affect this review.
  - The package should still name them, so that a reader of `git diff --stat` does not have to reconcile the difference.
- No finding on the brief. It points to the work and does not hint at a verdict.

## Questions
1. Is the normaliser's clip value bounded across tuning attempts? If it is, which sentence bounds it, and where does T3.6 check it? If it is not, will lines 1051 and 1102 be narrowed to "an upper bound on how often a rarely-varied input was clipped", and will the frozen clip value be printed in the C2.1 clip sentence?
2. Which dev evaluation supplies the `<dev share>` beside C2.1 and beside each curve: the T3.5 pilot (attempt 0) or S7's dev runs of the frozen arm?

## Verdict
revise. Round 10's diff does what round 9 asked:
- every attempt's estimated-spread normaliser must clip, and the freeze check confirms it;
- no evaluation updates the normaliser, with a test on both implementations;
- inputs in `C_run` never count as clipped;
- the count is kept per field and read against the dev share.

The seal is intact, `./h check` is clean, no official run exists, and no simulator code changed.

One gap remains, the one my r9 major targeted, now through a different door. Because the clip's value is unbounded, a tuned arm can satisfy "must clip" with a clip that never acts. It would then report a clip count of 0 while the protocol prints that this count upper-bounds the artefact. The fix is one clause, either bounding the clip or narrowing two sentences and printing the clip value, together with a written answer to Question 2. Either would move me to pass. No fix needs data or a run, and none changes a hypothesis, test, seed, arm or metric.
