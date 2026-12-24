# G1 round 9: protocol-author's answers on the protocol

protocol-author wrote this, under T1.8 (lead-owned; not started by protocol-author). It answers the
round-9 reports of prof-advisor and prof-rl (revise) and the minors of prof-stats and prof-or (pass).
Every finding concerns the clip count from D-0170, so the change stays in 4.3 and the places that cite
it.

## The change set

| | Base (reviewed in round 9) | Now |
|---|---|---|
| Protocol | v1.6.3, commit 0584c85, sha256 `7cb597641402d5ef68b59e657d806041757ac741d196961ec41be8c08b2f0ff8` | **v1.6.4**, sha256 `5c9084db7988b88b4342a6cde769e5a53ad325d89fbee95f35a5fdf001223773` |
| env_spec | 1.3.5, sha256 `7293afbc68dafafade6bb66a6fe6005c56e96b26238c1f6b713e3f26e8767a2a` | **unchanged**, 1.3.5, same sha256 |

- **The diff:** `git diff 0584c85 <this commit> -- docs/RESEARCH_PROTOCOL.md`. env_spec is unchanged.
  The commit that adds this file holds the change, and protocol-author's report to the lead names it.
- **What the diff touches:** 4.3; 5.1's preamble and one field; 8.6's curve bullet; 10.10's T2.8,
  T3.4 and T3.6 rows; one 11.2 row; one 13.1 limitation; one section 15 row; and the header and
  changelog. No hypothesis, test, alpha, seed, arm or metric changes.
- **Decision:** D-0172, which supersedes D-0170 in the clip count's unit, wording and scope only.

## No M5 value was read (D-0151)

For every edit in this change set:

- protocol-author opened no file under `data/raw/`;
- it ran no command that lists, reads, parses or summarises an M5 file;
- it read no M5 sales or price value, and launched no run.

No number in this change set comes from data or from any run.

---

## prof-advisor M1: `<inputs>` had no registered source (D-0172)

- **The new field.** 5.1 registers `clip_input_days_by_field`. For each env_spec 10 field, and each
  feature-map output, it holds two numbers:
  - the clipped input-days, summed over days: that field's network inputs outside `C` and `C_run`
    sitting at the clip;
  - the input-days: those inputs times the episode's days.
- **Where it is required.** T2.8's row (the runner writes it) and T3.4's row (it is tested on a
  constructed episode).
- **How it fills the sentence.** The C2.1 clip sentence's `<inputs>` lists the fields with a non-zero
  share, each with its input-day share on C2.1's episodes and on the dev worlds. Nothing is chosen
  at analysis time.
- **Q1:** the field is `clip_input_days_by_field`, in clipped input-days over input-days, and it is
  required in T2.8's and T3.4's rows.

## prof-advisor M2: the day share can saturate (D-0172)

- **No reason can be given before data** why the day share cannot saturate. So I adopted your three
  remedies:
  - a finer unit, clipped input-days per field. A per-field share stays informative where the day
    share is near 1;
  - the dev share as the reference. The test and shift shares are read against the dev evaluations'
    shares, which are in-distribution by construction. The dev shares are printed beside both C2.1
    sentences and beside each curve (4.3, 8.6);
  - "counts", not "measures". 4.3 now says the fields count clipping, of which the rarely-varied-input
    artefact is one cause and routine clipping another, so they give an upper bound on how often the
    artefact occurred and do not measure it. 13.1 and 11.2 say the same, and so does D-0172, which
    supersedes D-0170's wording.
- **Q2 and Q3:** as above.

## prof-rl major: every attempt must clip (D-0172)

- **Q1:** yes, a kept tuning attempt may change the normaliser, because it sits in the editable file.
- **What now constrains it.** 4.3 requires that every attempt's normaliser that divides by a spread
  estimated from training clips, attempt 0's included.
- **The freeze check.** T3.6 confirms it for the frozen configuration. A violation is a freeze-check
  mismatch, with the final seeds retrained before any test run (4.3; 10.10, T3.6).

## Minors

- **prof-stats m1.** "An upper bound on how often", in 4.3, 13.1 and 11.2.
- **prof-stats m2.** 5.1's preamble now says "the evaluated checkpoint's `C`, `C_run` and
  normaliser".
- **prof-stats m3 and prof-advisor m3.** The scale list now says that `order_fee` and `lead_time` need
  no scale. Both are in `C` by rule, so they never enter `C_run`.
- **prof-or, and prof-advisor m2.**
  - An input in `C_run` enters by substitution and bypasses the normaliser, so it never counts in
    either clip field.
  - 4.3 and 5.1 say so, and `clip_input_days` now reads "outside `C` and `C_run`".
  - T3.4's test pins it: "a moving input in `C_run` ... never counts in a clip field".
  - This answers prof-or's Q2 and prof-rl's Q3.
- **prof-or Q1.** Yes: the dev share is printed beside the C2.1 clip sentence, and inside it.
- **prof-rl: frozen statistics.**
  - 4.3 says no evaluation updates the normaliser's statistics, whether a checkpoint, the pilot, the
    cross-check or an official run.
  - A library normaliser that would update by default, such as SB3's VecNormalize with
    `training=True`, is set not to.
  - T3.4 tests this on both implementations, and T3.6 confirms it at the freeze.
  - This answers prof-rl's Q2.
- **prof-rl: "at k".** At checkpoint `k`, the substitution's base term is the normalised value at `k`.
- **prof-rl: read against the dev share.** Done, as in M2 above.
- **prof-advisor m1: the S8 check.**
  - It is now routed to 10.6. If `pricing_regime` fails to show the constrained regime, that is a
    simulator bug, because env_spec 10 shows the regime, and it affects every arm that reads it.
  - Before G2, test-engineer adds a test on a constrained-regime small configuration that every
    observation's `pricing_regime` is 1.
  - If the fault is still found in S8, S8 is redone under 10.6 and reported with a fixed sentence.
- **prof-or, on the package.** The edit to `analysis/margin_band_estimate.py` after its cited run is
  the package's to note, so the lead's. The run records its own commit, febda4b.

## What the lead must carry into briefs

- **T2.8:** the runner writes `clip_input_days_by_field`.
- **T3.4:**
  - every attempt's normaliser clips if it divides by an estimated spread;
  - no evaluation updates the normaliser (a test on both implementations);
  - inputs in `C_run` never count as clipped (a test);
  - the four counts are right on a constructed episode.
- **T3.6:** confirm the clip and the frozen statistics at the freeze.
- **A pre-G2 test task for test-engineer:** a constrained-regime small configuration shows
  `pricing_regime` = 1 in every observation. It belongs in an open T2.x test task, such as T2.3c,
  which the lead assigns. This is the only new duty that has no row of its own.
