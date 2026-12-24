<!-- task:T2.5 | reviewer: prof-or | verdict: revise | 2026-12-24T00:34:40Z | S-0001 -->
## Evidence checked
- Acceptance text: `./h task show T2.5` (status review, evidence string as filed). Package docs/review_packages/T2.5.md.
- configs/params/operating_t25.json read in full (48 rows; 19 rows of 15.3). Each numeric `default`/`range` of P30-P47 compared by eye with env_spec 15.3 text (lines 1361-1381): all match.
- docs/T2.5_operating_parameters.md read in full. `git diff --stat ea06302 HEAD` touches only the memo (7+/2-); the JSON and scripts/check_param_file.py are unchanged since the run commit.
- scripts/check_param_file.py read in full. Run R-20261224-002630-63e1b0 (`./h run show`, results/.../result.json): dev, commit ea06302, dirty false, exit 0, config_sha 17f505d7..., spec_sha256 2626e621..., ASSUMPTION 34, CITED 0, DATA 14, problems 0, 8 operating rows with evidence. I could not rerun the script or hash files: the guard blocks `uv run` and `shasum` for board members.
- D-0107 and D-0108 read in full. Ledger ref records seq 562-568 read: the `checked` text for each of the seven refs.
- env_spec sections 3, 6, 7, 7.1, 8, 12, 12.1, 15 and the L-table (L12, L15, L19, L20). Protocol 8.1, 8.2, S8, S9, S12, 10.10, 13.1 ("not run" list). I grepped the protocol for P33, P34, P37, P39, P40, P41 and P43. P39 appears only in T2.8's capacity trigger and P43 only in the 13.1 not-run list. P33, P34, P37, P40 and P41 do not appear anywhere.
- `./h task show T2.5a`: exists, gate G2, reviewer prof-or, deps T2.3 and T2.4.
- `./h check`: all PASS (C0-C15).
- Arithmetic I redid: the P30 cost ratios 9/11 and 17/15; the shelf-life divisors 0.7 to 1.5; the lead-time envelope +1/+2/+4; the pile-up 0.6x0.45+0.4x0.35 = 0.41. All correct.
- Not done: I tried to reopen broekmeulen2019quantifying and vandonselaar2007ordering independently. The PDFs downloaded but could not be rendered here (no pdftoppm). So I checked source content only against the ledger `checked` records, not against the papers.

## Findings
- [blocking] B1. "Sensitivity only" names an analysis that does not exist. The file's `transfer_study` field says "Sensitivity only" for P33, P34, P37, P40 and P41, and "Sensitivity only; T2.8's capacity check" for P39. No registered run in the protocol varies any of these ranges, and protocol 13.1's list of ranges not run does not name them either. A reader of the file would believe a sensitivity exists. The acceptance asks for "a sensitivity range that the transfer study later uses". For case packs, which the acceptance names, only P42 (S9 at 12) meets that; the case-pack grid (P33) and kappa_pack (P34) do not. To pass, each row must name the run that uses its range, or say "not run" plainly. For the not-run rows, propose through G1 either adding the range to 13.1's not-run list or registering it (for P34, see M1). This is a labelling fix, not new research.
- [major] M1. The case-pack rule is wrong for dry grocery in form, not only in its default. The fresh evidence supports it, and D-0108 P2 as written would break that.
  - **Rule.** pack = max(pack_min, largest grid value <= kappa x mu_bar), with pack_min = 1 for non-perishables. This makes a pack cover about kappa days or less, with packs growing in proportion to sales.
  - **Dry grocery** (vandonselaar2007ordering Table 3, per the ledger record): packs cluster near 12 (mean 11.86, SD 6.06). Cover is widely spread: median 1.28 weeks, mean 1.99, maximum 23 weeks.
  - **Fresh** (broekmeulen2019quantifying Table 2): top-half sellers have only 1.47 times the case pack of bottom-half sellers, so packs grow far less than in proportion to sales.
  - **Arithmetic, dry grocery median** (mu 1.5 a day): the rule gives a pack of 3 and 2 days of cover. The source gives 12 and about 8 days. A slow dry item at mu 0.5 gets a pack of 1.
  - **Arithmetic, fresh** (broekmeulen2019 Table 1 medians):
    - all fresh, mu 1.07: pack_min binds, pack 4, about 3.7 days of cover; the source median pack is 4;
    - fruit and vegetables, mu 2.18: the rule gives 4 against the source's 6;
    - convenience, mu 0.71: 4 against 4.
    So for perishables the current rule, with pack_min = 4, reproduces the medians the author already holds. The memo never computes this.
  - **D-0108 P2.** A single kappa of about 9 days would give the median fresh item a pack of 8 (about 7.5 days of cover against a median store shelf life of 8 days), and fruit and vegetables a pack of 16 against the source's 6.
  - **Needed in writing:** the cover distribution the rule implies by class, set against these two tables; a corrected proposal (class-specific, or a pack floor for non-perishables); and an argument about ranking impact. At r = 0.25 the extra holding on big dry packs may well be second order. Say so with the arithmetic, or show otherwise.
