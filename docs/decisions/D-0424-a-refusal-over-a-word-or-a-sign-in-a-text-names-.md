# D-0424: A refusal over a word or a sign in a text names the phrase or the sign and the place, and neither the text nor how many sentences stand there

- Date: 2026-12-28T12:56:24Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0401 stops the run before its first file so that nobody changes the configuration's words after reading an outcome. The refusal in confirm.reworded printed the whole text (event 3955, minor 5). The one for signs that TeX does not print as they stand named the key of a claim, which ends in how many sentences stand in that place.

## Options considered

(a) The text too, as it was. (b) The phrase and the place, with the key of a claim as it is. (c) The phrase and the place, with the key without the two numbers at its end.

## Decision

(c), for both refusals. A cell of a table is named by its table, the number of its row and its column. Row D53 of docs/review_responses/T3.7d-expected.md.

## Why

How many sentences stand in a place can tell an outcome: three under the pilot in the abstract say that both of 13.5's rules were met. The place and the phrase are enough to add the missing words.

## How we would know it was wrong

A refusal of this kind contains a figure, a verdict or a sentence of the run, or whoever has to repair the configuration cannot find the place from it.
