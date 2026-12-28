# Everything in this report is simulated. It tries out the report's generator and says nothing about M5.

Written by `analysis/calibration_report.py` in run R-20261228-150802-990dfd. Every figure is taken by program from the runs of section 12. What stands here in each case was fixed before any recorded sale was read (`docs/review_responses/T2.4-expected.md`). "Not shown" means that one to four items stand behind a figure (section 10).

## 1. In short

- **One check failed, and nothing was changed for it.** Where prices seldom move, the standard errors of the price response are too small. On simulated sales made hard on purpose, their 95% intervals held the true value for 82.5% of the items whose estimate rests on their department. At least 87% had been asked. That is no lower bound (6.3).
- **The model** is the zero-inflated negative binomial with two seasonal harmonics, events by name and no effect before an event. A rule fixed beforehand chose it among 24 (section 3). Its 50% and 80% intervals held 50.1% and 79.9% of the held-out days (section 4).
- **Price response.** For 33 of the 50 SKUs the elasticity comes from the data. For the other 17 it is an assumption (6.1).
- **Two signs that a ruling made before the fit was wrong.** The first is not there, and the second is not there (section 8).
- **Suspected stockout days and how erratic demand is.** The trigger of D-0445 does not fire (section 7).
- **Questions for Hari before G2.** None of the five arises (section 11).
- **The check on the train and dev worlds** is in section 9.

## 2. Data, items and rules

**Sales and prices.** `data/simulated/t24a/recovery-zinb`: 560 series of 56 items at 10 stores over 1,941 days, and 153,760 weekly prices.

| File | SHA-256 |
|---|---|
| calendar.csv | fce1134af75e6da625a4a428481b592d1266ac104d93f912b335e8b5cd8d09e0 |
| sales_train_evaluation.csv | 39fb486a58a22a5a90111d1ae4af36239fb7cb7a501e1747f8905846313eacfd |
| sell_prices.csv | 020099cbf7524cabcaa048d6c501996a178811e594f64d2f90f9aa8facc6dedb |
| SIMULATED.json | 677c532aace0985b053b11ac0b0965f8ae86a773f34d5ae4d0ad2a32eb407c18 |
| operating_t25.json | 363318d27377fa3e77a7040625887f80531ff7b3035b90d536152ffaab41e917 |

**Stores.** The model was fitted on SIM_CA_1, SIM_CA_3, SIM_TX_1, SIM_TX_2, SIM_WI_1, SIM_WI_2. The test stores SIM_CA_2, SIM_TX_3, SIM_WI_3 have a fit of their own demand levels, and every number of it stays closed until protocol 3.5 (L3) opens it. SIM_CA_4 is in reserve.

**Windows.** train: days 266 to 445, from 2011-10-21; train: days 446 to 625, from 2012-04-18; train: days 626 to 805, from 2012-10-15; train: days 806 to 985, from 2013-04-13; train: days 986 to 1165, from 2013-10-10; train: days 1166 to 1345, from 2014-04-08; dev: days 1374 to 1553, from 2014-11-02; test: days 1582 to 1761, from 2015-05-29; test: days 1762 to 1941, from 2015-11-25.

**Items.** Of 54 Foods items, 52 are listed throughout. Protocol 3.4 takes 50 of them, and they are the simulator's SKUs.

**Fixed before any recorded sale was read:**

- The margin band that sorts the elasticities (P30): 0.25 to 0.45 of the list price for perishables and 0.15 to 0.35 for the others (D-0107, event 569). It is an assumption.
- The rule that chooses the model. env_spec 5.3 item 5: the highest mean log predictive probability per holdout observation; within 0.001 nats of it the fewest parameters, then the higher score (D-0093, event 485, D-0099, event 522, D-0304, event 2825).
- The operating values, `configs/params/operating_t25.json`, written under env_spec 1.3.1 and protocol v1.5.8. The fit was made under the amended texts. No value of the 48 rows changed.
- Of these 48 parameters 14 are fitted here, 1 is cited from the literature, and 33 are assumptions with a range. Section 13 lists them.

## 3. The 24 specifications

**Selected: the zero-inflated negative binomial with two seasonal harmonics, events by name and no effect before an event.** 2 specifications lie within 0.001 nats of the highest score, -2.00953, and the rule takes the one of them with the fewest parameters.

