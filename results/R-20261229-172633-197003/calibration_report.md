# Calibration report: the demand model fitted to the M5 sales (T2.4)

Written by `analysis/calibration_report.py` in run R-20261229-172633-197003. Every figure is taken by program from the runs of section 12. What stands here in each case was fixed before any recorded sale was read (`docs/review_responses/T2.4-expected.md`), except what is marked "Added after the read" or "Added after the review". Such a mark holds for the paragraph or the sentences that it opens. "Added after the review" marks what came after prof-stats had reviewed the second version (event 4488), and was written with every figure known. "Not shown" means that one to four items stand behind a figure (section 10).

## 1. In short

- **A check on the standard errors failed, and nothing was changed for it.** Where prices seldom move, the standard errors of the price response are too small. On simulated sales made hard on purpose, their 95% intervals held the true value for 82.5% of the items whose estimate rests on their department. At least 87% had been asked. That is no lower bound (6.3). Added after the review: it bears on estimates that rest on their department: none of the 11 and none of the 24 precise ones at the inelastic edge do (6.1 to 6.3). For the 11 `data` SKUs that does not make their standard errors safe: estimates that rest on their own prices had intervals a little too narrow, and the days are not independent, so 6.3 finds their standard errors probably too small too.
- **The model** is the zero-inflated negative binomial with one seasonal harmonic, events by name and no effect before an event. A rule fixed beforehand chose it among 24 (section 3). Added after the review: its 50% and 80% intervals held 49.6% and 79.3% of the scored days, which are 73.5% of the held-out days. The others were left out, at least about 88% of them as suspected stockouts, that is, because nothing was sold on them for many days in a row (section 4).
- **Price response.** For 11 of the 50 SKUs the elasticity comes from the data. For the other 39 it is an assumption (6.1). Added after the review: 28 of these have an estimate that is precise enough, but it lies outside the assumed margin band, which overrides it (6.1). Added after the read: with the suspect days kept, 8 SKUs instead of 11 would be `data`, and 21 estimates instead of 4 would lie above zero (6.1).
- **Two signs that a ruling made before the fit was wrong.** The first cannot be told from the open record, and the second is not there (section 8).
- **Suspected stockout days and how erratic demand is.** The trigger of D-0445 fires (section 7). Added after the read: 21.7% of the listed days are flagged (section 5).
- **Questions for Hari before G2.** 1 of the five: SKUs without an elasticity from the data (section 11). Added after the review: Hari has answered it (Q-043, event 4768).
- Added after the review: written on 29 December 2026, with the result of the check known, as is the change of the first point's opening words. **The check on corners fired**, its verdict stands, and the draws were not narrowed (section 9).

## 2. Data, items and rules

**Sales and prices.** `data/raw/m5`: 30,490 series of 3,049 items at 10 stores over 1,941 days, and 6,841,121 weekly prices.

| File | SHA-256 |
|---|---|
| calendar.csv | d12b5914ef03e66649adf5dd9e996e6602251c22b7a6af8f1f7e3aa12f8860f5 |
| sales_train_evaluation.csv | 4b4a47c44c38380d2a9168216fea8c9ff2f31b1ddb772f8a0995952a038b8aa0 |
| sell_prices.csv | 9da3ad1f8b8ccacdbdc70612191dd375ec24a4ac6625c24b75b3bc60b0bed2ef |
| operating_t25.json | 363318d27377fa3e77a7040625887f80531ff7b3035b90d536152ffaab41e917 |

**Stores.** The model was fitted on CA_2, CA_3, TX_1, TX_3, WI_1, WI_2. The test stores CA_4, TX_2, WI_3 have a fit of their own demand levels, and every number of it stays closed until protocol 3.5 (L3) opens it. CA_1 is in reserve.

**Windows.** train: days 266 to 445, from 2011-10-21; train: days 446 to 625, from 2012-04-18; train: days 626 to 805, from 2012-10-15; train: days 806 to 985, from 2013-04-13; train: days 986 to 1165, from 2013-10-10; train: days 1166 to 1345, from 2014-04-08; dev: days 1374 to 1553, from 2014-11-02; test: days 1582 to 1761, from 2015-05-29; test: days 1762 to 1941, from 2015-11-25.

**Items.** Of 1,437 Foods items, 363 are listed throughout. Protocol 3.4 takes 50 of them, and they are the simulator's SKUs. Added after the review: these are items with a price record in every week of days 84 to 1,941 at every store but the one in reserve, and with a sale on at least 10% of the train windows' days at the stores of the fit. They are ranked by sales and split into five groups of equal size, and a hash takes ten of each. Only 363 of the 1,437 pass the first condition, so the 50 are long-lived products. That condition reads the price records of the test windows, but no sale in them.

**Fixed before any recorded sale was read:**

- The margin band that sorts the elasticities (P30): 0.25 to 0.45 of the list price for perishables and 0.15 to 0.35 for the others (D-0107, event 569). It is an assumption.
- The rule that chooses the model. env_spec 5.3 item 5: the highest mean log predictive probability per holdout observation; within 0.001 nats of it the fewest parameters, then the higher score (D-0093, event 485, D-0099, event 522, D-0304, event 2825).
- The operating values, `configs/params/operating_t25.json`, written under env_spec 1.3.1 and protocol v1.5.8. The fit was made under the amended texts. No value of the 48 rows changed.
- Of these 48 parameters 14 are fitted here, 1 is cited from the literature, and 33 are assumptions with a range. Section 13 lists them. Added after the review: one of the 14 is the elasticity (P11), and it is fitted for 11 of the 50 SKUs only. The other 39 take an assumption (6.1).

## 3. The 24 specifications

**Selected: the zero-inflated negative binomial with one seasonal harmonic, events by name and no effect before an event.** 4 specifications lie within 0.001 nats of the highest score, -1.83189, and the rule takes the one of them with the fewest parameters. D-0469 records the choice. Added after the review: the scores of these 4 differ by at most 0.00063, so they say little about which of them is right.

| Count family | Harmonics | Events by | Days before an event | Score | Parameters | `data` | `weak` | `edge_inelastic` | `edge_elastic` | `wrong_sign` |
|---|---|---|---|---|---|---|---|---|---|---|
| zero-inflated | 1 | name | 3 | -1.83189 | 1463 | 7 | 0 | 34 | 5 | 4 |
| **selected:** zero-inflated | 1 | name | 0 | -1.83216 | 1373 | 6 | 0 | 35 | 5 | 4 |
| zero-inflated | 2 | name | 3 | -1.83220 | 1469 | 8 | 0 | 34 | 4 | 4 |
| zero-inflated | 2 | name | 0 | -1.83252 | 1379 | 7 | 0 | 34 | 5 | 4 |
| zero-inflated | 0 | name | 3 | -1.83445 | 1457 | 7 | 0 | 34 | 5 | 4 |
| zero-inflated | 0 | name | 0 | -1.83465 | 1367 | 7 | 0 | 34 | 5 | 4 |
| zero-inflated | 1 | type | 3 | -1.83791 | 1307 | 7 | 0 | 35 | 4 | 4 |
| zero-inflated | 1 | type | 0 | -1.83820 | 1295 | 7 | 0 | 35 | 4 | 4 |
| zero-inflated | 2 | type | 3 | -1.83830 | 1313 | 8 | 0 | 34 | 4 | 4 |
| zero-inflated | 2 | type | 0 | -1.83858 | 1301 | 8 | 0 | 34 | 4 | 4 |
| negative binomial | 1 | name | 3 | -1.84079 | 1163 | 6 | 0 | 36 | 2 | 6 |
| zero-inflated | 0 | type | 3 | -1.84102 | 1301 | 7 | 0 | 34 | 5 | 4 |
| negative binomial | 1 | name | 0 | -1.84111 | 1073 | 6 | 0 | 36 | 2 | 6 |
| negative binomial | 2 | name | 3 | -1.84116 | 1169 | 7 | 0 | 35 | 2 | 6 |
| zero-inflated | 0 | type | 0 | -1.84127 | 1289 | 7 | 0 | 34 | 5 | 4 |
| negative binomial | 2 | name | 0 | -1.84147 | 1079 | 7 | 0 | 35 | 2 | 6 |
| negative binomial | 0 | name | 3 | -1.84299 | 1157 | 6 | 0 | 36 | 3 | 5 |
| negative binomial | 0 | name | 0 | -1.84321 | 1067 | 7 | 0 | 35 | 3 | 5 |
| negative binomial | 1 | type | 3 | -1.84704 | 1007 | 6 | 0 | 37 | 2 | 5 |
| negative binomial | 1 | type | 0 | -1.84732 | 995 | 6 | 0 | 37 | 2 | 5 |
| negative binomial | 2 | type | 3 | -1.84743 | 1013 | 6 | 0 | 36 | 2 | 6 |
| negative binomial | 2 | type | 0 | -1.84769 | 1001 | 7 | 0 | 35 | 2 | 6 |
| negative binomial | 0 | type | 3 | -1.84980 | 1001 | 6 | 0 | 36 | 3 | 5 |
| negative binomial | 0 | type | 0 | -1.85005 | 989 | 7 | 0 | 35 | 3 | 5 |

The score is the mean log predictive probability of one held-out day of an item-store, in nats. The last five columns are the SKUs of each source (6.1) that this specification's fit to the days before the held-out window would give. Only the selected one's later fit to all days sets the sources. Added after the review: only the scored days of section 4 count in it, so long runs without a sale had no say in the choice.

Every fit converged. One that does not would have stopped the run (env_spec 5.3, item 7).

## 4. The held-out days

The selected specification was fitted to the days before the dev window and scored on days 1374 to 1553: 39,715 days of item-stores. No limit was set beforehand, so none of these figures is called passed or failed.

Added after the read: these figures are for the 39,715 of the 54,000 days of these item-stores that the rules for suspected stockouts and for prices leave in.

