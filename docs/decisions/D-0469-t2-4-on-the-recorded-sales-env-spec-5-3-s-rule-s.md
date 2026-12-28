# D-0469: T2.4: on the recorded sales env_spec 5.3's rule selects the zero-inflated negative binomial with one seasonal harmonic, events by name and no days before an event

- Date: 2026-12-28T15:22:26Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

env_spec 5.3, item 6, asks for this decision. Every figure is from the run R-20261228-151524-51529e (dev, main at 3fcb5a32, fitting code e34f6164), the first fit to recorded M5 sales, and was put in by program. It scored the 24 specifications of item 4 on the held-out dev window, 39715 days of an item-store. The highest score is -1.83189 nats per day. Within 0.001 of it lie zero-inflated, K_s 1, event_name, E 0: -1.83216, 1373 parameters; zero-inflated, K_s 2, event_name, E 0: -1.83252, 1379 parameters; zero-inflated, K_s 1, event_name, E 3: -1.83189, 1463 parameters; zero-inflated, K_s 2, event_name, E 3: -1.8322, 1469 parameters.

## Options considered

Item 5 leaves no choice: among the specifications within 0.001 nats of the best, the one with the fewest parameters. The next one outside lies 0.00256 behind, the best without extra zeros 0.0089, and the last of all 0.01815.

## Decision

zero-inflated, K_s 1, event_name, E 0: the zero-inflated negative binomial with one seasonal harmonic, events coded by name and no effect on the days before an event. Its score is -1.83216 with 1373 parameters. The three fits to all days up to the last dev day converged in every department: suspect days dropped, suspect days kept, and unpooled. Suspect days are 21.7% of the listed days (short life 20.8%, medium 23.4%, not perishable 21.2%). Of 50 SKUs the refit gives 11 data, 0 weak, 33 edge_inelastic, 2 edge_elastic, 4 wrong_sign; this specification's own selection fit gave 6 data, 0 weak, 35 edge_inelastic, 5 edge_elastic, 4 wrong_sign. The other scores and counts are in the run's record.

## Why

The rule and the 24 were fixed before any sale was read (D-0093, D-0099, D-0304; frozen by D-0429). I worked the rule out a second time from the scores in the record, with another program, and got the same specification. The four differ by less than 0.001 nats per day, so the scores say little about which of them is right. They do speak for extra zeros and for events by name.

## How we would know it was wrong

The scores in the record are not what the frozen code gives on the registered files, or a fault in the scoring is found. Then the same rule chooses again, as a deviation.
