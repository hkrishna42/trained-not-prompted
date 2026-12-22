# D-0015: H2: prompted-arm models are called through OpenRouter

- Date: 2026-12-22T03:29:52Z
- Actor: lead
- Session: S-0001
- Task: T0.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: D-0006

## Context

D-0006 left open which providers, and that their keys are in the agents' shell. In chat on 2026-12-21 Hari wrote: H2: openrouter, and pasted OpenRouter's chat-completions example (endpoint https://openrouter.ai/api/v1/chat/completions, model openrouter/free, key as a placeholder). On 2026-12-21 OPENROUTER_API_KEY was not set in the agents' shell (checked for presence only).

## Options considered

(a) every prompted-arm call goes through OpenRouter with one key; (b) each model maker's own API with its own key; (c) a mix of the two.

## Decision

(a), Hari's choice. Unchanged from D-0006: the arms use the current flagship from two or three model makers, chosen at G1, with exact model IDs frozen at T4.4. The key is read from the environment variable OPENROUTER_API_KEY and never enters the repository; it must be exported in the agents' shell before T4.3. openrouter/free from the pasted example is a router alias, not a fixed model, and is not used for any arm. The logged client (llm-engineer) must, where OpenRouter allows it, pin the serving provider with no fallbacks and turn off prompt retention, and must log per call the model and provider that served it, the token counts and the cost. llm-engineer verifies these abilities; they are not assumed here.

## Why

One key and one client cover several model makers, and the per-call cost OpenRouter reports feeds the API cap (D-0005). Hari chose it.

## How we would know it was wrong

OpenRouter cannot pin the serving provider or report which model version served a call, so two runs on the same frozen ID could hit different models; or its fees push the campaign past the API cap; or a chosen model is not offered there.