Added after the review: the other 14,285 were left out as suspected stockouts, which the rule picks by their own zero sales (section 5), or because of their price. The open record does not say how many by which. Over all days of the fit prices set aside at most about 1,600, so at least about 88% of the 14,285 are suspected stockouts. So these figures say nothing about how well the model predicts long runs without a sale. And if such runs were genuine, even a right model would not give the last column on the days that remain.

| Check | Found | If the model were right |
|---|---|---|
| Coverage of the central 50% interval, a count's jump at an end shared out | 49.6% | 50% |
| Coverage of the central 80% interval, a count's jump at an end shared out | 79.3% | 80% |
| Days inside the whole-number 50% interval | 72.6% | 72.6% |
| Days inside the whole-number 80% interval | 91.3% | 91.4% |
| Mean squared Pearson residual | 1.137 | 1 |
| Mean Pearson residual | -0.045 | 0 |
| Correlation of residuals 1 day apart | +0.118 | 0 |
| Correlation of residuals 7 days apart | +0.068 | 0 |
| Correlation of residuals 28 days apart | +0.039 | 0 |
| Probability integral transform, share of days in each tenth | 11.2%, 11.1%, 10.7%, 10.2%, 10.1%, 9.9%, 9.6%, 9.1%, 8.7%, 9.5% | 10% each |

Added after the review: these figures have no standard error. One clustered by item needs sums by item, which the fit did not keep. They rest on 50 items at 6 stores in one window of 180 days, and the residuals of its days are correlated, so the number of days overstates how much was seen. The same window chose this specification among the 24 (section 3), so it is no independent test of it.

Added after the review: which way the departures go: on the scored days sales came out on average lower than predicted and more spread out, both measured in each day's own spread (Pearson residuals). That does not show that total units were lower. Coverage near its nominal value does not show that.

Added after the review: the residuals of days that lie 1, 7 and 28 days apart go together. The simulator draws each day by itself (env_spec 17, L6), so sales over several days should vary more in the recorded store than in the simulated one.

## 5. Days left out as suspected stockouts

| Share of the listed days | All SKUs | Short life | Medium life | Not perishable |
|---|---|---|---|---|
| left out as a suspected stockout | 21.7% | 20.8% | 23.4% | 21.2% |
| set aside because of the price | 0.3% | 0.9% | less than 0.05% | 0.1% |

A price outside 0.50 to 1.20 of the reference price sets a day aside. Item-stores with no sale at all in these days: 0. How many of the suspect runs are genuine cannot be told from sales.

> The fit leaves out runs of days without a sale that are too long to be chance, as suspected stockouts. Some of them are genuine. On simulated sales without stockouts this moved the fitted elasticities towards zero and raised expected demand. On simulated sales with extra zeros it also made the zero shares too low, so the simulated stores get fewer days without demand than the truth. An estimate that leaves the margin band this way is set to its inelastic edge. The simulated price response is then stronger than the data say, which favours the arms that price most, in the direction of H1 and H2 if those are the trained policies.

Added after the read: in this fit it is the other way round. With these days dropped the fitted price response is much stronger than with them kept (6.1). Added after the review: that is said of the departments shown there.

Added after the review: written on 29 December 2026. The lab's present reading of the words quoted here on which arms gain: at the same book margin, a price response that is too strong makes price cuts worth more than they are and price rises worth less. Which of the two is larger is not known, so no net lean follows from them. D-0580 drafts the correction of env_spec 5.2 and L4.

Added after the review: the rule behind these words. A run of listed days without a sale is left out if it is at least max(7, ceil(ln(100) / m)) days long, where m is the item-store's mean daily sales (env_spec 5.3, item 2). A Poisson seller with that mean on every day would begin so long a run on a given day with a probability of at most 1%. So "too long to be chance", here and in section 7, says too much. The rule flags too many runs, for two reasons that env_spec names. Demand more erratic than Poisson has longer runs. And the 1% holds for each starting day, so over the hundreds of days of a series the chance of at least one such run is much higher. On simulated sets without a stockout every flagged day is genuine: 1.1% to 1.6% of the listed days in three of them, and 12.0% in the one with very erratic demand.

Added after the review: how many of these runs the fitted model itself would make by chance has not been looked at. Such a description was agreed (event 4339, point 3) and is postponed (event 4494). It would set nothing.

The size of these errors, as the mean of fitted minus true. The worlds take the fit that drops suspect days:

| Simulated set | Of | Suspect days dropped | Kept |
|---|---|---|---|
| recovery-nb | elasticity | +0.038 | +0.007 |
| recovery-nb | log of expected demand | +0.014 | +0.001 |
| recovery-nb | log of `k` | +0.026 | -0.007 |
| recovery-zinb | elasticity | -0.025 | -0.044 |
| recovery-zinb | log of expected demand | +0.022 | -0.011 |
| recovery-zinb | zero share | -0.016 | +0.002 |
| recovery-zinb | log of `k` | +0.023 | +0.009 |
| recovery-changes | elasticity | +0.040 | -0.002 |
| recovery-changes | log of expected demand | +0.014 | +0.002 |
| recovery-changes | log of `k` | +0.043 | +0.013 |
| recovery-seldom | elasticity | +0.248 | +0.181 |
| recovery-seldom | log of expected demand | +0.013 | -0.004 |
| recovery-seldom | log of `k` | +0.076 | +0.021 |
| erratic | elasticity | +0.362 | +0.073 |
| erratic | log of expected demand | +0.138 | -0.004 |
| erratic-stockouts | elasticity | +0.246 | -0.011 |
| erratic-stockouts | log of expected demand | +0.132 | -0.018 |

The simulated sets: recovery-nb: negative binomial, no stockout; recovery-zinb: extra zeros and stockouts; recovery-changes: as the first, with lasting price changes; recovery-seldom: as the first, with prices that seldom move. An elasticity's error above zero is one towards zero. In recovery-seldom most of it comes from the seldom price changes, since it is there with the days kept too.

Added after the review: the two sets of very erratic sellers (section 7) stand here and in the tables below. The first two versions of this report left them out, though the figures were on file. In the set erratic every flagged run is genuine, and the mean error of the elasticity is +0.362 in the fit that the worlds take and +0.073 in the other.

Added after the read: this fit flags 21.7% of the listed days as suspected stockouts. The seven simulated sets without many gaps had 1.1% to 12.7%. The errors measured on them may be too small for this fit.

**Two simulated sets with many gaps.** Added after the read (D-0477), with all that follows in this section, and made after it. In the other simulated sets the stockouts, where there are any, begin on random days. So in two more sets every series has 20 gaps, or as many as it has room for, in which nothing is sold. Each is twice as long as the shortest run that the rule flags there. The two have the same true values, prices and gap lengths. In gaps-random the gaps begin on any day. In the second set, gaps-low-price, a gap began at a low price wherever there was room for one, which was 81.9% of them. The rest fell at random. So the set shows less of the effect than gaps that all begin at low prices would. The number of gaps is the smallest at which the rule flags as many of the listed days as in the recorded sales, in both sets. That share is the only number taken from the recorded sales. The two sets say how wrong each fit is if the runs are gaps. They cannot say that those of the recorded sales are.

| Simulated set | Listed days flagged | Of these in a gap | Gaps that begin at a low price | Gap days with a low price | Low-price days in a gap |
|---|---|---|---|---|---|
| gaps-random | 22.4% | 78.9% | 13.0% | 13.0% | 19.3% |
| gaps-low-price | 22.6% | 80.1% | 81.9% | 38.4% | 57.2% |
| recovery-nb | 1.3% | 0.0% | - | - | - |
| recovery-zinb | 3.1% | 26.8% | - | - | - |
| recovery-changes | 1.1% | 0.0% | - | - | - |
| recovery-seldom | 1.6% | 0.0% | - | - | - |
| erratic | 12.0% | 0.0% | - | - | - |
| erratic-stockouts | 12.7% | 6.6% | - | - | - |

The errors of both fits, as mean ± standard error. The logarithm leaves out the SKUs whose fitted elasticity is not below zero:

