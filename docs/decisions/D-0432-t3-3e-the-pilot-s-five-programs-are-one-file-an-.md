# D-0432: T3.3e: the pilot's five programs are one file, an attempt is judged by a registered analysis of its run's files, and 8.9's check reads official runs of oracle

- Date: 2026-12-28T13:33:17Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T3.3a needs, beside the runner, a report on its first runs (protocol 10.1), 4.2's verdict on each attempt of the heuristic, the count e_c, and 8.9's check on shifted dev worlds. None of these existed, and no program wrote a shifted dev world. The runner does not judge an attempt. It keeps an episode's recorded days, from which 8.9's mean price and order quantities come, in official runs alone (5.1).

## Options considered

Programs: (1a) one file, analysis/pilot.py, with the modes first, versions, count, move and shifts; (1b) a file for each. Verdict: (2a) in the mode versions, from the files of the finished attempts, made anew after each attempt; (2b) in the runner, in the attempt's own result file. 8.9: (3a) official runs of oracle, read from their recorded days, of a campaign that another decision names; (3b) dev runs, with the runner changed to keep the days there too; (3c) the planner played again inside the analysis. Shifted dev worlds: (4a) a mode that writes them from the index of the worlds with storegym.world.moved and lists their hashes; (4b) the world generator writes them.

## Decision

(1a), (2a), (3a) and (4a).

## Why

One reader holds every input to its hash in the ledger, its world file and its lines by SKU; with (1b) it would stand in several files. (2a): the runner is read-only during the loops (4.2), and anybody can make a verdict again from the files. (3a) changes nothing in the runner. (3b) changes a file through which every arm plays, shortly before it is frozen. (3c) needs the planner's channel to the simulator in an analysis. (4b) would add files to a set of worlds that is hashed as a whole.

## How we would know it was wrong

an attempt has to wait so long for its verdict that the loop stalls; no decision names a campaign for oracle on the shifted dev worlds, so that the mode shifts has no input; or a reviewer finds a verdict in versions that keep.judge does not give on the same rows
