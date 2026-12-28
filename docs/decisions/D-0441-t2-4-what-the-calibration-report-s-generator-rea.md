# D-0441: T2.4: what the calibration report's generator reads, checks and writes

- Date: 2026-12-28T13:53:16Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.4's acceptance wants docs/calibration_report.md to use generated figures only. The report cites the fit, the sizes of the dispersions, five runs on simulated sales of T2.4a (the study of s_i and four recoveries) and, once T2.6 has written the worlds, worldcheck's run and T2.6's.

## Options considered

Output: (a) the program writes docs/calibration_report.md; (b) it writes into its own run's folder and the file is copied. Runs on simulated sales: (i) named on the command line; (ii) fixed in the program. Input: (x) open records only; (y) closed files too.

## Decision

(b), (ii) and (x). Each record has to be the file the ledger has, from a run of the right program that ended without an error, made with the fit's own code.tree, and named in this run's --inputs. A fit of recorded sales also needs the decision that names the selected specification. A report on simulated sales says so in its first line and stays in its run's folder.

## Why

Runs write only into their own folder (lab-runs), and cmp shows that the copy is the file. The sentences about the simulated runs are fixed for these runs, so another ID there would be another text. Reading open records only means that the report cannot show what the records close.

## How we would know it was wrong

The text needs a number that no open record has; it then says so, and the lead decides.
