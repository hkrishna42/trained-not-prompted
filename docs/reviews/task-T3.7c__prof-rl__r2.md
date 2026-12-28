<!-- task:T3.7c | reviewer: prof-rl | verdict: pass | 2026-12-27T23:20:37Z | S-0445 -->
## Evidence checked

Round 2. I reviewed what changed since round 1, and read the passages of my question in their place: W2.3, W3.7, W3.8, W20.1, W20.3, W21, W22.1, and F1 to F15 where they touch an arm. I leave the statistics of W9 and W12 to prof-stats, and W13's sentences, W17 and W19 to prof-or and the integrity-auditor.

**Read.**
- `docs/review_packages/T3.7c.md`, section "Round 2"; `docs/review_responses/T3.7c-round1.md` in full; `docs/review_responses/T3.7b-words.md` from "The points that the text turned up" to its end.
- The two amended protocols against each other (`t37b-amended-1` and `t37b-amended-2`), every changed line. In place in the new one: 7.1 from the stops to its end, 10.3 to 10.5, section 6, and the order-of-work lines of 10.1 on T3.7.
- `docs/review_responses/T3.7b-amendment-draft.md` (second version): "What is mine", "If an item is refused", "The merge".
- Events 2952, 2953, 2958, 2959, 2963, 2981 and 2982.
- `experiments/evaluate.py`, its head comment and `main`, on the cap of a run.

**Ran.** `./h check`: no line other than PASS. `./h run list --kind official`: no run listed. `git diff --stat prereg-v1 HEAD` on both frozen documents: no difference. I did not run the block script or recompute a sha256 (the guard refuses both to a reviewer); I rely on the lead for both.

**What I did not see.** No score of an arm on a world of the study, no M5 value, no world key, and no hash of a world ID; I worked out none. No round 2 report on T3.7c was on file when I looked, and I opened none.

**My round 1 findings.**

| Finding | Settled? |
|---|---|
| Major 1, the order of play | Yes, W22.1: an order of starts, seeds before worlds, retries placed, departures listed |
| Major 2, stop 12 | Yes, W21.1. It is better than my words: it also catches a list that gives one pair only nine seeds, and a seed that has only S8 or S9 episodes |
| Minor 1, a slope | Yes, W20.1. Each arm in turn is better than my "both", since two fills could cancel each other |
| Minor 2, training runs | Yes, W21.2 |
| Minor 3, H5 | Yes, W2.3 |
| Minor 4, F3a | Yes, W13.13 |
| Minor 5, F12's limit | Yes, W20.1 |
| Minor 6, F13's blocks | Yes, W3.9 |
| Minor 7, the cap | Taken as given, but my own words were not good enough: minor 1 below |

**The question put to me: would two people write down the same order and the same stops?**
- **W22.1, the order: yes** for blocks 3, 5 and 6. Seed, then group, then hash, then name (and level) leaves no tie. It also holds at each cost step of 9.6: with six worlds the second group is empty, and with seed 0 alone the second pass is. `pac-A` and `pac-B` get no order of their own. That is harmless, since they spend no API money and no budget stop can hit them.
- **W21.1, stop 12: yes.** Each block is judged by itself, and blocks 2, 3, 5 and 6 list no episode of `ppo`, so it is silent there.
- **W3.7, the list: yes. The cap on a line: not yet** (minor 1).

**Does the order meet prof-stats' condition, as the package states it?** Yes. By section 6 the six selected worlds are one for each store and test window. So the first six pairs are six different store-windows, and no order can reach all six sooner. After twelve pairs each has been played twice, on its two draws. Only then does seed 1 begin.

**What the repairs of others did in my field.** I found nothing broken. F15 with its line in 10.1 keeps a list from naming an arm that is dropped later, and its exception does not hold up H2. F12 extends the condition for own errors to arms with one episode for each pair. That leans mostly towards us, and the words file says so for Hari's page. It is right all the same, because the rule was meant for both sides.

## Findings

No blocking and no major finding. All three are wording.

- [minor] **1. W3.7: the floor for a line's cap is measured on the wrong episodes.** The words are mine from round 1. T4.3 measures one 30-day episode with attempt 0's prompt. Attempts 1 to 8 may then change the reasoning setting and the maximum output tokens (9.5), so the frozen arm can cost much more than T4.3 saw, and a cap at this floor could end its longest episodes. T4.3 also measures neither `sft-small` nor `sft-base`, and "the client's reserve for one call" differs from call to call. The rule is only a floor, and a budget stop goes to Hari, so nothing is lost in silence. But the floor should do its work.
  - *Words,* protocol 7.1, W3.7, in place of "at least the episode's expected cost from T4.3 plus 38 times the client's reserve for one call": "at least the highest cost of any full-length episode that the arm played on a dev world with its frozen prompt and parameters, plus 38 times the largest reserve of one call in those episodes".
  - Each arm should have such episodes before its freeze: the evaluator's or the guard's (9.5), the practice episodes (9.7), and the small model's dev evaluation. The 38 are two attempts on each of the 19 days after which an outage stops an episode (10.4).
  - *Direction:* none. It keeps a model that reasons at length from losing its episodes to a tight cap.
- [minor] **2. W22.1: "started out of this order" can be counted in two ways.** If one episode starts late, one person lists the late one and another lists all those that went before it. The words are mine too.
  - *Words,* protocol 10.4, W22.1, in place of "7.1's checks list every first attempt that started out of this order": "7.1's checks list every first attempt that started while an episode earlier in this order had not been started".
  - *Direction:* none. The list stops nothing.
- [minor] **3. S4 and the new sentence for N** (the draft's "What is mine", point 5). With W16.1's replacement the sentence would end "an estimate and not an found at the 99.4% level result". The author's words repair it, and I would take them: "and not a result found at the 99.4% level". prof-stats decides.

The brief hints at no verdict. It names the places where the lead and the author chose words themselves, and says which finding was not taken as worded.

## Questions

1. Are minors 1 and 2 taken? If so, a ledger note with the two changed passages and the new sha256 values is enough for me, and I need no third round. If the lead leaves either as it is, my verdict stands. For minor 1 the decision that states the rule for the cap should then say on which episodes the expected cost was measured, and I would like to see that decision before `llm-v1` starts.
2. For T3.7b's own review: does its code judge stop 12 for each block by itself, and is there a test with a seed that has shift episodes and none on `P_test` (event 2958)?

## Verdict

pass. Both of my major findings are closed. The order of play is now one that two people would write down alike, it treats every model alike, and it loses second seeds before it loses worlds. Stop 12 fires where `ppo` is short of a seed and nowhere else. The condition for an arm's own errors now reaches slopes and arms with one episode for each pair. What is left is two improvements of my own round 1 wording and one sentence in a secondary analysis. None of them changes a test, a comparison or a claim, and I would sign the text without them. This verdict covers the text only. T3.7b's code has to be held against it at its own review.
