# D-0564: D-0535's open record leaves out the smallest and the largest truncated mass; the report takes that range from the worlds' run

- Date: 2026-12-29T14:49:28Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.6e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0535 says every field of the closed record is copied. The lead's brief of 29 December says that a range or a truncated mass that gives one SKU's figure stays out. The smallest and the largest are each one SKU's figure. Event 4863 ruled them covered and env_spec 5.2's third sentence prints them; the worlds' run R-20261228-220945-e7697a has them in its open record.

## Options considered

(a) copy the two fields, as event 4894 let stand; (b) leave them out of the new record and print env_spec's range from the worlds' open record; (c) leave them out everywhere and depart from env_spec 5.2

## Decision

(b): the two fields are left out of the new record, and the report prints the range from the worlds' run

## Why

The new record holds no figure of one SKU, the fixed sentence stays whole, and nothing is printed that is not open already. The program checks that the two records give the same mean.

## How we would know it was wrong

the integrity-auditor or a reviewer rules that the range must stand in the check's own record, or that it may not be printed at all
