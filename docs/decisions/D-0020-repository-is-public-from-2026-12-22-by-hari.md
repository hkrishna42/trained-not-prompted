# D-0020: Repository is public from 2026-12-22, by Hari

- Date: 2026-12-22T03:55:03Z
- Actor: lead
- Session: S-0001
- Task: T0.1b
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0019

## Context

D-0008 and D-0016 kept the repository private until G7, and D-0019 created it private. After the lead's chat message saying public cannot be undone and would expose D-0018's ComplyChip project ID and commit emails, Hari ran from his own terminal: gh repo edit hkrishna42/trained-not-prompted --visibility public --accept-visibility-change-consequences, and then pushed main (git ls-remote origin: refs/heads/main at 6c98c95, equal to local main). Checked by the lead the same day: all five vendored-skill sources are MIT (GitHub licence API) and every vendored skill folder carries its licence file; data/raw/* and .env are git-ignored; gitleaks found no secrets in 13 commits; the one commit-author email is not a GitHub noreply address.

## Options considered

(a) public now, as Hari set it; (b) back to private until G7, per D-0008 and D-0016.

## Decision

(a), Hari's choice, overriding the private-until-G7 part of D-0008 and D-0016 (the Apache-2.0 choice in D-0016 stands). Every push publishes what is committed: the ledger, decisions (D-0018 names ComplyChip's Google Cloud project, its customer-document bucket and its service account), reviews, the plan and commit-author emails. From now on every commit is treated as publication: no keys, no raw third-party data, nothing D-0007 or the T1.4 licence memo keeps private. T0.1's 'private remote' clause is replaced by this decision. Ruleset 30185323 on the repository refuses force pushes and deletion of main, with no bypass actors.

## Why

Hari decided after the trade-offs were put to him in chat; the repository was empty when he flipped it, so the choice was made before anything was published.

## How we would know it was wrong

Something that must not be public is committed (a key, raw M5 data, parameters the licence forbids), or another group publishes this experiment first from the public plan. Either would call for Hari to reconsider visibility or to rewrite history himself.
