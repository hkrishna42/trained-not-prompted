# D-0411: T2.4a: the open record of the fit gives no number of days but the scored holdout's, and a share of days stands in a table about the items that have such days

- Date: 2026-12-28T11:47:36Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Event 3917 names five places in the open record of T2.4's fit where a number or a share of days can belong to one to four items. D-0409 makes that reading of D-0329 the rule, for worldcheck.py's record too. While I looked for what brings a closed number back, I found more ways on the same tables. (F1) All possible days of a class less its listed days are the days before an item was first listed. (F2) A share with all its digits is a fraction that gives both numbers of days back. (F3) Quantiles of the price variation over all items of a department give the numbers of the few items whose price ever moved, and with five of six moved they give all five. (F4, F5) The lasting share at a level can rest on one to four items with a lasting day, or with another one, however many items have a day there. (F6) The numbers of items that moved, by department, give a small department's number by subtraction. worldcheck.py's record has no number of days, but its corners and gains over list can belong to one to four SKUs, the zeros of the floored loadings hide how few the others are, and the truncated masses with five quantiles and both ends can be worked out one by one for up to seven SKUs.

## Options considered

(a) A rule for each of the five places; the exact numbers stay in the open record wherever five or more items have such days. (b) One rule: days of one kind are a table about the items that have such a day, so the rule that the code already has for tables of one to four items closes them; the open record gives the share with three decimals and no number of days but that of the scored holdout. (c) The code stays, and a look at the file decides whether it goes into git.

## Decision

(b). The kinds are: suspect, set aside for their price, lasting and other changes of price, and at each allowed level the lasting share, which is closed if one to four items have a day there, a lasting one or another one. The price variation is about the items whose price moved, has no mean, and for exactly five gives the median alone. The days in lift_above_8 and in dispersion_limits.holdout are gone. days.items_with_an_unscored_holdout_day says how many items stand behind holdout_checks.days and the candidates' holdout_days, for the look before the file goes into git. The report on the test stores in their closed file has the same form, with all its numbers. worldcheck.py: corners and gains say how many SKUs have one and are closed for one to four; too_many_corners still answers the 10 per cent test; the loadings are those above 0, beside the number floored there; the truncated masses give mean, smallest and largest, which is what the fixed sentence of env_spec 5.2 prints.

## Why

(a) does not stop F1 and F2: two exact numbers of days, or one exact share, give a third. No text asks for a number of days in the open record. env_spec 5.1, 5.3 and 6 ask for shares by class, by department and by level, and for days by item, which skus.json has. (c) was ruled out by event 3917: a run's files are hashed, so one such number would keep the whole record with its scores out of git. With (b) one mechanism, tested since round 2, closes every place, and a closed table says why and where its numbers are. The estimates have not moved: on the four recovery sets R-20261228-114007-02b67d, R-20261228-114057-fa4e33, R-20261228-114158-cf904e and R-20261228-114242-f83844 have the same bytes as main's runs of the same day in estimates.json, weak_estimates.json and skus.json, and the same parameter files but for the path of the data and, in the test stores' file, report.days.

## How we would know it was wrong

A number of days of one to four items can still be worked out from T2.4's open files; or a reader needs a number of days that the open record no longer gives; or an estimate, label, score or parameter differs between main's runs of 28 December 2026 and those at the new tree.
