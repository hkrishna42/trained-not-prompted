# D-0460: T3.5b: which earlier official runs count for the runner

- Date: 2026-12-28T15:19:13Z
- Actor: llm-engineer
- Session: S-0445
- Task: T3.5b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The runner looks for the latest earlier attempt at an episode (protocol 7.1 and 10.4). 7.1's key holds one completed official episode for each arm, world, evaluation seed and training seed on the test and shift worlds, in any campaign. Outside them it is one for each campaign, arm, version (by its hash) and pair. D-0412 has the runner take for stale what C4 of ./h check takes for stale. T0.10's patch, which waits for a signature, makes C4 narrower. The code has to be right before and after it.

## Options considered

Outside the sealed worlds: (a) count the runs of the same campaign and the same version of the arm, by its freeze's tree or, if a run records none, by its configuration's hash, as version() in analysis/records.py has it (pick); (b) those of the same campaign; (c) all. Stale: (d) T0.10's rule, with the list of freezes that no arm reads taken from the harness's policy, where it is missing today and then empty (pick); (e) today's C4. The ledger: (f) through the harness's own read_events(), once, in the runner's process (pick, the lead's ruling); (g) parsed by the runner itself; (h) through ./h, once for each run.

## Decision

(a), (d) and (f). An attempt is a run with a command that the runner can read, as 7.1 counts attempts: one that ended without an episodes.jsonl played nothing and is none, one without an end or without a folder is one. On worlds declared as test, shift or variant the runs of every campaign and version count. A line of the ledger that cannot be read stops the run and is named, and nothing of the ledger goes to an episode's or an arm's process.

## Why

With (b) or (c) a pilot's failed run, or one of an earlier version of a prompt, would ask for a note for an episode that is a new one by 7.1, and its days could be played in the place of the new version's. (e) and T0.10's rule agree on every run that rests on a freeze of its own arm; they differ on another arm's freezes, and there today's C4 calls runs stale that T0.10 keeps, so that a retry would lose its file. read_events() knows the ledger's form and its broken lines, and a second reader of it could drift from the first.

## How we would know it was wrong

The analysis (T3.7f) takes another run for the first attempt of an episode than the runner did, or a run is refused because of an attempt that belongs to another campaign or version.
