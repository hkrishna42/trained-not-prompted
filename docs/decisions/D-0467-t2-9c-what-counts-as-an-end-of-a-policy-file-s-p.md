# D-0467: T2.9c: what counts as an end of a policy file's process (protocol 9.4): a load that failed is none, and SystemExit or its like raised on a day is one

- Date: 2026-12-28T15:20:18Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9c
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Protocol 9.4 gives the process of a policy file one new start in an episode: the first end costs that day and the next, the second costs all days that are left. Loading the file has two tries. The text does not say whether a try that fails is one of the two ends. It also has two answers for SystemExit on a day: an exception costs that day alone, and an end of the process by its own doing costs more. In Python SystemExit is both. T4.6a's tests left both places out (test_policy_clock.py, its list of what is not tested), and prof-rl ruled on them in event 4232, C1 and C3. The rule holds in every scored episode, so in the tuning and in the official runs of pac. No episode of pac has been played.

## Options considered

A load that failed: (a) counts as one of the two ends; (b) does not, whether it is the first load of the episode or that of the new process after an end. SystemExit, KeyboardInterrupt and every other exception that is no subclass of Exception, raised on a day: (c) cost that day alone, as any error; (d) are an end by the process itself.

## Decision

(b) and (d). While the file is loaded, any of these exceptions is a load that failed. The words are items U17 and U18 of docs/review_responses/T2.9c-supplement.md. They come into force only with Hari's approval.

## Why

A load has two tries of its own, so with (a) one fault would be charged twice, and an episode could be lost to a load that worked at the second try. For (d): these exceptions are how a Python program says that it ends, and code that catches errors in the usual way does not catch them. (b) leans slightly towards pac and (d) very slightly against it, because the first such exit costs one day more than an error. Both reach the official runs of pac, so they touch C3.2 itself and not only how the arm is tuned.

## How we would know it was wrong

A file that never loads at the first try is started again without end in one episode; or numpy or the standard library raises such an exception on a day without any doing of the policy.
