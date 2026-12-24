<!-- gate:G1 | reviewer: integrity-auditor | verdict: revise | 2026-12-24T04:30:55Z | S-0001 -->
## Evidence checked
- **Brief and package.** The brief points to G1.md, my r6 report, G1-round6-protocol.md and G1-round7-lead.md. It does not suggest a verdict. The cover note's two lines about my items (the package names the new commit; B1 and M2 wait on Hari) are factual, and I checked both. I did not open any other reviewer's round-7 report. I read only verdict fields from `./h gate status G1`.
- **Checks.** `./h check --deep`: 16/16 PASS, 825 events, chain intact, C5 "6 data files registered and unchanged", C15 PASS. `./h scan --all`: no output, exit 0. I reran both at 04:30Z with the same result. `./h gate status G1`: T0.7 todo, T0.8 review, T0.9 todo.
- **The pair named for round 7.** At 7d5ac99, at 7ab16ad, and in the tree when I started, the protocol is sha256 65fae542...6ab9 (v1.6.1) and env_spec is 7293afbc...7a2a (1.3.5). Both match the package and G1-round6-protocol.md. `git diff --stat 7d5ac99 7ab16ad` touches only G1.md and the cover note.
- **Hunk trace, 9536045 to 7d5ac99.** There are 45 `-U0` hunks, sampled with `random.Random(20261223).sample(k=4)`, which drew hunks 5, 33, 36 and 43.
  - 5 is the changelog version line.
  - 33 is the 10.10 bias row, which traces to D-0159.
  - 36 is 13.5's unsigned margin sentences, which trace to D-0160.
  - 43 is the env_spec 1.3.5 changelog rows, which trace to D-0163 and D-0159.
- **Numbers in the round-6 answers.**
  - "order_fee and holding_rate (0.25 in the T2.5 file)": P31 and P32 in configs/params/operating_t25.json have default 0.25, labelled ASSUMPTION.
  - D-0160's 0.21/0.31/0.41 and "0.365 to 0.41 on the g_hi row" match the rows in R-20261224-034930-1bd26a's result.json (all_g_hi 0.41, 0.3962, 0.365).
  - 0.214 and 0.277 are the result's `bounds` and the cited Census rows.
  - No number in either response file lacks a source.
