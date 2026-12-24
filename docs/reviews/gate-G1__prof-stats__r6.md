<!-- gate:G1 | reviewer: prof-stats | verdict: revise | 2026-12-24T03:59:21Z | S-0001 -->
## Evidence checked
- The package `docs/review_packages/G1.md` (its "Rounds 5 and 6" section names commit 9536045), the lead's cover note `docs/review_responses/G1-round6-lead.md`, the answers `docs/review_responses/G1-round5-protocol.md` (all of it, with the prof-stats, prof-rl and prof-advisor M2 sections read closely), and my r5 report `docs/reviews/gate-G1__prof-stats__r5.md`.
- Commit identity. `git log 69ec3d9..9536045 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md` shows one commit, c91e845. The blob ids are the same at c91e845, 9536045 and HEAD (4307383): protocol f33c681, env_spec 727c130. The working tree is clean for both. The guard blocked `shasum`, so I rely on git blob identity, not on the sha256 values quoted in the package.
- I read both diffs in full: `git diff 69ec3d9 9536045` for the protocol (about 800 lines) and for env_spec.
- Decisions: D-0152 (full text, including its wrong-if), D-0151, and the wrong-if lines of D-0155, D-0156 and D-0157. All seven of D-0152 to D-0158 are on file.
- Sections read in the current text:
  - protocol H4 (347 to 411), 3.3, 4.3's new rule (842 to 878), 7.1's row-count formula, 7.3, 8.2, 8.6 (2082 to 2150), 8.9, 9.7, 10.1, 10.10 (T2.4, T2.6, T3.4, T3.6, T6.0), 11.1, 11.2, 13.1, 13.5 and 15;
  - env_spec 5.1 (the floor), 5.3 (the calibration rules), 10 (the observation), P12, 5.2's unit-cost formula (line 480), and L20.
- Margin run R-20261224-034930-1bd26a (`./h run show`): kind dev, task T1.8, stats-analyst, commit febda4b, not dirty, exit 0. I read `result.json` and `analysis/margin_band_estimate.py`.
  - Every value in the response's table matches `result.json`.
  - The script does what its docstring says.
  - `git diff --stat febda4b HEAD` on the script and on `configs/params/operating_t25.json` is empty, so the run's input is pinned by its commit.
- `./h check`: 16 PASS, no FAIL (C4: 40 runs). `./h run list`: no run loads a world, writes an episode or is official. The M5 runs (m5-download, m5-unzip, m5-shape) check counts, bytes and names only. I read the m5-shape stdout, and it reports file bytes and entries, not values. So no simulated outcome and no M5 statistic existed when D-0152 to D-0158 were decided.
- My round-5 findings, checked against the text:
  - M1 is fixed: 8.2 (1869 to 1979), 8.6's label bullet and register row 3204. `grep "calibration envelope"` finds no remaining use for the three T2.5-range families.
  - M2 is fixed in 9.7's "Why profit" and in H3's two candidate reasons.
  - M3 is fixed in 13.5, 10.1 and 13.1. Both sentences carry `<RGM_lo>`/`<RGM_hi>` and `<WR_lo>`/`<WR_hi>`, and "by its point estimate" is stated.
  - m1 to m6 are all done. I checked 8.2's seven closed-range labels, the 28/30/360 count in 3.5, 6 and 8.1, 7.1's `n_L · 12 · n_s` formula, 8.9's +4 run, 13.5's D-0123 caveat, the two new section-15 rows, and the SKU-label count.
- About the brief: it points to the artefacts, lists known weaknesses, and neither asks for nor hints at a verdict.

## Findings
My round-5 items are all resolved. The delta adds no hypothesis, test, alpha or seed list. H2 is still primary, and H4 keeps k = 9 at 0.025/9. The new problems below come from D-0152, the held-input rule written for prof-rl's blocking finding.

