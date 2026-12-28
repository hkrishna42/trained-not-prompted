<!-- task:T2.9b | reviewer: prof-rl | verdict: revise | 2026-12-28T07:31:29Z | S-0445 -->
Round 4, on the supplement (event 3670), not on the text in force.

**Whose words.** Y5's words are not mine: events 3570 and 3619 come from another prof-rl context, so I could review them. Two things are mine. X1.9's rule on a retry whose process the system ends (protocol 9.4, in force) is mine, and Y5.4 adds one sentence to it. Y6.3 is taken from my event 3255, and the paragraph on a second training campaign that Y6.2 extends began with my event 3225. I give no judgement on Y6.3 and leave it to the integrity-auditor. Y6.1 and Y6.2 are prof-stats' words, and I judged them.

## Evidence checked
- `docs/review_packages/T2.9b.md`, section Round 4. `docs/review_responses/T2.9b-supplement.md`: Y5, Y6, Y9, Y10's rows for T3.5b and T4.6, and "For Hari". The other items I only read. `git log` gives c27c2eb as the page's last commit, and `git diff --stat c27c2eb HEAD` on it is empty.
- The pair before/ and after/ in the scratchpad: the env_spec diff in full; the protocol's list of changed places; and in after/protocol.md, in place, 4.5 (validity failure), 7.1 (keys, notes, stops 1 to 12, training runs, repeats, missing episodes), 9.4 (table and other arms), 10.4, 10.5, 10.8, 13.2 (models without a result), 13.4, and 10.10's rows T3.5b, T4.6, T4.2d. env_spec 14.5 in part.
- Ledger events 3565, 3570, 3582, 3619, 3650 and 3670. D-0376, its options.
- Code, read only: `experiments/llm_client.py` (`call`, `_call`, `_attempt`), `experiments/evaluate.py` (`child`, `converse`, line 409), `experiments/llm_replay.py` (`prompts`), `analysis/records.py` lines 540 to 566.
- `./h check`: 16 lines, all PASS. `./h run list --kind official`: empty, so no arm has been on a test world.
- No M5 value was read. No world key, hash or draw of a real store was worked out. No score of any arm on a study world was read.
- Before filing I opened no other reviewer's report of this round. I saw the file names of the integrity-auditor's in a folder listing, nothing more.

## Findings

- [major] **1. Y5.1, arms that call a model: a day without a reply is not said to be on file.** The text says "what is on file is the reply in the call log. The runner hands it to the arm's code without a call". A timeout has no reply; neither has a transport fallback below the outage limit. The general sentence names fallback days for policy-as-code only. By the letter such a day is either asked anew or not provided for.
  - Asked anew, breaking off gives a second try at a timeout, which 9.4 calls the model's own behaviour. The new reply then changes the store, the next logged prompt has another hash, and the runner stops: an honest retry is refused.
  - The log already holds what is needed. `_call` sets `counted_as` on the day's last line for every outcome, and `llm_replay.prompts` rebuilds the day from it. A transport error whose 30-second retry had not been made has no `counted_as`; that day is not on file.
  - WORDS, in place of "For an arm that calls a model, what is on file is the reply in the call log. The runner hands it to the arm's code without a call, checks that the prompt has the logged hash, and stops if it has not.":
    "For an arm that calls a model, what is on file is its call log. A day is on file once its call has ended as 9.4 counts it: with a reply, or as a timeout or a transport error for which no reply came. The runner hands that outcome to the arm's code without a call, checks that the prompt has the logged hash, and stops if it has not. A day whose call had not ended is asked anew."
    And in the sentence on the retry's own log, "carries the replies from file too" becomes "carries the lines from file too".
  - Direction: none by design; it closes a second try for a model.

- [major] **2. Y5 closes the second try, but not the second break.** 10.4 keeps "if it fails a second time, the episode is reported as not completed and is missing". Whoever ends a model's episode twice removes it from H1. The call log shows how the episode goes, and a signal leaves no trace of its sender (event 3570 says both). So a person can still remove a good model episode after seeing it, which leans towards `ppo`. S5 shows such a loss but does not decide the test. The page tells Hari "nobody gains by stopping a bad run"; stopping a good one twice still pays. The gap is older than the supplement, but Y5 now makes the limit needless: when the days stand, a further run gives nobody a new look. A budget stop already has no limit, for the same reason.
  - WORDS, a new point under "The days that were played stand", after the one on lost files:
    "**Which failures count.** A loss of the machine or process, an out-of-memory or a disk failure does not count towards the one retry if the episode goes on from its file. It then goes on in a further run, with its own RETRY 10.4 note first, until it ends. A provider outage, a served-model mismatch and any failure after which the episode is played from day 0 count."
  - WORDS, in 10.4, "if it fails a second time" becomes "if it fails a second time, as counted above".
  - WORDS, 7.1, at the end of stop 3: "; an attempt that ended in a failure which 10.4 does not count, by the cause and the files that the next note names, is left out of both numbers". In stop 4, "unless it has failed twice" becomes "unless it has failed twice, as 10.4 counts".
  - It needs a small change in `analysis/records.py` (line 555 counts every attempt but a budget stop), for T3.7f or a task of its own. The rule for `pac` in 9.4 stays as it is.
  - If the board prefers to keep the limit, the answer has to say so in the text: that a model's episode can be lost by two process ends whose cause nobody can check, and that the paper names each such episode.
  - Direction: against `ppo`. For Hari: yes, with Y5.

