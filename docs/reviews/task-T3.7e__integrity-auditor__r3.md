<!-- task:T3.7e | reviewer: integrity-auditor | verdict: revise | 2026-12-29T17:14:56Z | S-0445 -->
## Evidence checked
All on the code at 71b285bd, in a copy made with `git archive`, with the ready environment. All stores are constructed; no arm has a score. Nothing under `blobs/`, no world file and no `by_sku.jsonl` of the lab was opened, nor the task's tracker entry.

- **Read:** round 3 of the package; `docs/review_responses/T3.7e-round2.md`; the whole change of `analysis/products.py` since ae1f9f5e; what the page gained since then (sections 3, 8, 10, 11, 13, 14 and 16); D-0562, D-0563, D-0565. Not read: the tests as a whole.
- **The author's tests of this round's rules,** 26 chosen by name, with both of my trials of round 2 among the cases: all passed.
- **My own trials,** three:
  1. A store at the levels of `d_L` on which the perishable that is not planned by the age-aware rule is planned as `base-stock` (Finding 1).
  2. A search: `lists()` itself on 1500 made-up stores of 12 items, 3 stores and 2 seeds, four items in the place of ten. It asks by rank whether one item's gap in one store is a combination of the open kinds, the open classes and the store, within one level.
  3. The same along a curve: 300 stores for `f_S` and 300 for `d_L`, half of them with one pair lost.
- **The two cited runs.** R-20261229-162524-bd29e9 (commit 56c79d31, 353 passed) and R-20261229-163755-676dcb (commit 5727184f, 1357 passed): exit 0, clean trees, the last lines of both logs as the package says. No file of `analysis`, `src` or `experiments` changed between 5727184f and 71b285bd, and `products.py` and its tests did not change after 56c79d31.
- **`./h check`:** 17 lines, all PASS (C4, the runs' output files, among them).

## Findings
- [blocking] **1. An age-aware row that is held back beside the class can be worked out from the open rows, and with it one item's gap in one store.** Place: `gap_by_kind` at a level of `d_L`, rows `base-stock` (or `restricted`) and `age-aware`, beside `gap_by_item`, row `non_perishable`, and `gap`.
  - Why: E65's second rule finds that what is left of the perishables is too few, and holds back `age-aware` for it. But the kinds divide the whole, and `openness()` asks of what is closed only whether it has ten items by itself. `age-aware` alone has them, so the other kinds stay open. The store less the open kinds is the held row. And if what never spoils and the few perishables stand in one kind, that kind less the class is the few perishables.
  - A reader can know this: the age-aware rule is for perishables only (4.5), and the open rows say that the other kinds have no items.
  - Shown: `base-stock` on the two items that never spoil and in one store on one perishable, the age-aware rule on every other perishable, two in the place of ten. At level 1 `age-aware` is "held back", while `base-stock` 0.662 and the class 0.647 stand. Their difference times the printed sum of D is 40.8, and 39.5 at level 2; the closed value is 40. The shares of the SKU-pairs stand too.
  - If the perishable is planned so in both stores, `base-stock` and the class both print the mean of the pairs' own shares at level 1. So the few perishables' share and their mean both follow, which D-0437 (3) keeps in.
  - The author's test has the perishable planned `exact`, a kind that is then closed for its own items. That is why it did not show.
  - How often: the search found such a combination in 89 of 767 stores at a lead time of two days, and in none of 733 at one day. Not each of the 89 can be known to a reader; the case above can.
  - In the study `base-stock` or `restricted` would have ten items or more by what never spoils alone, so ten items do not protect it. Whether it occurs there I do not know.
  - The same cause shows along `f_S`, more weakly. In 20 of 300 stores a combination of open rows gives one item in one store. Of the four that I looked at, two are of this kind: `exact` and `restricted` are held at a level, `age-aware` stands there and on the test pairs, and the store less it, at the two, differs by the item that changed its kind. That is exact only if nothing else moved among the other kinds. The other two need a class of perishables whose overlap with a kind no reader knows; I accept those.
  - What would close it: whatever a held row's kinds add up to, as the open rows, the class and the store give it, has to be asked as the groups themselves are, within a level and against the earlier ones.
- [minor] **2. The leak trial still has no owner** (events 3458, 3459). Answer 5 says well what it needs. Until a task has it, only the lead's memory stands before a push.

**What is repaired.** Finding 1 of round 2 on my case and on the author's near case; finding 2 at a lead time of one day, where the search of 733 stores found nothing; the two minor ones. The four further ways that the author found are real, and I thank them for writing them down first. The rank from the rows' products held in every trial that I made.

## The four points for my ruling
1. **Three or more large rows, and two that nearly give a small group.** May stand where a reader would have to know which items two rows share. It may not stand for the rows whose relation is public: the store, the class of what never spoils and the kinds of plan (Finding 1).
2. **S10 along a curve that lost a pair, nearly.** May stand for this study: by the counts of the fit every source that has items has ten or more, so no row of S10 is a small group's. If a later fit gives a source one to nine items, the point comes back to me before the analysis is run.
3. **The whole store by pair at a level of `f_S`.** May stand. The figures are the store's (D-0307), and what they tell is about all perishables together. With 30 perishables and book lives from 3 days on (P35) every one of them moves at each level, so the group has more than ten items.
4. **What the words "held back" tell.** May stand. They say that something changed or was lost in one store, and give neither the store nor an item nor an amount.

I take the check on two analysis runs around a repair, as section 10 has it: before the second folder is committed.

## Questions
1. What do the open files show on my case at both levels of `d_L`, with the perishable in one store and in both? Please make it a test, with `base-stock` and with `restricted`.
2. Which sums does the repaired rule ask? Please write on the page, for a lead time of one day and for a longer one, what the store, the class and the open kinds leave over.
3. Does a search like mine, over made-up stores, find anything after the repair that a reader can know? A search belongs beside the hand-made cases, since three rounds have each found one more case.
4. Which task owns the leak trial, and does T3.8's brief name it as a condition?

## Verdict
revise. The repairs of round 2 hold on the cases that they were made for, no estimate or test is touched, and the runs trace. But one of the new rules holds back a row that the open rows beside it give away, together with one item's value in one store. It is the same kind of fault as in rounds 1 and 2, in one place, and the same rule that was written this round has to reach one step further. My four rulings stand whatever becomes of it.
