# D-0478: T4.3b: the token counts and the hosts behind the planning estimate on docs/ops/model_choice.md

- Date: 2026-12-28T15:43:57Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0476

## Context

Hari has to name the models before anything is measured. Our files give the size of a day's message (R-20261225-063859-c15ee8: 1,738 tokens for prompt and rules and 19,818 on average for the day; R-20261224-074232-38a62f: 21,914) and Qwen's tokenizers against our counter (R-20261224-203857-992c56: 1.084 and 1.091 times). No file gives a model's thinking tokens, the length of its notes, or the size of a policy-as-code iteration. Hosts that keep no prompts charge very different prices for one and the same model: for Kimi K3.1 Pro from 0.66/4.01 to 5/25 USD per million tokens. D-0476 took one host per model, picked without a rule, and the page's first proposal rested on that.

## Options considered

(a) One host per model, picked by judgement; (b) the maker's own price for every model; (c) the maker's own price, and beside it the cheapest endpoint that passes one rule, the same for every model. For the output: one assumed count, or three stated ones.

## Decision

(c), with three stated output counts. The rule for the endpoint: it keeps no prompts (no Safety Retention), takes max_tokens, temperature and reasoning, and names the maker's own number format or a finer one; the cheapest of these at 25,000 tokens in and 3,000 out. Tokens: 25,000 in and 1,000, 3,000 or 10,000 out per simulated day; an iteration of 20,000 in and 5,000, 10,000 or 20,000 out; for the reserve 50,000 bytes of messages and max_tokens 32,000. Prices read by a script on 28 December 2026 at 15:40 UTC. The page shows the 3,000 case.

## Why

The host moves the cost of the same pair from 425 to 935 USD for 12 pairs, more than the choice between the open models does, so a page that shows one host hides the main risk. The output dominates the rest and differs by model and setting, so a single number would look like knowledge that we do not have.

## How we would know it was wrong

T4.3 finds that the cheapest suitable host answers worse, slower or less often than the maker's own service, or measures a day outside 1,000 to 10,000 output tokens. T4.3's measured costs replace the estimate in any case.