| Count family | Harmonics | Events by | Days before an event | Score | Parameters | `data` | `weak` | `edge_inelastic` | `edge_elastic` | `wrong_sign` |
|---|---|---|---|---|---|---|---|---|---|---|
| **selected:** zero-inflated | 2 | name | 0 | -2.00953 | 1322 | 33 | 0 | 11 | 6 | 0 |
| zero-inflated | 2 | name | 3 | -2.00966 | 1358 | 33 | 0 | 11 | 6 | 0 |
| zero-inflated | 2 | type | 0 | -2.01235 | 1298 | 33 | 0 | 11 | 6 | 0 |
| zero-inflated | 2 | type | 3 | -2.01238 | 1310 | 33 | 0 | 11 | 6 | 0 |
| zero-inflated | 1 | name | 3 | -2.01418 | 1352 | 32 | 0 | 12 | 6 | 0 |
| zero-inflated | 1 | name | 0 | -2.01418 | 1316 | 32 | 0 | 12 | 6 | 0 |
| zero-inflated | 1 | type | 3 | -2.01678 | 1304 | 32 | 0 | 12 | 6 | 0 |
| zero-inflated | 1 | type | 0 | -2.01680 | 1292 | 32 | 0 | 12 | 6 | 0 |
| zero-inflated | 0 | name | 3 | -2.01813 | 1346 | 32 | 0 | 12 | 6 | 0 |
| zero-inflated | 0 | name | 0 | -2.01840 | 1310 | 32 | 0 | 12 | 6 | 0 |
| zero-inflated | 0 | type | 3 | -2.02104 | 1298 | 32 | 0 | 12 | 6 | 0 |
| zero-inflated | 0 | type | 0 | -2.02109 | 1286 | 32 | 0 | 12 | 6 | 0 |
| negative binomial | 2 | name | 0 | -2.04256 | 1022 | 34 | 0 | 11 | 5 | 0 |
| negative binomial | 2 | name | 3 | -2.04271 | 1058 | 33 | 0 | 11 | 6 | 0 |
| negative binomial | 2 | type | 0 | -2.04436 | 998 | 34 | 0 | 11 | 5 | 0 |
| negative binomial | 2 | type | 3 | -2.04439 | 1010 | 34 | 0 | 11 | 5 | 0 |
| negative binomial | 1 | name | 0 | -2.04559 | 1016 | 34 | 0 | 12 | 4 | 0 |
| negative binomial | 1 | name | 3 | -2.04566 | 1052 | 33 | 0 | 12 | 5 | 0 |
| negative binomial | 1 | type | 3 | -2.04728 | 1004 | 33 | 0 | 13 | 4 | 0 |
| negative binomial | 1 | type | 0 | -2.04729 | 992 | 33 | 0 | 13 | 4 | 0 |
| negative binomial | 0 | name | 3 | -2.04845 | 1046 | 33 | 0 | 12 | 5 | 0 |
| negative binomial | 0 | name | 0 | -2.04853 | 1010 | 33 | 0 | 12 | 5 | 0 |
| negative binomial | 0 | type | 3 | -2.05030 | 998 | 33 | 0 | 12 | 5 | 0 |
| negative binomial | 0 | type | 0 | -2.05033 | 986 | 33 | 0 | 12 | 5 | 0 |

The score is the mean log predictive probability of one held-out day of an item-store, in nats. The last five columns are the SKUs of each source (6.1) that this specification's fit to the days before the held-out window would give. Only the selected one's later fit to all days sets the sources.

Every fit converged. One that does not would have stopped the run (env_spec 5.3, item 7).

## 4. The held-out days

The selected specification was fitted to the days before the dev window and scored on days 1374 to 1553: 52,498 days of item-stores. No limit was set beforehand, so none of these figures is called passed or failed.

| Check | Found | If the model were right |
|---|---|---|
| Coverage of the central 50% interval, a count's jump at an end shared out | 50.1% | 50% |
| Coverage of the central 80% interval, a count's jump at an end shared out | 79.9% | 80% |
| Days inside the whole-number 50% interval | 77.6% | 77.4% |
| Days inside the whole-number 80% interval | 91.8% | 91.9% |
| Mean squared Pearson residual | 1.012 | 1 |
| Mean Pearson residual | +0.004 | 0 |
| Correlation of residuals 1 day apart | -0.016 | 0 |
| Correlation of residuals 7 days apart | +0.000 | 0 |
| Correlation of residuals 28 days apart | -0.003 | 0 |
| Probability integral transform, share of days in each tenth | 10.0%, 10.0%, 9.9%, 10.0%, 10.0%, 10.0%, 10.1%, 10.2%, 9.8%, 10.1% | 10% each |

## 5. Days left out as suspected stockouts

| Share of the listed days | All SKUs | Short life | Medium life | Not perishable |
|---|---|---|---|---|
| left out as a suspected stockout | 3.1% | 2.1% | 3.3% | 3.8% |
| set aside because of the price | none | none | none | none |

A price outside 0.50 to 1.20 of the reference price sets a day aside. Item-stores with no sale at all in these days: 0. How many of the suspect runs are genuine cannot be told from sales.