| Simulated set | Suspect days | Fitted minus true elasticity, all SKUs | Root mean square | Log of fitted over true | Root mean square | Left out | Median `s_i` | Log of plain size | Root mean square | Log of expected demand | Root mean square |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gaps-random | dropped | +0.080 ± 0.035 | 0.26 | -0.027 ± 0.014 | 0.10 | 0 | 0.078 | +0.143 ± 0.019 | 0.32 | +0.053 ± 0.006 | 0.11 |
| gaps-random | kept | -0.017 ± 0.046 | 0.32 | +0.017 ± 0.019 | 0.13 | 0 | 0.079 | -0.354 ± 0.017 | 0.41 | -0.213 ± 0.012 | 0.25 |
| gaps-low-price | dropped | -0.245 ± 0.059 | 0.48 | +0.114 ± 0.032 | 0.25 | 0 | 0.089 | +0.129 ± 0.015 | 0.24 | +0.041 ± 0.006 | 0.10 |
| gaps-low-price | kept | +1.980 ± 0.169 | 2.31 | -0.750 ± 0.126 | 1.05 | 15 | 0.230 | -0.381 ± 0.019 | 0.43 | -0.206 ± 0.013 | 0.25 |
| recovery-nb | dropped | +0.038 ± 0.027 | 0.19 | -0.010 ± 0.010 | 0.07 | 0 | 0.052 | +0.026 ± 0.009 | 0.11 | +0.014 ± 0.004 | 0.05 |
| recovery-nb | kept | +0.007 ± 0.023 | 0.16 | +0.001 ± 0.009 | 0.06 | 0 | 0.051 | -0.007 ± 0.006 | 0.10 | +0.001 ± 0.001 | 0.04 |
| recovery-zinb | dropped | -0.025 ± 0.035 | 0.25 | +0.013 ± 0.017 | 0.12 | 0 | 0.047 | +0.051 ± 0.009 | 0.12 | +0.022 ± 0.004 | 0.06 |
| recovery-zinb | kept | -0.044 ± 0.033 | 0.23 | +0.020 ± 0.016 | 0.11 | 0 | 0.047 | -0.008 ± 0.004 | 0.07 | -0.011 ± 0.002 | 0.04 |
| recovery-changes | dropped | +0.040 ± 0.026 | 0.19 | -0.009 ± 0.009 | 0.07 | 0 | 0.061 | +0.043 ± 0.013 | 0.16 | +0.014 ± 0.003 | 0.05 |
| recovery-changes | kept | -0.002 ± 0.025 | 0.17 | +0.005 ± 0.009 | 0.06 | 0 | 0.060 | +0.013 ± 0.006 | 0.11 | +0.002 ± 0.001 | 0.03 |
| recovery-seldom | dropped | +0.248 ± 0.155 | 1.11 | +0.010 ± 0.086 | 0.60 | 0 | 0.420 | +0.076 ± 0.025 | 0.27 | +0.013 ± 0.004 | 0.05 |
| recovery-seldom | kept | +0.181 ± 0.154 | 1.09 | +0.035 ± 0.086 | 0.60 | 0 | 0.423 | +0.021 ± 0.017 | 0.20 | -0.004 ± 0.002 | 0.04 |
| erratic | dropped | +0.362 ± 0.047 | 0.49 | -0.147 ± 0.024 | 0.22 | 0 | 0.099 | +0.200 ± 0.016 | 0.26 | +0.138 ± 0.012 | 0.19 |
| erratic | kept | +0.073 ± 0.041 | 0.29 | -0.030 ± 0.018 | 0.13 | 0 | 0.084 | +0.007 ± 0.004 | 0.08 | -0.004 ± 0.003 | 0.07 |
| erratic-stockouts | dropped | +0.246 ± 0.046 | 0.41 | -0.095 ± 0.018 | 0.16 | 0 | 0.107 | +0.194 ± 0.016 | 0.25 | +0.132 ± 0.013 | 0.19 |
| erratic-stockouts | kept | -0.011 ± 0.045 | 0.31 | +0.003 ± 0.018 | 0.12 | 0 | 0.101 | -0.009 ± 0.004 | 0.08 | -0.018 ± 0.003 | 0.08 |

The departments' responses to price, `beta_d` to a day's price and `rho` to the reference price:

| Simulated set | Department | `beta_d`, true | `beta_d`, dropped | `beta_d`, kept | `rho`, true | `rho`, dropped | `rho`, kept |
|---|---|---|---|---|---|---|---|
| gaps-random | FOODS_1 | -3.00 | -3.12 | -3.19 | -3.00 | -2.73 | -2.86 |
| gaps-random | FOODS_2 | -2.20 | -2.06 | -2.17 | 0.00 | -0.02 | 0.06 |
| gaps-random | FOODS_3 | -4.20 | -3.99 | -4.10 | -2.00 | -1.90 | -1.94 |
| gaps-low-price | FOODS_1 | -3.00 | -3.44 | -1.08 | -3.00 | -2.82 | -3.06 |
| gaps-low-price | FOODS_2 | -2.20 | -2.37 | 0.04 | 0.00 | 0.00 | -0.05 |
| gaps-low-price | FOODS_3 | -4.20 | -4.34 | -2.44 | -2.00 | -1.98 | -2.26 |
| recovery-nb | FOODS_1 | -3.00 | -2.76 | -2.82 | none | 0.00 | 0.00 |
| recovery-nb | FOODS_2 | -2.20 | -2.09 | -2.10 | none | 0.00 | 0.00 |
| recovery-nb | FOODS_3 | -4.20 | -4.33 | -4.35 | none | 0.00 | 0.00 |
| recovery-zinb | FOODS_1 | -3.00 | -3.23 | -3.23 | none | 0.00 | 0.00 |
| recovery-zinb | FOODS_2 | -2.20 | -2.23 | -2.27 | none | 0.00 | 0.00 |
| recovery-zinb | FOODS_3 | -4.20 | -3.97 | -3.99 | none | 0.00 | 0.00 |
| recovery-changes | FOODS_1 | -3.00 | -2.69 | -2.77 | -3.00 | -2.91 | -2.96 |
| recovery-changes | FOODS_2 | -2.20 | -2.37 | -2.39 | 0.00 | 0.01 | 0.01 |
| recovery-changes | FOODS_3 | -4.20 | -4.22 | -4.25 | -2.00 | -1.97 | -1.98 |
| recovery-seldom | FOODS_1 | -3.00 | -2.73 | -2.81 | none | 0.00 | 0.00 |
| recovery-seldom | FOODS_2 | -2.50 | -2.78 | -2.84 | none | 0.00 | 0.00 |
| recovery-seldom | FOODS_3 | -3.50 | -2.55 | -2.60 | none | 0.00 | 0.00 |
| erratic | FOODS_1 | -3.00 | -2.33 | -2.69 | none | 0.00 | 0.00 |
| erratic | FOODS_2 | -2.20 | -1.83 | -2.00 | none | 0.00 | 0.00 |
| erratic | FOODS_3 | -4.20 | -3.65 | -4.00 | none | 0.00 | 0.00 |
| erratic-stockouts | FOODS_1 | -3.00 | -2.52 | -2.77 | none | 0.00 | 0.00 |
| erratic-stockouts | FOODS_2 | -2.20 | -1.86 | -2.02 | none | 0.00 | 0.00 |
| erratic-stockouts | FOODS_3 | -4.20 | -3.78 | -4.15 | none | 0.00 | 0.00 |

The SKUs of each source, and those that the true elasticities would give if they were known exactly:

| Simulated set | Suspect days | `data` | `weak` | `edge_inelastic` | `edge_elastic` | `wrong_sign` |
|---|---|---|---|---|---|---|
| gaps-random | the truth | 26 | 0 | 17 | 7 | 0 |
| gaps-random | dropped | 30 | 0 | 15 | 5 | 0 |
| gaps-random | kept | 30 | 0 | 15 | 5 | 0 |
| gaps-low-price | the truth | 26 | 0 | 17 | 7 | 0 |
| gaps-low-price | dropped | 33 | 0 | 11 | 6 | 0 |
| gaps-low-price | kept | 10 | 0 | 23 | 2 | 15 |
| recovery-nb | the truth | 27 | 0 | 17 | 6 | 0 |
| recovery-nb | dropped | 23 | 0 | 21 | 6 | 0 |
| recovery-nb | kept | 23 | 0 | 20 | 7 | 0 |
| recovery-zinb | the truth | 29 | 0 | 15 | 6 | 0 |
| recovery-zinb | dropped | 33 | 0 | 11 | 6 | 0 |
| recovery-zinb | kept | 33 | 0 | 11 | 6 | 0 |
| recovery-changes | the truth | 28 | 0 | 16 | 6 | 0 |
| recovery-changes | dropped | 27 | 0 | 17 | 6 | 0 |
| recovery-changes | kept | 28 | 0 | 16 | 6 | 0 |
| recovery-seldom | the truth | 22 | 0 | 21 | 7 | 0 |
| recovery-seldom | dropped | 20 | 5 | 21 | 4 | 0 |
| recovery-seldom | kept | 20 | 5 | 21 | 4 | 0 |
| erratic | the truth | 26 | 0 | 18 | 6 | 0 |
| erratic | dropped | 23 | 0 | 23 | 4 | 0 |
| erratic | kept | 29 | 0 | 16 | 5 | 0 |
| erratic-stockouts | the truth | 26 | 0 | 18 | 6 | 0 |
| erratic-stockouts | dropped | 23 | 0 | 23 | 4 | 0 |
| erratic-stockouts | kept | 27 | 0 | 17 | 6 | 0 |

The fits of the two sets have the same 50 SKUs.

## 6. How demand responds to price

### 6.1 Where each elasticity comes from

A margin at the static best price implies an elasticity, so the assumed margin band allows a band of elasticities. An estimate counts as `data` only inside it.

| Source | What it means | SKUs |
|---|---|---|
| `data` | inside the band, and the log has a standard error of at most 0.5: as fitted, and drawn in each world | 11 |
| `weak` | inside the band, but less precise: as fitted, and drawn | 0 |
| `edge_inelastic` | weaker than the band allows: set at its inelastic edge, the same in every world | 33 |
| `edge_elastic` | stronger than the band allows: set at its elastic edge, the same in every world | 2 |
| `wrong_sign` | above zero: set at the inelastic edge, the same in every world | 4 |

Added after the review: protocol 13.1 asks for the SKUs of every source by shelf-life class. That split is left out, because a source of one to four SKUs may give its number of SKUs only and the other rows would tell the rest (D-0500). It gets a row in the deviations table (T7.1a). The two rows that env_spec 5.2 asks for stand by class, `data` (P11) and all other SKUs together (P27):

| SKUs | Number | Short life | Medium life | Not perishable |
|---|---|---|---|---|
| `data` | 11 | 4 | 5 | 2 |
| all others | 39 | 11 | 10 | 18 |

Hari is asked if more than half are not `data`. The last column counts the `data` SKUs that rest on their department (6.2) as not `data` too. It sets nothing.

| SKUs | Number | Not `data` | More than half | Not `data`, counted again |
|---|---|---|---|---|
| all | 50 | 78.0% | **yes** | 78.0% |
| perishable | 30 | 70.0% | **yes** | not shown |
| not perishable | 20 | 90.0% | **yes** | not shown |

Added after the review: env_spec 5.2 has other words for this case since its version 1.8.0 (D-0479, D-0492, D-0510). They were fixed after the read, with the counts of the first fit known, and before any arm had a score. The first of them replace a sentence that was fixed before the read, which blamed the precision of the data for every SKU that is not `data`, also where the assumed band overrides a precise estimate. The paper says, here and under the table:

