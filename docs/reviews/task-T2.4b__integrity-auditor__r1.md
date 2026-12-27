<!-- task:T2.4b | reviewer: integrity-auditor | verdict: revise | 2026-12-27T21:06:13Z | S-0445 -->
## Evidence checked
- **Brief.** It names the package and the page, and states its weak points. It suggests no verdict. I filed before opening prof-stats's or prof-or's report.
- **The text.** docs/review_responses/T2.4b-amendment-draft.md, identical at cefea7c and HEAD (e3e63ee): the header, "What was known", the item table, the Sections, Hari and Words lines of E1 to E11, the L2 blocks, "If an item is refused", "What is mine" and "The merge".
- **Rebuild.** I extracted T1.11's script ("The check on the quotes") into my own scratch folder and applied it twice. The T1.11 draft is unchanged since 0ef2328. Applied to prereg-v1's two documents it gives "162 blocks, each old text found once". The T2.4b draft applied to that result gives "70 blocks, each old text found once". Both outputs equal the author's folder byte for byte (sha256 a85ff0ff... protocol, 82bb765d... env_spec).
- **L2 as amended** (protocol lines 835 to 844). Test worlds' quantities now include "list price, ..., the reference-price term rho_g of env_spec 5.1, ..., zero share". The pooling sentence ("stays within the test stores") and "No test-store data enters a chain-wide quantity or a train or dev parameter" are unchanged. env_spec 5.3 item 1 holds the test fit's elasticity at beta_tilde_i.
- **Who approves.** I compared each item's Hari line and the item table with my event 2827: E1 yes; E2 covariance bullet; E3 gap 4; E4 yes; E5 gap 7; E6 C; E7 yes; E8 yes; E9 no; E10 world key; E11 no. They agree, except as in B1 below.
- **Dates.**
  - The gap list's first Write is 2026-12-27T19:58:28.813Z in calibration-analyst's transcript, after gate pass G1 (event 2791, 19:49:45Z). Commit 4ffb9d9 is at 19:58:34Z.
  - The rulings are events 2812 to 2848, from 20:08:51Z on. Every prof-stats and prof-or note carries a no-read statement, either its own or "same no-read statement as event 2812". 2833 is the one without "nothing looked up", as the draft says.
- **What was known.** There are no official runs (276 smoke, 57 dev, 21 analysis) and no world in data/derived.
  - The seven dev runs labelled worlds=dev are T4.2b's naive refusal checks on a scratch world. Two of them set HARNESS_RUN_KIND=official HARNESS_WORLDS=test inside the command, and both were refused against the ledger, as T4.2b's acceptance requires. No arm has a dev score.
- **D-0151, 19:46Z to filing.** grep and jq over every transcript. The hits are:
  - no-read statements;
  - the lead's dispatches;
  - gap files of T2.6c and T3.7b;
  - calibration-analyst writing its M5-layout reader, the simulated-file generator (marker-refused by `Files`) and its tests.
  - None opens data/raw.
- **T2.4a's tolerances.** In the worktree, 4b7cf40 (20:48:41Z) adds the set recovery-changes (lasting price changes, run-ups, odd prices) and window_level entries. It leaves 4952560's values unchanged; the diff removes no tolerance value. The first recovery run is R-20261227-205604-b1e78a at 20:56:04Z.
- **Weakness 8.** T2.1's registered run R-20261224-032557-f56186 (counts and dates only, D-0151) records calendar.csv at 1,969 rows of consecutive dates, last d_1969. The calendar therefore reaches about day 1,958.

