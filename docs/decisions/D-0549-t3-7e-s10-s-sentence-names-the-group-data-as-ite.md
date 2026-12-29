# D-0549: T3.7e: S10's sentence names the group data as items whose price elasticity comes from the data, and no longer as calibrated

- Date: 2026-12-29T04:40:41Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

S10's fixed sentence calls the source data 'items whose price elasticity counts as calibrated', prof-stats' words of event 3453 (E8). Protocol 13.5 as v1.11.0 has it (D-0479) says that, where most elasticities are assumed, the paper never uses that word for elasticities without the number of data SKUs of the 50 beside it. The sentence has the number of the group's items in brackets and not 'of the 50 SKUs'. The supplement of T2.9c (U23) names this place. Found when T3.7e's programs were read against v1.11.0.

## Options considered

(a) other words that need no number: 'items whose price elasticity comes from the data', as env_spec 5.2 now says of these SKUs; (b) keep the word and print 'n of the 50 SKUs' beside it, in this group's name alone; (c) leave it to T3.7f

## Decision

(a), in analysis/products.py, with the number of items in brackets as before

## Why

(a) holds whether or not the 50 percent rule applies, so the program need not ask. It fits the sentence's opening, 'Split by where the items' price elasticity comes from', and claims no more than the text does. (b) would give one group another form than the other two and has to be right in every sentence that uses the name. (c) leaves a word that the text has taken out in a program that prof-stats is about to read. prof-stats ruled the old words, so it is asked to confirm the new ones in round 2 of T3.7e.

## How we would know it was wrong

prof-stats rules another name for the group, or the text gives the word a place in S10 again
