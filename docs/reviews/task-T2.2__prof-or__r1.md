<!-- task:T2.2 | reviewer: prof-or | verdict: revise | 2026-12-24T01:53:05Z | S-0001 -->
## Evidence checked
- Package docs/review_packages/T2.2.md; acceptance via `./h task show T2.2`; T2.3, T2.9 and T3.3 acceptance via `./h task show`.
- Branch checkout .claude/worktrees/agent-a7777a3bd03b92c24: `git rev-parse HEAD` = fca3464e98b8; `git status --short` is empty; `git diff --quiet fca3464 -- tests` shows no difference. `git diff --stat main...fca3464`: 14 files, 2,100 insertions, all under tests/sim and tests/runner. Nothing outside tests/ changes.
- I read every file: tests/sim/simkit.py (the contract and the spec oracles), test_stock.py, test_accounting.py, test_bounds.py, test_demand.py, test_no_peek.py, test_api.py, test_text_wrapper.py, test_shift.py, test_seal.py, test_assign.py, conftest.py, and tests/runner/test_runner.py. I checked them against docs/env_spec.md sections 3, 4, 6, 7, 7.1, 8, 13, 14.1 to 14.7, 16 and 17, and against protocol 4.5.
- Decisions D-0110, D-0111 and D-0131.
- Fail-first run R-20261224-014450-3de6d9: `./h run show` gives commit 6f571aa, status failed. results/R-20261224-014450-3de6d9/stdout.log has 174 FAILED lines and "174 failed in 24.29s". 161 of them are "No module named 'storegym'" and 12 are "No module named 'experiments'". There are 87 test functions (from `grep -c "^def test_"`), which parametrisation expands to 174.
- Provenance: the main checkout has no tests/sim (`ls tests/` lists only `harness`). So the run that produced those 174 named failures cannot have run main's tree at 6f571aa. Together with the clean worktree at fca3464, this supports the package's account that fca3464 is what ran.
- I tried to reproduce the run from a `git archive` of fca3464 in my scratchpad. The guard blocked it, so I have not reproduced the failure myself.
- `./h check`: C0 to C15 all PASS.
- On paper, I checked whether each spec 16 item 19 break would turn a test red:
  - Selling a spoiled unit: caught by test_fifo_picking_spoilage_and_ageing (the on-hand-at-age->=S assertion and the pick_and_spoil oracle).
  - Skipping holding cost: caught by test_every_cost_term_follows_section_7_at_true_values and the reward identity.
  - Delivering a day early: caught by test_arrivals_follow_the_true_lead_time.
  - Valuing leftover stock at zero: caught by test_leftover_stock_is_worth_its_cost_at_default_v_T and the reward identity.
  - Ignoring the lift cap in the demand draws: caught only by the GoF test at price index 0 (SKU 1 with beta -20, SKU 3 with lift 16 against a cap of 8). test_lift_cap_binds_below_list reads static_profit, which the simulator computes separately from the draws.
  - Drawing r for an edge SKU: deferred to T2.6, as D-0111 records.
- Store mechanics pinned against section 3:
  - lost sales;
  - arrivals before the observation, with purchase paid on arrival;
  - the capacity clip on inventory position after arrivals;
  - K per SKU line on the placed (clipped) order;
  - FIFO with phi;
  - write-off at age S-1 after sales;
  - holding on end-of-day stock after write-offs;
  - the overflow age bin;
  - initial cohorts and pipeline from prehistory demand;
  - the cash identity and the profit link every day, at non-default P44 to P46;
  - exact re-scoring.
  - The test copy of `naive` matches protocol 4.5, including the write-off replacement and u falling by the requested cases.

## Findings
- [major] **Nothing pins the map from the hindsight shocks to realised demand.** test_privileged_contents checks only that `shocks` is (W+T) x N and lies in (0,1). No test asserts that record demand[t,i] = CDF^-1(U[W+t,i]; lambda_{i,t}(p applied), k_i, pi_i) day by day, or that prehistory rows give sales_hist. The hindsight bound in spec 14.4 and protocol 4.5 rests on this identity. If the simulator indexes U by t instead of W+t, or draws at the requested price instead of the clipped one, every current test can still pass while a hindsight solver reading `shocks` optimises a different demand path from the one the arms faced. The "bound" then stops being a bound. The same test would also pin, deterministically, that demand responds to today's applied price (section 3, step 5). Today only test_shocks_do_not_depend_on_actions guards that, and only probabilistically, on 40 derandomised examples. This belongs in T2.2 because T2.3 is built to pass exactly these tests.
- [major] **The model channel's contents are not tested.** The test checks t, T and that `shocks` is absent. Nothing checks that "model" returns the true values under each shift factor (beta x s_b, c x (1+s_c), L + d_L, S under f_S, the (1+s_D) scale, log_base, k, pi). Nothing checks that it carries no shock-equivalent under another key. A channel that returned book values would make `oracle` a book-value planner on shift worlds, and every NS on the shift study would be normalised by the wrong reference.
- [major] **Censoring parity on the reward channel is untested.** Spec 14.5 says ArmView.step returns the reward "only in train-world fitting and training". Spec 14.3 says "at evaluation, no arm receives the reward". That rule underwrites three things:
  - exact re-scoring at P44 and P46;
  - the invisibility of the cost shift, since the reward is computed at true c;
  - the claim that no arm sees lost units when pi_L > 0.
  test_arm_view_exposes_no_path_to_the_simulator compares only the final observation. test_cost_shift_is_invisible_for_any_actions compares observations and infos but not what the view returns as reward. The spec also does not say how the view knows which phase it is in (see question 2). An adaptive arm, a language model with its history for instance, that is handed rewards on shift-world evaluations could infer s_c.
