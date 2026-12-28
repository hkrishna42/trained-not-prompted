# D-0322: by_sku.jsonl is made from the finished record and written before it; world_sha256 comes from the one reading of the file that is played

- Date: 2026-12-28T01:16:17Z
- Actor: baseline-engineer
- Session: S-0445
- Task: T3.3b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 5.1 with the four amendment texts (sha256 5fd9ab90..., not yet in force) gives by_sku.jsonl its arms and fields (D-0289, D-0291, D-0308) and adds world_sha256 to the identity fields (event 3015). It leaves four things to the runner: where a line by SKU is made, the order of writing, what world_sha256 is when no file was read, and what becomes of summarize's kind argument, on which no field depends once static_profit has moved. The work is on branch t3.3b-by-sku, cut from c065f84, before the harness lets T3.3b start (T3.1 and T1.11 are open).

## Options considered

Line by SKU: (a) made in the episode's process by a function of its own, by_sku(), from the simulator's record and the finished summary; (b) rebuilt by the runner from the trajectory, which only official runs keep and which needs the world's true costs there. Order: (c) trajectory, line by SKU, record; (d) record first. The hash: (e) taken in the episode's process from the bytes it then parses; (f) taken by the runner, which would read the path a second time. No file: (g) null; (h) refuse. kind: (i) keep the argument, unused; (j) remove it, which changes a test of llm-engineer's and one of stats-analyst's on another branch.

## Decision

(a), (c), (e), (g), (i). by_sku() copies the record's 14 identity fields, takes each SKU's profit from the per-SKU reward terms of env_spec 14.3, and stops the episode if they do not add up to the record's profit within the relative 1e-8 of the runner's other identities. The file is opened, appended to and closed for each episode, just before the record is written and flushed. An arm outside the five writes no file. The five are a constant beside PRIVILEGED.

## Why

(a) needs no second source of true costs and is a function of the record alone, so T4.2d can call it wherever it plays the episode. With (c) a run that dies at any point can leave a line without a record, which the analysis ignores, and never a record without its line. With (e) no file can change between hashing and playing. (g) concerns tests only: main() always passes the hash, and a test holds every record of a run to it. (i) keeps the change in one place.

## How we would know it was wrong

a run folder holds a record of one of the five arms without its line; an episode stops because the profits by SKU do not add up; two different world files give one world_sha256, or one file two; or T4.2d needs the line before the record is finished.
