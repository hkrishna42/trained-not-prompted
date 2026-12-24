# D-0223: T4.1a: a sender is replaced by the live one only when it is None, never because it is falsy; params.reasoning must be an object, and its max_tokens, if set, a whole number from 1 to max_tokens (a bool, 0, a negative, a float, a string or null refused). Otherwise D-0210 stands

- Date: 2026-12-24T20:29:37Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.1a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0210

## Context

test-engineer r2 m1, probe P6c: Client set self.send = send or openrouter, so in a non-mock run a sender that is falsy (an empty list subclass holding a script) was silently replaced by the live sender and a real request was attempted. The lead's review for Hari: D-0210's check 'isinstance(budget, int) and budget <= max_tokens' accepts True, 0 and -5 as reasoning.max_tokens. OpenRouter's reasoning page (read 2026-12-24) says reasoning.max_tokens 'directly specifies the maximum number of tokens to use for reasoning', and gives no minimum. Hari asked for these fixed (lead note on T4.1a).

## Options considered

Sender: (a) send or openrouter (72a7c3d); (b) openrouter only when send is None. Budget: (c) as D-0210; (d) a whole number from 1 to max_tokens, a bool refused; (e) (d), and below max_tokens strictly

## Decision

(b) and (d). self.send = openrouter if send is None else send, then D-0210's gate by identity as before, so a falsy sender outside a mock run is refused, and one declaring mock True is used in a mock run. params.reasoning, when present, must be a dict; its max_tokens, when present, must be an int that is not a bool and lies from 1 to max_tokens. Absent reasoning or absent reasoning.max_tokens is accepted as before. The rest of D-0210 stands: the allowlist {temperature, reasoning}, the identity gate, a truthy top-level error, a reply that is not valid Unicode logged as no reply.

## Why

(b) makes the sender argument mean what it says; with (a) the truth value of an object decides whether real money is spent. (d) refuses budgets that cannot be meant: True is 1 by accident, 0 asks for no reasoning in a way OpenRouter does not document, and a negative is meaningless; a reasoning that is not an object would be rejected by OpenRouter on every day as a transport error. (e) is not taken here: OpenRouter's docs require a reasoning budget strictly below the output limit only for Anthropic models, and D-0210's accepted case of a budget equal to max_tokens is pinned by an existing test; whether to tighten it is T4.3's or T4.4's call when the model is named. Tests: test_a_falsy_sender_outside_a_mock_run_is_refused_not_swapped_for_the_live_one, test_a_falsy_sender_in_a_mock_run_is_the_one_used, test_a_reasoning_budget_that_is_not_a_whole_number_of_at_least_1_is_refused (7 cases, 5 failing on 72a7c3d; 1.5 and '10' were refused there too).

## How we would know it was wrong

A model named at T4.3 needs reasoning.max_tokens of 0 to turn reasoning off (then 'reasoning': {'enabled': false} or a new decision), or an Anthropic model is chosen with reasoning.max_tokens equal to max_tokens, which OpenRouter's docs say it rejects (then strict, by decision before T4.4's freeze).