> For 39 of the 50 SKUs, elasticity is an assumption, and the paper's pricing findings rest on that assumption. We take an elasticity from the data only if its estimate lies inside our assumed margin band and is precise, that is, at least about twice its standard error. 39 estimates fell outside the band or had the wrong sign, and are set at its edge. 28 of these were precise all the same. There the sales gave an answer, and we replace it by the edge of our assumed band. For 11 of the 39 altogether the standard error is more than half the size of the estimate. That limit is relative: an estimate near zero can miss it although its whole interval lies outside our band. The precision goes by the standard error that the fit states. That one treats days as independent, and the residuals of this fit are not, so it is probably too small, also for the 11 SKUs whose elasticity comes from the data. On simulated sales with few price changes it was too small as well, a little for estimates that rest on the SKU's own prices and clearly for those that rest on its department; none of the 11 and none of the 24 precise ones at the inelastic edge do (6.3). A small standard error also does not make an estimate right: prices were not set by an experiment, and the estimates depend on how suspected stockout days are treated.

> For 33 of these SKUs the estimate was less price-sensitive than the assumed margin band allows, and for 4 it had the wrong sign. The simulator sets them all at the least price-sensitive edge of the band, so they respond to price more strongly than their estimates say. This raises the value of active pricing, and can favour the arms that price most. For 2 SKUs the estimate was more price-sensitive than the band allows. They are set at its most price-sensitive edge, so they respond less strongly than their estimates say.

Added after the review: written on 29 December 2026. The lab's present reading of the words quoted here on which arms gain: at the same book margin, a price response that is too strong makes price cuts worth more than they are and price rises worth less. Which of the two is larger is not known, so no net lean follows from them. D-0580 drafts the correction of env_spec 5.2 and L4.

Added after the read: both treatments of suspected stockout days, by the SKUs of each source and the departments' elasticities `beta_d`, without a department of one to four items:

| Suspect days | `data` | `weak` | `edge_inelastic` | `edge_elastic` | `wrong_sign` | The last three together | FOODS_1 | FOODS_3 |
|---|---|---|---|---|---|---|---|---|
| dropped (the fit that counts) | 11 | 0 | 33 | 2 | 4 | 39 | -1.99 | -1.44 |
| of these, with an `s_i` of 0.5 or less | - | - | 24 | not shown | not shown | 28 | - | - |
| kept | 8 | 0 | 19 | 2 | 21 | 42 | 0.00 | -0.30 |

A number that is not shown belongs to one to four SKUs, or would tell something of them (D-0329).

> The counts depend on how suspected stockout days are treated, which we fixed before we saw the sales. With them dropped, 11 SKUs count as `data`, 33 lie at the inelastic edge, 2 at the elastic edge and 4 have the wrong sign. With them kept it is 8, 19, 2 and 21. The number of `data` SKUs hardly moves, but that is no sign of stability: the number with the wrong sign goes from 4 to 21, and the price response of the two larger departments goes from clearly negative to weak or none. We cannot say which treatment is right. Under both, most SKUs respond to price more strongly in the simulator than the sales say, and by more if the suspected days were true days without demand.

Added after the read: Most of the 11 `data` SKUs are `data` in both fits. Added after the review: the number itself is withheld (D-0497).

Added after the review: written on 29 December 2026. A simulated response that is stronger than the sales say has no known net lean: at the same book margin, a price response that is too strong makes price cuts worth more than they are and price rises worth less. Which of the two is larger is not known, so no direction follows for H1 or H2 (D-0580). The elasticity-down levels of the transfer study are the check on how much the response matters, but with the days kept the departments in the table lie beyond its outermost level, a third of the edge value.

The third fixed sentence, on what the worlds leave out, stands in section 9 beside its figures.

The sources that other fits of the same specification would have given:

| Fit | `data` | `weak` | `edge_inelastic` | `edge_elastic` | `wrong_sign` | No estimate |
|---|---|---|---|---|---|---|
| the fit that counts | 11 | 0 | 33 | 2 | 4 | 0 |
| with suspect days kept | 8 | 0 | 19 | 2 | 21 | 0 |
| each item on its own | 9 | 0 | 30 | 4 | 6 | 1 |
| standard errors clustered by item and price week | 11 | 0 | 33 | 2 | 4 | 0 |

The clustered standard errors take the spread between the items of a department as known too. If they agree with `s_i`, that says nothing about an `s_i` that is too small because this spread is uncertain. Both stand by SKU in the fit's closed files only.

### 6.2 What the estimates rest on

An estimate rests on its item's own prices if they carry at least half of its weight, and on its department otherwise (protocol 8.2).

| SKUs | Number | Resting on their department |
|---|---|---|
| `data` | 11 | 0 |
| `weak` | 0 | 0 |
| all that are drawn | 11 | 0 |

| Department | Items | Elasticity `beta_d` | Standard error of its log, `s_d` | Spread between items, `omega_d` | At its floor |
|---|---|---|---|---|---|
| FOODS_1 | 16 | -1.99 | 0.333 | 2.564 | no |
| FOODS_2 | 4 | not shown | not shown | not shown | not shown |
| FOODS_3 | 30 | -1.44 | 0.174 | 1.266 | no |

Drawn SKUs in a department with its spread at its floor: 0. A department with one to four items is not counted there. A spread at its floor does not prove that no solution lies above it. The search at most halves the spread in one step, so it can pass two solutions that lie closer together than that.

How much prices moved. The quantiles are over items:

| Department | Behind the figures | What | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| FOODS_1 | of the items whose price moved on a fitted day, not shown of 16 | fitted days off the reference price | 542 | 634 | 994 | 1283 | 1983 |
| FOODS_1 | of the items whose price moved on a fitted day, not shown of 16 | standard deviation of the log price ratio | 0.017 | 0.027 | 0.038 | 0.046 | 0.047 |
| FOODS_2 | not shown | fitted days off the reference price | not shown | not shown | not shown | not shown | not shown |
| FOODS_2 | not shown | standard deviation of the log price ratio | not shown | not shown | not shown | not shown | not shown |
| FOODS_3 | of the items whose price moved on a fitted day, not shown of 30 | fitted days off the reference price | 524 | 694 | 1044 | 1740 | 2592 |
| FOODS_3 | of the items whose price moved on a fitted day, not shown of 30 | standard deviation of the log price ratio | 0.023 | 0.032 | 0.043 | 0.061 | 0.071 |

Items over all departments whose price never left its reference on a fitted day, so that they have no estimate of their own: 1.

Added after the review: 4 of the 50 loadings came out below 0 and were set to 0. A loading is the correlation of an item's estimate with its department's (env_spec 5.2).

### 6.3 How far the standard errors can be trusted

`s_i` is the standard error of the log of an elasticity. It sets how widely a world draws, the ends of the envelope and which estimates count as `data`. These are the figures of a study on simulated sets, in the order that was fixed beforehand:

1. **The criterion.** 200 simulated sets have seldom price changes, a hard case on purpose. Of the items whose estimate rests on their department, the 95% intervals of the log of the elasticity held the true value for 82.5% (standard error 0.8 points, 600 departments), and the root mean square z was 2.59. At least 87% and at most 1.7 had been asked, so the criterion failed. This is no lower bound: seldom price changes together with extra zeros or stockouts were not tried, and could be worse.
2. **The SKUs that a world draws.** For the items that a world draws it was 86.8% (standard error 0.7 points, 588 departments) and 2.19. Both fall short of the nominal values.
3. **The spread at its floor.** Where the spread between the items of a department was estimated at its floor, it was 41.6% (standard error 4.1 points, 18 departments).
4. **A cause.** With the spread held at its true value it was 92.2% (standard error 0.4 points) for the items that a world draws, and 92.1% (2.4 points) where the spread had been at its floor. For the items labelled `weak` it did not rise.
5. **The direction.** In these simulated sets the elasticities of the items that a world draws were too steep on average, by about a tenth on the log scale, and the draws of the worlds do not mend that. It is one hard simulated case and says nothing about M5.

Added after the review: for the items whose estimate rests on their own prices it was 92.2% (standard error 0.4 points, 549 departments) and 1.24. The 92.2% of point 4 is another quantity. Of the 11 SKUs that a world draws in this fit 11 rest on their own prices (6.2).

Added after the review: the standard errors take the days as independent (env_spec 5.3, item 7). In this fit they are not. The residuals of held-out days have correlations of +0.118, +0.068 and +0.039 at 1, 7 and 28 days (section 4). So `s_i` is probably too small for this reason too, by how much was not measured. The study above cannot show it, because its simulated sets draw every day by itself. So does the set full-size, where the same check gives -0.018, -0.006 and -0.011. The standard errors clustered by item and price week (6.1) can show only the part within a week. Where a price stays for weeks this costs most, and most days off the reference price come from lasting changes (6.5). The dependence touches the 11 SKUs that a world draws, since 1.96 `s_i` sets 9 of their 11 upper widths (6.4), and the numbers of precise estimates in 6.1. Limits of the point: 7 and 28 days are whole weeks, so part of it may be weekday patterns of single items, which the model has by department only. The correlations are of days after those of the fit, so part may be drift that a forecast misses. And no label of a drawn SKU hangs on it. Their largest upper end is 1.48, so none has an `s_i` above about 0.20, and it could more than double before a `data` SKU became `weak`.

Which way an `s_i` that is too small leans. This is reasoning and was not measured (event 3361):

- **Draws.** The true elasticities lie closer to the books in every nominal world. That helps the arms that use the book elasticity by formula (heuristic, pto) and gives ppo less variety to train on. So for H2 it leans against ppo if it leans at all, and the net sign is not known.
- **Envelope.** It comes out too narrow. H4b is then harder to support, and "no break-even within the range" is easier to find.
- **Labels.** Too many SKUs count as `data`, so the 50% threshold is easier to pass.

