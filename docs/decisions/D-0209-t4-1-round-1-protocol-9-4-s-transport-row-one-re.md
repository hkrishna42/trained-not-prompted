# D-0209: T4.1 round 1: protocol 9.4's transport row, 'one retry after 30 s; if that fails, whole-day fallback', read as 'if the retry brings no reply'. A call whose retry is a transport error or a timeout counts as fallback_days_transport; a retry that brings a refusal counts as fallback_days_refusal; a retry that brings a reply is handled as any reply. The client writes the count on the call's last line as counted_as. The protocol text is ambiguous here

- Date: 2026-12-24T09:40:55Z
- Actor: llm-engineer
- Session: S-0001
- Task: T4.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

test-engineer's T4.1 review, round 1, M3, probes P8 and P8b: on 5bfda7a a call of 429 then timeout returned 'timeout', and dropped then refusal returned 'refusal', and the docstring told the runner to count rec['event']. Protocol 10.4 counts only transport fallbacks toward its outage rule (more than 18 of 180 days), and says timeouts, parse failures and refusals are the model's behaviour and never make an infrastructure failure. 9.4's timeout row says a timeout is 'the model's behaviour (long reasoning), not an outage'. 9.4's transport row does not say which row governs a retry that fails in another way. D-0195 left it open, and no test pinned either reading. No official run exists. The protocol is frozen under G1; it is not edited here.

## Options considered

(a) the last attempt's event (5bfda7a); (b) transport whenever the first attempt was a transport error and the call ended without a usable reply (transport, timeout or refusal); (c) transport if the retry brings no reply (a transport error or a timeout), and the retry's own event if it brings a reply (a refusal, or a reply that the runner parses)

## Decision

(c). On every call's last line, counted_as is the event the runner acts on and counts: 'transport' when attempt 2 timed out after attempt 1's transport error, otherwise that line's event (ok, refusal, transport or timeout). Earlier lines of the call have counted_as null. event keeps each attempt's own classification for audits. An ok call is then parsed by the runner, and a reply that does not parse counts as fallback_days_parse. The lead puts 9.4's sentence on the post-freeze amendment list for protocol-author; this reading holds until an amendment says otherwise, and in any case it is fixed before T4.4's freeze.

## Why

'If that fails' follows 'one retry' in the transport row, so it is the retry failing at what a retry is for, bringing a reply. A timeout after a transport error is that failure: the day began with an infrastructure fault and did not recover. Counting it as a timeout, as (a) does, would hide an outage that ends in slow retries from 10.4's rule, which is what the review showed. A refusal on the retry is a reply, the model's own behaviour, which the refusal row counts and 10.4 keeps out of infrastructure failures; (b) would charge it to the provider. The ambiguity, stated: the timeout row could also be read to govern any attempt that times out, retry or not, and under that reading (a) would be right for the timeout case. The protocol does not say which row governs a retry, so this is a reading, not a rule from the text. Test: test_what_a_call_counts_as_after_a_failed_retry, 7 cases, all failing on 5bfda7a (no counted_as).

## How we would know it was wrong

protocol-author's amendment reads the sentence otherwise (then the client follows it by a new decision before any official run); or the T4.3 pilot shows retries that time out after a transport error on days when the provider reports no incident, so that they look like long reasoning rather than an outage.