> The fit leaves out runs of days without a sale that are too long to be chance, as suspected stockouts. Some of them are genuine. On simulated sales without stockouts this moved the fitted elasticities towards zero and raised expected demand. On simulated sales with extra zeros it also made the zero shares too low, so the simulated stores get fewer days without demand than the truth. An estimate that leaves the margin band this way is set to its inelastic edge. The simulated price response is then stronger than the data say, which favours the arms that price most, in the direction of H1 and H2 if those are the trained policies.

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

The simulated sets: recovery-nb: negative binomial, no stockout; recovery-zinb: extra zeros and stockouts; recovery-changes: as the first, with lasting price changes; recovery-seldom: as the first, with prices that seldom move. An elasticity's error above zero is one towards zero. In recovery-seldom most of it comes from the seldom price changes, since it is there with the days kept too.

## 6. How demand responds to price

### 6.1 Where each elasticity comes from

A margin at the static best price implies an elasticity, so the assumed margin band allows a band of elasticities. An estimate counts as calibrated only inside it.

| Source | What it means | SKUs | Short life | Medium life | Not perishable |
|---|---|---|---|---|---|
| `data` | inside the band, and the log has a standard error of at most 0.5: as fitted, and drawn in each world | 33 | 10 | 9 | 14 |
| `weak` | inside the band, but less precise: as fitted, and drawn | 0 | 0 | 0 | 0 |
| `edge_inelastic` | weaker than the band allows: set at its inelastic edge, the same in every world | 11 | 3 | 2 | 6 |
| `edge_elastic` | stronger than the band allows: set at its elastic edge, the same in every world | 6 | 2 | 4 | 0 |
| `wrong_sign` | above zero: set at the inelastic edge, the same in every world | 0 | 0 | 0 | 0 |

Hari is asked if more than half are not `data`. The last column counts the `data` SKUs that rest on their department (6.2) as not `data` too. It sets nothing.

| SKUs | Number | Not `data` | More than half | Not `data`, counted again |
|---|---|---|---|---|
| all | 50 | 34.0% | no | 34.0% |
| perishable | 30 | 36.7% | no | 36.7% |
| not perishable | 20 | 30.0% | no | 30.0% |

The paper says, in the words that env_spec 5.2 fixed:

> Own-price elasticities are calibrated to the data, pooled within department where the calibration pools, for 33 of the 50 SKUs: their estimates lie inside the assumed margin band and are at least about twice their standard error. For the other 17, the elasticity is an assumption. 17 estimates fell outside the band or had the wrong sign, and are set at its edge. 0 lay inside it but were less precise, and are set at the estimate.

The third fixed sentence, on what the worlds leave out, stands in section 9 beside its figures.

The sources that other fits of the same specification would have given:

| Fit | `data` | `weak` | `edge_inelastic` | `edge_elastic` | `wrong_sign` | No estimate |
|---|---|---|---|---|---|---|
| the fit that counts | 33 | 0 | 11 | 6 | 0 | 0 |
| with suspect days kept | 33 | 0 | 11 | 6 | 0 | 0 |
| each item on its own | 33 | 0 | 11 | 6 | 0 | 0 |
| standard errors clustered by item and price week | 33 | 0 | 11 | 6 | 0 | 0 |

The clustered standard errors take the spread between the items of a department as known too. If they agree with `s_i`, that says nothing about an `s_i` that is too small because this spread is uncertain. Both stand by SKU in the fit's closed files only.

### 6.2 What the estimates rest on

An estimate rests on its item's own prices if they carry at least half of its weight, and on its department otherwise (protocol 8.2).

| SKUs | Number | Resting on their department |
|---|---|---|
| `data` | 33 | 0 |
| `weak` | 0 | 0 |
| all that are drawn | 33 | 0 |

| Department | Items | Elasticity `beta_d` | Standard error of its log, `s_d` | Spread between items, `omega_d` | At its floor |
|---|---|---|---|---|---|
| FOODS_1 | 18 | -3.23 | 0.056 | 0.740 | no |
| FOODS_2 | 16 | -2.23 | 0.096 | 0.836 | no |
| FOODS_3 | 16 | -3.97 | 0.026 | 0.370 | no |

Drawn SKUs in a department with its spread at its floor: 0. A department with one to four items is not counted there. A spread at its floor does not prove that no solution lies above it. The search at most halves the spread in one step, so it can pass two solutions that lie closer together than that.

How much prices moved. The quantiles are over items:

