# D-0205: T3.4's code and tests start now; no checkpoint is kept or cited until the D-0018 bucket exists (Q-028)

- Date: 2026-12-24T09:32:59Z
- Actor: lead
- Session: S-0001
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0014 (Hari's H10 default) says the durable store is needed before the first checkpoint that must be kept. The lead's note of Hari's chat words for D-0018 says the bucket is created before T3.4, with his go-ahead at that time. Q-028 asks for that go-ahead and has no answer yet; Hari is away and asked the lab not to wait. T3.4's acceptance (train.py, unit tests on a toy problem, a cross-check against a library PPO on a reduced environment) keeps no checkpoint: everything it trains is disposable.

## Options considered

(a) hold all of T3.4 until Q-028 is answered; (b) start T3.4's code, tests and cross-check now, keeping checkpoints only on local disk, gitignored and treated as disposable, with none kept or cited and nothing uploaded until the bucket exists; (c) create the bucket now without the go-ahead.

## Decision

(b). The rl-engineer builds and tests agents/ppo, and runs the toy and reduced-environment cross-check, with no checkpoint kept beyond its run. The first run whose checkpoint must be kept (T3.6 tuning, or any official training) waits for Q-028.

## Why

It matches D-0014's wording, under which the store is needed before the first checkpoint that must be kept. It keeps the PPO arm, the paper's main subject, off the critical path's idle time. (c) would act on money and a third-party account without Hari's go-ahead. Option (b) is reversible: if Hari meant no T3.4 work at all, the branch simply waits unmerged.

## How we would know it was wrong

Hari answers Q-028 that T3.4 was not to start before the bucket, or any T3.4 checkpoint is cited, uploaded or kept as an artefact before the bucket exists.
