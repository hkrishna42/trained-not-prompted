# D-0480: T2.4: two counts of SKUs from the fit's closed files, asked for after the first read

- Date: 2026-12-28T15:48:28Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Written after the first read (fit R-20261228-151524-51529e). prof-advisor (event 4334) and the lead ask how many of the SKUs whose estimate lies outside the margin band, or has the wrong sign, have a precise estimate; prof-stats (event 4339, point 4) asks how many of the data SKUs are data in both fits, with suspect days dropped and kept. Known already: the source counts of both fits and the department responses. Neither new number is known. s_i stands by SKU in the fit's closed files only.

## Options considered

(a) Leave both questions open in the report. (b) Look into the closed files by hand and write the numbers into the text. (c) A small registered program that reads the closed files and writes numbers of SKUs only, run from main. (d) The same with more: quantiles of s_i by source, or a table of each source in one fit against each in the other.

## Decision

(c). analysis/source_counts.py reads blobs/parameters.json and blobs/estimates.json of the fit and writes three things: (1) by source in the fit that counts, how many SKUs have s_i of 0.5 or less, which is env_spec 5.2's own limit (s_max); (2) how many SKUs are data in that fit and in the one that keeps suspect days too; (3) the source counts of the fit that keeps the days, worked out again by the frozen rule from its estimates, which have to equal the open record's or the program stops, as have those of the fit that counts. No fitted value, no name and no count by class or department is written. The report prints them in a paragraph that is marked as added after the read. If most of the SKUs at the inelastic edge have s_i of 0.5 or less, the text says that the data did speak for them and that the assumed band overrides the estimate.

## Why

The fixed sentence says that the data did not identify the elasticity. That is too kind to us where an estimate is precise and lies outside the band, and only the count can say how often it is so. A program and not a look by hand, because no number enters the report without a run. Not (d): quantiles by source would close for the two small sources anyway, and a table of changes would give numbers of a few SKUs that nobody asked for. The numbers for the 2 and the 4 SKUs are numbers of items, which D-0329 and D-0409 let stand; the lead said so in the order for this count, and the integrity-auditor looks at the record before it goes into git.

## How we would know it was wrong

The program's own counts by source differ from the open record's, or the auditor finds that a number of the two small sources says more about an item than its source already does.
