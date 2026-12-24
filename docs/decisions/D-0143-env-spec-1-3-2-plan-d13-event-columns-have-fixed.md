# D-0143: env_spec 1.3.2 (plan D13): event columns have fixed names in a fixed order, the same in every world; the text prints the names, and the array keeps positions only

- Date: 2026-12-24T02:02:52Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

cal_events carries E_cat event columns, at the granularity T2.4 chooses (event name or event type), with no names, so the wrapper's render(obs) can print only E1, E2, ... (T2.3 plan D13). A language model reads 'Thanksgiving in 3 days' and not 'E7 in 3 days'. 14.2 asks for 'the same event categories as the array'.

## Options considered

(a) codes E1..E_cat in the text, with a legend in the rules text; (b) names in the observation, which a Gymnasium Box cannot carry; (c) fixed names in a fixed column order, the same for every world, recorded with the parameter file, and printed by the wrapper from that list as a constant.

## Decision

(c). The columns are every event name, or every event type, of the M5 calendar, whichever T2.4 selects, in an order T2.6 fixes and records with the parameter file. The wrapper takes that list as a fixed input, not from the world, and prints each event by its name. A configuration with no list (the small configurations of 14.6) prints E1 to E_cat.

## Why

A list that is the same in every world carries no world information, just as fixed SKU positions do (D-0047), so the text still carries exactly the observation's information. The names are the public calendar a manager reads. Printing them inline gives the language-model arms the calendar as a manager sees it, which matters for H1: the prompted baseline must not be weakened by a presentation choice. A legend (a) carries the same information but makes the model cross-reference it every day.

## How we would know it was wrong

T2.4's selected coding produces columns that are not the same across worlds. Or the parity test cannot parse the names back to the columns.
