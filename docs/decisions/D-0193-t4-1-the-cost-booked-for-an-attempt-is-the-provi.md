# D-0193: T4.1: the cost booked for an attempt is the provider's reported usage.cost; a price table (OpenRouter's listed pricing for the model, recorded with its date at T4.3 and frozen with the arm at T4.4) gives the pre-call reserve and, when a reply reports tokens but no cost, a table cost marked as such; a sent attempt with no reported cost is booked at its reserve; no price is in the repository

- Date: 2026-12-24T08:43:31Z
- Actor: llm-engineer
- Session: S-0001
- Task: T4.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0015 relies on the per-call cost OpenRouter reports, for the API cap (D-0005). OpenRouter's usage-accounting page (read 2026-12-24) says full usage, cost included, is in every response, and that usage:{include:true} is deprecated; its errors page says the upstream provider may still charge for prompt processing when no content is generated. The budget stop needs a bound before each call. No model is named yet (D-0006, D-0015), so no price can be sourced now.

## Options considered

(a) the provider's reported cost only; (b) a local price table times the reported tokens; (c) the reported cost booked, with the table for the reserve and as a marked fallback; (d) (c), then a query of OpenRouter's generation endpoint after each call for the final cost

## Decision

(c). Client(prices=...) takes OpenRouter's pricing fields for the model, in USD per token: prompt and completion are required, request and internal_reasoning optional; a negative value, which OpenRouter lists for routers whose price varies, is refused. cost_source is 'provider' when usage.cost is a non-negative number; 'table' when only prompt_tokens and completion_tokens are reported (request + prompt price x prompt_tokens + completion price x completion_tokens); else null. charged_usd is the cost if known; else the reserve if the request was sent (a timeout, a dropped connection, an HTTP error status); else 0 (not sent). result.json's llm block keeps reported_usd and reserved_usd apart. T4.3 fills the table from OpenRouter's model listing, with the date; it is frozen with the arm.

## Why

The reported cost is what is charged, fees and cache discounts included, and it is what T4.9 audits against the provider's export; a table alone misses both. A sent request with no reported cost may still be billed, so booking it at zero could under-count; booking the reserve keeps the booked spend an upper bound, and keeping the two apart lets the paper's cost per episode use reported costs while the guard uses the bound. (d) doubles the requests and adds a second network path; T4.9 can reconcile the reserved amounts with the export instead.

## How we would know it was wrong

T4.3's logs show usage.cost missing, or differing from the provider's export (T4.9) beyond rounding; or reserved_usd is more than 5% of a run's booked spend, so the booked spend misstates the money spent and should be reconciled through the generation endpoint or the export before T4.7.
