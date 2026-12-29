# D-0545: Which signs show a played day whose call log is gone, and D-0542 (c) holds for arms that call a model

- Date: 2026-12-29T01:52:11Z
- Actor: lead
- Session: S-0445
- Task: T3.5b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

test-engineer's table over all combinations of missing files (tests/runner/test_gone_files.py, commit ceb784a517472a6fc110ae4e26f41bb884802dd6) found 12 of 372 rows in which a model would be asked again. llm-engineer closes them in 6035b25673f9b8b152162321af5e3fde4e0ea281 and leaves one point open: D-0542 (c) has an earlier file that is gone refuse the run and names no exception, but protocol 10.4 says of the walk back 'if none has, the retry is played from day 0', and test_days_on_file.py holds that for an arm that calls no model.

## Options considered

(a) D-0542 (c) for every arm, with that test changed; (b) for arms that call a model only

## Decision

(b). For an arm that calls no model 10.4's sentence stands as it is. For a model, a call log that is gone is a refusal until a note on that run says files=lost. The signs that a day was played, where the call log is gone, are api_calls above 0, the trajectory of an episode of the run, and a finished record in episodes.jsonl; the last one was a ruling of the lead in a note and stands here now. A plain note with the file of the days there and another file gone stays as it is: every answered day comes from file, or the run is refused.

## Why

The refusal exists to keep a model from a second draw. An arm whose answers repeat has none, and the protocol's own words let it start again.

## How we would know it was wrong

an arm that calls no model turns out not to repeat its answers on the same mornings; then its days need the same guard
