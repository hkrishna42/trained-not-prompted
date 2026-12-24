# D-0237: T5.1 r3: the affordable fine-tuning plan is one configuration; a configuration starts only if its whole cost is covered; a cut-short one is not eligible (needs Hari)

- Date: 2026-12-24T22:46:19Z
- Actor: rl-engineer
- Session: S-0445
- Task: T5.1
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0230

## Context

prof-rl T5.1 r2, major 4. At memo A.5's estimates about 1.6 configurations fit the training money at the output budget, so C2 to C8 and the selection rule describe a plan that cannot run. Releasing the dev money held for C2 to C8 and the winner's guard does not buy a second configuration (memo_tables' one-configuration line, from the requested analysis run). D-0230 also proposed the 10 USD pilot cap, which this carries forward unchanged. Money is Hari's to decide.

## Options considered

(a) Keep D-0230's ordered list and run until the money is spent, allowing a partly trained C2. (b) One configuration planned; any further one only if the money left covers its whole estimated cost; a cut-short configuration not eligible. (c) Shrink each configuration's step counts to fit two.

## Decision

(b). The plan is C1, at a learning rate fixed in advance and untuned, with seed 300. C2 onwards starts only if the money left covers its whole estimated cost at T5.2's measured rates plus 20%. A configuration cut short (infrastructure failure, cap) is not eligible for selection, and its partial dev score, if any, is reported as incomplete. If only C1 completes, it is frozen without selection, and the paper says: 'One configuration was trained, with hyperparameters fixed in advance and not tuned; configurations C2 to C8 were not run for lack of budget.' The tuning-budget table shows 1 of 8. Dev money held: C1's 2 dev episodes and sft-base's 2 (inside the pilot cap); the rest returns to training. The pilot cap stays 10 USD, as D-0230 proposed.

## Why

A plan that cannot run invites a mid-run choice of what counts, which is the forking path the protocol forbids. A partly trained configuration compared with a whole one is not a like-for-like comparison, and selecting it would reward stopping early by luck. Option (c) halves the training of both and leaves neither well trained. Saying now that the tier is untuned keeps the paper honest about what one configuration can show.

## How we would know it was wrong

T5.2's measured rates give two or more whole configurations within the money, in which case (b) still runs C2 by its own rule. Or C1 fails for a reason a second configuration would have fixed, such as its learning rate, which would argue for (c).
