# D-0474: T4.3b: one outage of a provider is counted as 50 full reserves

- Date: 2026-12-28T15:36:55Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The brief asks how many outages of a provider the free tenth of 9.6 can carry (docs/review_responses/T2.9c-supplement.md, U5, not in force). A stopped episode has up to 19 days without a reply, with two tries each (10.4, D-0264), and the client books a failed try at its full reserve (D-0227). U5's test before the work goes on makes six calls of at most two tries.

## Options considered

(a) 50 reserves: 38 failed tries and the 12 of the test; (b) 44: the test's six calls count once; (c) 38: the stopped episode alone.

## Decision

(a), worked out for each model from the largest reserve that the call log shows: floor(0.1 x unspent / (50 x reserve)).

## Why

It is the largest number that the texts allow, so the answer is not too hopeful. (b) assumes that no call of the test needs its second try, just after an outage. (c) leaves out money that is spent before anything goes on.

## How we would know it was wrong

U5 is signed with another number of calls or tries, or 10.4's 19 days change. Then OUTAGE_TRIES in experiments/llm_cost_rule.py changes with it.
