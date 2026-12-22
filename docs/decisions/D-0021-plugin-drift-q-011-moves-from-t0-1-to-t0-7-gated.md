# D-0021: Plugin drift (Q-011) moves from T0.1 to T0.7, gated at G1

- Date: 2026-12-22T03:58:23Z
- Actor: lead
- Session: S-0001
- Task: T0.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Q-011 (seq 22) was filed by the lead as blocking T0.1: project-scope ponytail is 4.9.0, not the 5.4.0 that docs/SKILLS.md reviewed; user scope also holds superpowers 6.3.0, a failed superpowers 7.0.2 entry and double-shot-latte. T0.1's acceptance asks only that the plugin versions be written into a decision record, which D-0002 does. The integrity-auditor's T0.1 review (r1, finding 4) asks for Hari's answer to Q-011 or a decision that lifts the block. Hari is away and asked the lab not to wait. Plugin installs and anything under .claude/ are Hari's to change.

## Options considered

(a) keep T0.1 blocked until Hari answers Q-011; (b) lift the block from T0.1 and add a task gated at G1 that settles the drift; (c) the lead reinstalls plugins itself (ruled out: harness paths are Hari's).

## Decision

(b). New task T0.7, Settle plugin drift (Q-011), owner lead, review integrity-auditor, gate G1. Acceptance: Hari has answered Q-011; project-scope ponytail is the version docs/SKILLS.md reviewed, or a decision records a review of the installed version; user-scope duplicates and double-shot-latte are disabled for this project, or a decision says why they stay.

## Why

The drift does not touch what T0.1 verifies (versions on record). ponytail shapes how agents write code, and code starts in Phase 2, after G1; Phase 1 produces literature and licence documents. G1 is signed by Hari, so the drift is settled before the protocol freezes and before any project code.

## How we would know it was wrong

ponytail 4.9.0 or double-shot-latte visibly changes Phase 1 work: turns ending before handovers, records skipped, or documents cut short. A Phase 1 review that finds this reopens the question before G1.
