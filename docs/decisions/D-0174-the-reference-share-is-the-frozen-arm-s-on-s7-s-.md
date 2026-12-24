# D-0174: The reference share is the frozen arm's on S7's dev pairs (6 dev worlds, evaluation seeds 1000 to 1004), pooled and per training seed 100 to 109; the T3.5 pilot's shares are reported with the pilot and are never the reference. The comparison is descriptive: dev is the train stores on a later, disjoint window with a new draw, not in-distribution, so a test share near the dev share means no more clipping than on that held-out window, and no threshold or conclusion is drawn. Supersedes D-0172 in the reference and its reading only (all four professors and the integrity-auditor, G1 r10)

- Date: 2026-12-24T05:17:48Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0172

## Context

G1 r10. All four professors: '<dev share>' has several possible sources (the T3.5 pilot of attempt 0 on training seeds 0 to 2, the tuning seed's S7 run, and S7's dev runs of the frozen arm on seeds 100 to 109). A kept attempt may change the normaliser and its clip, so the pilot's share can be taken under another clip, and the choice would be made at analysis time. prof-advisor A, prof-stats M2 and the integrity-auditor's question 3: D-0172 and 4.3 call the dev evaluations 'in-distribution by construction'. But dev worlds are the train stores on a later, disjoint window with a new draw (3.3, 3.5) under a trended demand model, so a rarely-varied input can move on dev as on test, and the dev share may contain the artefact. 'Routine' and 'well above' are inferences with no basis and no threshold. prof-or: the dev pairs are the pairs the arm was tuned on, so if tuning favoured configurations that clip less there, the dev share is biased low and test shares read as new more often; this errs towards over-reporting and favours no arm.

## Options considered

(a) the frozen arm's shares on S7's dev pairs, pooled and per training seed, with a descriptive reading and no threshold; (b) as (a), plus a second reference on the final training rollouts; (c) the pilot's shares; (d) pool the pilot's and S7's

## Decision

(a). 4.3 names the source: S7's dev runs of the frozen arm (training seeds 100 to 109 on the 6 dev worlds, evaluation seeds 1000 to 1004), pooled and per training seed. The pilot's shares are reported with the pilot and are never the reference. 4.3 states what dev is (the train stores on a later, disjoint window with a new draw) and reads the comparison descriptively. A test share near the dev share means no more clipping at test than on that held-out window; it does not separate the artefact from clipping training saw. The excess over it is clipping that the new store and window, or the shift level, added. No threshold is set, and the paper prints both shares with the per-seed range and draws no conclusion beyond that. 'In-distribution by construction', 'routine' and 'well above' are removed. One phrase says the reference may lean low, because the dev pairs are the ones tuning selected on. For calendar inputs the same descriptive reading applies, by field: the disjoint dev window can move a calendar input that training never or rarely moved, and the per-field breakdown shows which fields carry the clipping.

## Why

(c) and (d) put a different policy, under a possibly different normaliser and clip, beside the frozen arm's test share. (a) is like for like, since the same frozen checkpoints, normaliser and clip run on dev and test. (b) would support a 'seen in training' reading. But it needs a new trainer record and a definition of 'final rollouts' (which interval, under which normaliser state), adding surface three rounds after the count was introduced, while (a)'s descriptive rule already avoids the inference that (b) would license. A descriptive comparison with no threshold leaves nothing to choose after the data.

## How we would know it was wrong

A C2.1 sentence or a curve prints a reference from the pilot or from pooled runs; or the paper calls clipping 'routine' or 'in-distribution' on the strength of the dev share; or any threshold is applied to the difference.
