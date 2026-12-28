<!-- task:T2.9c | reviewer: prof-rl | verdict: revise | 2026-12-28T18:54:12Z | S-0445 -->
## Evidence checked

Round 3, on the page's third version. By reading; no test was run and nothing was computed.

- **The answers:** `docs/review_responses/T2.9c-round2.md` in worktree `agent-abac7734da7f554e8`, whole, with the seven further gaps.
- **The page:** `T2.9c-supplement.md` in the same folder. I read U25 and U26 whole, "Seen, not changed", "Whose approval", the words for Hari and the deviations table. `git show --stat 593430a1...` confirms the commit and its two files.
- **What changed:** `protocol-round2-to-3.diff` in `scratchpad/t29c-lead5/`, whole. In the placed text of case 1 I read around the changes: the pilot in 4.3, the list in 7.5, 13.2 from its start to the framing rules, 13.4, 10.10's row on the four campaigns, and the lines that name `ppo-ref`. 7.1's rules on official training runs are from my reading in round 2; the diff does not touch them.
- **Decisions** D-0511, D-0513 and D-0516, whole. D-0512 was not opened. Notes 4641 and 4642.
- **Run R-20261228-184529-cff69f** (`stdout.log`): twelve placements, each old text found once; the ten tests pass on cases 1, 3, 4, 5, 6 and on 1 with U21; the hashes of case 1 are those of the package.
- `./h check`: PASS on every line, C0 to C15, ledger at 4657 events. `./h run list --kind official`: empty, so no arm has been on a test world.

**Round 2, finding by finding** (event 4627)

| Finding | Now |
|---|---|
| blocking, a raise of the cap at a third date | settled. prof-stats' sentence is as strict as mine or stricter |
| major 1, the first model by name takes the loss | settled. Played to its end, a round shares the loss, and guards and practice stay in the sum |
| major 2, attempts under an old `E` | settled. The second wait is needed, and my words had missed it |
| major 3, the settings of the reflection's call | settled, in 9.7 and in T4.5's row |
| the six minor ones | settled |

**The points put to me**

- *The rounds* (point 1 of the answers). Sound. That no guard counts and attempt 0 is frozen for every model if the API cap itself stops a round is symmetrical between the models. It leans towards `ppo` in H1, and 9.6 names that.
- *The second wait* (point 4). Agreed.
- *Further gap 7.* Yes, take the wider rule: major 2.
- *Further gap 6.* They are official runs of the campaign `train-v1`: major 3.
- *Further gaps 3 and 4* stay open by the lead's ruling. I do not object. Both are old text or carry a label.
- *U26.* No objection. It is Hari's promise to give.

## Findings

