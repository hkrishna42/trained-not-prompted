<!-- gate:G1 | reviewer: prof-stats | verdict: revise | 2026-12-24T03:20:43Z | S-0001 -->
## Evidence checked
- The brief, `docs/review_responses/G1-round5-lead.md`, my r4 report (`docs/reviews/gate-G1__prof-stats__r4.md`), the package `docs/review_packages/G1.md`, and `docs/review_responses/G1-pre-r5-9.7.md`.
- `git log --oneline 0aebf89..HEAD -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` shows six commits, 6f3d3e4 to 69ec3d9. `git diff --stat 69ec3d9 HEAD` on both files is empty, so HEAD (f70fe04) holds the pair under review. The guard did not let me run sha256, so I rely on git blob identity for that.
- I read both diffs in full: `git diff 0aebf89 69ec3d9 -- docs/RESEARCH_PROTOCOL.md` (308 lines) and `git diff 0aebf89 69ec3d9 -- docs/env_spec.md` (394 lines).
- Decisions read in full: D-0116, D-0123, D-0148 and D-0149. I also read protocol 3.2 to 3.5 (the splits), H3, 6 (seeds), 7.1 (row count), 8.1, 8.2, 8.7, 8.9 and 15's preamble, plus env_spec 14.3's `received_units` and P30.
- `./h check`: 16 PASS, no FAIL (C4: 19 runs). `./h run list`: 19 runs. 6 are harness or smoke runs. 5 are `dev`-kind `param-file-check` runs (`./h run show R-20261224-002630-63e1b0`: `scripts/check_param_file.py` on `configs/params/operating_t25.json`, worlds null). 8 are `sim-tests` runs (4 failed, 1 still running at the time of reading). None loads a world or writes an episode, and none is official. So no simulated outcome existed when D-0116 (00:55Z) or D-0149 (03:09Z) was decided, and none could have informed them.
- Splits: practice uses seed 1020 on the 6 dev worlds. That is disjoint from test seeds 0 to 9 on test worlds, from the dev evaluators (1000 to 1004, 1000, 1030) and from training seeds. Its worlds are 3.5's dev family, which the split test keeps disjoint from test and shift worlds. The change set touches none of this.
- I recomputed the new arithmetic by hand, since the guard blocks a Python one-liner:
  - **Lead-time labels (8.2).** The own ends are +1, +3 and +6. The label rows for +1, for +2 and +3, and for +4 to +6 reproduce.
  - **The extension.** The envelope end +6 is beyond the grid's +4, so the rule adds +5 and +6 at a 1-day spacing (at most 3 added), giving 24 new shift worlds (2 x 12).
  - **Unit-cost class ends.** Perishable: g_lo 0.25 needs 1+s_c in [0.70/0.75, 0.85/0.75] = [0.933, 1.133], and g_hi 0.45 needs [0.45/0.55, 0.60/0.55] = [0.818, 1.091]. The intersection is [14/15, 12/11]. Non-perishable: [16/17, 18/17]. All six levels fall outside both, as tabled.
  - **Shelf-life labels.** 2^(1/3): short 3 to 2 and 7 to 6, medium 8 to 6 and 21 to 17, so inside. 2^(-1/3): short 3 to 4 and 7 to 9, medium 8 to 10 and 21 to 26, so inside. The other four levels are beyond for both classes. All of this reproduces, with one count error (m1 below).
- About the brief: it lists what changed and names its weaknesses. It does not ask for a verdict, and it says plainly that prof-stats has seen none of this delta. I judged from the diffs.

## Findings
Nothing confirmatory changed. H2 is still primary. The families and alphas are unchanged (H4b still 9 tests at 0.025/9), and so are the sign-flip test, the seed lists, the cut rules and 13.2's sentences. The calibration rules (env_spec 5.3) are untouched. H4b's lead-time test moves from +4 to +6, through the extension rule that was already registered.

- [major] M1. **The "statistical calibration envelope" label is applied to assumed ranges.**
  - 8.2 gives every level the label "inside" or "beyond the statistical calibration envelope", and the new per-class form reads "beyond the statistical calibration envelope for short and medium SKUs". 8.6 carries the label into the paper's sentences, and 8.2 says "the label measures statistical and modelling spread only".
  - For lead time, shelf life and unit cost, the envelope is T2.5's range, and that range is an ASSUMPTION. For P38 it is a range we kept for a CITED value, and D-0130 (new in this delta) requires it to be printed as "assumed" in every generated table "so a sourced value never makes its range look sourced". The paper's fixed label does exactly what D-0130 forbids.
  - The lead-time end of +6 comes from the non-perishable range 1 to 7, which no source gives (the sources give 1 day, with protection over 2 to 3 days). It is the sole reason H4b's lead-time test sits at +6.
  - I passed this wording for shelf life and unit cost in rounds 3 and 4, and should have raised it then.
  - What would resolve it: for the three T2.5-range families, the label and 8.6's sentence say "beyond the assumed range" (or similar), keeping "statistical calibration envelope" for elasticity and demand level. Alternatively, a written argument for why the current words are accurate.
