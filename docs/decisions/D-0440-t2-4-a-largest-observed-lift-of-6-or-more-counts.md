# D-0440: T2.4: a largest observed lift of 6 or more counts as near Lambda_max, for the second sign of D-0304

- Date: 2026-12-28T13:53:09Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0304, as event 2849 reads it, takes a largest observed lift near Lambda_max = 8 at 0.50 to 0.70 of the reference price as a sign that leaving the cap out of the fit does harm. No text says how near is near. No M5 value has been read. In the simulated fit R-20261228-124619-500c8e the largest is 6.15.

## Options considered

(a) 8 or more; (b) 6 or more; (c) 4 or more, the lower end of P25's range; (d) no limit: print the figure and let the reviewers judge it then.

## Decision

(b), and the figure is printed beside 8 whatever it is. There is no upper end: the simulator would cut a lift above 8. The sign decides nothing by itself. It only sends the figure to the lead at once, and to prof-stats and prof-or before T2.6 writes a world.

## Why

A lift can rest on as few as 28 item-store-days. By arithmetic on assumed values (true lift 8, 1.5 units a day at list, size 2 or 0.5) its standard deviation is 14% or 27%, so a true 8 can show as 6. (a) would miss that. (c) would fire for any elastic item: at an elasticity of -4 the lift at 0.70 is already 4.2. (d) leaves the reading to people who have seen the figure.

## How we would know it was wrong

prof-stats names another limit before the first read of M5 sales; it then takes the place of this one.
