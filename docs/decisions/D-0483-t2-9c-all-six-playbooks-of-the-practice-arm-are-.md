# D-0483: T2.9c: all six playbooks of the practice arm are read at the freeze for a rule on a numbered day (U15)

- Date: 2026-12-28T15:51:30Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item U15 keeps numbers from the models that tell an episode's length by accident. One opening is left: a playbook that changes one SKU's price on a named day lets a later reflection work the length out from that SKU's mean price multiplier. In prof-rl's example, half price for 90 days and list price after that prints 0.75 at 180 days, so the length lies between about 176 and 184. It cannot happen by accident; it has to be planned in a playbook, and all six are on file. 9.7 has only the frozen one read, and for a length that is stated. prof-rl ruled in event 4393; the lead accepts it.

## Options considered

(a) Leave 9.7 as it is. (b) Give the mean multiplier as a band or with one decimal. (c) Keep the figure, and have the integrity-auditor read all six playbooks for a rule that changes a price or an order on a numbered day, reported beside C3.1.

## Decision

(c), in prof-rl's words, as two further blocks of U15 (9.7, and the row of T6.0 in 10.10). A finding is reported and has no other consequence, unless it is a hit on 9.7's own list.

## Why

(a) misses a probe that stands in an earlier playbook and is gone from the last. (b) costs more than it saves: price levels lie 0.1 of list apart, so one decimal hides most markdowns, which are what the arm has to learn from, and it would still give the length roughly. (c) changes nothing that the arm is told, so it leans nowhere; it can only make the paper more careful about C3.1. Not reserved for Hari by the measure of events 4181 and 4184; it goes in with U15 all the same.

## How we would know it was wrong

The reading finds so many harmless rules for the first days that the report says nothing, or a playbook gives the length away without a numbered day.
