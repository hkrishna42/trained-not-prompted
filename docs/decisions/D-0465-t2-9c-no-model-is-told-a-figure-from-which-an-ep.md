# D-0465: T2.9c: no model is told a figure from which an episode's length follows by accident: means per day, five bands and two decimals in protocol 9.7, 9.8 and env_spec 14.2 (1.8.0), and a reader of the policy files at the freeze

- Date: 2026-12-28T15:19:57Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Protocol 9.2 keeps the length of an episode from every arm that calls a model, because with it an arm can run its stock down before the end, which 4.7 forbids. But 9.8 gives pac's model the number of fallback days by cause and the figures of 5.5, among them the clip counts, the sum of profit and the rate of price changes. env_spec 14.2 says 'No day count' of the summary that the practice arm's reflection gets, and prints five counts in it as integers. A file that fails on every morning reads the length off the count. A file that sets each price once, off list, reads 7 divided by the length off the rate, without any intent (prof-rl, events 4232 A and 4280, point 1; protocol-author, before it). No model has been called for this study, no world of the study exists and no arm has a score.

## Options considered

Counts: (a) leave them; (b) exact shares of the days; (c) five bands: none, up to a tenth, up to a half, more than a half, all. Price changes: (d) the rate of 5.5 as it is, prof-rl's first ruling; (e) the rate to one decimal place, my proposal; (f) the same five bands, as the share of SKU-days on which a price differs from the day before. Every other figure: (g) in full; (h) to two decimals. At the freeze: (i) T4.8 alone, after the test campaign; (j) also the integrity-auditor, who reads the practice arm's playbook at its freeze already.

## Decision

(c), (f), (h) and (j). Money and units are means per day. Fallback days are told for each episode, clips and price changes over all episodes together, and the band takes the place of the rate of 5.5. peak_stock_value stays a peak, and store-days are not told. In env_spec 14.2 the count of unusable fields is a band of all price and order fields, two for each SKU-day, which is how experiments/arms/llm.py (line 54) counts them. Neither the instruction of pac nor what the loop says of an attempt tells how long the tail of 4.7 is. The text says itself that a file can still look for the length on purpose. This completes D-0169 and D-0177 for the summary's five counts: Recorder goes on taking the runner's eight whole numbers and prints bands. The words are item U15 of docs/review_responses/T2.9c-supplement.md. They come into force only with Hari's approval.

## Why

An exact share gives the length as soon as the file knows its numerator, and it does for days on which it fails and for prices that it sets. One decimal place does not help if the number of changes is large (prof-rl, the lead). A ratio in full gives its denominator away. The change tells two rivals less, so it leans slightly against pac in C3.2 and the practice arm in C3.1, and slightly towards ppo where we compare it with them. By the measure of events 4181 and 4184 that makes it Hari's. The integrity-auditor's look has no other consequence than the report, as with the checks of 4.7.

## How we would know it was wrong

A model is still told a figure from which the length follows without a probe; or the bands make a model repeat an error that a number would have shown it; or text.py is changed only after T2.12 has frozen it with the simulator; or the reader finds a probe that our own instruction has suggested.