- [major] **The fail-first record names the wrong commit (known weakness 1).** I accept the corroboration above for the substance of "they fail before the simulator exists". The cited record still has to carry the right provenance. The fix proposed is to rerun from main after the merge. That fix can only be made while main has no storegym, so the ordering has to be guaranteed, not assumed.
- [major] **No task owns the mutation evidence (known weakness 2).** The repository holds no evidence that these tests catch bugs. My paper check above says item 19's breaks would be caught, but that is an argument, not a run. T2.3's acceptance ("passes every T2.2 test ... no test was weakened") does not require the breaks. T2.9 is an exploit audit, not a mutation check. Nothing names who breaks storegym on purpose, under a registered run, before G2.
- [minor] The property worlds are small: T is 1 to 14, N is 1 to 4, 40 derandomised examples. Ageing into the 61-bin shape over a 180-day horizon is covered by one example, test_overflow_age_bin_holds_old_non_perishables. One property example at official shapes (N=50, T=180), or the `deep` profile in T2.3's registered run, would cover the long-horizon paths a learner will actually exercise.
- [minor] test_lift_cap_binds_below_list sets unit_cost to 0.1 * p without rounding (0.24000000000000002 and the like). If the loader enforces item 18's whole cents strictly, this test fails for a reason unrelated to the cap. Round the costs.
- [minor] The no-peek test runs only `random` and `naive`. lab-sim-testing requires every baseline, and the oracle with its extra information stated, to go through it. Protocol 4.9 gives pto's to T3.2. H*, the PPO wrapper and `oracle`/`oracle-list` need named owners that reuse test_no_peek's harness.
- [minor] Under phi = 0.3 the hypothesis worlds hit half-integer values of phi*s, where floor(phi*s + 0.5) depends on float evaluation. A simulator that computes the split in exact or integer arithmetic could disagree with the oracle at a tie, although both are faithful to the spec. Either pin the arithmetic in the contract or drop phi = 0.3 for a value without ties.
- [minor] On the brief: the package is fair. It points to the artefacts, lists its own weaknesses and does not suggest a verdict. The launching message did not summarise the work in place of the evidence.
- Scope note, not a finding against T2.2: the simplifications that could change the ranking of policies sit in the spec, not in these tests. They are L1 (no substitution, no per-delivery fee), L7 (FIFO and one price per day bias against markdowns), L13 (capacity on inventory position), L20 (1-day lead times flatter base-stock) and L23. T1.10 reviewed them. The tests pin the spec as written, which is what T2.2 should do. Cost values and ranges are T2.5's. The tests sample P31, P32 and P44 to P46 only inside the stated ranges.

## Questions
1. Will T3.3's hindsight solver compute demand from `privileged("hindsight")["shocks"]`? If it will, add the reconstruction test from the first major finding to T2.2 before T2.3 starts: record demand equals the inverse CDF at U[W+t] and the applied price for every t, and sales_hist equals the inverse CDF at U[W+d] at list for prehistory days. If it will not, say how the hindsight bound gets the realised demand path, and which test ties it to the simulator.
2. How does ArmView know whether it is in training or evaluation, given spec 14.5's rule on the reward? Is it a constructor flag from the runner, or HARNESS_RUN_KIND? Which test pins that an evaluation view returns no reward (or a constant)? If the spec is silent, this is a question for the spec's author before T2.3, not a reading for test-engineer to pick.
3. Who runs spec 16 item 19's breaks against storegym, under a registered run that can be cited, and in which task's acceptance or which G2 condition is that recorded?
4. What guarantees that the fail-first rerun from main happens before any storegym code reaches main? Without that, a correctly attributed fail-first record can never be made.
5. Which keys does `privileged("model")` return? Will a test assert, for each shift factor, that those values equal simkit.full_truth's, and that no key carries U or realised demand?

## Verdict
revise. The ten properties in the acceptance text are covered, and the oracles re-derive each quantity from the spec rather than from the simulator. The accounting, conservation, FIFO, lead-time, capacity and censoring tests are the ones I would want for a lost-sales, perishable, case-pack store. The failure before the simulator exists is shown in substance, though the cited record carries the wrong commit. I am not passing yet because three cheap tests are missing, and each protects something the paper's claims stand on: the hindsight shock-to-demand map (the bound), the true values in the model channel (the normaliser on shift worlds), and reward withholding in the arm view (censoring parity and shift invisibility). T2.3 is built to pass exactly this suite, so they must land before the simulator is written, not after. My verdict changes to pass when four things are in place:
- those three tests are on the branch, or questions 1, 2 and 5 are answered with a decision that names an owner and a deadline before T2.3 starts;
- question 3 has a named owner;
- question 4 has a stated ordering;
- the remaining majors are answered in writing.
