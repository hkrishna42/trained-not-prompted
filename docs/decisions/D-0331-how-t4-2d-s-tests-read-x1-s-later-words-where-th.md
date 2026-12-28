# D-0331: How T4.2d's tests read X1's later words where they leave two readings; the arm's log lies in blobs/ in every run

- Date: 2026-12-28T02:08:57Z
- Actor: test-engineer
- Session: S-0445
- Task: T4.2d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

T2.9b's text gives the arm's process fixed string hashing, files under fixed names, a fixed list of arguments and variables, a check before the start and a record of it all, and gives protocol 9.4 a rule for arms without model-written code. T3.3b moves the reference arms' report and profits by SKU into by_sku.jsonl. In six places the tests need a reading that the words leave open. Point 4 replaces point 4 of D-0318, which took either place for the log.

## Options considered

1. The record of the process is true: held against a list written in the test, or against what the arm's process saw of itself. 2. A language-model arm's configuration and prompt lie in its folder: byte for byte, or with the same content. 3. The refusal before the start: tried by changing the runner's code, or from outside. 4. The arm's log: in the run's folder or its own output, as the text allows, or in blobs/ only. 5. A folder name drawn at random: judged by what it must not hold, or also by playing the same pair twice. 6. The two records of a reference arm must be equal: the line in episodes.jsonl, or also the line in by_sku.jsonl.

## Decision

1. Against what the process saw: its arguments, environment and files when the arm is loaded, its first morning's message (with or without the line end), and its parent's command line. Variables that a process has although it was given none need not be recorded, and the arm's code may be recorded under any name. Whether the three exempt arms get a record is left open. 2. Byte for byte. 3. From outside: the checkout lies in a folder whose name holds the world file's path and hash, the world ID or the run ID, and an honest run at seeds 0 and 1 in the same folder has to play. 4. In blobs/ in every run, and nowhere else, not even in the error that a failed episode leaves. 5. Both. 6. Both lines.

## Why

1. A list in the test would only repeat the runner's. 2. The recorded sha256 is of use at a freeze only if it is that of the frozen file. 3. The values are fixed in the runner's code, and the test must not touch that code; the honest run shows that the refusal is not simply a broken path. 4. The harness commits a run's own output (stdout.log) and its folder without blobs/, and no field of a world file says that its store was built from M5, so a runner cannot tell when D-0307 applies. 5. A name made from the pair would pass the first test alone. 6. The paper prints shares taken from profit_by_sku (protocol 5.4), and env_spec 14.3's record is by SKU, so an arm that changes only that line would change a result unseen.

## How we would know it was wrong

prof-rl or the integrity-auditor reads one of the six the other way, or the harness stops committing stdout.log, or a world file begins to name its store's source; then that test changes, with a note.
