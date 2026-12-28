# D-0313: T2.4a: the simulated sales that test the fit: their true values, their tolerances, and where the files are kept

- Date: 2026-12-27T23:17:37Z
- Actor: calibration-analyst
- Session: S-0445
- Task: T2.4a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The acceptance asks for simulated sales only, drawn from storegym's demand model at values chosen before the run and not taken from M5, in M5's format, registered as simulated, with a marker that the M5 loader refuses, and for tolerances committed before the first recovery run. D-0304 and event 2877 then changed what is estimated.

## Options considered

For the values: (a) round numbers for a grocery store in general; (b) values from published studies of M5. For the tolerances: (a) from the information in the simulated days at the true values, by arithmetic; (b) from a first trial fit. For the files: (a) commit every set; (b) commit the three recovery sets (about 7 MB each before compression) and keep only seed and hashes of the full-size one; (c) commit none.

## Decision

(a), (a) and (b). configs/calibration/simulated_sets.json holds the distributions of the true values, the seeds and the tolerances: two recovery sets since commit 4952560, a third with lasting price changes, run-ups and odd weeks since 4b7cf40, and notes on what each entry is applied to since D-0304 and event 2877. No tolerance of an older commit was changed. recovery.py refuses to run while that file has uncommitted changes, and a check that fails is written down as a finding. For the cited runs the recovery sets are generated from main by registered runs into data/simulated/t24a/ and registered at once as simulated. The small set exists only in pytest's temporary folder, the full-size one only in a scratch folder.

## Why

Values from published studies of M5 would bring M5 in by the back door (D-0151). A tolerance taken from a trial fit would fit the code and not the model. The registered sets let a reviewer run the recovery without the generator.

## How we would know it was wrong

A value or a tolerance turns out to rest on an M5 figure other than T2.1's counts, or a tolerance is younger than the first run that it judged.
