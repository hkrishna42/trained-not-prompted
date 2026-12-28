# D-0476: T4.3b: the token counts behind the planning estimate on docs/ops/model_choice.md

- Date: 2026-12-28T15:37:05Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Hari has to name the models before anything is measured. Our files give the size of a day's message (R-20261225-063859-c15ee8: 1,738 tokens for prompt and rules and 19,818 on average for the day; R-20261224-074232-38a62f: 21,914) and Qwen's tokenizers against our counter (R-20261224-203857-992c56: 1.084 and 1.091 times). No file gives a model's thinking tokens, the length of its notes, or the size of a policy-as-code iteration.

## Options considered

(a) One assumed output count; (b) three stated output counts, shown as cases and never as a forecast; (c) no estimate before T4.3.

## Decision

(b): 25,000 tokens in, and 1,000, 3,000 or 10,000 out per simulated day; an iteration of 20,000 in and 5,000, 10,000 or 20,000 out. For the reserve: 50,000 bytes of messages and max_tokens 32,000. List prices as OpenRouter gives them for the one endpoint that would be pinned, read by a script on 28 December 2026 at 15:27 UTC. The page shows the 3,000 case for every choice of models, and all three for the proposal.

## Why

The output dominates the cost and differs by model and setting, so a single number would look like knowledge that we do not have. (c) would leave Hari to choose without knowing which choices the 600 USD can carry at all.

## How we would know it was wrong

T4.3 measures a day outside 1,000 to 10,000 output tokens, or an input above 25,000 by more than a tenth. T4.3's measured costs replace the estimate in any case.
