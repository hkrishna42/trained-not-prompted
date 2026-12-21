# D-0002: Plugin versions as installed at bootstrap

- Date: 2026-12-21T20:32:25Z
- Actor: lead
- Session: S-0001
- Task: T0.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

docs/SKILLS.md reviewed superpowers 7.1.0 (commit 522986d) and ponytail 5.4.0 (commit c018488). claude plugin list on 2026-12-21 after Hari's project-scope installs shows: superpowers@superpowers-marketplace 7.1.0 (project) and 6.3.0 (user), superpowers@claude-plugins-official 7.0.2 (user, failed to load); ponytail@ponytail 4.9.0 (project) and 4.9.0 (user). Also enabled at user scope: double-shot-latte, which hooks turn end, the same point where the harness Stop hook asks for a handover.

## Options considered

(a) proceed with what is installed and record the drift; (b) stop until Hari refreshes the ponytail marketplace and installs the reviewed 5.4.0; (c) the lead updates the plugins itself (plugins are Hari's to install per START_HERE and SKILLS.md, so not the lead's call).

## Decision

(a) proceed: superpowers 7.1.0 matches the review; ponytail runs at 4.9.0, an unreviewed version, until Hari updates it

## Why

Ponytail only shapes code style and runs Node hooks; nothing in Phase 0 depends on 4.9 vs 5.4. Blocking all work on it costs more than it protects. The drift and the user-scope duplicates are put to Hari as a question.

## How we would know it was wrong

ponytail 4.9.0 hooks interfere with the harness hooks (handover, guard), or a later review finds behaviour in 4.9.0 that 5.4.0's review would have rejected; or double-shot-latte suppresses a handover prompt.
