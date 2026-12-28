# D-0412: T3.5b: a retry learns from the ledger's note what it plays from file; the names of the file of the days and of the result's entries that the tests ask for

- Date: 2026-12-28T12:01:10Z
- Actor: test-engineer
- Session: S-0445
- Task: T3.5b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 10.4, 10.5 and 10.8, as the supplement to T2.9b leaves them, have the runner keep the answers of an official episode day by day, play a retry from the first attempt's file, and give in its result the first attempt, the number of days from file and the number of those answered otherwise. The text leaves open what the file is called and what a line of it holds, how the runner learns which run is the first attempt, how a run that takes the place of one that is set aside names it, what 10.8's argument is called, the names of the entries in result.json, and what a refusal looks like. The tests come before the code (T3.5b, point 5), so they need one answer to each. Protocol 9.4 already has the runner learn from the ledger that policy-as-code plays a retry, and 7.1's stop 9 lets a command differ from its line on the list in the episodes and the cap alone.

## Options considered

How the runner learns the first attempt: (a) from the run-operator's note of 7.1 that serves the run (pick); (b) from an argument that names the run or the file; (c) from both, compared. The file: (d) one line of JSON a day, in a file named as the episode's trajectory is (pick); (e) an npz file, written whole each day; (f) one file for all episodes of a run. A run in the place of one that is set aside: (g) it is started with --decision, and the choice of that decision names the run that is set aside (pick); (h) a new form of note in 7.1. The note's number in result.json: (i) note_seq (pick); (j) note, which is already the name of a text there.

## Decision

(a), (d), (g) and (i). The interface stands in seven points at the top of tests/runner/test_days_on_file.py. In official runs only, the file is blobs/WORLD__seedSEED.jsonl, with one line for each day from day 0 that holds day and action (price and order) and nothing else; for an arm that calls a model it is llm_calls.jsonl. A run is stale as in C4 of ./h check. Under --anew nothing comes from file. result.json of every official run has note_seq, or null, and from_file, a list with world_id, eval_seed, first_attempt, days and otherwise for each episode that has days from file; for an arm that calls a model it also has calls_from_file, the lines of its own log that are from file. None of this enters the episode record. A runner that refuses a file ends with another exit status than 0 before an arm's process starts, names the file, and leaves no episodes.jsonl.

## Why

With (b) or (c) the command of a retry is no longer the one on the list, which stop 9 refuses on the sealed worlds, and whoever types it chooses the file. The note is filed by the run-operator before the run starts, in a form that the analysis reads too, so the runner and the analysis follow one record. A line of text a day can be flushed as it is written, and half a line shows itself; an npz has to be written whole each day, and one file for the run goes against 10.4's words, one file for each episode. 7.1 has no form of note for a run that replaces one that is set aside, and ./h run exec records --decision already. The entries stay out of the episode record because 10.4 and 10.8 compare it field by field.

## How we would know it was wrong

The runner and the analysis (T3.7f) take different runs for the first attempt of one episode; a retry on a sealed world cannot start because its command does not match its line; a decision sets a run aside without naming it in its choice, so that the new run finds nothing on file; or policy-as-code's part (T4.6) needs a second file or another form of the note.
