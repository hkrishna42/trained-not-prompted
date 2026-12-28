<!-- task:T2.9b | reviewer: prof-rl | verdict: revise | 2026-12-28T08:56:12Z | S-0445 -->
Round 6, on the supplement `docs/review_responses/T2.9b-supplement.md` at commit 1624d3f8322ea37031f1c6d5e2d831fbbab29640.

**What I leave out, because the words are mine** (event 3733, beside those named in my round 5 report): in Y5.1 from where a model's calls are new, the file of the run before, and "a decision that leaves the episode missing"; in Y5.2 the clause on a call that is missing on file; "with their files kept" in Y5.12; two of the tests in Y10.6; "with the number of attempts" in Y11.11. Finding 1 names a gap that my own clause in Y5.2 helped to make.

## Evidence checked
- `docs/review_packages/T2.9b.md`, section Round 6; `docs/review_responses/T2.9b-supplement-round2.md` in full; D-0389; events 3614, 3750 and 3756.
- The whole diff of the page from 60e03bc to 1624d3f. The working copy equals the commit.
- In t29b-sup4/after/protocol.md, in place: 7.1 from "Missing episodes" to "Retried episodes" and "What this cannot see", 10.3's closing note, 10.4 on lost and removed files and on a run without a recorded end, 12, 13.4, and T3.6's row in 10.10 with every other line that names T3.6.
- `experiments/llm_client.py`, `_write`, `_book` and the note on the log.
- `./h check`: 16 PASS, nothing else. `./h run list --kind official`: empty.
- By reading and by hand cases; nothing was run. No M5 value was read, no world key, hash or draw of a real store worked out, no score of any arm on a study world read. I have opened no new report of the other reviewers.

## Findings

- [closed] My four findings of round 5 are answered. The search of the session logs before every retry with `files=lost` is right.

- [major] **1. A file that is shown to have been changed still gets a new draw (Y5.2 against Y5.1).** Y5.1 says that an episode whose file somebody changed is not played again. Y5.2 says of a reply that does not match the provider's record: "The file then counts as lost from the first such day on, and a new note, filed before the retry starts, says so". That is a retry with new calls from that day.
  - A machine failure does not swap a reply's text or token count, and does not take a line out of the middle of a log. So such a finding is itself the evidence that somebody changed the file. The search of the session logs need not find anything: an editor outside the sessions leaves no line there.
  - Case: a person sees a good stretch of a model's episode begin on day 90, ends the run so that the harness records no end, and alters the reply of day 90. The check finds it, the search does not, and the days from 90 on are drawn anew. This is D-0389's own "wrong if", and the sentence for Hari, "If somebody removed a language model's file, its episode is not replayed", does not hold for it.
  - WORDS, in Y5.2, after "a new note, filed before the retry starts, says so (7.1).": "A reply that does not match, or a day that is missing before one that is on file, is not what a failure of the machine leaves behind. The file then counts as changed by somebody (10.4), unless the auditor's note shows another cause."
  - Direction: against whoever would gain from the change. Lines missing at the end stay a loss, since a crash can cause that.

- [major] **2. The title: `ppo`'s own errors can free it too (Y12.1).** Y12 closes the case in which a model's own error takes its lead away. The mirror case stays open. If `ppo` loses episodes to its own errors, those training seeds leave the average, or the pair leaves the comparison, and a model's lead can fall below the test by that. H2 is protected against `ppo`'s errors by 7.1, and so is a claim that `ppo` is ahead of a model. The title's condition that no model is ahead is not. The error would be ours, and it would lean towards us.
  - WORDS, at the end of Y12.1: "The same holds if that test rejects with the episodes that `ppo` lost to its own errors scored at `ppo`'s lowest NS and with their pairs back in the set." In Y2.7's pointer, "if a model lost an episode to its own errors or to a removed file" becomes "if a model lost an episode to its own errors or to a removed file, or `ppo` one to its own errors". In the paragraph for Hari on Y12, one more sentence: "The same holds if our own method lost the episode."
  - Direction: it can only cost a title. If it is not placed, the answer should say why the two cases differ. The rest of Y12.1 is right: the claim keeps its rule, and only the title reads the completed episodes.

- [minor] **3. The comparison of totals does not quite do what the check of single calls does (Y5.2).** The log also holds calls that ended in a transport error, and the provider may not count those. Five of them hide five answered calls that were cut from the end. WORDS, after "with the sums of the logs on file for that key": ", in which a call that ended in a transport error is left out unless the provider counts it". Tokens should be compared as well as calls.
  - A check that needs no provider is at hand. The client writes `api_calls` into `result.json` after every line and before every request, so a log with fewer lines than that number, the call under way apart, has been cut. WORDS, before "The auditor's note says which of the two was done": "In every case the number of lines in the call log is held against `api_calls` in the run's `result.json`." It works for the `sft` arms too, whose server is our own. Somebody who alters both files is not caught by it.

- [minor] **4. "T3.6 tests this for `ppo` before its freeze" (Y5.1) has no duty behind it and no consequence.** T3.6's row in 10.10 does not name the test; it stands only in event 3614. And the text does not say what holds if `ppo` fails it, although the limit of the rule rests on it. WORDS, after that sentence: "If `ppo` does not repeat its actions there, it is treated in this section like policy-as-code." And in T3.6's row: "each of the ten checkpoints plays one 180-day episode twice through the runner, once with the machine loaded, and all actions are equal (10.4)".

**What I was asked to judge, and is right.**
- *Y2.7,* but for finding 2. *Y5.11:* `files=lost:<day>` is clear, and the later of two notes counts only if it is filed before the retry, so nobody can change a cause after seeing it. *Y5.23:* says honestly what is not seen. *Y10.6,* the third test.
- *The search before a retry, "any such decision"* (Y5.1): right.
- *The lead's totals:* right in kind; the day after the last one on file is the right place to begin, because a cut at the end is the case that totals can show.

**Answers to the package's questions.**
1. *Can a person or an arm still gain?* By ending a run: no. By losing a file: one new draw, if nobody finds the cause; that is said openly to Hari and in 7.1. By removing one: no, if it is found; the episode at the arm's highest or lowest result meets the claim, within what the other episodes show. By changing one: yes, as in finding 1. One small way stays: the last line of a log can be taken for the call under way, so one day can be drawn anew. From the second failure on, the decision and the search stand against a repeat. I ask for nothing more there.
2. *Is the limit to the arms that call a model and policy-as-code right?* Yes. The other arms' retries give the same days again, so a removed file gains nothing. For `ppo` this rests on the test in finding 4.
3. *Do totals do what single calls do?* Not fully, see finding 3.

## Questions
1. Finding 1: which of the two rules is meant when a reply does not match the provider's record?
2. Finding 2: is the mirror case for `ppo` left out on purpose?

## Verdict
revise. No finding is blocking. The rules on ended runs, lost files and removed files now close what I had left open, and I would sign them. Finding 1 is a contradiction between two blocks that decides which answers are scored, and it makes a sentence for Hari untrue in one case. Finding 2 belongs with Y12, since Hari is asked to approve that rule by itself and should see both halves of it. Each needs one or two sentences. If they are placed as given and nothing else changes, a ledger note is enough for me to confirm. Not checked: Y5.21 and the statistics of the condition on removed files, which are prof-stats'; Y2.1, Y3.1, Y5.19, Y5.20, Y5.22 and Y11.13 beyond reading them; the sha256 of both documents; what a provider's record really shows.