| Department | Behind the figures | What | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| FOODS_1 | of the items whose price moved on a fitted day, 18 of 18 | fitted days off the reference price | 229 | 320 | 582 | 940 | 1108 |
| FOODS_1 | of the items whose price moved on a fitted day, 18 of 18 | standard deviation of the log price ratio | 0.037 | 0.046 | 0.063 | 0.077 | 0.086 |
| FOODS_2 | of the items whose price moved on a fitted day, 16 of 16 | fitted days off the reference price | 283 | 402 | 551 | 818 | 898 |
| FOODS_2 | of the items whose price moved on a fitted day, 16 of 16 | standard deviation of the log price ratio | 0.044 | 0.052 | 0.063 | 0.074 | 0.078 |
| FOODS_3 | of the items whose price moved on a fitted day, 16 of 16 | fitted days off the reference price | 210 | 422 | 621 | 986 | 1020 |
| FOODS_3 | of the items whose price moved on a fitted day, 16 of 16 | standard deviation of the log price ratio | 0.040 | 0.052 | 0.067 | 0.077 | 0.083 |

Items over all departments whose price never left its reference on a fitted day, so that they have no estimate of their own: 0.

### 6.3 How far the standard errors can be trusted

`s_i` is the standard error of the log of an elasticity. It sets how widely a world draws, the ends of the envelope and which estimates count as `data`. These are the figures of a study on simulated sets, in the order that was fixed beforehand:

1. **The criterion.** 200 simulated sets have seldom price changes, a hard case on purpose. Of the items whose estimate rests on their department, the 95% intervals of the log of the elasticity held the true value for 82.5% (standard error 0.8 points, 600 departments), and the root mean square z was 2.59. At least 87% and at most 1.7 had been asked, so the criterion failed. This is no lower bound: seldom price changes together with extra zeros or stockouts were not tried, and could be worse.
2. **The SKUs that a world draws.** For the items that a world draws it was 86.8% (standard error 0.7 points, 588 departments) and 2.19. Both fall short of the nominal values.
3. **The spread at its floor.** Where the spread between the items of a department was estimated at its floor, it was 41.6% (standard error 4.1 points, 18 departments).
4. **A cause.** With the spread held at its true value it was 92.2% (standard error 0.4 points) for the items that a world draws, and 92.1% (2.4 points) where the spread had been at its floor. For the items labelled `weak` it did not rise.
5. **The direction.** In these simulated sets the elasticities of the items that a world draws were too steep on average, by about a tenth on the log scale, and the draws of the worlds do not mend that. It is one hard simulated case and says nothing about M5.

Which way an `s_i` that is too small leans. This is reasoning and was not measured (event 3361):

- **Draws.** The true elasticities lie closer to the books in every nominal world. That helps the arms that use the book elasticity by formula (heuristic, pto) and gives ppo less variety to train on. So for H2 it leans against ppo if it leans at all, and the net sign is not known.
- **Envelope.** It comes out too narrow. H4b is then harder to support, and "no break-even within the range" is easier to find.
- **Labels.** Too many SKUs count as `data`, so the 50% threshold is easier to pass.

`s_i` is not changed after the read without a deviation.

### 6.4 The calibration envelope

The envelope says how far the calibration itself leaves the truth open. For each SKU that a world draws it takes the widest of three: 1.96 `s_i`; the range between the fits with and without suspect days; and the range between the pooled estimate, the item's own and the department's. An end is the median over the SKUs (protocol 8.2). It is a factor on the size of the elasticity, or on expected demand.

33 SKUs are drawn.

| Of | SKUs | Up: median | 80th percentile | Largest | Down: median | 80th percentile | Largest |
|---|---|---|---|---|---|---|---|
| Elasticity, all SKUs that are drawn | 33 | 1.10 | 1.16 | 1.44 | 0.89 | 0.82 | 0.65 |
| Elasticity, those that rest on their own prices | 33 | 1.10 | 1.16 | 1.44 | 0.89 | 0.82 | 0.65 |
| Elasticity, those that rest on their department | 0 | none | none | none | none | none | none |
| Demand level, over item-stores | 50 | 1.12 | 1.14 | 1.21 | 0.90 | 0.88 | 0.74 |

Which part sets the width of each SKU (`set_by`):

| SKUs | Up: 1.96 s | Up: suspect days | Up: pooling | Down: 1.96 s | Down: suspect days | Down: pooling |
|---|---|---|---|---|---|---|
| all SKUs that are drawn | 27 | 0 | 6 | 21 | 0 | 12 |
| those that rest on their own prices | 27 | 0 | 6 | 21 | 0 | 12 |
| those that rest on their department | 0 | 0 | 0 | 0 | 0 | 0 |

- The ends over the SKUs that rest on their own prices are no corrected envelope. These SKUs are the ones with the better price data, so their ends are narrower by selection. The envelope of protocol 8.2 is the one over all drawn SKUs, and the levels and their labels come from it alone.
- `set_by` counts which part sets the width of each SKU. It does not say which part sets an end of the envelope, because an end is a median over the SKUs.

### 6.5 The prices that the simulator allows

