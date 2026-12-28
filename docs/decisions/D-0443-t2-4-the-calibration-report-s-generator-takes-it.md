# D-0443: T2.4: the calibration report's generator takes its runs from its own --inputs, and knows each by its program

- Date: 2026-12-28T13:59:39Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0441

## Context

D-0441 fixed the IDs of the cited runs on simulated sales in the program. A run that the report cites is made from main, and the newest of them, on how far a fitted dispersion can be trusted (tests/calibration/sizes_t24.py), exists only as a trial from a worktree. Its ID would have to be edited into the program after M5 has been read. No M5 value has been read yet.

## Options considered

(a) keep the IDs in the program and edit them before the report is made; (b) name every run on the command line, in fixed places; (c) take the runs from this run's --inputs, which the harness records, and tell each by the program that the ledger names for it.

## Decision

(c). The rest of D-0441 stands: open result.json files only; each the file that the ledger has, of a run that ended with exit 0, at the fit's own code.tree; the decision on the selected specification for a fit of recorded sales; output into its own run's folder, and a copy that cmp compares. It stops if a run that the text needs is missing, given twice, or of a program that it does not know.

## Why

What was read is then what the ledger says was read, and no line of the program changes between now and the report. (b) says the same thing twice and can get the places wrong. The sentences on the simulated runs stay fixed; their figures come from whichever run of that program is given, and the code has to be the same.

## How we would know it was wrong

The harness stops passing --inputs on to the program, or two programs come to share a command.
