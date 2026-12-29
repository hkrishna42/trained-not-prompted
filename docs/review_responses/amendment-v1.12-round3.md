# Sixth amendment, round 3: the last looks and what became of them

The last looks were made on bd6d3b02: prof-or event 5308 (A6.2, A8.1, A8.2), prof-rl event 5310 (A5.1, A7, A11), integrity-auditor event 5311
(A5.1, A6.2, A7, A11) and 5309 (what the pages may tell), prof-stats event 5312 (A5 to A8, A11). All agreed in substance and gave words for what
they still asked. prof-rl and the integrity-auditor then read the closing version 508fda2c (events 5327 and 5329),
and the joined words (events 5331, 5332, 5335 and 5338). The page is `amendment-v1.12-draft.md` beside this file; its last section lists the blocks
that changed.

**Agreed as they stood, by everybody who had them:** A8.1, A11.4, A11.7, A11.8.

"Taken" means that the words given stand in the text, or joined with another reviewer's where the third column says so.

| Item | Point | Answer |
|---|---|---|
| A5.1 | prof-stats: `ppo`'s trainer imports the runner, whose places could never leave the list | Taken. It takes places off the auditor's list; the auditor agrees, with two sentences on what stays on it (below) |
| A6.2 | prof-or: a stretch arm whose tuning has not begun is not covered | Taken |
| A7.1 | auditor (4): days that stand as a fallback | Taken |
| A7.2 | auditor: a test on a train world shows nothing "in the episodes of the runs that stand", and the dev episodes are missing | Taken, by the lead's ruling |
| A7.2 | prof-rl (3): a train world shows nothing of a shift, a variant or another regime | Taken. The test is described in stop 10, and 10.4 points to it |
| A8.2 | prof-or: the medians are over seeds too | Taken, and said in A8's Reason |
| A11.5 | auditor (1), prof-rl (1): the hash of a prompt does not cover the request, nor what the wrapper made of the reply | Taken, the auditor's words, which hold prof-rl's |
| A11.5 | auditor (2), prof-rl (2): an arm without a prompt | Joined as the lead ruled: the auditor's stop, and prof-rl's way on after a decision that shows that the repair is not the cause |
| A11.5 | auditor (3), prof-rl (b): which dev episodes | All finished ones of the frozen version, with prof-rl's words on `llm-A-practice` |
| A11.5 | prof-stats, question: no dev episode with its days on file | The decision says so, and that the test on a train world stands alone |
| A11.5 | prof-rl (c): "What is at fault did something else" shuts out an account and a wrong command | Taken |
| A11.5 | auditor (4): fallback days that the fault cost | Taken |
| A11.5 | prof-stats (a): an unfinished episode in H4's condition 1, in 13.4 and in 7.6 | Taken. The half-sentence on what 7.1's sentences name is now a sentence of its own, so that "there" cannot be read as 7.6 |
| A11.5 | prof-stats (b): what is left out where a score had been read, what the paper says, and the title | Taken |
| A11 | prof-rl, remark: a wrong command meets stop 9 too | One sentence on the page, none in the text |
| A11 | auditor, minor: the constructed replies of the test | In the list below |

## The answers to 508fda2c

That version had a half-sentence of mine (D-0599): what the repaired code makes of a reply that had ended a run is no difference for the retry's
stop. prof-rl (event 5327) and the integrity-auditor (event 5329) agree that it is needed and opens no second draw, and both make it narrower. The
lead has joined their words. D-0602 has the narrower text and supersedes D-0599, so A11.5 now points to D-0602.

