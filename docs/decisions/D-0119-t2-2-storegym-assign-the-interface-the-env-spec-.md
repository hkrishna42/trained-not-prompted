# D-0119: T2.2: storegym.assign, the interface the env_spec 1.1 item-23 tests pin for packs, shelf lives and lead times

- Date: 2026-12-24T01:07:55Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 1.1 (sha256 78ca6b99, commit 6f3d3e4) adds section 16 item 23: the case-pack rule (P34, P42; D-0114), shelf life by sales-rate rank within a perishable class (P37; D-0115) and 1-day default lead times (P38; D-0116). These rules run where a world is generated (T2.6), not in the daily loop, and no function or parameter-file format for them exists yet. The lead asked that tests take such values from the world or the parameter file, not hard-code them, because prof-or's T1.10 review may move them again.

## Options considered

(a) defer item 23 to T2.6 like item 20; (b) pin small pure functions in storegym.assign that take the parameters as an argument, plus a DEFAULTS dict; (c) wait for T2.5's parameter-file format.

## Decision

(b). storegym.assign.DEFAULTS = {case_pack_grid (P33), kappa_pack (P34), pack_min {perishable, non_perishable} (P42), shelf_days {short: [lo, hi], medium: [lo, hi]} (P35, P36), lead_time {short, medium, non_perishable} (P38)}; case_packs(mu_bar, shelf_class, params=DEFAULTS), shelf_lives(mu_bar, shelf_class, params=DEFAULTS) (0 for non-perishables) and book_lead_times(shelf_class, params=DEFAULTS), each returning an int array in SKU position order, with shelf_class one of 'short', 'medium', 'non_perishable'. The rule tests (tests/sim/test_assign.py) draw params at random and check the formula, so they hold at any value; test_defaults_match_spec_1_1 and the spec's worked examples are the only tests that carry 1.1's numbers. The simulator tests keep reading packs, shelf lives and lead times from the resolved world (D-0109). The hypothesis worlds now draw non-perishable book lead times from 1 to 7 and perishable ones from 1 to 4 (P38's 1.1 ranges).

## Why

Item 23 names properties of a rule, which a pure function tests exactly and test-first. Taking params as an argument keeps the tests valid if T1.10's review moves a default, and lets T2.6 and T2.5's file feed the same functions. That every generated world carries these values is checked on T2.6's world configurations, not here.

## How we would know it was wrong

T2.6 implements these rules elsewhere or with inputs other than chain-wide mu_bar and class, or prof-or's T1.10 review changes a rule's form (not just its values); then test_assign.py is revised with a note citing the new spec version.
