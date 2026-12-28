# D-0370: The realism report's error rates are counted on simulated sets with independent days, and say so

- Date: 2026-12-28T06:08:23Z
- Actor: lead
- Session: S-0445
- Task: T2.10a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.10a counts once, over 600 simulated sets, how often each comparison calls a right simulator unlike the data and a wrong one within the limit. In these sets the days of an item are independent given its mean, and no shock is common to a store. prof-stats (round 1 of the review of T2.10a, major finding) points out that recorded sales may depend across days and weeks, that the rates are printed beside every row as if they held for the recorded sales, and that a kind of set with dependent days would have to be decided before the count. No M5 value has been read.

## Options considered

(a) A fourth kind of set with dependent days or store shocks. Its rates would hold for the strength of dependence that we plant, and nobody knows that strength before the sales are read. A level chosen afterwards would be chosen with the data in view. It also adds a third to the time of the count. (b) No such set. The report says beside the rates, not only in the definitions, that they hold for independent days and for a fit that is given the true form of the model, and which way each of the two leans. (c) Leave the rates out where dependence matters. That hides what we do know.

## Decision

(b). The report prints both limits where it prints the rates, with the direction of the lean for each of the four rates. It also prints the autocorrelation of the recorded sales that T2.4 reports, so that a reader sees how far the assumption is from the data. No fourth kind of set before the count.

## Why

A rate for a planted strength of dependence would look like knowledge about the recorded sales and would only show our guess. The honest statement is short: these rates hold where days are independent, and the report names the direction in which dependence moves each. The realism report supports no hypothesis; it tells the reader how far to trust the store.

## How we would know it was wrong

T2.4 finds a large autocorrelation of the weekly residuals, so that the intervals are clearly too narrow. Then a set with that strength is counted as a later, labelled addition, and the first rates stay in the report beside it.
