# D-0374: The realism report's rates hold for independent days, and each row has its own number for how far weeks hang together

- Date: 2026-12-28T06:44:08Z
- Actor: lead
- Session: S-0445
- Task: T2.10a
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0370

## Context

D-0370 says that the realism report's error rates hold for independent days only, and that a set with dependent days is counted later if T2.4 finds a large autocorrelation of the weekly residuals. prof-stats (event 3591, A3) points out that T2.4 gives no such number: its autocorrelation at 7 and 28 days is that of single item-store days, pooled, with each series' mean taken out. That number can look harmless while the intervals of the weekly sums are far too short. So the trigger that D-0370 names does not exist, and a reader could be reassured by the wrong figure. No M5 value has been read.

## Options considered

(a) Keep D-0370 and compute an autocorrelation of weekly residuals in T2.4. It is still not the number of the thing that is resampled, which is each row's own difference. (b) A number for each held-out row of 2.1 to 2.3 and 2.5: leave out one price week at a time, take the row's difference at the x or the weekday that it names, and give the autocorrelation of these 26 or 27 values from one week to the next, with a limit fixed now. It needs no new sums. (c) How much longer the interval gets with blocks of four neighbouring weeks. It would show longer links too, but rests on six or seven blocks (weighed by the author of T2.10a). (d) No number, only the words. Then a reader cannot tell whether the assumption is far from the data.

## Decision

(b), as version nine of docs/review_responses/T2.10a-definitions.md has it (sections 1.5 and 4, commit d9f58b3702ebf37c56c80446369af2720af7596d). Above 0.4 the row says that its interval is probably too short and that rates counted on independent days do not describe it. In 2.2 each of the two looks has a number and the row goes by the larger. The later set with dependent days is due if the number lies above 0.4 in more than a quarter of the rows that have one (5 or more of 18), and the report itself says whether it is due. It is then counted as a later, labelled addition, and the first rates stay beside it. Everything else of D-0370 stands: no fourth kind of set before the count, and both limits are printed beside the rates with the direction of each lean.

## Why

The number is about the very quantity whose interval is printed, costs nothing, and its limit is fixed before any sale is read. 0.4 is about two over the root of 26, where chance alone mostly stays below. So the number can show a strong link and cannot exclude a weak one, and the report says so. The count over 600 simulated sets also records how often chance alone passes 0.4, because the count is made once.

## How we would know it was wrong

In the simulated sets, whose days are independent, the number lies above 0.4 in far more rows than the few percent that chance allows. Then the limit does not mean what the report says of it, and it is settled anew before T2.10 is written, by a decision that names both figures.
