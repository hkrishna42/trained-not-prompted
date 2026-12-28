# D-0382: Runs that a freeze, a choice or a claim rests on read no compiled Python file of ours: PYTHONPYCACHEPREFIX=/var/empty in the command

- Date: 2026-12-28T07:35:08Z
- Actor: lead
- Session: S-0445
- Task: T3.5a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T3.5a's runner refuses a run if Python would play other code than a source of ours holds (D-0371, D-0377). One case is left that no line of the runner can catch (its page, section 5; test-engineer, event 3658): a compiled file of evaluate.py itself that leaves the check out, because Python plays it before any of our lines. Event 3576 gives the four runs before the pilot a new, empty folder for compiled files. rl-engineer proposes the same for every run that a claim rests on and leaves it to the lead. An official run's command must equal its line on the brief's list (protocol 7.1), so a folder name that is new each time does not fit there.

## Options considered

(a) Leave it: the auditor's check of the working tree has to do. (b) A new, empty folder in each command. (c) PYTHONPYCACHEPREFIX=/var/empty in each command. On macOS this folder belongs to root and stays empty, so Python finds no compiled file there and can keep none, and the command is the same every time. (d) The runner or the harness refuses a run without it.

## Decision

(c). It stands in the command, right after env, of every registered run from main on whose files a freeze, a choice or a claim rests: from the pilot T3.3a on, every scored dev, training and analysis run and every official one. It may also serve as the empty folder of event 3576 in the secret draw, T2.4, T2.6 and T2.4a's runs. The lines of the brief's lists (T3.7, T4.7) carry it. The integrity-auditor reads the commands when it checks a freeze or closes a block. On another system than macOS the command names an empty folder that the user of the run cannot write to.

## Why

(a) leaves a way in that shows nowhere: git, the freezes and the run's record do not see compiled files. (b) does the same as (c) but changes the command each time. (d) is more code in a file that is about to be frozen, and a planted evaluate.py would leave that check out too; the command stands in the ledger, which it cannot change. Cost, tried once by hand on this Mac (scratch, not a registered run): about 1.2 CPU seconds more for each process that imports the runner. The arm's process does not get the variable. It looks beside the source, where the runner's check looks as well.

## How we would know it was wrong

A run with this command fails or writes a compiled file somewhere; or the start of an episode takes more than about five CPU seconds longer; or an official run without it is found after its block is closed.
