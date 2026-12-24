# D-0167: 4.3 defines 'unshifted, unvaried world': no shift level, no S9 variant, and the free pricing regime. S8's constrained-regime episodes count as varied, so pricing_regime is in C by the rule itself. The tier1-v1 held-input and untrained-input shares, and both sentences beside C2.1, are computed on C2.1's own episodes (P_test, free regime); S8's are reported with S8. Supersedes D-0159 in the scope of that term only (prof-or B1, prof-stats M1, G1 r7)

- Date: 2026-12-24T04:23:28Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: D-0159

## Context

G1 r7, prof-or B1 and prof-stats M1. D-0159 and 4.3 use 'unshifted, unvaried world' six times without defining it. S8 runs every frozen tier-1 arm on P_test under the constrained regime inside tier1-v1 (7.5). Its episodes have world_family test, shift and variant null, and only the outcome field pricing_regime marks them (5.1). Read literally, P47 is not fixed by env_spec's rules ('the protocol's call'), so pricing_regime falls out of C, although 4.3, 7.5 and 8.6 list it. Read as intended, every PPO episode in S8 has held_input_days on every day, and 4.3's 'bug' consequence and D-0159's wrong-if fire on the primary campaign by design. Either reading puts a fixed sentence beside C2.1 because of S8, which C2.1 does not use: C2.1 reads P_test under the free regime only. No data and no world-loading run exists.

## Options considered

(a) define the term as no shift level, no S9 variant and the free pricing regime; scope the tier1-v1 consequences, shares and both C2.1 sentences to C2.1's own episodes; report S8's counts with S8; (b) drop pricing_regime from C and count S8 under C_run; (c) leave the term undefined and choose its reading at analysis time

## Decision

(a). 4.3 opens with the definition. S8's constrained-regime episodes are varied for this rule, so pricing_regime is fixed by the rule at 0 in every unshifted, unvaried world and is in C. 4.3's consequences, the tier1-v1 shares and the two fixed sentences beside C2.1 read only C2.1's episodes (P_test, the free regime, seeds 0 to 9). In S8, PPO's held-input days are expected on every day, and they are reported with S8 together with its untrained-input share. 7.5's S8 bullet, 10.10's T2.6 and T3.6 rows, and 11.2's row cite the definition. D-0159's wrong-if reads 'unshifted, unvaried' as defined here. Everything else in D-0159 stands.

## Why

(a) makes the membership rule and the membership list agree, keeps S8's by-design held-input days out of the bug rule, and keeps every sentence beside C2.1 about the episodes C2.1 uses. (b) would bring round 5's normaliser artefact back into S8: a zero-variance pricing_regime goes to the clip. (c) is a forking path, and after the freeze its repair would be a deviation.

## How we would know it was wrong

A sentence beside C2.1, or a tier1-v1 share, includes S8 episodes; or held_input_days is non-zero on any episode with no shift, no variant and the free regime; or T2.6's list or T3.6's check uses another reading of the term.
