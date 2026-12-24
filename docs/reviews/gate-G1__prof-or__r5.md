<!-- gate:G1 | reviewer: prof-or | verdict: pass | 2026-12-24T03:19:35Z | S-0001 -->
## Evidence checked
- `docs/review_responses/G1-round5-lead.md` (the delta and its known weaknesses), `docs/review_packages/G1.md`, my round-4 report `docs/reviews/gate-G1__prof-or__r4.md`, and `docs/review_responses/G1-pre-r5-9.7.md` (D-0149, D-0145). I also read decision D-0118 in full.
- `git diff 0aebf89 69ec3d9 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`. I read every changed line, 623 added and 79 removed. `git diff --stat 69ec3d9 HEAD` on both files is empty, and HEAD is f70fe04, so the documents under review are the committed v1.5.9 and env_spec 1.3.3.
- `./h check`: 16 PASS, no FAIL (C1 707 events, chain intact; C6 0 freezes; C5 0 data files).
- My own task reviews behind most of this delta, by their verdict lines: T1.10 r3 pass, T2.5 r2 pass, T2.2 r4 pass. The v1.5.8 and 1.3.3 text that came after those passes (closed ranges, D-0130's wording, 9.7 and 14.2's summary) is new to me and was read fresh.
- **Recomputed by hand from env_spec 12 and 15.3 (assumed values, not results):**
  - **Lead-time labels (8.2).** The P38 ranges are short 1 to 2, medium 1 to 4 and non-perishable 1 to 7, each from a default of 1.
    - +1 is inside for every class. +2 and +3 are beyond for short SKUs only. +4 to +6 are beyond for short and medium SKUs.
    - The extension adds +5 and +6, two whole days and no more than three, and stops at the first level at or beyond the +6 end.
  - **Unit-cost class ends.**
    - Perishable: g_lo 0.25 → [0.15, 0.30] gives 1+s_c in [14/15, 17/15], and g_hi 0.45 → [0.40, 0.55] gives [9/11, 12/11]. The intersection is [14/15, 12/11].
    - Non-perishable: [16/17, 18/17], by the same steps.
    - Every grid level (0.7 to 1.429) lies outside both, so "beyond" holds at every level, as tabled.
  - **Shelf-life levels**, S' = floor(S/f + 0.5):
    - f = 2^(1/3) gives short (2, 6) and medium (6, 17).
    - f = 2^(-1/3) gives short (4, 9) and medium (10, 26).
    - Both are inside for both classes. 2^(±2/3) and 2^(±1) are beyond for both (for example short upper 7 → 4 < 5; medium lower 8 → 5 < 6; short lower 3 → 5 > 4).
  - **The summary's accounting (env_spec 14.2) against section 3's order of events and section 7's reward.**
    - Holding: holding is charged on end-of-day stock after write-offs, and the cohorts age overnight. So "units of age >= 1 in o_{t+1}" is exactly I^end_t, and day T's age-0 arrivals in o_T are correctly left out (D-0142).
    - Write-offs: (1+d)c z with the observed d equals the spoilage plus disposal terms.
    - Order fees: the order after clipping, from o_t's IP after arrivals, matches section 6.
    - So summary profit × days = J exactly when c^true = c^book, pi_L = 0 and v_T = 1, which every practice world meets.
    - Tests 1 and 2 of 14.2 can fail in the right way. Test 2 changes s_c, pi_L or v_T while holding actions and seed fixed, so sales are identical and only the record's profit moves.
- **Censoring and information parity for the new summary.**
  - Every field comes from `sales_hist`, `spoiled_hist`, `price_hist`, `soldout_hist`, book costs and the sent actions. No demand, lost units or true value appears.
  - A heuristic author could compute the same numbers from the same observations. The summary therefore adds no information that `heuristic`, `pto` or `ppo` lack.
