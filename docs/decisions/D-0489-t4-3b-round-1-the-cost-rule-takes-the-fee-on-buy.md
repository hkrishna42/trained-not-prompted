# D-0489: T4.3b round 1: the cost rule takes the fee on buying credits as an input, and refuses the same model twice

- Date: 2026-12-28T16:14:17Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The lead ruled that the 600 USD contain OpenRouter's fee, since it is Hari's money whoever takes it. The fee (5.5% by card, 5% by crypto, read 28 December 2026) is added on top of the credits bought. The auditor also found that a choice could name one model twice.

## Options considered

(a) type 568.72 as the unspent money; (b) a constant in the program; (c) an entry 'fee' that must be given, 0 if none. Same model twice: warn, or refuse.

## Decision

(c): limit = 0.9 x unspent / (1 + fee), and the money needed for a step = total x (1 + fee) / 0.9. unspent_usd counts money already spent with its fee. The same model twice is refused, also at two hosts. A planning estimate also gives the output tokens a day up to which 12 pairs and 6 pairs hold.

## Why

Hari and the harness speak of 600, so a hand-made 568.72 would hide a division; a constant would go stale when the fee changes. 9.1 asks for different models. The output limit says more than any single assumed count.

## How we would know it was wrong

credits are bought without a fee, or the harness starts to book the fee itself, which would count it twice
