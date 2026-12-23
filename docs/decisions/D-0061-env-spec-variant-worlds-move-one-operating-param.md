# D-0061: env spec: variant worlds move one operating parameter's book and true value together, within its range (for protocol S9); the disposal rate becomes an observed book value

- Date: 2026-12-23T03:11:21Z
- Actor: sim-engineer
- Session: S-0001
- Task: T1.6
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol v1.1 16.3 N2: S9 runs every frozen tier-1 arm with P31, P32, P42 or P45 at an upper range end, as different stores rather than misspecified books. The spec had book/true splits only for the five shift factors (section 12). P45 (disposal) was not observed, so a disposal variant would have been a hidden change, like a shift.

## Options considered

(a) treat S9 as shifts (true value only), which makes S9 a second transfer study; (b) a variant mechanic that sets one 15.3 parameter in both book and true, inside its range, with P45 added to the observation as a book value; (c) variants only for the four S9 parameters

## Decision

(b): env_spec 12.1. One variant per world, not combined with a shift unless a decision allows it, inside the parameter's range and the shapes, recorded as (parameter ID, value), sealed with the shift worlds at G2. New store-level observation field disposal_rate (0 except in a P45 variant), rendered with the store terms in the text wrapper.

## Why

(a) would mix 'what if costs are higher' with 'what if the books are wrong'. (c) is the same code with a list to maintain. Observing disposal cost matches what a manager knows, and keeps a disposal variant a different store rather than a hidden shift.

## How we would know it was wrong

A variant world's observation differs from its base world in any field other than the overridden book value and what follows from it (case packs, capacity, stock for P42); or the protocol needs two variants at once.
