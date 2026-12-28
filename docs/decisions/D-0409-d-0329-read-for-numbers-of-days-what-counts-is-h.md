# D-0409: D-0329 read for numbers of days: what counts is how many items have such a day; fit.py changes before it is frozen

- Date: 2026-12-28T10:46:45Z
- Actor: lead
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.10a's author found on 28 December (event 3912) that the open record of T2.4's fit can print a number of days that belongs to one item: published() in analysis/calibration/fit.py asks how many items a group has, not how many of them have a day of the kind that is counted. The integrity-auditor tried it on simulated sales and ruled (event 3917): not acceptable in three places, and two more were found. Both reviewers had passed the code this morning (events 3901 and 3906); the auditor's pass is not to be used for a freeze of that tree. No M5 value has been read, and nothing is frozen.

## Options considered

(a) Accept the numbers in writing: they are numbers of days, not units or prices, and no item is named. (b) Change the code now, before T2.10a's count and the freeze. The estimates stay the same, but T2.4a's runs from main have to be made again. (c) Leave the code and look at the record before it goes into git. A run's files are hashed and may not be edited, so if the case occurred, the whole open record would stay closed or the code would change after the sales were read.

## Decision

(b). A number of days, or a share of days, in an open file made from the recorded sales is closed if one to four items have such days, however many items the group has. The number of items that have them may stand, and none may stand as 0. fit.py changes in the five places of event 3917, in the auditor's words: days in lift_above_8; outside_span, suspect and suspect_share in days, with fitted, and the mean in price_variation's fitted_days_off_reference; days in dispersion_limits.holdout, always; lasting_share_at_level; the quantiles of a department of exactly five items. worldcheck.py is asked the same question in the same change, because it lies in the same folder. The closed record says for every number or share of days how many items have such days, for the look before the open file goes into git (holdout_checks.days, holdout_days of the candidates, share_off_reference by department). Where a closed number is one that env_spec asks for by class or by level, the record says so and why, and it gets a row in the deviations table (T7.1), as in D-0372. The same reading holds for T2.10a's report, which copies dispersion_limits.holdout, and for every later open file made from the recorded sales. T2.4a's runs from main are made again at the new tree; estimates, labels, scores and parameter files have to come out byte for byte as today. T2.10a's count waits for the new tree.

## Why

Hari's answer to Q-020 allows pooled ranges and no value of a single item, and a push to a public repository cannot be taken back. The repair is small, and before the freeze it costs an hour or two of runs. After the read it would be a deviation. A look by hand (c) finds the case but cannot repair it.

## How we would know it was wrong

A number of the open record of T2.4 equals one that a closed file holds for a single item, or can be worked out from other open numbers; or an estimate, label or parameter differs between today's runs and those of the new tree.
