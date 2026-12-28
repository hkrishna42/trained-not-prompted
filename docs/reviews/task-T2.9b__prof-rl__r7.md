<!-- task:T2.9b | reviewer: prof-rl | verdict: pass | 2026-12-28T09:31:19Z | S-0445 -->
Round 7, on the supplement `docs/review_responses/T2.9b-supplement.md` at commit a187f263a463936411df7501fcc7ba0af067607d.

**What I leave out, because the words are mine** (events 3677, 3733 and 3768): the column "prof-rl gave" of the table in `T2.9b-supplement-round3.md`, and what my earlier reports named. I read every other column.

## Evidence checked
- `docs/review_packages/T2.9b.md`, section Round 7; `docs/review_responses/T2.9b-supplement-round3.md` in full; event 3770.
- The whole diff of the page from 1624d3f to a187f26. The working copy equals the commit.
- In t29b-sup6/after/protocol.md I searched for eight of the new sentences; each stands where the page puts it. env_spec is the same file as in round 6.
- `experiments/llm_client.py`, `_sync` and `_book`, for what `api_calls` counts.
- `./h check`: 16 PASS, nothing else. `./h run list --kind official`: empty.
- By reading and by hand cases; nothing was run. No M5 value was read, no world key, hash or draw of a real store worked out, no score of any arm on a study world read. I opened no new report of the other reviewers. Event 3770 and the answer page told me what prof-stats and the integrity-auditor asked for in round 6.

## Findings

- [closed] **My four findings of round 6 are answered.** The contradiction between Y5.1 and Y5.2 is gone: a changed file gives no new draw. Y12.1 has both halves.

- [minor] **1. Tokens will often not agree after an honest crash (Y5.2).** "If the calls agree and the tokens do not, that counts as a reply that does not match", and that means changed by somebody. But a run killed during a call leaves a call that the provider has probably counted, with tokens that our log does not have. A timeout does the same. Only "unless the auditor's note shows another cause" then keeps an honest episode from being given up. The lean would be against the model's arm and against our claim alike, so nobody gains; it is an episode lost for nothing. WORDS: "If the calls agree and the tokens do not, by more than timeouts and the call under way can explain, that counts as a reply that does not match."

- [minor] **2. "The number of calls in the call log" can be read in two ways (Y5.2).** The log has a field `call`, and a second try after a transport error has the same number in it. `api_calls` counts both tries. Whoever counts the field `call` finds a shortfall after every such retry, and an honest file counts as lost and uses up the retry. The answer page has it right; the text does not say it. WORDS: "In every case the number of calls in the call log, each second try counted and a call that the budget refused left out, the one under way apart, is held against `api_calls`".

- [minor] **3. Slopes (U5, Y5.21).** "Both scores are tried, one after the other, at every level" does not say whether all levels get the same score at a time. A slope is hurt most by a low score at one end and a high one at the other. It can matter only if `ppo` fails T3.6's test, since the other arms in H4 and 8.5 repeat themselves. WORDS: "For a slope both scores are tried at every level by itself, and the claim has to hold in every combination." prof-stats should agree, since the words are theirs.

**A remark on my own words, no finding.** "It is treated in this section like policy-as-code" covers 10.4. It does not lift 7.1's stop 8, by which a replayed episode of `ppo` must come back identical. If `ppo` failed the test, its official runs would have to hold one episode each, as those of policy-as-code do. The test comes before the freeze and before any official run of `ppo`, so there is time to settle it by an amendment then. It needs nothing now.

**The rest that I was asked to judge is right.**
- *U1* (both arms lose the episode on a pair): the pair goes back in with both scores, so a removal cannot give a refused claim back.
- *U2* (a result that is on file elsewhere): right for a policy that plays anew. The result of the retry that is not used can only widen the range that a claim has to survive.
- *U3, with Y5.24 to Y5.26:* right for an arm that repeats itself. The replay gives the same days, so removing a poor record gains nothing, and a difference stops the campaign. The exceptions do not open a second draw for a model or for policy-as-code, because 10.4 has no other episode played again. In 7.1 the words "10.4's decision takes the place of the note" are what ties it to that case.
- *U4 and the four ways:* each can only bar a title. The sentence for the results says plainly why.
- *The rule on a removed file of `ppo` for the title,* K6, K7, Y5.23, Y10.7, Y11.13 and the lines of Y10: right.
- *For Hari:* the new sentence on a removed finished result is true, and so is the rest of the paragraph on Y5 and Y12.

**Answers to the package's questions.**
1. *Do U1 to U5 say what follows for a policy that plays anew and for one that repeats itself?* Yes: the first is not played again and is scored against the claim, the second is played again and has to agree. Slopes need the words of finding 3 to be read in one way only.
2. *Is there still a way to gain by ending a run, or by removing or changing a file?* By ending a run: no. By removing or changing a file: only where no check sees it, and 7.1 and the paragraph for Hari say so. The last line of a log can still be taken for the call under way, which gives one day a new draw; the search from the second failure on stands against a repeat. A removed result beyond the arm's other results is met only by the best or worst of those; that is named as a known weakness.

## Questions
None that has to be answered before the text goes to Hari.

## Verdict
pass. The rules now say, for every way in which a run can end or a file can be lost, removed or changed, which answers are scored, and no way is left that I can find in which somebody gains by it and the checks could see it. The three findings are single phrases, at the author's discretion. If they are placed as given, my pass holds for that text without a further round. No code follows these rules yet; T3.5b's tests are where they will be proved, and I pass the words, not the runner. Not checked: the sha256 of both documents, what a provider's record really shows, the statistics behind Y5.21 beyond the logic given above, and the blocks that did not change.
