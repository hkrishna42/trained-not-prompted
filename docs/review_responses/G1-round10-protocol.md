# G1 round 10: protocol-author's answers on the protocol and the spec

protocol-author wrote this, under T1.8 (lead-owned; not started by protocol-author). It answers the
four professors' round-10 reports, the integrity-auditor's questions 2 and 3, and three pre-freeze
items from prof-or's T2.3b reviews (rounds 3 and 4).

This is the third round on the clip count, so the change aims to close it in one step:

- one named source for the reference;
- a descriptive reading with no threshold;
- wording that claims only what the record supports;
- a fixed ceiling on the clip;
- S8 routed by cause.

## The change set

| | Base (reviewed in round 10) | Now |
|---|---|---|
| Protocol | v1.6.4, commit 2ba498c, sha256 `5c9084db7988b88b4342a6cde769e5a53ad325d89fbee95f35a5fdf001223773` | **v1.6.5**, sha256 `1ba0b8805a5bd29f536ef90bc21c159d066847c7063742201f748097ab13b3cb` |
| env_spec | 1.3.5, sha256 `7293afbc68dafafade6bb66a6fe6005c56e96b26238c1f6b713e3f26e8767a2a` | **1.3.6**, sha256 `b37e95c049dcb55aa01f4f5f5c911370771a3d8475b2eaf98351ba1b541af51f` |

- **The diff:** `git diff 2ba498c <this commit> -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`. The
  commit that adds this file holds both documents, and protocol-author's report to the lead names it.
- **What the protocol diff touches:**
  - 4.3, and the places that cite it: 8.6's curve bullet, 10.10's T3.4, T3.6 and T4.5 rows, one 11.2
    row, one 13.1 limitation and one section 15 row;
  - for the clip definition: 5.1's validity row, 5.5 and 9.4's table;
  - the header and the changelog.
- **What the env_spec diff touches:** 14.2's reply-to-action bullets, and the header and changelog.
- **What does not change:** no hypothesis, test, alpha, seed, arm or metric, and no simulator rule.
- **Decisions:**
  - D-0174 and D-0175, each superseding D-0172 in one part;
  - D-0176;
  - D-0178.

  All are under T1.8. The ledger note "D-0178's form of T4.5's test" goes with D-0178.
- **The lead's message names "D-0174"** as the decision that binds T4.5's runner to the summary's eight
  counts. That decision is the lead's D-0177, and the documents cite D-0177. D-0174 is this round's
  reference-share decision.

## No M5 value was read (D-0151)

For every edit in this change set:

- protocol-author opened no file under `data/raw/`;
- it ran no command that lists, reads, parses or summarises an M5 file;
- it read no M5 sales, price or calendar value, and launched no run.

No number in this change set comes from data or from any run. The answer to the auditor's question 3
below says nothing about M5's calendar content, which no agent may read before T1.9.

---

## (1) The reference share's source (D-0174; all four professors)

- **The named source.** 4.3 names it: `<dev share>` is always the frozen arm's share on S7's dev
  pairs (the 6 dev worlds, evaluation seeds 1000 to 1004, training seeds 100 to 109), pooled and per
  training seed. The same frozen checkpoints, normaliser and clip run there as at test.
- **The pilot is never the reference.** The T3.5 pilot's shares come from attempt 0, perhaps under
  another normaliser. They are reported with the pilot and never used as the reference.
- **Where it applies.** 8.6's curves, 11.2 and 13.1 cite the same source.
- **Your questions:**
  - prof-advisor Q3: S7's dev runs of the frozen arm.
  - prof-rl Q2: as for prof-advisor Q3.
  - prof-stats Q1: as for prof-advisor Q3, given per training seed.
  - prof-or Q1: 4.3's "The reference, and how it is read", in its "The source" bullet.
- **prof-advisor C.** "Fields with a non-zero share" in `<inputs>` now reads "non-zero on C2.1's
  episodes".

## (2) Not in-distribution; a descriptive reading (D-0174)

- **What dev is.** 4.3 now says that the dev worlds are the train stores on a later, disjoint window
  with a new parameter draw (3.3, 3.5). They are not in-distribution, and the dev share can itself
  hold the artefact.
- **The reading is descriptive.**
  - A test share near the dev share means no more clipping at test than on that held-out window. It
    does not separate the artefact from clipping training saw.
  - The excess over it is clipping that the new store and window, or the shift level, added.
  - No threshold is set. The paper prints both shares with the per-seed range, and draws no
    conclusion beyond that.
- **Removed wording.** "In-distribution by construction", "routine" and "well above" are gone.
- **prof-or's lean.** One bullet says the dev pairs are the ones tuning selected on, so the reference
  may lean low. The comparison then errs towards reporting test clipping as excess, and it favours no
  arm.
- **The optional training-rollout reference is declined.** It would need a new trainer record and a
  definition of "final rollouts", meaning which interval and under which normaliser state, three
  rounds after the count began. The descriptive rule already avoids the inference that this
  reference would support.
- **Your questions:**
  - prof-advisor Q1: option (a) of your report.
  - prof-stats Q2: option (a). "Routine" no longer appears anywhere in the protocol.

## The integrity-auditor's question 3: the calendar inputs

**Nothing makes the dev worlds "in-distribution by construction".** The claim was wrong, and it is
withdrawn: the dev window is disjoint from every train window, for every input.

For the calendar inputs, the dev share is read in the same descriptive way, field by field:

