---
name: lab-calibration
description: How to calibrate the simulator's demand model from the public sales data without overclaiming. Covers censoring, zero inflation, price elasticity, holdouts and the parameters data cannot give. Use for calibration work and its review.
---

# Calibrating demand from the public data

The aim is a simulator whose demand has realistic shape, with an honest account of which parts are
measured and which are assumed. The aim is not to claim we recovered Walmart's true demand.

## The data

M5 is daily unit sales for one retailer's items across ten stores, with weekly prices and a calendar
of events and benefit-payment days. Expected shape, **to verify against the competition's guide, not
to trust from here**: 3,049 items in 10 stores (30,490 series), a little over 1,900 days, a calendar
file and a weekly price file. If what you download does not match the guide, stop.

Licence: read the terms at the source and quote them in `docs/data_licence_memo.md` (task T1.4).
Hari decides what we publish. Raw data is never committed.

## Choosing stores and SKUs

Fix the rule before looking at fits, and record it as a decision: for example, one store, the
top-N items by unit volume within stated departments, with a minimum number of non-zero days. Never
choose SKUs because the model fits them well.

## The model

A count model per SKU with a log link is the starting point:

```
log mean = item level + elasticity * log(price / reference price) + weekday + event + benefit day + trend
```

- Use a negative binomial (or justify another family) for overdispersion; test it.
- Pool elasticity within a department when an item's own price hardly varies. Report how much price
  variation each estimate rests on.
- **Censoring.** The data has sales, not demand, and no stock levels. A run of zeros may be a
  stockout or a delisting. Fit with and without the suspect days and report both; carry the
  difference into the parameter range.
- **Zero inflation.** Check whether a zero-inflated or hurdle form fits the slow sellers better.
- **Price is not randomised.** Promotions coincide with demand shocks. We do not claim a causal
  elasticity. We treat it as an uncertain parameter and vary it in the transfer study.

## Checking the fit

- Hold out the last weeks by time. No random splits.
- Report coverage of the 50% and 80% predictive intervals, a probability-integral-transform
  histogram, dispersion, and residual autocorrelation.
- Sanity: elasticities negative and of plausible size; weekday pattern sensible.
- Realism report (T2.10): simulated against held-out real data for the distribution of daily sales,
  the share of zero days, the weekday profile and the response to price changes.

## What the data cannot give

Margins, holding costs, spoilage rates, shelf lives, lead times, order fees and case packs are not in
M5. Each one is either cited from a verified source or labelled **assumption** with a range. The
table in `docs/calibration_report.md` has a column that says which. The paper repeats it.

## Outputs

Fitted parameters as a registered `derived` data file with its parents and script; the report with
generated figures only; the parameter ranges handed to the world generator and the transfer study.

## What the paper may say

"Demand is calibrated to public daily sales data from a large retailer" is accurate. "A simulator of
Walmart" or "validated against real store operations" is not.