## Findings
- [blocking] **B1. E3 widens L2 but is not reserved for it.** E3.7 adds "zero share" to what test stores' own data may feed. That is the same kind of change as C (the list price, E6), which is reserved. E3's Hari line reserves gap 4 only. Settle with: "**Hari: yes,** for gap 4 (E3.2, E3.3, E3.5, and 'at the middle of each window' in E3.4) and for the zero share in L2 (E3.7)". Make the same change to the table row ("**yes**, for gap 4 and the zero share in L2").
- [blocking] **B2. Refusing an item reopens the choice 5.3 forbids.** The page says that if Hari refuses an item, "whoever runs the fit has to choose with the data in view, and the paper lists that choice as a deviation". That is the route 5.3 ("T2.4 chooses none") and D-0302 option (a) exclude. The draft's "If an item is refused" is silent on what then happens to the gap. Settle in the draft with: "A refused item leaves its gap open. T2.4 reads no M5 sales or price value until that gap has text passed by prof-stats and prof-or and approved by Hari, or until Hari's signed note names which option of the gap list the code applies." Replace the page's sentence with: "If you say no to one, it goes back to its reviewers, and nobody reads the sales until it is settled again."
- [major] **M1. The page leaves out what was known for part E.** The draft's "What was known" records the two reviewers' unchecked beliefs about the M5 retailer (prices move seldom and often for good; stores shut on 25 December). E1 and E8 were proposed with them in mind. The page says only that the points were settled "without seeing the data". Its E8 row then states one of those beliefs as fact ("because real stores sell most then and little on the day itself"). Settle with, in part E's opening paragraph: "The two reviewers wrote down what they already believed about this retailer, unchecked: prices change seldom and often for good, and the stores close on 25 December. E1 and E8 were proposed with that in mind." In E8's row: "because the days before an event and the event day itself can move in opposite directions, which one effect would average away".
- [major] **M2. The page contradicts the text on E3's effect.** The page says "The first part: not known". The text states that gap 4 widens the level draws and the demand-level envelope, with a standard error 1.4 to 1.9 times that at the middle of the data, and can add shift levels (H4). Settle with: "The first part widens the range of sales levels between stores, so more changed conditions may be tested; which way that leans is not known." The row should also say that a test store's zero share may come from its own data (see B1).
- [minor] **L2 calls rho_g an item-store quantity.** rho_g is one coefficient per department and fit, so "item-store quantities" mislabels it, though the pooling sentence covers it. Settle with: "...zero share), and the department term rho_g of env_spec 5.1 fitted on the test stores only, may be estimated...". The merged L2 also has broken line wraps ("They / are used only / to build"); reflow it in E1.2 and E3.7.
- [minor] **The page's E6 row says "short-life items".** The text says "perishable SKUs", which takes in the short and medium classes. Settle with "perishable items".
- [minor] **Three smaller slips on the page.** The E4 row's lean: the text says that fewer levels may be added, so write "fewer extra levels may be tested". The E1 row does not say why Hari is asked: add "the new term is also fitted on the test stores' own data". The E10 row leaves out that every world is written again if the check narrows the draw limit.
- [minor] **The amended pair is evidence only in a shared scratch folder,** which nothing hashes. I rebuilt it independently, and the hashes are above. At the merge, record those two sha256 values in the ledger, so the merged documents can be checked against them.
- [minor] **Weakness 7.** I support the author's "env_spec's E = 3", so that one letter does not mean two things in a frozen text.
- [minor] **Weakness 8 can be closed from the record.** Cite R-20261224-032557-f56186 (1,969 calendar rows, last d_1969). T2.6 still checks the world it writes.
- [answer to point 2] **No condition of event 2809 part 3 is made impossible.**
  - (a) "The merge" step 4 freezes the code with the text.
  - (b), (c), (d), (f) and (g) are unaffected, and (g) is settled by E5 and E7.
  - (e) has to be read with two baselines: the old sets against 4952560, and the new terms (rho, run-ups, the price rule) against 4b7cf40, both committed before the first recovery run (20:56:04Z). That held.
  - At risk at T2.4a's review, though not because of this text: the recovery runs read simulated sets from the shared scratchpad. Event 2770 asked for them to be registered as kind simulated in their own folder.

## Questions
1. protocol-author: will B1's and B2's words, and M1's and M2's on the page, be taken as given? If not, what wording do you propose in their place?
2. Lead: will the merge record the two sha256 values of the amended pair, and will the page say that the T2.1 count closes weakness 8?

## Verdict
revise. The text's rules close the L2 leak I raised: rho_g and the list price are named, the 5% count no longer reads the test stores, and the test fit's elasticity stays chain-wide. The quotes apply exactly, and the dates and no-read statements hold. Two things must change before Hari is asked:
- one point that widens L2, the zero share, is not reserved for him;
- the route on refusal, as the page states it, would let the fit be chosen with the data in view.

The page is what Hari approves from. It leaves out the reviewers' prior beliefs and misstates E3's effect. Each finding gives the words that would settle it. I will pass once B1 and B2 are in, and M1 and M2 are fixed on the page or answered in writing.
