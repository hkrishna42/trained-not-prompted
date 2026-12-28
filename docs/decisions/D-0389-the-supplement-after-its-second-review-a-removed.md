# D-0389: The supplement after its second review: a removed file gains nobody anything, a model's last lost days are asked anew after any end of a run, and what shows that a score had been read

- Date: 2026-12-28T08:18:52Z
- Actor: lead
- Session: S-0445
- Task: T2.9b
- Reversible: yes
- Needs Hari: yes
- Supersedes: n/a

## Context

Second review of T2.9b's supplement at 60e03bc (events 3727, 3733, 3734, 3736): prof-or passes, the other three ask for changes and give words. D-0381's rule on which failures use up the retry stands. Five gaps are left. (1) After a provider outage a model's last days without any reply are asked anew, but after a signal, a lost machine or a budget stop they stay lost, so stopping a run during an outage leaves a model worse off. (2) A lost file sends the episode back to day 0 even if the run before it still has its file; a shortened file is not noticed; two lost files or two served-model mismatches make an episode missing without Hari. (3) A person can remove the file of a model's episode, and the days that were seen are then drawn anew; the session logs are searched only from the second failure on. (4) The supplement says that the ledger shows a reading of scores if any analysis run read the block before the later closing note. 7.1's checks are such a run and come before every closing note, so the condition is always met. (5) It does not say whether a note that was corrected before any reading binds, nor whether the entries of an earlier note are tried one at a time or together, which can decide a yes. No official run exists and no arm has a score.

## Options considered

1. From where a model's calls are new after a run has ended. 1a: only after an outage from the first of the last transport fallbacks (event 3704). 1b: after every end but a served-model mismatch (prof-rl, event 3733).
2. A lost file. 2a: back to day 0, logs searched from the second failure on. 2b: the latest run before it that still has a file takes its place (prof-rl); the logs are searched before every retry whose note says files=lost (integrity-auditor, event 3736); a call that the provider's record has and the file lacks makes the file count as lost from that day on (prof-rl), and where the provider shows only totals for a key, these are compared; a decision that leaves an episode missing is always reviewed and approved like one on leaving a retry out.
3. A file that a person or an agent removed or changed. 3a: the integrity-auditor's words: no retry, and for every claim the episode counts as lost to the own errors of the arm that the claim favours. 3b: no retry; the closing note gives the cause file-removed; a claim that involves the episode's arm has to hold also with the pair back in the set and the episode at its arm's lowest NS if the claim favours that arm, and at its arm's highest NS if it favours the other.
4. What shows in the ledger that a score had been read. 4a: any analysis run that read the block. 4b: an analysis run that gives scores or profits of the block, had begun before the later note and did not refuse; 7.1's checks give none (prof-stats, event 3734, V1).
5. Earlier closing notes. 5a: as worded at 60e03bc. 5b: a note that was corrected before any reading binds nothing (V2); all entries of an earlier note that still bind go in together, as one more outcome (V3), and the same holds for a note under which the analysis stops, without the entries that the runs' own records contradict (the integrity-auditor's M6).

## Decision

1b, 2b, 3b, 4b, 5b. protocol-author places the reviewers' words, and prof-rl, prof-stats and the integrity-auditor read the changed blocks. D-0381 stands beside this; event 3704's rule is widened by 1b. Hari approves it with the rest of the supplement.

## Why

1b: no reply was seen on those days, and one rule for every end leaves nobody a reason to stop a run; it works against our claim H1, never for it. 2b and 3b end the last way in which a person could give a model's episode a second try or take its pair out of the comparison. 3b and not 3a, because the claim may favour the arm whose episode is there: the other arm then has no result on that pair, and no difference can be worked out. With 3b each claim meets the value that hurts it most within what was observed, and the code for an arm's own errors needs only the highest value beside the lowest. 4b: otherwise a slip that is put right before anybody saw a score would bind every claim, and the paper would print a false sentence. 5b: together is what the earlier note said. None of the five gives an arm an advantage.

## How we would know it was wrong

A reviewer shows that somebody who has seen how an episode goes can still gain by stopping a run or by removing or changing a file; or a claim is barred although a disk failed and nobody did anything; or two people who code Y2.1 from its text get different outcomes for the same notes.
