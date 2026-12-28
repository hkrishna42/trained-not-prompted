# Everything in this report is simulated. It tries out the report's generator and says nothing about M5.

Written by `analysis/calibration_report.py` in run R-20261228-152449-7e4d9c. Every figure is taken by program from the runs of section 12. What stands here in each case was fixed before any recorded sale was read (`docs/review_responses/T2.4-expected.md`). "Not shown" means that one to four items stand behind a figure (section 10).

## 1. In short

- **One check failed, and nothing was changed for it.** Where prices seldom move, the standard errors of the price response are too small. On simulated sales made hard on purpose, their 95% intervals held the true value for 82.5% of the items whose estimate rests on their department. At least 87% had been asked. That is no lower bound (6.3).
- **The model** is the zero-inflated negative binomial with two seasonal harmonics, events by name and an effect on the 3 days before an event. A rule fixed beforehand chose it among 24 (section 3). Its 50% and 80% intervals held 50.0% and 80.0% of the held-out days (section 4).
- **Price response.** For 30 of the 50 SKUs the elasticity comes from the data. For the other 20 it is an assumption (6.1).
- **Two signs that a ruling made before the fit was wrong.** The first is not there, and the second is there (section 8).
- **Suspected stockout days and how erratic demand is.** The trigger of D-0445 does not fire (section 7).
- **Questions for Hari before G2.** None of the five arises (section 11).
- **Still missing:** the check on the train and dev worlds, which do not exist yet. G2 cannot pass before it (section 9).

## 2. Data, items and rules

**Sales and prices.** `/private/var/folders/_5/6f8d6nv118g2scxgs_5rfqxr0000gn/T/tmp.f4tCZkxnaA/full-size`: 30,490 series of 3,049 items at 10 stores over 1,941 days, and 6,841,121 weekly prices.

| File | SHA-256 |
|---|---|
| calendar.csv | 9b57ff94a8ccfd3a5065f25433ef629836a2c7be1153a5b5d3eabbb7c5a2df8a |
| sales_train_evaluation.csv | e6aee6e6b7615a0471bfd02039609f11806fb7843bd36d7d23db9db2e69cdbdb |
| sell_prices.csv | acb771c1920d34ff64616cf19c153dbbbb02fa8f22aef4cb2b7a541f03b32c8d |
| SIMULATED.json | 7de0d44567cd4c43d59e74f22c6315e1cb74a47f3fb05a333a6eb14047e80a12 |
| operating_t25.json | 363318d27377fa3e77a7040625887f80531ff7b3035b90d536152ffaab41e917 |

**Stores.** The model was fitted on SIM_CA_1, SIM_CA_3, SIM_TX_1, SIM_TX_2, SIM_WI_1, SIM_WI_2. The test stores SIM_CA_2, SIM_TX_3, SIM_WI_3 have a fit of their own demand levels, and every number of it stays closed until protocol 3.5 (L3) opens it. SIM_CA_4 is in reserve.

**Windows.** train: days 266 to 445, from 2011-10-21; train: days 446 to 625, from 2012-04-18; train: days 626 to 805, from 2012-10-15; train: days 806 to 985, from 2013-04-13; train: days 986 to 1165, from 2013-10-10; train: days 1166 to 1345, from 2014-04-08; dev: days 1374 to 1553, from 2014-11-02; test: days 1582 to 1761, from 2015-05-29; test: days 1762 to 1941, from 2015-11-25.

**Items.** Of 1,308 Foods items, 654 are listed throughout. Protocol 3.4 takes 50 of them, and they are the simulator's SKUs.

**Fixed before any recorded sale was read:**

- The margin band that sorts the elasticities (P30): 0.25 to 0.45 of the list price for perishables and 0.15 to 0.35 for the others (D-0107, event 569). It is an assumption.
- The rule that chooses the model. env_spec 5.3 item 5: the highest mean log predictive probability per holdout observation; within 0.001 nats of it the fewest parameters, then the higher score (D-0093, event 485, D-0099, event 522, D-0304, event 2825).
- The operating values, `configs/params/operating_t25.json`, written under env_spec 1.3.1 and protocol v1.5.8. The fit was made under the amended texts. No value of the 48 rows changed.
- Of these 48 parameters 14 are fitted here, 1 is cited from the literature, and 33 are assumptions with a range. Section 13 lists them.

## 3. The 24 specifications

