# D-0535: The open record of the check of env_spec 5.2 gives the signed estimates over all 50 SKUs only, and is made once, with the last check

- Date: 2026-12-28T22:35:35Z
- Actor: lead
- Session: S-0445
- Task: T2.6e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The integrity-auditor's ruling, event 4894: the open record of R-20261228-223052-a00cd1 may not go into git, for one field, the signed estimates by shelf-life class (D-0329). Every other field stands, and so does the run's answer to the 10 per cent test. Event 4894, point 3, also names a statement that notes, a decision and a review have made about all 50 positions and that D-0329 holds back for one of them; it was public before note 4891.

## Options considered

(1) change worldcheck.py, which lies in the freeze fit; (2) a small program outside the freeze that makes the open record from the closed one; (3) no open record

## Decision

(2), once: after the worlds have been written again if they are, else from this run. The program copies every field of the closed run's open record and puts the signed estimates over all 50 SKUs, with the total number of wrong signs, in place of the table by class. Its record goes to the integrity-auditor before its first commit. Until then this run's folder is on the keep-out list and its hash is in the ledger. Section 9 of the calibration report has the same form. The deviations table (T7.1a) gets a row: env_spec 5.2 asks for the table by class. The statement that event 4894, point 3, names joins the departure of D-0497 in that table, no further text repeats it for a department of fewer than five SKUs, and Hari is told with the next batch.

## Why

The frozen check stays as it was reviewed, and one program run once is less than a changed freeze. The table by class answers no question of the study.

## How we would know it was wrong

a reviewer needs the estimates by class to judge the margin band; then they are looked at in the closed file by the one who may open it
