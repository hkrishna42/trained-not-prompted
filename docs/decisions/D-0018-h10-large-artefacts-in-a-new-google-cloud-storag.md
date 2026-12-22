# D-0018: H10: large artefacts in a new Google Cloud Storage bucket

- Date: 2026-12-22T03:29:53Z
- Actor: lead
- Session: S-0001
- Task: T0.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0014

## Context

D-0014 accepted a private model hub or bucket and left the store and account open. In chat on 2026-12-21 Hari wrote: Google storage, details from the complychip or complychip2 project. Read on 2026-12-21 from the local folders: complychip uses Google Cloud project compliance-copilot-1b982 (Firebase bucket); complychip2 uses project charged-thought-483401-j6 with bucket compliance-test-v1. complychip2's own asset inventory (compliance-program/shared/asset-and-accounts-inventory.md, rows A09, A10, A13) says compliance-test-v1 holds uploaded customer documents and is in its SOC 2 and GDPR scope, and its service account has objectAdmin on that bucket only. gcloud on this machine has one active account.

## Options considered

(a) a new, dedicated bucket in project charged-thought-483401-j6; (b) a new bucket in project compliance-copilot-1b982; (c) reuse compliance-test-v1 or the Firebase bucket; (d) a separate Google Cloud project for this research.

## Decision

(a). A new private bucket in charged-thought-483401-j6, with public access prevention and uniform bucket-level access on, holding only this project's checkpoints and weights. Never compliance-test-v1 or the Firebase bucket, and never ComplyChip's service-account key. The bucket name follows the final names (D-0012, after T1.3), and the bucket is created before the first checkpoint that must be kept (T3.4). Creating it is a cloud change, so it needs Hari's go-ahead at that time. Storage cost is not tracked by the harness caps.

## Why

Hari asked for Google storage in one of the ComplyChip projects. Mixing research files into a bucket that holds customer documents and is under audit would be wrong for both projects. complychip2's project is the one ComplyChip currently uses and documents, and gcloud is already logged in here.

## How we would know it was wrong

Hari prefers to keep research assets out of ComplyChip's audited project and its billing; then use (b) or (d). Also wrong if the auditor cannot read the bucket from a fresh clone with access Hari grants.
