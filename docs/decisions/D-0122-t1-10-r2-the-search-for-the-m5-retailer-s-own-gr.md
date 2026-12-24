# D-0122: T1.10 r2: the search for the M5 retailer's own gross profit rate is T2.5's, and its outcome is recorded by decision before T2.4's first run that reads M5 sales, an ordering the lead enforces (prof-or T1.10 r1 m-b)

- Date: 2026-12-24T01:13:27Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.10
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T1.10 r1 m-b: protocol v1.5.5 10.10 lists 'any decision adding the M5 retailer's own gross profit rate to 13.5's margin set'. If nobody searches, 13.5's window closes at T2.4's first M5 read unnoticed. The lead reports that calibration-analyst is doing the search now, in T2.5 round 2. Protocol 10.1 lists the orderings the lead enforces at dispatch.

## Options considered

(a) leave it as an optional decision; (b) record now that the addition is declined; (c) make the search T2.5's duty, closed by a decision that records what was found and whether it joins the set, and add that decision to 10.1's orderings before T2.4's first run that reads M5 sales

## Decision

(c). 10.10's T2.5 row names the search and its closing decision. 10.1's first ordering: T2.4 reads M5 sales only after the P30 record and that decision. If the decision finds no verified figure, 13.5's set is the two Census rows alone.

## Why

(a) is the gap prof-or found. (b) would discard the one source that bears directly on this retailer before anyone has looked, while the search is already under way. (c) costs one decision and makes a missed window visible at dispatch, the way the P30 record already is.

## How we would know it was wrong

T2.4 reads M5 sales before that decision exists, or a figure is added to 13.5's set after T2.4's first run that reads M5 sales.
