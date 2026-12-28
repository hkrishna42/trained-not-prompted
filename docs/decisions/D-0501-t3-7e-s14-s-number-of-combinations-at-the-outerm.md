# D-0501: T3.7e: S14's number of combinations at the outermost level of the shelf-life curve is held back where the class there has one to four different items

- Date: 2026-12-28T17:34:52Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 7.5 (S14) prints beside S4's shorter-life curve how many product-and-world combinations are in the class of erratic short-life products at the outermost level, <n_J> of <N>, against <n> without shift. The class is made by a dispersion that a world takes from the fit (env_spec 5.1). D-0497 and D-0498 keep every count of items inside a group of one to four closed where the group comes from the fit. Shorter lives only add to the class, so <n> is a count inside the class at the outermost level: how many of its combinations are in it already without a shift. The integrity-auditor ruled on it in event 4569, and on S10's counts of pairs and seeds, which stand. Nobody has opened a world file or a closed file of the fit to see how many items the class has, and no arm has a score.

## Options considered

(a) Print n and n_J always, as 7.5 has them. (b) Hold n_J back where the class at the outermost level, by the true life, has one to four different items over the test worlds, and print n always. (c) Hold n back in that case and print n_J. (d) Hold back both.

## Decision

(b), as event 4569 rules. The condition reads the number of different items alone, and never whether n_J differs from n. In that case the row of class_by_level at the outermost level has its curve, its level and the reason, there is no claim for it, and the sentence of 7.5 makes room for the auditor's words, which say 'can bring' and not 'bring', name n and N, and keep the warning that pto's curve may lie too low. The row without shift then says that it alone is open. The full number and the protocol's sentence stand in blobs/closed.json. From five items on, and for an empty class, both numbers stand. The levels in between stay in the closed file, as before. A departure from 7.5 is owed for n_J alone and only if the case occurs: a row in the table of deviations (T7.1a), beside those of D-0372 and D-0419. prof-stats has the last word on the wording in round 2, not on what is left out.

## Why

One of the two numbers has to go, and n belongs to C2.2's sentence, which 7.5 always prints and which matters more. Closing by whether the number rose would tell what is closed. The rule is written before the code is frozen and before anybody knows the number.

## How we would know it was wrong

Somebody works out a fitted value of one item from the open files on a constructed store, a world's dispersion turns out not to be taken from the fit, or two stores that differ in n_J alone have different open files while the class has one to four items.
