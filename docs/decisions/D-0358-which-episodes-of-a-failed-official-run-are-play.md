# D-0358: which episodes of a failed official run are played again, for arms that call no model.

- Date: 2026-12-28T05:43:43Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item C4 of the amendment after G1. **Sections:** protocol 9.4, 10.4, 10.8. **Approval: Hari,** because it decides which episodes exist, H2's included (event 2440; prof-stats r1). **Review:** prof-stats, prof-rl, integrity-auditor. The base text is the integrity-auditor's W1 to W5 (event 2440), as D-0289 settles. The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item C4. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

**Options for the arms that call no model.**

| Option | Verdict |
|---|---|
| (a) keep the finished episodes of a failed run | the harness forbids it, and rightly |
| (b) lose every episode of that run | the loss depends on the grouping. It could remove a whole world from H2 |
| (c) replay the run's other episodes, as often as needed, and require the finished ones to come back identical (**pick**) | these arms are deterministic given the world, the seed and the frozen files (10.8), so a replay cannot be a second look at chance. The analysis checks the identity (7.1) |
| (d) one episode in each run | clean, but 1,200 official runs for `ppo` alone on `P_test`. It is the rule for `pac-A` and `pac-B`, whose 5-second limit reads the clock |

## Decision

(c), with (d) for the policy-as-code arms. For these two, 9.4 has the runner write the day and cause of each fallback, and 10.8 lists an episode that the clock cut and does not count it as reproduced (event 2474). The text of the item enters the frozen documents word for word.

## Why

**The gap.** 10.4 retries "a run or episode". A run of a model arm holds one episode (D-0264). A run of another arm holds many, and the harness lets no claim rest on a run that did not end ok (D-0260). So a crash in one episode takes finished episodes with it. 9.4 says only that "its episodes are reported as not completed", so how many are lost would depend on how the operator grouped the episodes.

## How we would know it was wrong

a replay of any of the eight arms in the second list differs beyond 10.8's tolerance, `hindsight`'s time limit apart. Then that arm plays one episode in each run.
