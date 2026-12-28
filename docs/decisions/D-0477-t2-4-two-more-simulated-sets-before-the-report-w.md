# D-0477: T2.4: two more simulated sets before the report, with the same gaps at random or at low prices

- Date: 2026-12-28T15:41:08Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Written AFTER the first read of the recorded sales (fit R-20261228-151524-51529e). The frozen rule leaves out 21.7% of the listed days there as suspected stockouts, against 1.1% to 12.7% in the simulated sets fitted so far. And the two fits disagree about price in the direction opposite to those sets: on the recorded sales the price response is much steeper with the suspect days dropped than with them kept (prof-stats, event 4339). No simulated set so far has runs without a sale that hang together with the price. prof-stats asks for two such sets before the report is reviewed, with the recipe in event 4339, point 2; the lead accepted it. The recipe leaves open how the gaps of one series lie to each other, and in which of the two sets their number is counted. This decision is filed before either set is made. Known when it was written: the open records of the two runs on the recorded sales (R-20261228-151524-51529e, R-20261228-152748-1bfa7a), so both fits' source counts, department responses and sizes. Tried before it: the count alone, on another seed (20279901) and without any fit (R-20261228-154040-d51fa9).

## Options considered

(a) A sentence in the report that the simulated sets had fewer flagged days than the recorded sales. (b) Sets whose gaps lean on low prices by a strength that is varied until they look like the recorded sales. (c) The two ends, all gaps placed at random and all placed at low prices, with the flagged share as the only number from the recorded sales. For the gaps of one series: drawn independently, so that they may overlap, as the frozen generator does it, or never overlapping. For their number: counted in each set by itself, in the random one alone, or one number at which both sets reach the share.

## Decision

(c), with gaps that never overlap and one number for both sets. In full:

1. BASE. The set recovery-changes of configs/calibration/simulated_sets.json with the zero shares of recovery-zinb (0.15 to 0.35, so the true count family is the zero-inflated one). Nothing else changes. Seed 20270102, which no other set has. Names: gaps-random (event 4339's set R) and gaps-low-price (its set P). The true values, the prices and the sales outside the gaps are the same in both.

2. LENGTH. A gap is as long as the frozen generator makes a stockout with stockout_length 2.0: twice the threshold of the suspect rule for that item-store. Nothing is sold on its days.

3. NUMBER. Every series gets the same number of gaps, the same in both sets: the smallest whole number, counted up from 1, at which the frozen rule flags at least 21.7% of the listed days in BOTH sets. What is counted is what the fit itself reports as days.suspect.share: its SKUs, the train-and-dev stores, the days up to the last dev day. The program counts before any fit is made, and the record gives both shares at every number that it tried.

4. PLACE, the only difference. The gaps of a series are drawn one after the other, each with one uniform number from a random stream of its own, the same numbers in both sets. The first day is drawn among the listed days at which the whole gap fits before the last day of sales and shares no day with an earlier gap of the series. In gaps-random it is drawn among all of these days. In gaps-low-price it is drawn among those of them with a price below the reference price, as the fit takes it (P12), and among all of them if none is left. A series without room for another gap gets no more. The record says how many gaps were placed and which share of them began at a low price.

5. ONCE. Each set is made once and fitted once, by registered runs from main. Both are reported whatever they show. No seed, number, length or place changes afterwards. Trials of the program use other seeds or the small set of the tests.

6. PRINTED for both fits (suspect days dropped, kept) and both sets, beside the four recoveries: the share of listed days flagged; the share of the flagged days that lie in a gap; the mean error with its standard error and the root mean square of ln(fitted elasticity / true), over the SKUs whose fitted elasticity is below zero, and how many are not; by department beta_d and rho beside their true values; the SKUs of each source, beside the counts that the true elasticities give; the mean error with its standard error and the root mean square of ln(fitted / true) for the plain size and for expected demand at list price in the middle of the windows. No limit, no pass or fail, no reading fixed or added.

7. WHAT THEY CAN SAY, and the report says it beside them: how wrong each fit is IF the runs are gaps. They cannot say that those of the recorded sales are.

8. WHERE. tests/calibration/gaps_t24.py and gap_sets_t24.json make them, outside every frozen folder. tests/calibration/sizes_t24.py compares them with the other sets. They set no parameter, rule or limit.

9. THE ONE NUMBER FROM THE RECORDED SALES is the 21.7% (days.suspect.share of R-20261228-151524-51529e, a share over all 50 SKUs). It is met by counting and not by fitting.

## Why

The recoveries say nothing about runs that hang together with the price, and that is where the recorded sales differ from them. "None at a low price on purpose" and "all, as long as there is room" are the two ends, so nobody chooses a strength that reproduces the recorded sales. Gaps that never overlap keep the number of days without stock the same in both sets, so that place is the only difference. Drawn independently, as the generator does it for two gaps a series, they pile up on the few days with a low price: in the count on the other seed the low-price set then needed 56 gaps a series where the random one needed 22, while without overlap both needed 20 (the run named in the context). One number for both sets, and not one for each, for the same reason; both have to reach the share, so that neither set is a milder case than the recorded sales by the only measure taken from them.

## How we would know it was wrong

The share is reached only when most days of many series are gaps, or the two sets' shares lie several points apart; or so many gaps of gaps-low-price find no low-price day that it is no longer an end; or somebody reads the sets as evidence of what the runs of the recorded sales are.