- **Reproduction.** Scratch clones /private/tmp/claude-501/s/266707906230/scratchpad/audit-20261224-r7 and audit-20261224-r7b. No run started between r6 and the round-7 commit, so I sampled from all 40 runs with `random.Random(20261223).sample(k=3)`.
  - **R-20261224-033941-8167f5** (tests/sim at 5ec64b9): 246 passed. This matches stdout.log.
  - **R-20261223-223923-3f9fa8** (`make test-harness` at 5b5e139, T0.8's evidence): "Ran 27 tests OK" and the plan walk "Ran 1 test OK". This matches stdout.log.
  - **R-20261224-033424-0bead1** (T2.3 probe): I reran its archived probe.py against storegym at 1a78b8f. All 11 deterministic metrics are identical, including inf and the timeouts. See the minor on its commit field.
  - **Margin script edit 2039596** (`with open`, made after the cited run). The rerun R-20261224-042902-dce9f2 at 2039596 has result.json sha c167f010...0c78, byte-identical to 1bd26a. Its stdout differs only in uv's two timing lines.
- **D-0151 audit, 04:00:52Z to 04:30Z.** I scanned every tool call in the main and all subagent transcripts for data/raw, sales_train, sell_prices, calendar.csv and m5-forecasting.
  - The only hits are my own commands and the two response files' no-read statements.
  - protocol-author (121 calls in this window), the four professors, test-engineer (T2.3b) and baseline-engineer (T2.8) opened no M5 file.
  - The T2.8 runs read only synthetic worlds in the scratchpad.
- **Signatures.** Every `--actor` in this window's tool calls is the calling agent's own name. The lead's are `lead`, plus reviewer names that appear only inside dispatch prompts.
- **Hari.** The last hari event is still seq 701.
- **History.**
  - All 190 committed versions of the ledger are byte prefixes of the current one, and bad = 0.
  - origin/main was 7ab16ad, which is an ancestor of HEAD.
  - The reflog holds only commits.
- **The pair moved during this round.** b63b727 (04:27Z) holds protocol v1.6.2, sha c3723c2e...93f2, with env_spec unchanged at 7293afbc. 661c570 points the package at b63b727 as round 8.
  - On b63b727 I checked the hashes (commit = tree).
  - G1-round7-protocol.md carries the D-0151 no-read statement (lines 26-32).
  - I sampled 3 of 27 hunks in 7d5ac99..b63b727 with seed 20261223 (17, 18, 22). They trace to D-0168 and the round-7 minors on T3.6's record.

## Findings
- [blocking] **B1 (r1), still open, Hari only.** No hari event since seq 701. T0.7 and T0.9 are todo. T0.8 is in review, without the D-0106 acceptance note.
- [major] **M2 (r1), open.** The acceptances of D-0079 and D-0072 exist only in chat (03:26:11Z, note seq 756). They are not signed events.
- [major] **The commit under review was superseded before this round closed.**
  - My checks are complete for 7d5ac99. That commit is no longer the one the package names.
  - b63b727 passed the integrity points above (hashes, no-read statement, transcripts, 3 hunks). It has not had a full round, and other reviewers' round-7 findings are what produced it.
  - Before anyone signs, the package must name one commit. D-0094 requires that commit to equal T1.9's freeze and tag prereg-v1. That commit must be the one the board's final passes cite.
  - Two points must be answered in writing:
    - that round 8 is the round of record for the integrity review;
    - that no further edit lands while round 8 is open, or, if one does, that the round restarts.
- [minor] **r6 Q2 and Q3 answered.**
  - Both response files carry D-0151's statement.
  - G1.md lines 5-8 now point Hari to the last section.
  - Residual: the stale evidence table (line 19, v1.3.1/9aa4355; line 40, "15/15 PASS") remains. The pointer covers it.
- [minor] **The run record's commit does not name the code that ran.** R-20261224-033424-0bead1 records commit c9dc1f5, which has no src/storegym. Its probe ran in a scratchpad clone at 1a78b8f, which the docstring states. The values reproduce, and the run is a T2.3 smoke run that G1 does not cite.
  - The same pattern appears in T2.8's runs: scratchpad scripts, and synthetic scratch worlds recorded as `worlds=train`. T2.8's commit message calls these scratch records. They are for T2.8's reviewer.
  - From G2 on, I will treat as blocking any cited run whose executed code or worlds lie outside its recorded commit.
- [minor] Carried items:
  - the `code_paths` dirty-flag gap (Q-012), which will be blocking at G3 if still open;
  - D-0128's refsim in the shared scratchpad;
  - the r4 wording items;
  - the 42d65f/f56186 citation for T2.4's brief.

## Questions
1. Hari (B1, M2): will you sign the D-0106 acceptance note, finish T0.7 and T0.9, and record signed acceptances of D-0079 and D-0072, all before `gate pass G1`?
2. Lead: is round 8 (b63b727, or its successor) the round of record for every reviewer, including this one? Will the package's last section name exactly that commit when Hari signs?
3. Lead: what stops the pair changing while a round is still open? This round's commit was superseded 12 minutes after dispatch, before every report was in.

## Verdict
revise. I found no fabrication, falsification or substitution. Three sampled runs and the margin rerun reproduce their records. Every number in the round-6 answers traces to a run or the parameter file. The sampled hunks trace to decisions. The ledger is append-only, and D-0151 held across every transcript in the window. The gate cannot pass, because B1 waits on Hari alone and M2's acceptances are unsigned. The commit this round reviewed has also already been replaced. I will pass when:
- Hari's signed events for T0.7, T0.8 (with the D-0106 note), T0.9, D-0079 and D-0072 verify under C15;
- the package names a single commit that has had a full round from me, with no edit landing during that round.
