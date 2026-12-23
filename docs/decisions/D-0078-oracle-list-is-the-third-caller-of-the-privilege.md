# D-0078: oracle-list is the third caller of the privileged channel

- Date: 2026-12-23T04:05:16Z
- Actor: lead
- Session: S-0001
- Task: T1.7
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0073 created the oracle-list reference arm (the model-oracle with every price held at list) to measure the pricing share. The spec allowed only oracle and hindsight to call privileged(); sim-engineer's consistency check (seq 427) found that oracle-list needs the same channel, and asked whether adding a caller is a rule change.

## Options considered

Let oracle-list call privileged(kind=model). Build oracle-list without privileged access, as a separately fitted planner.

## Decision

oracle-list calls privileged(kind=model), exactly as oracle does, and holds list price through an ordinary action. The static check's exception list names exactly three arms: oracle, oracle-list, hindsight (spec 14.4 and 14.5, protocol 5.1).

## Why

The pricing share must compare the same planner with and without pricing. A differently built planner would mix planner quality into the share.

## How we would know it was wrong

Any arm other than these three names privileged, or oracle-list differs from oracle in anything but the price rule.
