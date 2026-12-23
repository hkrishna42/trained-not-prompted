# D-0094: Which records carry the commit Hari signs at G1 (amends D-0080)

- Date: 2026-12-23T05:02:42Z
- Actor: lead
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor's G1 r2 B2: D-0080's order (Hari signs a named commit, T1.9 freezes exactly that commit, the auditor checks an empty diff) is sound, but no harness record holds the hash. The gate-pass and freeze events store none, and the protocol header wrongly says 'the freeze record names the commit hash'.

## Options considered

Name the hash in a signed hari note before the gate pass, in T1.9's evidence and in the tag. Ask Hari for a harness change so gate pass and freeze store the commit.

## Decision

Three records carry the same full commit hash. (1) A note Hari types at his own prompt immediately before ./h gate pass G1, naming the hash of the commit he signs (./h note --actor hari 'G1 signs commit <hash>'). (2) T1.9's task evidence, naming the hash it freezes. (3) Tag prereg-v1, pointing at that commit. The integrity-auditor checks that the three agree and that git diff between the signed commit and prereg-v1 is empty for docs/RESEARCH_PROTOCOL.md and docs/env_spec.md. The protocol header's sentence is corrected to cite this decision. A harness change that stores the commit in the gate and freeze events can come with Q-024.

## Why

It needs no harness change, leaves the hash in two signed ledger records and one git object, and makes the check mechanical.

## How we would know it was wrong

The three hashes disagree, or either document differs between the signed commit and prereg-v1.