**Selected: the zero-inflated negative binomial with two seasonal harmonics, events by name and an effect on the 3 days before an event.** No other specification lies within 0.001 nats of its score, the highest.

| Count family | Harmonics | Events by | Days before an event | Score | Parameters | `data` | `weak` | `edge_inelastic` | `edge_elastic` | `wrong_sign` |
|---|---|---|---|---|---|---|---|---|---|---|
| **selected:** zero-inflated | 2 | name | 3 | -1.83428 | 1478 | 32 | 0 | 13 | 5 | 0 |
| zero-inflated | 1 | name | 3 | -1.83750 | 1472 | 31 | 0 | 14 | 5 | 0 |
| zero-inflated | 0 | name | 3 | -1.84023 | 1466 | 28 | 0 | 17 | 5 | 0 |
| zero-inflated | 2 | name | 0 | -1.84563 | 1382 | 31 | 0 | 14 | 5 | 0 |
| zero-inflated | 1 | name | 0 | -1.84862 | 1376 | 31 | 0 | 14 | 5 | 0 |
| zero-inflated | 2 | type | 0 | -1.84901 | 1298 | 31 | 0 | 14 | 5 | 0 |
| zero-inflated | 2 | type | 3 | -1.84952 | 1310 | 31 | 0 | 14 | 5 | 0 |
| zero-inflated | 0 | name | 0 | -1.85011 | 1370 | 30 | 0 | 15 | 5 | 0 |
| negative binomial | 2 | name | 3 | -1.85106 | 1178 | 30 | 0 | 15 | 5 | 0 |
| zero-inflated | 1 | type | 0 | -1.85215 | 1292 | 30 | 0 | 15 | 5 | 0 |
| zero-inflated | 1 | type | 3 | -1.85262 | 1304 | 31 | 0 | 14 | 5 | 0 |
| zero-inflated | 0 | type | 0 | -1.85352 | 1286 | 30 | 0 | 15 | 5 | 0 |
| negative binomial | 1 | name | 3 | -1.85377 | 1172 | 28 | 0 | 17 | 5 | 0 |
| zero-inflated | 0 | type | 3 | -1.85387 | 1298 | 28 | 0 | 17 | 5 | 0 |
| negative binomial | 0 | name | 3 | -1.85592 | 1166 | 26 | 0 | 19 | 5 | 0 |
| negative binomial | 2 | name | 0 | -1.86035 | 1082 | 28 | 0 | 17 | 5 | 0 |
| negative binomial | 1 | name | 0 | -1.86295 | 1076 | 28 | 0 | 17 | 5 | 0 |
| negative binomial | 2 | type | 0 | -1.86331 | 998 | 28 | 0 | 17 | 5 | 0 |
| negative binomial | 2 | type | 3 | -1.86373 | 1010 | 28 | 0 | 17 | 5 | 0 |
| negative binomial | 0 | name | 0 | -1.86420 | 1070 | 27 | 0 | 18 | 5 | 0 |
| negative binomial | 1 | type | 0 | -1.86604 | 992 | 29 | 0 | 16 | 5 | 0 |
| negative binomial | 1 | type | 3 | -1.86644 | 1004 | 29 | 0 | 16 | 5 | 0 |
| negative binomial | 0 | type | 0 | -1.86717 | 986 | 29 | 0 | 16 | 5 | 0 |
| negative binomial | 0 | type | 3 | -1.86744 | 998 | 28 | 0 | 17 | 5 | 0 |

The score is the mean log predictive probability of one held-out day of an item-store, in nats. The last five columns are the SKUs of each source (6.1) that this specification's fit to the days before the held-out window would give. Only the selected one's later fit to all days sets the sources.

Every fit converged. One that does not would have stopped the run (env_spec 5.3, item 7).

## 4. The held-out days

The selected specification was fitted to the days before the dev window and scored on days 1374 to 1553: 51,810 days of item-stores. No limit was set beforehand, so none of these figures is called passed or failed.

