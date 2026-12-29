# D-0575: What the runner refuses beside the given tests: --pilot as an attempt or on another family, --anew in tuning, an episode named twice

- Date: 2026-12-29T16:13:02Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The tests of T4.2e fix that the pilot plays declared train worlds and that --anew is refused in official runs of a model. The seal lets a dev world through in a run that declares train, and a call log knows an episode only by world and seed.

## Options considered

(a) Build only what a given test asks for. (b) Refuse before any call also: --pilot in a tune run or on a world file of another family than train; --anew in a tune run of a model; a run of a model that names an episode twice.

## Decision

(b). A mock tune run of a model plays nothing from file, as mock runs are no attempts. A note files=lost:0 on a log of several episodes loses only the episode that was being played.

## Why

9.5: the pilot is on a train world, never a dev world, and is not an attempt. 10.4: the days of an attempt stand as in an official run, where D-0539 refuses --anew. Days of two episodes with the same world and seed cannot be told apart in one log. Each refusal costs nothing and comes before a call.

## How we would know it was wrong

One of these refusals stops a run that the protocol asks for.
