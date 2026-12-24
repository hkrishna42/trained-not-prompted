<!-- gate:G1 | reviewer: prof-rl | verdict: revise | 2026-12-24T04:57:19Z | S-0001 -->
## Evidence checked
- Brief and cover note (docs/review_responses/G1-round9-lead.md). They point to the package, the diff, the answers and D-0170. The round-8 verdicts are stated as facts, and three known weaknesses are listed. Nothing argues for a verdict. I judged from the documents.
- Commit identity:
  - `git diff --quiet 0584c85 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` is clean, so the working documents are those at 0584c85, the commit the package names.
  - `git diff --quiet b63b727 0584c85 -- docs/env_spec.md` is clean: env_spec is unchanged.
  - The guard refused `shasum` and `python3 -c`, so I did not recompute 7cb59764... or 7293afbc.... I verified the commit only.
- Read in full: `git diff b63b727 0584c85 -- docs/RESEARCH_PROTOCOL.md`. That covers the header and changelog, 4.3, 5.1, 7.5 S8, 8.6, 10.10 (T2.6, T2.8, T3.4), 11.2, 13.1, 13.5, 15 and 16.1.
- D-0170 in full, including its options and wrong-if. docs/review_responses/G1-round8-protocol.md in full. My r8 report.
- Context read around the diff:
  - 4.3's flatness rule (lines 891-903): 20 evenly spaced checkpoints, and `Δ_flat` over the last 10.
  - The frozen arm: "all 10 final checkpoints, as they stand at the end of training", with no selection (line 932).
  - 4.2's tuning scope: "only the arm's editable file" (line 856).
  - C's members at the G1 values: pipeline, lead_time, order_fee, holding_rate, disposal_rate, pricing_regime (lines 954-960).
  - The `C_run` definition (lines 989-992), the "Outside tuning" and freeze-check bullets (lines 1070-1079), and the library cross-check (lines 1086-1105).
- env_spec 10's observation table (lines 1005-1045), P06 (8 grid levels, so indices span 7) and P36 (top of range 30). I used these to check that 4.3's scale list covers every field that can enter `C_run`.
  - Store-level currency (`order_fee`) and days (`lead_time`) are in `C`, so they never need a `C_run` scale.
  - The list is complete for the registered layout.
- `./h check`: C0 to C15 all PASS (874 events, chain intact, 170 decisions, 83 reviews).
- `./h run list --kind official`: empty, exit 0. The test seal is intact.
- `uv run pytest -q`: 3 passed, 267 failed.
  - Causes: 254 are `ModuleNotFoundError: storegym` and 12 are `No module named 'experiments'`, in my un-synced invocation.
  - `git diff --stat b63b727 HEAD` touches no file under src/, tests/, pyproject.toml or uv.lock. The only code change is analysis/margin_band_estimate.py, 3 lines, a lint fix. So the change in count is my environment, not the diff.
  - agents/ and experiments/ do not exist, so no PPO code exists to check against a library.

## Findings
- **r8 major 1 (the checkpoint evaluator) is resolved.**
  - At checkpoint k, 4.3 now uses `C_run` and `x_train` over training observations up to k, and the normaliser as it stands at k. So no checkpoint reads the future.
  - The 20th checkpoint is the end of training. The frozen arm is the final checkpoints with no selection, so the final point and the frozen arm share one rule.
  - The pilot, tuning and the cross-check are named. T3.4's row wraps both implementations and adds the test "a checkpoint uses `C_run` up to that checkpoint".
  - This answers Q1 and Q2.
