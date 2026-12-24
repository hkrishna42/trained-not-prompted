<!-- gate:G1 | reviewer: integrity-auditor | verdict: revise | 2026-12-24T04:00:52Z | S-0001 -->
## Evidence checked
- **Brief and package.** The brief points to G1.md, my r5 report, G1-round5-protocol.md and G1-round6-lead.md. It does not suggest a verdict. The cover note's claims about my items (B6 clear, T2.1 passed) are factual statements, and I checked each one below. I did not open any other reviewer's round-6 report. The ledger shows that prof-rl and prof-stats filed r6 revise while I worked; I read only their verdict fields.
- **Checks.** `./h check --deep`: 16/16 PASS, 801 events, chain intact, C5 "6 data files registered and unchanged", C15 PASS. `./h scan --all`: no output, exit 0. `./h gate status G1`: T0.7 todo, T0.8 review, T0.9 todo.
- **The pair.**
  - sha256 3579f6de...e816 (protocol v1.6.0) and e59efdb3...a59b (env_spec 1.3.4) are the same at 9536045, 4307383 and in the working tree. Both documents last changed in c91e845.
  - `git diff --stat 9536045 HEAD` touches neither document. Nor does 671fd91, which only adds docs/H3_practice_feedback_comparison.md. related_work, PLAN.md and the licence memo are unchanged since 945e057.
  - I sampled 3 of the 65 `-U0` hunks in `git diff 69ec3d9 9536045`, with `random.Random(20261224).sample`. Hunk 14 (protocol 4.3, held inputs) traces to D-0152. Hunk 50 (WR interval) traces to prof-stats M3 and changelog row 3.5/13.1. Hunk 63 (env_spec 16 item 25) traces to D-0157.
- **Reproduction.** Scratch clone /private/tmp/claude-501/s/266707906230/scratchpad/audit-20261224-r6. Sampling seed `random.Random(20261224).sample(k=2)` over the 13 runs started since r5. The draw was R-20261224-032401-42d65f and R-20261224-033635-2ba086. I also reran the margin run on purpose, because D-0158 rests on it.
  - **R-20261224-034930-1bd26a** (margin estimate, febda4b). result.json is byte-identical: sha c167f010...0c78. Stdout matches the record once uv's 4 build lines are removed. D-0158's quoted values (0.21/0.31/0.41; 0.1913/0.2937/0.3962; 0.1486/0.2568/0.365) match result.json. The committed script is byte-identical to the appendix of G1-round5-protocol.md (`diff`, no output).
  - **R-20261224-033635-2ba086** (param-file check, 3402b31). result.json is byte-identical, and stdout is identical apart from uv's lines.
  - **R-20261224-032401-42d65f** was the first draw, and I did not rerun it. Its c906d56 script tokenises sell_prices.csv rows, and rerunning it would repeat the act D-0151 now forbids. I reran its successor R-20261224-032557-f56186 at bda1984 instead, on the main data folder with stdout piped to shasum. Stdout bcd70872...53e8 and result.json 469db45b...82ba equal both run records, and the two records carry identical hashes. My first attempt redirected stdout to a file on the same line as the data path. The guard blocked it, and I did not work around it.
- **D-0151 audit (r5 M5).**
  - I scanned every tool call in the main and subagent transcripts since 03:23:25Z for data/raw, sales_train, sell_prices, calendar.csv and m5-forecasting. The only calibration-analyst hits are the shape-script edits, the runs at 03:24:01 and 03:25:57, the registration, and the disclosure note (seq 752). The other hits are the T2.1 auditor's rerun at bda1984, and lead or protocol-author text that only mentions the path.
  - protocol-author (284 tool calls) and stats-analyst (38) opened nothing under data/. Their only recursive search is a name-only `find`.
  - Every run since D-0151 has a command that reads no M5 file. That includes the probes in results/R-20261224-033424-0bead1/probe.py, the mutants, and `make test` (tests/data uses a '?' fixture).
  - c91e845 is the only edit to the pair after D-0151, and its response file carries the no-read statement.