`s_i` is not changed after the read without a deviation.

### 6.4 The calibration envelope

The envelope says how far the calibration itself leaves the truth open. For each SKU that a world draws it takes the widest of three: 1.96 `s_i`; the range between the fits with and without suspect days; and the range between the pooled estimate, the item's own and the department's. An end is the median over the SKUs (protocol 8.2). It is a factor on the size of the elasticity, or on expected demand.

11 SKUs are drawn.

| Of | SKUs | Up: median | 80th percentile | Largest | Down: median | 80th percentile | Largest |
|---|---|---|---|---|---|---|---|
| Elasticity, all SKUs that are drawn | 11 | 1.27 | 1.36 | 1.48 | 0.49 | no end | no end |
| Elasticity, those that rest on their own prices | 11 | 1.27 | 1.36 | 1.48 | 0.49 | no end | no end |
| Elasticity, those that rest on their department | 0 | none | none | none | none | none | none |
| Demand level, over item-stores | 50 | 1.12 | 1.18 | 1.46 | 0.76 | 0.54 | 0.08 |

Added after the read: "no end" means that another of these estimates is zero or above for so many of the SKUs that nothing bounds the size of the elasticity from below.

Added after the read, but needed whatever the figures are: for the 39 SKUs at a band edge the difference between the two fits is carried nowhere, neither in this envelope nor in a world.

Which part sets the width of each SKU (`set_by`):

| SKUs | Up: 1.96 s | Up: suspect days | Up: pooling | Down: 1.96 s | Down: suspect days | Down: pooling |
|---|---|---|---|---|---|---|
| all SKUs that are drawn | 9 | 2 | 0 | 0 | 3 | 8 |
| those that rest on their own prices | 9 | 2 | 0 | 0 | 3 | 8 |
| those that rest on their department | 0 | 0 | 0 | 0 | 0 | 0 |

- The ends over the SKUs that rest on their own prices are no corrected envelope. These SKUs are the ones with the better price data, so their ends are narrower by selection. The envelope of protocol 8.2 is the one over all drawn SKUs, and the levels and their labels come from it alone.
- `set_by` counts which part sets the width of each SKU. It does not say which part sets an end of the envelope, because an end is a median over the SKUs.

### 6.5 The prices that the simulator allows

A price level is allowed if the department charged it, or went beyond it, on at least 1% of its days (env_spec 6). Prices are shares of the reference price. A lasting change is one that became the reference price.

| Department | Items | Lowest | Highest | Allowed levels | Items at or beyond the lowest | Items at or beyond the highest | Days off the reference: lasting changes | Days off the reference: all others |
|---|---|---|---|---|---|---|---|---|
| FOODS_1 | 16 | 0.88 | 1.12 | 0.90, 1.00, 1.10 | 12 | 7 | 12.8% | 3.0% |
| FOODS_2 | 4 | not shown | not shown | not shown | not shown | not shown | not shown | not shown |
| FOODS_3 | 30 | 0.85 | 1.18 | 0.90, 1.00, 1.10 | 16 | 8 | 13.4% | 2.8% |

1 department with one to four items is left out.

Added after the read: most days off the reference price come from lasting changes. So the price response is read mainly from these and not from promotions. Added after the review: that counts days. How much each kind of change weighs in the fit hangs on how far the prices moved too, which is not given by kind.

How much of each allowed level rests on lasting changes, as a share of the days at or beyond it:

| Department | Level | Lasting changes |
|---|---|---|
| FOODS_1 | 0.90 | 66.6% |
| FOODS_1 | 1.10 | 79.4% |
| FOODS_3 | 0.90 | 60.6% |
| FOODS_3 | 1.10 | 83.7% |

How many perishable SKUs have no allowed price below list is not shown. Hari is asked if they are more than half (section 11).

### 6.6 More on the price model

**The reference price.** `rho` is how a department's demand moved with its reference price. It is no elasticity (env_spec 5.1). Its standard error stands in brackets, and `beta_d` beside it.

| Department | the fit that counts: `rho` | suspect days kept: `rho` | each item on its own: `rho` | the fit that counts: `beta_d` | suspect days kept: `beta_d` |
|---|---|---|---|---|---|
| FOODS_1 | -1.37 (0.11) | -0.68 (0.13) | -1.37 (0.11) | -1.99 | 0.00 |
| FOODS_2 | not shown | not shown | not shown | not shown | not shown |
| FOODS_3 | -1.31 (0.05) | -1.33 (0.05) | -1.31 (0.05) | -1.44 | -0.30 |

**Deep discounts,** beside the simulator's cap of 8 on the lift. A lift is the units sold divided by the units expected at the reference price, over an item's days in the range. Items with fewer than 28 such days are left out. Added after the review: days left out as suspected stockouts do not count in a lift. If they were genuine, the lifts would be lower.

| Share of the reference price | Items | Median lift | Largest lift |
|---|---|---|---|
| 0.50 to 0.70 | 8 | 1.07 | 1.94 |
| below 0.50 | none: the data hold no comparison | none | none |

Added after the read: at 0.50 to 0.70 of the reference price 8 items had 28 such days or more, and their median lift was 1.07, which is almost none. So few items at such prices are no proof.

**Fitted lifts above 8** on a day of the fit. The simulator would cap them:

| Source | SKUs | With such days |
|---|---|---|
| `data` | 11 | 2 |
| `weak` | 0 | 0 |
| `edge_inelastic` | 33 | 0 |
| `edge_elastic` | 2 | not shown |
| `wrong_sign` | 4 | not shown |

**Estimates with a standard error above 5,** of which the data say little: the fit that counts, FOODS_3: 1 of the items' log_k; suspect days kept, FOODS_1: 1 of the items' logit_pi; suspect days kept, FOODS_3: 1 of the items' log_k; each item on its own, FOODS_3: 1 of the items' log_k. Added after the read: elasticities of the fit of each item on its own are not listed, because an item whose price never moved is always among them, and by department such a number could tell of a small one. Over all departments it stands in 6.2.

**Effects that no day of the fit shows,** so that they keep their prior: none.

## 7. How erratic demand is

The size `k` says how erratic demand is: the smaller, the more erratic. A world carries the fitted size, held between a floor of 0.01 and a ceiling of 1,000,000, both chosen for computation (env_spec 5.1).

- None of the 300 item-stores lies below the floor. Hari is asked above 5%.
- None of them lies above the ceiling. That triggers nothing, and it does not count the item-stores whose sales vary no more than Poisson counts.

**How large the sizes are,** over item-stores:

| `k` | Items | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|
| All | 50 | 1.22 | 1.71 | 2.88 | 4.60 | 8.16 |
| FOODS_1 | 16 | not shown | not shown | not shown | not shown | not shown |
| FOODS_2 | 4 | not shown | not shown | not shown | not shown | not shown |
| FOODS_3 | 30 | not shown | not shown | not shown | not shown | not shown |
| Short life | 15 | 1.08 | 1.80 | 3.05 | 4.29 | 7.66 |
| Medium life | 15 | 1.21 | 1.64 | 2.90 | 4.98 | 8.56 |
| Not perishable | 20 | 1.30 | 1.77 | 2.72 | 4.57 | 8.12 |

> Runs of days without a sale that are too long to be chance for a Poisson seller are left out of the fit as suspected stockouts. Where such runs are genuine, slow and erratic sellers get a dispersion size that is too large, and their simulated demand is less erratic than the truth. Where they are stockouts, leaving them out is right. The sales cannot tell the two apart, so we give the sizes of both fits.

With extra zeros demand is more erratic than `k` alone says. The plain size is that of the negative binomial with the same mean and variance. The worlds carry the sizes of the fit that drops suspect days. In both fits the rows by units a day are those of that fit, at list price in the middle of the dev window:

| Plain size | Suspect days | Items | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| All | dropped | 50 | 1.10 | 1.47 | 2.36 | 3.79 | 5.52 |
| All | kept | 50 | 0.48 | 0.77 | 1.26 | 2.27 | 3.72 |
| FOODS_1 | dropped | 16 | not shown | not shown | not shown | not shown | not shown |
| FOODS_1 | kept | 16 | not shown | not shown | not shown | not shown | not shown |
| FOODS_2 | dropped | 4 | not shown | not shown | not shown | not shown | not shown |
| FOODS_2 | kept | 4 | not shown | not shown | not shown | not shown | not shown |
| FOODS_3 | dropped | 30 | not shown | not shown | not shown | not shown | not shown |
| FOODS_3 | kept | 30 | not shown | not shown | not shown | not shown | not shown |
| Short life | dropped | 15 | 1.04 | 1.47 | 2.69 | 3.51 | 4.63 |
| Short life | kept | 15 | 0.49 | 0.68 | 1.39 | 2.06 | 4.03 |
| Medium life | dropped | 15 | 1.15 | 1.49 | 2.61 | 4.14 | 6.49 |
| Medium life | kept | 15 | 0.29 | 0.60 | 1.34 | 2.81 | 4.11 |
| Not perishable | dropped | 20 | 1.17 | 1.50 | 2.17 | 3.52 | 4.95 |
| Not perishable | kept | 20 | 0.62 | 0.82 | 1.19 | 1.76 | 2.72 |
| Below 0.5 units a day | dropped | 18 | 0.70 | 1.19 | 1.68 | 2.52 | 4.07 |
| Below 0.5 units a day | kept | 18 | 0.31 | 0.50 | 0.95 | 1.56 | 2.46 |
| 0.5 to 1 units a day | dropped | 27 | 1.00 | 1.28 | 2.24 | 3.78 | 4.89 |
| 0.5 to 1 units a day | kept | 27 | 0.28 | 0.54 | 1.16 | 2.33 | 3.24 |
| 1 to 2 units a day | dropped | 32 | 1.11 | 1.67 | 2.77 | 3.64 | 4.83 |
| 1 to 2 units a day | kept | 32 | 0.48 | 0.64 | 1.19 | 1.73 | 2.84 |
| 2 to 4 units a day | dropped | 29 | 1.39 | 1.80 | 2.95 | 4.33 | 6.74 |
| 2 to 4 units a day | kept | 29 | 0.68 | 0.94 | 1.31 | 2.86 | 4.13 |
| 4 or more units a day | dropped | 20 | 1.27 | 1.69 | 2.47 | 3.96 | 5.74 |
| 4 or more units a day | kept | 20 | 0.79 | 1.00 | 1.39 | 2.71 | 4.37 |

