# D-0451: T2.4: the calibration report says how far a fitted dispersion size can be trusted, from five simulated sets, and reads the plain size against the sizes that decisions assume

- Date: 2026-12-28T14:39:11Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0273 assumes a dispersion size of 2 for every product, and D-0287 calls demand very erratic from a size of 0.5 down. The report sets the fitted sizes beside both. The first trial of analysis/fitted_dispersions.py (R-20261228-135532-402264, simulated sales) gave a 90% quantile of k outside the range accepted beforehand, because the fit's own error in k is larger than that range allowed. No recorded sale has been read.

## Options considered

How far a size can be trusted: (a) leave it out; (b) say it in words without a figure; (c) a small registered program over the four recoveries and the full-size simulated set, whose true sizes are known, and a table from it in the report. Which size is compared under the zero-inflated form: (d) k, as the worlds carry it; (e) the plain size, that of the negative binomial with the same mean and variance.

## Decision

(c) and (e). tests/calibration/sizes_t24.py gives the mean and the root mean square of ln(fitted / true) by expected units a day, for k and for the plain size, with suspect days dropped and kept. The report prints the table of the family that the fit selected, and says of these sets only that slow sellers get sizes that are too large. Both k and the plain size are printed; the comparison with 2 and 0.5 uses the plain size, or k under the negative binomial, where the two are the same.

## Why

On the simulated sets the root mean square error of ln k for item-stores below 0.5 units a day is 1.28 under the zero-inflated form, and that of the plain size 0.33 (R-20261228-140040-d9913d): k and the zero share make up for each other. So k alone would say little there, and a report that gives quantiles without this would claim more than the fit can. D-0287 itself is written in the plain size. The limits between the five rows were chosen after a first, unregistered look at three of the five sets, which the page says.

## How we would know it was wrong

The recorded item-stores lie where the five sets have few: many plain sizes of 0.5 or below, or stockouts together with slow sales. D-0445, point 8, asks for a set of that kind and for standard errors before the report is reviewed. The run has to be made again from main before the report on recorded sales cites it.
