# D-0023: Only named lab agents get work that writes files

- Date: 2026-12-22T23:59:09Z
- Actor: lead
- Session: S-0001
- Task: T0.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

G0 r2 major finding: hguard.py checks write scopes only for agent types listed in harness/policy.json write_scopes. A subagent whose type is not listed (general-purpose, claude, Plan, feature-dev and other built-ins) gets no scope check, so the lead could have src/ written by dispatching one. All 15 dispatches so far used named lab agents (the auditor checked).

## Options considered

Lead self-restriction until Hari decides; Ask Hari for a guard change now; Do nothing and rely on the per-gate audit

## Decision

The lead dispatches only the named lab agents in .claude/agents/ for any work that may write files in the repository; built-in types are used only for read-only search, and never with write tasks. Hari decides the permanent fix in Q-019.

## Why

It closes the route at its only user, the lead, at no cost, while the guard change waits for Hari; it is easy to audit from the transcripts.

## How we would know it was wrong

A transcript shows a dispatch of an agent type not in policy.json write_scopes or board whose task wrote, or could write, a file in the repository.
