# D-0221: T4.1a: the table cost, booked when a reply reports no cost, prices reasoning tokens: request + prompt_tokens x prompt + completion_tokens x completion + reasoning_tokens x internal_reasoning, with every output token counted as reasoning when the reply reports no valid reasoning count. It replaces D-0193's formula, which D-0208 kept. Otherwise D-0208 stands

- Date: 2026-12-24T20:28:56Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.1a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0208

## Context

The lead's code review for Hari (ledger note on T4.1, today): D-0193's table cost prices all output at the completion price, while the reserve uses the dearer of completion and internal_reasoning, so for a model with a dearer reasoning price and no reported cost, booked spend falls below the price table and the cap can be passed. test_a_cost_the_provider_does_not_report_... pinned that formula with a reply reporting 0 reasoning tokens. OpenRouter's docs, read 2026-12-24: reasoning tokens 'are considered output tokens and charged accordingly', and the visible output is completion_tokens minus completion_tokens_details.reasoning_tokens, so the reasoning count sits inside completion_tokens. The models page lists internal_reasoning as 'Cost for internal reasoning tokens' and does not say whether that price replaces the completion price for those tokens or is added to it. T4.1a's acceptance: the booked cost is never below what the frozen price table gives for the reported tokens, reasoning tokens included, and a reply with no reasoning-token count is covered too.

## Options considered

(a) reasoning at the reasoning price in place of the completion price: (completion - reasoning) x completion + reasoning x internal_reasoning; (b) reasoning priced on top: completion x completion + reasoning x internal_reasoning; (c) every output token at the dearer price. For a reply with no reasoning count: (d) count none as reasoning; (e) count every output token as reasoning; (f) book the reserve

## Decision

(b) and (e). cost = request + prompt_tokens x prompt + completion_tokens x completion + r x internal_reasoning, where r is the reported completion_tokens_details.reasoning_tokens if it is a finite number of at least 0, else completion_tokens (the count is absent, null, negative, a string, a bool or NaN). cost_source is 'table'. With internal_reasoning 0 or unlisted, the common case, this is D-0193's formula unchanged. The reserve's output term becomes max_tokens x (completion + internal_reasoning) (the stop's decision, recorded with this one), so a table cost is never above the reserve. Every other part of D-0208 stands: a valid reported cost is booked; a reported cost that is not a finite number of at least 0 is booked at the reserve; a sent attempt with no cost and no token counts is booked at the reserve; the table is filled at T4.3 with its date and frozen with the arm.

## Why

(b) is at least (a) whenever r is at most completion_tokens, which the documented convention makes it, so (b) is never below the table under either reading of internal_reasoning, and the docs settle neither. It costs nothing in the common case, since internal_reasoning is then 0. (c) has no count to use and over-books visible tokens. For a missing count, (e) is the upper bound of (b) over every possible r, since r is at most completion_tokens; (d) under-books exactly in the case the finding names; (f) throws away valid prompt and completion counts. Tests: test_the_table_cost_prices_reported_reasoning_tokens_at_the_reasoning_price, test_a_reply_with_no_valid_reasoning_count_is_priced_as_if_every_output_token_were_reasoning (6 cases), test_a_table_cost_is_never_above_the_reserve; all fail on 72a7c3d.

## How we would know it was wrong

T4.3's replies from a model with internal_reasoning above 0 report usage.cost equal to (a)'s formula, so (b) books more than is charged (then (a) by a new decision, if the table cost is ever used); or a reply reports reasoning_tokens above completion_tokens, so the counts follow another convention; or table-cost lines exceed 5% of a run's booked spend, which D-0208's wrong-if already checks.
