# D-0181: T2.3d reads the S8 check's observation as an arm gets it: through ArmView(train=False), o_0 to o_T, every episode on one view and across world switches, exact equality, on small worlds

- Date: 2026-12-24T05:36:18Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.3d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol v1.6.4 4.3 (D-0172; reworded in v1.6.5, D-0176) asks for a test on a constrained-regime small configuration that every observation's pricing_regime is 1. It does not say through which interface, which observations, or which episodes. test_api.py::test_observation_contents_match_section_10 already compares pricing_regime with the world on every observation of random worlds of both regimes, read from the simulator directly, one episode per env.

## Options considered

(a) the simulator's own observation only, one episode per world; (b) the observation through storegym.ArmView with train=False (what an evaluated arm, PPO in S8 included, receives, env_spec 14.5), on o_0 to o_T (D-0142), several episodes on one view, episodes after reset(options={'world': w}) from a free world, at random small shapes and at official shapes (N 50, T 180), with exact equality to section 10's [1.0] (and [0.0] for the free episodes of the switch test); (c) (b) on test-family worlds as S8 runs them

## Decision

(b). Three cases in tests/sim/test_s8_regime.py. The free episodes in the switch test are a control so that a constant 1 cannot pass. No tolerance, since the field is 0 or 1. Family small, as the acceptance says.

## Why

(b) covers the paths by which the regime could fail to reach PPO's held input from the simulator's side: the field's value, each day, the final observation, a reused env, a world switch and the arm view. (a) misses a regime kept from a previous world and a view that drops the field; scratch breaks show test_api's check misses both. (c) needs an official run declared test (env_spec 14.7), which a pre-G2 test cannot make; a family-dependent fault is left to D-0176's check of S8's recorded observations.

## How we would know it was wrong

A fault that hides the constrained regime from the observation an arm receives in S8 is found while all three cases pass, or the test passes on a storegym in which an evaluated arm's observation shows 0 under the constrained regime on some day.
