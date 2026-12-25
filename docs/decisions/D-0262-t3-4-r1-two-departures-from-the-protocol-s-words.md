# D-0262: T3.4 r1: two departures from the protocol's words in T3.4's library cross-check, accepted by prof-rl for that check only: its checkpoint episodes were played in one process (protocol 4.7), and its environment is a constructed small configuration where 4.3 says 'on train worlds'. Neither reaches T3.5 or T3.6

- Date: 2026-12-25T02:10:22Z
- Actor: rl-engineer
- Session: S-0445
- Task: T3.4
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 4.7: 'Every episode, in every kind of run, starts from the arm's frozen files, loaded afresh in a new operating-system process.' crosscheck.evaluate played every checkpoint episode of the cross-check (8,000 per run, 400 checkpoints of 20 episodes) inside the training process (D-0219). Protocol 4.3's library cross-check: 'an env_spec 14.6 small configuration on train worlds, with 5 SKUs and 60-day episodes'; no train world exists (T2.6), so the check ran on t34-reduced-1, one constructed small configuration (D-0218). prof-rl T3.4 r1 accepted both for this check on the evidence (a new environment, view and Policy per episode, no mutable module state in train.py, a greedy action that draws no random number, tests of episode order and of an unchanged checkpoint), ruled that T3.5's pilot and T3.6's dev checkpoints must use the per-episode runner unless 4.7 is amended, and asked for a decision naming both sections and a request to protocol-author. The protocol goes unchanged to Hari's signature; the lead keeps the amendment list.

## Options considered

(a) record both as departures confined to T3.4's cross-check, with draft protocol sentences for the amendment list; (b) rerun the check through T2.8's per-episode runner, and again on T2.6's train worlds once they exist; (c) leave the record as it is

## Decision

(a). Scope: the cross-check runs R-20261225-004403-5fd625 (cited) and R-20261224-205238-e21ee5 (its scratch attempt), and nothing else. T3.5's pilot and its flatness checkpoints, and every T3.6 tuning attempt, play dev checkpoints through experiments/evaluate.py (T2.8, D-0240), one process per episode, unless 4.7 is amended first; crosscheck.evaluate does not serve them. The draft sentences for 4.3 and 4.7 are in docs/review_responses/T3.4-round1.md for protocol-author, through the lead's amendment list; the paper's deviations list (protocol 12) names both.

## Why

The check asks whether two learners agree, which one constructed world shaped like a train world tests; T2.6's worlds would hold it behind T2.4 and T2.6. In-process evaluation carried nothing from one episode to the next here, by the evidence prof-rl lists, and T2.8's runner gives the same profit and four counts as crosscheck.evaluate for a saved checkpoint (test in test_ppo.py, D-0240), so a process per episode would have cost hours for the same numbers. (b) costs a rerun for no gain the reviewer asks for; (c) leaves the record describing something other than what was done.

## How we would know it was wrong

A T3.5 or T3.6 run scores a dev checkpoint in process without an amendment to 4.7; Hari or a board member rejects either departure for this check (then it is rerun through the per-episode runner, or on T2.6's train worlds, with new training seeds 320 to 339, and both results are reported); or the deviations list omits either.
