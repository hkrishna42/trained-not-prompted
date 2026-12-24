# D-0243: T4.2: a served-model mismatch stops the run at that reply; the episode gets no record, and result.json carries infrastructure_failure. Finished episodes stand

- Date: 2026-12-24T23:37:24Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 9.4 and 10.4: a call served by a model or provider other than the frozen one makes the episode an infrastructure failure, counted as served_model_mismatches, which 5.1 lists as an episode field. Neither says what the episode does after such a reply.

## Options considered

(a) stop at once; (b) play the other model's reply, count it, and finish the episode; (c) treat the day as a fallback, count it, and finish

## Decision

(a). The run exits non-zero, so the ledger shows it failed; result.json has infrastructure_failure (cause, served_model_mismatches 1, world_id, seed, day, the frozen and the served names) and no metrics; the call's log line has served_mismatch true. In a written episode record served_model_mismatches is therefore 0, or null when the configuration freezes no served name yet (T4.3's pilot), since then nothing was compared. A provider outage (transport fallbacks on more than 18 of 180 days) is different: it is known only from the whole count, so the episode is played to its end and fallback_days_transport shows it.

## Why

(b) lets a model that was not frozen act in the episode, a substitution. (c) charges the frozen model with a fallback it did not cause. Both also spend up to 179 more days of budget on an episode that 10.4 replaces with a retry. 10.4 allows an attempt without a score ('where it has one').

## How we would know it was wrong

protocol-author reads 5.1 as needing a record with a non-zero count, or a frozen provider is found to report varying names for the same model (then the served names, not this rule, are fixed by decision before T4.4's freeze)
