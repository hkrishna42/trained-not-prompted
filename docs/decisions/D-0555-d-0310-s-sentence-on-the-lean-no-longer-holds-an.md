# D-0555: D-0310's sentence on the lean no longer holds, and the changed end value is built ahead of the probe

- Date: 2026-12-29T14:26:33Z
- Actor: lead
- Session: S-0445
- Task: T2.9
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

prof-or's review of T2.9a (event 5089) played the red team's end-games again on its constructed stores (scratch figures). heuristic was amended after the attack (D-0261, D-0268): stocking up at the end gains it about 45 an episode and not 5, and its leftover stock that can no longer be sold is about 6 and not 115. So D-0310's reason 'The change of the store would lean towards H2, because the heuristic overstocks' describes an arm that no longer exists. By a rough sum basestock stands at about 0.032 to 0.034 with the control, above 4.7's limit of 0.025, and heuristic at about 0.016. No world of the study has been played.

## Options considered

For the fallback: (a) wait for the probe and build the changed end value only if the gate fires; (b) build it now on a branch, exactly as D-0310 fixed it, and merge it only if the gate fires; (c) change the store now without the probe

## Decision

The sentence on the lean in D-0310 is withdrawn: on these constructed stores no lean towards H2 is shown, and which way the change would lean is unknown until the probe is repeated. Everything else in D-0310 stands: the gate, the limits 0.01 and 0.025, the form of the change and v = 0.50, which is not touched because of these figures. (b): the change is built as task T2.9e on a branch, in the simulator and the reference planners, shown on constructed stores, and merged only after the gate has fired and the way of protocol 4.7 (decision, board, Hari) has been gone.

## Why

Hari must not be told of a lean that is gone. The form of the change was fixed by an argument before any world existed, so building it early opens no choice. Building it after the gate fires would hold up G2 by days, since the oracle's planners have to follow. If the gate passes, the branch is not used and only the work is lost.

## How we would know it was wrong

anything of D-0310's form is altered while it is built, or the branch reaches main before the gate has fired
