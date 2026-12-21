# D-0005: H1: spend caps stay at the policy.json values

- Date: 2026-12-21T22:14:26Z
- Actor: lead
- Session: S-0001
- Task: T0.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

PLAN.md section 9 H1, question Q-001. harness/policy.json holds placeholder caps, not estimates: model API 600 USD, GPU 150 USD, GPU at most 0.60 USD per hour and 12 hours per machine. The cost pilot (T4.3) measures real tokens per simulated day before any campaign.

## Options considered

(a) accept the placeholders as the caps for now; (b) Hari sets other caps now; (c) no caps until the cost pilot reports.

## Decision

(a). Hari accepted the default in chat on 2026-12-21 (his words: accept the defaults for H1 to H10). Caps: API 600 USD, GPU 150 USD, GPU at most 0.60 USD/hour, 12 hours per machine. policy.json is unchanged. Only Hari raises a cap, with ./h budget set ... --actor hari.

## Why

The placeholders bound the spend until the cost pilot gives a real estimate, and check C12 enforces them on every ./h check. Changing a cap later is one command by Hari.

## How we would know it was wrong

The T4.3 cost pilot projects the planned prompted campaign above 600 USD, or the GPU tier needs more than 150 USD. Hari then chooses fewer models, a cheaper model or a higher cap before the subset is pre-registered.
