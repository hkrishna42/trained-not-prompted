# D-0600: D-0310's changed end value: what it left open is fixed before the end-game probe is read

- Date: 2026-12-29T17:24:47Z
- Actor: lead
- Session: S-0445
- Task: T2.9e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

D-0310 fixes in advance that the end value changes to v = 0.50 if the end-game probe of protocol 4.7 fires. The tests of T2.9e (f6cd25ee, D-0566) and the rulings of prof-or (event 5313) and prof-rl (event 5316) found points that it does not settle. There is no run under T2.9, so no result of the probe on the study's worlds is known. Known are scratch figures on constructed stores: events 2971, 2976 and 5089 and D-0555.

## Options considered

(a) settle them when the gate fires; (b) settle all of them now, on the two rulings; (c) write the worlds again with a field for v

## Decision

(b), as events 5313 and 5316 have it. 1. The readings of D-0566 hold: whole units, true mu, S and c under a shift with mu at list price, no arm is told v. 2. The oracle's age-blind twin counts min(I, floor(mu x (S - 1))) units in full and the rest at v. 3. v is one constant of storegym, 0.50 on the branch; the frozen world files stay as they are; the loader refuses the field in a world of the study, constructed worlds may name it; every record made at v below 1 names its v, and no program joins records of different v; a constructed world without the field means the constant. 4. One function gives the room, floor(round(mu x days, 9)), to the simulator, the planners, the brute force and the bound. 5. The reward in the train view carries no write-down on the last day, and the score J keeps it; done once in the train view, the same for every arm; no attempt of any arm adds a charge or credit of its own for the last training day. 6. The identity of protocol 8.6 names terminal_adjustment. 7. In the repeated probe naive and oracle are played again in the changed store and D comes from those runs; the set of end-games, policies, pairs, control and limits is the first probe's, none added and none dropped. 8. If what fires is an end-game that this change cannot touch (non-perishables, order fees), no other end value is tried: the probe is repeated and Hari decides as 4.7 says. 9. Scoring again at v = 0 and 1 follows point 5 (vi) of event 5313.

## Why

Each of these would be a choice after a result once the probe has been read. The frozen worlds stay untouched, and the training goal does not teach any arm to run its stock down before the end.

## How we would know it was wrong

the repeated probe still passes 0.025, or a hand case shows a store's profit above the hindsight bound; then Hari decides as 4.7 says
