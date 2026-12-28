# D-0515: T4.6a: a reply that another model or provider served, in the loop of 9.8: where the six points on T2.9c's page leave a choice, the tests take the stricter side

- Date: 2026-12-28T18:41:04Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.6a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-rl found in the review of T2.9c (event 4568) that a policy file written by another model than the frozen one would stand, and that the tests of T4.6a had no such case. What the text will ask of the code stands in six points in docs/review_responses/T2.9c-round1.md (commit 8ff0f818, D-0504). That page is still in review and then waits for Hari. The lead asked for tests now, with the stricter reading wherever the points leave a choice.

## Options considered

S1 the cause in result.json: the word served-mismatch of 7.1's note, or the words that the runner writes on a day today. S2 nowhere else: neither text nor hash outside the call log, or the hash may stand in the record. S3 after its note: without a note in the ledger the further run makes no call, or it calls and its reply is never used. S4 the second such failure: the second in a loop at whichever call, or the second at one and the same call. S5 a refusal or a cut reply by another model: a reply of another model, or a crash. S6 a run lost right after the reply: the mark in the call log counts, or only what the loop noted itself. S7 the four names: a single missing one refuses, or only both.

## Decision

The first of the two each time. They stand as S1 to S7 at the top of tests/runner/test_policy_served.py and in section 8 of docs/review_responses/T4.6a-tests.md. The tests and their 25 breaks stand together, so that they can be taken out if the page changes.

## Why

With the looser side of S2, S3, S5 and S6 a trace of a reply that nobody may use stays in the loop, or a call is made that the text calls a second look. S1 lets a program read the cause. S4 is the reading under which a provider that changes names from call to call is noticed at the second time. No choice draws a reply of the frozen model anew.

## How we would know it was wrong

the page leaves its review with other words on one of the seven places; or a provider gives the same model under changing names, so that S4 asks for a decision again and again without a new cause; or whether failures of another kind count towards the second (U5.2) is settled otherwise
