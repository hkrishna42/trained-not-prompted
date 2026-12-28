# D-0439: T2.4: how D-0287's count is averaged, and what of it stays open if one to four SKUs are in the class

- Date: 2026-12-28T13:53:02Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0287 fixes the class (plain size 0.5 or less, book life 1 to 5 days) and the trigger (more than 5% of SKUs or more than 2% of expected sales value at list), averaged over the nominal train and dev worlds. It does not say how the average is taken, and it is older than D-0329. No world of the study exists yet.

## Options considered

Average: (a) each world's share, then the mean over the worlds; (b) one ratio over all worlds together. One to four SKUs in the class: (i) both shares are closed and the record says whether the trigger fires; (ii) that is closed too; (iii) everything is shown.

## Decision

(a) and (i). A SKU's value in a world is its list price times its expected demand at list over the 180 episode days, zero share applied. A SKU counts as in the class if it is so in any of the worlds, for the small-group rule only. The same holds if one to four SKUs are outside the class.

## Why

D-0287 says averaged over the worlds; (b) would weigh a world by its sales. A share with one to four items behind it is their value (D-0329, D-0409). The bare answer on a trigger is what worldcheck.py gives for the corners in the same case, and both reviewers of T2.4a passed that (events 4091, 4093). Without it D-0287 could not work.

## How we would know it was wrong

prof-or meant one ratio over all worlds, or the lead or the integrity-auditor rules that the answer on the trigger is itself a number of a small group.