A price level is allowed if the department charged it, or went beyond it, on at least 1% of its days (env_spec 6). Prices are shares of the reference price. A lasting change is one that became the reference price.

| Department | Items | Lowest | Highest | Allowed levels | Items at or beyond the lowest | Items at or beyond the highest | Days off the reference: lasting changes | Days off the reference: all others |
|---|---|---|---|---|---|---|---|---|
| FOODS_1 | 18 | 0.70 | 1.00 | 0.70, 0.80, 0.90, 1.00 | 18 | 18 | none | 7.2% |
| FOODS_2 | 16 | 0.70 | 1.00 | 0.70, 0.80, 0.90, 1.00 | 16 | 16 | none | 6.7% |
| FOODS_3 | 16 | 0.70 | 1.00 | 0.70, 0.80, 0.90, 1.00 | 16 | 16 | none | 7.2% |

How much of each allowed level rests on lasting changes, as a share of the days at or beyond it:

| Department | Level | Lasting changes |
|---|---|---|
| FOODS_1 | 0.70 | none |
| FOODS_1 | 0.80 | none |
| FOODS_1 | 0.90 | none |
| FOODS_2 | 0.70 | none |
| FOODS_2 | 0.80 | none |
| FOODS_2 | 0.90 | none |
| FOODS_3 | 0.70 | none |
| FOODS_3 | 0.80 | none |
| FOODS_3 | 0.90 | none |

0 of the 30 perishable SKUs have no allowed price below list. Hari is asked if they are more than half (section 11).

### 6.6 More on the price model

**The reference price.** `rho` is how a department's demand moved with its reference price. It is no elasticity (env_spec 5.1). Its standard error stands in brackets, and `beta_d` beside it.

| Department | the fit that counts: `rho` | suspect days kept: `rho` | each item on its own: `rho` | the fit that counts: `beta_d` | suspect days kept: `beta_d` |
|---|---|---|---|---|---|
| FOODS_1 | 0.00 (10.00) | 0.00 (10.00) | 0.00 (10.00) | -3.23 | -3.23 |
| FOODS_2 | 0.00 (10.00) | 0.00 (10.00) | 0.00 (10.00) | -2.23 | -2.27 |
| FOODS_3 | 0.00 (10.00) | 0.00 (10.00) | 0.00 (10.00) | -3.97 | -3.99 |

**Deep discounts,** beside the simulator's cap of 8 on the lift. A lift is the units sold divided by the units expected at the reference price, over an item's days in the range. Items with fewer than 28 such days are left out.

| Share of the reference price | Items | Median lift | Largest lift |
|---|---|---|---|
| 0.50 to 0.70 | 49 | 3.20 | 5.35 |
| below 0.50 | none: the data hold no comparison | none | none |

**Fitted lifts above 8** on a day of the fit. The simulator would cap them:

| Source | SKUs | With such days |
|---|---|---|
| `data` | 33 | 0 |
| `weak` | 0 | 0 |
| `edge_inelastic` | 11 | 0 |
| `edge_elastic` | 6 | 0 |
| `wrong_sign` | 0 | 0 |

**Estimates with a standard error above 5,** of which the data say little: none.

**Effects that no day of the fit shows,** so that they keep their prior: the fit that counts, FOODS_1: reference price; the fit that counts, FOODS_2: reference price; the fit that counts, FOODS_3: reference price; suspect days kept, FOODS_1: reference price; suspect days kept, FOODS_2: reference price; suspect days kept, FOODS_3: reference price; each item on its own, FOODS_1: reference price; each item on its own, FOODS_2: reference price; each item on its own, FOODS_3: reference price.

## 7. How erratic demand is

The size `k` says how erratic demand is: the smaller, the more erratic. A world carries the fitted size, held between a floor of 0.01 and a ceiling of 1,000,000, both chosen for computation (env_spec 5.1).

- None of the 300 item-stores lies below the floor. Hari is asked above 5%.
- None of them lies above the ceiling. That triggers nothing, and it does not count the item-stores whose sales vary no more than Poisson counts.

**How large the sizes are,** over item-stores:

| `k` | Items | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|
| All | 50 | 1.10 | 1.50 | 2.09 | 3.03 | 4.10 |
| FOODS_1 | 18 | 1.14 | 1.58 | 2.06 | 3.04 | 4.04 |
| FOODS_2 | 16 | 1.11 | 1.49 | 1.95 | 2.86 | 4.34 |
| FOODS_3 | 16 | 1.10 | 1.44 | 2.23 | 3.16 | 4.18 |
| Short life | 15 | 1.10 | 1.47 | 1.97 | 2.65 | 3.69 |
| Medium life | 15 | 1.16 | 1.51 | 2.16 | 3.16 | 4.93 |
| Not perishable | 20 | 1.09 | 1.56 | 2.15 | 3.11 | 4.19 |

