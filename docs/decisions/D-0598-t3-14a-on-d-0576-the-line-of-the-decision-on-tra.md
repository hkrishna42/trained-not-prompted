# D-0598: T3.14a, on D-0576: the line of the decision on train-v1 can be corrected until the first official training of a final seed starts, and a flag checks it before that

- Date: 2026-12-29T17:18:11Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.14a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0576 stops the program at two decisions with the line, even if one supersedes the other before any training. A typing error could then never be corrected (doubt 2 of the report on round 1), and a wrong line would be seen only after the trainings were paid for. The lead ruled that a correction before the first official training is allowed, and asked for a check of the line before money is spent. No run of train-v1 exists.

## Options considered

Which line counts: (a) the only one there ever was (D-0576); (b) the last one filed; (c) the one in force, that is not superseded, when the first official training of a final seed starts, with a stop at any change of these lines after that. The check: (d) the ordinary command, which without trainings says only that seed 100 has no completed run; (e) a flag that needs no run and is given a file; (f) a flag in a registered analysis run whose --config is the configuration of the trainings and whose inputs are the two anchors.

## Decision

(c) and (f). D-0576 holds in everything else. The program reads the lines of the decisions filed before the first official training of a final seed, failed ones included. Exactly one has to be in force there, and the lines and what superseded them have to be the same on the whole ledger up to the analysis' own start; otherwise it stops. A replaced line, and one with a typing error that was superseded, is not read, and the program prints which decision replaced which. With --check-line it says that the line holds, or the first thing that is wrong: the form and the campaign, that one line is in force, the hash of the configuration given to the run, the hash of the index, and that both anchors are finished official runs of their arms with the files that the ledger has, on every dev pair of that index. It writes no file and gives no score.

## Why

What is filed before the first training cannot follow from a curve, so a correction there chooses nothing; a change after it could. (f) takes the hash of the configuration from the harness as the trainings will, and keeps 10.3: official records are read only by an analysis run.

## How we would know it was wrong

a final training is started that does not count as official but shows a curve before the line is corrected; or an anchor may lack a dev pair by 5.4 and the check then refuses a line that the reviewers want
