<!-- task:T3.7c | reviewer: prof-rl | verdict: revise | 2026-12-27T22:57:26Z | S-0445 -->
## Evidence checked

- **The text:** `docs/review_responses/T3.7b-amendment-draft.md` (6e3f805, merged at 29ed8e0), read in full: W1 to W24, R1 to R13, F1 to F14, "If an item is refused", "The merge". The package `docs/review_packages/T3.7c.md`, read in full.
- **The amended protocol** (scratch `t37b-amended-1/protocol.md`): sections 1, 4.5, 5.5 (end), 5.6, 6, 7.1, 7.2, 7.5 to 7.7, 8.4 to 8.10, 9.4 to 9.7, 10.1 to 10.10, 13.2 to 13.4. I read my items there in context and against the blocks by eye, and saw no difference. I did not run the block script or compare a sha256 (the guard refuses both to a reviewer).
- **The rulings:** D-0306; events 2843, 2851, 2852, 2874, 2876 and 2917 in full; `T3.7b-words.md` at commit 7796aa0 (its item table, W2, W3, W6, W19 and the repairs); D-0309. W2 to W4, W6, W11, W13, W16 and W20 to W22 say what these ruled, apart from the points the draft itself lists.
- **Code read:** the head comments of `experiments/llm_client.py` and `experiments/evaluate.py` on the cap and the budget stop.
- **Tasks:** the records of T3.7, T4.3, T4.7, T5.5, T6.1 and T6.2 in `harness/tasks.json`.
- **Commands:** `./h check`: 16 lines, C0 to C15, all PASS. `./h run list --kind official`: no run listed.
- **What I did not see.** No score of any arm on a world of the study, no M5 value, no world key, no hash of a world ID, and not which worlds a format would pick. I worked out none of these.
- **A disclosure.** I opened no other reviewer's T3.7c report. While searching the working copy of `T3.7b-words.md` (changed, not committed) for "order" and "ten frozen", grep printed parts of a new section, "The points that the text turned up": words for F9, and a fragment about `ppo`'s ten seeds. I stopped there and read neither that section nor events 2950 to 2954, which it cites. My order for F9 (the lowest seed on every world first) was in my working notes before that. My words below are my own; if they agree with that section, count it as weak support, not as an independent second view.

## Findings

No finding is blocking. **Do the items treat every arm alike?** W2, W4, W6, W11, W13 and W16: yes. W20: yes for a difference at one level, not fully for a slope (minor 1). W21: no, it counts training runs for one trained arm of three (minor 2). W22: the order holds for the arms that call a model, but it is not yet one determinate order (major 1).

- [major] **1. W22 and F9: the order is not determinate, and F9 picks the worse one.**
  - W22 leaves the seeds of a world open. F9 plays both seeds of a world together, so a stop halfway loses half the worlds. Playing every world at the lower seed first loses second seeds before it loses worlds, for the same number of pairs.
  - Neither says whether "before the next pair" means starts or ends, or where a retry goes. By the letter, one provider's outage holds up every other model.
  - Nothing looks at whether the order was kept. No stop reads it and no duty names it.
  - PLACE: 10.4, W22.1, in place of "The brief fixes their order before the first run: ... before the next pair." and of F9. WORDS: "The brief fixes their order before the first run, as an order of starts: pair by pair, all arms of the campaign that call a model on a pair, in sorted order of name, before the next pair. The pairs come by evaluation seed, the lowest first, and within a seed in ascending order of `h(llm-subset, world_id)` (6), a shifted world by its base world. In the transfer set the four levels of a world follow each other in the order in which 8.10 names them, each as a pair of its own. A retry or a replay starts once its note is on file and its provider answers, and holds up no other episode. 7.1's checks list every first attempt that started out of this order; the paper reports them, and they stop nothing."
  - DIRECTION: none. It treats every model alike.
