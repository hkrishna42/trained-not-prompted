# D-0315: T2.4a: five small readings that the texts leave to the code, and what stops a run

- Date: 2026-12-27T23:17:43Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The rulings settle every gap that can move an estimate. These points touch only what is asked, printed or refused.

## Options considered

(1) The question on SKUs that are not data-sourced: overall only, or by class. (2) Holdout coverage: of whole-number intervals, or from the non-randomised PIT. (3) Reads: once for all purposes, or one read per purpose. (4) A department in which no price ever leaves its reference, or an item rule that nothing passes: go on with the prior, or stop. (5) The questions for Hari: worked out from all files, or from the open record.

## Decision

(1) Asked if the share is above a half overall, among the perishable or among the non-perishable SKUs; short and medium are printed too. (2) Judged from the PIT; the whole-number intervals stand beside it with the coverage that a right model would have. (3) One read per purpose, and the item rule asks only whether a price record exists, so no train-and-dev price after the last dev day is ever converted. (4) Stop, with a message that says no rule covers the case. (5) From the open record alone.

## Why

(1) The perishable SKUs are the ones the study turns on, and 13 of the 50 non-perishable ones alone could hide them. (2) An interval between whole numbers holds more than its nominal share however right the model is. (3) The split test can then read the dates of each purpose. (4) The prior would give an elasticity that no price supports. (5) A question can then never carry a number of a test store.

## How we would know it was wrong

A reviewer reads 5.2, 5.3 or 8.2 as asking for the other option, or T2.4 stops on (4) although the board would have gone on.
