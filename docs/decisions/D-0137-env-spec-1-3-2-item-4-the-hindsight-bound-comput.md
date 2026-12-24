# D-0137: env_spec 1.3.2 (item 4): the hindsight bound computes demand from the channel by the simulator's own map: the generalised inverse CDF at shocks[W+t] and the applied price; the channel carries no demand array

- Date: 2026-12-24T02:01:43Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Spec 14.4 gives hindsight 'the shock array U', and 5.1 writes D = CDF^-1(U; lambda(p), k, pi). It does not say how U's rows map to days, which price enters (requested or applied), what the inverse CDF of a discrete, zero-inflated count is, or how T3.3's solver gets the realised path (prof-or T2.2 r1, hindsight major and question 1). If the simulator indexes U by t instead of W+t, or draws at the requested price, a solver reading shocks optimises a path the arms never faced, and the bound stops being a bound.

## Options considered

(a) give hindsight the realised demand array: rejected, since demand depends on the price the solver chooses, so one recorded path holds only for the prices actually played; (b) give hindsight the shocks and fix the map in the spec, so solver and simulator compute the same function; (c) give hindsight a callable demand(t, p) from the simulator: rejected, because it is a path back into the simulator object, against 14.5.

## Decision

(b). Row r of the shocks holds day r - W. CDF^-1(U) is the smallest integer x >= 0 with F(x) >= U, where F is the count family's CDF with zero inflation included, F(x) = pi + (1 - pi) F_NB(x). Demand on day t is that map at shocks[W+t, i] and at lambda = exp(log_mean_at_list[W+t, i]) x min((p / p_ref_i)^elasticity_i, lambda_max), with p the applied price: section 6's rounded grid price at the index after clipping. Prehistory day d uses row W+d at list price. T3.3's solver computes demand this way, and no other way.

## Why

One written map, applied by both sides, makes any arm's action sequence feasible for the solver with exactly the demand that sequence would meet, which is what makes hindsight a bound. The generalised inverse is the standard quantile of a discrete distribution, and the zero-inflated form needs it written down. The test is deterministic: record demand against the map, every day and SKU, at the record's prices. It replaces the probabilistic guard of test_shocks_do_not_depend_on_actions as the evidence that demand responds to the applied price.

## How we would know it was wrong

The record's demand differs from the map at the record's price for any day and SKU, beyond the float tie described in the test. Or T3.3's bound falls below an arm's profit on any pair (protocol 10.6).
