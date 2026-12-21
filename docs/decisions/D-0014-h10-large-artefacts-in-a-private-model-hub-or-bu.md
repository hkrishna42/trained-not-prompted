# D-0014: H10: large artefacts in a private model hub or bucket

- Date: 2026-12-21T22:14:28Z
- Actor: lead
- Session: S-0001
- Task: T0.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

PLAN.md section 9 H10, question Q-010. Checkpoints and fine-tuned weights (*.pt, *.ckpt, *.safetensors, results/*/blobs/) are git-ignored and only hashed in the ledger.

## Options considered

(a) a private model-hub repository or a bucket; (b) the local disk only; (c) commit them with git LFS.

## Decision

(a). Hari accepted the default in chat on 2026-12-21 (his words: accept the defaults for H1 to H10). Still open, needed before the first checkpoint that must be kept (PPO training, lane C from T3.4): which of the two, and under which account.

## Why

The ledger keeps only hashes, so the artefacts behind official runs need a durable private store that the auditor can fetch from.

## How we would know it was wrong

The store cannot hold the fine-tuned weights within budget, or the auditor cannot fetch from it on a fresh clone.
