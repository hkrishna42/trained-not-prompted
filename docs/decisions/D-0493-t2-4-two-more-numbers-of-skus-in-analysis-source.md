# D-0493: T2.4: two more numbers of SKUs in analysis/source_counts.py, those at the inelastic edge that rest on their department

- Date: 2026-12-28T16:47:36Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

An addition to D-0480, written after the first read (fit R-20261228-151524-51529e) and after prof-stats' review of the report's second version (event 4488, question 2 and the seventh finding; accepted by the lead, event 4494). Known when written: 24 of the 33 SKUs at the inelastic edge have s_i of 0.5 or less (R-20261228-160351-3886cc); none of the 11 data SKUs rests on its department; on simulated sales the 95% intervals held the true value for 82.5% of the items that rest on their department and for 92.2% of those that rest on their own prices (R-20261228-122536-557ff5). The two new numbers are not known. What an SKU rests on stands by SKU in the fit's closed skus.json only.

## Options considered

(a) Say in the report that the caveat cannot be applied SKU by SKU. (b) Two numbers: of the SKUs at the inelastic edge, and of the precise ones among them, how many rest on their department. (c) The same for every source, or split by class or department.

## Decision

(b). analysis/source_counts.py also reads blobs/skus.json of the fit and writes the two numbers and that file's SHA-256. It stops if the file's SKUs, sources or s_i are not those of parameters.json. The report stops if the file was not this fit's. Everything else of D-0480 holds: numbers of SKUs only, no value, no name, nothing by class or department. It is run once from main, and the integrity-auditor looks at the record before it goes into git.

## Why

The report qualifies the 24 of 33 with a figure that holds for items resting on their department, and does not say how many do, so a reader cannot use it. (c) would give numbers for the 2 and the 4 SKUs of the small sources that nobody asked for, and D-0480 asks for no finer table.

## How we would know it was wrong

The program's older counts change on the same fit, or the auditor finds that one of the two numbers says more about an item than its source does.
