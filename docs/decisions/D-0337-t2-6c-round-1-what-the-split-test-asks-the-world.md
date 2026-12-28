# D-0337: T2.6c round 1: what the split test asks the worlds, and the first day of each read

- Date: 2026-12-28T03:02:52Z
- Actor: sim-engineer
- Session: S-0445
- Task: T2.6c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-stats' first review (blocking): points 1, 2 and 6 of the generator's split test compared a plan with itself, so a wrong store, a dev window 28 days early or a wrong draw would have left holds: true. Protocol 3.5 says what must hold and that it is asked of the world configurations, but not how a world shows it. Its minor finding: the reads have a last day and no first day.

## Options considered

(a) Compare the windows and draws that base_worlds records beside its worlds. (b) Read each world: store and window from its ID, days from start_date and T on the calendar, draws from elasticity and log_base; and work out the list prices, dispersions, zero shares and the log mean of env_spec 5.1 a second time from the file that belongs to the world's folder. (c) As (b), and also draw every number again from the key. For the reads: a first day for P22 alone, or for all eight.

## Decision

(b), with a tolerance of 1e-12 on the difference of logs and of ratios. A refusal names the point and every world or read that breaks it; a base world stands for those moved from it. All eight reads have a first day: 1 for the fits, the first train day for P22 and for the sales of the SKU rule, and 182 days before it for the prices of the SKU rule and of P19 and P20.

## Why

A mix-up of the two fits is the worst fault this code could have, no reader of a world would see it, and (b) finds it for one subtraction per world. (c) would test NumPy's generator again, which tests/worlds does already. The first days are those of protocol 3.4, items 2 to 4, and env_spec 15.1, and fit.run reads exactly so; 3.5 itself asks for last days only, so this is stricter. On two simulated sets the second computation is off by 2.3e-16 at most (scratch, not a registered run).

## How we would know it was wrong

A set without a fault is refused because of rounding, the fit gets a read that the texts allow and the table does not, or a fault of base_worlds is found later that all six points let through.