- **M6.** I checked the 03:00:52Z command in the transcript. It is a compound read loop with `./h task start T2.4 --actor calibration-analyst 2>&1 | head -2` embedded, 19 s after Hari wrote "keep going, start T2.4 and T2.6 too". The guard blocked it. Note seq 740 matches this. My `--actor` scan of every transcript since r5 finds no other agent signing as anyone but itself.
- **Hari.** There is no hari event after seq 701 (ledger now 813 lines). Note seq 756 matches Hari's AskUserQuestion answers at 03:26:11Z ("Refresh and disable", "./h's Python, labelled so", "Accept", "Accept"). None of them is signed. At 03:56Z the lead told Hari that his batch had not gone through.
- **History.** All 185 committed versions of the ledger are byte prefixes of the current one, and bad = 0. origin/main (4307383) is an ancestor of HEAD. The reflog holds only commits, with no reset, rebase or amend.
- **Ruleset.** Ruleset 30185323 is active with non_fast_forward and deletion, has no bypass actors, and was last updated 2026-12-21T22:54:36. It is unchanged.
- **M4.** env_spec 14.3 (lines 1358-1372 and header row 182) and the new protocol 10.10 row (line 2654) now state D-0103's rule, the test and the scan.
- **Harness.** policy.json `code_paths` (src, experiments, analysis, configs, scripts, pyproject.toml, uv.lock) feeds `code_dirty()` (tools/harness.py 653-656). That function both sets the dirty flag and gates official runs (line 707 onwards).

## Findings
- [blocking] **B1 (r1), still open, Hari only.**
  - No hari event has been recorded since seq 701.
  - T0.7 and T0.9 are todo. T0.8 is in review, and the D-0106 acceptance note does not exist.
  - The lead has put the batch to Hari correctly and has not routed around it.
- [major] **M2 (r1), open.** Hari accepted D-0079 and D-0072 in chat at 03:26:11Z (verified, note seq 756), but neither acceptance is signed. A chat answer is not a signed event.
- [major] **Not yet passable while the pair may move.** The ledger shows two round-6 revise verdicts. If round 6 changes either document:
  - my checks here hold only for sha 3579f6de and e59efdb3;
  - the new commit's response file must carry D-0151's no-read statement;
  - the package must name the new commit before anyone signs (D-0094).
- [minor] **B6 closed.** C5 PASS, with 6 files registered. T2.1 passed integrity-auditor r1 (seq 763).
- [minor] **M5 closed by D-0151.** The control works: I found no M5 sales or price value read by any agent or run after 03:24:02Z. The one run that started a second before the decision (42d65f) is disclosed in seq 752 and seq 766, and its outputs are byte-identical to the compliant rerun.
  - Residual: the data registry entries at seq 742-746 cite 42d65f, not f56186 (lead note seq 777). The hashes agree, so provenance is intact, but T2.4's brief should cite f56186.
- [minor] **M6 closed.** The explanation matches the transcript, and I found no recurrence. The note does not answer the second half of my question ("any other attempt"). My own scan answers it: none since r5.
- [minor] **M3 closed in substance.** G1.md's last section names one commit, 9536045. Residual: the top of the package (evidence table line 14, "v1.3.1, commit 9aa4355 ... has not been reviewed"; line 35, "15/15 PASS") is stale. Hari may read it top-down, so a one-line pointer at the top to the round 5 and 6 section would prevent a wrong signature.
- [minor] **M4 closed.**
- [minor] **The dirty flag and the official-run cleanliness check cover only `code_paths`.**
  - tests/, the Makefile, harness.mk and root files are not covered. This was found by test-engineer in T2.3 r2, is Q-012 with Hari, and has an interim control in seq 810.
  - It does not bear on G1. It does bear on any official campaign launched through `make`, or on test evidence for G2. If it is still open at G3, I will treat it as blocking.
- [minor] `make test` at 9536045 fails 13 runner tests (R-20261224-035336-5dd7cd), because experiments.evaluate does not exist yet. This is by design: T2.2's tests are written first and gate T2.8. It is noted so that nobody reads it as a regression.
- [minor] Carried: D-0128's refsim in the shared scratchpad (T2.3 review), and the r4 wording items (the D-0079 Table 4 quote, the related_work abstract-only label at lines 749-751, the D-0096 citations).

## Questions
1. Hari (B1, M2): will you sign the D-0106 acceptance note, finish T0.7 and T0.9, and record signed acceptances of D-0079 and D-0072 (and, optionally, D-0105), all before `gate pass G1`?
2. Lead: if round 6 changes either document, which commit will the package name? Will its response file carry the D-0151 no-read statement?
3. Lead: will the top of G1.md point to the round 5 and 6 section before Hari reads it to sign?

## Verdict
revise. I found no fabrication, falsification or substitution. The three runs I reproduced match their records byte for byte, including the run D-0158 rests on. The sampled hunks trace to decisions. The ledger history is append-only, and the D-0151 control held across every transcript and run since it was recorded. My r5 items B6, M5, M6, M3 and M4 are closed. The gate still cannot pass, because B1 is blocking and waits on Hari alone, and M2's acceptance exists only in chat. I will pass when Hari's signed events for T0.7, T0.8 (with the D-0106 note), T0.9, D-0079 and D-0072 are in the ledger and verify under C15, and the commit the package names still holds the pair at the hashes I checked, or a new commit carries its no-read statement and passes the board.
