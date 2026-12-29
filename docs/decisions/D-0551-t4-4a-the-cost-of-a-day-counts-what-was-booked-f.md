# D-0551: T4.4a: the cost of a day counts what was booked for the days that were used, and the program works it out from the call logs

- Date: 2026-12-29T14:07:16Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 9.6 asks for the mean booked cost per day of a frozen version from the episodes of its guard, evaluator or practice. It does not say whether calls count that an outage left without a reply and that a further run asked again. In a further run's log the days from file have a charge of 0 (10.4). No code of the second mode exists yet and no model has been called.

## Options considered

(a) every call booked in any run of the episode; (b) only the calls behind the days that were used, each priced where it was booked; (c) the costs of a day typed into the input, as at T4.3

## Decision

(b), read by the program from the logs of the runs that the input and --inputs name. A line from file is priced at the line of the run that made the call. A second try inside a call that stands counts. The failed calls of days that were asked again do not.

## Why

5.5 defines the cost of an episode with days from file as what the cited runs booked for the days that were used. Event 4419, condition 4, leaves outages to the free tenth. Under (a) one bad day of a provider would be projected onto every test episode and could take pairs. (a) is the more careful with money, so the page marks (b) as a reading, S1. (c) would have somebody work out and type a mean by hand.

## How we would know it was wrong

prof-rl or the integrity-auditor reads 9.6 as (a), or the free tenth does not hold the outages that come while the test episodes are played
