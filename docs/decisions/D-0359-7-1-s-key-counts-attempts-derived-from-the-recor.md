# D-0359: 7.1's key counts attempts, derived from the recorded command; the replay after a programming error is a third kind of note. D-0272 stands and is extended.

- Date: 2026-12-28T05:43:45Z
- Actor: lead
- Session: S-0445
- Task: T1.11
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Item C5 of the amendment after G1. **Sections:** protocol 7.1, 10.8, 10.10. **Approval: Hari,** as a rule of the analysis code, which is frozen later. **Review:** prof-stats, prof-rl, integrity-auditor. **Reason:** D-0272. A key that counts completed episodes does not see an episode that was started, read and dropped. **Effect:** none if nobody takes a second look. **Known:** no official run exists. **After round 4:** 7.1 and 10.8 say what holds for an arm whose runs stay after a repair of a reference arm (4.5, B2; events 2555, 2556). The exact old and new text, the reason, the hypotheses it touches with the expected effect, the reviewers and what was known when it was written are in docs/review_responses/T1.11-amendment-1-draft.md at 6018030204e41222850e602466619db53bd88bad, item C5. No official run existed and no test or shift result was known. Hari's approval of the amendment is ledger event 3465.

## Options considered

Leave the signed text as it is; or the text of the item.

## Decision

The text of the item enters the frozen documents word for word. The draft's own words on what it settles go on: These wordings go past D-0290 (event 2469): 10.4's last bullet also names 10.6; 10.8's note also covers failed reruns and each run's status, and gives the head hash of the clone's ledger in place of the hash of each file (event 2485); the clone is kept until release; and files that git does not hold come from the lab's store. **10.8's sampling rule, signed with G1, changes in three ways.** The old rule draws `max(3, ceil(n/10))` of all `n` official CPU runs together, once, with a seed fixed by `tier1-v1`'s last run. It does not say which campaigns count, or when. *First, the draw is by arm* (prof-stats, event 2477): `ceil(n_a/10)` of each arm's `n_a` runs, so never less than a tenth of them. *Second, it is made from three sets, each with its own seed* (integrity-auditor, event 2480; D-0293): `tier1-v1` without `pac-A` and `pac-B`; those two in `tier1-v1`; and `shift-v1`. With one draw, G3 would wait for the policy-as-code runs, and no shift episode would be replayed, on which H4 rests. *Third, which runs can be drawn is fixed* (integrity-auditor, events 2478 and 2480; prof-stats, event 2485): the runs of the set that ended ok and are not stale, as the ledger stands when the set is closed. The seed comes from an event after the closing note. Whoever knows the seed and can still choose the runs could choose the sample. The cost, in the auditor's words: "about 3,800 runs for each of the two arms in `shift-v1`, so about 380 reruns each (my arithmetic from 7.1's formula: 30 x 12 x 10, plus 240). The CPU time is not known." Reason for the first: `pac-A` and `pac-B` play one episode in each run, 480 runs in both price regimes, and the other arms might have 31 together. One draw would be 52 of 511. The chance that it holds no run of `heuristic` would be about four in five, the same for `pto`, and about one in nine for `ppo`. These run counts are prof-stats' own, from 4.1 and S8. They are an assumption, since T3.7's brief is not written.

## Why

D-0272. A key that counts completed episodes does not see an episode that was started, read and dropped.

## How we would know it was wrong

a noted single retry, or a noted replay, stops the analysis on constructed run folders, or an unnoted one does not.
