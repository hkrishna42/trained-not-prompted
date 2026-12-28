# D-0525: T3.3e: versions gives its verdict on the pairs left when a pair of the evaluator has no gap; this takes the place of point (1c) of D-0496

- Date: 2026-12-28T21:27:30Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0496 (1c) let analysis/pilot.py versions show 'not judged' for every attempt after attempt 0 while a pair has D at or below 0, until U1 of T2.9c was signed. Hari signed U1 in event 4767, and 4.2 of protocol v1.11.0 says that such pairs are listed and left out and that 30 becomes the number of pairs left. prof-stats' second round on T3.3e found the line still in the program, as a blocking finding.

## Options considered

(a) take the line out, so that the verdict of analysis/keep.py stands as it is, with the number of pairs under the root in each row; (b) keep the line as a warning beside a verdict; (c) leave (1c) until the pilot shows whether any pair has no gap

## Decision

(a). Points (2b), (3b) and (4b) of D-0496 stand unchanged.

## Why

The condition on which (1c) stood is met. With (c) one such pair would have spent all five attempts of the pilot without a verdict and left the baseline of H2 at attempt 0. (b) adds nothing: the row has the number of pairs, and the pairs without a gap have their own table.

## How we would know it was wrong

4.2's text on pairs with D at or below 0 changes again, or a verdict of versions rests on another number of pairs than its row shows
