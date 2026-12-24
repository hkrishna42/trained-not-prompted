<!-- task:T1.10 | reviewer: prof-or | verdict: pass | 2026-12-24T01:30:39Z | S-0001 -->
## Evidence checked
- My round-2 report (docs/reviews/task-T1.10__prof-or__r2.md), the response (docs/review_responses/T1.10-round2.md), the original package (docs/review_packages/T1.10.md) and `./h task show T1.10`. I read all of them in full.
- The change set: `git show 7227984 -- docs/env_spec.md docs/RESEARCH_PROTOCOL.md docs/decisions/`, read in full.
  - Protocol hunks: header, decision list, changelog, 8.2 (two hunks), 13.1's P38 row and the 15 register row.
  - env_spec hunks: header, decision table, changelog, 0, 4, 15.3 (heading, preamble and P38), 15.4 and L16.
  - Every hunk has a changelog row, and I found no unlisted edit. The response's line numbers match what I read at 8.2 (lines 1732 to 1737, 1758 to 1792) and 13.1 (line 2597).
- `git diff 7227984 HEAD --stat` on the two documents is empty. Two T2.5 commits have landed since then (4667916, 603a822), and neither touches them.
- Decisions D-0125 and D-0127, read in full. Each has options and a wrong-if. `./h decision list` for D-0116 and D-0120 to D-0127.
- The round-3 evidence note (ledger seq 631, commit 4759c4d).
- configs/params/operating_t25.json, rows P30, P35, P36 and P38. The ranges match env_spec 15.3 exactly (P30: perishable g_lo 0.15 to 0.30, g_hi 0.40 to 0.55; non-perishable g_lo 0.10 to 0.20, g_hi 0.30 to 0.45; P35: 2 to 4 and 5 to 10; P36: 6 to 10 and 14 to 30). P38 is CITED. Its `spec` block names version 1.3, commit 7227984.
- Run R-20261224-012820-60ba98 (T2.5's registered check of that file, commit 4667916, status ok, exit 0, problem_list empty). Its result.json records `spec_sha256` fec502995eb1f62ef9d5d50a15a9d146ecf671776a6af327534e6250f9a5eb1c, which is the sha the response claims for env_spec 1.3, and counts CITED 1 and ASSUMPTION 33. The guard blocks hashing for board members, so this run is my only check of the sha.
- Ledger events 565 and 566: both P38 references are verified refs. The van Donselaar entry records that the repository copy was read, not the published version.
- `./h check`: all 16 PASS, C0 to C15, 631 events, chain intact.
- Arithmetic I redid by hand from env_spec 12 (`c' = (1 + s_c) c` at a fixed price, so `g' = 1 - (1 + s_c)(1 - g)`; `S' = max(1, floor(S / f_S + 0.5))`):
  - **Unit-cost class ends.** Perishable: the intersection of 14/15 to 17/15 (g_lo) and 9/11 to 12/11 (g_hi) is 14/15 to 12/11. Non-perishable: the intersection of 16/17 to 18/17 and 11/13 to 14/13 is 16/17 to 18/17. Both are correct.
  - **The six unit-cost levels** (0.7, 0.788, 0.888, 1.126, 1.268, 1.429). Each lies outside both class ends. I checked the two closest cases.
    - At 0.888: perishable g_lo' = 0.334 is above 0.30, while g_hi' = 0.512 is inside. Non-perishable g_lo' = 0.245 is above 0.20.
    - At 1.126: perishable g_lo' = 0.155 is inside (just), while g_hi' = 0.381 is below 0.40. Non-perishable g_lo' = 0.043 and g_hi' = 0.268 are both outside.
    - The response's six-row table is correct, and so is "beyond for both classes" at every level.
  - **Shelf life.** For short (3, 7) and medium (8, 21) at each `f_S`:
    - 2^(-1): 6, 14 and 16, 42;
    - 2^(-2/3): 5, 11 and 13, 33;
    - 2^(-1/3): 4, 9 and 10, 26;
    - 2^(1/3): 2, 6 and 6, 17;
    - 2^(2/3): 2, 4 and 5, 13;
    - 2^(1): 2, 4 and 4, 11.
    - Only 2^(-1/3) and 2^(1/3) keep every endpoint in its own range. This agrees with 8.2.
  - **Extension.** Unit cost's widest ends are 9/11 = 0.818 and 17/15 = 1.133, both inside 0.7 to 1.429. Shelf life's widest ratios are 2/3 and 10/7, that is `f_S` 1.5 and 0.7, both inside 0.5 to 2. No grid changes, as stated.
- I did not run the simulator or pytest. No code, value, range or shape changed in this round, and that matches the diff.

## Findings
- **MC: fixed.** 8.2 now carries the per-endpoint rule in one sentence, with env_spec 12's mechanics and the whole-day rounding named. It tables the unit-cost labels and states the shelf-life labels at the G1 values.
  - The split is now consistent at both levels, across classes and within a class: the widest distance sets the extension, and the strict reading sets the label.
  - The withdrawn round-1 claims (+0.126 inside for perishables, -0.112 inside for both) are named as withdrawn, and the response says where they had appeared.
  - The consequence is stated plainly: no unit-cost grid level is inside for either class. A practitioner would accept this. A uniform cost shift moves both band edges, and a world is only "a store our ranges allow" if both edges stay in range. That leaves roughly -6% to +6% (non-perishable) and -7% to +9% (perishable) as the inside zone. Any unit-cost break-even reported outside that zone is honestly "beyond". 8.2 already keeps this label apart from plausibility.
- **m-f: fixed.** env_spec 4 now says P = 12 is a design bound kept from version 1.0 and not derived from the grid.
- **m-g: fixed** (D-0127). The label now agrees everywhere I checked: env_spec 0, 15.3, 15.4, L16, protocol 13.1 and the T2.5 file. Run R-20261224-012820-60ba98 confirms the counts against the 1.3 sha. One dependency remains: D-0124 is still under my T2.5 round-2 review. This pass does not endorse D-0124. The response and D-0127's wrong-if name the revert path correctly.
- [minor] **m-h. Whether a range is closed is not stated, and several labels sit exactly on a range end.**
  - Lead time: +1 for short gives 2, the top of 1 to 2. +3 for medium gives 4, the top of 1 to 4. +6 for non-perishables gives 7, the top of 1 to 7.
  - Shelf life: 2^(1/3) moves short's lower end to 2 and medium's to 6, both the bottom of their ranges.
  - So the "inside" labels of lead time's +1 level and of shelf life's 2^(1/3) level (and +3 and +6 for their classes) hold only if ranges are closed. "1 to 2" reads as closed, and 13.5 already says its own bounds are inclusive, so I do not hold the pass on this. One word in the 8.2 per-endpoint sentence ("closed range") would settle it before the freeze.
- [minor] **m-i. P38 is now a CITED parameter that carries an ASSUMPTION's range, and section 0 does not provide for that.**
  - Section 0's table attaches a range only to ASSUMPTION, and it says every parameter carries exactly one label.
  - P38's sources give the 1-day value. The 1 to 7 envelope is ours (D-0116), not theirs.
  - The paper's parameter table is generated from the file. A reader will see "CITED" beside "1 to 7" and may take the range as sourced.
  - Suggested fix: one clause in section 0, or in P38's row, saying a cited value may keep an assumed range, marked as assumed. The same clause would cover the label cell "CITED (D-0124)", the only annotated label cell, which made 4667916 change the checker to accept it.
- [minor] **m-j.** D-0125's `Supersedes: D-0120` field is whole-decision metadata, but its title and the protocol say "in that part only". Anyone following the field by machine will read D-0120 as retired, although its per-class rule is still in force. A note, or keeping that wording in the field, would avoid the confusion.
- **About the brief.** The lead's dispatch pointed to the report, the response, the commits and the decisions. It did not summarise their content beyond naming them and did not hint at a verdict. The response says where it disagrees ("nowhere") and does not argue for a pass. I judged from the diff, the decision files, the T2.5 file and my own arithmetic.

## Questions
1. (m-h, optional before the freeze) Are protocol 8.2's envelope ranges closed? If so, will the per-endpoint sentence say so, given that at least five labels sit on a range end?
2. (m-i, for the G1 board) How will the generated parameter table show that P38's range is an assumption while its value is cited?

## Verdict
pass. T1.10's acceptance text is now met across three rounds.
- Every T2.5 round-1 finding was answered by a document change or in writing.
- Both documents carry version bumps with a changelog row for every edit, and I found no unlisted edit.
- Every choice has a decision with a wrong-if.
- No M5 data, run or code change entered.

This round's one major, MC, is fixed by the rule I asked for. The arithmetic behind the new unit-cost and shelf-life labels is correct when redone from env_spec 12, and the withdrawn claims are named as withdrawn. The two round-2 minors are closed. What remains are three minors at the author's or the board's discretion: closed ranges, the CITED-with-range wording and the partial-supersession metadata. A separate dependency, D-0124, belongs to my T2.5 review and is not decided here. I would put my name to 8.2 and env_spec 1.3 as frozen text.