| Check | Found | If the model were right |
|---|---|---|
| Coverage of the central 50% interval, a count's jump at an end shared out | 50.0% | 50% |
| Coverage of the central 80% interval, a count's jump at an end shared out | 80.0% | 80% |
| Days inside the whole-number 50% interval | 76.5% | 76.3% |
| Days inside the whole-number 80% interval | 92.3% | 92.3% |
| Mean squared Pearson residual | 1.005 | 1 |
| Mean Pearson residual | -0.005 | 0 |
| Correlation of residuals 1 day apart | -0.018 | 0 |
| Correlation of residuals 7 days apart | -0.006 | 0 |
| Correlation of residuals 28 days apart | -0.011 | 0 |
| Probability integral transform, share of days in each tenth | 10.1%, 10.1%, 10.1%, 10.1%, 9.9%, 9.8%, 10.1%, 10.0%, 9.8%, 9.9% | 10% each |

## 5. Days left out as suspected stockouts

| Share of the listed days | All SKUs | Short life | Medium life | Not perishable |
|---|---|---|---|---|
| left out as a suspected stockout | 4.1% | 4.9% | 1.7% | 5.2% |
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
| `data` | inside the band, and the log has a standard error of at most 0.5: as fitted, and drawn in each world | 30 | 10 | 10 | 10 |
| `weak` | inside the band, but less precise: as fitted, and drawn | 0 | 0 | 0 | 0 |
| `edge_inelastic` | weaker than the band allows: set at its inelastic edge, the same in every world | 15 | 3 | 2 | 10 |
| `edge_elastic` | stronger than the band allows: set at its elastic edge, the same in every world | 5 | 2 | 3 | 0 |
| `wrong_sign` | above zero: set at the inelastic edge, the same in every world | 0 | 0 | 0 | 0 |

Hari is asked if more than half are not `data`. The last column counts the `data` SKUs that rest on their department (6.2) as not `data` too. It sets nothing.

| SKUs | Number | Not `data` | More than half | Not `data`, counted again |
|---|---|---|---|---|
| all | 50 | 40.0% | no | 40.0% |
| perishable | 30 | 33.3% | no | 33.3% |
| not perishable | 20 | 50.0% | no | 50.0% |

The paper says, in the words that env_spec 5.2 fixed:

> Own-price elasticities are calibrated to the data, pooled within department where the calibration pools, for 30 of the 50 SKUs: their estimates lie inside the assumed margin band and are at least about twice their standard error. For the other 20, the elasticity is an assumption. 20 estimates fell outside the band or had the wrong sign, and are set at its edge. 0 lay inside it but were less precise, and are set at the estimate.

The third fixed sentence, on what the worlds leave out, needs the worlds (section 9).

The sources that other fits of the same specification would have given:

| Fit | `data` | `weak` | `edge_inelastic` | `edge_elastic` | `wrong_sign` | No estimate |
|---|---|---|---|---|---|---|
| the fit that counts | 30 | 0 | 15 | 5 | 0 | 0 |
| with suspect days kept | 31 | 0 | 14 | 5 | 0 | 0 |
| each item on its own | 30 | 0 | 15 | 5 | 0 | 0 |
| standard errors clustered by item and price week | 30 | 0 | 15 | 5 | 0 | 0 |

The clustered standard errors take the spread between the items of a department as known too. If they agree with `s_i`, that says nothing about an `s_i` that is too small because this spread is uncertain. Both stand by SKU in the fit's closed files only.

### 6.2 What the estimates rest on

An estimate rests on its item's own prices if they carry at least half of its weight, and on its department otherwise (protocol 8.2).

| SKUs | Number | Resting on their department |
|---|---|---|
| `data` | 30 | 0 |
| `weak` | 0 | 0 |
| all that are drawn | 30 | 0 |

| Department | Items | Elasticity `beta_d` | Standard error of its log, `s_d` | Spread between items, `omega_d` | At its floor |
|---|---|---|---|---|---|
| FOODS_1 | 18 | -3.11 | 0.050 | 0.639 | no |
| FOODS_2 | 20 | -2.31 | 0.067 | 0.665 | no |
| FOODS_3 | 12 | -4.06 | 0.049 | 0.667 | no |

Drawn SKUs in a department with its spread at its floor: 0. A department with one to four items is not counted there. A spread at its floor does not prove that no solution lies above it. The search at most halves the spread in one step, so it can pass two solutions that lie closer together than that.

How much prices moved. The quantiles are over items:

