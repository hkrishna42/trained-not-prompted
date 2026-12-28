# D-0453: T2.5a: how the P42 share check forms the two halves of sellers, what it shows of one to four SKUs, and the unit of cover

- Date: 2026-12-28T14:48:33Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.5a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 10.10 (row T2.5a), env_spec 7.1, D-0114 and D-0115 fix the test, the four cells, the 20% rule and the reports beside it. Three details are open: how the top half and the bottom half of the perishable sellers are formed and compared, whether a number of failing SKUs from one to four may be shown under D-0329, and in which unit cover stands beside the dry source. broekmeulen2019quantifying's ratios are 'normalised' (event 566), and nothing on file says how. No recorded sale has been read.

## Options considered

Halves: (a) all perishables together, ratio of means, not normalised; (b) within each shelf-life class, then combined; (c) each SKU divided by its class's mean first, as a guess at the source's normalisation. Few failing SKUs: (d) show their number and the share; (e) close the share. Cover: (f) sales days, n / mu_bar; (g) weeks of seven days.

## Decision

(a), (d) and (f). Ties go by SKU position, the earlier one being the slower, as storegym.assign has it, and with an odd number the middle SKU is in neither half. The record prints the dry source's cover in its own weeks of six sales days and in sales days.

## Why

(a) is what the protocol's words say, 'among perishables'. (b) gives for shelf life a figure that follows from the rule alone (0.59 and 0.58 at 15 SKUs, P37), so it would tell nothing about the data. (c) would guess a definition that nobody has read. (d): the share over a printed number of SKUs says no more than the number, which D-0329 allows for a group of one to four. (f) is what the protocol asks for ('case_pack / mu_bar (days of cover)'). None of the three touches the 20% rule.

## How we would know it was wrong

prof-or reads the halves otherwise, or the paper of broekmeulen2019quantifying, once read again, normalises in a way that makes (a) incomparable; then the ratio is worked out again and nothing else changes.
