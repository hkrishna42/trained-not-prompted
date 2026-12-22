# D-0022: The lead no longer writes scripts that sign as hari

- Date: 2026-12-22T22:55:15Z
- Actor: lead
- Session: S-0001
- Task: T0.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The T0.1 r2 audit found that the guard stops agents signing as hari only by spotting --actor hari in a command's text. A script under docs/ that runs those calls gets past it, and the signing key is readable by any process of this user. The lead's hari-approvals-2026-12-22.sh was such a script (Hari ran it himself; the auditor confirmed that from the transcripts).

## Options considered

Keep preparing signing scripts for Hari to run, with the auditor checking transcripts; Prepare only edit-and-check scripts and print the signing commands for Hari to paste at his own prompt; Prepare nothing and send Hari instructions only

## Decision

Edit-and-check scripts at most; every --actor hari command is printed for Hari to paste or type at his own prompt, never executed by a file the lead wrote

## Why

It keeps the one step that carries Hari's authority in his own hands, and makes a hari event from a lead-written file a sign of misuse rather than routine. It still lets the lead test harness edits before Hari applies them.

## How we would know it was wrong

A hari-signed event appears in the ledger whose command does not show at Hari's own prompt in a session transcript, or Hari says pasting is too slow and errors creep into what he signs.
