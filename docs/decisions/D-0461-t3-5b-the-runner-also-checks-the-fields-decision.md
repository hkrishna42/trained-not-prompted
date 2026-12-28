# D-0461: T3.5b: the runner also checks the fields decision, answer and broke of a note

- Date: 2026-12-28T15:19:20Z
- Actor: llm-engineer
- Session: S-0445
- Task: T3.5b
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Protocol 7.1 gives three conditions for these fields. The question that answer names has Hari's answer before the note is filed. The decision that decision names is in the ledger before the note, and a RETRY 10.4 note needs it from the second failure of an episode on. The episode that broke names is one at which the cited run failed. A note that breaks one of these does not count, and a run whose note does not count has no note. The tests of T3.5b hold the other conditions of a note and use these fields only as they should be.

## Options considered

(a) Check all three with what the ledger and the run's own files say (pick). (b) Check only that the field is there, and leave the rest to the analysis (T3.7f) and to the integrity-auditor's check of the note. (c) Check nothing of them.

## Decision

(a). answer: an answer event for that question before the note, by Hari or signed by him. decision: a decision with that ID before the note. broke: named among the episodes that the note leaves out, and one at which the run failed, which is its first episode without a record or, if its episodes.jsonl is not on record, any. The second failure is counted by episode over the attempts that count for the runner; runs that a REPLAY note cites are left out, because what failed there is no failure under 10.4. Not checked: the cause, what the decision says, and whether it was reviewed and approved.

## Why

The runner is the last place before days are drawn anew where a wrong note costs nothing. All three conditions can be read from what the runner has read anyway. The cause and the worth of a decision are judgements, and 7.1 gives them to the integrity-auditor.

## How we would know it was wrong

The runner refuses a retry whose note the analysis would take, for instance because the two count an episode's failures differently: 7.1's stop 3 counts by key, and so does this.
