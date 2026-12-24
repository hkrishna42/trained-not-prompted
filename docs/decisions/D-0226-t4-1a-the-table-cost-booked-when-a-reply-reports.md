# D-0226: T4.1a: the table cost, booked when a reply reports no cost, prices a reasoning token at the reasoning price in place of the completion price: request + prompt_tokens x prompt + completion_tokens x completion + r x max(internal_reasoning - completion, 0), with r every output token when the reply reports no valid reasoning count. It replaces D-0221's sum, which priced reasoning on top. Otherwise D-0221 and D-0208 stand

- Date: 2026-12-24T20:51:31Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.1a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0221

## Context

D-0221 added internal_reasoning to the completion price, so it would be safe whether that price replaced or was added to completion, since OpenRouter's docs do not say. The lead's review for Hari of t41a at a6500fa (finding 2) reported that OpenRouter's public model list had 39 of 489 models with internal_reasoning above 0, 38 equal to their completion price, 1 lower and none dearer. llm-engineer checked it the same day: GET https://openrouter.ai/api/v1/models, read 2026-12-24T20:49Z, 489 models; internal_reasoning above 0 for 39, equal to completion for 38, lower for 1 (perplexity/sonar-deep-research: 0.000003 against 0.000008), dearer for none; the makers are google and perplexity. Under D-0221, for those 38 models the table cost of a reasoning-heavy reply, and the reserve, would be booked at nearly twice what is charged. OpenRouter's reasoning page: reasoning tokens 'are considered output tokens and charged accordingly', and sit inside completion_tokens.

## Options considered

(a) D-0221's sum, safe under both readings; (b) reasoning in place of completion, exact: (completion_tokens - r) x completion + r x internal_reasoning; (c) (b) without the discount when reasoning is cheaper: completion_tokens x completion + r x max(internal_reasoning - completion, 0)

## Decision

(c). cost = request + prompt_tokens x prompt + completion_tokens x completion + r x max(internal_reasoning - completion, 0), cost_source 'table', where r is the reported completion_tokens_details.reasoning_tokens if it is a finite number of at least 0, else completion_tokens. For the 38 listed models whose prices are equal, and for every model without a reasoning price, this is D-0193's formula; for a dearer reasoning price it is exact under the in-place reading; for a cheaper one it books the completion price. The reserve goes back to max_tokens x max(completion, internal_reasoning) (the stop's decision, recorded with this one), and a table cost is never above it. D-0221's handling of a missing or invalid reasoning count, and everything D-0208 keeps, stand.

## Why

Every listed model with a reasoning price has it equal to or below its completion price, which reads as one price stated twice, a reasoning token billed in place of an output token, and not as a surcharge; OpenRouter also says reasoning tokens are charged as output tokens. Under that reading (a) doubles the output part of every timeout's reserve and of reasoning-heavy table costs for those models, which would stop a campaign early and overstate spend. (c) is exact when the reasoning price is dearer and never below the in-place charge when it is cheaper, where (b) would book less than the completion price if the reading were wrong. The list does not state the reading, so this is an inference from it, not a documented rule. Tests: test_the_table_cost_prices_reported_reasoning_tokens_at_the_reasoning_price_in_place_of_completion (3 cases: dearer, equal, cheaper), test_a_reply_with_no_valid_reasoning_count_is_priced_as_if_every_output_token_were_reasoning (6 cases), test_a_table_cost_is_never_above_the_reserve.

## How we would know it was wrong

T4.3's replies from a model with internal_reasoning above 0 report usage.cost above (c)'s formula for their reported tokens, which would mean the price is added, not substituted (then D-0221's sum comes back by a new decision before T4.7); or OpenRouter documents internal_reasoning as an addition; or the list gains models whose reasoning price is dearer than completion and T4.3 picks one, in which case (c) is checked against that model's usage.cost.