**Beside the sizes that decisions assume.** About 25% to 50% of the item-stores have a plain size of 2 or less, the size that the runs before the fit assumed for every product (D-0273), and at most about 10% one of 0.5 or less, where D-0287 begins to call demand very erratic. D-0273's check and D-0287's count read the worlds themselves. Added after the review: these two shares are of the fit that drops suspect days, which the worlds take. With the days kept they are about 50% to 75% and about 10% to 25%.

**How far the two fits differ.** c is the standard deviation of a day's demand over its mean, at list price in the middle of the dev window. The ratio is c with the suspect days kept divided by c with them dropped. The same ratio is given for the mean:

| Item-stores | Ratio of | Items | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| All | c | 50 | 1.04 | 1.10 | 1.22 | 1.46 | 1.67 |
| All | the mean | 50 | 0.41 | 0.61 | 0.76 | 0.91 | 0.99 |
| Perishable, under 2 units a day | c | 23 | 1.05 | 1.12 | 1.24 | 1.53 | 1.79 |
| Perishable, under 2 units a day | the mean | 23 | 0.38 | 0.52 | 0.70 | 0.87 | 0.97 |
| Perishable, 2 units a day or more | c | 20 | 1.02 | 1.06 | 1.15 | 1.23 | 1.48 |
| Perishable, 2 units a day or more | the mean | 20 | 0.69 | 0.78 | 0.89 | 0.98 | 1.00 |
| Not perishable | c | 20 | 1.04 | 1.13 | 1.27 | 1.47 | 1.69 |
| Not perishable | the mean | 20 | 0.38 | 0.58 | 0.69 | 0.86 | 0.98 |

**D-0445's trigger** was fixed before any recorded sale was read. It asks whether the perishable item-stores that sell less than 2 units a day and have a ratio of c of 1.10 or more are more than 25% of the perishable item-stores, or hold more than 10% of their expected sales value at list. The other two rows never fire it:

| Item-stores with a ratio of c of 1.10 or more | Share of item-stores | Share of expected sales value at list |
|---|---|---|
| Perishable, under 2 units a day | 47.8% | 17.0% |
| Perishable, 2 units a day or more | 25.6% | 45.5% |
| Not perishable | 78.3% | 73.5% |

**It fires.** The two fits differ where it matters. That does not say which of them is right. The dev worlds are written a second time for an exploratory comparison, in which the item-stores that sell less than 2 units a day take their demand from the other fit (D-0445, point 4). Added after the read, but needed whatever the figures are: these worlds change how much slow items sell and how erratically, both at once, and not how demand answers prices. A change in a difference between arms cannot be put down to dispersion alone. The ratio of c has a median of 1.22 over all item-stores and of 1.24 over the perishable ones that sell less than 2 units a day. Those of them that have a ratio of 1.10 or more are 47.8% of the perishable item-stores and hold 17.0% of their expected sales value at list.

The faster perishables pass at least one of the two limits by themselves. For them real stockouts are the likelier reason. Added after the review: that is an argument from chance, for days that are independent, made before the read. It is no measurement. Added after the read: their sizes and levels are not swapped, so that comparison leaves out most of the money for which the two fits differ.

**How far a size can be trusted.** On five simulated sets with known sizes, the log of fitted over true, by what an item-store sells:

| Units a day | Item-stores | `k`: mean ± standard error | `k`: root mean square | Plain size: mean ± standard error | Plain size: root mean square | Plain size with suspect days kept: mean ± standard error | Plain size with suspect days kept: root mean square |
|---|---|---|---|---|---|---|---|
| 0 to 0.5 | 38 | +0.599 ± 0.195 | 1.28 | +0.229 ± 0.029 | 0.33 | +0.006 ± 0.029 | 0.18 |
| 0.5 to 1 | 113 | +0.126 ± 0.040 | 0.41 | +0.176 ± 0.015 | 0.23 | +0.012 ± 0.010 | 0.11 |
| 1 to 2 | 195 | +0.022 ± 0.014 | 0.17 | +0.041 ± 0.005 | 0.09 | -0.010 ± 0.005 | 0.08 |
| 2 to 4 | 170 | +0.004 ± 0.009 | 0.11 | +0.008 ± 0.005 | 0.06 | -0.018 ± 0.005 | 0.06 |
| 4 or more | 84 | +0.009 ± 0.010 | 0.08 | +0.013 ± 0.007 | 0.05 | -0.006 ± 0.007 | 0.05 |

In these sets slow sellers get sizes that are too large, mostly because suspect days are dropped. For them `k` alone says little, because it and the zero share make up for each other. The plain size is better known, so it is the one compared above. Added after the read, but asked for before it (D-0445, point 8): the standard errors above, and all that follows in this section. A standard error counts the stores of one item as one cluster. The five sets:

| Simulated set | Stockouts in it | Item-stores fitted | Of these with a true plain size of 0.5 or less |
|---|---|---|---|
| recovery-nb: negative binomial, no stockout | 0 | 300 | 0 |
| recovery-zinb: extra zeros and stockouts | 586 | 300 | 13 |
| recovery-changes: as the first, with lasting price changes | 0 | 300 | 1 |
| recovery-seldom: as the first, with prices that seldom move | 0 | 300 | 1 |
| full-size: extra zeros and stockouts, at M5's size | 18438 | 300 | 7 |

None of these sets has many sizes of 0.5 or below, and those are the sizes that D-0287 counts. So two more sets have true sizes mostly between 0.2 and 0.6, with the same true values in both and stockouts in one of them. The log of fitted over true plain size there:

| Units a day | No stockout: item-stores | No stockout: suspect days dropped | No stockout: suspect days kept | With stockouts: item-stores | With stockouts: suspect days dropped | With stockouts: suspect days kept |
|---|---|---|---|---|---|---|
| 0 to 0.5 | 29 | +0.261 ± 0.019 | +0.020 ± 0.016 | 32 | +0.259 ± 0.022 | -0.003 ± 0.019 |
| 0.5 to 1 | 87 | +0.333 ± 0.016 | +0.012 ± 0.009 | 82 | +0.336 ± 0.013 | +0.000 ± 0.010 |
| 1 to 2 | 109 | +0.179 ± 0.013 | +0.000 ± 0.006 | 111 | +0.171 ± 0.014 | -0.015 ± 0.006 |
| 2 to 4 | 51 | +0.054 ± 0.008 | -0.005 ± 0.006 | 50 | +0.050 ± 0.007 | -0.022 ± 0.005 |
| 4 or more | 24 | +0.045 ± 0.007 | +0.030 ± 0.009 | 25 | +0.040 ± 0.008 | +0.006 ± 0.008 |

- Without a stockout, 275 of the 300 item-stores have a true plain size of 0.5 or less. The fit that drops suspect days finds 229, the one that keeps them 267.
- With 532 stockouts, 275 of the 300 item-stores have a true plain size of 0.5 or less. The fit that drops suspect days finds 233, the one that keeps them 273.

Added after the review: in these seven sets the rule flags 1.1% to 12.7% of the listed days, and in this fit 21.7%. In the two sets with many gaps (section 5) the mean error of the log of the plain size is -0.354 and -0.381 with the suspect days kept, and +0.143 and +0.129 with them dropped. So the small errors with the days kept, in the tables above, do not carry over to a store where many of the runs are gaps.

No parameter is set by any of these simulated sets.

## 8. Two signs that a ruling was wrong

D-0304 settled open points of the model before the fit, and it named two signs that would speak against it. If one is there, the lead hears of it at once, and prof-stats and prof-or see it before T2.6 writes a world. Nothing in the fit changes for it without a decision and a deviation.

**First sign.** Demand levels are drawn one by one, so their estimates should hardly move together. The largest mean correlation between the level estimates of two items, over a department's stores and windows:

| Department | Largest | The sign | There |
|---|---|---|---|
| FOODS_1 | 0.0077 | more than 0.1 | no |
| FOODS_2 | not shown | more than 0.1 | not shown |
| FOODS_3 | 0.0044 | more than 0.1 | no |

**Second sign.** The fit has no cap on the lift from a price cut, and the simulator has one. The largest lift seen at 0.50 to 0.70 of the reference price:

| Items with at least 28 such days | Largest lift | The sign | There |
|---|---|---|---|
| 8 | 1.94 | 6 or more, beside the simulator's cap of 8 | no |

If the second sign is there, it means that somebody looks, and nothing more. It is the largest of many noisy lifts, no evidence by itself and no reason to change the fit (D-0445).

Where a figure is not shown, calibration-analyst looks in the fit's closed file. The answer goes to the lead and the integrity-auditor only.

## 9. The check on the worlds

The check read the 36 train and 6 dev worlds as T2.6 wrote them. It simulated nothing.

**What the worlds leave out.** The paper says:

> For the 39 SKUs set at a band edge, the nominal worlds carry no uncertainty in elasticity at all. For the others, they leave out 1.2% (less than 0.05% to 6.7%) of the stated uncertainty. For demand levels, the nominal worlds leave out 0.3% (less than 0.05% to 23.5%) of the stated uncertainty.

