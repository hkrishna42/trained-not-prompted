# D-0547: What T3.5b's second reviews leave open about models goes into T4.2e, T4.5 and T5.5

- Date: 2026-12-29T03:53:11Z
- Actor: lead
- Session: S-0445
- Task: T4.2e
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Both reviewers of T3.5b pass it in round 2 (docs/reviews/task-T3.5b__prof-rl__r2.md, docs/reviews/task-T3.5b__integrity-auditor__r2.md). prof-rl has two major findings, not blocking: after a shared freeze is made again with other files the runner drops a model's earlier attempts as stale and asks for every day again without a word; and the runner asks again although api_calls, an earlier log or the ledger's hash prove that days are missing from the file. The integrity-auditor has minor ones: the ledger's own api_calls are not read, an official run whose command gives no episodes is played, and MODEL_ARMS lacks llm-A-practice, sft-small and sft-base.

## Options considered

(a) reopen T3.5b now; (b) T4.2e, which changes the same places, has the same two reviewers and closes before T4.3's first paid call; (c) leave them to the auditor's check of each note

## Decision

(b). In T4.2e, tests first, for an arm that calls a model: (1) an earlier attempt at the episode that is stale refuses the run unless the run was started with a decision that names it; for every arm result.json lists the stale attempts and any note that was passed over. (2) A run is refused if the api_calls of result.json or of the run's end in the ledger are above the attempts in a log that no note calls lost from some day on, if an earlier usable log has more days than the one that is played, and if files=lost is said of a log that is there with the hash on record. (3) The run's end in the ledger counts as a sign of a played day through its api_calls. For every arm: (4) an official run whose own command on record does not give the episodes that it is about to play is refused. T4.5 enters llm-A-practice and T5.5 enters sft-small and sft-base into MODEL_ARMS before their first official run, with a test that fails if an arm that asks a model is not in it; T5.5 depends on T4.2e. On prof-rl's question what an amendment during a campaign does to the episodes of models: section 12 has the runs made again that the change affects; a model's episode is made again only under a decision that names the run and has the board's review, and until then neither its days nor its record is dropped. Which freezes an arm rests on stays as the harness has it, since only Hari changes that list. The missing name of the second run in first_attempt, a minor finding, is left to T4.2e's author.

## Why

No model is asked before T4.3, and T4.3 depends on T4.2e, so nothing is at risk meanwhile. A second change of the runner now would be reviewed twice, and T2.8 and T3.3a, whose arms call no model, would wait for it; prof-rl puts its name to the runner for those arms.

## How we would know it was wrong

an official run of an arm that asks a model starts before T4.2e is closed, or a stale attempt of such an arm turns up that no result lists
