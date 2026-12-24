# D-0225: T3.4: the deterministic action at evaluation is the raw mode, each categorical's argmax over the network's outputs, not the most likely executed action after the decoder

- Date: 2026-12-24T20:49:03Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.3 and D-0217 say the policy takes its deterministic action, the mode. D-0216's decoder maps several raw outputs to one executed action: every price index at or below lo becomes lo (and at or above hi becomes hi), and every order-up-to level at or below the current inventory position becomes an order of 0. So the argmax of the raw outputs is not always the most probable executed action. A code review relayed by the lead (ae0aaf8) found the two differ on a few per cent of SKU-days after 160 rollouts in its scratch runs (not registered; no number of it is cited here).

## Options considered

(a) the raw mode: argmax per categorical over the 8 price and 21 level outputs, then decode; (b) the executed mode: sum the probabilities of raw outputs that decode to the same price and the same order, and play the most probable executed pair; (c) sample instead of the mode

## Decision

(a). train.mode() and train.Policy play the raw mode, and their docstrings say so; the cross-check scores both implementations with it through the one evaluator.

## Why

(a) is the mode of the distribution the network defines and PPO trains, it is what SB3's predict(deterministic=True) returns, so the cross-check compares like with like, and it needs no state-dependent merge in the arm. (b) is a different rule whose merge depends on the day's stock and bounds, so it would be a design change for T3.6 to try as a tuning attempt under 4.2, not a reading of attempt 0. (c) is not 4.3's deterministic action.

## How we would know it was wrong

A reviewer reads 4.3's 'mode' as the executed action's mode (then (b) becomes a protocol reading to record, and every scored run is redone under it); or T3.6 finds that (b) scores better beyond the keep threshold (then it is a kept attempt, by the usual rule).