> Runs of days without a sale that are too long to be chance for a Poisson seller are left out of the fit as suspected stockouts. Where such runs are genuine, slow and erratic sellers get a dispersion size that is too large, and their simulated demand is less erratic than the truth. Where they are stockouts, leaving them out is right. The sales cannot tell the two apart, so we give the sizes of both fits.

With extra zeros demand is more erratic than `k` alone says. The plain size is that of the negative binomial with the same mean and variance. The worlds carry the sizes of the fit that drops suspect days. In both fits the rows by units a day are those of that fit, at list price in the middle of the dev window:

| Plain size | Suspect days | Items | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| All | dropped | 50 | 0.64 | 0.81 | 1.07 | 1.32 | 1.65 |
| All | kept | 50 | 0.60 | 0.76 | 1.00 | 1.25 | 1.53 |
| FOODS_1 | dropped | 18 | 0.65 | 0.79 | 1.05 | 1.38 | 1.71 |
| FOODS_1 | kept | 18 | 0.63 | 0.77 | 1.01 | 1.36 | 1.58 |
| FOODS_2 | dropped | 16 | 0.64 | 0.82 | 0.99 | 1.21 | 1.47 |
| FOODS_2 | kept | 16 | 0.61 | 0.77 | 0.95 | 1.15 | 1.42 |
| FOODS_3 | dropped | 16 | 0.63 | 0.82 | 1.14 | 1.34 | 1.61 |
| FOODS_3 | kept | 16 | 0.59 | 0.76 | 1.07 | 1.30 | 1.53 |
| Short life | dropped | 15 | 0.63 | 0.77 | 0.99 | 1.31 | 1.53 |
| Short life | kept | 15 | 0.60 | 0.70 | 0.97 | 1.26 | 1.48 |
| Medium life | dropped | 15 | 0.70 | 0.86 | 1.12 | 1.45 | 1.80 |
| Medium life | kept | 15 | 0.67 | 0.81 | 1.03 | 1.36 | 1.67 |
| Not perishable | dropped | 20 | 0.64 | 0.82 | 1.07 | 1.23 | 1.58 |
| Not perishable | kept | 20 | 0.58 | 0.76 | 0.99 | 1.18 | 1.50 |
| Below 0.5 units a day | dropped | 3 | not shown | not shown | not shown | not shown | not shown |
| Below 0.5 units a day | kept | 3 | not shown | not shown | not shown | not shown | not shown |
| 0.5 to 1 units a day | dropped | 22 | 0.78 | 0.87 | 1.06 | 1.32 | 1.70 |
| 0.5 to 1 units a day | kept | 22 | 0.67 | 0.77 | 0.87 | 1.12 | 1.54 |
| 1 to 2 units a day | dropped | 42 | 0.64 | 0.84 | 1.09 | 1.28 | 1.60 |
| 1 to 2 units a day | kept | 42 | 0.59 | 0.80 | 1.02 | 1.23 | 1.51 |
| 2 to 4 units a day | dropped | 37 | 0.64 | 0.78 | 0.99 | 1.33 | 1.49 |
| 2 to 4 units a day | kept | 37 | 0.63 | 0.75 | 0.97 | 1.30 | 1.45 |
| 4 or more units a day | dropped | 20 | 0.62 | 0.79 | 1.09 | 1.32 | 1.95 |
| 4 or more units a day | kept | 20 | 0.60 | 0.76 | 1.06 | 1.27 | 1.92 |

**Beside the sizes that decisions assume.** At least about 90% of the item-stores have a plain size of 2 or less, the size that the runs before the fit assumed for every product (D-0273), and at most about 10% one of 0.5 or less, where D-0287 begins to call demand very erratic. D-0273's check and D-0287's count read the worlds themselves.

**How far the two fits differ.** c is the standard deviation of a day's demand over its mean, at list price in the middle of the dev window. This is c with the suspect days kept over c with them dropped, and the same for the mean:

| Item-stores | Ratio of | Items | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| All | c | 50 | 1.00 | 1.01 | 1.02 | 1.03 | 1.05 |
| All | the mean | 50 | 0.92 | 0.96 | 0.98 | 0.99 | 1.00 |
| Perishable, under 2 units a day | c | 25 | 1.01 | 1.01 | 1.02 | 1.03 | 1.06 |
| Perishable, under 2 units a day | the mean | 25 | 0.91 | 0.95 | 0.97 | 0.98 | 1.00 |
| Perishable, 2 units a day or more | c | 25 | 1.00 | 1.00 | 1.01 | 1.02 | 1.03 |
| Perishable, 2 units a day or more | the mean | 25 | 0.97 | 0.98 | 0.99 | 1.00 | 1.00 |
| Not perishable | c | 20 | 1.00 | 1.01 | 1.02 | 1.03 | 1.07 |
| Not perishable | the mean | 20 | 0.90 | 0.95 | 0.98 | 0.99 | 1.00 |

