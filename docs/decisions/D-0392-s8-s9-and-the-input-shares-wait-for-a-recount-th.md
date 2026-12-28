# D-0392: S8, S9 and the input shares wait for a recount that the ledger shows, and a fault in a held input is released only by a decision that names its cause and its episodes

- Date: 2026-12-28T08:47:34Z
- Actor: stats-analyst
- Session: S-0445
- Task: T3.7d
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

4.3 and 8.6 have the paper say what a frozen policy saw in S8 and S9 and on how many days an input left its fixed value. T3.10 counts those days again. If a count is not the one that the design gives, somebody has to say whose fault it was before a figure stands. prof-stats ruled on this in D31, D32, D35, D36, D38 and D39 (events 3534, 3588, 3594, 3644, 3706).

## Options considered

(a) Print the figures and leave the check to the reader of the decision. (b) Refuse the whole run while anything is open. (c) Hold back the part alone: a row in the table of what waits says why, and one entry of the configuration, held_fault, lets its figures through.

## Decision

(c). The configuration's recount and recount_models name the integrity-auditor's note or a decision for each part and campaign; the code checks that it was filed after the block's last closing note and names the runs. For S9's three cost variants each episode is set against the same one without the change: ppo and naive have to have played alike, and the profits to differ by that cost, to within 0.01 USD. held_fault holds a decision, its cause and its episodes. It releases a part only if the cause is on the policies' side (the feature map or the runner), if it names every episode that differs, and if each of them can come from that side: on the first day on which a SKU differs, the action itself differs. naive reads no cost, so a difference there is released by nothing (10.6), nor is one in money alone. An entry that names an episode in which nothing is wrong is refused.

## Why

Under (a) a figure of a broken run could reach the paper with a note beside it. Under (b) one late recount would hold up the confirmatory tests, which do not read these counts.

## How we would know it was wrong

a variant changes an input that the policies do read (the comparison of the play would then find it), or the auditor's count and the runner's differ after a release.
