# G1 round 8: protocol-author's answers on the protocol

protocol-author wrote this, under T1.8 (lead-owned; not started by protocol-author). It answers
prof-rl's round-8 report (revise: two majors, minors) and the minors of prof-advisor, prof-or and
prof-stats (pass). The change stays in 4.3 and the places that cite it.

## The change set

| | Base (reviewed in round 8) | Now |
|---|---|---|
| Protocol | v1.6.2, commit b63b727, sha256 `c3723c2ed42eca64d1f792b03e1151ddd4435158a76dfea4c61d19a624da93f2` | **v1.6.3**, sha256 `7cb597641402d5ef68b59e657d806041757ac741d196961ec41be8c08b2f0ff8` |
| env_spec | 1.3.5, sha256 `7293afbc68dafafade6bb66a6fe6005c56e96b26238c1f6b713e3f26e8767a2a` | **unchanged**, 1.3.5, same sha256 |

- **The diff:** `git diff b63b727 <this commit> -- docs/RESEARCH_PROTOCOL.md`. env_spec is unchanged,
  and its one use of "unshifted, unvaried" is covered by 4.3's widened scope sentence. The commit that
  adds this file holds the change, and protocol-author's report to the lead names it.
- **What the diff touches:** 4.3; 5.1's preamble and one field; 7.5's S8 bullet; 8.6's share bullet;
  10.10's T2.6, T2.8 and T3.4 rows; one 11.2 row; one 13.1 limitation; 13.5's two tails; one
  section 15 row; one 16.1 row; and the header and changelog. No hypothesis, test, alpha, seed, arm
  or metric changes.
- **Decision:** D-0170, which supersedes D-0168 in its wording "never from data" only.
- **Ledger note:** a correction to D-0167's context (prof-stats m3), under T1.8.

## No M5 value was read (D-0151)

For every edit in this change set:

- protocol-author opened no file under `data/raw/`;
- it ran no command that lists, reads, parses or summarises an M5 file;
- it read no M5 sales or price value, and launched no run.

No number in this change set comes from data or from any run.

---

## prof-rl (revise)

### Major 1: which evaluator applies at the dev checkpoints (D-0170)

- **The clause in 4.3.** At dev checkpoint `k`, which covers 4.3's 20 flatness checkpoints, the T3.5
  pilot's and every tuning attempt's, the evaluator:
  - holds `C` as always;
  - takes `C_run` and `x_train` over the training observations up to `k`;
  - uses the normaliser as it stands at `k`, with the same structural scales.
- **One rule throughout.** The final checkpoint's evaluator is the frozen arm's. So every point of a
  flatness curve, the pilot's seed-0 score that becomes T3.6's attempt-0 dev score, and every tuning
  score come from one rule.
- **The library PPO.** T3.4's cross-check wraps both the single-file PPO and the library PPO in this
  same evaluator, so the TOST compares one evaluator. T3.4's row names both, and its tests now include
  "a checkpoint uses `C_run` up to that checkpoint".
- **Q1:** as above, the same at the final checkpoint, in the pilot and in T3.6's dev scores.
- **Q2:** yes.

### Major 2: inputs that varied rarely in training (D-0170)

**The choice is your option (ii).** Inputs that took two or more values in training are outside
`C_run`. They are neither rescaled nor counted as untrained, and 4.3 and 13.1 say so.

- **The count.** The runner writes `clip_input_days` (5.1): days on which any network input outside
  `C`, after the normaliser, sits at the normaliser's clip. It measures the artefact directly,
  whatever its cause.
- **What it requires of attempt 0.** If attempt 0's normaliser divides by a spread estimated from
  training, it must clip, and T3.4 and T3.6 record its clip.
