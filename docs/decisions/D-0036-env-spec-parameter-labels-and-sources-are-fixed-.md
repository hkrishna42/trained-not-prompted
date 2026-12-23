# D-0036: env spec: parameter labels and sources are fixed at G1; values are filled by T2.4 and T2.5 and frozen at G2; a label changes only by decision

- Date: 2026-12-23T02:20:25Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol section 2 freezes docs/env_spec.md with the protocol at G1, but the demand calibration (T2.4) and the sourcing of operating parameters (T2.5) run after G1, and Q-020 (M5 rights) is unanswered. The acceptance for T1.6 requires every parameter to be labelled as data, cited or assumption, in a way that cannot pass an assumption off as data.

## Options considered

(a) freeze values at G1 (impossible: no data yet); (b) freeze the structure, each parameter's label, its source field or range, at G1; freeze values at G2 in a registered parameter file whose every row carries the label; (c) leave labels open until G2

## Decision

(b). Rules: an assumption becomes cited only in T2.5, with a decision record and a ref verified on the day it is read; a data parameter that cannot be calibrated (for example if Q-020 rules out M5) never quietly becomes an assumption: that is a superseding decision for Hari; the simulator refuses to load a parameter file in which any parameter lacks a label, a data parameter lacks its registered data file and field, or an assumption lacks its range; the paper's parameter table is generated from that file.

## Why

(c) would let a label drift towards whatever is convenient once fits are seen; (b) fixes what is claimed about each number before any number exists, and the loader check makes a missing label a failure rather than a reviewer's catch.

## How we would know it was wrong

A parameter used by the simulator code is missing from the parameter file or from docs/env_spec.md section 15; or a label in the G2 parameter file differs from this spec without a decision record.
