<!-- gate:G1 | reviewer: prof-rl | verdict: pass | 2026-12-23T05:52:37Z | S-0001 -->
## Evidence checked
- Package docs/review_packages/G1.md at e1d04d5, "Round 4" (lines 181 to 216). It lists what changed and why, and points to the diffs. It does not argue for a verdict.
- Committed state: `git diff --stat 0aebf89 HEAD` on both documents is empty, and nothing is uncommitted under docs/. Protocol header: v1.5.4.
- `git diff 2d8b7f2 0aebf89 -- docs/RESEARCH_PROTOCOL.md` (101+/22-) and `git diff 9d48d23 0aebf89 -- docs/env_spec.md` (52+/16-), both read in full, hunk by hunk.
- Decisions D-0098 to D-0102 are on file.
- `./h check`: 15 PASS, no FAIL. `./h run list --kind official`: empty.

What the diffs touch, read against my remit (seeds, parity, leakage, curves, seal, learner):
- **Nothing in 4.1 to 4.3, 4.7, 6, 7.1, 10.1, 10.4 or 10.10's PPO rows changed.** So the seal (spec 14.7, 16 item 16), the attempt-0 hash rule, the run-once T3.5 pilot, K = 10, flatness, the cross-check rule and the uniqueness key all stand as I passed them at 2d8b7f2. The only duty-map edit is T3.1's row, which adds H*'s clip rate and fallback counts.
- **H* (4.10; D-0098, D-0101, D-0102).** The changes are: s carries the lead-time protection and S = s + q; the sold-out handling and the fallbacks carry the last estimate forward within the episode; ω falls back to 1; H >= 7; and the clip rate and fallback counts are reported and change nothing. The θ table is unchanged (at most 15 shared values in 30 attempts). Every quantity is still a formula of observed fields through the arm view. The carried-forward estimates are within-episode state, which 4.7 resets each episode. Tuning parity and the information H* sees are unchanged. Whether it is now a sound (s,S) class is prof-or's question.
- **The sold-out flag (spec 10, D-0100).** It is now 1 on a day that opens with no sellable stock. That is observable from `on_hand` anyway. It changes the observation equally for every arm, and the wrapper's rules text says so (14.2), so information parity holds.
- **The hurdle form dropped (spec 5.1 and 5.3, D-0099).** This is a calibration matter, fixed before data, and it touches no arm, seed or budget. It is prof-stats's and prof-or's.
- **static_profit (spec 14.3, D-0100; protocol 5.1, S13).**
  - It is an expectation computed at reset with no random draws, so it cannot disturb the common random numbers (spec 13).
  - It reaches only the record, which the arm view does not expose (14.5).
  - Protocol 5.1 writes it into `episodes.jsonl` only in `naive`'s official episodes, and null in every other run. Official runs happen only after every arm is frozen (10.1), so no tuning loop and no arm author can see it before freeze.
  - S13 reads only official records and adds no privileged reader and no run.
  - Its per-SKU content reveals each world's draw r, which is independent across worlds. So even a leak from dev records would carry little to test worlds.

## Findings
- [minor] The rule "static_profit is null in every run except naive's official episodes" (5.1) is a leakage control with no test and no row in the duty map. The simulator computes the value in every episode (spec 14.3), so the null depends on the runner alone. Add it to T2.8's runner duties and to T2.2's tests, or to T3.7a's assertions: `episodes.jsonl` carries a non-null `static_profit` only when arm = `naive` and kind = `official`. It can go in the task brief under D-0081. It needs no protocol edit.
- [minor] 5.1's reason, "so no tuning author sees a true-parameter quantity", says more than the protocol delivers. Dev-run records already carry true-demand aggregates (`demand_units`, `lost_units`, `stockout_sku_days`), and dev oracle runs give J at true parameters. All of these are accepted outcome metrics. The accurate claim is narrower: no tuning author sees per-SKU static optima. No change is needed for the pass. If the line is edited for another reason, narrow it.

## Questions
None that condition this verdict.

## Verdict
pass. The round-4 changes are confined to H*'s formulas and reporting, a new reference record read only from naive's official test episodes, a sold-out flag that all arms see alike, and a calibration candidate set fixed before data. None of them reopens anything I passed at 2d8b7f2: the seal, dev scoring before attempt 0, the attempt-0 hash and run-once pilot, seeds, flatness, the cross-check rule and the retry key are textually unchanged, and the new record adds no path from true parameters to any arm or tuning author before freeze. Protocol v1.5.4 at 0aebf89 with the env spec at 4ffc462 (unchanged to 0aebf89) is, on the RL side, a pre-registration I would put my name to. The pass is for that commit only. Any further edit to either document before Hari signs voids it (D-0080, D-0094). The code-level controls stay to be verified at T2.2, T2.8, T3.4, T3.5, T3.6 and T6.0.
