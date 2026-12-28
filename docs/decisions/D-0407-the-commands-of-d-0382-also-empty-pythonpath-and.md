# D-0407: The commands of D-0382 also empty PYTHONPATH and PYTHONSAFEPATH, and T2.4 and T3.3a get an environment built anew from uv.lock

- Date: 2026-12-28T10:23:59Z
- Actor: lead
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

integrity-auditor, event 3885, on D-0406: two ways are left by which other code plays in place of ours in a program started as python -m, both only by intent. (1) Variables of the shell, which no record holds: with PYTHONSAFEPATH=1 Python leaves the checkout off its path and a package of the environment plays again, __init__.py or not; with PYTHONPATH=<folder> a sitecustomize.py of that folder plays before any line of ours. (2) The content of the two .pth files that the look of event 3831 expects: the look prints their names only. The auditor recommends an environment built anew from uv.lock for T2.4 and T3.3a too, which event 3831 asks of official campaigns only, since neither has the rerun of protocol 10.8 that would show a changed result.

## Options considered

(a) Leave it: the shell of the lab's runs sets neither variable today. (b) The command itself empties both, beside D-0382's variable, so the ledger's record of the command shows it. (c) The runner and each program check their own environment at the start: more code in files that are about to be frozen, and sitecustomize plays before it. For the environment: (d) keep the slots of today, or (e) build it anew for T2.4 and T3.3a.

## Decision

(b) and (e). Every command that D-0382 covers begins with env PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH= and then the rest; it begins with the new count of T2.10a, the secret draw, T2.4 and T2.6, whose briefs say so from now on, and it goes into the lines of the brief's lists of T3.7 and T4.7. The project environment of T2.4's runs and of T3.3a's runs is a new folder that uv fills from uv.lock right before the first run; the integrity-auditor is called for the look after that, and reads the two .pth files with it.

## Why

The auditor tried it with both variables set in the shell: with the empty ones in the command the checkout's module played and nothing else. It costs nothing, and the command stands in the ledger, where a freeze or the closing of a block can be checked against it. Building an environment takes seconds.

## How we would know it was wrong

A command on file for a run that a freeze, a choice or a claim rests on lacks one of the three; or a program needs PYTHONPATH and fails without it.
