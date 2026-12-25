# D-0253: T3.1 class H*: the readings of protocol 4.10 the code takes where its text leaves a choice, and what the arm reuses

- Date: 2026-12-25T00:54:39Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T3.1 builds experiments/arms/heuristic.py from protocol 4.10's table. 4.10 can be built as written, but its text leaves these open: which standard deviation; whether 'the next L+1 days' starts today; how many days of life a unit of a given age has left, and what a unit older than its book life counts as; where short and medium split; whether a day whose estimate is carried also counts as a widened one, and what widening means at w = H; how theta writes 'off' and 'H'; and floating point. It is also silent on what its formulas do to a SKU whose estimate is 0.

## Options considered

sd: sample (n-1) or population. Fallback counts: nested (every carried day is also widened) or disjoint. Float noise: exact ceil, or ceil after rounding to 9 decimals. Zero estimate: build the formulas as written, or add a floor on mu or a minimum order (a change of the class). Shared pieces: import basestock.py's critical_ratio, z, list index and 7-day minimum, or copy them into the arm's file.

## Decision

(1) sigma is the sample sd, as D-0166's basestock. (2) The next L+1 days are today to today+L: the order is placed before today's demand (env_spec 3), and the order placed tomorrow arrives on day L+1. (3) A unit of age a has SL - a days of sale left, today included (env_spec 3 step 8); a unit older than its book life, which a longer true life can produce, counts as having at most k days left for every k. (4) Short is book life 1 to 7 (P35's upper end, storegym.assign.DEFAULTS), medium above, as D-0165's runner splits them. (5) estimation_fallbacks_by_class is {class: {widened, carried}}, disjoint: widened counts SKU-days whose estimate came from all H days because the last w held fewer than 7 in-stock days, carried those where all H held fewer than 7. At w = H nothing can widen, so widened is 0. The runner computes both from the record's sold-out flags and THETA['w'] (protocol 5.1), not from the arm. (6) theta: K is the length of D; (m_O, D_O) are one value, None = off; w None = H. (7) cases = ceil(round((S - IP')/pack, 9)). (8) On a carried day every weekday factor stands; on a fresh day only the undefined ones do. (9) Built as written, a SKU with mu = 0 has s = S = 0 and is never ordered; once its shelf is empty its days are sold-out days, so the estimate stays 0 for the rest of the episode. No floor is added. (10) critical_ratio, the normal quantile, the list index and the 7-day minimum are imported from experiments/arms/basestock.py.

## Why

(1), (4) keep one definition across the lab's code. (2), (3) follow the simulator's order of events. (5) lets the three sources of an estimate sum to the SKU-days; nested counts can be recovered by adding. (7) mu (L+SL) with mu a ratio of integers misses an exact integer by one unit in the last place often enough (9/7 x 21 = 27.000000000000004) that an exact ceil orders a whole extra case, against 4.10's 'the fewest'. (9) 4.10 says the formulas are the class and T3.1 may not change them; the behaviour is reported so prof-or and protocol-author can judge it before attempt 0 runs. (10) the formulas are the same, are tested, and are not tuned; the cost is that the attempt-0 hash of heuristic.py alone does not cover them, so basestock.py's hash is recorded beside it and arm:heuristic must be frozen with both files.

## How we would know it was wrong

prof-or or protocol-author reads any of (1) to (8) differently; the pilot shows many SKU-days with mu = 0 and an empty shelf, which would make H* weaker than a competent operator on slow items and needs a protocol amendment before attempt 0, not a tuning attempt; or basestock.py changes after attempt 0's hash is recorded.
