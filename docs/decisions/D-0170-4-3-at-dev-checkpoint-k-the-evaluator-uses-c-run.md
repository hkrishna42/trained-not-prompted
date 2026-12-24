# D-0170: 4.3: at dev checkpoint k the evaluator uses C_run and x_train taken over the training observations up to k and the normaliser as it stands at k, and the same evaluator wraps both implementations in T3.4's cross-check. Inputs that varied rarely in training are neither rescaled nor counted as untrained; instead the runner counts clip_input_days (days on which any normalised input sits at the clip), reported wherever the untrained-input share is. Each field's structural scale is listed in 4.3 and is never a spread estimated on training observations. Supersedes D-0168 in the wording 'never from data' only (prof-rl majors and minors, prof-stats m4, G1 r8)

- Date: 2026-12-24T04:48:22Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0168

## Context

G1 r8, prof-rl. (1) C_run is defined over a run's training observations, so it exists only at the end of training. But 4.3 evaluates dev NS at 20 checkpoints, whose Delta_flat decides E's doubling and the 'converged' label, and the pilot's seed-0 run gives T3.6's attempt-0 dev score. The protocol does not say which C_run, x_train and normaliser state apply at checkpoints 1 to 19, nor that the library PPO in the cross-check runs behind the same substitution. (2) An input that took two or more values in training, on a handful of observations, is outside C_run. It meets its tiny estimated spread and the clip at test, the same artefact, and it adds nothing to untrained_input_days. Minors: D-0168 says the scale is fixed 'never from data', but a unit count's scale is the SKU's capacity, which env_spec 8 computes from each world's prehistory sales and which the demand-level shift moves. So D-0168's own wrong-if ('a scale computed from data') fires on its rule. prof-stats m4: give a scale for every field that could enter C_run, currency included. No PPO code exists (T3.4 todo), and no M5 value has been read.

## Options considered

For (1): (a) C_run_k, x_train_k and the normaliser at k at each checkpoint, the same at the last checkpoint, in the pilot, in tuning and in the cross-check for both implementations; (b) substitute only at the final checkpoint. For (2): (i) a floor on every input's effective spread at a multiple of its structural scale, fixed now; (ii) disclose that rarely-varied inputs are neither rescaled nor counted, and count per episode the days on which any normalised input sits at the normaliser's clip, reported wherever the untrained-input share is; (iii) neither. For the scales: list one per field in 4.3, or leave the unnamed fields to attempt 0's file

## Decision

(a), (ii), and a listed scale per field. At checkpoint k: inputs in C held as always; C_run_k and x_train taken over training observations up to k; the normaliser as it stands at k; the same structural scales. The final checkpoint's evaluator is the frozen arm's, so the last point of each curve and every earlier point come from one rule. The cross-check wraps the single-file and library PPO in the same evaluator. 5.1 gains clip_input_days: days on which any network input outside C, after the normaliser, sits at its clip. If attempt 0's normaliser divides by a spread estimated from training, it clips, and its clip is recorded (T3.4, T3.6). The clip-input share is reported, pooled and per training seed (100 to 109), wherever the untrained-input share is, with a fixed sentence beside C2.1 when it is non-zero. 4.3 and 13.1 say that inputs which varied rarely in training are neither rescaled nor counted as untrained, and that the clip-input share measures that artefact directly, whatever its cause. Scales, listed in 4.3: unit counts by the SKU's capacity as its observation shows it (env_spec 10); currency by the SKU's list price as observed; indicators, one-hot entries, price multipliers, rates and the season terms by 1; day_of_year by 366; days of shelf life by 30 (P36's top); price-range indices by 7; a feature-map output by the scale the file derives from its inputs' scales. 'Never from data' becomes 'never from a spread estimated on training observations'.

## Why

(b) would make the last point of every flatness curve come from a different evaluator than the 19 before it, and it would leave epsilon and the clip acting at those 19, so Delta_flat, the doubling of E and the 'converged' label could move by an artefact. (a) uses at each checkpoint only what training has seen up to then, so no checkpoint reads the future. On (2): (i) imposes a training-time floor on every input, with a multiple no evidence before the pilot can inform; it changes how all inputs are scaled in training, with an unsigned effect on H2, and it constrains the arm's design beyond the artefact it targets. (ii) leaves the arm as built and measures the artefact directly, whatever its cause: a rarely-varied input, an input in C_run before its substitution applied, or a genuine extreme. Its frequency is printed beside C2.1 and each curve, as the untrained-input share is. (iii) leaves a known artefact unmeasured inside H2. The listed scales let T3.6's two-sided check confirm that no estimated spread is used for an input in C_run. Capacity and list price are read from the world's observation, so the rule uses nothing the policy cannot see.

## How we would know it was wrong

A flatness checkpoint, a pilot score or a cross-check score uses an evaluator other than the one stated; or a frozen checkpoint scales an input in C_run by a spread estimated on training observations; or the clip-input share is missing where the untrained-input share is printed; or the clip-input share beside C2.1 is non-zero and the paper attributes the trained policies' result on those days to learned behaviour without saying so.
