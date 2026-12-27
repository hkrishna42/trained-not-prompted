<!-- task:T2.4b | reviewer: prof-or | verdict: pass | 2026-12-27T21:51:55Z | S-0445 -->
## Evidence checked
Round 2, on the third version. Read-only: nothing run, no M5 sales or price value read, no published M5 figure looked up.

- `git diff cefea7c HEAD` on `docs/review_responses/T2.4b-amendment-draft.md`, in full. The file is unchanged since a6ba34d.
- `docs/review_responses/T2.4b-round1.md`; all three round 1 reports (the other two only now); events 2873, 2877, 2881, 2883, 2885, 2886, 2892.
- A `diff` of both documents between `t24b-amended-2` and `/private/tmp/claude-501/s/266707906230/scratchpad/t24b-amended-3/`. Every difference belongs to a block or changelog row that the draft names as changed or new. I could not recompute the two sha256 values, because the guard refuses `shasum` to board members.
- For question 2: `TRAJECTORY` in `experiments/evaluate.py` (line 106), protocol 5.1 on trajectories, env_spec 7's reward.
- For question 1: protocol 4.9's budget row, 10.10's row T3.6 with E8.7 in place, and `experiments/arms/pto.py` as read in round 1.
- Row E8 of `docs/review_responses/T1.11-for-hari.md`: it names H1 and both parts of H2, and says why.
- The two frozen documents equal `prereg-v1`. `./h check` shows no line without PASS.

**My round 1 findings**

| Finding | Settled? |
|---|---|
| 1, blocking: whom the run-up helps | Yes. E8's opening, the table and E8.4 name `pto` and the language models. Both changes to my words are better than mine: "an estimate of zero, with a prior spread" is what the code does, and "at other stores" is right because L2 fits the test stores' effects on their own data |
| 2, major: runs on the old worlds | Yes, E10.5 and E10's Effect |
| 3, minor: levels allowed by lasting changes alone | Yes, E6.1 |
| 4, minor: no dip after an event | Yes, E8.6 |
| 5, minor: the letter E | Yes, in both places |

**The package's questions to me**

- *Does E8.7 record what I asked for?* Yes. It is accepted as written.
- *Is the answer on profit by day enough?* Yes. The trajectories hold price, orders, sales, lost sales, spoilage and closing stock per SKU-day. With the world's true costs that is all env_spec 7's reward needs, and the days must add up to the episode's profit. It is right to call such a split exploratory and to keep it out of the abstract.

**The other changes, from the store's side.** Reading a level as expected demand under the zero-inflated form is right: a store manager sees units sold per day, not a parameter behind extra zeros. F + 3 and day 1,958 agree with my own count. E3.10 may stay if only gap 4 is refused, since it says what a level is and not where it is measured. I found no changed block that works against another. E10.5 agrees with the wider rule planned for T2.6c (event 2881).

## Findings
- [major] **`pto`'s handicap does not depend on the run-up, but E8.4 states it only if E = 3 is selected.** I missed this in round 1, and the order of the sentences is partly mine. At attempt 0 `pto` starts the effects of event days and SNAP days at zero as well, whatever E is. If the holdout selects E = 0, the paper would say that "`pto` does read the calendar" and nothing about the sizes, which again leans towards H2's second comparison. The gap is older than this amendment, which narrows it. So my pass does not wait for it, but it needs a written answer: either these words in E8.4, or the same words in one of the texts that follow, before any arm has a dev score. In E8.4, everything after "fits as its scale." becomes:

  "It also says that `pto` sees the dates, but at attempt 0 it starts every episode with an estimate of zero for each event and SNAP effect, with a prior spread, and learns it from that episode alone, while `ppo` has met such sizes in its training worlds, at other stores; and it says, from T3.6's record, whether the kept `pto` still starts so. For the language models, 4.8 says the same beside H1. If env_spec's E = 3 is selected, it adds that a rise in demand before events is expected to favour H2 in both comparisons (D-0304). H* does not see it coming, and afterwards those days stay among its estimation days, so it can order too much."

  With these words, E8.7's "for each event effect" becomes "for each event and SNAP effect". My pass covers the text with these exact words and without them, so placing them needs no further round from me.

## Questions
1. Where will the words above be placed, in E8.4 now or in a following text? One line from the author or the lead is enough.

## Verdict
pass. All five of my findings are settled in the text, both questions are answered with evidence I could check, and the two corrections to my words improve them. The rules on the reference price, levels, price bounds, run-up, shelf-life classes and order of work are ones I would defend before a grocery practitioner, and E8 now tells Hari and the reader whom the run-up favours. The remaining finding is about a disclosure that was incomplete before this amendment; it comes with its words and does not touch a rule. The pass is on the text only. It says nothing about T2.4a's code, and nothing enters the documents before Hari's approval.