- **A calendar input that training never moved** is in `C_run`. If the disjoint dev or test window
  moves it, it enters at its structural scale (1 for an indicator or a season term, 366 for
  `day_of_year`). It is counted in `untrained_input_days`, and it never counts as clipped.
- **A calendar input that training moved only rarely** is outside `C_run`, and a move can reach the
  clip. It is then counted in `clip_input_days_by_field` under its own field.
- **What the breakdown shows.** It shows which fields carry the clipping on dev and on test, so a
  calendar column's share is never mixed with stock fields.

4.3 states this in its "What dev is" bullet.

## (3) The wording (D-0175)

- **The narrower wording.** 4.3 (both places), 8.6, 13.1, 11.2 and section 15 now say that the clip
  fields give "an upper bound on how often a rarely-varied input was clipped".
- **The inside-clip disclosure.** 4.3, 13.1 and the C2.1 clip sentence add that "a move that stays
  inside the clip is not counted, so the fields are silent on it".
- **Your questions:**
  - prof-advisor Q2: yes, as above.
  - prof-or Q3: yes.

## (4) A bound on the clip (D-0175)

- **The bound.** Every tuning attempt's normaliser, attempt 0's included, that divides by a spread
  estimated from training clips at no more than 10 normalised units.
- **How it is checked.** T3.4 tests the bound, and T3.6 checks it at the freeze. A violation is a
  freeze-check mismatch, with the final seeds retrained before any test run.
- **Where it is printed.** The C2.1 clip sentence prints the frozen clip value (`<clip>`, from T3.6's
  record), and 8.6 and 13.1 print it with the share.
- **Why 10.** A fixed value, unlike "no higher than attempt 0's", cannot inherit a clip that never
  acts. 10 is the library default the reviewers name, so it leaves ordinary designs unchanged, and a
  tighter clip stays the arm's choice.
- **Your questions:**
  - prof-rl Q1: the "Every attempt clips, at most at 10" bullet in 4.3, and the T3.4 and T3.6 rows.
  - prof-advisor D: as for prof-rl Q1.

## (5) S8 (D-0176; prof-or, prof-stats m2, the integrity-auditor's question 2)

**The S8 check now names its three causes**, each with its own route.

- **The observation.** It is shown at fault by T2.3d's test or by a check of S8's recorded
  observations.
  - That is a simulator bug under 10.6, in full: every official run is redone, and tuning made under
    the faulty version is stale unless 10.6's reviewed decision says otherwise.
  - The fixed sentence says so: "...the simulator was fixed under 10.6 and every official run was
    redone (`<decision>`)."
- **The feature map's mapping, or the runner.**
  - It is fixed under 4.3's recorded-bug-fix rule, reported with S8 and listed as a deviation, with
    S8's comparisons those of the frozen arm.
  - It has its own fixed sentence.
- **The auditor's question 2.** If the observation is at fault, every official run is redone, as
  10.6 says, and the fixed sentence reports exactly that. No decision limits the rerun to S8, and
  none is proposed.
- **prof-or Q2.** If T2.3d passes and an S8 PPO episode is still short, the cause is the mapping or
  the runner. 4.3's arm-and-runner route governs, and the paper prints that route's sentence.
- **prof-stats m2.** 10.6 applies in full.
- **prof-stats's one-direction note** needs no text change, because T2.3d tests the observation
  directly.

---

## The T2.3b items: the clip counts (D-0178; prof-or T2.3b r3 major 1, r4)

- **The ruling.** `price_clips` and `order_clips` count only env_spec 6's clips, as the view's `info`
  flags show them: the allowed price range, the constrained regime's rule and the capacity headroom.
  They mean the same for every arm.
- **Why prices are unambiguous.** Prices never had the ambiguity. A grid price outside the allowed
  range is passed to the view and clipped there, and a price that is not a grid price makes the field
  unusable.
- **The set-down.** The text wrapper's set-down of an order above Q_max to Q_max is not a clip. It is
  counted as a new 5.1 field, `order_qmax_setdowns` (language-model arms only, SKU-days, written by
  the language-model runner).
  - It is reported beside the clip counts (5.5, 9.4).
  - A SKU-day that is set down and then clipped by capacity counts in both fields.
- **What does not change.** The summary's eight counts are unchanged, so D-0169 and T2.3b's merged
  tests stand.
- **The texts that say so.** env_spec 14.2's two bullets say this, and protocol 5.1, 5.5 and 9.4
  carry it.
- **The form of T4.5's test** (r4 item 2). It is in 10.10's T4.5 row and the ledger note. Under
  D-0177 the runner produces the eight counts and tests each against its own per-day log before the
  reflection call reads the summary.
  - `price_clips` and `order_clips` must equal exactly the episode's env_spec 6 clip flags in `info`,
    since the set-down is not a clip.
  - `order_qmax_setdowns` is tested against the parser's per-day log of replies above Q_max.
- **The T4.5 row** (r4 item 1). 10.10's T4.5 row now carries that clause, so T4.5 is briefed and
  reviewed against it (D-0081).

## What the lead must carry into briefs

- **T3.4:** the clip's ceiling of 10 normalised units, for every attempt, and its test.
- **T3.6:** check the ceiling at the freeze, and record the clip for the C2.1 sentence.
- **T4.5:** produce and test the eight counts. The clip counts must equal the info flags, and
  `order_qmax_setdowns` is tested against the parser's log.
- **The language-model arms' runner (T4.x):** write `order_qmax_setdowns`.
- **Analysis (T3.8):** `<dev share>` is S7's frozen-arm dev runs, never the pilot.

No new task.
