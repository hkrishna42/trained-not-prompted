# D-0309: Whose words hold for the red team's six findings on the simulator: a secret part in the world key, a ceiling for k, the arm in a process of its own, and a gate with sizes for end-games

- Date: 2026-12-27T22:50:52Z
- Actor: lead
- Session: S-0445
- Task: T2.9a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The red team attacked the simulator on made-up stores before any world of the study exists (event 2922, scores in event 2936). The books hold. Six findings need a rule: (1) the world key is a public hash of the store, window and draw, so code can rebuild every future shock from the opening sales history; (2) an arm's code shares the simulator's process and can read or change it, although protocol 4.1 asks for a process of its own; (3) buying stock before the last weeks gains profit, so the gate of protocol 4.7 fires on gains as small as 0.0006 of the score; (4) a dispersion k above about 1e16 fails without a sign; (5) arms that already price high do relatively better when costs rise, which no arm can see; (6) the loader accepts a book cost above the list price. integrity-auditor (event 2926), prof-or (2928), prof-stats (2929) and prof-rl (2930) ruled, each before reading the others. All four then checked the lead's join and asked for repairs (events 2935 and 2937 to 2941), which are in. No M5 sales or price value has been read, no world of the study exists, no key of a real store has been worked out, and no arm has a score on a world of the study. The figures of events 2922 and 2936 on made-up stores were known when the rules on end-games were written; the sizes of the gate were fixed in events 2929 and 2930 before the scores of event 2936 were opened.

## Options considered

(a) Leave the points to the authors of T2.6, T2.9 and T3.6 and disclose them later as deviations. (b) Change the store's end value now, before the gate has been run on the study's worlds. (c) The words of the member whose field it is, joined by the lead and checked by all four: V18 to V20 before T2.4 reads M5, X1 to X6 in a later text of their own, and the store's end value stays unless the gate finds more than 0.025.

## Decision

(c). docs/review_responses/T2.9a-words.md, second version, is part of this decision. V18 (a secret part in the world key), V19 (k_max = 1,000,000) and V20 (a book cost above list is refused) enter T2.6d's text. X1 to X6 (the arm's own process; what a model-written file may do; the tail of 28 days, the gate with its sizes 0.01 and 0.025 and its second condition; the keep rule's second condition; S15; the sentences on the cost and elasticity shifts) get a text of their own, task T2.9b. V18, V19 and X4 go to Hari for approval, and Hari is told of the gate's change with the red team's figures. This decision replaces the wrong-if clause of D-0053 by X3's gate; the rest of D-0053 stands. The secret part is drawn only after Hari has approved V18, by run-operator in a registered run, and a decision records its hash before T2.4 starts. The red team tries prof-or's change of the end value on made-up stores now, so that it is ready if the gate fires; that change is reserved for Hari.

## Why

Findings 1 and 2 would let an arm score by reading the future or the simulator, and the static check does not stop it. Both repairs close the route in code and not by audit alone. The public key was chosen so that anybody can recompute it; the secret part keeps that, since it is published with the paper. For finding 3 a gate without a size fires on gains that no comparison in the study could notice, and a change of the store before the gate has run on the study's worlds would be made on invented stores only. Splitting the text keeps the points that T2.4 needs from waiting for the points that it does not need.

## How we would know it was wrong

The red team's search still finds a key with the generator's rule and public inputs. Or a scored episode is found in which an arm's code ran in the simulator's process, or was handed the world's name, path, key, seed or length. Or a file with the secret part, or its text, turns up in a log, in the repository or in a brief before the last official run. Or the gate finds an end-game above 0.025 on the study's worlds: then the store's end value changes, with Hari's approval, before G2. Or T3.9 finds an end-game in a tuned arm that the keep rule's second condition should have refused.