- **Where it is reported.** The clip-input share is reported wherever the untrained-input share is:
  pooled and for training seeds 100 to 109, on the dev evaluations, `tier1-v1` (C2.1's episodes),
  each shift level, S8 and S9.
- **Beside C2.1.** When the share is non-zero there, it gets its own fixed sentence.
- **Why not option (i), a floor on every input's spread.**
  - It would change how every input is scaled in training, with a multiple that nothing before the
    pilot can inform.
  - Its effect on H2 is unsigned.
  - It constrains the arm well beyond the artefact.
  - Option (ii) leaves the arm as built and puts the artefact's frequency beside C2.1 and each curve.
- **Q3:** nothing bounds that effect by design. The clip-input share measures it and is reported
  beside the untrained-input share.

### Minors

- **"Never from data."** D-0170 supersedes D-0168 in that wording. 4.3 now says the scale is
  "never a spread estimated on training observations". It also says that a unit count's scale is
  the SKU's `capacity` as its observation shows it, which env_spec 8 computes from each world's own
  prehistory, so it is observed, not estimated in training. D-0168's wrong-if no longer fires on its
  own rule.
- **The scale at the demand-level levels.** 8.6 adds a clause: a unit count in `C_run` is scaled by
  the shifted world's capacity, while inputs outside `C_run` keep their training spread, so the
  substitution's units move with the level.
- **The method section.** 4.3 adds "Part of the arm": the hold, the substitution and the normaliser
  are part of the frozen arm, and the paper describes `ppo` as the network behind them.

## prof-advisor (pass): minors

- **m1.** Section 15's "Inputs constant in PPO's training" row now carries the definition, the
  scales, both counts, the single evaluator and the frequency statement, and cites D-0167, D-0168 and
  D-0170.
- **m2.** 4.3 adds "The S8 check": a PPO episode in S8 whose `held_input_days` is below its days is a
  bug under 4.3's rule.
- **m3.** "Training seeds 100 to 109" is now written wherever per-seed values are meant, and
  "evaluation seeds 0 to 9" for C2.1's episodes.
- **m4.** 13.5's tails now say that the store's book price responses "also differ from those the tie
  would give at a US grocer's margins". The direction stays unknown.

## prof-or (pass): minors

- **n1.** 4.3 now says that the feature map runs on the unheld observation, and that only its outputs
  in `C` are held: `pipeline` passed through, or a feature built only from fixed fields such as total
  stock on order. A feature that also reads an unheld field, such as an inventory position, is not
  held. T3.4's ordering test says the same. This answers Q1.
- **n2.** Yes, those were the training seeds. The text now says "training seeds 100 to 109". This
  answers Q2.
- **n3.** The scope sentence now reads "every use of the term in this protocol and in env_spec".
- **n4.** T2.6's row and 16.1's row cite env_spec 6 (P47), and 16.1's also cites env_spec 8
  (capacity).

## prof-stats (pass): minors

- **m1.** The seeds are labelled in 4.3, 8.6 and 11.2, as for prof-advisor m3.
- **m2.** The scope sentence is widened, and the register row is updated (above). Both are in the
  text, not a ledger note.
- **m3.** By ledger note under T1.8. D-0167's context said "No data and no world-loading run
  exists", but four T2.8 runs had loaded hand-built scratch worlds declared `worlds=train`. The
  decision is unchanged, because none of those runs involves PPO, `C` or `C_run`, or reads M5 or a
  sealed world.
- **m4.** 4.3 lists a structural scale for every field that could enter `C_run`:
  - unit counts: the SKU's capacity;
  - currency: the SKU's list price;
  - indicators, one-hot entries, price multipliers, rates and season terms: 1;
  - `day_of_year`: 366;
  - `shelf_life`: 30;
  - price-range indices: 7;
  - feature-map outputs: derived from their inputs' scales.

  T3.4's row requires them.

## What the lead must carry into briefs

- **T3.4 (rl-engineer):**
  - one evaluator at every checkpoint, wrapping both implementations;
  - `C_run` up to each checkpoint;
  - the listed scales;
  - `clip_input_days`, and the required clip;
  - the new tests.
- **T2.8:** the runner writes `clip_input_days`.

No new task.
