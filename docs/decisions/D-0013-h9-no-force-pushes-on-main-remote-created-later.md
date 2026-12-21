# D-0013: H9: no force pushes on main; remote created later

- Date: 2026-12-21T22:14:28Z
- Actor: lead
- Session: S-0001
- Task: T0.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

PLAN.md section 9 H9, question Q-009. The ledger signing key exists (./h check C1 PASS). There is no git remote yet; T0.1 needs one and is blocked.

## Options considered

(a) a private remote with force pushes to main turned off, plus the signing key; (b) local repository only.

## Decision

(a). Hari accepted the default in chat on 2026-12-21 (his words: accept the defaults for H1 to H10). The signing-key part is done. Hari said earlier the same day that the remote comes later. Still open, and blocking T0.1, G0 and Phase 1: which host, pushing main, and turning off force pushes there.

## Why

A remote with force pushes off keeps an off-machine copy of the signed ledger and history that cannot be quietly rewritten.

## How we would know it was wrong

The chosen host cannot block force pushes on a private repository.
