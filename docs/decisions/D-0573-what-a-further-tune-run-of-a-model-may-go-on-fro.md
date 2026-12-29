# D-0573: What a further tune run of a model may go on from: the latest attempt, all its episodes, and a version that is not known to differ

- Date: 2026-12-29T16:12:49Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0560 lets tune runs of llm-A, llm-B and llm-C play days from file and tells a repair (4.2, D-0452) by the run's decision naming the earlier run. It leaves open: which run may be named when several attempts stand; whether an episode may be left out; and what counts as the version when an earlier run's result.json does not say the hash of its prompt, as after a lost machine.

## Options considered

(a) The decision may name any earlier attempt, and later ones are passed over. (b) It has to name the latest attempt at these episodes, and the run holds exactly that run's episodes. For the missing hash: (c) it is another version, so the run would start from day 0; (d) it counts as the same version, and the prompt hashes of the logged calls decide day by day.

## Decision

(b) and (d). A run whose decision names an earlier attempt is refused if a later attempt at one of its episodes stands, or if its episodes are not the same. An attempt that a later attempt's decision named no longer closes its episodes although it ended ok. A run whose prompt hash is not on record counts as the same version, and the client then refuses at the first prompt that is not the logged one.

## Why

10.4: an attempt stays one run, and what a model had answered stands. (a) would let paid answers of a later attempt be asked again without a word. (c) would do the same after every lost machine, silently; (d) can only end in a refusal, never in a new draw.

## How we would know it was wrong

An attempt is refused in practice although nothing was changed and nothing passed over, or the review reads 4.2 so that a repair may go back behind a later attempt.
