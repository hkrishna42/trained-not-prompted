<!-- gate:G1 | reviewer: prof-rl | verdict: revise | 2026-12-24T03:21:28Z | S-0001 -->
## Evidence checked
- The brief points to docs/review_packages/G1.md and docs/review_responses/G1-round5-lead.md. The lead's response lists the delta, its sources and its known weaknesses, and says prof-rl has seen none of it. It does not argue for a verdict.
- Committed state. `git diff --stat 69ec3d9 HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` is empty, so the documents under review are those at 69ec3d9. I could not recompute the sha256 values the lead quotes, because the guard blocks hashing commands for board members. The commit identity is what I verified.
- I read `git diff 0aebf89 69ec3d9 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` (623 lines added, 79 removed) in full: v1.5.4 to v1.5.9, and env_spec 1.0 to 1.3.3.
- Decisions read: D-0116 (1-day lead times), D-0135 (day_of_year), D-0149 (practice summary), and docs/review_responses/G1-pre-r5-9.7.md.
- Protocol sections re-read in context: 3.3 to 3.5, 4.3, 4.5, 4.7, 8.1, 8.3, 9.2 to 9.5, 9.7, 10.10, 11.2, and H3 and H4.
- env_spec sections read: 7 (reward), 9 (o_T), 10, 11's visibility table (line 1086), 14.2's summary, 14.4, 14.5, 14.6 and L20/L23.
- tests/sim/test_stock.py:113-119 (`test_day0_pipeline_at_one_day_lead_times`) asserts that o_0's pipeline is empty at 1-day lead times.
- tests/runner/test_runner.py:42 now tests that static_profit is non-null only for naive in official runs. That closes my round-4 minor 1 (D-0103).
- `./h check`: 16 PASS (C0 to C15), no FAIL.
- `./h run list --kind official`: empty, so the test seal is intact.
- The two uncommitted run folders (R-20261224-031346-f69895, R-20261224-031516-3d1c6c) are `sim-tests` pytest runs, not scoring runs.
- Within my remit, these parts of the delta raise no RL concern:
  - D-0134: the arm view returns reward only with train=True, and only on train worlds.
  - D-0136 and D-0137: the privileged keys do not depend on the seed, and hindsight gets demand through a map.
  - D-0142: o_T has the same form as every o_t. The reward charges COGS at sale, so a learner that bootstraps at truncation is not double-counting stock.
  - D-0135 removes a forking path that T2.4 would otherwise have chosen after seeing data.
  - D-0149 / 9.7 is sound:
    - every summary field is a function of what the arm was shown;
    - there is no demand, lost-unit, true-value or score field;
    - the view keeps train=False;
    - option (b)'s leak of uncensored demand through stable SKU positions is correctly rejected;
    - T2.7's invariance test can fail.

## Findings
- [blocking] **Under D-0116, PPO's lead-time shift arrives in an input block that is identically zero throughout training. The pre-registration does not fix how PPO handles such inputs.**
  - What makes the block zero. With every book lead time at 1 day, an order placed on the morning of day t arrives in step 1 of day t+1, before o_{t+1}. So `pipeline` (N x P = 50 x 12) is zero at every observation, o_0 included, on all 36 train worlds, all 6 dev worlds and all 12 nominal test worlds. env_spec L20 says so, and test_stock.py:119 asserts it.
  - What it means for the shift. env_spec 11 (line 1086) makes `pipeline` the only place a lead-time shift is visible. `lead_time` shows the book value, which is constant 1.
  - So at d_L = +1 to +6, PPO meets non-zero values in 600 inputs that never varied in training. How the network responds depends on an unregistered implementation choice:
    - under running mean/std normalisation, a zero-variance feature divided by sqrt(var + eps) is driven to the clip value by any non-zero unit;
    - without normalisation, the first-layer weights on those inputs never get a gradient, so they stay at their random initialisation.
  - Either way, the size and location of a lead-time "decline" would be set by eps, the clip or the init gain, not by the policy.
  - No dev score can reveal this, since dev worlds also have empty pipelines. Tuning can neither select on it nor detect it.
  - It feeds a confirmatory test. Lead time up is one of H4's nine family-directions, and an artefactual decline pushes it towards "supported". The delta also added its outermost levels, +5 and +6.
  - Under v1.0's defaults (medium 2, non-perishable 3), the pipeline varied in training for 70% of SKUs. This delta removed that, and D-0116 records the cost only as "24 shift worlds".
  - The same mechanism existed before this round, and I missed it at r4:
    - for each perishable SKU, the age bins at or beyond its book shelf life are zero in training and fill under f_S < 1;
    - S9's variant worlds change store-term fields (`order_fee`, `holding_rate`, `disposal_rate`) that are constant across all train worlds.
  - What would resolve it, before the freeze:
    - (i) The protocol fixes, as part of what PPO's attempt-0 hash covers, how features constant over the 36 train worlds are preprocessed. For example, a stated variance floor, or such features passed through unnormalised. It also states whether tuning attempts may change this.
    - (ii) T2.6 (or T3.5) records, before G2, the list of observation features constant over the train worlds for each shift family and for each S9 variant.
    - (iii) 11.2 gains a row: "a trained policy meeting inputs it never saw vary", with that list as the check.
    - (iv) 8.6 gives the lead-time, longer-shelf-life and S9 results a sentence saying the shift reaches PPO only through inputs constant in training.