- **r8 major 2 is resolved in substance.** Option (ii) is adopted: disclosure in 4.3, 13.1 and 11.2, plus `clip_input_days` in 5.1. It is reported everywhere the untrained-input share is, with its own fixed sentence beside C2.1. Q3 is answered honestly: nothing bounds the effect by design.
- **r8 minors are cleared.** "Never a spread estimated on training observations" replaces "never from data", and capacity and list price are observed fields, so there is no leakage. 8.6 says the units move with the demand level. "Part of the arm" is in 4.3.
- [major] **The clip requirement binds attempt 0 only, so the frozen arm can lose the count that r8 major 2's resolution rests on.**
  - 4.3 (line 1025): "If attempt 0's normaliser divides by a spread estimated from training, it must clip". T3.4's row says the same, for attempt 0's record.
  - But the normaliser is in the editable, hashed file: "attempt 0's choice, with its constants in the hashed file".
  - T3.6 records the normaliser's constants "again for the frozen configuration", which presumes tuning can change them.
  - The "Outside tuning" bullet protects "the rule", meaning the hold. It does not say that a kept attempt's normaliser must clip.
  - T3.6's freeze check verifies `C` and records `C_run`, but it does not verify the clip.
  - So a kept attempt can switch to a running-variance normaliser without a clip, or drop the clip. Then `clip_input_days` is null by 5.1's "null if it has none".
  - A rarely-varied input then reaches the network divided by its tiny estimated spread, with no clip and no count. That is a worse version of the artefact.
  - 13.1's sentence "the clip-input share, reported beside it, measures the artefact they can cause" would then be false for the arm actually tested.
  - What resolves it: one clause, at a named commit, before the freeze. Every attempt's normaliser that divides by a spread estimated from training clips. T3.6's freeze check confirms this for the frozen configuration, and a violation is handled like any other freeze-check mismatch.
- [minor] **No sentence says that the normaliser's statistics are frozen during evaluation.**
  - "As it stands at k" and "the frozen checkpoint's ... normaliser" imply it, but nothing states it.
  - SB3's VecNormalize keeps `training=True` after load unless it is set otherwise. In the cross-check, the library arm would then update its statistics on evaluation observations, and an official run would update them on test observations.
  - One phrase in 4.3 would close it: no evaluation, dev or test, updates the normaliser. So would one T3.4 unit test, on both implementations.
- [minor] **The clip-input share can saturate.**
  - "Any network input outside `C`" on a day, over N x (A + 4H + ...) inputs, can be near 1 wherever heavy-tailed unit counts routinely sit at the clip. That happens in training too, where the response at the clip is trained.
  - The dev share is reported and serves as the in-distribution reference. 4.3 should say that the test and shift shares are read against it.
  - Optionally, an input-day share could be given beside the day share, so that a saturated day share still says something.
- [minor] **Inputs in `C_run` overlap with the clip count.**
  - After substitution, inputs in `C_run` are explicitly not clipped, but 5.1's definition covers "any network input outside `C`".
  - The text should say whether an input in `C_run` whose substituted value exceeds the clip magnitude counts in `clip_input_days`. It is already counted in `untrained_input_days`.
  - The substitution's base term reads "the normalised value it had at the end of training". At a checkpoint that should read "at k". The checkpoint clause implies this, but the base sentence does not say it.
- No finding on the brief.

## Questions
1. May a kept tuning attempt change the normaliser, its type or its clip? If yes, where does the protocol require the frozen configuration's normaliser to clip, and where does T3.6 check it? If no, which sentence forbids it?
2. During any evaluation (dev checkpoints, the pilot, the cross-check, official runs), are the normaliser's statistics fixed at their value at k, or at the end of training? Is a T3.4 test planned that fails if either implementation updates them?
3. Does an input in `C_run`, after substitution, count towards `clip_input_days` when its value lies beyond the clip?

## Verdict
revise. Round 9's diff does what round 8 asked.
- The checkpoint evaluator is now one stated rule from checkpoint 1 to the frozen arm, wrapping both implementations, so `Δ_flat`, E's doubling and the "converged" label cannot move by an evaluator change.
- The rarely-varied case is disclosed, with a direct count reported wherever the untrained-input share is.
- The scale list is complete for the registered fields.
- The seal is intact, `./h check` is clean, and no official run exists.

One gap remains. The count that resolves r8 major 2 exists only if the normaliser clips, and the protocol requires a clip of attempt 0 alone, while tuning may change the normaliser and the freeze check does not look. Since this commit is the pre-registration, the fix belongs in the text before Hari signs. A clause requiring every attempt's estimated-spread normaliser to clip, confirmed in T3.6's freeze check, at a named commit, together with written answers to Questions 1 to 3, would move me to pass. The minors are at the author's discretion. No fix needs data or a run, and none opens a forking path.
