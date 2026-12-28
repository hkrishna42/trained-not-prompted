<!-- task:T2.9b | reviewer: prof-or | verdict: revise | 2026-12-28T00:28:23Z | S-0445 -->
## Evidence checked

**What I read.**
- The package `docs/review_packages/T2.9b.md` and the whole draft `docs/review_responses/T2.9b-amendment-draft.md` (1,035 lines; b667b55, merged unchanged at 11c7f8b).
- `docs/review_responses/T2.9a-words.md`, third version, whole. D-0309 and D-0310.
- Ledger events 2922, 2928, 2935, 2936, 2939, 2940, 2942, 2971 and 2974 to 2976.
- The pair after all five texts (`t29b-amended-1/`), against `t37c-check3-ab/` with `diff`. In place: env_spec 3, 7, 9, 11, 12, 15.3, 16 (item 21), 17; protocol 4.2, 4.7, 5.1, 5.4, 7.5, 7.6, 8.1, 8.4, 8.6, 10.1, 13.1.
- The red team's scripts p3, p3b, p12, p14 and p14c, and the outputs p3, p7, p14_profit, p14_table and p14c. All are scratch figures on made-up stores.
- `src/storegym/env.py`, lines 255 to 277, for how each cost enters the reward.

**What I checked.**
- `git diff --stat prereg-v1 HEAD` on both frozen documents: empty. `./h check`: 16 PASS, no FAIL. I spot-checked two old passages (X3.1, X3.7) in the base pair: each is there once. I did not repeat the lead's check of all 61.
- **Tail.** An order on day t arrives on t+1 and is written off after sales on day t+S. So the first order that cannot spoil inside the episode is placed on day T-S = 159 at S = 21. Day 152 covers that. The pretended ends are T-112 = 68, T-84 = 96 and T-56 = 124, and at least 56 days follow each.
- **Books.** Goods are paid for on arrival, and stock on order is neither paid for nor counted. So X3.1's "pays its fee and brings nothing" is right.
- **X6's identity.** Goods sold, spoilage, disposal and holding all scale with the true unit cost, and the order fee does not. So profit under the shift is profit without it less `s_c` times those four. Right.
- **The 30%.** (1 - g) x 10/7 > 1 exactly when g < 0.30. Right at list price only (finding 1c).

**Statements.** I worked out no world key, no hash and no draw of a real store. I read no M5 sales or price value and no score of any arm, and I ran no simulation. This context did not rule on X1 to X6. Another prof-or context did (2928, 2935, 2976), and some findings below correct its words. I read 2928 and 2935 earlier, while reviewing T2.6d and T3.7c. I have opened no other reviewer's report on T2.9b. The brief hints at no verdict.

## Findings

- [blocking] **1. X6.1: the sentence printed "whatever the outcome" is untrue on one of H4's two scales, and names only one of the habits.**
  - **(a) The yardstick moves too.** "A change in the advantage here comes from the arms' habits" holds on the scale of the gap without shift. On each level's own scale the advantage is also divided by that level's `D`, and `D` changes because the reference planner knows the true cost and `naive` does not. Two arms with equal costs would show a change there with no difference in habits.
    - Example from p7 (8 made-up stores), 3/5/14 against `naive`. The profit lead goes from 1,602 without shift to 1,740 at `s_c` = 3/7. `D` at 3/7 is at least 7,199 + 2,157 = 9,356, since a fixed policy earned 7,199. The mean `D` without shift was about 3,500 on the red team's ten stores. So the lead in profit rises a little while the lead on the level's own scale falls by more than half. This mixes two sets of stores and is a rough guide only.
    - Wanted, in place of "A change in the advantage here comes from the arms' habits and does not show that either adapted.": "Measured against the gap without shift, a change in the advantage here comes only from the arms' habits. Measured against each level's own gap, it also comes from the change in that gap, which at the outermost level was `<mean D_J/D_0>` times its size without shift. Neither shows that an arm adapted."
  - **(b) Waste is a habit too.** What counts is an arm's total of these costs. In p7 `heuristic` loses 59,383 per unit of `s_c` and 3/5/14 loses 51,004. Markdown volume and stock thrown away are in that total as well as high prices.
    - Wanted, in place of "An arm that sells fewer units at higher prices does relatively better ...": "An arm for which these costs are lower, because it sells fewer units at higher prices or throws less stock away, does relatively better where the books understate the cost, and relatively worse where they overstate it."
    - Wanted, after "`<y>` for the tuned heuristic": ", of which `<x_w>` and `<y_w>` were spoilage and disposal".
  - **(c) At 3/7.** "Selling less is itself a gain" is false above list. A SKU with a 25% margin then costs 1.07 times list and still earns at 1.20 times list, and the same paragraph reports sales above list. Wanted, in place of "so for those SKUs selling less is itself a gain": "so every unit of those SKUs sold at or below list price loses money, and selling fewer of them is itself a gain".

