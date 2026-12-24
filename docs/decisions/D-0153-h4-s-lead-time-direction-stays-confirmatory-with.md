# D-0153: H4's lead-time direction stays confirmatory, with its built-in lean towards a decline stated now in H4, 8.6 and env_spec L20; the dev bite check also runs lead time +4, so D-0116's wrong-if can be read (prof-rl G1 r5 major; prof-stats G1 r5 m3)

- Date: 2026-12-24T03:34:46Z
- Actor: protocol-author
- Session: S-0001
- Task: T1.8
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-rl G1 r5 major: env_spec L20 and L23 argue only that H*'s gap to the oracle shrinks under 1-day lead times. They omit that H* counts stock on order by formula (protocol 4.10, IP = on_hand + pipeline) and so handles an outstanding order at any lead time, while PPO trains where no order is ever outstanding at an observation and cannot have learned to count one. Under D-0152 PPO holds the never-varying pipeline input at its training value, so in a lead-time shift world it sees low on-hand and orders again. Part of H4's lead-time decline is therefore built into the nominal design, independently of any preprocessing artefact. prof-rl asks whether the direction stays confirmatory or is reported with the caveat fixed now. prof-stats r5 m3: D-0116's wrong-if (+5 and +6 change nothing +4 does not) cannot be observed, since 8.9 runs the oracle only at the outermost level. No data, no world and no official run exists.

## Options considered

(a) keep lead time up as one of H4's nine confirmatory family-directions, state the lean in H4 and in a fixed 8.6 sentence, and add the other side to L20; (b) demote lead time up to secondary (H4 with 8 family-directions, alpha 0.025/8); (c) keep it confirmatory without a fixed caveat. For m3: (i) add d_L = +4 to the dev bite check, oracle only, 6 dev worlds, seed 1000; (ii) restate D-0116's wrong-if by a superseding decision

## Decision

(a) and (i). H4 gains a bullet: the lead-time direction leans towards support by design, and stays confirmatory. 8.6's sentence of D-0152 carries the lean beside the result. env_spec L20 gains the other side of D-0116's argument, labelled an argument, not a finding, and states that no world has books showing a lead time above 1 day (D-0154). 8.9 runs the oracle at lead time +4 as well as at the outermost level, reported only.

## Why

RQ3 asks how wrong the simulator can be before its trained policy stops paying. A simulator whose lead time is wrong yields exactly a policy that never saw stock on order, so the test measures the thing asked, and the lean is a property of that question in this store, known before data. H1 is kept confirmatory with an expected result on the same ground (section 1). (b) would choose the confirmatory set by the expected direction of one test, which is itself a forking path, even before data; it would also drop the only operating shift visible at day 0, lower H4's count of supported family-directions in a predictable direction, and change alpha for the other eight. (c) would let a reader take a partly built-in decline for evidence about the learner. (i) costs six oracle episodes and makes D-0116's wrong-if observable; (ii) would only reword an untestable claim. Neither changes the grid, which never narrows.

## How we would know it was wrong

The paper reports lead time's H4 result without the fixed lean sentence; or the bite check shows +4 and +6 move the oracle's mean order quantity by the same amount, in which case the paper says the added levels did not change the oracle's behaviour beyond +4 (D-0116's wrong-if), and the grid stays as sealed.
