# D-0019: H9: private GitHub remote created; push moved to T0.1b before G1

- Date: 2026-12-22T03:51:23Z
- Actor: lead
- Session: S-0001
- Task: T0.1
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0013

## Context

In chat on 2026-12-21 Hari wrote: keep going and don't wait for anything, I'll be away, you have explicit permission not to wait; then: H9: permission given to create github public repository. T0.1 needs a private git remote, and G0 and all of Phase 1 (T1.1-T1.4 depend on T0.6) wait on T0.1. D-0008 and D-0016 keep the repository private until G7. What happened: gitleaks over all 13 commits found 2 hits, both the citation key retailbench2026 in tests/harness/test_harness.py lines 292-293 (false positives). gh (account hkrishna42) created https://github.com/hkrishna42/trained-not-prompted as PRIVATE and set it as origin. The push was refused with HTTP 403, Write access to repository not granted, with both the osxkeychain credential and gh's own; the gh token is fine-grained (no X-OAuth-Scopes header) and SSH to github.com gives Permission denied (publickey). The remote therefore exists but is empty.

## Options considered

Visibility: (a) private; (b) public, as Hari wrote. Push: (c) wait for Hari to fix the credential before G0; (d) move the push, the force-push block and the fresh-clone check from the remote into a new task T0.1b gated at G1, and close T0.1 on its other clauses if the integrity-auditor accepts this.

## Decision

(a) and (d). The repository is private. To make it public Hari runs: gh repo edit hkrishna42/trained-not-prompted --visibility public --accept-visibility-change-consequences. T0.1b (owner lead, review integrity-auditor, gate G1) holds the rest: main pushed, force pushes to main refused by the host (or a decision saying why the host cannot), and run-operator's fresh-clone make check from the remote URL. Hari must give the token Contents read/write on this repository, or log in again with gh auth login, and then run git push -u origin main.

## Why

Private is the reversible reading and matches D-0008 and D-0016; public would expose the ComplyChip project ID in D-0018 and commit email addresses, and cannot be undone once cached. Hari said not to wait. G1 is signed by Hari himself, so the remote is in place before the protocol freezes. Phase 1 produces documents only.

## How we would know it was wrong

The integrity-auditor judges that G0 must not pass without an off-machine copy of the ledger. Or Hari meant public deliberately. Or this laptop is lost before the push, taking the ledger and Phase 1 work with it.
