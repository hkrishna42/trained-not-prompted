<!-- task:T2.9b | reviewer: prof-or | verdict: pass | 2026-12-28T01:17:26Z | S-0445 -->
## Evidence checked

**What I read.**
- "Round 2" in `docs/review_packages/T2.9b.md`, `docs/review_responses/T2.9b-round1.md`, and the joins in ledger event 3052 with event 3054.
- The full `diff` of `t29b-amended-1/` and `t29b-amended-2/`, both documents.
- In the draft at 98976f3: X3 up to X3.3 and from the gate to X3.13, X6 whole, "Open points for round 2", "What is mine", "If an item is refused" and the first part of "The merge".

**What I checked.**
- **My words of round 1** against the new pair. Findings 1 to 7 stand as given, and finding 8 stands in the form of J3. No "bounded by L12" and no "last 14 days" is left in the body of either document.
- **A day that opens with nothing on hand.** The trajectory holds `sales`, `spoiled` and `on_hand_end` per SKU-day (`experiments/evaluate.py`, line 111). By env_spec 3 the stock after the morning's delivery equals the sum of these three.
- **The red team's scripts** in `tests/redteam/scripts/` (0d6b8d4). `p3_endgame.py`, `p12_close_endgame.py` and `p14c_mild.py` are equal to the scratch copies I read in round 1.
- **N1 against the milder stock-up at 1.0.** N1 sets the order (`p14_endvalue.py`), and the milder one takes the larger of its own order and the policy's (`p14c_mild.py`). They are two edits, as the author says.
- `git diff --stat prereg-v1 HEAD` on both frozen documents: empty. `./h check`: no FAIL. I did not repeat the lead's check of all 70 old passages.

**Statements.** I worked out no world key, no hash and no draw of a real store. I read no M5 sales or price value and no score of any arm, and I ran no simulation. This context did not rule on X1 to X6; another prof-or context did. I have opened none of the other three reports of round 1 and no report of round 2. The author's answers and event 3052, which I was pointed to, summarise the other three. The brief hints at no verdict.

## Findings

No blocking and no major finding. All eight findings of round 1 are settled as I meant them.

- [minor] **N4 leaves open how the mean sales and the days left are counted.** The stock-up in `p3_endgame.py` takes the mean over the days that did not sell out, and counts today among the days left. Wanted in X3.7, after "times the days left": ", both counted as the stock-up counts them". T2.9's brief can settle it just as well, so nothing hangs on it.

**Answers to the package's questions.**
- **J3:** right. Event 2922 reports the first edits and 2942 lists them.
- **J4:** right. The slopes are opposite pair by pair, and the sentence now claims no more than that.
- **J5:** right. It is the mean of `D_{p,j} / D_{p,0}` that 8.4 already prints, at the outermost level and on the curve's own pairs.
- **N4 and N5:** right, with the minor above. N4 begins on day 152, the first day of the tail, so the check before the tail gives exactly 0 on it.
- **L12's new sentences:** right, and they claim no more than the figures carry. The draft calls the 0.03 NS "at most about" and says that it leans against H2.
- **A day that opens with nothing on hand:** right. The three fields are all 0 exactly when nothing could be sold that day, the morning's delivery included.

**Answers to the draft's open points for me.**
- **X3.19:** yes. My sentence says what the old one said, so taking the old one out loses nothing.
- **X3.7, the edits with no version for a pretended end:** yes. Writing them first, with the check that at the true end they play exactly as the red team's own, is the right safeguard. It also covers the edits that do not stop by themselves after a pretended end (event 3054).
- **X3.7, where the scripts are:** yes. This settles my question 1 of round 1.

**J1, from the store's side:** I agree. If the end value stays although the gate has fired twice, a result that S15 cannot test should not be called established.

## Questions

None that I need answered before a pass. My question 2 of round 1, whether prof-stats accepts the wording of "Nothing before the tail", is J8 and is prof-stats' to answer.

## Verdict

pass. The sentence beside the unit-cost directions is now true on both of H4's scales and names waste as well as price. L12 says openly that the end value credits a policy that overstocks. The set of end-games covers dry goods and the edits together, and the check before the tail says when it applies. The store's side of X3 and X6 can go into the documents as it stands. The one minor can go into T2.9's brief. My pass covers X3 and X6, and the effect of X4 and X5 on the store. The rules on processes and files (X1, X2) and the statistics of S15 I leave to the other reviewers.
