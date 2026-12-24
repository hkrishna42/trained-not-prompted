# D-0208: T4.1 round 1: a reported cost that is not a finite number of at least 0 (negative, NaN, infinite, a bool, a string, a list) is booked at the reserve when the request was sent, never at the table cost; the table cost is used only when the reply reports no cost at all. Otherwise D-0193 stands

- Date: 2026-12-24T09:40:40Z
- Actor: llm-engineer
- Session: S-0001
- Task: T4.1
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0193

## Context

test-engineer's T4.1 review, round 1, M1: no test had a negative reported cost; under a break that accepted it, one reply reporting -5.0 let 12 more replies through against a cap of 1.0 (6.0 reported, 1.0 booked). Under D-0193, 5bfda7a sent such a reply to the table cost whenever it also reported tokens. OpenRouter documents usage.cost as a number in every response (usage-accounting page, read 2026-12-24).

## Options considered

(a) the table cost from the reported tokens, as D-0193 had it; (b) the reserve, as for a sent request whose cost is unknown; (c) refuse the run on the first such reply

## Decision

(b). cost_usd and cost_source are null on such a line, charged_usd is the reserve, and the amount goes to result.json's llm.reserved_usd. The raw body, with the value the provider sent, stays in the line's response. A reply with no usage.cost (absent or null) and valid token counts still gets the table cost, cost_source 'table', as D-0193 says. Every other part of D-0193 stands: the provider's valid cost is booked, the table is filled at T4.3 with its date and frozen with the arm, and no price is in the repository.

## Why

A cost field that is present but unusable means the provider's accounting for that reply cannot be trusted, and its token counts come from the same accounting, so the table cost built from them is no safer; the reserve is the bound the stop already relies on. (c) would turn one odd reply into a lost episode and leave no booked spend for it. Test: test_a_reported_cost_that_is_not_a_finite_non_negative_number_is_booked_at_the_reserve (6 cases, all failing on 5bfda7a).

## How we would know it was wrong

T4.3 or T4.9 finds OpenRouter reporting valid costs in another form (for example a numeric string), so real costs are booked at the reserve and reserved_usd grows; then that form is read by a new decision before T4.7.
