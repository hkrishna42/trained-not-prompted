# D-0604: T2.9e's tests: how a record and a line name v, and which programs refuse to join lines

- Date: 2026-12-29T17:52:52Z
- Actor: test-engineer
- Session: S-0445
- Task: T2.9e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0600, 3 says that every episode record and line made at v below 1 names its v, and that no program joins lines of different v. It names neither the field nor the programs. The tests are written before the code, so they have to fix something.

## Options considered

(a) one field name, terminal_excess_value, in the world, the privileged channel, the record, episodes.jsonl and by_sku.jsonl, absent at v = 1; (b) the same, but written at v = 1 too; (c) a name of its own in the lines. For joining: (i) every program that reads episodes.jsonl; (ii) only those that compare arms and lie in the runner's code, ladder.py and ppo/pilot.py, with the analysis named on the page for stats-analyst

## Decision

(a), the one field name everywhere and absent at v = 1, and (ii), tests of a refusal in experiments/ladder.py and experiments/ppo/pilot.py only

## Why

(b) would change today's bytes at v = 1, which acceptance 2 forbids. (c) gives one quantity two names. A line without the field means v = 1, as event 5313 says. A grep of the other files in experiments/ that name episodes.jsonl shows llm_replay.py, llm_smoke.py and pto_check.py reading the lines of one run, and crosscheck.py writing them. Wrong if a program under experiments/ turns out to pair lines of two runs: then it needs the same refusal and a test.

## How we would know it was wrong

Not stated.
