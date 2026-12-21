# D-0006: H2: prompted-arm models chosen at G1, IDs frozen at T4.4

- Date: 2026-12-21T22:14:26Z
- Actor: lead
- Session: S-0001
- Task: T0.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

PLAN.md section 9 H2, question Q-002. The prompted arms call commercial language models. The question asked which providers, and whether their API keys are exported in the shell the agents run in.

## Options considered

(a) the current flagship from two or three providers, chosen at G1, exact model IDs frozen at T4.4; (b) name providers and models now; (c) a single provider.

## Decision

(a). Hari accepted the default in chat on 2026-12-21 (his words: accept the defaults for H1 to H10). No provider is named yet; they are picked at G1, which Hari signs. Still open, needed before the cost pilot (T4.3) makes its first model call: which providers, and that their keys are exported in the agents' shell. Keys never enter the repository.

## Why

Picking at G1 uses the newest flagships at the moment the protocol freezes; freezing exact IDs at T4.4 keeps the campaign reproducible.

## How we would know it was wrong

At G1 fewer than two providers have keys available to Hari, or the cost pilot shows two flagships cannot fit under the API cap.
