# D-0423: 7.3's warning for few seeds also follows the break-even's sentence and 13.5's sentences, in the abstract as well

- Date: 2026-12-28T12:56:17Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

7.3 asks for the warning with every bootstrap interval that rests on few seeds per world. prof-stats found the profile without it (event 3955, blocking point 1) and asked whether another one lacks it. From the list of all columns with an interval: the break-even's in confirm.py, which stands in a sentence and in no table, had none since T3.7b; the four intervals in 13.5's sentences had it in their tables and not beside the sentences.

## Options considered

(a) In the tables and in the results alone. (b) Also in the abstract, directly after the sentence that has the interval. For 13.5's paragraph: after each of its four intervals, or once at its end in the plural.

## Decision

(b), and once at the end of 13.5's paragraph. The words are 7.3's, with a plural form of our own. A test holds the list of all columns with an interval of confirm.py and describe.py, so a new one without its warning fails. Row D52 of docs/review_responses/T3.7d-expected.md.

## Why

An abstract that prints an interval that 7.3 calls too narrow has to say so, and it is read alone. It costs one or two sentences. In the plan as it stands (12 worlds with 10 seeds) the break-even needs no warning, so this matters where fewer seeds are planned, as on P_LLM and on the development worlds.

## How we would know it was wrong

prof-writer cannot fit the abstract with the sentence in it, or an interval of the bootstrap is printed on fewer than six seeds per world without the words.