The figure on demand levels is for the train and dev worlds only. That of the test stores stays closed (protocol 3.5, L3).

**Corners.** A corner is a SKU in a world whose best allowed price, with stock not limiting, is the lowest or the highest allowed and is not list.

| Source | SKUs | With a corner in some world | Corners among its SKU-worlds |
|---|---|---|---|
| `data` | 11 | 11 | 33.1% |
| `edge_inelastic` | 33 | none | none |
| `edge_elastic` | 2 | not shown | not shown |
| `wrong_sign` | 4 | not shown | not shown |

11 of the 11 `data` SKUs have a corner in some world. Of the `data` SKU-worlds **more than 10%** are corners.

Added after the review: that verdict stands. The draw limit of protocol 3.5 was not narrowed and no world was written again: a deviation from env_spec 5.2 and protocol 3.5 (D-0538), which Hari approved (event 5098). The allowed price levels of the departments with five or more SKUs stand in 6.5. The paper says:

> Before any arm had played a world, a check fixed in our plan fired. For 33% of the item-worlds in the 42 training and development worlds whose elasticity comes from the data, the best static price lay at an end of the allowed range; the plan allowed 10%. Its remedy was to narrow the elasticity draws. We did not do so. This is a deviation, decided after we knew the result of the check. For these items the range is one price step each way, so every best price other than list counted. At the widest limit we worked out in full that was expected to pass, the draws would have left out about 32% of the stated uncertainty of these items instead of 1.2%. What stays in the worlds is a static price gain: with stock not limiting, the best fixed prices would earn on average 0.10% more than list prices in the training and development worlds, and 0.49% more in the world where it is largest. The tuned heuristic cannot learn it and a trained policy might, so the choice can favour the trained policies. We give the size of that gain on the test worlds (S13) and the same comparison on the 39 items that have no such gain (S10). The elasticity of those 39 items is our assumption, for most of them stronger than the sales suggest, and every policy was trained or tuned on the whole store, so this comparison removes one source of advantage and not all.

**Static gain over list** of the best allowed price, with stock not limiting:

| Source | SKUs | With a gain in some world | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| `data` | 11 | 11 | 0.00% | 0.00% | 0.00% | 0.65% | 3.07% |
| `edge_inelastic` | 33 | none | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| `edge_elastic` | 2 | not shown | not shown | not shown | not shown | not shown | not shown |
| `wrong_sign` | 4 | not shown | not shown | not shown | not shown | not shown | not shown |

Added after the review: the quantiles are over SKU-worlds, SKUs times worlds, each a share of that SKU's own static profit at list. The paper's figures for a store are shares of the whole store's static profit at list, another base. A SKU at a band edge or with the wrong sign has no gain by construction, up to the rounding of cents: at nominal its elasticity is the one that its list price was set for (env_spec 5.2).

**The estimates before they were sorted,** with their sign:

| SKUs | Number | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|
| all | 50 | -3.54 | -2.28 | -1.25 | -0.56 | -0.22 |

Added after the review: of these, 4 lie above zero (6.1). env_spec 5.2 asks for this table by shelf-life class. It is left out, because some of its figures would tell of a group of one to four SKUs (D-0535); it gets a row in the deviations table (T7.1a).

**Beside what D-0270 assumed,** `s_i` = 0.5 and loadings of 0. A loading is what an item's draw shares with its department. One that comes out below 0 is set to 0, as 4 were:

| Of the SKUs | SKUs | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|
| `s_i` | 50 | 0.119 | 0.147 | 0.296 | 0.481 | 0.793 |
| loadings above 0 | 46 | 0.035 | 0.041 | 0.050 | 0.077 | 0.142 |

Added after the review: the row on `s_i` is over all 50 SKUs. The worlds draw 11 only, and by 6.3 none of these has an `s_i` above about 0.20.

**The draws themselves.** The standard deviation, over the 36 train worlds, of the mean log ratio of a department's drawn SKUs:

| Department | In the draws | `s_d` |
|---|---|---|
| FOODS_1 | not shown | 0.333 |
| FOODS_2 | not shown | not shown |
| FOODS_3 | 0.045 | 0.174 |

The two come close only where the SKUs rest on their department. Estimates that rest on their own prices err nearly independently, so their mean spreads less.

Added after the review: the table has no figure beside it that says whether the draws are right. A limit fixed before the calculation asks whether the figure found for FOODS_3 lies in the range that holds 95% of such figures over 36 worlds if the draw of env_spec 5.2, step 4, is right, with its truncation and loadings (D-0581). It does. Step 4 gives 0.041. The check is coarse. A right draw would fail it once in 20 times. A draw half as wide would be caught, and one that is narrower by a fifth would pass about three times in five. It would catch a draw in which all SKUs of the department move together, and it cannot show whether loadings as small as most of those in the table above were applied. It uses the function that also drew the worlds, so a fault inside that function would not show here; the tests hold it against cases worked out by hand.

Added after the review: the calculation of D-0534, whose purpose and check were fixed before it was made, expects 30.4% of the `data` SKU-worlds to be corners, and the written worlds have 33.1%. If the 462 SKU-worlds were independent, the standard error would be 2.1 points. They are not independent, since the SKUs of a department share a score in each world, so the true standard error is larger. The agreement speaks for each SKU's own spread and truncation. It cannot show the department's shared score, which does not move the expected share.

## 10. Figures left out

A group of one to four items gives its number of items and nothing else, and what would let the rest be worked out goes with it (D-0329, D-0409). These places of the open records are closed:

| What | Asked for by | Places |
|---|---|---|
| how a department's fit ended, and its weak estimates | env_spec 5.3, items 6 and 7 | `candidates.[].fits.FOODS_2`, `fits.primary.FOODS_2`, `fits.keeps_suspect_days.FOODS_2`, `fits.unpooled.FOODS_2` |
| the 50% test, by class or counted again | env_spec 5.2; event 3349 | `not_data_share.by_class.perishable.data_skus`, `not_data_share.by_class.non_perishable.data_skus` |
| a department's elasticity, spreads, price range and price variation | env_spec 5.1, 5.2 and 6; protocol 8.2 and 10.10 | `departments.FOODS_2` |
| the correlation of a department's level estimates | env_spec 5.2, step 5 | `level_correlation.FOODS_2` |
| the largest lift's days, units sold and units expected | env_spec 5.3, item 6 | `deep_discounts.0.50 to 0.70.the_largest` |
| SKUs with a fitted lift above 8, by source | env_spec 5.3, item 1 | `lift_above_8.edge_elastic`, `lift_above_8.wrong_sign` |
| perishable SKUs with no price below list, by department | env_spec 6 | `perishables_without_a_markdown.by_dept.FOODS_1`, `perishables_without_a_markdown.by_dept.FOODS_2`, `perishables_without_a_markdown.by_dept.FOODS_3` |
| the fitted dispersions, by department, by class or by units a day | no text | `k.by_dept.FOODS_1`, `k.by_dept.FOODS_2`, `k.by_dept.FOODS_3`, `plain_size.suspect days dropped.by_dept.FOODS_1`, `plain_size.suspect days dropped.by_dept.FOODS_2`, `plain_size.suspect days dropped.by_dept.FOODS_3`, `plain_size.suspect days kept.by_dept.FOODS_1`, `plain_size.suspect days kept.by_dept.FOODS_2`, `plain_size.suspect days kept.by_dept.FOODS_3` |
| the spread of a department's draws | env_spec 5.2, the check before G2 | `departments.FOODS_1.drawn` |
| the check on the worlds, by class or by source | env_spec 5.2, the check before G2 | `corners.edge_elastic`, `corners.wrong_sign`, `static_gain_over_list.edge_elastic`, `static_gain_over_list.wrong_sign` |

Added after the review: the report's program also withholds these counts, which no place above shows:

- how many of the `data` SKUs are `data` in both fits (D-0497)
- how many of all SKUs at the inelastic edge rest on their department (D-0497)
- the SKUs of each source by shelf-life class (D-0500)
- the signed estimates by shelf-life class (D-0535)
- how many SKUs of each department are drawn
- how many items of each department had a price that moved

Each one that a text asks for needs a row in the deviations table (T7.1a). What a text asks for by item or by SKU stands in the fit's closed files only (D-0307): the width of each SKU's envelope, its own weight and price variation, the days set aside, the clustered standard errors and the names of weak estimates.

## 11. Questions for Hari before G2

The lead files each one with a yes, with `./h question add`, before G2. Added after the read: the answers count small groups too, but for one part. Whether a spread is at its floor is not asked of a department with one to four items (6.2), so a "no" on the drawn SKUs does not cover that. There calibration-analyst looks in the fit's closed file, and the answer goes to the lead and the integrity-auditor only. Added after the review: Hari has answered it (Q-043, event 4768).

| Asked if | Asked |
|---|---|
| More than half of the SKUs are not `data`, over all, among the perishable or among the non-perishable ones (env_spec 5.2). | **yes** |
| That test has another answer if the `data` SKUs that rest on their department count as not `data` (event 3349). | no |
| More than half of the drawn SKUs rest on their department, or a department with a drawn SKU has its spread at its floor, or only one to four SKUs are drawn (events 3349 and 3361; D-0334). This table does not say which. | no |
| More than 5% of the item-stores lie below the floor (env_spec 5.1). | no |
| More than half of the perishable SKUs have no allowed price below list (env_spec 6). | no |

## 12. The runs

All were made with the same fitting code, `analysis/calibration`, whose hash is `e34f6164fee4523e5ab3db45a8ef9c9c29642f728b39403330080cae62a267f5`. The ledger has the hash of each result.json, and this program compared it.

