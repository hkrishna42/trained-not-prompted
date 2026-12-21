# D-0001: Split T0.3 along the guard's write scopes

- Date: 2026-12-21T20:31:26Z
- Actor: lead
- Session: S-0001
- Task: T0.3
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T0.3 (owner run-operator) needs pyproject.toml, uv.lock and a Makefile change. policy.json write_scopes limit run-operator to ops/, scripts/ops/, docs/ops/; pyproject.toml and uv.lock are in sim-engineer's scope; no build agent's scope covers the Makefile, though the Makefile says agents extend it from T0.3. The current lint target swallows ruff failures (|| echo) and the test target runs pytest only if tests/sim or tests/agents exist, so make check cannot fail on lint and silently skips other test folders.

## Options considered

(a) ask Hari to widen run-operator's scope (harness change, kit re-approval); (b) run-operator writes the files through Bash, which the Write guard does not scope (a workaround, not allowed); (c) new task T0.3a for sim-engineer (packaging, in its scope), the lead makes the small Makefile plumbing change, run-operator verifies on a fresh clone under T0.3.

## Decision

(c): T0.3a to sim-engineer for packaging; lead edits the Makefile lint and test targets; run-operator verifies on a fresh clone under T0.3

## Why

Stays inside the rules as written, needs no change to the harness, and keeps verification with an agent that did not write the files. The Makefile change is build plumbing, not research code; test-engineer reviews it with T0.3.

## How we would know it was wrong

test-engineer's T0.3 review finds the Makefile change hides a failure, or Hari prefers a scope change in policy.json (then he edits it and re-approves the kit).