- [major] M2. Shelf life is assigned independently of sales rate, and the author's own source says it is not. Spec P37/L19 draws each item's class and shelf life from a hash of item_id. broekmeulen2019quantifying Table 2 (ledger record) says top-half sellers have 0.60 times the shelf life of bottom-half sellers.
  - **Effect.** The hash puts short lives on slow movers more often than real stores do. That inflates spoilage, and it inflates the very share T2.5a will measure (min(1, mu S / n) <= 1 - g).
  - **Consequence.** T2.5a's 20% trigger would then partly measure an artefact of the assignment.
  - **Shares.** P37's shares (60% perishable among Foods SKUs) are unsourced and, per B1, nothing varies them.
  - **Needed:** state this in the memo. Propose to G1 either an assignment that depends on sales rate or a T2.5a report under both assignments. Say which way the bias runs for policy ranking: more slow, short-life SKUs raise the value of markdowns and of not stocking.
- [major] M3. The lead time is tested only in the direction the evidence does not point.
  - **Protocol reason.** Protocol 8.1 gives the reason for no down direction: "the shortest lead time in env_spec's default classes cannot be shortened". That holds for the short class only.
  - **Evidence.** P38's own range runs one day below the default for the medium class (1 vs 2) and the non-perishable class (2 vs 3), and both verified sources give 1 day.
  - **Envelope.** Protocol 8.2 makes T2.5's range the lead-time envelope. The file writes "Envelope in days, up only" with no decision for dropping the lower half.
  - **Protection interval (R + L).** With daily review the simulator protects over 2, 3 and 4 days by class. The sources give 2 days (fresh, R = L = 1) and 2 to 3 days (dry, R of 1 to 2 sales days, L = 1). So the defaults are longer, which makes the problem harder, not easier, for medium and non-perishable SKUs.
  - **Needed in writing:** do the defaults stand in for delivery calendars (L20)? If yes, record that reading in P38's notes and a successor to D-0108, with this arithmetic. If no, propose down levels for medium and non-perishable SKUs at G1 (L^true >= 1 already holds in spec 12), or move the defaults.
- [major] M4. The margin check compares the wrong quantity, and it has no threshold fixed before the data are read.
  - **Wrong quantity.** D-0108 P3 puts the simulated book margin (1 - c/p_ref at list) beside Census ARTS gross margin. The Census figure is a realised margin, after markdowns and, as normally booked, shrink. The book margin should therefore exceed it by roughly the markdown plus shrink rate.
  - **Right counterpart and level.** The comparable quantity is the realised margin, (revenue - COGS - write-offs) / revenue, sales-weighted, under a stated policy (naive or H*). Walmart is a supercenter (NAICS 452311, 21.4 to 24.0), not 4451.
  - **No trigger.** D-0107's "far from the Census figures" sets no threshold and no action. Once T2.4 reads M5, any threshold is chosen after seeing the answer.
  - **Why it affects ranking.** At g = 0.45 the 0.6 price level is still above cost (c = 0.55 p_ref). At g = 0.25 nothing below 0.8 is. So the margin level largely decides how much clearance pricing is worth, and that is the lever separating the pricing arms from H*.
  - **Needed before T2.4's first M5-reading run:** a decision fixing the quantity, the Census row, the threshold and the action.
