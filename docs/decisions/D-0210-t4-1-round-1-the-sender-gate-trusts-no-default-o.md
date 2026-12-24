# D-0210: T4.1 round 1: the sender gate trusts no default: outside a mock run only the live sender, openrouter itself, runs, and in a mock run only a sender whose mock attribute is True; params is an allowlist of protocol 9.5's call parameters, temperature and reasoning, with reasoning.max_tokens at most max_tokens; a top-level error counts only when it is not null; a reply that is not valid Unicode is logged as no reply. Otherwise D-0195 stands

- Date: 2026-12-24T09:41:16Z
- Actor: llm-engineer
- Session: S-0001
- Task: T4.1
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0195

## Context

test-engineer's T4.1 review, round 1. B2, probes P6 and P6b: on 5bfda7a the gate was getattr(send, 'mock', False) != mock, so a local sender that did not declare mock ran in a non-mock run and in an official run, wrote mock false and booked cost to the lab; once Q-029 is fixed such a run would pass C4 and be citable. M4, probe P10: params was a denylist, and models, n, max_completion_tokens and plugins were accepted; OpenRouter documents models as fallback models that any error can trigger, billed at the serving model's rate, and max_completion_tokens as sharing max_tokens' meaning, while the reserve reads max_tokens only. m1, P7: a good reply with 'error': null was retried as a transport error, a second billed request. m2, P9: a reply holding a lone surrogate (a JSON \ud800 escape) made hashing raise after the request was sent, so no line was written and the run crashed. Protocol 9.5: attempts may change 'the prompt file and its call parameters (temperature, reasoning setting, maximum output tokens)'.

## Options considered

Gate: (a) the getattr default (5bfda7a); (b) openrouter declares mock False and every sender must declare one; (c) by identity: only openrouter outside a mock run, and mock is True required inside one. Params: (d) the denylist with more keys; (e) an allowlist. Reasoning budget: (f) left to the provider; (g) at most max_tokens. Null error: (h) a present key is an error; (i) only a non-null value. Lone surrogate: (j) crash; (k) hash with surrogatepass; (l) no reply

## Decision

(c), (e), (g), (i), (l). Outside a mock run the client refuses every sender but openrouter, whatever it declares; in a mock run it refuses openrouter and every sender whose mock attribute is not exactly True; Scripted still refuses to start outside a mock run. params may hold temperature and reasoning only (the output limit is max_tokens), and a reasoning.max_tokens that is not a whole number at most max_tokens is refused; seed, top_p, models, route, n, max_completion_tokens, tools, plugins, web_search_options, usage, transforms and everything else are refused until a decision adds them. _event treats a top-level error as transport only when its value is truthy, as it already did inside the choice. A reply whose text UTF-8 cannot hold is logged with reply, reply_sha256 and reply_tokens_wrapper null, event ok, and the raw body in response; the runner's parse_reply then gives the whole-day parse fallback. Routing, the timeout and the 9.4 classification otherwise stay as D-0195 says. This adds counted_as (D-0209) and a nullable reply to D-0192's line.

## Why

(c) makes a citable record possible from one sender only, the one that talks to OpenRouter. A future local sender, for example the stretch tier's small model, has to come with a decision that changes this gate, which is the point. (b) still lets a new sender declare itself live by mistake. An allowlist fails closed: OpenRouter adds parameters over time, and a denylist would pass any new one that reroutes or bills. 9.5 names temperature, the reasoning setting and the maximum output tokens; seed and top_p are not named, so adding them is a change the tuning list does not cover. A reasoning budget above max_tokens could be billed beyond the reserve on a provider that bounds them separately. A null error field carries no error. A lone surrogate cannot be hashed, counted or parsed as text; logged as no reply it becomes 9.4's parse fallback, and the raw body keeps what came. Tests: test_outside_a_mock_run_every_sender_but_the_live_one_is_refused, test_in_a_mock_run_a_sender_must_declare_mock_true, test_params_may_set_only_..., test_a_reasoning_budget_above_max_tokens_is_refused, test_a_good_reply_with_a_null_error_field_..., test_a_reply_that_is_not_valid_unicode_...; each fails on 5bfda7a.

## How we would know it was wrong

T4.3's replies carry 'error': null on failures, or a non-null error on good replies; or a parameter T4.4 needs (seed, for example) is refused, which is then added by a decision before T4.4's freeze; or replies hold lone surrogates often enough to change a score (then the parse rule is revisited, not the client).
