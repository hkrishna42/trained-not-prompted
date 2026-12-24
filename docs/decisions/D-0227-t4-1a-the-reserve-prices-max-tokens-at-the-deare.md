# D-0227: T4.1a: the reserve prices max_tokens at the dearer of the completion and reasoning prices again, not their sum; and the key is refused unless it is printable ASCII with no space, with a message that never shows it, when the client is made. Otherwise D-0222 stands

- Date: 2026-12-24T20:51:48Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.1a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0222

## Context

The lead's review for Hari of t41a at a6500fa. Finding 1 (must fix): _key() checked only that OPENROUTER_API_KEY was non-empty; with a trailing \r or \n, http.client raised 'ValueError: Invalid header value' with the whole Authorization value in the message, openrouter() did not catch it, and the traceback went to stdout.log, which ./h run exec writes into the run folder that is committed to the repository; the attempt also stayed booked at its reserve with no line, though nothing was sent. A key with curly quotes did the same through UnicodeEncodeError, without the key in the message. Finding 2: with internal_reasoning equal to completion, as for 38 of the 39 listed models with a reasoning price (D-0226), D-0222's sum doubled the reserve's output part. HTTP header values must be visible ASCII.

## Options considered

Key: (a) non-empty, as D-0222; (b) strip whitespace and use what is left; (c) refuse unless the whole value is printable ASCII with no space or control character, and never show it. Reserve: (d) D-0222's sum; (e) the dearer of the two, as D-0207 had it

## Decision

(c) and (e). _key() reads OPENROUTER_API_KEY with default '' and raises RuntimeError unless it fully matches [!-~]+; the message names the variable and the rule and never the value. Client.__init__ calls it when the sender is openrouter (D-0222), so a bad key refuses the client before any file is written; openrouter() calls it again when it sends. Reserve = request price + prompt_bytes x prompt price + max_tokens x max(completion, internal_reasoning) price, D-0207's formula. The rest of D-0222 stands: the key checked when the client is made, a failed merge_result removing its temporary file, and a call from inside a call to the same run refused.

## Why

(c) refuses every value that a header cannot carry, so the exception that printed the key cannot happen, and a run never starts with a key it cannot send. (b) would silently send something other than what was set, and a key that differs from the configured one should fail loudly, not be repaired. Under D-0226's in-place reading, an output token costs at most the dearer of the two prices, so (e) still bounds every attempt and every table cost; (d) doubled the output part for the listed models with equal prices. Tests: test_a_key_a_header_cannot_carry_refuses_the_client_without_showing_it (6 cases: \r, \n, tab, space, curly quotes, empty), test_a_key_of_printable_ascii_without_spaces_is_accepted, test_the_reserve_prices_max_tokens_at_the_dearer_output_price_and_counts_utf8_bytes (back to its T4.1 form).

## How we would know it was wrong

An OpenRouter key that Hari is issued contains a character outside [!-~] (then the rule is widened by a new decision, never by stripping); or any run folder holds a key's text; or T4.3's usage.cost shows the reasoning price added rather than substituted (then the sum comes back with D-0226's).
