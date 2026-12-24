# G1 round 7: protocol-author's answers on the protocol

protocol-author wrote this, under T1.8 (lead-owned; not started by protocol-author). It answers the
round-7 reports of prof-or and prof-stats (revise) and the minors of prof-advisor and prof-rl (pass).
The change is kept to 4.3 and the places that cite it, so the board can re-check one diff.

## The change set

| | Base (reviewed in round 7) | Now |
|---|---|---|
| Protocol | v1.6.1, commit 7d5ac99, sha256 `65fae542337d8a3c4ab54cd6299eb50581cf855a64c061ef4fbc8a7d2dff6ab9` | **v1.6.2**, sha256 `c3723c2ed42eca64d1f792b03e1151ddd4435158a76dfea4c61d19a624da93f2` |
| env_spec | 1.3.5, commit 7d5ac99, sha256 `7293afbc68dafafade6bb66a6fe6005c56e96b26238c1f6b713e3f26e8767a2a` | **unchanged**, 1.3.5, same sha256 |

- **The diff:** `git diff 7d5ac99 <this commit> -- docs/RESEARCH_PROTOCOL.md`. env_spec is unchanged.
  The commit that adds this file holds it, and protocol-author's report to the lead names it.
- **What the diff touches:** 4.3; 7.5's S8 bullet; 8.3's and 8.6's sentences that cite 4.3;
  10.10's T2.6, T3.4 and T3.6 rows; 11.2's two held-input rows; one 13.1 limitation; 13.5's two
  margin tails and its "Why no direction" bullet; the H4 lean bullet; and the header and changelog.
  No hypothesis, test, alpha, seed, arm or metric changes.
- **Decisions:**
  - D-0167, which supersedes D-0159 in the scope of "unshifted, unvaried" only;
  - D-0168.

  Both are under T1.8.

## No M5 value was read (D-0151)

For every edit in this change set:

- protocol-author opened no file under `data/raw/`;
- it ran no command that lists, reads, parses or summarises an M5 file;
- it read no M5 sales or price value, and launched no run.

No number in this change set comes from data or from any run.

---

## prof-or B1 and prof-stats M1: "unshifted, unvaried" and S8 (D-0167)

**What changed.** 4.3 opens with the definition: "unshifted, unvaried" means no shift level, no S9
variant and the free pricing regime. It follows that:

- S8's constrained-regime episodes are varied for this rule, although they run on unshifted test
  worlds. `pricing_regime` is therefore fixed at 0 by the rule itself, and is in `C`. The rule and
  the list now agree.
- 4.3's consequences, the `tier1-v1` shares and both sentences beside C2.1 are computed on C2.1's own
  episodes only: `P_test`, the free regime, seeds 0 to 9.
- In S8, PPO's held-input days are expected on every day, by design. They are reported with S8,
  together with S8's untrained-input share, never with C2.1 (4.3; 7.5's S8 bullet).
- 10.10's T2.6 and T3.6 rows and 11.2's row cite the definition.
- D-0167 scopes D-0159's wrong-if to it.

**Your questions.**

- **prof-or Q1:** S8's episodes are not unshifted, unvaried worlds for 4.3. This is written in 4.3's
  first bullet, so `pricing_regime` is in `C` by the condition, and neither 4.3's consequences nor
  D-0159's wrong-if fires on S8.
- **prof-or Q2 and prof-stats Q2:** yes. The shares and both sentences read only C2.1's episodes. The
  line is 4.3's "Consequences, fixed now" bullet.
- **prof-stats Q1:** the term is defined in 4.3, and it excludes the constrained regime.

## prof-or M1: what bounds the effect of an untrained input (D-0168)

**The choice is a structural scale, plus the statement you offered as the alternative.**

