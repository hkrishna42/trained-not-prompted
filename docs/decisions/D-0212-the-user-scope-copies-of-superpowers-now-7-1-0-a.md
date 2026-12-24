# D-0212: The user-scope copies of superpowers (now 7.1.0) and ponytail (4.9.0) stay installed

- Date: 2026-12-24T20:07:46Z
- Actor: lead
- Session: S-0445
- Task: T0.7
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T0.7 asks that user-scope superpowers duplicates are disabled for this project, or that a decision says why they stay. Hari disabled superpowers@claude-plugins-official (7.0.2) and double-shot-latte for this project (.claude/settings.local.json). Two user-scope copies remain, each under the same plugin id as the reviewed project copy: superpowers@superpowers-marketplace and ponytail@ponytail 4.9.0. Claude Code switches plugins on and off by id, so disabling either for this project would switch off the reviewed copy too. The duplicate mattered: until today this session loaded the user-scope superpowers, 6.3.0, not the reviewed 7.1.0 (its injected bootstrap text at 2026-12-24T20:03:04Z is word for word 6.3.0's).

## Options considered

(a) update the user-scope superpowers to 7.1.0, so both copies are the reviewed version, and leave ponytail 4.9.0 at user scope, since the project copy is the one that loads; (b) uninstall both user-scope copies, which removes them from Hari's other projects; (c) disable by id, which also disables the reviewed copies; (d) leave superpowers 6.3.0 loading and review that version instead.

## Decision

(a). Hari ran the superpowers update on 2026-12-24 (6.3.0 to 7.1.0, user scope). Ponytail 4.9.0 stays at user scope.

## Why

After the update both superpowers entries point to the same folder, 7.1.0. The session's skill list then changed to text and a skill (diagnosing-superpowers) that exist in 7.1.0 and not in 6.3.0. For ponytail, the session's skill list carries text found in c01848810e99 (5.4.0) and not in 4.9.0. So both load at the version docs/SKILLS.md reviewed, and nothing is removed from Hari's other projects.

## How we would know it was wrong

A lab session is seen loading ponytail 4.9.0, or a superpowers version other than 7.1.0, or a later user-scope update moves superpowers past 7.1.0 without a review.