- [major] M5. Spoilage has no pre-registered realism criterion, and the default picking rule is the optimistic one.
  - **No criterion.** D-0108 P4 puts write-offs "beside" EIB-121 with no band.
  - **Picking rule.** P43 = 0 (pure FIFO) is the best case for dated fresh goods; real customers pick the freshest units from the back. P43's range is not run (protocol 13.1), so simulated spoilage is probably understated.
  - **Why it affects ranking.** Markdowns are worth more under newest-first picking.
  - **Needed:** a written statement of the expected direction of the bias, and a fixed criterion before T2.10 runs. One example: simulated expiry write-off by class at or below EIB-121's all-cause rate, with a floor set by argument.
- [minor] m1. check_param_file.py checks the spec text verbatim but not that the numeric `default`/`range` fields agree with that text. The loader (T2.3) will read the numbers. I compared them by eye and they match today; a test would keep them matched.
- [minor] m2. "8 operating rows with verified evidence" overstates two of them. P32's evidence is a design level argued in a simulation working paper, per backroom trip, in EUR. P42's is a median pack, not a minimum. Report a separate count of evidence that bears on the value.
- [minor] m3. The pack rule is undefined when kappa x mu_bar < 1, since no grid value lies at or below it. Raise this with the spec author and T2.3.
- [minor] m4. P30 → unit-cost envelope. The ratios are right (9/11 to 17/15), but moving a band edge in a real store moves cost and elasticity together, with correct books. The s_c family moves true cost only, behind wrong books. The memo should say the mapping covers the cost half only.
- [minor] m5. Holding (P31). Spoilage is charged separately, so a rate that excludes obsolescence points to the lower half of 0.10 to 0.40. S9 runs only the top end, and 13.1 discloses that the lower ends are not run. This is fine given the 7.1 table, but the memo should say which side of the range the default sits on.
- [minor] m6. About the brief. The package says "the author's view is that both defaults make the inventory problem easier than the sources suggest". D-0108 makes no such claim, and for lead time it is the wrong way round (see M3). Otherwise the package points to the evidence, lists its weaknesses and does not ask for a verdict. I judged from the artefacts.
- Not a finding. Moving the P42 share check to T2.5a is acceptable. It is not in T2.5's acceptance text, and T2.5a gates G2 with my review. M2 bears on how T2.5a should be read.
- Not a finding. Leaving all 19 rows ASSUMPTION rather than stretching European values into CITED was the right call, and D-0108's reasons hold.

## Questions
1. For each of P33, P34, P37, P39, P40, P41 and P43: which registered run uses the range? If none, what goes in its `transfer_study` field and in protocol 13.1? (B1)
2. Which case cover by class does the rule imply, set against vandonselaar2007 Table 3 and broekmeulen2019 Tables 1 and 2? What is the corrected P2 proposal, and why does it not break the fresh medians? (M1)
3. Are P38's medium and non-perishable defaults a stand-in for delivery calendars? If so, where is that recorded? If not, why should the transfer study not test a one-day-shorter lead time for those classes? (M3)
4. Which margin quantity, which Census row, what threshold and what action will T2.4 use, recorded before its first M5 read? Was the M5 retailer's own annual report searched for a gross profit rate, the one US-chain source that bears directly on this store? (M4)
5. What simulated write-off rate by class would count as out of line, and what follows if it is? Which way does FIFO bias the ranking between H* and the pricing arms? (M5)
6. How will T2.5a separate infeasible SKUs caused by the hash-based shelf-life assignment from those caused by pack_min? (M2)

## Verdict
revise. The sourcing is honest and careful. Nothing was promoted to CITED on foreign or weak evidence, the arithmetic I redid is correct, and the check run is clean and matches the file. But the file claims a sensitivity for six operating parameters that no run in the protocol performs (B1). That includes the case-pack grid and kappa_pack, which the acceptance names. B1 is a short fix, and I pass when it is fixed and M1 to M5 have written answers with the arithmetic or decisions they ask for.

The majors need answers because the author's own verified sources already show three things that would change how a practitioner reads the store. Dry-grocery case packs are near 12 units, not 2 days of sales. Fast movers have shorter shelf lives, not independent ones. And lead times are shorter than the defaults, which is the one direction the transfer study never tests. Separately, the margin check needs its comparison quantity and threshold fixed before T2.4 reads any M5 sales, because after that it cannot be pre-registered.
