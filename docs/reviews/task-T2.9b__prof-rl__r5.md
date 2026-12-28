<!-- task:T2.9b | reviewer: prof-rl | verdict: revise | 2026-12-28T08:10:04Z | S-0445 -->
Round 5, on the supplement `docs/review_responses/T2.9b-supplement.md` at commit 60e03bc5a1517c069b88f6200ca01fb0e6b45ad2.

**What I leave out, because the words are mine** (event 3677): in Y5.1 the sentences on when a day is on file, on the process of policy-as-code that ends on a day from file, and on the cause being the machine or a library; "the file of the days played in the episode that was broken off" in Y5.2; the end of stop 3 and "as 10.4 counts" in Y5.12; Y5.15; the brackets in Y6.1; the sentence for Hari on Y5. The integrity-auditor and prof-stats judge those. Y5's older words are another prof-rl context's (events 3570, 3619).

## Evidence checked
- `docs/review_packages/T2.9b.md`, section Round 5; `docs/review_responses/T2.9b-supplement-round1.md` in full; D-0381; events 3704 and 3706.
- The supplement at the commit above (`git diff --stat` from it to the working tree is empty): Y5 in full, Y11, Y1.1, Y10.6, "For Hari". In t29b-sup3/after/protocol.md, in place: 10.4's section on what counts and what happens, S7, and every line that a search for "twice", "one retry", "first attempt", "second attempt" and "allows one" finds. I found no sentence left that the new rule makes untrue.
- The integrity-auditor's report of round 4 (r7), for the reason behind B6 and M5; it was filed before this round. I opened no report of this round.
- `./h check`: 16 lines, none that is not PASS. `./h run list --kind official`: empty.
- Cases worked by hand on the text, as given below. Nothing was run. No M5 value was read, no world key, hash or draw of a real store worked out, no score of any arm on a study world read.

## Findings

- [closed] **The outage (event 3704): the new rule is right, and better than the sentence it replaces.**
  - An unbroken outage from day 50 stops on day 68. All 19 days are asked anew, and none stays lost.
  - 19 scattered fallbacks, the last on day 170 after a reply on day 169: only day 170 is asked anew, and 18 stay. If day 175 then fails, the count is 19 again and only day 175 is asked anew. So the episode ends as soon as the provider answers, no scored episode passes the limit, and no day with a reply is drawn again. The "wrong if" of event 3704 does not come true.
  - The number that I asked for is then always 0, and dropping it is right. The lean is stated openly in Y5 and to Hari.

- [major] **1. The same days are treated in two ways, depending on who ends the run.** After an outage the last fallbacks are asked anew. After any other end they stand. So if a real outage has cost a model 15 days and the run is stopped by a signal, by the machine or by the budget guard, all 15 stay lost. Had the run been left alone until day 19, none would. A person gains by breaking off here, towards H1. It also hits honest cases: a machine often loses its network shortly before it goes down.
  - WORDS, in Y5.1, in place of "After a provider outage they are new only from the first of the last transport fallbacks, those that no reply and no timeout followed.":
    "After any other end of a run, a provider outage and a budget stop included, they are new from the first of the last transport fallbacks, those that no reply and no timeout (as 9.4 counts it) followed, and if there are none, from the first day that is not on file."
  - Direction: against `ppo`. It lets a person have a model's latest lost days asked anew by stopping the run, but no reply was seen on them, and the error is on the side that works against our claim. "As 9.4 counts it" is needed because a timeout of the second try counts as transport.

