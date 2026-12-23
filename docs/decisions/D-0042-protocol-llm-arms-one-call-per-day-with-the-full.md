# D-0042: Protocol LLM arms: one call per day with the full observation and a 2,000-token notes file; D-0034's fallback adopted plus call-level rules; policy-as-code by a scripted API loop with model A; 6 practice episodes; a fixed order of cuts if the cost pilot projects over the API cap

- Date: 2026-12-23T02:31:00Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.5
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Draft v0 left the context policy, the invalid-output fallback and the policy-as-code editor open, gave 5 practice episodes and a 6x2 LLM subset as defaults, and said only 'if budget allows' for pac-B and the LLM transfer grid. env_spec 14.2 requires every observation field to be reachable and leaves the context policy to the protocol; D-0034 proposes per-SKU 'order 0, keep yesterday's price' for unparseable fields and clipping for parsed out-of-range values. API cap 600 USD (D-0005); models named at G1 (D-0006, D-0015).

## Options considered

Context: full observation every day vs a window plus read tools. Fallback: D-0034 vs naive action vs re-prompt. Policy-as-code editor: scripted API loop vs a coding agent. Budget: shrink ad hoc at T4.3 vs a pre-registered cut order.

## Decision

One call per simulated day; the message is the frozen prompt with the env_spec 14.2 rules text, the whole observation as the wrapper renders it, and the model's own notes (<=2,000 tokens, empty at episode start); the reply is one object with an action per SKU and new notes. No episode length, true parameter or identity is ever stated. D-0034 adopted for SKU fields and clips; a whole reply that cannot be parsed, or a refusal, gives the whole-day fallback; transport errors or no reply in 600 s get one retry after 30 s; no repair turn. Same validator for every arm; policy exceptions give the whole-day fallback. pac-A (pac-B): model A (B) in a scripted loop with a fixed instruction, 30 iterations, scored by the tier-1 evaluator. Practice: 6 episodes, one per dev world, fixed reflection prompt, 2,000-token playbook. Full plan P_LLM = 12 worlds x seeds {0,1}; cut order at T4.3 if the projection exceeds 90% of the unspent cap: LLM transfer set, pac-B, P_LLM to 12 pairs, llm-C, dev evaluator to 1 episode, P_LLM to 6 pairs (H1 and H3 then descriptive), then Hari decides.

## Why

The full observation is what the RL policy sees, so parity is exact and needs no tool turns; one call per day is PLAN.md's design and keeps cost predictable. D-0034 clips out-of-range values exactly as RL actions are clipped and gives a failing model no free policy. A scripted loop is logged call by call, bounded in cost and sees only what the loop gives it. Fixing the cut order now means the LLM subset is pre-registered whatever the cost pilot finds; Hari owns the last step and any cap change.

## How we would know it was wrong

The T4.3 pilot shows fallback rates high enough that the fallback, not the model, drives a score; or the rendered observation is too large for a flagship's context; or the projection forces step 6, leaving the primary hypothesis descriptive.