| Department | Behind the figures | What | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| FOODS_1 | of the items whose price moved on a fitted day, 18 of 18 | fitted days off the reference price | 204 | 578 | 872 | 1033 | 1160 |
| FOODS_1 | of the items whose price moved on a fitted day, 18 of 18 | standard deviation of the log price ratio | 0.038 | 0.061 | 0.075 | 0.085 | 0.088 |
| FOODS_2 | of the items whose price moved on a fitted day, 20 of 20 | fitted days off the reference price | 419 | 559 | 798 | 1030 | 1142 |
| FOODS_2 | of the items whose price moved on a fitted day, 20 of 20 | standard deviation of the log price ratio | 0.053 | 0.060 | 0.068 | 0.082 | 0.087 |
| FOODS_3 | of the items whose price moved on a fitted day, 12 of 12 | fitted days off the reference price | 597 | 653 | 887 | 1155 | 1358 |
| FOODS_3 | of the items whose price moved on a fitted day, 12 of 12 | standard deviation of the log price ratio | 0.058 | 0.066 | 0.080 | 0.085 | 0.087 |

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

30 SKUs are drawn.

| Of | SKUs | Up: median | 80th percentile | Largest | Down: median | 80th percentile | Largest |
|---|---|---|---|---|---|---|---|
| Elasticity, all SKUs that are drawn | 30 | 1.10 | 1.15 | 1.33 | 0.89 | 0.81 | 0.71 |
| Elasticity, those that rest on their own prices | 30 | 1.10 | 1.15 | 1.33 | 0.89 | 0.81 | 0.71 |
| Elasticity, those that rest on their department | 0 | none | none | none | none | none | none |
| Demand level, over item-stores | 50 | 1.12 | 1.16 | 1.28 | 0.89 | 0.86 | 0.78 |

Which part sets the width of each SKU (`set_by`):

| SKUs | Up: 1.96 s | Up: suspect days | Up: pooling | Down: 1.96 s | Down: suspect days | Down: pooling |
|---|---|---|---|---|---|---|
| all SKUs that are drawn | 24 | 0 | 6 | 15 | 0 | 15 |
| those that rest on their own prices | 24 | 0 | 6 | 15 | 0 | 15 |
| those that rest on their department | 0 | 0 | 0 | 0 | 0 | 0 |

- The ends over the SKUs that rest on their own prices are no corrected envelope. These SKUs are the ones with the better price data, so their ends are narrower by selection. The envelope of protocol 8.2 is the one over all drawn SKUs, and the levels and their labels come from it alone.
- `set_by` counts which part sets the width of each SKU. It does not say which part sets an end of the envelope, because an end is a median over the SKUs.

### 6.5 The prices that the simulator allows

A price level is allowed if the department charged it, or went beyond it, on at least 1% of its days (env_spec 6). Prices are shares of the reference price. A lasting change is one that became the reference price.

| Department | Items | Lowest | Highest | Allowed levels | Items at or beyond the lowest | Items at or beyond the highest | Days off the reference: lasting changes | Days off the reference: all others |
|---|---|---|---|---|---|---|---|---|
| FOODS_1 | 18 | 0.70 | 1.00 | 0.70, 0.80, 0.90, 1.00 | 18 | 18 | none | 8.5% |
| FOODS_2 | 20 | 0.70 | 1.00 | 0.70, 0.80, 0.90, 1.00 | 20 | 20 | none | 8.5% |
| FOODS_3 | 12 | 0.70 | 1.00 | 0.70, 0.80, 0.90, 1.00 | 12 | 12 | none | 9.9% |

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
| FOODS_1 | 0.00 (10.00) | 0.00 (10.00) | 0.00 (10.00) | -3.11 | -3.15 |
| FOODS_2 | 0.00 (10.00) | 0.00 (10.00) | 0.00 (10.00) | -2.31 | -2.36 |
| FOODS_3 | 0.00 (10.00) | 0.00 (10.00) | 0.00 (10.00) | -4.06 | -4.17 |

**Deep discounts,** beside the simulator's cap of 8 on the lift. A lift is the units sold divided by the units expected at the reference price, over an item's days in the range. Items with fewer than 28 such days are left out.

| Share of the reference price | Items | Median lift | Largest lift |
|---|---|---|---|
| 0.50 to 0.70 | 50 | 2.79 | 6.15 |
| below 0.50 | none: the data hold no comparison | none | none |

**Fitted lifts above 8** on a day of the fit. The simulator would cap them:

