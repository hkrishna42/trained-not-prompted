<!-- task:T5.1 | reviewer: prof-rl | verdict: revise | 2026-12-24T23:23:03Z | S-0445 -->
## Evidence checked
- **Read:** the round 3 package, `docs/review_responses/T5.1-round2.md`, the full memo diff b8c2232..4ecc8b3 with sections 5.1, 8, 8.1, 9 and 10 as they now stand, D-0234, D-0236, D-0237, D-0239, `experiments/sft/resume_check.py`, and the diffs of `memo_tables.py` and `slice_bias.py`.
- **Record:**
  - `./h check`: 16 PASS.
  - `./h run list` filtered on sft: 21 runs. The two new ones are both in the memo. None hidden.
  - `./h run list --kind official`: empty.
- **Provenance:**
  - `git diff --stat 3dfc5e1 HEAD -- experiments/sft` is empty.
  - `src` and `scripts/bench.py` are unchanged from dbbf97c to HEAD, so the older worktree runs still describe the code on main.
- **Appendix A:** extracted with awk and diffed with results/R-20261224-231204-d125d6/tables/t51_memo.md: identical.
- **Resume check** (R-20261224-225749-a261a8, result.json):
  - The straight and resumed logs agree at all four steps in loss and gradient norm, and the largest LoRA difference is 0.0.
  - The gradient norms are non-zero (0.0023 to 0.0043), so the check could have failed. The handoff difference is 0.0.
- **Under-ordering rows:** A.2's new table agrees with my own round 2 bootstrap up to resampling. At 28 days with the naive tail I had +0.099 [+0.021, +0.168]; the memo has +0.099 [+0.024, +0.172].
- **Gate power** recomputed with awk. The memo's 0.69 for all-invalid at 14 days is right. I also computed it at 20 seeds (major 1).
- **Keep-awake design** read against TRL 1.20.0's vllm_generation.py (`sync_weights`, `generate`, `_init_vllm`). The order of steps is sound: with the flag off, `generate` neither re-syncs nor sleeps.
- **Ledger:** events 1853 (D-0237) and 1862 (the margin disclosure), and the network note of 23:11:00Z.
- **Not done:** I executed no Python. The guard still limits board members to its read-only list, which does not include the scratch interpreter (Q-030). I did not look for a way round it. Nothing on vLLM has been run by anyone.

## Findings
- [blocking] **The gate that releases the training money lost part of its specification when D-0236 superseded D-0234.**
  - D-0234 fixed the seeds (400 to 409), the subset draw (`h(sft-equiv, world_id)`), the own-key and tail rules, and 4,000 resamples.
  - D-0236 replaces it and says only "one 5-SKU subset each, 10 seeds". It does not carry the rest forward. Neither the memo nor the response names the seeds or the subset rule (grep for `sft-equiv`, 400 and 409: no hit).
  - The 20-seed rule now applies, and the extra 10 seeds are named nowhere.
  - The all-invalid condition is still "every one of the 360 units", although the test will have 720. A condition on every unit also gets stricter as units are added.
  - Section 5.1 says this test, and not the 14-day rule, is what makes the horizon safe. "No reseeding" means nothing while the seeds are unnamed, and a free choice of seeds or subsets is the forking path the gate exists to close.
  - To resolve: a superseding decision, with matching text in the memo, that states the seeds for all 20, the subset draw, the key and tail rules, the resamples, and the unit count for the all-invalid condition.
- [blocking] **Section 10.2 still reports the opposite of A.2's main new finding.**
  - Under "They show" it says that "with the naive tail neither 14 nor 28 days differs from 180 days on 10 seeds of one store".
  - A.2 and section 5.1 show that under-ordering at 28 days does differ: +0.099 [+0.024, +0.172], an interval that excludes 0.
  - An interval that includes 0 does not show "no difference" for the other policies either.
  - This is the list I asked to have corrected in round 2. I did not name this clause then, and should have. Section 5.1 is right, so I read it as stale text.
  - To resolve: limit the clause to over-ordering, say "not distinguishable", and add the under-ordering result.
- [major] **Twenty seeds per world may not deliver the power they are for.**
  - The power table doubles the standard error "for spread between worlds". More seeds do not shrink that part, because the number of worlds stays at 36.
  - Read that way, the all-invalid test at 14 days goes from 0.69 to about 0.77 with 20 seeds, still under the rule's own 0.80. It reaches about 0.97 only if all the variance shrinks with seeds. This is my arithmetic, not a run.
  - The error is on the safe side, since it makes a failure more likely. But the remedy should match the assumption: for example more subsets per world, or a statement that the 14-day test stays underpowered. Settle it in the same superseding decision.
- [major] **The decision about money is not flagged for Hari.**
  - D-0237 is titled "(needs Hari)", and the memo and the package say Hari decides. Its recorded field is "Needs Hari: no". It supersedes D-0230, whose field was "yes".
  - No open question in `./h brief` mentions the pilot cap or the one-configuration plan, so on the record nobody has asked him.
  - To resolve: correct the flag through a superseding record, or file the question, and cite it.
- [minor] The gate tests 5-SKU subsets at both horizons, but S2 trains on 10 SKUs. State this limit beside the day-0 one.
- [minor] TRL seeds colocated vLLM with the process index, a constant. Each new rental, and S2, therefore restarts the sampler's random stream, whatever the checkpoint or the (configuration seed, stage) seed says. I see no bias, since the prompts differ, but section 8.1's "random states" does not cover it. Say so.
- [minor] The keep-awake wrapper must set `_llm_weights_sleeping` to True after its final sleep, and must restore its state if a rollout raises. Section 3.3 says only that it "restores the flag".
- [minor] The handoff check builds S2 with the same G and T as S1, so the change of `num_generations` is not exercised. Add that to T5.2's list.
- **Offsets, which the response asks me to call.** Day-0 windows are acceptable for the gate with the limit stated. My preference is drawn offsets, since those are what training uses, and the 180-day window can stay the comparator: the question is whether training slices rank policies as the evaluation does. Either is fine with me if fixed before the run. The choice is the author's to record, not mine to make.
- **Resolved from round 2:**
  - blocking 1: the removed check is gone from 10.1, and the per-seed values are printed;
  - blocking 2 in substance: the under-ordering rows are reported, and the gate tests both directions;
  - major 1: the order of events is stated plainly;
  - major 2: the repeated sync is described correctly, with a design and a GPU check;
  - major 3: carry-over is specified, and the resume was tested in a way that could fail;
  - major 4: one untuned configuration, with a rule for a cut-short one;
  - all four minors.
- **To the author's credit:** the 0.10 margin was set knowing that the synthetic store fails it, this is disclosed, and the margin was not moved. A gate that may stop the curriculum does not count against this memo.
- **On the brief:** it hinted at no verdict, and the package listed its weaknesses openly.

## Questions
1. Which 20 seeds, which subset draw and how many resamples does the gate use, and does the all-invalid condition cover all 720 units?
2. Is the doubled standard error meant as between-world spread? If so, what brings the 14-day all-invalid test to 0.80?
3. Where is Hari asked to decide the pilot cap and the one-configuration plan?

## Verdict
revise. The acceptance items are all present, and round 2's findings were answered with real work: a resume check that could have failed, the under-ordering result reported from the author's own code, and a margin the author knew the synthetic store would not meet. What remains is short and needs no GPU and no new simulation. The gate must again say exactly which seeds and subsets it uses, because everything downstream leans on it, and section 10.2 must stop contradicting A.2. I would pass once those two are fixed and the two majors are answered in writing. The minors can wait for T5.2.
