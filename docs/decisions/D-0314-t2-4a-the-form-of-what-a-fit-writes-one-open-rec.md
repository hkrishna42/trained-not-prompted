# D-0314: T2.4a: the form of what a fit writes: one open record, and closed files for items and for test stores

- Date: 2026-12-27T23:17:40Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

storegym's loader reads the operating parameters' file. T2.6 needs the fitted values, T2.4's report needs records by item, the repository is public (event 701, D-0307 with events 2890 and 2914), and no number of a test store may be seen before its arms are frozen (V6 of D-0308).

## Options considered

(a) One parameter file with everything. (b) One file for the train and dev worlds and the chain-wide values, a second one for the test stores, and the open result.json for pooled numbers. (c) As (b), with another layout for simulated data.

## Decision

(b), the same for simulated and real sales, so that the tests cover the paths of the real run. Everything with a value of a single item or of a test store lies under the run's blobs/ folder. result.json and the log hold pooled numbers, and of the test stores' fit only that it passed. A group of fewer than five items gives its count and no value, for quantiles as well as for ends. Levels are given per item-store and window at the world's list price. level_se is the standard error of the log of expected demand. The k that worlds use stands beside k_hat. The second file names the first by its sha256, and both list the reads that were really made. No run ID stands in either file, so equal inputs give equal bytes. Error messages name the file, the store and the rule, and never an item or a value.

## Why

The seal on the test stores then rests on which file is opened and not on care while reading. A reviewer can compare two runs byte by byte. Counting the reads from the rows that were converted lets the split test fail; a list made from the plan could not.

## How we would know it was wrong

The generator needs a value that neither file holds, a number of an item or of a test store turns up in result.json or in a log, or two runs on the same inputs give different bytes.
