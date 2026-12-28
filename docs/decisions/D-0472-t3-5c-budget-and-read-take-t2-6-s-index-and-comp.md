# D-0472: T3.5c: budget and read take T2.6's index and compare the worlds by sha256; constructed stores get an index of their own and no exemption

- Date: 2026-12-28T15:33:45Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.5c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-rl's M3 (event 4297): the timed configuration is written by hand and pilot.json copies it, and nothing checks that they name the study's 36 train worlds, its 6 dev worlds and the seeds 1000 to 1004. The pilot runs once (4.3). scripts/worlds.py, which writes the index, is frozen (D-0429). M1 says that budget does not check either that the timed runs overlapped, which D-0417 assumes.

## Options considered

What says which worlds are the study's: (a) the set's index.json, given with --index, by the family and the sha256 of each of its worlds (pick); (b) the numbers 36 and 6 and the families in the records; (c) whatever lies in open/train and open/dev when the analysis runs. Where it stops: (d) in read alone; (e) in budget too (pick). Constructed stores: (f) the same rule, with a small index that the study program writes (pick); (g) an exemption for stores of family small, as for --hours. Timed runs side by side: (h) budget stops unless all of them went on at one moment by the ledger, and gives their starts and ends (pick); (i) it stops unless they started within a minute.

## Decision

(a), (e), (f) and (h). Each world has to be there once, by the sha256 that the run recorded, and the seeds have to be the five. Both analyses write the index's path and sha256 into their result. The small pilot's curve becomes one store with five seeds in place of two with two. The two full-size runs play one seed and give no E any more, so run 7 of T3.5c's page reads the three small timed runs.

## Why

(b) lets another version of a world pass, and one that is there twice while another is missing. (c) reads what is there and not what was frozen. With (d) a slip shows after three trainings of eight hours that may not be repeated. With (f) the runs from main go through the check that the pilot will go through, and no line of the code decides who is exempt; the E of the full-size pair said nothing about the study. With (i) a measurement that started unevenly would have no E to report, and T3.5's rule wants every measurement reported, so the minute stands in that rule and the code stops the gross case.

## How we would know it was wrong

budget or read refuses a right configuration on T2.6's worlds, because the index lists under train or dev a world that is not of the base set; or a pilot on other worlds than the frozen ones passes both.
