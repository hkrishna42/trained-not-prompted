# D-0186: T2.3a: how env_spec 16 item 19's six breaks are applied to storegym, and what counts as catching one

- Date: 2026-12-24T06:58:21Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.3a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item 19 lists six breaks: selling a spoiled unit, skipping holding cost, delivering a day early, valuing leftover stock at zero, ignoring the lift cap, drawing r for an edge SKU. T2.3a's acceptance: each applied to storegym in a registered run from main, each turns at least one T2.2 test red, and the run names the break, the catching test and the commit. D-0128 deferred item 19 to breaking storegym after T2.3. storegym does not draw r: 5.2 step 4 and section 13 put the draw in the world generator (T2.6, not built); storegym receives resolved worlds (D-0109) whose elasticity already carries r, and its part is the loader's refusal of an edge or wrong-sign SKU with r other than 1. The tests of that refusal are T2.3b's (test_loader.py::test_loader_refuses), added after test-engineer's T2.3 r1 found T2.2 left it untested.

## Options considered

(a) one break per item, run against T2.2's files only; (b) one to three variants per item, placed where a self-consistent record could hide the slip (the record's term, the reward only, the cash only; demand and static_profit; the write-off a day late and a write-off that leaves the units on hand; a day early, and the book lead time under a d_L shift), each run against the whole of tests/sim, with the red cases T2.2 wrote listed apart and the tests expected to catch each break named before the run; (c) leave the r break unapplied until T2.6 exists.

## Decision

(b): 13 breaks in tests/sim/breaks_t23a.py (ITEM19), on an unchanged copy of the checkout's storegym. A break is caught when a case passes on the base and fails on the break; t22_red lists the cases T2.2 wrote (its files, less the summary tests T2.3b added to test_text_wrapper.py). The r break is applied to the loader in two variants (any edge source accepted with r other than 1; wrong_sign treated as drawn). It is caught by T2.3b's loader tests and by no test T2.2 wrote, and is reported as such. The generator's own draw of r is broken when T2.6 exists, against item 20's tests.

## Why

One break per item shows only that the plainest slip is caught. A slip in the reward or the cash alone leaves the record agreeing with itself, which is where a weak suite passes, so those variants test the identities rather than the term. Running all of tests/sim names every test that catches a break, not just the expected one. storegym cannot draw r, so its only part of that item is the loader's refusal; leaving it unapplied would leave the storegym side unrecorded.

## How we would know it was wrong

A reviewer reads item 19's r break as the generator's alone (then it stays open until T2.6 and this run covers only the loader), or requires a test written by T2.2 itself for every break (then the r break counts as caught only by the T2.3b test that the acceptance's 'new failing test' clause already produced).
