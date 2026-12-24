# D-0166: T2.8 sanity ladder: what random and base-stock are, naive at Q_max, and the ranking criterion fixed before any ladder run (train worlds, seeds 0 to 4, every world's mean in order)

- Date: 2026-12-24T04:18:11Z
- Actor: baseline-engineer
- Session: S-0001
- Task: T2.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.8's acceptance: random, naive and a simple base-stock policy rank in that order through registered runs, else the simulator is investigated first. Protocol 4.2 and 10.10 put the ladder and env_spec 7.1's capacity check on train worlds, not dev (D-0081: the protocol governs the task text). Protocol 4.5 defines naive but not what it does when floor(u/pack) exceeds Q_max, and defines neither random nor the base-stock rung. env_spec 7.1 asks for 'a simple base-stock policy at the newsvendor ratio'. No train world exists until T2.6.

## Options considered

random: uniform over the whole action space, or the test kit's mostly-small orders. base-stock: protocol 4.10's H* at attempt 0, or a pure base-stock rule from H*'s estimate and critical ratio without its tuned parts, or a normal-free Poisson quantile. Criterion: every world's mean in order, the pooled mean, or a share of pairs.

## Decision

random (experiments/arms/random.py): price index and order uniform over the whole action space each day, seeded by [eval_seed, 'random-arm'], independent of the demand stream. naive (experiments/arms/naive.py): protocol 4.5; when floor(u/pack) > Q_max it orders Q_max and keeps the rest in u, as simkit's naive_policy reads it. basestock (experiments/arms/basestock.py): list price; mean and sample sd of sales over non-sold-out days of sales_hist, sd floored at sqrt(mean), the last estimate from at least 7 such days kept otherwise; CR = g/(g + r(1-g)/365) for non-perishables (7.1) and g/(g + (1-g)(1+d)/SL + r(1-g)/365) for book shelf life SL >= 1 (4.10's form); S = mu(L+1) + z(CR) sd sqrt(L+1) on book L; order the fewest cases that bring on-hand plus pipeline to at least S, capped at Q_max. Ladder: each of the three arms runs every T2.6 train world with eval seeds 0, 1, 2, 3, 4 as a registered dev-kind run declared --worlds train, from main; experiments/ladder.py (an analysis run with the three as inputs) pairs them on (world, seed). The ladder holds if on every train world the mean profit over its 5 seeds ranks random < naive < basestock. The pair shares are reported beside it. If it fails on any world, the simulator is investigated on that world before anything else (acceptance). The capacity check is basestock's order_clips over its SKU-days on the same runs, overall and by class; above 0.05, D_cap is revisited by decision before G2 (7.1).

## Why

Uniform over the space is the standard random policy, so the bottom rung needs no design. The base-stock rung reuses the protocol's own estimate and critical ratio minus every part H* tunes, so it is 'simple' and not a second H*; it cites env_spec 7.1 and protocol 4.10, not a textbook the lab has not verified. Every world in order is the strictest reading of 'rank in that order' and is the one that sends a failing world to investigation; fixing it now, before any ladder run, closes the forking path. Five seeds per world give 180 pairs per arm at T2.6's 36 train worlds.

## How we would know it was wrong

The ladder fails on some train world and the investigation finds the cause in the base-stock rung's design (for example its perishable critical ratio holding too little stock against naive's initial position), not in the simulator; then the rung, not the simulator, needs a new decision, and that finding is reported as it is. Or T2.6's train worlds differ in number or shape from protocol 3.5, so the seed count needs revisiting.
