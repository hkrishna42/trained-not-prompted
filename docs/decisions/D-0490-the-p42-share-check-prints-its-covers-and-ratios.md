# D-0490: The P42 share check prints its covers and ratios no more finely than the comparison needs

- Date: 2026-12-28T16:14:21Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.5a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The check has run once on the fit to recorded sales (R-20261228-151901-1a9cca). Its record is not in git. By D-0307 and the lead's rule of event 4340 an open record gives no figure that could stand for one item's own sales. The figures at issue are the medians and quartiles of the days of cover by class, and two ratios of halves. They serve a comparison with two published sources.

## Options considered

(a) Round to whole days. (b) Round to a number of significant digits. (c) Print the nearest of a short list of numbers of days, chosen so that many totals of units fit every number that can be printed. (d) Leave the covers out.

## Decision

(c): 1 to 10, 15, 20, 25, 30, 40, 60 and 100 days, the smaller one halfway between two, and 100 for everything longer. The two ratios get two decimals, as the source's have. At least 100 totals must fit each figure, in each class, for whoever has the open record of the fit and our public rules; a test counts them. The fewest are 195.

## Why

Whole days, or two significant digits, are fine for a short cover and too fine for a long one. The list keeps steps that are small where the source's median of 7.68 days lies. Leaving the covers out would drop a comparison that protocol 10.10 asks for. The program changes after the sales were read, and only the form of these figures changes: the 20% rule reads exact numbers, and it, its answer, the four cells, the numbers of SKUs and the case packs stay as they were.

## How we would know it was wrong

The integrity-auditor finds a figure in the new record that few totals fit, or the new run gives another answer to the 20% rule or other cells than the first.
