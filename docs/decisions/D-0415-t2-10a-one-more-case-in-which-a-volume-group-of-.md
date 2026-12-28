# D-0415: T2.10a: one more case in which a volume group of the realism report withholds its look over all days: the days that fewer than five items lose to their price (adds to D-0410)

- Date: 2026-12-28T12:22:05Z
- Actor: stats-analyst
- Session: S-0445
- Task: T2.10a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0410 withholds the recorded numbers that rest on days of fewer than five items. On reading my own code once more I found a case that it leaves open. Of all days of the window (item-stores times 180 days) T2.4's open number of scored days lacks two kinds: days in long runs, and days that an item loses to its price, because it has none or it lies outside the span of the definitions' 1.4. If all five volume groups print their share of days in long runs, the first kind can be subtracted, and what remains is a number of days that may belong to a single item. On a simulated record it does. No recorded sale had been read, and the second count had not been started. The definitions' twelfth version (3f93e87), the expected outcomes (section 22, 97797da), the tests (4728197), the code (3262566, report.py alone). No comparison, statistic, verdict, limit, group, target or mark moves, and no file that the count is tied to.

## Options considered

(a) Where one to four items lose such days, withhold the look over all days in one group, chosen as in D-0410. (b) Accept the case, because the number comes out only to within the rounding of five shares. (c) Leave T2.4's number of scored days out of the report. (d) Print the shares of days in long runs with fewer digits. (e) Always withhold the look in one group, whoever loses days.

## Decision

(a). The row says why: the days that fewer than five items lose to their price could be worked out with this group's. If nobody loses such a day, or at least five items do, nothing more is withheld. The closed file says how many items lose days.

## Why

What then remains holds the days in long runs of that group too, and these rest on at least five of its ten items. (b) D-0409 asks how many items have such days and not how exactly their number comes out; the auditor's first finding (event 3808) was a rounded number too. (c) It would hide nothing: the number stands in T2.4's own open file, where D-0409 lets it stand. (d) Coarser digits leave many days of a single item readable (D-0410). (e) It would cost the report a look also where there is nothing to hide.

## How we would know it was wrong

From the open files of T2.4 and of the report somebody works out a number of days that fewer than five items account for; or the group that withholds its look for this reason is the one in which the two looks differ most, so that the report no longer shows a difference that a reader needs.