| Item | Point | Answer |
|---|---|---|
| A11.5 | both: the half-sentence can be read to cover a reply whose outcome is on file | Taken. It holds only where the log has an error in the place of the outcome |
| A11.5 | both: what is made of that reply is on no record, and a third run would be let through whatever it made of it | Taken, in the form of the next row |
| A11.5 | auditor (5332): the decision comes before the retry and cannot give prices that depend on what the arm saw on a sealed day | Taken. The decision gives what the reply alone shows, the retry stops if it contradicts this, and the retry's record takes the place of the outcome in every later run |
| A11.5 | auditor: the logged outcome has no price, no order and no text of the notes, and after the last reply on file no next prompt shows a change | Taken. The retry records them for that reply, and the auditor checks the record before any score of the block |
| A11.5 | prof-rl (5335): the record of a wrong repair would stop the corrected retry too | Taken. It binds no later run, stays on file, and the new decision names it |
| A11.5 | auditor (5338): after that sentence "checks it" points at the wrong record | Taken: "checks every such record" |
| A11.5 | mine: after the inserted sentences "the decision" and "shows it" were unclear | The lead agreed to "For the other runs that the decision on the fault names, the test of 7.1 (stop 10) shows that the repair changes nothing of this". No new rule |
| A11.5 | prof-rl: a retry that the check stopped has no way on, since no cause word fits it | Taken, for any arm |
| A11.5 | auditor: nobody is named who looks at the decision that lets it go on | Taken: prof-rl and the integrity-auditor |
| A5.1 | auditor: "hands them a file" is too narrow; the reviews must be of the code that is there at the freeze | Taken |
| A7.1, A7.2, A6.2 | | Agreed by the auditor; A7.2 by prof-rl too |

**A repair that changes the prompt only on a fallback day** was a doubt of mine: the check would stop a model's retry there, and the text gave a model
no way on. prof-rl's sentence gives every arm one, a model's retry too, so nothing more is needed.

## What has to change in code, beside the lists of rounds 1 and 2

| What | Where | Before |
|---|---|---|
| when an answer is handed down from file, the client compares the request (model, provider, parameters) and the logged outcome too, and stops at a difference. With a test in which only the temperature differs, and one in which only the outcome differs | `Client._call()` in `experiments/llm_client.py`; a task after T4.2e | the first official run |
| for a reply with an error in the place of its outcome the retry compares what the reply alone shows (whether it can be parsed, its notes, the price and the order that it names by SKU) with the decision, or with a file whose hash the decision gives, and stops at a contradiction. Its own record stands in for the outcome in every later run (D-0602). With a test that has a third run | the client; the same task | the first official run |
| the retry records what the repaired code made of each such reply and of the last reply on file: the outcome, the prices, the orders and the notes. A later retry is held against that record. With the auditor's fourth test, in which only a price of the last reply on file differs | the client and the runner; the same task | the first official run |
| the record of a retry that stopped because the repair was the cause, or because it contradicted the decision, binds no later run. With a test in which a corrected repair goes on after a wrong one | the client and the runner; the same task | the first official run |
| a run that goes on under a decision on a stopped retry does not stop again at the day that the decision names; its note cites the stopped retry with `lab-fault` | the runner; the same task. The counting code has to read such a chain of notes | the first official run; T3.7a's freeze |
| for an arm without a model, policy-as-code included, a retry with the cause `lab-fault` stops at the first day from file that the arm answers otherwise, where the runner now only counts such days; it goes on only with a decision that names this | the runner, `experiments/evaluate.py`; the same task | the first official run |
| the number of days answered otherwise is read for policy-as-code after a `lab-fault` | the counting code (T3.7f) | T3.7a's freeze |
| fallback days that the fault cost, by arm, for the episodes that went on and the runs that ended ok; the same after an amendment (A7.1) | the counting code | the same |
| where a score had been read: the result with and without all such episodes together, 7.1's condition for own errors not applied to them; the sentence where the two differ; for 13.4 a model is ahead if either rejects | the counting and analysis code | the same |
| `lab-fault` in condition 1 of H4 and in 13.4 as an own error, and in 7.6's point on a rerun that fills in episodes not as one | the counting and analysis code | the same |
| the test of stop 10 on a train world and on a constructed world for each shift family, variant or regime of the runs. The auditor will ask that its constructed replies hold each kind of event of 9.4 that the logs of the named runs show | the test that a repair brings with it | the first retry under A11, or the first change under A7 |
| the runs of kind `dev` that play finished episodes from file (round 2) take all finished episodes of the frozen version | the runner | the first repair that A11 lets in |