**D-0445's trigger** was fixed before any recorded sale was read. It asks whether the perishable item-stores that sell less than 2 units a day and have a ratio of c of 1.10 or more are more than 25% of the perishable item-stores, or hold more than 10% of their expected sales value at list. The other two rows never fire it:

| Item-stores with a ratio of c of 1.10 or more | Share of item-stores | Share of expected sales value at list |
|---|---|---|
| Perishable, under 2 units a day | not shown | not shown |
| Perishable, 2 units a day or more | none | none |
| Not perishable | not shown | not shown |

**It does not fire.** The ratio of c has a median of 1.02 over all item-stores and of 1.02 over the perishable ones that sell less than 2 units a day. Their two shares are not shown, because one to four items are in them or outside them.

**How far a size can be trusted.** On five simulated sets with known sizes, the log of fitted over true, by what an item-store sells:

| Units a day | Item-stores | `k`: mean | `k`: root mean square | Plain size: mean | Plain size: root mean square | Plain size with suspect days kept: mean | Plain size with suspect days kept: root mean square |
|---|---|---|---|---|---|---|---|
| 0 to 0.5 | 38 | +0.60 | 1.28 | +0.23 | 0.33 | +0.01 | 0.18 |
| 0.5 to 1 | 113 | +0.13 | 0.41 | +0.18 | 0.23 | +0.01 | 0.11 |
| 1 to 2 | 195 | +0.02 | 0.17 | +0.04 | 0.09 | -0.01 | 0.08 |
| 2 to 4 | 170 | +0.00 | 0.11 | +0.01 | 0.06 | -0.02 | 0.06 |
| 4 or more | 84 | +0.01 | 0.08 | +0.01 | 0.05 | -0.01 | 0.05 |

In these sets slow sellers get sizes that are too large, mostly because suspect days are dropped. For them `k` alone says little, because it and the zero share make up for each other. The plain size is better known, so it is the one compared above.

## 8. Two signs that a ruling was wrong

D-0304 settled open points of the model before the fit, and it named two signs that would speak against it. If one is there, the lead hears of it at once, and prof-stats and prof-or see it before T2.6 writes a world. Nothing in the fit changes for it without a decision and a deviation.

**First sign.** Demand levels are drawn one by one, so their estimates should hardly move together. The largest mean correlation between the level estimates of two items, over a department's stores and windows:

| Department | Largest | The sign | There |
|---|---|---|---|
| FOODS_1 | 0.0046 | more than 0.1 | no |
| FOODS_2 | 0.0051 | more than 0.1 | no |
| FOODS_3 | 0.0058 | more than 0.1 | no |

**Second sign.** The fit has no cap on the lift from a price cut, and the simulator has one. The largest lift seen at 0.50 to 0.70 of the reference price:

| Items with at least 28 such days | Largest lift | The sign | There |
|---|---|---|---|
| 49 | 5.35 | 6 or more, beside the simulator's cap of 8 | no |

If the second sign is there, it means that somebody looks, and nothing more. It is the largest of many noisy lifts, no evidence by itself and no reason to change the fit (D-0445).

## 9. The check on the worlds

The check read the 36 train and 6 dev worlds as T2.6 wrote them. It simulated nothing.

**What the worlds leave out.** The paper says:

> For the 17 SKUs set at a band edge, the nominal worlds carry no uncertainty in elasticity at all. For the others, they leave out less than 0.05% (less than 0.05% to less than 0.05%) of the stated uncertainty. For demand levels, the nominal worlds leave out less than 0.05% (less than 0.05% to 1.7%) of the stated uncertainty.

The figure on demand levels is for the train and dev worlds only. That of the test stores stays closed (protocol 3.5, L3).

**Corners.** A corner is a SKU in a world whose best allowed price, with stock not limiting, is the lowest or the highest allowed and is not list.

| Source | SKUs | With a corner in some world | Corners among its SKU-worlds |
|---|---|---|---|
| `data` | 33 | none | none |
| `edge_inelastic` | 11 | none | none |
| `edge_elastic` | 6 | none | none |

None of the 33 `data` SKUs has a corner in any world. Of the `data` SKU-worlds not more than 10% are corners.

**Static gain over list** of the best allowed price, with stock not limiting:

| Source | SKUs | With a gain in some world | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| `data` | 33 | 10 | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| `edge_inelastic` | 11 | none | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |
| `edge_elastic` | 6 | none | 0.00% | 0.00% | 0.00% | 0.00% | 0.00% |

**The estimates before they were sorted,** with their sign:

