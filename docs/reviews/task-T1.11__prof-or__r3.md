<!-- task:T1.11 | reviewer: prof-or | verdict: revise | 2026-12-25T19:53:09Z | S-0445 -->
## Evidence checked

Round 3: items B2, D5 and D6 only. Read-only. I ran no tests, no registered run and no code beyond jq, grep and git. I opened no other
reviewer's round 3 report and no output of the cited full_size and lead_time runs.

- **Read on main (e6dba95):** the package; the draft's B2, D5, D6, "The merge" and its changelog rows; A3 and D4 again, where B2 leans on them.
- **The planner's code:** `experiments/refdp.py` on main, `plan`, `age_blind`, `AgeAware`, `age_aware_candidates`, `Choice.act`, `choose`,
  `Oracle.report`. Against D-0235, D-0288, D-0295 and events 2425, 2427, 2428, 2432, 2497, 2527.
- **B2's quoted figures:** R-20261225-142207-2c6ac7 (the four gains and errors) and R-20261225-171002-a460da (6, 6 and 4 cases; 3.4% to
  15.6%, 0.2% to 3.7%, 2.6% to 5.5% of D*) hold when I recompute them by jq. Both are scratch, on constructed instances.
- **Which kinds are played, on the final planner:** R-20261225-171002-6de4db (scratch, constructed world, seeds 0 to 3), rows counted by jq.
- **The amended copies** (`t111-amended-r3`): 4.3, 4.5, 5.4, 5.6, 10.6, 13.5. My three wordings of round 2 are in.
- **Both frozen documents** still equal be73a69 (`git diff --stat`, empty). `./h check`: no line without PASS.
- **D5's count:** 35 reports and 151 lines marked minor, by grep. I checked the disposition of my own minors, not the others'.

**Not checked:** I did not run the draft's script, and I did not check the 71 points "in the signed text already" beyond my own.

## Findings

**D6: accept, without the direction.** My round 10 point rested on an "if": tuning favours configurations that clip less on dev. Attempts are
kept on NS, not on clipping, so nothing in the design establishes it. The fact that the dev pairs are the ones tuning selected on
stays in the text, and that is the part I need. No sentence claiming a direction is left in the amended 4.3.

**D5: accept.** The three changes alter no rule, and my own minors are accounted for rightly.

**B2: revise.** What it says about the exact plan, the restricted plan, the choice by simulation and the age-aware ordering rule matches the
code. The four conditions are there, and the direction of the 0.9 trigger is right. Three points need fixing. Each is a matter of
words, but Hari approves this text and it may not change at the merge.

- [blocking] **B2.1: one reopening condition, read literally, has already fired by sampling noise.** "A candidate is valued above the exact
  optimum" does not say which value. The planner's stated value of a non-exact plan is an estimate on 200 paths. In
  R-20261225-171002-a460da it lies above the optimum in 2 of 16 cases: L2-S0-mu4.0 seed 1 (951.19 against 950.03, se 3.99) and L3-S0-mu3.0 seed 1
  (711.49 against 710.82, se 3.15). The same plans valued exactly lie below it. A list that decides when a "final" normaliser may be
  reopened must have one reading. Words that settle it: "a candidate's value, computed exactly, is above the exact optimum, or its
  estimated value departs from its exact value beyond sampling error;". The second half is D-0295's own wrong-if.
- [blocking] **B2.1, 5.4, 11.2 and 15: the base-stock rule is also of the heuristic's kind, and the text says only the age-aware one is.** H*
  is a base-stock or (s,S) rule. On a non-perishable, with `m_Q` = 0 and no overstock trigger, it is an order-up-to rule at the base
  price, which is what `base-stock` is. In R-20261225-171002-6de4db every SKU played by `base-stock` is a non-perishable: 1 SKU at +4 and 4 at +6, on each of the
  four seeds. So the disclosure that condition (iii) of event 2427 asks for is too small in the lead-time family, which H4 reads. At a
  one-day lead time the kind cannot arise, so the fixed sentence on the test pairs is right as it stands. Words that settle it:
  - B2.1: "**The age-aware and base-stock rules are of the same kind as `heuristic` (4.10),** which orders up to a level too. So four
    conditions hold". In the first condition: "Ledger events 2427, 2432 and 2497 and D-0295 define the age-aware rule, and D-0235 and
    D-0295 the base-stock rule." "It" becomes "they" in the four conditions. The sentences on the author and the safety factor name
    the age-aware rule.
  - B2.4, after "the mean over pairs of the pair's own share": "At lead times above one day the paper also prints the two order-up-to
    kinds together, as the share on which the planner played a rule of the heuristic's kind."
  - B2.13: "two of them order-up-to rules of the heuristic's kind at true parameters". The items table and the changelog row
    (M3) follow.
- [blocking] **B2.1: `age-blind` is described by the half that does not matter for non-perishables.** "A dynamic programme that ignores how old
  the stock is" is the whole description. Above a one-day lead time the plan also treats the demand before today's order lands as
  certain, at its mean (`lead_demand`, `Choice.act`). For a non-perishable there is no age to ignore, so there that is the
  simplification that matters. In the same run the kind is played on 12, 24 and 20 non-perishable SKU-mornings at +2, +4 and +6. An inventory reader would ask at
  once why an item that never expires has an "age-blind" plan. Words that settle it: "`age-blind`: a dynamic programme on total stock,
  kept under a number of days of mean demand. It ignores how old the stock is. Where the lead time is above one day, it also takes the
  demand before today's order lands as certain, at its mean; for a non-perishable that is what separates it from the exact plan." The
  name may stay.
- [minor] **B2.1, "the best static price".** The code takes the allowed price with the largest margin times demand, leaving out stock and
  spoilage. B1 says that this is not the best static price where a case outlasts its demand. Words: "the static price that earns most
  when stock does not limit and nothing spoils".
- [minor] **The markdown can be absent.** The grid holds zero markdown steps, so an age-aware plan may never mark down. None of the plans
  chosen in R-20261225-171002-6de4db does so, but the fixed sentence in 5.4 says "with expiry-triggered markdowns" whatever happens. Words for B2.1:
  "or none, one or two grid steps lower". For 5.4, print beside the share how many of those plans have no markdown.
- [minor] **B2.1, `base-stock`.** Say what level it orders up to: "a fixed number of days of mean demand, chosen from a grid". It has no
  weekday pattern and no separate safety term.
- [minor] **B2.2.** In the 16 small instances `base-stock` was chosen in none, so "so that the other kinds arise" promises more than the evidence
  has. "Each report names the kinds of plan it covers" is the right guard. Add: "a kind that is never chosen there is named as not
  measured."

**To the package's question.** The kinds are the right four and the names can stay. The descriptions are fair for `restricted`, and for
`age-aware` after the two small changes. They are not yet fair for `age-blind` and `base-stock`.

## Questions

1. Is there any reason, other than event 2427 having been written about the age-aware rule, to leave `base-stock` out of the disclosure?
   If so, state it in B2 with the reason. If not, take the words above.

## Verdict
revise, for B2 alone. D5 and D6 pass with me. B2 is honest about what the change makes easier for us, and it describes most of the planner
correctly. It still understates how often the yardstick is a rule of our heuristic's kind at long lead times, leaves out the main
simplification of a plan that non-perishables get there, and has a reopening condition that noise can meet. If the three blocking
wordings are taken as written, I need only the diff to pass. This verdict does not pass T3.3, and B2 comes back if T3.3's round 2
changes the planner.
