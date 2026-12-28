# D-0320: The realism report's definitions and code are written now, on simulated sales only, as T2.10a

- Date: 2026-12-28T01:03:27Z
- Actor: lead
- Session: S-0445
- Task: T2.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.10, the realism report, holds up G2 and waits for T2.6, which waits for T2.4. Its acceptance names four comparisons (daily sales distribution, share of zero days, weekday pattern, price response) and no rule for any of them: not the days, not the unit that is resampled, not what counts as unlike the data. Whoever writes it after T2.4 would choose these with the data in view. The fitting code already checks the selected specification on the holdout (intervals, residuals, autocorrelation), so part of the ground is covered, and the same days must not be presented as two independent proofs.

## Options considered

(a) Leave T2.10 as it is and write the code after T2.6. (b) Write the code now, on simulated sales only, with the definitions fixed first and ruled on by prof-stats, as with T2.4a and T3.7b. (c) Drop the report and rely on the fit's holdout checks.

## Decision

(b), as a new task T2.10a (stats-analyst; reviewer prof-stats; gate G2). First a dated file with every definition that T2.10's acceptance leaves open, each with its options and what the code takes for now; prof-stats rules on it; then the code and its tests on T2.4a's simulated sets and on worlds made from a fit to them. It is frozen before T2.4 reads M5, or at the latest before T2.10's own first read. T2.10 itself keeps its acceptance and runs this code.

## Why

The comparisons are chosen before anyone has seen what they show, which is the only way that the sentence on where the simulator is unlike the data can be trusted. It also takes a week of waiting out of the chain that follows T2.4. The holdout checks look at the fitted model, not at the simulator, so (c) would leave the step from the fit to the worlds unchecked.

## How we would know it was wrong

The definitions have to change after M5 is read because they do not fit the data's form (a deviation, to be recorded), or the report on simulated sales flags a simulator that is right, or passes one with a planted fault, more often than its file says.
