# D-0344: T2.10a: what the realism report's program asks for, refuses and prints

- Date: 2026-12-28T04:26:51Z
- Actor: stats-analyst
- Session: S-0445
- Task: T2.10a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The definitions say what the report must say and what its program refuses. They leave open the command line, how the count of section 4 reaches the report, when the program trusts that count, and how a caption can say that the definitions came before the fit.

## Options considered

(1) The counted rates: typed into the text, cited by run, or read from the count's run and printed beside every row. (2) Which count is accepted: any, or only the whole one made with the present code. (3) The caption: a fixed sentence, or one that the program checks; and checked against the fit it reads, or against the first fit of recorded sales. (4) Which rows may stand in git: a rule for each output, or one list. (5) The bounds on k: checked by both programs, or by the report alone. (6) The code's hashes: taken with the results, or before the first set. (7) The rates that stand beside a row: those that have a mark, or also how often a right simulator was called within the limit. (8) The kind of run: analysis alone, or also official. (9) An installed simulator that is not the one in src/storegym: named in the record, as T2.4's code does on simulated sales, or a stop. (10) The run that wrote the worlds: among the inputs, or the worlds known by the hashes in their index.

## Decision

(1) Read from the run and printed beside every row that has a result. The sentences give the range and the extreme row, and never say at most 5%. The report takes the data folder, T2.4's run, the world set and the count's run, and wants both runs among its --inputs. (2) Only the whole count, made with the same tree of analysis/calibration, the same compare.py and the same sides.py. What these rest on (storegym's files, uv.lock) is named if it changed and stops nothing. (3) Checked against the first run of analysis.calibration.fit on recorded sales, which the ledger names; git says whether the definitions' last change was in its code. (4) One list, OPEN, which holds the weekday rows. (5) By the report alone; the count prints them. (6) Before the first set. (7) Also the last one; and the ranges of all four rates are in claims.json, so that the paper can print them. (8) Both. (9) A stop, in the report and in the count. (10) By the hashes. Also: the largest gaps of 2.1 and 2.3 keep their sign, simulated less recorded, and sizes.csv has the right simulator's own distance from the truth in the column 'without'.

## Why

No number may be typed. A count made with other code says nothing about these verdicts. The study's official fit repeats the first one and comes after everything, so a caption checked against it could never say no. storegym gets its ceiling on k only with T2.6c, and the count uses the fitting code's own bounds. An edit during an hour of counting would otherwise pass for the code that ran. In thirty development sets (R-20261228-033129-792f2f) a right simulator was mostly called not settled in the weekday rows, which are the only rows in git today, and a reader has to know that. By 7.1 of T2.9b's text (X8) the paper's figures come from official runs of the campaign calibration-v1, the report's among them. A count is long (about 4.6 CPU-hours, by the seconds of the thirty development sets), and one made with an old simulator would say nothing about these verdicts. The run that writes the study's worlds comes before the freeze and cannot be official, so as an input it would keep every claim out of the paper.

## How we would know it was wrong

The report stops on a change that cannot touch a verdict, or accepts a count whose verdicts the present code would not give; or Hari's answer to Q-040 comes after the code is frozen, since a yes changes OPEN and also where the claims, the opening sentence and the figure go.
