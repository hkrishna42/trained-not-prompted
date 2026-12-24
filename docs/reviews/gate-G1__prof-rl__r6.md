<!-- gate:G1 | reviewer: prof-rl | verdict: revise | 2026-12-24T03:59:15Z | S-0001 -->
## Evidence checked
- The brief. It names the package, my r5 report, the round-5 answers and the lead's round-6 cover note, and nothing else. The cover note lists the known weaknesses, including the two suggestions of mine that were not taken. It does not argue for a verdict, so I judged from the documents.
- Committed state. `git diff --stat 9536045 HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` is empty, so the documents under review are those at 9536045. I did not recompute the sha256 values, because the guard does not allow hashing for board members. What I verified is the commit identity.
- I read `git diff 69ec3d9 9536045 -- docs/RESEARCH_PROTOCOL.md` (all 682 lines) and the env_spec diff in full.
- Sections re-read in context:
  - protocol H4 (lines 347-411), 4.3 (lines 800-898, the new held-inputs rule at 845-878), 8.8 and 8.9, and 10.10's rows for T2.6, T3.4, T3.6, T4.5 and T6.0;
  - 11.1 and 11.2's new rows, and 15's register rows;
  - env_spec 10 (the observation table, lines 985-1033) and the new L20.
- Decisions D-0152 and D-0153, read in full, including their options and wrong-if.
- docs/review_responses/G1-round5-protocol.md, the prof-rl section (lines 43-186).
- `configs/params/operating_t25.json`: P31 holding_rate default 0.25 and P32 order_fee default 0.25. Both are non-zero.
- `src/storegym/env.py:42-43, 83-84`: order_fee, holding_rate, disposal_rate and pricing_regime are each a raw 1-vector in the observation dict.
- `ls agents`: no such directory, so no PPO code exists yet. This matches answer 1.
- `./h check`: C0 to C15 all PASS, no FAIL.
- `./h run list --kind official`: empty (exit 0), so the test seal is intact.
- `uv run pytest -q` (my own invocation): 217 passed, 53 failed. Every failure I opened is `ModuleNotFoundError: No module named 'storegym'` inside the subprocess probes of tests/sim/test_seal.py. My un-synced invocation causes it; the Makefile's `uv run --locked` and the registered runs rebuild the package first. It is not a G1 document issue, and I record it only so nobody reads my run as a test result.
- How the r5 items were answered:
  - Blocking (i) to (iv): (i) the handling is fixed, inside attempt 0's hash, and tuning may not change it. (ii) T2.6 owns the list, before G2. (iii) 11.2 has both rows. (iv) 8.6 has the fixed sentence.
  - Major: L20 gives "the other side", labelled as an argument. H4 has the lean bullet, and D-0153 keeps the direction confirmatory with reasons.
  - Q2 is answered candidly ("No... protocol-author wrote D-0116 and missed it").
  - All four minors are answered: T6.0's playbook read, 4.1's audit of small `train=True` configurations, 4.7's dates listed first, and 5.1 unedited as I allowed.
- The choice of holding at the training value over my examples. I accept the reason. A floor or a pass-through only fixes eps or the initialisation in advance; holding removes them. With the hold, my r5 Q4 diagnostic adds little, so declining "H* without its pipeline term" is acceptable to me. `ppo-ref` at +6 (8.8) is the right comparison to place beside the curve.

## Findings
- [blocking] **As worded, D-0152's `C` misses exactly the non-zero constants it names, so the r5 artefact returns for S9. The freeze check that would catch it has no stated consequence.**
  - Wording. 4.3 defines `C` over "each scalar its network receives". That reads as the input after any normaliser. 4.3 leaves the normaliser to attempt 0, and the library side of T3.4 (SB3) normalises in an env wrapper (VecNormalize), upstream of the network.
  - Arithmetic. Take a running mean/std normaliser (mean starts at 0, var at 1, count 1e-4) and a raw input fixed at 0.25 (holding_rate, order_fee). After n samples the normalised value is about 0.25e-4/n / sqrt(1.06e-4/n + 1e-8): about 5e-5 at n = 2048, and it keeps drifting as n grows.
  - Consequence. That value is not one value over training, so under the literal reading holding_rate and order_fee are not in `C`. At S9's 0.40, the input becomes (0.40 - 0.25)/sqrt(var + 1e-8), about 1.5e3, and the clip sends it to 10. That is r5's artefact again. The same applies to case_pack at each position, to lead_time (1), and to any other per-position book field constant over train worlds.
  - What the rule does cover. Exact zeros stay exactly zero under a mean-subtracting normaliser: pipeline, pricing_regime and the empty age bins. So H4's confirmatory lead-time test is not exposed. What is exposed is S9's holding-rate, order-fee and case-pack variants.
  - What the freeze check catches. T3.6 (10.10, line 2665) checks only list entries constant "over every train observation and every SKU position". It would catch holding_rate, order_fee and lead_time. It would not catch case_pack or the per-position age bins.
  - What happens when it fires. Neither 4.3 nor T3.6's row says what follows a failure found after the ten final seeds are trained. That remedy would then be chosen after seeing trained policies.
  - What would resolve it, as text before the freeze:
    - (a) `C` is defined on the env_spec 10 observation fields, after any fixed, non-learned feature map and before any normaliser. The hold is applied before the normaliser, so the normaliser's statistics never see a held scalar move.
    - (b) T3.6's check covers both parts of T2.6's list. Every per-position entry is in `C`, or the frozen configuration shows that the scalar the network receives from it varied in training.
    - (c) A failed check is fixed now as a bug under 4.3's recorded-bug-fix rule. PPO is not frozen, the trainer is fixed, and the final seeds are retrained, all before any test run. The count of such events is reported.