| Source | SKUs | With such days |
|---|---|---|
| `data` | 30 | 0 |
| `weak` | 0 | 0 |
| `edge_inelastic` | 15 | 0 |
| `edge_elastic` | 5 | 0 |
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
| All | 50 | 1.10 | 1.46 | 2.21 | 3.47 | 5.08 |
| FOODS_1 | 18 | 1.13 | 1.54 | 2.25 | 3.51 | 5.10 |
| FOODS_2 | 20 | 1.07 | 1.41 | 2.13 | 3.63 | 4.84 |
| FOODS_3 | 12 | 1.10 | 1.43 | 2.13 | 3.09 | 4.93 |
| Short life | 15 | 1.09 | 1.43 | 2.17 | 3.87 | 5.51 |
| Medium life | 15 | 1.20 | 1.53 | 2.19 | 2.87 | 4.44 |
| Not perishable | 20 | 1.04 | 1.38 | 2.21 | 3.17 | 4.84 |

> Runs of days without a sale that are too long to be chance for a Poisson seller are left out of the fit as suspected stockouts. Where such runs are genuine, slow and erratic sellers get a dispersion size that is too large, and their simulated demand is less erratic than the truth. Where they are stockouts, leaving them out is right. The sales cannot tell the two apart, so we give the sizes of both fits.

With extra zeros demand is more erratic than `k` alone says. The plain size is that of the negative binomial with the same mean and variance. The worlds carry the sizes of the fit that drops suspect days. In both fits the rows by units a day are those of that fit, at list price in the middle of the dev window:

| Plain size | Suspect days | Items | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| All | dropped | 50 | 0.71 | 0.90 | 1.23 | 1.71 | 2.32 |
| All | kept | 50 | 0.64 | 0.83 | 1.14 | 1.65 | 2.14 |
| FOODS_1 | dropped | 18 | 0.68 | 0.87 | 1.27 | 1.75 | 2.41 |
| FOODS_1 | kept | 18 | 0.66 | 0.81 | 1.21 | 1.66 | 2.15 |
| FOODS_2 | dropped | 20 | 0.71 | 0.92 | 1.27 | 1.67 | 2.32 |
| FOODS_2 | kept | 20 | 0.65 | 0.84 | 1.13 | 1.66 | 2.18 |
| FOODS_3 | dropped | 12 | 0.76 | 0.90 | 1.15 | 1.61 | 2.06 |
| FOODS_3 | kept | 12 | 0.63 | 0.84 | 0.97 | 1.56 | 1.87 |
| Short life | dropped | 15 | 0.76 | 0.95 | 1.29 | 1.86 | 2.49 |
| Short life | kept | 15 | 0.71 | 0.86 | 1.13 | 1.72 | 2.18 |
| Medium life | dropped | 15 | 0.82 | 0.97 | 1.20 | 1.64 | 2.15 |
| Medium life | kept | 15 | 0.75 | 0.94 | 1.15 | 1.62 | 2.15 |
| Not perishable | dropped | 20 | 0.69 | 0.82 | 1.23 | 1.64 | 2.28 |
| Not perishable | kept | 20 | 0.58 | 0.74 | 1.14 | 1.58 | 2.06 |
| Below 0.5 units a day | dropped | 11 | 0.93 | 1.08 | 1.26 | 2.11 | 2.97 |
| Below 0.5 units a day | kept | 11 | 0.71 | 0.93 | 1.01 | 1.70 | 2.17 |
| 0.5 to 1 units a day | dropped | 26 | 0.70 | 0.86 | 1.17 | 1.55 | 2.32 |
| 0.5 to 1 units a day | kept | 26 | 0.56 | 0.76 | 0.97 | 1.30 | 1.82 |
| 1 to 2 units a day | dropped | 34 | 0.67 | 0.86 | 1.34 | 1.77 | 2.60 |
| 1 to 2 units a day | kept | 34 | 0.65 | 0.83 | 1.32 | 1.72 | 2.39 |
| 2 to 4 units a day | dropped | 29 | 0.73 | 0.84 | 1.14 | 1.62 | 2.08 |
| 2 to 4 units a day | kept | 29 | 0.71 | 0.82 | 1.12 | 1.57 | 2.08 |
| 4 or more units a day | dropped | 13 | 0.74 | 0.95 | 1.27 | 1.69 | 2.04 |
| 4 or more units a day | kept | 13 | 0.74 | 0.93 | 1.26 | 1.67 | 2.04 |

