---
name: lab-llm-arms
description: Rules for the language-model arms. Covers the logged client, information parity, context policy for long episodes, invalid-action handling, prompt tuning limits, the practice arm and the policy-as-code arm. Use when building, running or reviewing any arm that calls a language model.
---

# Language-model arms

Three ways of using a language model are compared with the trained and classical arms. All three get
a fair chance and a complete log.

| Arm | The model's role | Calls at test time |
|---|---|---|
| `llm-<model>` | acts every simulated day through tools, zero-shot | yes |
| `llm-<model>-practice` | same, after K dev episodes with its own reflection notes carried forward | yes |
| `pac-<model>` | writes and revises a policy file offline on dev worlds; the file then runs alone | no |

## The client

One code path for every provider. Each call appends a line to `llm_calls.jsonl` in the run folder:
provider request ID, exact model ID, parameters (temperature, reasoning settings, max tokens), token
counts, cost, latency, SHA-256 of the prompt and of the reply, timestamp. The run's `result.json`
carries `api_calls` and `cost_usd`. An official `llm-` run with no call log fails the integrity check.

Record the model ID exactly as the provider returns it, and the date. Never substitute a model.
The test double runs only when the run was started with `--mock` (the wrapper then sets `HARNESS_MOCK=1`);
mock runs cannot be official.

## Parity

- Same information as the RL observation, through the text wrapper. No extra hints, no world
  descriptions the RL policy does not get, no advice written after seeing dev failures beyond what
  the prompt budget allows.
- Same action space and bounds.
- Same context policy for every model: a fixed window of recent days plus a notes file the model
  maintains, within a fixed token budget. Fix it in the protocol.

## Events that are data

A refusal, a malformed tool call, an out-of-bounds action or a timeout is handled by the fallback
fixed in the protocol before testing (for example: keep yesterday's prices, order nothing, after one
retry on a transport error). Each event is counted and reported per arm. Do not retry until the
model behaves, and do not repair its actions by hand.

## Tuning limits

Prompts are tuned on dev worlds only, for the number of attempts the protocol allows, through
`lab-autoresearch`. Then the prompt files and model IDs are frozen as `arm:llm-<model>`. No prompt
changes after the first test episode.

## Practice arm

One model, K dev episodes fixed in the protocol. After each, the model writes reflection notes; the
notes file is carried forward and frozen before testing. This is the fair answer to "the RL policy
got to practise and the language model did not".

## Policy-as-code arm

The model edits `agents/pac/policy.py`; a fixed evaluator scores it on dev worlds; keep or discard;
N iterations; then freeze and evaluate once on test worlds with no model in the loop. The protocol
says which model does the editing and how (scripted API loop with a fixed instruction, or a coding
agent), and the paper states it. Log the iteration count and total tokens.

## Cost

Run the pilot (T4.3) before any campaign: tokens per simulated day and per episode, then the campaign
estimate. The client stops at the budget guard. If the estimate exceeds the cap, ask Hari; do not
shrink the campaign quietly, because the subset is pre-registered.

## For the paper

Model IDs and dates, parameters, prompts in the appendix, tuning attempts, counts of invalid actions,
cost per episode, and every episode's score.
