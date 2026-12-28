# D-0446: T3.3e: how 10.1's count of e_c is an official run too, and how the paper's text finds it

- Date: 2026-12-28T14:28:39Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.3e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The lead's point 3 (event 4159): analysis/pilot.py count runs as kind dev, and as kind official in pilot-v1 on attempt 0's official runs; its rows stand in a file that is not called episodes.jsonl; describe.framing takes e_c from the run that the configuration names. Open were: which runs of attempt 0 go with which count, the label of the run, the name of the file, the key in the configuration, and what the text says when the count found a difference or holds back a class.

## Options considered

(1) Which runs go together: a flag of the command, or the two runs' own entries in the ledger. (2) The label: heuristic, a new one, or analysis. (3) The rows: under blobs/ as episodes.jsonl, not written, or in a file of another name. (4) The key: inside attempts, inside recorded, or one of its own. (5) After a difference: today's sentence alone, or the numbers of the difference too. (6) A class held back for having fewer than ten items: read as a count that could not be made, or refused.

## Decision

(1) The ledger. The count and attempt 0's runs are dev or tune runs of one campaign (normally none), or official runs of pilot-v1, and they declare the same worlds. Everything else is refused before an episode, and the run is named. (2) analysis; an official count with another label is refused. (3) played_again.jsonl in both kinds. 10.1's 'every row of episodes.jsonl must equal attempt 0's' is read as attempt 0's file (reading P15 on the page). (4) e_c_run, one run ID. Without it 13.5 gives no reason, as before. The run has to be an ok official run of pilot-v1 that no decision made stale, made by 'analysis.pilot count' by its command in the ledger, with exactly the runs that hold attempt 0's records there as its inputs. describe.official holds its files against the ledger. (5) One sentence more, with three numbers: episodes played again, episodes with another row, episodes in which the two versions asked for another price or order. They stand in attempt 0's row of store_realism too. (6) Refused.

## Why

The harness hands a run no campaign, and a flag could say something else than the ledger. describe.official takes each official run of the campaign for a version of the arm in its label, so with the label heuristic the count could stop every analysis of pilot-v1. In an episodes.jsonl its rows would be thirty second looks at attempt 0 (7.1). 10.1 has the difference reported, and a number in the paper needs a table behind it (13.2). A class that is held back has been counted, so 'could not be counted' would be false, and a person decides. Until now describe.framing added up a number that the runner never writes into attempt 0's own runs.

## How we would know it was wrong

T3.13's decision gives the count another label or campaign; or a reviewer reads 10.1 as asking the count for a file named episodes.jsonl; or two official counts with two configurations are on file, which describe.official refuses as two versions of analysis unless one is named stale or both are named in versions.