- [blocking] B1. **The held-input rule can act on the primary comparison. The protocol asserts that it cannot, and registers no check and no consequence.**
  - 4.3 (858 to 860) says the rule acts "nowhere that the held scalars sit at their training values". It says T2.6's list "is expected to show" that this covers every train, dev and nominal test observation, "so neither tuning, nor the pilot, nor H1 and H2 can see the rule". Two paths break that claim.
  - **Path 1: data-dependent constants.** The observation's `list_price` is P12, the item's modal price *at that store* over the 26 weeks *before that window* (env_spec 10, P12). `unit_cost` is derived from it (env_spec 5.2, line 480). Shelf prices are sticky, so an item can carry the same modal price in all 36 train store-windows (days 266 to 1345) and a different one in the dev window (days 1374 to 1553) or at a test store in the test windows (days 1582 to 1941).
    - That scalar is then in `C`, and at nominal evaluation PPO is shown the old list price and unit cost while the simulator charges the new ones.
    - The rule would then act on tuning, the T3.5 pilot, H1 and H2, against `ppo`. Whether this happens depends on M5 prices nobody may read before the freeze.
    - The response's own reading of what is constant (question 3) does not consider `list_price` or `unit_cost`.
  - **Path 2: action-dependent constants.** `C` is defined empirically: the scalars that "took exactly one value over all the observations of the run's training". T2.6's list covers only inputs constant "for every action sequence". So `C` can hold more than the list, for example an `on_hand` age bin or a `spoiled_hist` lag that one seed's policy never filled.
    - Such a scalar is held at evaluation wherever it moves, nominal test included. It can differ across the 10 training seeds, which adds variance to H2's `T_k` that has nothing to do with training.
    - T3.6's freeze check runs one way only: list ⊆ `C`. Nothing records `C` minus the list. The check also ignores the list's second part, the inputs constant only within a position.
  - **No consequence is fixed in the protocol.** D-0152's wrong-if says that a held input moving on a nominal dev or test world "must then be reported beside H2". That duty is in the decision only; neither 4.3, 7.x, 10.10 nor 13.1 carries it, and the protocol governs. D-0152's other wrong-if signal, a dev score that differs with and without the held inputs, is measured by no registered run. As written, a post-hoc "the rule hurt PPO" story stays open if H2 fails, which is the forking path the rule was meant to close.
  - **What would resolve it, either of:**
    - (a) define `C` from T2.6's design list, restricted to inputs that take their training value on every nominal train, dev and test world, so that the rule provably acts only at shift and variant levels;
    - (b) keep the empirical `C`, and register three things:
      - each frozen checkpoint's `C` minus T2.6's list, reported;
      - per campaign (dev tuning, the pilot, `tier1-v1`, `shift-v1`), the count and share of PPO observations in which any held scalar differed from its held value, logged by the runner at no extra run cost;
      - a fixed consequence when that share is non-zero at nominal, for example a fixed sentence beside C2.1 naming the inputs and the share. H2's test stays the test of the frozen arm.

    Under either option, 4.3's sentence about H1 and H2 becomes a checked statement rather than an expectation.
- [major] M1. **H4's summary counts mix in the direction whose decline is built in, without saying so.**
  - 8.6's summary sentence (2117 to 2124) reports `<n_down>` (H4a) and `<n_H4>` (H4b) over all nine family-directions. It then breaks them down by 8.3's groups, and lead time up sits in "visible at day 0".
  - D-0153 states that part of the lead-time decline is built into the design, and that for the trained policies lead time is *not* visible at day 0 (8.3's new bullet). The lean sentence goes only beside lead time's own result.
  - A reader of "declined in 5 of 9" cannot tell that one of the five was expected by construction. The same may hold for longer shelf lives, if T2.6 and `C` put the age bins in scope.
  - What would resolve it: the summary sentence names the family-directions that carry 8.6's held-input sentence, and gives `<n_down>` and `<n_H4>` with and without them. The group breakdown notes that lead time is day-0-visible to H* and not to the trained policies. This is a wording change and moves no test.
- [minor] m1. 7.3's few-seeds warning covers `P_LLM` and the 5-seed shift study, but not 13.5's new intervals, which rest on 5 seeds per dev world (1000 to 1004). The same factor of about 0.8 applies, so the `RGM` and `WR_c` intervals are too narrow. Extend the warning to them, and say that they condition on the 6 dev worlds.
- [minor] m2. **The dispersion floor and the holdout (D-0157).** env_spec 5.3 selects and scores the specification with the fitted k_hat, while the simulator carries max(k_hat, k_min). Where the floor binds, the holdout score and any coverage or PIT report describe a model the simulator does not run. Say which k the holdout report and T2.10's realism report use, and give the floored items' holdout score under k_min beside the count. Also state whether the 5% trigger counts item-stores under the selected specification only.
- [minor] m3. 8.9 now runs lead time +4 so that D-0116's wrong-if ("+5 and +6 change nothing that +4 does not") can be read. No criterion says what "nothing" is for the oracle's mean price and order quantity on 6 worlds with 1 seed. Either give a descriptive threshold now, or reword the wrong-if as "reported", so that nobody chooses after seeing the numbers whether it fired.
- Checked and sound:
  - the margin run's arithmetic and its labelling as assumed;
  - D-0158's refusal to move P30 after seeing that estimate, which is the right order;
  - 7.1's row-count formula, which reads recorded decisions, not a typed number;
  - the S8 and S9 sentences;
  - H3's two exploratory reasons;
  - the SKU-label count, which is descriptive.

## Questions
1. B1: will `C` be restricted as in (a), or will (b)'s count and fixed consequence be registered in the protocol text? Either way, which section carries D-0152's "reported beside H2" duty?
2. B1: does the T2.6 list cover `list_price` and `unit_cost` per position, given that P12 is store- and window-specific and the dev and test windows come after every train window?
3. B1: will T3.6's freeze check also report `C` minus the list, and check the list's position-level part?
4. M1: will 8.6's summary give the H4a and H4b counts with and without the design-leaned family-directions, and correct the day-0 grouping for the trained policies?

## Verdict
revise. Everything I raised in round 5 is fixed in the text. The arithmetic and the margin run reproduce from their files. No world-loading or official run exists, so nothing in this delta could have been informed by an outcome. But D-0152 adds a rule to the primary arm whose reach the protocol describes as an expectation, not a checked fact. Two concrete paths, store- and window-specific list prices and policy-dependent constants, let it act at nominal test against `ppo`. Whether it does depends on M5 prices that cannot be read before the freeze. The protocol registers neither a measurement nor a consequence, so a post-hoc reading of H2 stays open (B1). The H4 summary counts also mix in a direction whose decline is built in (M1). Both are cheap text changes before the freeze and costly deviations after it. I will pass when B1 is fixed by (a) or (b) in the protocol text, and M1 is fixed or answered in writing.
