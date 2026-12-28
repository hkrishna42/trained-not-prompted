# D-0491: T4.3b round 1: OpenRouter's public lists stay out of the repository; the page holds the figures used, the times and the hashes

- Date: 2026-12-28T16:14:22Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The auditor asked that the lists behind the page's counts, points and prices be kept. OpenRouter's terms (31 August 2026) restrict copying its information by scripts (7) and using its materials, compilations and data among them, without its authorisation (12). The repository is public.

## Options considered

(a) commit the replies; (b) keep them on this machine only and put figures, times and sha256 on the page; (c) keep nothing.

## Decision

(b). The planning input in configs/llm/ holds the single prices that were used.

## Why

I cannot tell whether a copy in a public repository is allowed, and the lead's ruling for that case is (b). The hashes let anybody who has the files check them.

## How we would know it was wrong

OpenRouter says that a copy may be published; then the files go in
