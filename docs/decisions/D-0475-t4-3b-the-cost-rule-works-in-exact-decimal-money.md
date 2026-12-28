# D-0475: T4.3b: the cost rule works in exact decimal money, prices nothing itself and refuses any entry that it does not know

- Date: 2026-12-28T15:37:01Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The step reached depends on whether a total is above a limit, to the cent. Protocol 9.6 says that the rule depends on measured cost only. The logged client already has the price arithmetic (D-0226) and the reserve (D-0227).

## Options considered

(a) Decimal amounts read straight from the JSON text, costs taken from the client itself by a mock run whose test double reports the token counts, and an input that must hold exactly the known keys; (b) floats with a tolerance and a second price formula in the program; (c) the same with a warning instead of a refusal on unknown keys.

## Decision

(a). A planning estimate names its models planning/<model>, so that no line of its call log can pass for a served model, and it can run under --mock only.

## Why

Floats can put a total that equals the limit on either side of it. A second price formula can drift from the one that books the money. A refusal keeps scores out for certain: with a warning a score could sit in the input beside the costs.

## How we would know it was wrong

The client's table cost and the charge that OpenRouter reports differ by more than a rounding in T4.3's pilot, or a later part of 9.6 needs an input that is no cost.
