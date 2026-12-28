# D-0471: T3.5c: attempt 0 of ppo does not change after its pilot, however large the clip share there; supersedes D-0263 in the first sentence of its 'wrong if' only

- Date: 2026-12-28T15:31:37Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.5c
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0263

## Context

D-0263 keeps the pooled normaliser on on_hand/capacity, clipped at 10, in attempt 0. The first sentence under 'How we would know it was wrong' says that if T3.5's pilot shows a clip-input share far larger than the cross-check's, the lead decides whether to change attempt 0 before T3.6. Protocol 4.3 forbids that: 'Between T3.5 and T3.6's attempt 0 the configuration does not change. Any change is attempt 1, under 4.2's rules', and T3.6's attempt 0 is the pilot's file by hash. prof-rl found it (event 4297, M2 and condition C) and asks for the sentence to be withdrawn on record before the pilot. Known so far: some input was clipped on 27.2 of 60 days in T3.4's cross-check (R-20261225-004403-5fd625, as D-0263 quotes it) and on 43% of the days in the small pilot on constructed stores (R-20261228-123314-ac2a94, a rehearsal that nobody may cite).

## Options considered

(a) withdraw the sentence and nothing else: a large share is printed and can be the reason for one of T3.6's attempts; (b) name the conflict on T3.5c's page and leave D-0263 as it reads; (c) change attempt 0 now, before its hash, by D-0263's option (b) or (c), which needs a second attempt of T3.4's cross-check with the training seeds 320 to 339

## Decision

(a). D-0263's choice stays: attempt 0 enters T3.5 with the configuration that passed the cross-check. Its first 'wrong if' is withdrawn. A clip share in the pilot that is far larger than the cross-check's is reported with the pilot's input shares and changes nothing in attempt 0. Whoever wants to act on it does so by D-0263's (b) or (c) as a tuning attempt of T3.6, attempt 1 or later, under 4.2's keep rule and inside the 30.

## Why

After the pilot three dev scores and curves of attempt 0 have been seen. A change then, still called attempt 0, would be a tuning step that the 30 attempts do not count, for ppo alone. The protocol stands above a decision of the arm's author, so with (b) two texts in force would say opposite things. For (c) nothing new speaks: the share in the rehearsal is about that of the cross-check, and prof-rl signs leaving the input as it is (event 4297, reading 4).

## How we would know it was wrong

The integrity-auditor finds at ppo's freeze that T3.6's attempt 0 carries another hash than T3.5's runs, or a decision after the pilot changes experiments/ppo/train.py and calls the result attempt 0.
