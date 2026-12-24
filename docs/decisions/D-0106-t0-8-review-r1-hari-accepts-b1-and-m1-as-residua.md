# D-0106: T0.8 review r1: Hari accepts B1 and M1 as residuals now, the harness is hardened before G2 (new task T0.10)

- Date: 2026-12-24T00:15:13Z
- Actor: lead
- Session: S-0001
- Task: T0.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor T0.8 r1 (docs/reviews/task-T0.8__integrity-auditor__r1.md) is revise. B1: C15 starts at the first signed hari event, so a holder of the HMAC key (readable by agents, Q-018) can rewrite the ledger from seq 545 and strip the SSH signatures with every check passing. M1: the lead session's mcp__terminal__run_in_terminal and open_terminal_tab run commands in panes Hari types into, and hguard never sees those calls. Hari chose in chat on 2026-12-24 (AskUserQuestion): accept, one signed note.

## Options considered

(a) Hari accepts both residuals in a signed note, with per-gate controls by the integrity-auditor, and the harness is hardened later. (b) a second harness script now: a ledger-only-grows check against git, refusal when hari.pub is missing or the key has no passphrase, a deny rule for the two terminal tools, then kit approve again.

## Decision

(a): Hari signs a note accepting B1 and M1 with three per-gate controls, and new task T0.10 (owner hari, gate G2) hardens the harness

## Why

Hari asked to stop spending time on signatures and to build. The auditor named (a) as one of two ways to clear B1. The auditor ran the prefix control today on all 139 committed ledgers and found no rewrite. The gap matters most once official runs exist, and G2 comes before the pilot, the tuning loops and the official campaign, so T0.10 at G2 closes it in time.

## How we would know it was wrong

A per-gate prefix check finds a committed ledger that is not a prefix of the current one, a hari event matches no command Hari typed, or T0.10 is still open when G2 is requested.