- [major] **3. Y5 opens a gap in 10.8.** Nothing says how the rerun of a run that was itself a retry is played. The clone holds the same RETRY note and, from the lab's store, the same file, so by 10.4 the rerun would play those days from file. For `pac` the days would then agree by construction, and differing answers would only be counted. That is no reproduction.
  - WORDS, 10.8, at the end of "Where it is recorded": "A rerun plays every day anew, from day 0, and nothing from file (10.4), also where the run that it repeats was a retry or a replay."
  - Direction: none; it keeps a check honest. The version line's list of sections then gains 10.8.

- [minor] **4. Y5.1, `pac`: the process ends or hangs on a day played from file, where it did not in the first attempt.** The text lifts only the 5 seconds. Whether 9.4's 60 seconds and its two ends apply there is open, and T4.6 has to build one of the readings. WORDS, after "started again as 9.4 says.": "If it ends on such a day only now, or gives no answer within 60 seconds, a new one is started on the next morning. That adds no fallback day and is not one of 9.4's two ends, and the result gives the number of such days."

- [minor] **5. Y5.1, arms without model-written code: what follows once the cause is found.** After the loss of a machine the retry may run on another one, where a last digit can turn an action. WORDS, after "stops the campaign until its cause is found.": "If the cause is the machine or a library, the retry's record counts and the number is reported; a bug in frozen code falls under 10.6."

- [minor] **6. Y5.2, arms that play several episodes.** "The file of the days that were played" is one of several. WORDS: "the file of the days played in the episode that was broken off". And one case has no rule: the cited run broke off before it reached an episode that an earlier run had begun. WORDS, after "The first attempt means here the run that the note cites (7.1).": "An episode that this run had not begun is played from day 0, and its file does not count as lost." It is harmless, since these arms repeat.

- [minor] **7. A provider outage can be made by hand,** by cutting the network. The days after the first transport fallback are then drawn again although they were seen. I accept the rule: the runner stops by itself, and the errors stand in the log. The paper should show the size. WORDS, after "from the first day with a transport fallback on.": "For each retry after an outage the paper gives the number of days that had a reply and were asked anew."

- [minor] **8. Y6.1, "a value worked out from one of these".** Read widely, it could excuse a score of `pac`, whose fallback days follow from the clock. WORDS, after "worked out from one of these": "(an action, a count of days or a score is never such a value)".

- [minor] **9. "For Hari", Y5.** With finding 2 placed: "Y5: if a computer fails mid-episode, the episode goes on from the days already played until it ends, so nobody gains by stopping a run." Without it, the present sentence holds only for bad runs.

**Answers to the questions put to prof-rl.**
1. *Can an arm or a person still gain by breaking off?* An arm: no, once findings 1 and 4 are settled. A person: yes, in three ways. Two breaks remove a model's episode (finding 2). An outage made by hand gives new draws (finding 7). A file that is made to disappear gives a retry from day 0; for that the count for each arm in the paper is what there is, and I ask for no more.
2. *Is there an arm for which days from file change what is measured?* Not for `ppo`, `ppo-ref`, `heuristic`, `pto` or `naive`: their answers must be equal or the campaign stops. Not for the arms that call a model, `llm-A-practice` and `sft-*` included: the prompt's hash shows that the state is the same, once finding 1 is settled. For `pac` a little: its rebuilt state can differ from the actions that were played. That is counted and reported, and it is better than a second try.
3. *Is "whichever arm it played" right?* Yes. The rule is about the hash of files that the ledger does not hold, which is the same need for every arm. Finding 6 names the file.
4. *Is Y9 right for 13.4?* Yes. 13.2 prints "could not all be made again" and 13.4 points to the same case, so the old sentence said more than either. It loosens a rule that works against our claim, and the page, D-0376's correction (event 3650) and the paragraph for Hari say so openly. The loosened case stays visible: 4.5 prints both versions of every confirmatory result and says where the conclusions differ. The new draw is forced by a validity failure and is nobody's choice.

**Y6.2:** right. A campaign that is trained again now has to say what had been seen of any seed's curve, which is the point at which a poor seed could be replaced quietly. **Y5.3 to Y5.7:** right. The thread variable of Y5.7 is not in `evaluate.py` yet (line 409 sets `OMP_NUM_THREADS` only); the page gives it to T3.5a. **Y10's rows for T3.5b and T4.6:** right; T3.5b's tests should include a timeout day on file (finding 1), and a third run after two process ends if finding 2 is placed.

I found no hint of a wanted verdict in the brief or the package.

## Questions
1. Finding 1: is the reading I give the intended one, and will T3.5b have a test with a timeout and a transport fallback on file?
2. Finding 2: words placed, or the limit kept and its cost stated in the text?
3. Finding 3: how does the runner know in the clone that it must not play from file?

## Verdict
revise. The idea of Y5 is right, and better than comparing a retry with the first attempt. No finding is blocking and nothing in force is touched. But the text would go to Hari with a sentence that is not yet true: a timeout is not clearly kept, a model's episode can still be removed by breaking it off twice, and a rerun under 10.8 could agree by construction. Each is a sentence or two, and the words are above. Y9, Y6.1 and Y6.2 can stand as they are, finding 8 being at the author's discretion. Not checked: the sha256 of the two documents and the placing script (the guard refuses them), whether Y1 to Y4, Y7 and Y8 are right, the rest of Y10, and whether the changes in code are as small as they look.
