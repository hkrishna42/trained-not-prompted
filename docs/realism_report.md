# Realism report: where the simulator is unlike the recorded sales (T2.10)

Simulated demand was held against the recorded M5 sales of six stores over 180 days, in 21 comparisons whose rules and limits
were fixed before any recorded sale was fitted. 19 of them have a result. **In 4 the simulator is unlike the data, in 5 the days
do not settle it, and in 10 the difference is within the limit.** The four come first.

**Two more differences have no verdict, and the first is this report's largest in shares of days.** In four of the five volume groups
27.2 to 31.6 percent of the recorded days stand in long runs without a sale, and 1.0 to 2.9 percent of the simulated days (1.3; the
fifth group's numbers are withheld). It has no verdict because the data cannot say whether those were empty shelves, days without
demand or an item that was off sale. And the level of demand is off: over all days the simulator's mean lies above the recorded sales
in the same four groups. With the long runs left out it lies above them in groups 1, 4 and 5, about even in group 3 and below in
group 2 (1.2). No limit was set for the level beforehand, so it has no verdict either.

- **Run:** R-20261229-143456-038866. Unless another run is named, every number here is in its
  [table](../results/R-20261229-143456-038866/tables/exploratory_realism.csv) or its
  [result.json](../results/R-20261229-143456-038866/result.json). The
  [figure](../results/R-20261229-143456-038866/figures/exploratory_realism.pdf) shows the same rows.
  **Its panel (b) shows the zero days with the long runs left out,** where the two sides nearly meet in most groups. The gap of 1.3 is
  not in the figure. Whoever uses the figure elsewhere has to say so there.
- **The calibration report:** its version of R-20261229-172633-197003, cited by section.
- **The count:** R-20261228-121759-274aa8. It says how often such verdicts are right, on simulated sales whose truth is known. Its
  figures are quoted as the realism run printed them.
- **Exploratory:** the protocol's analysis plan does not list this report, and nothing of it goes into the abstract.
- **What is compared:** the *simulated demand* at the prices that the stores really charged, and the *recorded sales* of the 50 items
  at the six train and dev stores, from 2 November 2014 to 30 April 2015. The model behind the simulated side was fitted to earlier
  days only. But these same days also chose the model among 24, so they are not an untouched test.
- **Volume groups** are ten items each. Group 1 sells fastest, group 5 slowest.
- **No cause is shown here.** No run looked for one. Where this page names a possible cause, it says "possible".
- **No arm plays in this report.** What a difference could mean for the paper's results is reasoning and not a finding.

## 1. Unlike the data

### 1.1 Price: the sales of 39 items, taken together, moved far less with price than the simulator says

| Items | Recorded movement, as a factor of the simulator's | Interval | Limits | In the dev worlds (in-sample) |
|---|---|---|---|---|
| the 39 items set at the low edge | 0.232 | -0.184 to 0.648 | 0.693 to 1.442 | unlike too, below 1 (37 items) |

- **What it says.** A factor of 1 means that sales moved with the price as the simulator says, and 0 that they did not move with it at
  all. Here the whole interval lies below the lower limit. It holds 0, so on these days these items' sales do not rule out that they
  did not move with the price at all. 26 of the 39 items had a price move, and the number rests on them.
- **A known design choice made this likely.** The study assumes a band of profit margins, and that band allows only a certain range
  of price responses. For these items the sales gave a weaker response than the band allows, or one of the wrong sign, and the
  simulator uses the band's weakest response in its place (env_spec 5.2 and limitation L4). That was known before this look.
  Half of the 50 estimates or more are no stronger than -1.25, the median (calibration report, section 9). The band's weakest
  response is 2.22 for perishables and 2.86 for the others (env_spec 5.2). As arithmetic on these printed numbers, and not as a
  result: 1.25 / 2.22 = 0.56 and 1.25 / 2.86 = 0.44, both below the row's lower limit of 0.693. So for at least 25 of the 50
  items, held-out sales that moved just as the fit says would lie beyond the limit too. (These are the estimates of the later
  fit, which has 37 items at the low edge. The fit behind this row has 39.) The estimates are of single items, and the row is one
  factor for its items together. So this shows that such a row was to be expected, and not that the design made it.
- **What it does not test:** whether the fit's own price response held on these days. The count is no guide either. Its right
  simulator had a much smaller gap of this kind, about a quarter of the limit. It was called unlike in 0 of 200 sets of `edges`, the
  only kind that has such items, and showed a difference in 45 of 200.
- **The row leaves the long runs without a sale out.** They add nothing to the recorded sales, and the simulator's expected
  sales leave their days out too. In the fit much hangs on that: the response of the two larger departments goes from -1.99
  to 0.00 (FOODS_1) and from -1.44 to -0.30 (FOODS_3) when such days are kept (calibration report, section 6.1). This row has a free
  level for each item and store, and that takes up most of what leaving the days out changes (definitions, 2.4). What keeping
  them would do to this row has not been worked out.
- **Other possible causes:** few price moves; prices that were not set at random; and shelves that were empty in cheap weeks,
  which would lower the factor. The last can only mean outages too short for the rule on long runs. This is an association and
  not an effect of price.
- **What it could mean for the results: two parts with a sign, and a sum without one.** Take the margins as the simulator's books have
  them, hold them fixed, and let there be enough stock. If real sales answer prices more weakly than the simulator:
  - *a price cut is worth too much* in the simulator, because it brings more extra units there than it would in the store;
  - *a price rise is worth too little,* because it loses more units there than it would in the store. For these items the cost
    is set so that list price is the best fixed price in the simulator, leaving spoilage and fees aside (env_spec 5.2, step 3).
    So an arm can find hardly any gain from a lasting rise there, although the store might have one. A step up to 1.10 of list
    is among the allowed prices in FOODS_1 and FOODS_3 (calibration report, section 6.5).

  Which of the two weighs more is not known, and no run has weighed them. So this row does **not** say which way the results on
  H1 (trained policies beat prompted language models) and H2 (they beat the tuned classical arms) lean. The first part alone
  would favour an arm that earns by cutting prices. If the margins moved with the response, it would be another store, and no
  sign is known for that either (D-0160).
- **What stays of the caution.** Under the same assumptions, any lead that an arm earns by cutting prices on the items set at the low edge
  is too large in money in the simulator, whichever arm it is, our trained policies included. By protocol 8.6 the paper prints the mean price relative to
  list, for the trained policies and the tuned heuristic, with the normal and with the weakest price response, and the share of days
  priced above list at each level. That helps to see which way an arm priced.
- **This page takes a caution back, and it does so after the row's result was known.** Texts in force still say it the old way: that the
  too strong response raises the value of active pricing, and that this leans in the direction of H1 and H2 if the arms that price
  most are the trained policies (env_spec 5.2 and L4). Protocol 11.2 too says that it favours the arms that price most. By the
  argument above that is true of price cuts and false of price rises. D-0580 drafts the correction for env_spec and the protocol. It is
  a draft, and Hari has not approved it yet. The calibration report quotes the old words in its sections 5 and 6.1; since its run of
  29 December 2026 a remark beside each says that no net lean follows.
- **The protocol's check does not reach it.** The runs with a weaker price response go down to one third, 0.333 (protocol 8.1).
  The estimate of 0.232 lies beyond that, and the interval reaches down to -0.184. Protocol 8.6 says itself that these levels do
  not cover all that the sales may say. They and the split by the source of the elasticity are a partial check.

### 1.2 Daily sales: in three of five groups, too many units on a day with a sale

| Volume group | Days with a sale that sold | Recorded | Simulated | Difference | Interval | Limit | In the dev worlds (in-sample) |
|---|---|---|---|---|---|---|---|
| 1 | at most 10 units | 0.803 | 0.749 | -0.054 | -0.075 to -0.032 | 0.050 | -0.031, no flag |
| 4 | at most 1 unit | 0.530 | 0.465 | -0.065 | -0.088 to -0.042 | 0.050 | -0.046, no flag |
| 5 | at most 2 units | 0.847 | 0.786 | -0.061 | -0.081 to -0.041 | 0.050 | -0.042, no flag |

- **Group 1, the fastest sellers.** The simulator has too few days with 10 units or fewer, so too many big days. The weeks
  behind this row hang together (0.488, section 6), so its interval is probably too short. One or two big sellers could make
  this difference: groups count items and not their weight, so the page cannot tell a fault of the whole group from one item's.
- **Group 4.** The simulator has too few days that sell a single unit.
- **Group 5, the slowest sellers.** The simulator has too few days with one or two units.
- **How sure this is.** In all three rows the interval leaves out "no difference", but its nearer end lies inside the limit. So a
  difference is there, by these intervals, and its size could be a little below the limit. In the count a right simulator was called
  unlike in 0 of 200 sets in each of these rows, in each of the three kinds of simulated sales. It showed a difference in 11, 16 and 17
  of 200 sets in group 1 (`nb`, `zinb`, `edges`), 15, 17 and 13 in group 4, and 19, 11 and 20 in group 5. These rates do not describe
  group 1's row, because its weeks hang together.
- **It may be one fault.** The three rows look for the same thing in different items.
- **Possible causes.** The fit leaves out long runs without a sale, and some of those may be genuine; on simulated sales this
  raised the expected demand (calibration report, section 5). Or these items sold less in the held-out days than before. Or the
  model's spread of daily counts is wrong. No run tells these apart.
- **What it could mean for the results.** All arms meet the same demand, and it asks for more units than the recorded sales did
  in these groups. Which arm gains by that is not known.

**The level of demand, without a verdict.** Mean units a day of an item in a store, with the long runs left out on both sides:

| Volume group | Recorded | Simulated |
|---|---|---|
| 1 | 6.48 | 8.32 |
| 2 | 3.80 | 3.45 |
| 3 | 1.58 | 1.59 |
| 4 | 1.05 | 1.25 |
| 5 | 0.67 | 0.80 |

No limit was set for it beforehand, so nothing here is called unlike or within a limit. That is a gap in the rules and not a sign that
the level is right. To set the size against something: the first step up in the study's runs with shifted demand is +0.260, that is 26
percent more (protocol 8.1).

### 1.3 A large gap that has no verdict: long runs without a sale

The recorded sales are full of long runs of days on which an item sold nothing in a store. The simulator makes almost none.

| Volume group | Recorded days in long runs | Simulated | Zero days over all days, simulated less recorded | Interval |
|---|---|---|---|---|
| 1 | withheld | withheld | withheld | withheld |
| 2 | 28.1 percent | 1.0 percent | -0.208 | -0.233 to -0.182 |
| 3 | 27.2 percent | 2.4 percent | -0.160 | -0.174 to -0.147 |
| 4 | 31.6 percent | 2.2 percent | -0.206 | -0.224 to -0.188 |
| 5 | 30.0 percent | 2.9 percent | -0.122 | -0.151 to -0.093 |

- **Why it has no verdict.** M5 has no stock levels, and the data cannot separate three readings. *The shelf was empty:* then
  the simulator is right to leave these days out, since it shows demand and not sales. *Nobody wanted the item:* then it has far
  too few such days. *The item was not carried* in that store for a while, although its price record went on: then the recorded
  store had breaks that the simulated one never has. The rules fixed beforehand therefore count only too *many* zero days over
  all days against it.
- **What helps to weigh them.** These are long-lived items with a price record in every week (calibration
  report, section 2), and a long run is at least seven days. In the lab's own simulated sets without any empty shelf, the rule flagged
  12.0 percent of the days where demand was very erratic, and 1.1 to 1.6 percent in three calmer sets. All of those days were genuine
  (calibration report, section 5).
- **It is unlikely that empty shelves alone explain these runs.** Shelf audits put the share of consumer-goods items missing at any
  one moment at about 8 percent (Gruen and Corsten 2007, *A Comprehensive Guide to Retail Out-of-Stock Reduction in the Fast-Moving
  Consumer Goods Industry*, p. 13, an industry report funded by Procter & Gamble that restates their 2002 study;
  `gruen2007outofstock`). Averaged over a period, that is the share of time in which items are missing, and it can be held against
  the table above. If every long run were an empty shelf, the items would have been missing on at least 27.2 to 31.6 percent of days,
  by group. That is more than three times the audits' rate. The audits' share holds gaps of a few hours too, while the table counts
  only whole days in runs of a week or more. That makes the bound stronger. And the empty shelf is the one reading under which the
  simulator is right.
- **The limits of that comparison.** The audits were made in other chains and in other years. Which items they covered, and whether those
  were mostly fast sellers, is not known: the lab's record of the source does not say. The figure is second-hand. So this is a bound and no
  verdict. It does not tell how many of the runs were empty shelves, and stores with far emptier shelves than the audited ones would
  fit it too. The same report has figures on how long gaps last. They are not used, because on the longer gaps its text and its own
  figure disagree. We found no verified figure for gaps of a week or more that fits a general-merchandise chain's food
  departments.
- **Whether many items or a few make these runs** is not answered here. The question goes to T2.4d, which describes the recorded runs.
- **So the verdicts on this page speak of the days that are left** once the long runs are taken out. The one exception is the check
  for too many zero days just named.
- Group 1's numbers are withheld, because with them the days that fewer than five items lose to their price could be worked out.
- **The level over all days, without a verdict.** Mean units a day, recorded and simulated: 2.73 and 3.41 in group 2, 1.15 and 1.55 in
  group 3, 0.72 and 1.22 in group 4, and 0.47 and 0.78 in group 5. Here the long runs count as days without a sale. If they were empty
  shelves, demand *should* lie above sales, and nobody can say by how much.
- **What it could mean for the results.** If many of these were days without demand, the simulated store lacks the long lulls in
  which stock waits and spoils, and may be easier than a real one. Which arm would gain by that is not known.

## 2. Not settled

Four rows are shown. The fifth is one of the two price rows that are not printed (section 5). In all four a difference is there, and
whether it passes the limit is open. **This page draws no conclusion from "not settled".** The last two columns give what the count
found, for its three kinds of simulated sales (`nb`, `zinb`, `edges`; section 6).

| Row | Recorded | Simulated | Difference | Interval | Limit | A right simulator was not settled in | One wrong by exactly the limit was not settled in |
|---|---|---|---|---|---|---|---|
| zero days, group 4 | 0.459 | 0.411 | -0.048 | -0.065 to -0.031 | 0.050 | 0, 0, 0 of 200 | too many zero days: 104, 78, 108 of 200; too few: 35, 9, 40 of 200 |
| weekdays, FOODS_1 (16 items) | 1.007 | 1.092 | 0.085, Sunday | 0.004 to 0.166 | 0.100 | 60, 143, 57 of 200 | 86, 84, 88 of 200 |
| weekdays, FOODS_3 (30 items) | 1.305 | 1.208 | -0.097, Sunday | -0.175 to -0.019 | 0.100 | 79, 167, 81 of 200 | 76, 96, 84 of 200 |
| high days, group 3 | 0.046 | 0.034 | -0.012 | -0.020 to -0.004 | 0.017 | 0, 0, 0 of 200 | 79, 85, 75 of 200 |

- **How to read the two rates.** For high days they lie far apart, and so they do for *too many* zero days. The row of group 4
  shows too *few*, and in that direction a simulator wrong by exactly the limit was seldom "not settled", because it was called
  unlike in 164, 191 and 158 of 200 sets. For weekdays the two rates lie close together, so there the verdict tells little
  between a right simulator and a wrong one. The count's days are independent. If the recorded weeks hang together, a right
  simulator gets this verdict more often, by an amount that nobody knows.
- **How often a right simulator shows a difference** in these rows (`nb`, `zinb`, `edges`): 11, 9 and 7 of 200 sets for FOODS_1,
  6, 5 and 10 for FOODS_3, and 24, 24 and 26 for high days in group 3. Zero days in group 4 follow next.
- **Zero days, group 4: too few in the simulator.** In the count, right simulators had too few here as well, once they were
  fitted. They were off by 0.15, 0.37 and 0.13 limits (medians for `nb`, `zinb`, `edges`) and showed a difference in 54, 102 and
  48 of 200 sets. One with too many zero days, by exactly the limit, was called within the limit in 70, 109 and 57 of 200, since
  the two errors can cancel. So the way of fitting is a possible cause. Which arm gains by such a fault is not known.
- **Weekdays.** In FOODS_1 the simulator sells too much on Sundays, in FOODS_3 too little. The two go in opposite directions, so one
  pattern for all items would have hidden it. What it means for an arm that orders ahead of the weekend is not known.
- **High days, group 3: the simulator's tail is too light.** Days of unusually high demand are rarer than in the sales. That makes the
  store easier for every arm. Whether it helps one arm more than another is not known.

## 3. The five comparisons in a sentence each

1. **Daily sales:** in groups 1, 4 and 5 the simulator is unlike the data, with too many units on days with a sale; in groups 2
   and 3 a difference is there and smaller than the limit.
2. **Zero days:** outside long runs without a sale, the simulator's share of zero days is within the limit in groups 1, 2, 3 and
   5 and not settled in group 4; in groups 4 and 5 a difference is there, too few zero days; and the long runs themselves are
   nearly missing from it (1.3).
3. **Weekday pattern:** in both departments that have a result, Sunday is off, too high in FOODS_1 and too low in FOODS_3, and
   whether that passes the limit is not settled.
4. **Price response:** for the 39 items set at the low edge the simulator is unlike the data, because their sales moved far less
   with the price than it says, as the way their response is set made likely; the other two groups of items are too small to
   print.
5. **High days:** the simulator has too few of them in group 3, where it is not settled, and in group 2, within the limit; it
   has too many in group 4, within the limit; and in groups 1 and 5, within the limit too, no difference is shown.

## 4. Within the limit

"Within the limit" does not mean "like the data". Several of these rows rest on the same counts of the same items, so they are not
separate confirmations.

| Row | Recorded | Simulated | Difference | Interval | Limit | Is a difference there? |
|---|---|---|---|---|---|---|
| daily sales, group 2, at most 9 units | 0.884 | 0.911 | 0.027 | 0.011 to 0.043 | 0.050 | yes (12, 14, 12) |
| daily sales, group 3, at most 1 unit | 0.426 | 0.407 | -0.020 | -0.038 to -0.002 | 0.050 | yes (9, 19, 13) |
| zero days, group 1 | 0.108 | 0.111 | 0.004 | -0.007 to 0.014 | 0.027 | not shown |
| zero days, group 2 | 0.223 | 0.226 | 0.003 | -0.013 to 0.019 | 0.050 | not shown |
| zero days, group 3 | 0.351 | 0.352 | 0.0003 | -0.015 to 0.016 | 0.050 | not shown |
| zero days, group 5 | 0.606 | 0.590 | -0.016 | -0.025 to -0.007 | 0.050 | yes (160, 178, 152) |
| high days, group 1 | 0.038 | 0.042 | 0.004 | -0.002 to 0.009 | 0.021 | not shown |
| high days, group 2 | 0.045 | 0.038 | -0.006 | -0.012 to -0.001 | 0.019 | yes, tail too light (23, 23, 25) |
| high days, group 4 | 0.027 | 0.032 | 0.005 | 0.00003 to 0.011 | 0.016 | yes, tail too heavy (17, 19, 20) |
| high days, group 5 | 0.028 | 0.030 | 0.002 | -0.002 to 0.006 | 0.015 | not shown |

- **In brackets:** in how many of 200 sets a right simulator showed a difference in that row of the count (`nb`, `zinb`, `edges`).
- **Four of these ten rows have weeks that hang together:** zero days in groups 1, 2 and 5, and high days in group 4. "Within the
  limit" is less sure there than it looks, and the count's rates do not describe them. A row on zero days has two intervals, the one
  shown here and the one over all days (1.3), and each has a link of its own. The run prints the larger of the two, unless that
  one is withheld, and does not say whose it is.
  - *High days, group 4:* 0.467. The row has one interval, so the link belongs to it.
  - *Zero days, group 1:* 0.151 belongs to the interval shown, and chance alone can give as much. The number for the look over all days is
    withheld, and it is the one above the line of about 0.4.
  - *Zero days, groups 2 and 5:* 0.664 and 0.872. The open files do not say which interval they belong to.
- **What the links could change, by a rough rule.** An interval's margin is widened by the root of (1 + r) / (1 - r), where r is its link.
  This is arithmetic from [prof-or's first review](reviews/task-T2.10__prof-or__r1.md) and no run; T2.10b is to count it.
  - *High days, group 4:* the row stays within the limit, and the words "a difference is there" would go.
  - *Zero days, group 5:* **if** this link belongs to the interval shown, the row would stand at its limit, and "a difference is there"
    would go. If it belongs to the look over all days, it is that interval (-0.151 to -0.093) that is probably too short. There only too
    *many* zero days count against the simulator, so this link does not touch the verdict. But the link of the interval shown is then
    not printed, and it can be anything up to 0.872. A link well below that would be enough for "a difference is there" to go, and one
    close to it would put the row at its limit in this case too. Nothing more can be said of this row.
  - *Zero days, group 2:* the row stays within the limit in both cases.
  - No "unlike" in daily sales would go.
- **Zero days, groups 3 and 5: the way of fitting can hide a fault.** In the count a right simulator had too few zero days once it was
  fitted, by 0.38, 0.63 and 0.38 limits in group 5 (`nb`, `zinb`, `edges`) and by 0.25 in group 3 of `zinb`. A simulator with too many
  zero days, by exactly the limit, was called within the limit in 181, 191 and 180 of 200 sets in group 5, and in 33 of 200
  in group 3 of `zinb`. In group 5 a right simulator showed a difference in 160, 178 and 152 of 200 sets.
- **High days, group 5: a tail too light by exactly the limit often passes.** After the fit it was called within the limit in
  42, 26 and 35 of 200 sets. The realism run gives no cause for these: the fit's own error is there smaller than a tenth of the
  limit, as the median over the sets. *Added after the count:* that does not clear the fit. From set to set, such passes follow
  the fit's own error. With the 200 sets of each kind put in order by that error and cut into quarters, beginning where it goes
  furthest against the fault, the passes are 18, 17, 7 and 0 of 50 in `nb`, 15, 7, 4 and 0 in `zinb`, and 16, 9, 10 and 0 in
  `edges` (R-20261229-160845-397ad6, exploratory; prof-stats had recounted this before the program was written). A tail too
  light by twice the limit could be tested in `zinb` only, where it was found in 170 of 170 sets.
- **Too light and too heavy tails.** A light tail makes the store easier for every arm, a heavy one harder. No test planted a
  heavy tail, so nothing says how often one would be found.
- **The level of demand** has no limit and no verdict. It stands in 1.2 and 1.3.

## 5. What was not compared, and what has no result

- **The test stores.** Nobody has looked whether the simulator is like them.
- **The study's own worlds, but for one look.** The dev worlds were held against the same days, but their fit had seen those
  days. That side can be called unlike the data and never like them. It was unlike in 1 row, the price row of 1.1. The other 18
  with a result have no flag. The train worlds were not compared.
- **FOODS_2,** with 4 items, has no weekday result. A row needs at least five.
- **Two price rows are not printed,** because fewer than ten items stand behind them: the 6 items whose price response was drawn
  from the data and the 5 set at the high edge. One of the two has no result. Neither is unlike the data. The counts at the top
  include them.
- **May to October,** event days by themselves, single stores, shelf-life classes, shocks that a store's items share, and any memory of
  past prices. A fault there can stay unseen. The definitions list what each choice hides.
- **Days at prices far from the list price** of the study's worlds (outside 0.50 to 1.20 of it). That takes days from fewer than ten
  items, and with those days no row would have another verdict.

## 6. How to read the numbers

- **Difference** is always simulated less recorded. *Daily sales:* the share of days with a sale that sold at most so many
  units, at the number of units where the two sides lie farthest apart. *Zero days:* the share of days without a sale.
  *Weekdays:* a weekday's mean sales over the average of the seven, at the weekday that is farthest off. *High days:* the share
  of days above a count that simulated demand exceeds on at most one day in twenty.
- **The intervals** are 95% intervals. They come from drawing the weeks of the window again and again, for prices also the items, where
  the wider one counts. Except for the price, they speak for these items in weeks like these, and not for other items.
- **The verdicts.** *Unlike:* the difference is beyond the limit, and the interval leaves out "no difference". *Within the
  limit:* the whole interval lies inside the limit; for daily sales and weekdays each number of units and each weekday is judged
  with a margin of its own. *Not settled:* everything else.
- **The limits are judgements,** made before any data were seen. *Daily sales:* 0.05, one selling day in twenty. *Zero days:* a
  quarter of the data's rarer kind of day, zero or selling, but at least 1 and at most 5 points. *Weekdays:* 0.10, a tenth of an
  average day. *Price:* 0.693 and 1.442, the ends between which the study draws its price responses. *High days:* half of the
  simulated share. No verdict is adjusted for the number of comparisons.
- **Rounding.** Verdicts go by all digits, and a limit is printed rounded, so a printed number just inside a printed limit can lie
  outside the real one. No row of this report is of that kind: in every printed row the printed numbers give the printed verdict.
- **Long runs without a sale** are left out on each side by one rule, as suspected empty shelves: at least seven days, and
  longer for slow sellers (env_spec 5.3).
- **What the intervals leave out:** the fit's own error, and links between neighbouring weeks. Each row but the price's has a
  number for such links. By chance alone it mostly stays within about 0.4. It is above that in 5 of the 17 rows that have one.
  A row on zero days has two links and goes by the larger (section 4).
  Five is more than a quarter, the line set beforehand, so another count is due, on simulated sales whose weeks hang together
  (D-0374). **It has not been made.**
- **How often the verdicts are right.** The count had 200 sets of each of three kinds of simulated sales: `nb`, without empty
  shelves; `zinb`, with extra zero days and empty shelves; and `edges`, with price responses outside the assumed bands. A right
  simulator, fitted as here, was called unlike in some row in 2, 6 and 1 of 200 sets. One wrong by twice the limit was called
  unlike in 200 of 200 sets in every row where that could be tested in all sets.
- **On recorded sales these rates may lie elsewhere.** The count's days are independent and its fit was given the true form of
  the model. If sales hang together, a right simulator is called unlike more often and a wrong one is found less often. Because
  the model was chosen on these days, both are called unlike less often. How large this is, nobody knows.
- **Two rules were changed in the simulator's favour,** before the count and before the recorded sales were first fitted: the
  rule behind "within the limit" for daily sales and weekdays, and the days at prices far from the list price (section 5).

**What the fit had already shown on these days** (calibration report, section 4), and what it leaves out:

- **It speaks of 39,715 of the 54,000 days.** The other 14,285 were left out, at least about 88% of them as suspected empty
  shelves, which the rule picks by their own missing sales. **So none of this says how well the model does on the long runs of
  1.3.**
- **Coverage.** The model's 50% and 80% intervals covered 49.6% and 79.3%, where a count that falls on the end of an interval is
  shared out. That is not the share of days inside an interval: the whole-number intervals held 72.6% and 91.3% of the days,
  where a right model would hold 72.6% and 91.4%.
- **What coverage does not show.** On these days sales were on average lower than the model predicted, and more spread out. "On average
  lower" is measured in each day's own spread: the error of each day is divided by the spread that the model expects for it, and then
  the mean is taken. It is not a mean in units, and in group 2 the recorded mean lies above the simulated one. The first half fits
  1.2, for groups 1, 4 and 5. For the second half 1.2 is no support.
- **Days hang together.** The model's errors 1, 7 and 28 days apart go together (+0.118, +0.068 and +0.039).

This is the same evidence seen from another side, and not a further confirmation.

## 7. Where it comes from

- **The one look.** D-0558 allowed one run, of the frozen program and nothing else. It is R-20261229-143456-038866, from commit
  43beb4913d4acd159a814f5457f20a14b83b80ec, and it ended without an error. The integrity-auditor looked before and after it
  (events 5107, 5108 and 5122).
- **The program and its definitions** are frozen as `realism`, version 1, tree
  `3e8b7e078c46f4f8379cbaabd5ad1e2c59d5ad2e373f636c939f959acb82f2c4`. The definitions are in
  [T2.10a-definitions.md](review_responses/T2.10a-definitions.md), last changed in commit
  d62c280a8987aea61d768b43f2dace750d3ae26b, before the first fit of the recorded sales, R-20261228-151524-51529e.
- **Written without the sales.** Their author opened no file of M5's sales or prices while the definitions and the program were made
  ([T2.10a-round2.md](review_responses/T2.10a-round2.md)). This page was written from the run's open files.
- **The count** left the option `--config` out of its command, so the ledger names no settings file for it. The program reads
  that file from its own folder all the same and writes its hash into its result (event 4048). An earlier count,
  R-20261228-094231-6176fa, stopped on an error of its program before its first fit and has no rate.
- **Nothing in the simulator is changed because of this report.** A change after this look would need a decision that says so.
- **What is frozen and what is not.** Frozen are the protocol with env_spec, the programs that fit the model and write the worlds, this
  report's program, and the worlds. The simulator's own code, `src/storegym`, is **not** frozen yet: that comes with T2.12. Until then
  D-0429 holds by their hashes the files of it that the fit and the worlds rest on. A change to one of them needs a decision first,
  and if it alters the fit or a world, a review. The attack on the simulator (T2.9) may still change what stock left at the end is
  worth. No comparison on this page sees that.
