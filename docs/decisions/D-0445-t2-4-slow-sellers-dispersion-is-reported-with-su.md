# D-0445: T2.4: slow sellers' dispersion is reported with suspect days dropped and kept, and a trigger fixed before the first read says when the difference is played

- Date: 2026-12-28T14:25:39Z
- Actor: lead
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0444

## Context

No recorded sale has been read. The frozen fit leaves out runs of days without a sale that are too long to be chance for a Poisson seller (env_spec 5.3). On five simulated sets with known sizes this makes the dispersion sizes of slow sellers too large (R-20261228-140040-d9913d, from the analyst's worktree): the mean of ln(fitted plain size / true) is +0.36 (negative binomial) and +0.23 (zero-inflated) below 0.5 units a day, +0.13 and +0.18 from 0.5 to 1, and near 0 above 1. With the suspect days kept most of it is gone. Three of the five sets have no stockout, and none has many sizes of 0.5 or below, where the rule bites harder. If such runs are real stockouts, leaving them out is right; sales alone cannot tell the two apart. env_spec 5.3 says that the two fits carry this error into the envelope, but 8.2's envelope covers elasticity and demand level only, so an error in the dispersion is carried nowhere (prof-stats, event 4186).

## Options considered

(a) A sentence alone (D-0444). (b) Change the rule for suspect days, or correct the sizes by what the simulated sets show. (c) Leave the rule and the sizes, report the sizes of both fits, and fix now a trigger, what follows if it fires and what is said if it does not. For the trigger: more than a quarter of all 300 item-stores (prof-stats, event 4186), or two clauses on slow perishables (prof-or, event 4192). For the worlds played: the whole second fit (4186), or a swap by item-store (4192).

## Decision

(c), with prof-or's trigger and swap, both accepted by prof-stats with four conditions (event 4195). Where this text is short, events 4186, 4192 and 4195 hold, the later before the earlier.

1. NOTHING FROZEN CHANGES: not the rule for suspect days, not a size, no file of the freeze `fit`. D-0440's limit stands with prof-stats' word: a largest lift of 6 or more counts as near 8. If it is there, it means that we look, and nothing more; it is no evidence by itself and no reason to change the fit. The report prints how many items had at least 28 such days.

2. BOTH FITS ARE REPORTED side by side, through fit.published: the quantiles of the plain size overall, by shelf-life class and by expected units a day (below 0.5, 0.5 to 1, 1 to 2, 2 to 4, 4 or more).

3. THE TRIGGER. For each fitted train-and-dev item-store and each of the two fits: m = exp(log_expected_demand) in the middle of the dev window (estimates.json, window_levels, last entry), size = the plain size with the same variance, from k held between k_min and k_max as in a world, c = the square root of (1/m + 1/size). Ratio = c with the suspect days kept over c with them dropped. E = the perishable item-stores (short and medium life) with a ratio of 1.10 or more and m under 2 in the fit that drops the days. IT FIRES if E is more than a quarter of the perishable item-stores fitted (more than 45 of 180), or if E holds more than 10% of their expected sales value at list (list price times m from the fit that drops the days). REPORTED BESIDE IT AND NEVER FIRING: the same two shares for perishables at 2 units a day or more and for dry goods, and the ratio of the two means by the same rows. That it fires says that the two fits differ where it matters, and not which one is right; the report says so.

4. IF IT FIRES, an exploratory comparison (protocol 7.5: named and captioned so, never in the abstract, decides nothing). Arms: ppo, heuristic, pto, naive and oracle, in their frozen versions, without new training or tuning; whether an arm that calls a model plays too is decided by the lead before any result on these worlds is opened. Worlds: the nominal dev worlds a second time. For item-stores with m under 2 in the fit that drops the days, dry goods included, size, zero share, level and trend come together from the fit that keeps them, for each window. The shared effects (weekday, SNAP, season, events, reference price) stay those of the primary fit; each swapped level is shifted by one constant per item-store and window, so that its expected units at list price over the window's 180 days, before the world's draw, are those of the second fit with its own effects; the record gives the largest shift, and the text speaks of it if one is above 0.05. True and book elasticities are the primary fit's for all items. Everything else stays: the draws themselves, the demand's random numbers, lives, case packs, lead times, prices, costs. The record says how many item-stores were swapped, by class. Printed: the CHANGE of each paired difference from the ordinary dev worlds to these, raw profit beside NS, by item for the swapped and the other items; intervals that resample seeds within each of the six worlds, with the sentence that they speak for these six worlds only, the number of changes printed beside them, no test and no word such as confirms. Neither set of worlds is called the true store, and the two are not called bounds. D-0273's check is made on these worlds too, as a description. The decision before the campaign dev-v1 (T3.15) lists this work. If it is not run, the paper says so and says that the results hold for a store as regular as the fit that drops the days.

5. IF IT DOES NOT FIRE, the sentence of point 6 stands with the ratio's median and the two shares.

6. THE SENTENCE, in the calibration report, beside every use of the sizes and in the paper's limitations: "Runs of days without a sale that are too long to be chance for a Poisson seller are left out of the fit as suspected stockouts. Where such runs are genuine, slow and erratic sellers get a dispersion size that is too large, and their simulated demand is less erratic than the truth. Where they are stockouts, leaving them out is right. The sales cannot tell the two apart, so we give the sizes of both fits." That slow sellers get sizes that are too large is said of the simulated sets only.

7. D-0287's COUNT. This takes the place of D-0444, whose sentence stays in the record that pto's author may read. The count is of the worlds that the arms play; it is not corrected, and it alone can open D-0278 again. A second count, descriptive, takes the plain sizes of the fit that keeps the days, with the same SKUs, lives and prices. It goes to the lead and to prof-or, and not to pto's author before that arm is frozen. If only the second is above 5% of SKUs or 2% of value, S14's sentence gets this one more, and D-0278 stays closed whatever its size: "With suspected stockout days kept in the fit, the class would be larger than in our worlds (<a>% of SKUs and <b>% of expected sales value, against <c>% and <d>%), so in such a store the planner could fall short on more products. Some of those days may be real stockouts, which would make this second count too high." If the closing rule holds a figure back, the bracket goes and the sentence stays.

8. BEFORE T2.4's REPORT IS REVIEWED, and not before the read: the table of section 5 of T2.4-expected.md with standard errors for its mean errors, the number of stockouts in each set, and the sentence that no set has many sizes of 0.5 or below, from a run on main; and a simulated set with sizes of 0.2 to 0.6, with and without stockouts, in a file of its own outside configs/calibration, which is frozen. It sets nothing.

9. The programs of points 2 to 7 may be written after the read, because this text leaves them no choice. If one needs a change of frozen code, it goes back to prof-stats and gets a decision first.

## Why

(b) would put stockouts and sizes that we assumed into parameters labelled DATA, or exchange an error of known direction for one of unknown size; only a stockout rate that we would have to invent could choose between them. (a) leaves nobody able to say how large the matter is on M5. (c) costs no change of a frozen file: the closed files of the fit have the sizes, zero shares and expected demand of both versions (parameters.json; estimates.json, keeps_suspect_days, window_levels). The numbers are worth something only if they are set before the first read. Direction, by reasoning and not measured: demand that is too regular helps most the arms whose weakness is erratic demand (pto, D-0287; H*, D-0273), so it leans against H1 and H2; the same rule pulls elasticities towards zero, which leans towards them. Nobody writes that the two cancel, because neither size is known on M5.

## How we would know it was wrong

The ratio cannot be formed from the two versions' records, or the version that keeps the days does not converge for a department; or most perishables with a ratio of 1.10 or more sell 2 units a day or more, so that the rule looks away from where the two fits differ; or the trigger does not fire and the pilot still shows write-offs or safety stock of slow sellers far from what the recorded sales would ask.
