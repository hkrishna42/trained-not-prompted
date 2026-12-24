# D-0189: T2.3a round 2: a day early at L = 1 is same-day delivery before demand, paid that day; test_qmax.py's strict xfail expects only NotRefused, and the break driver runs with --runxfail plus one base with the markers in force

- Date: 2026-12-24T07:52:30Z
- Actor: test-engineer
- Session: S-0001
- Task: T2.3a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or T2.3a r1 (blocking): arrival-a-day-early skips L = 1, every class's default lead time (D-0116), so on unshifted worlds the break changed nothing. D-0188: test_qmax.py's 12 cases become xfail(strict=True) citing T2.3e until the P07 refusal lands. A plain xfail would also hide a precondition failure or a crash in those cases, and would flip breaks_t23a.py's logic: on its fixed base the cases would XPASS and fail, and the Q_max breaks would turn them from failed to xfailed, which the driver reads as passing.

## Options considered

Same day: (a) deliver the L = 1 order into the age-0 bin before step 5's demand, record and pay it that day, and skip it the next morning; (b) shift the arrival index for every L, which for L = 1 reads today's order before it is placed and so delivers nothing (the round-1 reason for skipping L = 1); (c) leave L = 1 out. Marker: (i) xfail(strict=True) on any failure; (ii) xfail(raises=NotRefused, strict=True), where NotRefused is raised only where storegym loads a world P07 forbids; (iii) leave the cases red. Driver: run with the markers and lose the Q_max breaks' signal, or run with --runxfail and add one base with the markers in force.

## Decision

(a), named same-day-delivery-at-lead-time-1, with arrival-a-day-early kept for L of 2 days or more; (ii); and --runxfail for every driver run except base fixed-as-marked, which must fail exactly the 12 test_qmax.py cases as XPASS(strict).

## Why

(a) is the break the reviewer named: the order is on the shelf before the demand it was placed against, and paying for it keeps the cash identity from catching it for the wrong reason, so the stock tests must. (ii) keeps the expected failure narrow: a broken precondition, a crash, or a partial fix that refuses but leaves the episode steppable still fails, and the cases still run. --runxfail lets the driver see the cases as they are, as in round 1, and the marked base shows the markers will fail the suite once a refusal lands, which is what T2.3e's acceptance relies on.

## How we would know it was wrong

A reviewer holds that same-day delivery should be unpaid or unrecorded (then it is a different break, free stock, and the cash identity also catches it), or that a strict xfail must not name the exception, or the marked base fails anything but the 12 test_qmax.py cases.