| Shelf life | SKUs | p10 | p25 | median | p75 | p90 | Above zero |
|---|---|---|---|---|---|---|---|
| Short life | 15 | -4.01 | -3.62 | -3.14 | -2.33 | -1.90 | 0 |
| Medium life | 15 | -4.40 | -4.03 | -3.63 | -2.93 | -2.14 | 0 |
| Not perishable | 20 | -4.00 | -3.90 | -3.40 | -2.71 | -1.45 | 0 |

**Beside what D-0270 assumed,** `s_i` = 0.5 and loadings of 0. A loading is what an item's draw shares with its department. One that comes out below 0 is set to 0, as 0 were:

| Of the SKUs | SKUs | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|
| `s_i` | 50 | 0.031 | 0.033 | 0.047 | 0.083 | 0.115 |
| loadings above 0 | 50 | 0.040 | 0.047 | 0.065 | 0.093 | 0.121 |

**The draws themselves.** The standard deviation, over the 36 train worlds, of the mean log ratio of a department's drawn SKUs:

| Department | Drawn SKUs | In the draws | `s_d` |
|---|---|---|---|
| FOODS_1 | 14 | 0.018 | 0.056 |
| FOODS_2 | 7 | 0.024 | 0.096 |
| FOODS_3 | 12 | 0.012 | 0.026 |

The two come close only where the SKUs rest on their department. Estimates that rest on their own prices err nearly independently, so their mean spreads less.

## 10. Figures left out

A group of one to four items gives its number of items and nothing else, and what would let the rest be worked out goes with it (D-0329, D-0409). These places of the open records are closed:

| What | Asked for by | Places |
|---|---|---|
| the largest lift's days, units sold and units expected | env_spec 5.3, item 6 | `deep_discounts.0.50 to 0.70.the_largest` |
| the fitted dispersions, by department, by class or by units a day | no text | `plain_size.suspect days dropped.by_units_a_day.below 0.5`, `plain_size.suspect days kept.by_units_a_day.below 0.5` |
| how far the two fits differ, by D-0445's groups | no text | `ratio_of_c_1.10_or_more.perishable, under 2 units a day`, `ratio_of_c_1.10_or_more.not perishable` |

Each one that a text asks for needs a row in the deviations table (T7.1a). What a text asks for by item or by SKU stands in the fit's closed files only (D-0307): the width of each SKU's envelope, its own weight and price variation, the days set aside, the clustered standard errors and the names of weak estimates.

## 11. Questions for Hari before G2

The lead files each one with a yes, with `./h question add`, before G2. The answers count small groups too.

| Asked if | Asked |
|---|---|
| More than half of the SKUs are not `data`, over all, among the perishable or among the non-perishable ones (env_spec 5.2). | no |
| That test has another answer if the `data` SKUs that rest on their department count as not `data` (event 3349). | no |
| More than half of the drawn SKUs rest on their department, or a department with a drawn SKU has its spread at its floor, or only one to four SKUs are drawn (events 3349 and 3361; D-0334). This table does not say which. | no |
| More than 5% of the item-stores lie below the floor (env_spec 5.1). | no |
| More than half of the perishable SKUs have no allowed price below list (env_spec 6). | no |

## 12. The runs

All were made with the same fitting code, `analysis/calibration`, whose hash is `e34f6164fee4523e5ab3db45a8ef9c9c29642f728b39403330080cae62a267f5`. The ledger has the hash of each result.json, and this program compared it.

| What | Run | Program | Commit |
|---|---|---|---|
| the fit | R-20261228-140235-9368af | `analysis.calibration.fit` | 981bdf049e02104ef863df0a22c4ba359d70a1ff |
| how large the fitted dispersions are | R-20261228-150732-f7caed | `analysis.fitted_dispersions` | 51a6dde8bc6ee1abef921a28dce9320b0c5258af |
| the check on the train and dev worlds | R-20261228-140452-ad391f | `analysis.calibration.worldcheck` | 981bdf049e02104ef863df0a22c4ba359d70a1ff |
| the writing of the worlds | R-20261228-140420-8ab72a | `scripts.worlds` | 981bdf049e02104ef863df0a22c4ba359d70a1ff |
| how far the standard errors can be trusted, on 200 simulated sets | R-20261228-122536-557ff5 | `tests.calibration.seldom_t24a` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-nb | R-20261228-121930-0868f9 | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-zinb | R-20261228-122040-1b68bc | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-changes | R-20261228-122224-b03d12 | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-seldom | R-20261228-122345-c76fe4 | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| how far a fitted size can be trusted, on five simulated sets | R-20261228-140040-d9913d | `tests.calibration.sizes_t24` | 79747428d411f0fbc7c134641456ee52b454ec01 |

The fifth set behind the trust in the sizes is the fit R-20261228-124619-500c8e, on simulated sales of M5's size.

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
