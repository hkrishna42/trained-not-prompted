<!-- task:T2.5 | reviewer: prof-or | verdict: pass | 2026-12-24T01:34:19Z | S-0001 -->
## Evidence checked
- My round-1 report (docs/reviews/task-T2.5__prof-or__r1.md). The protocol-author's response (docs/review_responses/T2.5-round1.md, "Owed by others"). The author's response (docs/review_responses/T2.5-round2.md). The package (docs/review_packages/T2.5.md). `./h task show T2.5`.
- **Parameter file.** configs/params/operating_t25.json, read in full (48 rows).
  - For P30 to P47, I compared `spec_default`, `spec_range` and label with env_spec 1.3 section 15.3 (lines 1418-1436) by eye. All match, including P38's "CITED (D-0124)" and its range text, which ends "(protocol 8.2)".
  - Every 15.3 `transfer_study` equals "Protocol 13.1: " followed by its cell in protocol v1.5.7 13.1 (lines 2586-2607). That includes the seven "not run" rows: P33, P34, P37, P39, P40, P41 and P43.
  - The numeric `default`/`range` fields agree with the spec text for P34, P38 and P42, checked by eye.
- **Check script.** scripts/check_param_file.py, read in full, and `git diff 3e28461 4667916` for the script and the file. The last change does two things: it reads a label cell that names its decision, and it drops parenthesised text before comparing numbers. Dropping that text can only make a spec number go missing, which makes the comparison fail; it cannot hide a mismatch.
- **Run R-20261224-012820-60ba98** (`./h run show`, results/R-20261224-012820-60ba98/result.json):
  - kind dev, commit 4667916, dirty false, exit 0;
  - spec_sha256 fec50299..., protocol_sha256 793705ec...;
  - working copy equal to both;
  - DATA 14, CITED 1 (P38), ASSUMPTION 33;
  - evidence 9, bearing 5, not run 7, problems 0.
  - Ledger note seq 634 says it was launched from the main checkout (D-0126).
  - I could not rerun the script or hash files: the guard blocks `uv run` and hashing for board members.
