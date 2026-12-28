# D-0338: T2.6c round 1: which ends of the comparing run delete its sealed worlds

- Date: 2026-12-28T03:02:55Z
- Actor: sim-engineer
- Session: S-0445
- Task: T2.6c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor's first review (blocking): a comparing run (--against) that ended by SIGTERM or SIGHUP left sealed worlds in the temporary folder. Protocol 10.10 has the same command delete the folder, whatever the result. Event 3034 had left both signals to T2.6's brief.

## Options considered

(a) The program catches SIGINT, SIGTERM and SIGHUP, deletes the folder and ends. (b) A second process waits for the first one and deletes the folder after any end of it, SIGKILL included. (c) The worlds are never written, and only their bytes in memory are hashed.

## Decision

(a). The exit status is 128 and the signal's number. A second signal does not stop the deletion. A hangup that was ignored at the start, as under nohup, stays ignored. For SIGKILL whoever ran the command looks for worlds-* in TMPDIR and deletes them unopened (event 3176, point 3).

## Why

(b) only moves the gap to the second process, which can be killed as well. (c) breaks V5, which asks for each world to be read back from the file just written, and protocol 10.10, which names a folder. In 27 trials with real signals, while writing, while reading back and during the deletion, nothing of ours was left (scratch, simulated inputs).

## How we would know it was wrong

A folder worlds-* is found after a run that neither SIGKILL nor a crash of the machine ended.