| What | Run | Program | Commit |
|---|---|---|---|
| the fit | R-20261228-151524-51529e | `analysis.calibration.fit` | 3fcb5a3220cd9538163d57eb885d41274d157d13 |
| how large the fitted dispersions are | R-20261228-152748-1bfa7a | `analysis.fitted_dispersions` | f5b00f8a4502e8c65fe404e5522405afeb5c87c8 |
| counts of SKUs by the source of their elasticity | R-20261228-210137-6df9ae | `analysis.source_counts` | 69eef1d04c50778da3b8e46f9da04ca6d1b030ed |
| how far a fitted size and a price response can be trusted, on nine simulated sets | R-20261228-161108-4a0754 | `tests.calibration.sizes_t24` | 6864690397796afdfc660dfc7a0ceb646a86d2ab |
| how far the standard errors can be trusted, on 200 simulated sets | R-20261228-122536-557ff5 | `tests.calibration.seldom_t24a` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-nb | R-20261228-121930-0868f9 | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-zinb | R-20261228-122040-1b68bc | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-changes | R-20261228-122224-b03d12 | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-seldom | R-20261228-122345-c76fe4 | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit of the simulated set full-size, for its residuals | R-20261228-124619-500c8e | `analysis.calibration.fit` | 71433d37793ef198bc6236e316c0e3b39d05f176 |
| the writing of the worlds | R-20261228-220945-e7697a | `scripts.worlds` | c0f18dae3181447cf1716f1f02ddb80179f4fee1 |
| the check on the train and dev worlds | R-20261229-160750-76852d | `analysis.open_check` | 8a264c20f897e835fe98481888ba2dae4b82b310 |
| what other draw limits would give (D-0534) | R-20261228-223953-c54bf3 | `analysis.corner_limits` | 21e2e66147f508fa251834419515c50ed6e2e6eb |
| the static gain of a whole store (D-0536) | R-20261228-225447-cee1ce | `analysis.static_gain` | bba3d49e2f0e64298faec4cd39944903e1bd837b |
| the spread of the draws that step 4 gives (D-0581) | R-20261229-171332-cc2735 | `analysis.draw_spread` | f00a42f36d300072c8cd948dd77af4c76cd8b57d |

Added after the review: four more fits of simulated sales stand behind the trust in the sizes and the price response: R-20261228-155928-797eb8 on erratic, R-20261228-160133-5d7aef on erratic-stockouts, R-20261228-160503-da48d4 on gaps-random, R-20261228-160755-4f6bd1 on gaps-low-price.

## 13. The 48 parameters

DATA: fitted here. CITED: from a verified source. ASSUMPTION: chosen by us, with the range that the study varies or states. No assumption is calibrated. `docs/T2.5_operating_parameters.md` gives the sources and the reasons.

| ID | Parameter | Label | Value | Range |
|---|---|---|---|---|
| P01 | N, SKUs per store | ASSUMPTION | 50 | 20 to 100 |
| P02 | T, episode days | ASSUMPTION | 180 | 90 to 365 |
| P03 | W, prehistory days | ASSUMPTION | 28 | 14 to 56 |
| P04 | H, history days in the observation | ASSUMPTION | 28 | 14 to 56, at most W |
| P05 | F, calendar lookahead days | ASSUMPTION | 14 | 11 to 28, and at least E |
| P06 | Price grid M | ASSUMPTION | 0.50, 0.60, ..., 1.00, 1.10, 1.20 (8 levels) | 5 to 12 levels within 0.40 to 1.30 |
| P07 | Q_max, largest order in the action space, cases | ASSUMPTION | 64 | 32 to 128 |
| P08 | R_ref, weeks used for the regular price | ASSUMPTION | 26 | 8 to 52 |
| P10 | alpha_i, item-store demand level | DATA | fitted |  |
| P11 | b_hat_i for SKUs whose source is `data` (section 5.2): the magnitude of the chain-wide raw estimate beta_tilde_i, negative and inside its class band. Department pooling and item shrinkage allowed. SKUs outside the band or of the wrong sign take P27 instead | DATA | fitted |  |
| P12 | p_ref_i, regular (list) price | DATA | fitted |  |
| P13 | w_{g,weekday}, weekday effects | DATA | fitted |  |
| P14 | e_{g,e}, event effects | DATA | fitted |  |
| P15 | sigma_g, SNAP-day effect | DATA | fitted |  |
| P16 | tau_i, trend | DATA | fitted |  |
| P17 | k_i, negative-binomial size (dispersion) | DATA | fitted |  |
| P18 | pi_i, zero share, only if section 5.3 selects the zero-inflated form (D-0099) | DATA | fitted |  |
| P19 | m_lo,g, lowest allowed price multiplier | DATA | fitted |  |
| P20 | m_hi,g, highest allowed price multiplier | DATA | fitted |  |
| P21 | Quantiles q_lo, q_hi for the price bounds | ASSUMPTION | 0.01, 0.99 | 0.005 to 0.05; 0.95 to 0.995 |
| P22 | mu_bar_i, chain-wide mean daily sales of the item per store: its total sales over the train stores' listed item-store-days (section 5.3: days it has a price record at that store), divided by the number of those days. A mean over stores, not a chain total (D-0121). Input to the case-pack and shelf-life rules | DATA | fitted |  |
| P25 | Lambda_max, cap on the demand lift from price | ASSUMPTION | 8 | 4 to 20 |
| P26 | a_{g,k}, b_{g,k}, seasonal coefficients, k = 1..K_s; K_s chosen by section 5.3 (D-0051, D-0093) | DATA | fitted |  |
| P27 | b_hat_i for every SKU whose source is not `data` (section 5.2). For `edge_inelastic`, `edge_elastic` and `wrong_sign` it is the band edge, with r = 1 in every world. For `weak` it is the imprecise in-band point estimate, drawn like `data`. In every case the elasticity and the margin are set by assumption | ASSUMPTION | Edges: 1/g_hi (inelastic edge and wrong sign), 2.22 perishable and 2.86 non-perishable; 1/g_lo (elastic edge), 4.00 perishable and 6.67 non-perishable. `weak`: the point estimate | Edges follow P30's range: 1/g_hi is 1.82 to 2.50 (perishable) and 2.22 to 3.33 (non-perishable); 1/g_lo is 3.33 to 6.67 and 5.00 to 10.0. `weak`: the class band's interval |
| P28 | Uncertainty behind the world draws (section 5.2, steps 4 and 5): s_i of ln abs(beta_tilde_i) for each SKU; s_d of each department's pooled log elasticity; the correlation of each item's estimate with its department's (the loading w_i); and the same three for alpha_hat_{i,s} and its (store, department) level | DATA | fitted |  |
| P30 | Gross-margin band [g_lo, g_hi] by shelf-life class | ASSUMPTION | Perishable 0.25 to 0.45; non-perishable 0.15 to 0.35 | Perishable: g_lo 0.15 to 0.30, g_hi 0.40 to 0.55. Non-perishable: g_lo 0.10 to 0.20, g_hi 0.30 to 0.45 |
| P31 | r, annual holding cost rate on unit cost | ASSUMPTION | 0.25 | 0.10 to 0.40 |
| P32 | K, order fee per SKU order line, USD | ASSUMPTION | 0.25 | 0.00 to 1.00 |
| P33 | Case-pack grid | ASSUMPTION | 1, 2, 3, 4, 6, 8, 12, 16, 24 | Largest pack 12 to 48 |
| P34 | kappa_pack, days of mean item-store sales (P22) per case | ASSUMPTION | 2.0 | 0.5 to 14 |
| P35 | Short shelf-life class, days | ASSUMPTION | 3 to 7 | Lower end 2 to 4; upper end 5 to 10 |
| P36 | Medium shelf-life class, days | ASSUMPTION | 8 to 21 | Lower end 6 to 10; upper end 14 to 30 |
| P37 | Shares of shelf-life classes among the selected Foods items | ASSUMPTION | Short 0.3, medium 0.3, non-perishable 0.4 | Each share 0.1 to 0.6, summing to 1 |
| P38 | Book lead time by class, days | CITED: broekmeulen2019quantifying, vandonselaar2007ordering; its range is an assumption | Short 1; medium 1; non-perishable 1 | Short 1 to 2; medium 1 to 4; non-perishable 1 to 7, kept as the lead-time envelope (protocol 8.2) |
| P39 | D_cap, capacity in days of prehistory mean sales | ASSUMPTION | 21 | 7 to 42 |
| P40 | n_min, smallest capacity in cases | ASSUMPTION | 2 | 1 to 4 |
| P41 | J_init, days of cohorts on hand at day 0 | ASSUMPTION | 3 | 1 to 7 |
| P42 | pack_min, smallest case by shelf-life class, units (a grid value) | ASSUMPTION | Perishables 4; non-perishables 12 | Perishables 1 to 12; non-perishables 1 to 24 |
| P43 | phi, share of each day's sales taken newest-first | ASSUMPTION | 0 (FIFO) | 0 to 1 |
| P44 | pi_L, lost-sale penalty per lost unit, as a share of list price | ASSUMPTION | 0 | 0 to 0.5 |
| P45 | d, disposal cost per written-off unit, as a share of unit cost | ASSUMPTION | 0 | 0 to 0.10 |
| P46 | v_T, value of leftover stock as a share of unit cost | ASSUMPTION | 1.0 | 0.5 to 1.0 |
| P47 | Pricing regime | ASSUMPTION | free | free or constrained |
| P50 | Elasticity scale s_b | ASSUMPTION | 1 | Protocol 8.1, 8.2 |
| P51 | Demand-level shift s_D | ASSUMPTION | 0 | Protocol 8.1, 8.2 |
| P52 | Lead-time shift d_L, days | ASSUMPTION | 0 | Protocol 8.1, 8.2 |
| P53 | Shelf-life divisor f_S (both directions) | ASSUMPTION | 1 | Protocol 8.1, 8.2 |
| P54 | Unit-cost shift s_c | ASSUMPTION | 0 | Protocol 8.1, 8.2 |
