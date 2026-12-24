<!-- task:T5.1 | reviewer: prof-rl | verdict: pass | 2026-12-24T23:33:45Z | S-0445 -->
## Evidence checked
- **Read:** the round 4 package, `docs/review_responses/T5.1-round3.md`, D-0241 in full, the whole memo diff 4ecc8b3..HEAD, memo 4.1, `experiments/sft/naive.py`, `experiments/arms/naive.py`, protocol 4.5's naive arm, and Q-033 as filed (ledger event 1890).
- **What changed:** `git diff --stat 4ecc8b3 HEAD` over the memo, `experiments/sft`, `src`, decisions, responses, protocol and env_spec shows three files: the memo, the response and D-0241. No code changed.
- **Appendix A:** extracted with awk and diffed with results/R-20261224-231204-d125d6/tables/t51_memo.md: identical.
- **Record:** `./h check` gives 16 PASS and no FAIL. The list still holds 21 sft runs, so no run was added, as the package says. `./h run list --kind official` is empty.
- **The gate, D-0241 against memo 5.1, item by item:** units, subset draw, tail, offset, key, seed, prehistory, comparator, policies, floor, statistic, resamples and generator seed, conditions and consequences. They agree.
- **The offset rule against the spec:**
  - a is at most 152 - L, so a + 28 + L is at most 180.
  - env_spec P36's longest book shelf life is 30 days and the default lead time is 1, so the range of offsets stays wide.
  - W is 28 prehistory days (P03), and a slice needs days from a - W. For any a of 0 or more, that lies inside what a world carries. This meets the first half of the package's weakness 5.
- **Not done:** I ran no Python. The guard limits board members to a read-only command list (Q-030), and I did not work around it. My checks of the code are by reading. Nothing on vLLM or a GPU has been run by anyone.

## Findings
- **Blocking 1 of round 3 is resolved.** D-0241 states the whole gate on its own. Seed, subsets, offsets, keys and resamples are all fixed before any run, so "no reseeding" now binds.
- **Blocking 2 is resolved.** Section 10.2 limits the claim to over-ordering, says "not distinguishable", and reports the 28-day under-ordering result. Two similar sentences in 5.1 were corrected as well.
- **Major 1 is answered.** The 20-seed rule is withdrawn, no power is claimed, and the cost of an underpowered 14-day test is fixed: S1 at 28 days. New instances instead of new seeds is the better design, since they also vary the SKUs, the tail and the window.
- **Major 2 is answered.** Q-033 asks Hari and blocks T5.2.
- **The all-invalid condition on every unit** is acceptable as a search for counterexamples. It is strict in the safe direction.
- [minor] **T2.8's naive arm cannot be used for the tail as it stands.**
  - D-0241 and memo 5.1 allow either `experiments/sft/naive.py` or T2.8's arm once merged. T2.8's arm is on main, and it does not count yesterday's flows on its first call. `experiments/sft/naive.py` does so with `counts_yesterday=True`.
  - D-0241 also requires that first-day count, so the behaviour is fixed and only one of the two satisfies it today. This leaves no free choice in the gate.
  - But memo 4.1 still says T2.8's arm "replaces it when it merges". Doing that literally would bring back the tail error that the round 2 code review fixed. T5.3 should name `experiments/sft/naive.py`, or add the takeover mode to T2.8's arm with a test that the two agree.
- [minor] **The tail is short for non-perishables.**
  - env_spec codes their shelf life as 0, so a subset with none that spoil has L = lead time + 1, which is 2 days at the default. Their end stock neither sells nor spoils within such a tail, which is what the tail was meant to ensure.
  - The gate does test the rule as designed, but its sums pool all units and could hide this. T5.3 should report the deviations split by tail length, or by whether the subset has perishables, as a diagnostic that does not gate.
- [minor] **The pool's own offset rule is still unwritten.** Memo 4.1 says only that offsets are drawn by hash order. T5.3 must fix the range before building the pool, and confirm it is the one D-0241's stated limit describes.
- [minor] **Q-033 needs two corrections before Hari answers. This is for the lead, not the author.**
  - It calls the 10 USD pilot "T5.2". In the memo and the task list the pilot is T5.3; T5.2 is the dry run of at most 0.60 USD.
  - It does not say that on the only store measured so far, the gate's 28-day under-ordering condition is not met, so the tier may stop before the training money is spent. He should know that when he decides.
- **On the brief:** it hinted at no verdict, and the package put the weak points first.

## Questions
None that must be answered before this verdict. For T5.3's review I will ask for:
1. The gate's result with every condition, the dropped units and every attempt, and the diagnostic split by tail length.
2. Which naive arm played the tail, and the test showing that it counts day T - 1.
3. The pool's offset rule, with the date it was fixed.
4. From T5.2: the count of weight syncs per step, the trainer's logprobs against vLLM's on one batch, the 4B model's parse rate, and measured rates in place of the assumed 30% and 60%.

## Verdict
pass. Every item in the acceptance text is present and supported: Qwen3-4B-Instruct-2507 under Apache-2.0; LoRA with GRPO; TRL 1.20.0 chosen from its current documentation and source and smoke-tested on CPU; the reward; the horizon curriculum; the observation budget; and the throughput and cost estimate, labelled as an estimate. The defects I blocked on over three rounds are fixed, and the minors above belong to T5.3 or to the lead. This passes the design, not the method. Nothing has run on a GPU, no learning has been shown, the plan is one seed at one untuned learning rate, and on the synthetic store the gate's own 28-day condition is not met. If the gate fails on the train worlds, stopping is the right result and should be reported as such.
