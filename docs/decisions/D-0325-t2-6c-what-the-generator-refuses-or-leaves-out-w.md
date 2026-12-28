# D-0325: T2.6c: what the generator refuses or leaves out where the words leave it to the code

- Date: 2026-12-28T01:17:00Z
- Actor: sim-engineer
- Session: S-0445
- Task: T2.6c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

V1 to V20, the interface and the tests do not say what the generator does with a book lead time other than one day, which inputs constant_in_files looks at, how the split test's points 3 to 5 become one check, or how the log mean is summed.

## Options considered

Lead time: (a) derive the list of fixed inputs for any value; (b) refuse any but 1. Constant inputs: (a) every input that never moves in the train and dev files; (b) the event columns only. Reads: (a) one check for each sentence of 3.5; (b) one table of the eight reads that the fit makes, each with the stores it may name and the last day it may reach, where a missing and an unknown read stop the run too. Log mean: (a) a matrix product, as in the fit; (b) one column after another.

## Decision

(b) in all four: any book lead time but one day is refused; constant_in_files looks at the event columns only; one table of the fit's eight reads decides points 3 to 5; the log mean is summed column by column.

## Why

Lead time: 4.3's statement that no unit is on order in the morning, and with it the list, holds for one day only, and P38 is 1 for every class. Constant inputs: a list price or a cost that never moves is a fitted value, and arms.json, which the arms' authors read, may hold none. Reads: a table cannot forget a sentence; it is stricter than 3.5 in one place, since the sales that sku_rule reads must end by the last train day, as fit.py has it. Log mean: the last digits of a matrix product depend on the linear algebra library behind NumPy, and V14 compares bytes.

## How we would know it was wrong

an amendment changes P38; the fit gets a read that the table does not have, so that T2.6's run stops; or an arm's author needs a constant input that is no event column.
