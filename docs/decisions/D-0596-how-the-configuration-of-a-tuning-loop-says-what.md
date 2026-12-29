# D-0596: How the configuration of a tuning loop says what the runs cannot show

- Date: 2026-12-29T17:17:59Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.6a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Round 1 of T3.6a (prof-rl, test-engineer) found verdicts that rested on things nobody had said: a repeat of attempt 0, a run that the machine ended, other shared code, runs set aside under a decision that did not name them, and audits that never close. 4.2 has no form for any of these.

## Options considered

(a) refuse every such case; (b) a free text per run; (c) keys that each name a run or a sha256 and a decision that itself names it

## Decision

(c). numbers takes 0 and has the number of the run that a repeat replaces; crashes {run: decision} calls a broken-off run a crash; closed {run: decision} ends a stop, filed after the run's end; same_scores {sha256: decision} lets other code or another sim freeze pass. A decision names the run in its title or first 400 characters, and the arm or by its task the run's work.

## Why

A decision is the only sign the texts have for the end of a stop (4.5, 10.6), and the program can check that it names the run or the hash. (a) would leave rightful repairs without a verdict, and (b) could not be checked.

## How we would know it was wrong

T3.6 needs a verdict that no such decision can carry, or a person reads a decision as saying what it does not.
