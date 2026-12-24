# D-0135: env_spec 1.3.2 (item 2, plan D2): the observation gains a field day_of_year, so the date is observable whatever K_s T2.4 selects, and the text's 'day <doy>' prints that field

- Date: 2026-12-24T02:01:21Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

When K_s = 0, section 10's season field is empty, so the array carries no day of year, but 14.2's text prints 'day <doy>' and section 11 item 5 says the date is read from it. The wrapper's render(obs) is a function of the observation, so either the text carries more than the array (against 14.2's 'same information') or it cannot print the line. T2.4 may select K_s = 0 (section 5.3).

## Options considered

(a) the text omits the day of year when K_s = 0; (b) a new observation field day_of_year, shape 1, 1 to 366, printed by the text.

## Decision

(b). day_of_year is today's day of the year (1 January is 1). season stays as the seasonal regressors, computed from it. 14.2's date line maps weekday, day_of_year and season. Section 11 item 5 now names the field as where the day of year comes from.

## Why

D-0053 made the calendar date observable, as a manager knows it. Under (a), whether the date is observable, and so what a learner can key an end-game to and what T3.9's audit means, would be set by T2.4's holdout criterion after the data are read: a choice made after seeing data. Under (b) the observation's information is fixed now: season becomes a function of day_of_year, so K_s changes only the features, not what is known. For K_s >= 1 nothing new is revealed, since season already fixes the day of year. The cost is one field in section 10 and in the tests' OBS_FIELDS.

## How we would know it was wrong

A reviewer shows that the date is not public knowledge to a store manager in the sense of D-0053. Or day_of_year lets a learner earn an end-game gain that T2.9's probe measures above the keep threshold on K_s = 0 worlds, where the season field alone would not.