**Beside the sizes that decisions assume.** About 75% to 90% of the item-stores have a plain size of 2 or less, the size that the runs before the fit assumed for every product (D-0273), and at most about 10% one of 0.5 or less, where D-0287 begins to call demand very erratic. D-0273's check and D-0287's count read the worlds themselves.

**How far the two fits differ.** c is the standard deviation of a day's demand over its mean, at list price in the middle of the dev window. The ratio is c with the suspect days kept divided by c with them dropped. The same ratio is given for the mean:

| Item-stores | Ratio of | Items | p10 | p25 | median | p75 | p90 |
|---|---|---|---|---|---|---|---|
| All | c | 50 | 1.00 | 1.00 | 1.02 | 1.05 | 1.08 |
| All | the mean | 50 | 0.88 | 0.95 | 0.98 | 1.00 | 1.00 |
| Perishable, under 2 units a day | c | 23 | 1.00 | 1.01 | 1.03 | 1.06 | 1.09 |
| Perishable, under 2 units a day | the mean | 23 | 0.86 | 0.91 | 0.97 | 0.99 | 1.00 |
| Perishable, 2 units a day or more | c | 20 | 1.00 | 1.00 | 1.01 | 1.02 | 1.02 |
| Perishable, 2 units a day or more | the mean | 20 | 0.98 | 0.98 | 0.99 | 1.00 | 1.00 |
| Not perishable | c | 20 | 1.00 | 1.00 | 1.02 | 1.06 | 1.10 |
| Not perishable | the mean | 20 | 0.86 | 0.92 | 0.97 | 0.99 | 1.00 |

**D-0445's trigger** was fixed before any recorded sale was read. It asks whether the perishable item-stores that sell less than 2 units a day and have a ratio of c of 1.10 or more are more than 25% of the perishable item-stores, or hold more than 10% of their expected sales value at list. The other two rows never fire it:

| Item-stores with a ratio of c of 1.10 or more | Share of item-stores | Share of expected sales value at list |
|---|---|---|
| Perishable, under 2 units a day | not shown | not shown |
| Perishable, 2 units a day or more | none | none |
| Not perishable | 10.0% | 5.3% |

**It does not fire.** The ratio of c has a median of 1.02 over all item-stores and of 1.03 over the perishable ones that sell less than 2 units a day. The two shares of those with a ratio of 1.10 or more are not shown, because one to four items are in them or outside them.

**How far a size can be trusted.** On five simulated sets with known sizes, the log of fitted over true, by what an item-store sells:

| Units a day | Item-stores | `k`: mean ± standard error | `k`: root mean square | Plain size: mean ± standard error | Plain size: root mean square | Plain size with suspect days kept: mean ± standard error | Plain size with suspect days kept: root mean square |
|---|---|---|---|---|---|---|---|
| 0 to 0.5 | 38 | +0.60 ± 0.20 | 1.28 | +0.23 ± 0.03 | 0.33 | +0.01 ± 0.03 | 0.18 |
| 0.5 to 1 | 113 | +0.13 ± 0.04 | 0.41 | +0.18 ± 0.02 | 0.23 | +0.01 ± 0.01 | 0.11 |
| 1 to 2 | 195 | +0.02 ± 0.01 | 0.17 | +0.04 ± 0.00 | 0.09 | -0.01 ± 0.01 | 0.08 |
| 2 to 4 | 170 | +0.00 ± 0.01 | 0.11 | +0.01 ± 0.00 | 0.06 | -0.02 ± 0.00 | 0.06 |
| 4 or more | 84 | +0.01 ± 0.01 | 0.08 | +0.01 ± 0.01 | 0.05 | -0.01 ± 0.01 | 0.05 |

In these sets slow sellers get sizes that are too large, mostly because suspect days are dropped. For them `k` alone says little, because it and the zero share make up for each other. The plain size is better known, so it is the one compared above. A standard error counts the stores of one item as one cluster. The five sets:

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
| 0 to 0.5 | 29 | +0.26 ± 0.02 | +0.02 ± 0.02 | 32 | +0.26 ± 0.02 | +0.00 ± 0.02 |
| 0.5 to 1 | 87 | +0.33 ± 0.02 | +0.01 ± 0.01 | 82 | +0.34 ± 0.01 | +0.00 ± 0.01 |
| 1 to 2 | 109 | +0.18 ± 0.01 | +0.00 ± 0.01 | 111 | +0.17 ± 0.01 | -0.02 ± 0.01 |
| 2 to 4 | 51 | +0.05 ± 0.01 | -0.01 ± 0.01 | 50 | +0.05 ± 0.01 | -0.02 ± 0.01 |
| 4 or more | 24 | +0.04 ± 0.01 | +0.03 ± 0.01 | 25 | +0.04 ± 0.01 | +0.01 ± 0.01 |

