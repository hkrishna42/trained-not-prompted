# D-0172: The clip count is kept per field: 5.1 adds clip_input_days_by_field, the clipped input-days and the input-days of each env_spec 10 field (or feature-map output) outside C and C_run, which fills the C2.1 sentence's <inputs>. The test and shift shares are read against the dev share, which is printed beside the C2.1 sentence and each curve. The share counts clipping and bounds how often the rarely-varied-input artefact occurred, without measuring it. Every attempt's normaliser that divides by an estimated spread clips, which T3.6 checks; no evaluation updates the normaliser; inputs in C_run never count. Supersedes D-0170 in the clip count's unit, wording and scope only (prof-advisor M1, M2; prof-rl major and minors; prof-stats, prof-or minors, G1 r9)

- Date: 2026-12-24T05:03:17Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0170

## Context

G1 r9. prof-advisor M1: the fixed sentence beside C2.1 names <inputs>, but 5.1 records clip_input_days only as a count of days per training seed, so no registered field fills it, and naming the inputs would be chosen at analysis time. prof-advisor M2, with prof-stats m1, prof-rl minor and prof-or minor: a yes-or-no per day over roughly 9,000 inputs may sit near 1 everywhere. Routinely clipped inputs (sparse deep age bins, rare calendar indicators, heavy-tailed sales lags) clip in training too, so the day share cannot tell the rarely-varied-input artefact from routine clipping, and 'measures directly' overclaims. No argument made before data shows that the day share cannot saturate. prof-rl major: D-0170 requires a clip of attempt 0 only, while a kept tuning attempt may change the normaliser in the editable file, so the frozen arm could lose the count (null under 5.1). prof-rl minor: SB3's VecNormalize keeps training=True after load unless set otherwise, so an evaluation could update the statistics. prof-or and prof-advisor minors: an input in C_run bypasses the normaliser by substitution, and whether it counts is unstated. No PPO code exists, and no M5 value has been read.

## Options considered

For the unit: (a) clipped input-days and input-days per field, with the day count kept; (b) clipped SKU-days per field; (c) the day count only. For the reference: the dev share printed beside the C2.1 sentence and each curve, or the policy's final training rollouts, or none. For the clip: every attempt's normaliser that divides by an estimated spread clips, checked at T3.6, or attempt 0's only. Wording: 'counts' and 'an upper bound on how often', or 'measures directly'

## Decision

(a), the dev reference, every attempt, and 'counts'. 5.1 adds clip_input_days_by_field. For each env_spec 10 field, and each feature-map output, it records the clipped input-days (summed over days, the number of that field's network inputs outside C and C_run sitting at the clip) and the input-days (that field's inputs outside C and C_run times the episode's days). clip_input_days stays. The C2.1 sentence's <inputs> lists the fields with a non-zero share, each with its input-day share, and the sentence carries the dev evaluations' shares beside it. Test and shift shares are read against the dev share; each curve prints it too. 4.3 and 13.1 say that the share counts clipping, of which the rarely-varied-input artefact is one cause, so it gives an upper bound on how often that artefact occurred and does not measure it. Every tuning attempt's normaliser, not only attempt 0's, clips if it divides by a spread estimated from training. T3.6's two-sided check confirms it for the frozen configuration; a violation is a freeze-check mismatch, with the final seeds retrained before any test run. No evaluation (checkpoint, pilot, cross-check, official) updates the normaliser's statistics, and T3.4 tests this on both implementations. An input in C_run enters by substitution, bypasses the normaliser, and never counts in either clip field; T3.4's constructed-episode test pins it. At checkpoint k, the substitution's base term is the normalised value at k.

## Why

(c) cannot fill <inputs> and can saturate, so a reader would learn nothing from it. (a) fills the sentence from a registered field, so nothing is chosen at analysis time, and a per-field input-day share stays informative where the day share is near 1. (b) would lose the store-level fields and mix bins within a field. The dev share is computed anyway, and in-distribution by construction: a test share at the dev level says clipping is routine, and one far above it points to new clipping. Final training rollouts would need a new record. Requiring the clip of every attempt keeps the count defined for the arm actually tested. Freezing the statistics keeps evaluations from learning on dev or test observations, which would be a leak into the frozen arm. 'Counts' and 'an upper bound' say what the record can carry and no more.

## How we would know it was wrong

The C2.1 sentence names inputs not given by clip_input_days_by_field; or a test or shift share is printed without the dev share beside it; or a frozen configuration's normaliser divides by an estimated spread without clipping; or any evaluation changes the normaliser's statistics; or an input in C_run is counted in a clip field.
