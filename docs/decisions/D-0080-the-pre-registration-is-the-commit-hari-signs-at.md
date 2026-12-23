# D-0080: The pre-registration is the commit Hari signs at G1, frozen right after it

- Date: 2026-12-23T04:17:01Z
- Actor: lead
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor's G1 r1 B2: the lead's note planned the T1.9 freeze before Hari signs G1. But T1.9 has needs_gate G1, so ./h task start T1.9 is refused until G1 passes, and ./h gate pass does not check that a freeze exists. T1.9's acceptance also names configs/protocol, which does not exist; protocol-author decided not to create it, so the constants have a single source.

## Options considered

Freeze immediately after Hari signs, on the exact commit he signed. Ask Hari to change the harness so G1's pass requires a freeze. Create configs/protocol to satisfy the text.

## Decision

Hari's G1 signature names the commit of the final protocol and spec. Nothing in docs/RESEARCH_PROTOCOL.md or docs/env_spec.md is edited between the five reviewers' passes and that signature. T1.9 runs immediately after G1 passes: ./h freeze add protocol over the two documents at that commit, and tag prereg-v1 on it. The integrity-auditor checks that the tag is the signed commit and that git diff between them is empty. configs/protocol is not created; until T1.9's text can be amended (Q-024), its evidence says the protocol's constants live only in the protocol. This supersedes the lead's freeze-timing note.

## Why

The harness's order (gate, then freeze) is fixed, and the substance of a pre-registration is a text fixed before any data and tied to the signature. A commit hash and an empty diff give both.

## How we would know it was wrong

Either document differs between the signed commit and prereg-v1, or any data or official run exists before prereg-v1 is pushed.