- Without a stockout, 275 of the 300 item-stores have a true plain size of 0.5 or less. The fit that drops suspect days finds 229, the one that keeps them 267.
- With 532 stockouts, 275 of the 300 item-stores have a true plain size of 0.5 or less. The fit that drops suspect days finds 233, the one that keeps them 273.

No parameter is set by any of these simulated sets.

## 8. Two signs that a ruling was wrong

D-0304 settled open points of the model before the fit, and it named two signs that would speak against it. If one is there, the lead hears of it at once, and prof-stats and prof-or see it before T2.6 writes a world. Nothing in the fit changes for it without a decision and a deviation.

**First sign.** Demand levels are drawn one by one, so their estimates should hardly move together. The largest mean correlation between the level estimates of two items, over a department's stores and windows:

| Department | Largest | The sign | There |
|---|---|---|---|
| FOODS_1 | 0.0095 | more than 0.1 | no |
| FOODS_2 | 0.0084 | more than 0.1 | no |
| FOODS_3 | 0.0143 | more than 0.1 | no |

**Second sign.** The fit has no cap on the lift from a price cut, and the simulator has one. The largest lift seen at 0.50 to 0.70 of the reference price:

| Items with at least 28 such days | Largest lift | The sign | There |
|---|---|---|---|
| 50 | 6.15 | 6 or more, beside the simulator's cap of 8 | **yes** |

If the second sign is there, it means that somebody looks, and nothing more. It is the largest of many noisy lifts, no evidence by itself and no reason to change the fit (D-0445).

## 9. The check on the worlds

The fit's own run cannot give what follows. It needs the train and dev worlds, which T2.6 writes from the fitted parameters. The report is then written again. G2 cannot pass before that (env_spec 5.2).

- the corners, SKUs whose best price in a world is the lowest or the highest allowed, and whether more than 10% of the `data` SKU-worlds are such; and the static gain over list
- the truncated masses, that is how much of the estimates' uncertainty the worlds leave out, with the third fixed sentence
- the signed estimates by shelf-life class
- how large the `s_i` and the loadings are, beside the values that D-0270 assumed
- the spread of the draws by department, beside `s_d`

## 10. Figures left out

A group of one to four items gives its number of items and nothing else, and what would let the rest be worked out goes with it (D-0329, D-0409). These places of the open records are closed:

| What | Asked for by | Places |
|---|---|---|
| the largest lift's days, units sold and units expected | env_spec 5.3, item 6 | `deep_discounts.0.50 to 0.70.the_largest` |
| how far the two fits differ, by D-0445's groups | no text | `ratio_of_c_1.10_or_more.perishable, under 2 units a day` |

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
| the fit | R-20261228-124619-500c8e | `analysis.calibration.fit` | 71433d37793ef198bc6236e316c0e3b39d05f176 |
| how large the fitted dispersions are | R-20261228-150724-11d495 | `analysis.fitted_dispersions` | 51a6dde8bc6ee1abef921a28dce9320b0c5258af |
| how far the standard errors can be trusted, on 200 simulated sets | R-20261228-122536-557ff5 | `tests.calibration.seldom_t24a` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-nb | R-20261228-121930-0868f9 | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-zinb | R-20261228-122040-1b68bc | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-changes | R-20261228-122224-b03d12 | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| the fit against known values, on the simulated set recovery-seldom | R-20261228-122345-c76fe4 | `analysis.calibration.recovery` | 35b515b0ab538fbfd25c4236d32b289ceeb0f658 |
| how far a fitted size can be trusted, on seven simulated sets | R-20261228-152357-25f477 | `tests.calibration.sizes_t24` | 4b3c7f32c43370ff3d3019fe058df51bd7cc300a |

Three more fits of simulated sales stand behind the trust in the sizes: R-20261228-124619-500c8e on full-size, R-20261228-151707-087ea0 on erratic, R-20261228-151843-07b830 on erratic-stockouts.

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
