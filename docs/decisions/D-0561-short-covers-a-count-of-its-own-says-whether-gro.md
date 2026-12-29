# D-0561: Short covers: a count of its own says whether growth or a quiet month causes them, before D_cap (P39) is judged

- Date: 2026-12-29T14:38:02Z
- Actor: lead
- Session: S-0445
- Task: T2.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or's review of T2.6b (event 5112, major finding 1; count corrected in event 5113). D-0537 says the covers under 10 days come where demand in the window is about three times as high. The run shows only the ratio of the window's true mean to the DRAWN mean of the 28 prehistory days. That can be growth or season, or an unlucky quiet month. T2.8's runs 1 to 3 are going and run 4's program and expected outcome are fixed; none of its results has been seen.

## Options considered

(a) put the check into T2.8's replay before run 4, as prof-or suggests; (b) a small program of its own, run from main after run 4 and stated before anybody has seen run 4; (c) judge P39 without it

## Decision

(b). For every train SKU-world-seed (36 worlds, seeds 0 to 4) with a cover under 10 days, the ratio of window mean to drawn prehistory mean is split into growth g = true window mean over true prehistory mean, and luck h = true prehistory mean over drawn prehistory mean. Reported: the median of log g, of log h and of their sum, by shelf-life class and in total, groups under five items closed. Rule, fixed now: if the median share of log g in the sum is above one half, the text says 'mostly growth or season'; below one half, 'mostly the chance of 28 days'; at a sum of zero or below for more than a tenth of the cases it says that the split does not explain them. P39 is judged only with this and with run 4. Until then no text says that demand tripled, and D-0537's value of 64 stands: it does not rest on this reason.

## Why

The remedy hangs on the cause: growth speaks to D_cap, chance speaks to a capacity read from 28 days of draws (P03, L28). A program of its own leaves the pre-stated sanity ladder untouched while its runs go, and its cost is a few minutes.

## How we would know it was wrong

the short covers are set by a floor or by the opening position and not by the 21-day term, so that g times h is not what set them; the program counts these cases apart
