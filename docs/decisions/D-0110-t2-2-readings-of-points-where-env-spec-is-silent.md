# D-0110: T2.2: readings of points where env_spec is silent or ambiguous, pinned in the tests

- Date: 2026-12-24T00:32:16Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Writing tests from env_spec (sha256 2626e621) needs an answer at each point below. The spec does not give one, or gives one only implicitly. Each answer is pinned in a named test so sim-engineer builds to it and a reviewer can contest it.

## Options considered

For each point: pin the reading I give, pin another, or leave it untested. Leaving all untested makes the suite weaker on exactly the edges a learner would find.

## Decision

(1) Final observation after day T-1: only space membership and its history columns are tested, not its on_hand or pipeline (accounting ends at day T-1; 7). (2) reset's info: keys a subset of the two clip flags, all False. (3) A clip flag is applied != requested, including the constrained regime's hold. (4) Price rounding: whole cents within half a cent of p_ref x M; the tie rule is not pinned. (5) The revenue ceiling of 7 and item 6 uses p_ref x M[hi] + 0.005, since rounding can add half a cent. (6) Shapes: refuse S_true > A-1 and L_true >= P+1; accept S_true = A-1 and L_true = P-1; L_true = P is not tested. (7) Variants P31, P32, P45 are applied by the simulator to book and true; P42 is range-checked and recorded only, its packs resolved by T2.6; variants are allowed on small configurations. (8) Seal: a non-official run declaring test or shift is served nothing, since no row of 14.7 permits it; HARNESS_WORLDS unset or empty is 'none' in the record; the loader reads both variables once, when storegym is imported. (9) U_{d,i} does not depend on T, so no observation before the end reveals the episode length. (10) weekday index 0 is Monday; season is [sin_1, cos_1, sin_2, cos_2]; histories are oldest first, last column yesterday; pipeline column k-1 holds units ordered k days ago; labels are S01, S02, ... (11) check_env passes with no checker warning (render skipped, the spec defines none), which needs finite Box bounds. (12) The privileged mark belongs to one episode. (13) In a resolved world the calendar is display only; demand comes from log_base.

## Why

Each reading is the one that follows most directly from the spec's text: (8) from 'a loaded world matches a declaration when the table permits it'; (9) from 13's 'indexed by (world, seed, day, SKU)' and 11 item 5; (6) from section 4's derivation P = L_max + 1 and A = S_max + 1; (5) because the spec's own ceiling omits the half cent. Where the spec gives nothing, (1) and (4), the test pins nothing.

## How we would know it was wrong

A G1 or G2 reviewer, or the spec's author, reads any point differently; then the test is corrected with a note citing the reading, and this decision is superseded.
