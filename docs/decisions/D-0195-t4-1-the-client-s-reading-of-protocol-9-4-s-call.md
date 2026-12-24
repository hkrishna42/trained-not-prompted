# D-0195: T4.1: the client's reading of protocol 9.4's call events and of D-0015's routing. Transport: an HTTP error status, a failed connect or send, a dropped connection, or a 200 whose body is an error, has no choice or is not JSON. Timeout: sent, with no complete reply by 600 s. Refusal: message.refusal, finish_reason content_filter or native_finish_reason refusal. Every request pins one provider with allow_fallbacks false, require_parameters true, data_collection deny and zdr true. The live sender is the standard library's urllib, unit-tested against a patched urlopen; it has made no live call

- Date: 2026-12-24T08:44:04Z
- Actor: llm-engineer
- Session: S-0001
- Task: T4.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 9.4 names the events (transport: an HTTP error status, a refused or dropped connection, a rate-limit response; timeout: accepted, no complete reply within 600 s; refusal: the provider's refusal flag or finish reason) and their handling. D-0015 asks llm-engineer to verify that OpenRouter can pin the serving provider with no fallbacks, turn off prompt retention, and report the model and provider that served a call. OpenRouter's docs, read 2026-12-24: provider routing (order, only, allow_fallbacks with default true, data_collection allow or deny, zdr, require_parameters); the API reference (response id; model, 'the model that actually handled the request'; provider, in the sample output only; normalised finish_reason tool_calls, stop, length, content_filter, error; native_finish_reason); the errors page (400, 401, 402, 403, 408, 429, 502, 503; for a request that is not streamed, a provider failing after the headers gives a 200 whose body is only an error object with an id). No API key exists in the lab, and none may be read now. No HTTP library is a dependency.

## Options considered

Sender: (a) urllib from the standard library; (b) httpx or requests; (c) the openai SDK pointed at OpenRouter. Timeout: (a) the socket timeout alone; (b) a total deadline checked as the body arrives. Served check: (a) compare the reply's model and provider with the requested model and provider slug; (b) compare them with a pair frozen from the pilot's logs (Client served=), null until set, required for official runs

## Decision

Sender (a), deadline (b), served check (b). A connect or send failure (urllib's URLError) is a transport error that was not sent, booked at 0; every failure after sending counts as sent. require_parameters is on so that no provider that would ignore a parameter (temperature, seed, reasoning) is chosen. zdr is a Client argument, default true. The live sender reads OPENROUTER_API_KEY only when it sends and puts it only in the Authorization header, which is never logged (tested); it refuses to run in a mock run (tested). It has not been run against OpenRouter: T4.3's first calls are its first live test.

## Why

urllib needs no new dependency (uv.lock is sim-engineer's) and does what one POST needs. The socket timeout alone would let a reply that trickles keep-alive bytes run past 600 s; the deadline is checked after every read, so the verdict is exact, though a stall is noticed up to 600 s after the last byte. The reply's provider is a display name (the sample shows 'OpenAI') while routing takes a slug, and the reply's model may differ in form from the requested ID, so only a pair read from real replies can be compared; until T4.3 sets it the mismatch is unknown, never assumed false. A 200 whose body is an error is a provider failure after the request was accepted, the case 9.4's HTTP error status describes, so it is a transport error; its cost is booked as for any sent request (D-0193).

## How we would know it was wrong

T4.3's replies show a refusal in another way (for example a native_finish_reason such as SAFETY, or refusal text in the content with finish_reason stop), or a 200 reply that OpenRouter documents as content is classified as transport; then the rule is restated by a new decision before T4.4's freeze, never after the first test episode. Or zdr true leaves a named model with no endpoint (503s); then Hari chooses between the model and retention, as D-0015 says. Or OpenRouter's reply names no provider, so served_mismatch cannot be computed.