- [major] **2. A file that was removed or shortened still gives seen days a new draw, and can still make an episode missing.** Three cases.
  - *(a) The further run's file is removed.* Run A has days 0 to 100 on file. Run B copies them, goes on to day 130 and is ended, and its folder is gone. By the letter the note cites B, says `files=lost`, and the episode is played from day 0, although A's file is there. The rule for a run that never had a file goes back to the run before it; the rule for a lost file does not.
  - *(b) The file is shortened.* Where the harness recorded no end, cutting the last 60 lines of a call log leaves a file whose replies all match the provider's record. Y5.2's last sentence holds "each reply on file" against that record, but does not look for a call that is in the record and not on file. The 60 days are drawn anew, nothing says `files=lost`, and no failure is counted.
  - *(c) Twice.* Two lost files make the episode missing after a decision that names the cause. That decision needs neither a review nor Hari, unlike leaving a retry out. So the sentence for Hari, "Only you can give one up", is not true here, nor after a second served-model mismatch.
  - WORDS for (a), in place of "If the file is lost, the retry is played from day 0.": "If the file is lost, the latest run before it, not stale, that still has one takes its place, and the days after the last one on that file are played anew; if none has, the retry is played from day 0." And in "Which failures count", "any failure after which an arm that calls a model, or policy-as-code, is played from day 0 because its file is lost" becomes "any failure or budget stop after which an arm that calls a model, or policy-as-code, plays days anew because its file is lost". In Y5.12, stop 3, "that did not end in a budget stop" gains "with its files kept".
  - WORDS for (b), at the end of Y5.2's last sentence: "a reply that does not match stops the retry, and so does a call in that record that is not on file, the one under way when the run ended apart. The file then counts as lost from the first such day on."
  - WORDS for (c), in "From the second failure of an episode on", after "the closing note names it (10.3).": "A decision that leaves the episode missing is reviewed and approved like one on leaving a retry out."
  - Direction: none by design. (b) and (c) close ways that could be used towards H1.

- [minor] **3. S7's label for `ppo` (Y11.11) is right in substance, but only our arm's row lacks the number.** The four other arms get "each with its number of attempts"; the final seeds' row "says so". Event 3706's own label for the table has the number. WORDS: "and their row says so, with the number of attempts". `sft-small`, chosen by dev score among configurations (4.6, event 3706), is not named; adding it is the author's choice. The two last sentences are right: they take from every arm, ours included, the reading of a fall as overfitting.

- [minor] **4. T3.5b's row (Y10.6)** is right. If findings 1 and 2 are placed, its tests should add a run ended by a signal during a run of transport fallbacks, and a further run whose folder is gone while the run before it still has its file.

**The rest of what I was asked to judge.**
- *Which failures count* (D-0381, 1d): right, and better than my words, which left the outage and the reference planners open. An episode that needs many runs costs a note and, from the second failure on, a decision each time. That is a fair price.
- *The copy, and the run that ended before it had a file:* right. The author is right about my sentence: for a model it would have opened new draws without a limit. It was a fault of mine. A further run stopped before its copy gives nobody anything, since the next note reaches back to the file before it.
- *Who may leave a retry out:* right.
- *Y5.3, Y5.8 to Y5.11, Y5.13, Y5.14, Y5.16 to Y5.18, and the last sentence of Y5.12:* right.
- *My own words now placed:* I see no fault in them beyond stop 3's budget stop, named in finding 2.

**Answer to the package's question.** By an outage: only as in finding 1. By a further run that ends at its start: no. By a removed file: yes, as in finding 2. What stays open in any case: a person can cut the network for up to 18 days while a model plays and let the run go on. Those days stay lost, as in the text in force. It is no breaking off, the errors stand in the log, and 5.5 reports the fallbacks by type for each episode.

## Questions
1. Finding 1: is there a reason to let the last fallbacks stand after a signal or a machine loss that I have missed?
2. Finding 2 (b): does the provider's record list all calls of a key, so that a missing one can be seen? If it does not, the text should say that a shortened file cannot be found.

## Verdict
revise. No finding is blocking, and my nine findings of round 4 are answered. The outage rule, the copy and the rule on which failures count are right. Two places remain where the paragraph for Hari is not yet true: a run stopped during an outage leaves a model worse off than one left alone, and a removed or shortened file still gives new draws or an episode that is missing without his approval. The words are above, and with them placed, or answered with a reason, I expect to pass. Not checked: Y1 to Y4 but for Y1.1, Y7, Y8, the rest of Y10, the seven run IDs of Y11, the sha256 of both documents, and what the provider's record really holds.
