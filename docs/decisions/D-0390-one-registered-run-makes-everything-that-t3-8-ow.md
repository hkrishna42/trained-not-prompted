# D-0390: One registered run makes everything that T3.8 owes: the secondary analyses are added to confirm.py's result by functions of their own modules

- Date: 2026-12-28T08:47:06Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

7.7 asks for one run that makes the confirmatory tests and what stands beside them. confirm.py (T3.7b) had just passed prof-stats' review. T3.7d, T3.7e and later T3.7f add secondary and descriptive analyses that read the same episodes and are bound by the same stops, and 7.5 wants one count N of every printed secondary interval.

## Options considered

(a) A registered run for each module. (b) All of it inside confirm.py. (c) confirm.main(more=(describe.add, products.add)): each module has a function add(res, c) that puts its runs, tables, claims and sentences into the one Results object, which is written once.

## Decision

(c). A module gets the checked records of closed blocks alone (confirm.of_closed_blocks, 10.3), after the fallback of 5.4 if a decision made it, so none of them can read a score of an open block or make a rule of its own for that. The inputs are asked once, over all modules. Whatever can be refused is refused before the first file is written. The copy of the tables under a first closing note is made by the same functions, and res.first tells a module that it is that copy; there a part that would be refused waits, since the configuration was written for the later state.

## Why

Under (a) each run would have its own list of inputs, its own stops and its own look at the episodes, and no run could give N. Under (b) every secondary table would reopen the file that the confirmatory tests rest on. With (c) the confirmatory files stay as they were: on five constructed campaigns they are byte for byte those of confirm.py before this task (7096c7a), apart from one column that says whether the fallback days are counted again (D32).

## How we would know it was wrong

a confirmatory file changes when the added functions are left out, or a module's table differs from the one it makes alone on the same inputs.
