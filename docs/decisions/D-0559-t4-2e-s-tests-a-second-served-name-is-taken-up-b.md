# D-0559: T4.2e's tests: a second served name is taken up by a line in a decision, which the runner reads in the ledger; the configuration and the freeze stay

- Date: 2026-12-29T14:35:06Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.2e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 9.1 lets a decision show that another served name is the same model. The names stand in configs/llm/<arm>.json, whose hash is the version of a tuning run and which the freeze arm:<arm> holds. If the second name goes in there, every earlier run becomes another version or stale (event 4789, MISSES 1), and C4 of ./h check calls official ones stale whatever the runner does.

## Options considered

(a) the name is added in the configuration, and the runner leaves served out of the comparison: harness C4 would still call official runs stale; (b) a file of its own outside the freeze: nothing guards it; (c) a fixed first line of the decision's choice, read from the ledger up to the run's start; (d) an argument of the run: it can be forgotten

## Decision

(c). The choice begins with the line: SERVED 9.1 | arm=<arm> | model=<name in the replies> | provider=<name in the replies>. It holds for runs that start after it is filed. Both pairs then count. The configuration is not changed. The policy loop (T4.6) needs the same: its test test_a_reply_stays_unused_if_its_name_is_taken_over_later replaces served in the configuration instead.

## Why

The ledger is append-only and dated, so which calls the decision covers is on record, and no earlier run changes its version. A run cannot leave the name out by mistake. The mark in an old log stays, so a reply logged before the decision stays unused.

## How we would know it was wrong

a provider's name holds a vertical bar, or the reviewers want the names of a frozen arm to change only with its freeze
