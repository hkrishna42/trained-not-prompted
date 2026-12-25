# D-0268: T3.1 r1: the amended class H* after the first comparison run, two rules of D-0261 replaced: sold-out days are read as lower bounds, and the estimate remembers its last w stocked days

- Date: 2026-12-25T02:28:56Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.1
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Supersedes D-0261 and carries the rest of it forward. The comparison prof-or asked for ran as R-20261225-022402-5cefa8 (development on assumed values). Both defect rules written before it (docs/review_responses/T3.1-round1.md section 1, commit 6d9773b) fired. (1) The short-life estimate with markdowns on differs from the same variant with every D = 0 by 0.070 in (d) and 0.091 in (e); the limit was 0.05. (2) SKUs that pay at their true rate spend 10.7% (short) and 11.8% (medium) of their SKU-days dropped in (d), 19.3% and 13.1% in (e); the limit was 10%. I had seen that run's profits when I wrote this: (e) has the highest of the five, +5264.9 (se 144.9) an episode against (a), and I am changing it all the same, because its short-life estimate is 0.616 of the true rate and 35% of short-life demand is lost. Causes, from the record's true demand (diagnosis only, three seeds): the price correction itself is right, corrected demand over all days is 1.02 of the true mean; the shortfall is all in the days the estimate leaves out, because days that do not sell out are the low-demand ones, 0.65 of the true mean in (e). It feeds itself: a low estimate stocks less, sells out more and reads lower still. On dropped days 52% (d) and 60% (e) of the estimates in force came from exactly 7 stocked days, because the estimate carried is the last one made as stocked days leave the window; D-0261 justified the second look with the noise of 28.

## Options considered

Low estimate: state it as a limit, as prof-or's report allows for the 0.89 it knew of; count a sold-out day's sales as they stand; read it as E[X | X >= sales] with X Poisson; or with X negative binomial at a fixed or estimated size, as pto's forecast does. Too few days: keep the calendar window and carry the last estimate; or remember the last w stocked days across the episode. Dropped SKUs: also widen the case rule with a confidence margin, or shorten the wait.

## Decision

Three replacements. (i) A day the SKU had stock to sell counts as a stocked day: soldout_hist = 0, or sales above 0. The estimate uses the SKU's last w stocked days of the episode so far, prehistory included, which the arm remembers; days that opened empty are never used. This replaces the calendar window, its widening to H, the 7-day minimum and the carried estimate. w keeps its range (14 to H) and its place in theta. (ii) A sold-out stocked day is read as demand of at least its sales: it counts as E[X | X >= sales], X Poisson with the mean yesterday's estimate gives that day (rate at list, times weekday factor, times lift of the price charged). One such step a day, no inner loop. The rate, the spread and the weekday factors all use the filled-in values. (iii) Second look: a dropped SKU with no stocked day in the H days of history is ordered by the ordinary rows if a case would pay at twice its estimate. It ends by itself when the case arrives, and the case's days join the remembered ones. Unchanged from D-0261: B1's price correction; the floor 1/(2H); department weekday factors; the spread around weekday means; the case rule with a Poisson count, disposal cost and fee; the best allowed index at or below 5 + b as base price; no case rule for a non-perishable; m_Q split, attempt 0 (0, 1); D as three depths, (2, 1, 0); basestock.py untouched. Constants of the class: lift cap 8, floor 1/(2H), factor 2, H empty days, the Poisson count. Theta: the same 15 values.

## Why

Reading a sold-out day as a lower bound is what the observation says about it, and pto already does (protocol 4.9); without it the tighter ordering prof-or asked for in M2 starves the estimate, and the comparator is weak in our favour. In exact long-run arithmetic under negative binomial demand of size 2 (R-20261225-022832-8a8e30), dropping sold-out days settles at 0.69 to 0.75 of the true mean when 15% to 16% of days sell out, at 3 and 10 a day; the Poisson step settles at 0.92 to 0.93. It leaves a known low bias (0.82 to 0.85 at 34% sold out), which is stated as a limit, but it needs no dispersion, whose value here would be the one I assumed for this configuration. Remembering stocked days makes every estimate rest on w days, so D-0261's figures for the second look apply as written, and it removes four rules for one. No confidence margin: near break-even a case is worth cents either way, so there is little to win and a margin would keep buying losing cases.

## How we would know it was wrong

In the second run the same two tests fail again: a gap above 0.05 between markdowns on and off, or more than 10% of SKU-days dropped among SKUs that pay. Then the cause is reported and stated as a limit unless it is a coding fault; I will not try a third rule on this configuration. Also if remembering more than the H days the observation holds is ruled a parity breach (4.8): then w counts stocked days inside the H days only. A loss of profit against (e) of the first run is reported and changes nothing.