- [major] **The case for D-0116 is one-sided on which arm it favours.**
  - L20 and L23 argue only that H*'s gap to the oracle shrinks.
  - They omit the other side:
    - H* counts the pipeline by formula (4.10: IP = on_hand + pipeline), so it handles stock on order correctly at any d_L;
    - PPO cannot have learned to count stock on order, because its training store never has any;
    - a policy that ignores the pipeline sees low on-hand and orders again, which raises overstock and spoilage at every lead-time level.
  - So part of the lead-time decline in H4 is built in by the nominal design, independently of the blocking item's artefact.
  - Please answer in writing, and add it to L20 next to the existing argument (labelled "an argument, not a finding"). Also say whether H4's lead-time direction stays confirmatory with this known in advance, or is reported with this caveat fixed now.
- [minor] D-0149's wrong-if names "a frozen playbook states an episode length, a window date or a world, store or window identity", but no row in the duty map owns that check. Add to T4.5's row (or T6.0's audit at the `llm-A-practice` freeze): the frozen playbook is read against 9.2's list of prohibited content.
- [minor] D-0134 refuses train=True by world family, but 14.6's small configurations accept it with any given parameters. A small configuration copied from a dev world's parameters would pass the view's check. 4.3's "train worlds only" rule covers this in words. T6.0's audit at PPO's freeze could check that every train=True run's configuration is synthetic or derived from a train world.
- [minor] D-0135 makes L24's end-date cue a single raw scalar that a feed-forward network reads directly.
  - By my arithmetic from 3.3, taking M5 day 1 as 29 January 2011, train windows end in two calendar clusters: about 7 to 17 April and 4 to 14 October. The dev window ends about 30 April 2015.
  - T3.9's same-date comparison for `ppo` should name these dates explicitly.
- [minor] My round-4 minor 2 (5.1's "no tuning author sees a true-parameter quantity" claims too much) is still unedited. That is acceptable, since I asked for it only if the line were edited for another reason.

## Questions
1. Does the planned single-file PPO normalise observations, and with what eps and clip? After preprocessing, what value does one non-zero `pipeline` unit produce at d_L = +1 on day 0?
2. Did anyone weigh D-0116's effect on the trained policy's training distribution? D-0116 and T1.10-round1..3 mention only H* and the oracle. If no one did, say so.
3. For each of the nine family-directions, and for each S9 variant, which observation features are constant over the 36 train worlds and non-constant at the shift levels? Who records this, and before which gate?
4. For lead time, will the paper show a diagnostic beside PPO's curve, labelled exploratory? For example, the same frozen PPO checkpoints with `pipeline` folded into on_hand, or H* with its pipeline term removed. It would separate "never learned to count stock on order" from the preprocessing artefact. If not, why is the curve interpretable without one?

## Verdict
revise. The rest of the delta is clean on my side:
- the practice summary (9.7, D-0149) carries only what the arm observed, and closes a forking path in H3 that would otherwise have been chosen later;
- the arm view's reward rule, the privileged channel's contents, the final observation and day_of_year leave the seal, tuning parity, seeds, flatness, the cross-check rule and the run-once pilot as I passed them at r4.

One change does not. By moving every default lead time to 1 day, D-0116 makes the pipeline identically zero in all training, dev and nominal test data, and the pipeline is the only place a lead-time shift is visible. H4's lead-time direction, a confirmatory test whose grid this delta extended to +6, therefore measures PPO's response to inputs it has never seen vary. That response is governed by preprocessing choices the protocol leaves open and no dev score can expose. The same mechanism affects the longer-shelf-life levels and S9, which I should have caught at r4.

I would pass once:
- the handling of features constant in training is fixed before PPO's attempt-0 hash;
- the list of those features is a recorded duty;
- 11.2 and 8.6 carry the rival explanation and its wording;
- the major on D-0116's direction is answered in L20.

All of these are text edits before the freeze, and none needs a run.