- [major] **Nothing verifies that the hold is a no-op where H1, H2, tuning and the pilot need it to be, though D-0152's wrong-if names that test.**
  - The list is narrower than `C`. T2.6's list holds inputs constant "for every action sequence". `C` holds inputs constant over one run's actual rollouts, so `C` can contain policy-dependent members as well, for example an age bin or a per-position field that one seed's trajectory never moved.
  - A held policy-dependent scalar could then move on nominal dev or test worlds. If it did, the hold would act inside tuning, the pilot and H2's primary comparison. 4.3 says only that this is "expected" not to happen.
  - The check exists on paper only. D-0152's own first wrong-if (a frozen checkpoint's dev score differs with and without the held inputs) and its second (a held input moves on a nominal world) have no owner in 10.10 and no reported quantity.
  - Please answer in writing, and add a duty:
    - the episode runner records, per episode, the number of observations at which any held scalar differed from its training value;
    - the paper reports that count for every dev evaluation and for `tier1-v1` (expected 0);
    - T3.6 records `C` minus T2.6's list for each frozen checkpoint;
    - a non-zero nominal count is printed beside H2, as D-0152's wrong-if already requires.
- [minor] H4's summary (line 395) counts supported family-directions out of nine. Under D-0153, one of them leans towards support by design. The summary should give lead time separately, "k of the other eight, and lead time", so a reader does not count a built-in decline as independent evidence. This is wording only; the test and alpha stay as they are.
- [minor] 4.3 says the case-pack and longer-shelf-life cases depend on "whether the network reads inputs per SKU position". A network that shares one encoder across positions would learn case_pack's effect from the spread across positions, yet the per-scalar hold would still blank it at S9. That is a defensible rule, but 8.6's sentence ("never varied in training") would then be literally true per scalar and misleading about what the network learned. T2.6's or T3.6's record should say which architecture is frozen when it settles this.

## Questions
1. Is `C` computed on the raw observation fields, before any normaliser, and is the hold applied upstream of it? If not, how are holding_rate, order_fee and case_pack held under a running normaliser?
2. If T3.6's check of `C` against T2.6's list fails after seeds 100 to 109 are trained, what happens, and where is that written before the freeze?
3. Who measures D-0152's two wrong-if conditions, in which run, and where is the count reported? (See the major.)
4. Does T3.6's check cover the per-position half of T2.6's list (case_pack, and age bins at or beyond book life)?

## Verdict
revise. On my side, round 5 is answered in substance:
- the handling of inputs constant in training is fixed inside attempt 0's hash and kept out of tuning;
- the list is a recorded T2.6 duty before G2;
- 11.2, 8.6 and 8.3 carry the rival explanation;
- D-0116's one-sidedness is answered in L20 and H4 with an honest admission;
- the minors are closed;
- the seal is intact, `./h check` is clean and no official run exists.

I agree with choosing to hold the inputs over my own examples. The new rule, though, defines `C` over what "its network receives". Under the running normaliser that 4.3 leaves open, and that the SB3 side of T3.4 will likely use, the non-zero constants holding_rate, order_fee and case_pack are not one value over training. They would fall outside `C`, and at S9 they would go to the clip, which is the artefact this round was meant to remove. The freeze check would catch part of this, but no consequence is written, so the remedy would be chosen after training.

The fix is three sentences of text before the freeze, with no run:
- `C` on the raw fields, held before the normaliser;
- the check covering both halves of the list;
- a failed check handled as a recorded bug fix with retraining.

With those, and a written answer to the major, I would pass.
