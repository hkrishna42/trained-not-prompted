# D-0326: T2.6c: check_world holds V20's rule on the book cost, and repeats the test that a world is JSON

- Date: 2026-12-28T01:17:03Z
- Actor: sim-engineer
- Session: S-0445
- Task: T2.6c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 16 item 15, as amended, lists the refusal of a book cost above list (V20) beside the parameter loader's rules. The parameter file has no cost: the generator works it out for each world. V5 has check_world hold every rule of the loader but the seal's table, D-0109's rule on JSON included, and the loader makes its private copy through JSON before it asks the table.

## Options considered

V20: (a) params.load works out every cost itself; (b) check_world compares cost and list price in each world. JSON: (a) load_world tests it once and check_world takes a flag; (b) both test it.

## Decision

(b) for both: check_world compares the book cost with the list price in every world, and it tests for JSON itself although load_world has done so just before.

## Why

V20: a second copy of the cost rule in storegym could differ from the one that makes the worlds, and check_world sees every world, a small configuration too. JSON: check_world is also called alone, on a world read back from its file, and a flag would let a caller leave a rule out. In a scratch timing on a simulated world of 50 SKUs and 180 days a load took 10.5 ms in place of 8.1 ms; no registered run has measured it.

## How we would know it was wrong

loading worlds shows up in a training run's time, or a parameter file is accepted whose worlds are then refused for their cost and nobody expected it.