- [major] M2. **The practice summary's profit does not let the reflection compare playbooks across episodes, and H3's null reading does not say so (9.7, D-0149).**
  - The stated reason for including profit is that "without an outcome measure, a reflection cannot tell a better playbook from a worse one". But episode e and episode e+1 run on different dev worlds, which are different stores. So a change in raw book profit between consecutive summaries confounds the playbook with the store. Within one episode, profit compares SKUs and cost terms; across episodes, it does not compare playbooks. That is what NS would do, and option (c) was rejected for sound reasons.
  - A C3.1 failure can therefore still be partly built in. Yet H3's fixed rule names only "the change of business" as the candidate reason for a contrast with Shen.
  - What would resolve it: correct 9.7's "Why profit" bullet to say what profit allows within an episode and not across episodes, and add the summary design as a second named candidate reason in H3's contrast sentence, labelled exploratory as the first one is. No design change is needed.
- [major] M3. **The store realism numbers (13.5) have no interval, and the sentences do not say that the selection reads the point estimate.**
  - `RGM` and each `WR_c` are ratios of sums over 30 dev pairs (6 worlds x 5 seeds). They are printed in the paper and compared with the bounds "at full precision". A value of 0.215 against a lower bound of 0.214 would be printed as "within the range" with nothing to show how fragile that is.
  - What would resolve it: print 7.3's descriptive stratified bootstrap interval (seeds within the 6 dev worlds) beside `RGM` and each `WR_c`, and state that the sentence is chosen by the point estimate, as 10.1 and 13.5 already do for the little-headroom trigger. This is reporting only; no rule changes.
- [minor] m1. 8.2: "Five of the labels below rest on this" (closed ranges) undercounts. 2^(-1/3) also lands exactly on a range end for both classes: short 3 to 4, where the lower-end range is 2 to 4, and medium 8 to 10, where it is 6 to 10. Seven labels rest on closedness: lead time +1, +3 and +6, and shelf life 2^(1/3) and 2^(-1/3) for both classes.
- [minor] m2. **The level count is stated two ways.** 3.5's table ("28 levels"), 6's seed rationale ("28 shift levels") and 8.1 ("That makes 28 shift levels") sit beside 8.2's G1 arithmetic, which adds +5 and +6, making 30 levels and 360 shift-world configurations. 7.1's row-count check expects "the count this protocol expects (sections 4.1 and 8)". It should have one number: say "28 before the extension rule; 30 at the G1 values, fixed by T2.6's decision", and have the row-count check read T2.6's decision.
- [minor] m3. **D-0116's wrong-if cannot be observed.** It reads "the bite check shows that the added levels +5 and +6 change nothing that +4 does not", but 8.9 runs the oracle only at the outermost level (+6) against nominal, so no registered run compares +6 with +4. Either add the +4 level to the dev bite check (oracle only, 6 dev worlds, seed 1000) or restate the wrong-if.
- [minor] m4. 13.5's margin sentence describes the comparison set as "store-wide gross margins reported for US grocery stores and supercenters". Since D-0123, the set also holds Walmart's consolidated rate, which includes International and Sam's Club. The bounds are unchanged, so no outcome moves, but the sentence's description of the set is now incomplete. D-0123's own wrong-if (Note 1's cost-of-sales scope, unread) bears on comparability with `RGM`'s cogs.
- [minor] m5. Section 15's register has no row for D-0149. The changelog lists no section-15 edit for v1.5.9, and the "Practice episodes" row still cites D-0064 only, though 9.7 now changes what the treatment arm plays with (playbook e-1) and learns from.
- [minor] m6. A frozen playbook can carry per-SKU sales levels from the dev window, which is the window nearest the test windows (3.3), through the summary's per-SKU `units_sold`. This is visible information, so it is not leakage, and 9.7's argument holds. A count of SKU labels named in the frozen playbook, reported next to C3.1, would let a reader see how much of a practice gain is item-specific memory rather than strategy.
- Checked and sound:
  - 13.1's range table is disclosure only.
  - The realism checks close a forking path: they are fixed before data, select a sentence and change no value.
  - The arm view returns `None` at evaluation (D-0134).
  - `received_units` includes the initial on-hand, so `WR_c`'s denominator covers the stock that can spoil.
  - D-0148's readings keep common random numbers: U depends on (world, seed) only and is filled row-major independently of T.
  - D-0116's move to 1-day lead times favours the heuristic, as L20 argues. That makes the baseline stronger, which is legitimate before data, and the little-headroom trigger already covers the reporting.

## Questions
1. M1: will the label for lead time, shelf life and unit cost become "beyond the assumed range"? If not, what makes T2.5's assumed range a "statistical" envelope?
2. M2: across practice episodes on different stores, what in the summary lets the reflection tell a better playbook from a worse one? Will H3's contrast sentence name the summary design as a candidate reason?
3. M3: will `RGM` and `WR_c` carry 7.3's descriptive interval, and will the sentence say that it reads the point estimate?
4. m2: which number does 7.1's row-count check expect for `shift-v1`, and where is it written?

## Verdict
revise. The delta adds no hypothesis, test, alpha or seed, and the calibration rules are untouched. The only confirmatory consequence, H4b's lead-time test moving to +6, follows from the extension rule already registered, applied before any data or simulated outcome existed. The ledger confirms that no world-loading run exists. The arithmetic in both documents reproduces, apart from one miscount. But three fixed sentences say more than their numbers can carry:
- the paper would call an assumed range a "statistical calibration envelope", against the lab's own rule in D-0130 (M1);
- the practice arm's design rationale claims a comparison that the summary cannot support across stores, and H3's reading of a null leaves this out (M2);
- the store realism figures are printed and classified without an interval (M3).
Each is a wording or reporting change, needs no run, and is far cheaper before the freeze than after. I will pass when M1 to M3 are fixed or answered in writing with evidence. The minors are at the authors' discretion, though m1 and m2 are one-line fixes.
