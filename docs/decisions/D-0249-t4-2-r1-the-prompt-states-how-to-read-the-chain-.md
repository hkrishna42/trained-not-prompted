# D-0249: T4.2 r1: the prompt states how to read the chain's estimate of an item's price sensitivity from its list price and unit cost, and what follows for pricing. Otherwise D-0245 stands

- Date: 2026-12-25T00:07:08Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0245

## Context

prof-rl r1, first major. D-0245's prompt said the elasticity 'is not shown to you' and that list price is a sensible everyday price. env_spec 11 says one parameter can be read off the observation by design: b_hat = list / (list - cost), the rule of 5.2. So the prompt called available information unavailable, and gave the conclusion without its reason. That steers the prompted arm away from gains the other arms can take, which favours H1.

## Options considered

(a) state the rule and its consequence; (b) say only that thin margins go with price-sensitive customers; (c) correct the sentence and withhold the rule, with the bias stated

## Decision

(a). prompts/llm.md now says: the estimate is the list price divided by (list price minus unit cost); the true sensitivity can be higher or lower, and only sales at prices other than list show it; if the estimate is right, list is about the best everyday price, and if customers react less or more, a price somewhat above or below earns more; try another price for several days and keep what earns more. SHA-256 of prompts/llm.md: ee985f051466a39d7ba39509956d3b5a81a6719257484d26de54bd48e726336f. The rest of D-0245 stands: the rules text is appended by code, the demand form is given in words, the labels and the bare price are spelled out, the only digit is the notes cap, the text is the same for every model. As the ledger note on D-0245 says, the text was written before any call of a prompted arm, after T5.1's smokes with a 0.6B model. T4.4 records attempt 0's hash (protocol 4.2).

## Why

Protocol 4.8 lets every arm's designer use all of env_spec, and env_spec 11 names the rule of 5.2 as knowledge that goes into code for heuristic and pto and into prompts for these arms. It is a rule over two fields the message prints, not a coefficient or a world's true value, so 9.2 allows it; the reviewer reads 4.8 the same way. (b) would leave the model to guess the size, which the others' code computes. STILL WITHHELD, with the direction: the margin band and the limits of a world's draw around the estimate, because they are parameter values, which a prompt may not state (9.2). A designer who codes them can tell which items' estimate is exact at nominal (5.2, what r = 1 means, ii). Withholding them favours the other arms, and so H1, by an amount we have not measured. The paper should say so beside H1.

## How we would know it was wrong

prof-rl or integrity-auditor reads the rule as a coefficient under 9.2; or T4.3's pilot shows a model computing the estimate wrongly often enough that the words mislead; or test_the_prompt_* fails