- **Bounds.** The delta does not touch 4.5, 4.9 or 4.10's formulas. 4.10 changes only the note that the example's L = 3 is a +2 shifted world. env_spec 14.4's demand map (D-0137) makes hindsight's demand a function of the shocks and the applied price alone. Every arm's action sequence is therefore feasible for the solver with the demand it actually met. The bound argument I accepted in round 4 still holds.
- I could not recompute the stated sha256 values: the guard blocks `shasum` for board members. I relied on git for content identity. Hash agreement is the integrity-auditor's to confirm.
- On the brief: the dispatch message pointed me to documents and asked for no verdict. The response file's "Reviewed by" column summarises review history, and I checked it against the review files' verdict lines rather than take it on trust.

## Findings
- [minor] **m12. The closed-range sentence undercounts (8.2, v1.5.8).** It says "Five of the labels below rest on this" and names shelf life's 2^(1/3) only. f_S = 2^(-1/3) also lands exactly on a range end for both classes: short lower 3 → 4 in [2, 4], and medium lower 8 → 10 in [6, 10]. So seven level-class labels rest on closure, not five. No label changes, because D-0129 makes every range closed, but the sentence is wrong as written.
- [minor] **m13. Shift-level counts are pre-extension.** Section 3's world table (line 461, "28 levels"), 4.3's seed row (line 1256) and 8.1 ("That makes 28 shift levels") give 28. 8.2's own arithmetic at the G1 values adds lead time +5 and +6, so the sealed grid will have 30 levels, and 24 more shift worlds. 8.7's CPU projection at T6.1 covers the budget, so nothing is unplanned. Each count should say "before T2.6's extension" or give 30, so that a reader of the frozen text is not misled.
- [minor] **m9 (carried from round 4, still open).** S13's fixed sentence (line 1526) still lacks "with stock not limiting", which the `static_profit` definition carries. With finite stock and spoilage, the realised static-price gain can be smaller. This is the last chance before the freeze.
- [minor] **Known weakness 3 (realism checks after the freeze): I do not ask for them before G2.**
  - D-0117 and D-0118's reasoning holds. Changing shelf lives, packs or P43 after seeing simulated write-offs would reshape the store from simulator output, with no source for the new values. Both bounds are verified source numbers, and the sentences are fixed both ways.
  - The one risk is a gross outlier, such as a short-class write-off rate several times 0.12. A fixed sentence is then all the paper says.
  - I accept that: it is honest, and it is visible to every reader. Changing the store on that evidence would be a deviation under section 12, as 13.5 already says.
- [minor] **Independence (known weakness 1).** Most of this delta was reviewed by me alone, in T1.10, T2.5 and T2.2. My G1 pass on those parts is not a second look. Independent eyes on 8.2's labels and on 9.7 must come from prof-stats and prof-rl. My recomputation above is offered to them as a check, not a substitute.
- [minor] **Known weakness 2 (1-day lead times narrow H*'s gap to the oracle).** This is the honest consequence of the sourced value, and env_spec L20 and L23 state it with its direction as an argument. With L = 1 the pipeline is empty at every observation, so the order side reduces to a perishable newsvendor with carry-over. In that setting a well-tuned base-stock rule is close to optimal for non-perishables. The lead-time family (+1 to +6) is where pipeline planning is tested, and that is the right place for it. No change asked.

## Questions
None for this gate. m12, m13 and m9 are wording fixes at the author's discretion before the freeze. m10 and m11 from round 4 stay with my T3.1 review.

## Verdict
pass. In my remit, the change set since round 4 leaves the store mechanics, costs, baselines, bounds and censoring as I passed them, and it is consistent with them.
- **Lead times.** The 1-day defaults are cited, with their limits stated.
- **Within-class shelf life and smallest cases.** These follow the two verified European sources, and their biases are written down with a direction.
- **The assumption-range table.** It says, range by range, what is run and what is not.
- **The realism checks.** They have fixed comparison sets and fixed sentences and change no value.
- **The practice summary.** It is a correct book-value accounting of the arm's own observations. Under the stated conditions it equals J exactly, it leaks neither demand nor true values, and it leaves censoring parity intact for every arm.
- **Arithmetic.** The new envelope labels are correct when recomputed from env_spec 12. The only faults are wording: one undercount, stale level counts and a carried minor.

A replenishment practitioner would take this store and these baselines seriously. The operating parameters remain assumptions with ranges, except P38, and Hari's open items are outside this verdict.