- **Memo.** docs/T2.5_operating_parameters.md, read in full.
- **Decisions and refs.** D-0117, D-0122, D-0123 and D-0124, read in full. Ledger ref records 565 and 566 (the two lead-time sources) and 605 to 607 (walmart2016ars, walmart2017ars, walmart2013ars).
- **Arithmetic redone from the income-statement figures in seqs 605 and 606.** The Walmart gross profit rates for FY2017, FY2016, FY2015 and FY2014 come to 0.2494, 0.2458, 0.2429 and 0.2431, which agree with the printed 24.9, 24.6, 24.3 and 24.3. All six added values lie in [0.214, 0.277].
- **Independent check, outside the ledger.** I fetched the SEC EDGAR Exhibit 13 for FY2017 (https://sec.gov/Archives/edgar/data/104169/000010416917000021/wmtars-1312017.htm).
  - The Five-Year Financial Summary row reads 24.9, 24.6, 24.3, 24.3 and 24.3, as the ref records.
  - Segment net sales for FY2017: Walmart U.S. 307,833, International 116,119, Sam's Club 57,365 (USD millions). These sum to the consolidated 481,317, so Sam's Club is 11.9% of sales (arithmetic).
  - My fetch also stopped before Note 1. The FY2018 10-K did the same. So I could not read the definition of cost of sales either.
- **Not verified independently.** P38's two lead-time sources. ScienceDirect returned 403, and the repository PDFs cannot be rendered here, as in round 1. The CITED label rests on the ledger's `checked` records, seqs 565 and 566.
- **Other records.** My T1.10 round-3 report (pass at env_spec 1.3), which left D-0124 to this review. `./h check`: every check PASS, C0 to C15.

## Findings
There are no blocking and no major findings this round.

- **Round 1's B1 is fixed.** No row claims a sensitivity that does not exist. Every 15.3 row quotes protocol 13.1, and the seven ranges no run varies say "not run" in the file, the memo and 13.1's limitations list. This is the fix I asked for in round 1. Each acceptance category has at least one range a registered run uses:
  - margins: the unit-cost envelope, cost half only, as disclosed;
  - holding: S9;
  - order fee: S9;
  - spoilage: the shelf-life envelope;
  - lead time: the lead-time envelope;
  - case packs: P42's perishable value, in S9.
- **Round 1's M1 to M5 are answered.** They were answered in env_spec and the protocol under T1.10, which I passed at 1.3. The file follows those answers: P42 by class, P37's rank rule and its stated bias, P38 at 1 day, RGM under D-0117 and D-0123, and WR_c under D-0118. The question-4 search was done, and D-0123 closes it before T2.4's first M5 read.
- [minor] **a. My ruling on D-0124: the relabel stands.**
  - **Provenance.** CITED describes where the number comes from correctly. Both sources report a one-sales-day lead time for DC-supplied items, and the simulator's order of events gives the same thing: ordered on day t, first sellable on day t+1.
  - **What it does not cover.** The caveat should name what the European, DC-only sources miss in a US grocer. In US grocery, bread, snacks and soft drinks are commonly delivered by the vendor direct to store, and often stocked by the vendor. The store does not order these at all, and the simulator does not model that mode.
  - **Effect.** This is a scope limitation and does not change P38's value. The value is already the simulator's minimum, and the lead-time up levels test the plausible direction.
  - **Wording.** The paper should say "taken from two European chains' published data", not "calibrated".
  - **Still open.** The CITED-plus-assumed-range display issue is T1.10's m-i, and is not repeated here.
- [minor] **b. P34's `bears_on_value: true` stretches the file's own convention.**
  - **Different statistic.** The source reports realised cover, median 1.28 weeks. kappa_pack is the cap on cover above the class floor.
  - **The floor does the work.** At the source's median, cover is set by P42's floor of 12, not by kappa_pack: 12 / 1.5 = 8 days. With kappa_pack alone it would be 2.
  - **So the evidence disagrees with the default** by about a factor of 4, and agrees only with the rule's output.
  - **Fix.** Either mark it false, which gives a count of 4, or reword the bearing to say the source's median cover is reproduced through P42, not through kappa_pack.
- [minor] **c. D-0123's permitted paper sentence should give the direction of its caveats, not just name them.**
  - Seq 605 records Walmart's MD&A saying that Walmart U.S. has historically had the highest of the three segment rates.
  - Sam's Club, a warehouse club, is 11.9% of FY2017 sales (arithmetic above).
  - So the consolidated 24.3 to 24.9 most likely sits below the rate of the segment the M5 stores belong to.
  - Note 1 is unread. If Walmart's cost of sales includes freight or distribution costs that the simulator's cogs omits, the comparable product-cost margin is higher still.
  - Neither point moves the bounds or the trigger. Both bear on how a reader takes an RGM "below" sentence. Please carry this in the paper sentence or in a note.
- [minor] **d. The memo is stale in places.**
  - The header says env_spec 1.2 and v1.5.6.
  - Section 2 says "Value is the env_spec 1.2 value".
  - Section 6 calls R-20261224-011840-417595 "The run", and puts the current run in an appended bullet.
  - P34's notes say "Under env_spec 1.1".
  - The content is right for 1.3, since the check passes against it. The pointers should name 1.3 and R-20261224-012820-60ba98 first.
- [minor] **e. The task's formal evidence field is out of date.** It still names R-20261224-002630-63e1b0 and "CITED 0". The round-2 evidence lives only in ledger notes 618 and 634. When the lead closes T2.5, the closing record should point to R-20261224-012820-60ba98, so that a stranger running `./h task show T2.5` sees the current state.
- [minor] **f. The default-inside-range check covers scalar defaults only.** It does not check P38's or P42's per-class defaults. By eye, all lie inside their ranges today: 1 in 1-2, 1-4 and 1-7; 4 in 1-12; 12 in 1-24. A loader test in T2.3 would keep it so.
- Not a finding. The lead's dispatch named the artefacts, runs and decisions without summarising outcomes or asking for a verdict. I judged from the files.

## Questions
These are for the record; they are not conditions of the pass.
1. (a) Was a US source on store lead times or direct-store delivery searched for in round 2? If so, with what queries and what was found? D-0124's wrong-if depends on that absence, and the memo's section 7 lists no such search.
2. (b) Will P34's evidence be relabelled, or its bearing reworded, before G2 freezes the file?
3. (c) Where will the direction of the consolidated-rate caveat be recorded so that the paper's margin sentence carries it?

## Verdict
pass. The acceptance text is met.
- Every margin, holding, spoilage, lead-time, order-cost and case-pack parameter carries either a verified citation, for P38 only, or the ASSUMPTION label. Its row says plainly which registered run uses its range, or that none does, and protocol 13.1 commits the paper to report the not-run ranges.
- Round 1's blocking finding is fixed.
- The majors were answered in the design documents that I passed under T1.10, and the file follows them, checked mechanically against env_spec 1.3 and protocol v1.5.7 by sha in a clean registered run, with no problems.
- The owed question-4 search was done and closed by decision before any M5 read. I confirmed the retailer's printed rates independently and redid the arithmetic.
- I rule that the P38 relabel is sound on provenance.
- What remains is description: one evidence flag (b), one caveat's direction (c), stale pointers (d, e) and a test gap for the loader (f).
- Nothing in it changes a value, a range or a run. Nothing in it would change how a practitioner ranks the policies.
- If env_spec section 15.3 or protocol 13.1 changes again, the file's sha pin fails the check, and this pass does not carry over.