- [major] **2. W21.1 and F1: the first half of stop 12 has the fault that F1 repairs in the second half.** 7.1's checks run before a block is closed. On blocks 2, 3, 5 or 6 alone `ppo` has no episode, so "`ppo` without exactly its ten frozen training seeds" is true there and stops the checks. F1's condition stands after "or" and covers the second half only. PLACE: 7.1, stop 12, in place of W21.1's line and of F1. WORDS: "12. in a block that is read and lists episodes of `ppo`: `ppo` without exactly its ten frozen training seeds (4.3), or one of the ten without a completed episode." DIRECTION: none.
- [minor] **1. W20 on a slope.** The rule names one favoured arm for each test. A slope moves with a loss at either end of the curve. If `ppo` loses a training seed to its own error on a hard pair at a level near zero shift, `ppo`'s average there rises and the curve falls more steeply. That helps "declines", and so H4b, our own hypothesis. W20 says that "declines" favours the heuristic, so its condition does not apply. Condition 1's second estimate covers the pairs of C2.1 only. S5's reruns still flag the case. PLACE: 7.1, W20.1, after "Both are under this condition." WORDS: "A slope moves with what was lost at either end of the curve, so in H4a and in condition 2 both arms are under it." The next bullet then begins "If an arm that is under this condition for a test lost an episode", and its sentence names the arm or arms that lost one. A second test that must also reject cannot raise the error rate. DIRECTION: it can only make "declines", "rises" and H4b harder. Where "declines" is bad news for us, that leans our way, and both p-values are printed. prof-stats should decide whether S5's flag is enough.
- [minor] **2. W21.2 counts training runs for `ppo` only.** 7.1 says that the analysis cannot see a training run repeated before its checkpoint was frozen. That is as true of `sft-small`, a trained arm of ours with one adapter in a confirmatory family (H5), and of `ppo-ref` (8.8). PLACE: 7.1, W21.2. WORDS, in place of "for each of `ppo`'s ten final seeds": "for each final training seed of `ppo`, `ppo-ref` (at each of its levels) and `sft-small`". DIRECTION: against us, as disclosure.
- [minor] **3. W2.3 against H5's own rule.** W2.3 closes the list for C5.2 at T4.3 and says "Nothing later shortens the list". But gate G4 or 10.9 may drop the whole tier after T4.3, and section 1 then has the paper say "not run". By W2.3's letter C5.2 would count as not supported. PLACE: 7.5, W2.3, last sentence. WORDS: "Under 10.9, H3 as a whole may still become descriptive, and H5 as a whole may still be dropped before the first official run of `sft-v1`." DIRECTION: none; no result of H5 exists at that point.
- [minor] **4. F3a is not true as proposed.** M counts changes of sign from `j = 0`, so it reads `A_0` too. WORDS: "serves the slope, the locations and 8.5's categories only, never condition 1."
- [minor] **5. F12 needs one limit.** With "also where the pair dropped out because of it", an episode on a pair that has no `D` would have to be scored at an NS that is not defined there, against W4. WORDS, after "because of it": ", unless NS is undefined on that pair for every arm (5.4),".
- [minor] **6. F13 should name the blocks.** Block 2's list is due before T3.7, although `pac` plays later, and nobody would read that from the proposed row. WORDS, for the task column and the start of the row: "T3.7 (blocks 1 and 2), T4.7 (block 3), T6.1 (blocks 4 and 5), T5.5 (block 6) (lead)". The rest stands. If the lead plays the transfer set in another task than T6.1, name that one.
- [minor] **7. The cap on a line of the brief's list has no rule.** W3.7 says that a run's cap is never below the line's, and nothing says how the line's cap is set. A cap that is tight for one long-reasoning model ends that model's hardest episodes as budget stops. That is an unequal loss of pairs which the order of play cannot even out. `experiments/evaluate.py` states a floor in a comment only: the expected cost plus 38 reserves. PLACE: 7.1, W3.7, first sentence of the sub-bullet on the cap. WORDS: "The line's cap is set by one rule for every arm that calls a model, which the list's decision states: at least the episode's expected cost from T4.3 plus 38 times the client's reserve for one call." DIRECTION: none.

**F1 to F14, each judged as if placed:**

| Point | Verdict |
|---|---|
| F1 | right in aim; other words (major 2) |
| F2 | right as proposed |
| F3a | other words (minor 4) |
| F3b | right as proposed |
| F4a, F4b | right as proposed |
| F5 | right as proposed |
| F6 | right as proposed; it is needed, since the old sentence can be untrue |
| F7 | right as proposed |
| F8 | right as proposed |
| F9 | other words (major 1) |
| F10 | right as proposed |
| F11a, F11b | right as proposed |
| F12 | right, with one limit added (minor 5) |
| F13 | right, with the blocks named (minor 6) |
| F14 | right as proposed |

**Checked, and no fault found:**

- **W2** agrees with 9.6 and 10.9: T4.3's decision is already the latest point for dropping `pac-B` or `llm-C`. It works against us in H1 and in H3's `α`.
- **W3's stop 1** does not catch 10.4's lawful replays, since a record from a run that did not end ok is not a completed one.
- **W4** removes the pair for every arm and reads no difference.
- **W6:** the blocks each family reads cover its anchors, and declining to raise a cap now closes the block before a result is computed.
- **W11** keeps a failed test in the count.
- **W13:** with Z every curve that has a pair falls into one category, and M goes before Z.
- **W16** words a planner that is ahead as it words a policy that is ahead.
- **W20's lowest score** comes from each arm's own episodes. For `ppo` it enters one of ten seeds, which is what `NS̄` averages.

## Questions

1. Major 1: does the lead accept the order of starts, seeds before worlds? If not, which order, and why is losing whole worlds better?
2. Major 2: on which blocks do 7.1's checks run when the auditor is about to close block 3 or block 6 alone, and what does stop 12 do there in T3.7b's code?
3. To prof-stats, minor 1: is S5's flag enough when `ppo`'s own loss near zero shift steepens a decline, or should both arms be under the condition for a slope?
4. Minor 7: what cap will stand on the lines of `llm-v1`, and is it set by one rule for all models?

## Verdict

revise. The items say what was ruled, no main claim gets easier through them, and the ones I was asked about treat the arms alike except where named. Two passages need other words before they are frozen: the order of play, which two people would not yet write down as the same list, and stop 12, which would stop the checks on every block that `ppo` does not play. Both are repairs of a few lines, and the words are above. With majors 1 and 2 placed, F1 to F14 settled as in the table and the minors answered, I expect to pass on the changed blocks alone.