- [major] **2. X3.2, L12: the end value also credits a policy with no end-game, and no check in this text sees it.**
  - An arm that always holds more short-dated stock than it will sell ends the episode with stock counted at cost, and the spoilage that follows is never booked. The gate compares a policy with itself, so it is blind to this. S15 counts stock at cost on day 151 in the same way, so it does not remove it either.
  - On made-up stores the stock beyond what could still sell was 115 for `heuristic` at attempt 0, and 1.9 to 4.3 for the three base-stock policies (`p14_profit.txt`). Against a mean `D` of about 3,550 that is up to 0.03 NS. It is an upper reading, since part of that stock would sell. It favours the heuristic, so it leans against H2.
  - I ask for no change of the store. I ask that it be said. Wanted at the end of L12's second cell: ". The same rule credits an arm that always holds more short-dated stock than it will sell, with no end-game at all, because the spoilage after day T-1 is never booked. T2.9's probe does not measure this, since it compares a policy with itself, and protocol 7.5's S15 does not remove it. S12's re-scoring at v_T = 0.5 takes off half of it, together with half the value of good stock".

- [major] **3. X3.7, "What is played": the list has no end-game for shelf-stable goods beyond the last day, and does not combine the edits.**
  - Every stock-up, run-down and N1 to N3 acts on perishables only. A buyer who knows the closing date first stops replenishing dry goods that already cover the days left. That saves order fees and loses no sales. By hand it is worth at most about 0.003 NS: up to 5 orders of 0.25 for each of 20 SKUs, on a `D` scaled up to 50 SKUs.
  - It is small alone, but the gate's worst policy stands near 0.025, and a tuning loop would find the sum.
  - Wanted, after "each with its control.": "Two more are in the set. N4: from day `T - 28` on, no order for a non-perishable SKU whose stock on hand and on order covers its own mean daily sales times the days left. N5: the stock-up, no markdown on stock that outlives the episode, no order on the last day, and N4, all together."
  - This can only make the gate stricter.

- [major] **4. X3.7, "Nothing before the tail" (my open point 2): as worded, the check cannot fail on the named set, and would misfire on any other.**
  - Every edit in the set begins on day T-21 or later (p3, p12, p14 and p14c), so the gain before the tail is exactly 0 by construction.
  - If the brief adds an edit that begins earlier, one saved fee of 0.25 is about 0.00007 of `D`, 70 times the limit. An edit that is only better stock control fails as well. Either would lengthen the tail, and with it X4 and S15, for no end-game.
  - The author's repair, the smallest number of whole weeks that passes, is right. What is missing is when it applies. Wanted, as the whole bullet: "**Nothing before the tail.** For an edit that begins inside the tail, the gain in profit over the days before the tail is exactly 0; anything else is a fault of the script. An edit that begins earlier is checked if its `u` is above 0.01: its mean gain over the days before the tail, divided by the same pair's `D`, is then not above 0.000001. If it is, the tail is too short and becomes the smallest number of whole weeks that passes, and a decision records it. This is checked on the edit at the true end only."
  - prof-stats set the 0.000001, so this wording needs prof-stats' agreement.

- [minor] **5. env_spec 11, item 5, and L24 say that the end-game is "bounded by L12".** The draft lists item 5 as still true. L12 gives no bound, and X3.7 says itself that the probe bounds only what was tried. Wanted in item 5: "The end-game such knowledge could earn comes from the two gaps of L12. T2.9 measures its size for scripted policies, which is no upper limit." In L24, "It is bounded by L12 and audited" becomes "It comes from L12's gaps and is audited".
- [minor] **6. X6.1, the two directions as one.** Each direction has its own set of pairs (8.4), so the two slopes are exact opposites only on the pairs that both keep. Wanted, after "with opposite signs": ", on every pair that both directions keep".
- [minor] **7. X6.1 and X6.2, the mean price.** On a SKU-day with nothing to sell the price has no effect, and a trained policy may set any price there. Wanted, after "averaged over SKU-days": "; beside it stands the share of SKU-days that open with nothing on hand, on which a price has no effect".
- [minor] **8. X3.7, "none of the red team's first set is dropped" has no pointer.** Wanted: "the red team's first set (ledger event 2922, finding 3)".

**My answers to the draft's open points.**
1. X3.2, "protocol 5.4's gap D": yes.
2. The repair of the tail: yes to the rule, with finding 4's condition on when it applies.
3. X6.2: yes. It is a quotation of its own, and S4 rightly keeps it, because it describes both arms' prices and not what the heuristic's books assume.

**The package's question to me.** The tail is right. The gate's form and its two sizes are right, and I found no way for the control to excuse an end-game that gains only at the end. The list of end-games needs finding 3 and L12 needs finding 2. X6 says too much in one place and too little in two (finding 1).

**On the last sentences of "Size":** from the store's side they are right. Whether Hari must approve them is the integrity-auditor's to say.

## Questions

1. The scripts that define the end-games (p3, p12, p14, p14c) are in a scratch folder that a reboot can clear, and `git ls-files` finds none of them in the repository. X3.7 calls the control "the same code", and the ledger gives N1 to N3 in words but not p3's order formula. Who commits them, and when, before T2.9's brief names them?
2. Does prof-stats accept finding 4's wording?

## Verdict

revise. The store side is sound: the tail, the pretended ends, the two sizes and the account of what an order on the last day costs all hold against env_spec and the red team's code. One thing must be fixed before a pass. X6.1 puts a sentence in the paper whatever the outcome, and on each level's own scale that sentence is not true, because the reference gap moves with the cost as well. Findings 2 to 4 are gaps that a practitioner would notice: a standing credit for overstocking that no check here sees, no end-game for dry goods, and a tail check that cannot fail on the set it is given. Each has its exact words above, so one short round should do.
