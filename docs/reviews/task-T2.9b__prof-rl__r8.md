<!-- task:T2.9b | reviewer: prof-rl | verdict: pass | 2026-12-28T10:27:08Z | S-0445 -->
Round 8, on the supplement `docs/review_responses/T2.9b-supplement.md` at commit 930caa020f8dd83a1db7eb246bd4366835e26e1a.

**What I leave out, because the words are mine:** the column "prof-rl gave" in the last table of `T2.9b-supplement-round4.md`, but for the question whether the phrases were placed as given.

## Evidence checked
- `docs/review_packages/T2.9b.md`, section Round 8; `docs/review_responses/T2.9b-supplement-round4.md` in full, with its three tables. Both pages in the working copy equal the commit.
- The two placed protocols of rounds 7 and 8 against each other: every changed sentence in its place, but for the long table rows of 10.10 and the changelog, which I read only in part. 10.4's points on a removed file and on a run that is set aside, and 7.1's point on removed files, in full. The section for Hari.
- `./h check`: 16 PASS, nothing else. `./h run list --kind official`: empty.
- By reading and by hand cases; nothing was run. No M5 value was read, no world key, hash or draw of a real store worked out, no score of any arm on a study world read. I opened no new report of the other reviewers; the answers page told me what prof-stats asked for in round 7.

## Findings

- [closed] **My three phrases of round 7 are placed as given,** two in Y5.2 and the one on slopes in Y5.21.

- [minor] **1. A run that takes the place of one set aside, and is then ended itself (point 4, Y5.1).** The new run plays a model's finished episode from file to its last day, so that no call is new. But if that run is broken off, its retry is an ordinary one, and there a model's last days without a reply are asked anew. So a finished episode that ended in transport fallbacks, whose score somebody has seen, could get up to 18 days drawn anew: remove a minor file, then stop the new run. No reply was seen on those days, and the change would mostly help the model, so it does not lean towards our claim. The rule means to exclude it all the same. WORDS, after "so that no call is new.": "A further run of such an episode does the same, however the one before it ended."

- [minor] **2. "`cost_usd` apart" is not enough (point 4, Y5.1).** `result.json` also holds `calls_from_file` and the number of days played from file. They differ by design between the old run and the new one, and by the letter "a difference stops the campaign". WORDS, in place of "(`cost_usd` apart)": "(`cost_usd` and the entries on days and calls from file apart)".

- [minor] **3. A known result behind another cause (points 4 and 5).** If the answers are gone and the search shows a failed disk, the episode is missing with that cause, and its pair only stays out, also where its record is whole and its result known. A claim could then be made that the known result would take away. D-0389 does not want a claim barred because a disk failed; but here the true result would bar it, and not a worst case. WORDS, in 10.4 after "unless the search above shows another cause.": "If its result still stands in a file that has its hash, the decision quotes it all the same, and a claim or an estimate that involves the arm also has to hold with it; for the title a model counts as ahead if it is ahead without it or with it." It is for prof-stats to say whether they want this rule. If not, the case belongs under "What stays open".

**Answers to the package's question: do points 1, 4 and 5 leave a way to gain?**
- *Point 1:* no. It only adds tries that a claim has to pass, and ways in which a model counts as ahead. The case behind it is real: on a hard pair an own error can hide what a removed file takes away.
- *Point 4, an arm that plays anew:* removing a minor file gives the same episode again, from file. Removing the answers or the record makes the episode missing, and it is then scored against the claim. There is no new draw, but for the small one in finding 1. That a finished episode counts as `file-removed` unless another cause is shown is the right default.
- *Point 4, an arm that repeats its answers:* the replay has to agree with what is on file, so removing a poor record gains nothing. If the arm turns out not to repeat, only the episodes whose own files are gone are lost, and the author is right to have refused "the whole run is played again".
- *Point 5:* closes the way in which the very result that somebody disliked would drop out of the range. It rests on a file that still has its hash, so nobody types a number.
- *By ending a run:* nothing beyond finding 1 and the last line of a call log, which I named in round 7.
- *What stays open* is listed honestly on the answers page.

**Tables:** I went through table 1 and rows 1 to 9 of tables 2 and 3 for a policy that plays anew and for one that repeats itself. I found no cell that contradicts the sentence it names. The statistics of the cells are prof-stats' to confirm.

## Questions
None that has to be answered before the text goes to Hari.

## Verdict
pass. The seven points close real gaps, take freedoms away, and give no arm an advantage. The three findings are single sentences at the author's discretion. If findings 1 and 2 are placed as given, my pass holds without a further round; finding 3 holds with prof-stats' agreement. The sentences for Hari are true as they stand. Not checked: the sha256 of both documents, the rows of 10.10 and the changelog in full, the statistics of tables 2 and 3, and whether the harness patch will be able to set a run aside as point 4 needs. No code follows these rules yet, so I pass the text and not the runner.