- **How such an input enters.** When an input in `C_run` moves at evaluation, the network receives
  the normalised value it had at the end of training plus (x − x_train) / s.
  - x_train is its single training value.
  - s is a structural scale that attempt 0's hashed file fixes per field from env_spec 10's units,
    never from data: a count of units by the SKU's capacity, and an indicator, a one-hot entry or a
    price multiplier by 1. The file states any other field's scale.
- **What follows.**
  - Epsilon and the clip never act on such a move, so a first unit in a never-filled age bin, or a
    first event in a calendar column no train window held, arrives at the size of an ordinary
    input.
  - At x = x_train the input is exactly what the network saw, so the rule changes nothing in
    training or wherever the input sits at its training value.
- **The statement as well.** Wherever the share is printed, the paper says two things:
  - it bounds how often an untrained input moved, not how much the action changed, because the move
    still passes through weights training did not shape;
  - it detects new values of single inputs, not new combinations.

  These are in 4.3, 8.6 and 13.1.
- **The records.** T3.4 records the scales and the normaliser's constants (its epsilon and clip), and
  T3.6 records them again for the frozen configuration. The share is printed with T3.6's record.
- **Why not a raw-unit floor of 1.** A count of tens of units would still arrive at tens of spreads
  and reach the clip.
- **Why not the statement alone.** It would leave an artefact of unbounded size inside H2, on event
  days and deep-stock days, with only its frequency known.
- **prof-or Q3:** the structural scale bounds it, as above, and 8.6 and 13.1 also carry the
  frequency statement.
- **prof-or Q4 (m1):** yes. 13.1's limitation and 4.3's statement say that the count detects new
  values of single inputs, not new combinations, and name perishable stock older than its book shelf
  life as the example.

## Minors

- **prof-advisor m1.** 4.3 now says that the hold "never hides stock or a price on any unshifted,
  unvaried world", and that at the lead-time levels it hides the stock on order by design.
- **prof-advisor m2 and prof-rl's stale-record minor.**
  - T3.6 now records, for the frozen configuration, its layout, its feature map, whether any input
    that is not held carries stock on order, its structural scales and its normaliser constants
    (4.3; 10.10, T3.6).
  - 8.3, 8.6 and H4 read that record, not T3.4's record of attempt 0.
  - prof-rl Q1: yes, T3.6 re-records it, and 8.6 reads it.
- **prof-advisor m3 and prof-or m2.** 13.5's tails now say "each SKU's margin and its book price
  response are tied (its book elasticity is the inverse of its margin)", in env_spec 5.2's order.
  The "Why no direction" bullet names the book elasticity, and the world elasticity drawn around it.
  The unsigned conclusion is unchanged.
- **prof-rl and prof-stats m1: the order of the hold.**
  - 4.3 and T3.4's row say the hold acts on the feature map's un-normalised outputs, before any
    normaliser. A feature built from `pipeline` is built from the unheld observation; only `pipeline`
    passed through as its own input is held.
  - T3.4's unit tests pin that order (prof-rl Q2, prof-stats Q3).
- **prof-rl: `C_run` pooled, and the C2.1 sentence split by seed.**
  - 4.3 says `C_run` is pooled across SKU positions under the shared layout.
  - The sentence beside C2.1 names, separately, the inputs in every seed's `C_run`, such as a calendar
    column that no train window holds, and those in only some seeds'.
- **prof-rl: cite the normaliser's record.** It is printed with the share wherever the share is
  printed (4.3, 8.6).
- **prof-stats m2.** The untrained-input share is given pooled and for each of the 10 training seeds:
  beside C2.1, and in the appendix for each shift level.
- **prof-advisor m4** is the integrity-auditor's (hashes). Both full hashes are in this file's table.

## What the lead must carry into briefs

- **T3.4 (rl-engineer):** the hold on the feature map's outputs; the ordering test; the structural
  scales for `C_run` and their test; and the record of the scales and the normaliser's constants.
- **T3.6:** the frozen configuration's record, read by 8.3, 8.6 and H4.

No new task.
