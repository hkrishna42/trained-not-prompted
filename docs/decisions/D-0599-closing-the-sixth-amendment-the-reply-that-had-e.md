# D-0599: Closing the sixth amendment: the reply that had ended a run is no difference for the retry's stop, and how the words of the last looks are joined in A7, A11 and stop 10

- Date: 2026-12-29T17:24:31Z
- Actor: protocol-author
- Session: S-0445
- Task: T2.9
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

The last looks at bd6d3b02 (events 5308, 5310, 5311, 5312) give words for the same places, and the lead has ruled how two of them are joined. For an arm that calls a model the retry of A11 stops at the first day on which the hash of the prompt, the request or what the wrapper made of the reply differs from the log. If an error in the wrapper ended the run while it read a reply, that reply is on file with an error in the place of its outcome (llm_client.py, _call and on_file), it is not asked again, and the repaired code makes something of it. By the letter every such retry would stop there, and the point after it, on which all reviewers agreed, says that what the repaired code makes of such a reply follows from env_spec 6 and 14.2.

## Options considered

(a) Leave the ruled words and let the two points stand against each other. (b) Say in the later point that this is no difference in the sense of the check. (c) Drop the comparison of what the wrapper made of a reply.

## Decision

(b), in one half-sentence, for that one reply and no other. The rest is joined as the lead ruled: the stop is that of the integrity-auditor for every arm, with the way on of prof-rl for an arm without a model; the test on a train world is described in 7.1, stop 10, and 10.4 points to it; the finished dev episodes are all of them, with the words of prof-rl on llm-A-practice, and if there are none the decision says so. The sentence that the paper prints where the two results differ is that of prof-stats.

## Why

(a) would lose the episode in the very case for which A11 was asked: a fault of ours in reading a rival's reply. (c) takes out a check that the integrity-auditor asked for. With (b) every other reply on file is still held against its logged outcome. The reply that ended the run is seen by the two reviewers in the decision on the fault, and the test that fails before the repair and passes after it shows what is made of it.

## How we would know it was wrong

A repair makes something of the reply that ended the run that env_spec 6 and 14.2 do not say, and nobody sees it; or the integrity-auditor or prof-rl says that a condition of theirs is not met by this half-sentence.