- [blocking] **U25.2, U25.7 and U25.11 (D-0516), the list of models after a late raise: for H1 this rule leans towards our own arm, it is not named, and the abstract can then say something untrue.** *Case:* Hari has released `tier1-v1` early, and T4.3's decision comes after it. With the old cap, cut 4 drops `llm-C`. He raises the cap, and `llm-C` is tuned and played on every pair. By the new words it is not on 7.5's list, and its result is secondary. Say that `llm-C` is clearly above `ppo`, and `llm-A` and `llm-B` are below it. H1 is then supported on two models. 13.2 prints "These policies also closed more of the gap than each prompted language model tested", 13.4 finds no model "established ahead of these trained policies under H1", and a title that names prompting is kept. But a prompted model that we played did better. H1 itself (section 1) speaks of "each prompted language-model arm". *Why the rule is not needed there:* H1 and C5.2 need a lead over every model. One model more can only make them harder to support, whatever was known when it was added. So taking it off the list protects no error rate and removes a rival. H3 is different: there `pac-B` changes `k`, and the old cap's list is right. *What would settle it,* in 9.6: "7.5's list for H3 has only the comparisons that T4.3's calculation gives with that cap; the others are played and are secondary. A prompted model that the raise kept stays on the list of H1 and of C5.2, because one model more can only make these harder to support." 7.5, the row in 11.1, the changelog row, the deviations line and the words for Hari follow. That a finding for `llm-C` against `ppo` is then a test that was added with scores known leans against us; prof-stats should say whether it needs a sentence. If the lead keeps the ruling as it is, three things are needed: the lean named in the item and to Hari, a sentence in the abstract with the result of each model that was played and is not on the list, and a condition in 13.4 for it.
- [major] **U25.14, 13.2: an H1 that is not tested can hide a model that did better.** *Case:* a late raise with the old cap at cut 7. All 24 pairs are played, and `llm-A` is above `ppo` with an interval well away from zero. The abstract says only "There is no confirmatory result against `<model>`". The reader learns of the result in the body at best, and the silence helps us. *Words to add to the sentence:* "In the runs that were played, the difference (these policies minus the model) was `<Δ̄>` (95% interval `<lo>` to `<hi>`), a secondary result." This goes in whatever the sign is, so nobody chooses.
- [major] **U25.15, 13.4, further gap 7: the wider rule should go in.** The answers say that the two cases differ because nothing was "bought or tested after a look at scores" if `llm-v1` is not run. That does not hold after an early release. Hari can then decline to raise the cap with `ppo`'s scores on file. `llm-v1` is not run, the condition holds by itself, and the title may say that training beats tuning in a study whose prompted rivals were never played. A missing test is no answer in our favour, whatever the reason for it is. *Words,* in the place of U25.15's clause: "and H1 was tested, that is, its test was computed against at least one model (it is not if `llm-v1` was not run, or after a late raise of the cap that leaves H1 untested, 9.6)". A neutral title is not touched by this.
- [major] **Further gap 6: the training runs of `ppo-ref`.** My answer: they are official runs on train worlds, and they belong to `train-v1`. The transfer gap is printed (8.8). By 7.1 a figure enters the paper only from an official run, and the four decisions together hold all that can be trained again from frozen files. The rules of 7.1 on training runs should hold for them as for the final policy: started again only after a failure by 10.4, no seed left out, and the starts counted. Three things follow, and the text says none of them:
  1. *The version.* 7.1 allows one completed training run for each version and training seed, and it makes the version from the code, the config and the budget. For `ppo-ref` these are the same at all nine family-directions, so by the letter eight of nine runs with seed 200 are second looks. *Words for 7.1:* "For `ppo-ref` the version also names the family-direction and the level; its seeds are 200 to 202."
  2. *When.* `train-v1` is made once, and its decision comes before its first run, which is the final policy's in T3.6. So `ppo-ref`'s runs have to be on that list. The date in event 4642, before T6.2 trains the first of them, is too late. *Words for 10.10's row on the four campaigns:* "`train-v1`'s decision also lists the runs of `ppo-ref`, which are made in T6.2 after `arm:ppo` is frozen".
  3. *A freeze.* 10.8 has the auditor check `ppo-ref`'s checkpoints "at the freeze", and no text names that freeze. *Words for T6.2's row:* "`arm:ppo-ref` is frozen before its first episode in `shift-v1`".

  This can go on this page or into a later amendment, but it has to be in force before `train-v1`'s decision is filed. Please say in writing which it is.
- [minor] **4.2, "An arm stops before `N` only if", against 9.6 and 10.4.** The list there has the crashes, the implausible score and the validity failure. By 9.6 a prompted model now also stops early for want of money, and by 10.4 a loop ends if the model is no longer served. Add a point: "for an arm that calls a model, 9.6 or 10.4 ends its loop".
- [minor] **The words for Hari, the opening.** It speaks of sixteen points and then counts ten, two, one and two. U26 is missing from the count. Add: "One (U26) is a promise of yours about the money cap."

**Leans.** Named in every changed item but U25, for the reason in the blocking point. For U26 "nowhere by itself" is right.

**On the brief.** It named no verdict and gave the open points as questions. The rule in the blocking point came in after round 2, by a ruling of the lead, and no reviewer had read it before.

## Questions

1. If a raise after a test score keeps `llm-C`, and `llm-C` is above `ppo`, what does the abstract say of it, and does a title that names prompting stand? Please answer with the sentences of the text.
2. prof-stats and the author: is there an error rate of H1 or C5.2 that suffers if a model is added to the list with `ppo`'s scores known?
3. Do the words on `ppo-ref`'s training go in here, or in an amendment before `train-v1`'s decision?

**Not checked.** The code that does not fit yet (`analysis/confirm.py`), which the author and the lead read and did not run; T3.7f has it. The statistics of U23.5, which are prof-stats'. The author's scratch script on the rounds, which is no registered run and has no figure on the page. I hashed no file. Cases 2 and 7, and 2, 5, 6 and 7 with U21, were placed and not tested. Case 1 without U26 was placed outside the ledger, by the author's word only.

## Verdict

revise. Every finding of round 2 is settled, two of them better than in my own words. What holds the page up is new. The rule on the list of models is right for H3, but for H1 it takes a rival off the list that could only have made our claim harder, and it lets the abstract and the title pass over that rival's result. That would be the worst sentence in this paper to get wrong. It is closed by one sentence in 9.6 and the lines that follow from it. If that is settled and the three major points are answered in writing, and nothing else changes, I expect to pass on the changed blocks alone.
