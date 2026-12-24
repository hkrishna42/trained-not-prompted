<!-- gate:G1 | reviewer: integrity-auditor | verdict: revise | 2026-12-24T05:34:47Z | S-0001 -->
## Evidence checked
- **Brief and package.** The brief names G1.md (be73a69 in its last section), my r10 report, G1-round10-protocol.md, the lead's ledger note on my question 4 (seq 905) and G1-round11-lead.md. It suggests no verdict and does not summarise the work. The cover note's "Known weaknesses" are protocol-author's own risks, restated.
  - Disclosure: while I was working, four professors filed round 11 (seq 925, 927, 928, 931), and two commit subjects (a9cd40c, f2ea685) say they pass. I saw those subject lines and the verdict fields in my ledger listing. I opened none of the reports, and nothing below rests on them.
- **Checks.** `./h check --deep`: 16/16 PASS at the start and again just before filing (C1 924+ events, chain intact and signed; C2 178 decision files; C3 97 review files; C4 50 runs; C5 6 data files; C15 PASS). `./h scan --all`: no output, exit 0, both times.
- **The pair.** Protocol sha256 1ba0b8805a5bd29f... (v1.6.5) and env_spec b37e95c049dcb55a... (1.3.6) match the package. I hashed both documents at every commit from 2ba498c to HEAD:
  - 5c9084db/7293afbc at each commit through cb7a4f9;
  - 1ba0b880/b37e95c0 at be73a69 and at every commit after it, through 7e3afe4 (HEAD at filing);
  - `git diff --quiet be73a69 HEAD` on both files is empty, and the working tree matches.
  - No interim commit holds a partial edit. No merge commit and no change under src/, tests/, experiments/, analysis/, configs/ or scripts/ is on main in 2ba498c..HEAD.
- **The seq-860 control, round 10 to round 11** (protocol-author's transcript agent-a25c7d38bcb5ef49c and the lead's transcript):
  - my r10 was filed at 05:15:09Z (seq 904), the last of the five;
  - the lead's message to protocol-author came at 05:15:47Z, and protocol-author's first protocol Edit was at 05:18:23Z;
  - the lead committed three times while protocol-author was editing (459dd25, 5bc4ee0, cb7a4f9). Each staged named paths only, and none captured the pair;
  - there was no merge and no registered run in the window (no run event after seq 904);
  - be73a69 is at 05:23:21Z and the review request (seq 924) at 05:24:23Z;
  - every round-11 verdict on file postdates seq 924.
  - The control held a fourth time, and the lead's seq-905 answer was kept.
- **The diff, read in full.** `git diff 2ba498c be73a69`: protocol 116 lines added and 56 removed, env_spec 17 added and 5 removed. Every hunk maps to a v1.6.5 changelog row and to D-0174, D-0175, D-0176 or D-0178. I traced each new fact:
  - S7's dev pairs (6 dev worlds, seeds 1000 to 1004) are at protocol line 2085, and training seeds 100 to 109 at lines 972 and 1698;
  - "later, disjoint window with a new parameter draw": 3.3 places the dev window (1,374 to 1,553) after every train window (the last ends at 1,345), and 3.5 gives one draw per store and window;
  - `day_of_year`'s scale of 366, quoted in the response, is at line 1051;
  - the clip ceiling of 10 is the value both prof-advisor r10 (line 33) and prof-rl r10 (line 42) give as SB3's VecNormalize default. It is a design bound, not a result;
  - 10.6 (line 2929) does redo every official run, and the new S8 sentence now says so.
  - No hypothesis, test, alpha, seed, arm or metric changed. The new 5.1 field, `order_qmax_setdowns`, is a validity count.
- **Decisions.** D-0174, D-0175, D-0176 and D-0178 read in full. Each has options, a choice, reasons and a wrong-if. D-0174 and D-0175 each supersede D-0172 in a stated part only. D-0176 supersedes nothing, which is correct, because D-0172's text holds no S8 route.
- **Reproduction.** There are 50 run folders. Sample of record: `random.Random(20261227).sample(sorted(R-* folders), 3)`, drawn once. Each run was redone in its own clone (scratchpad/audit-r11-A, -B, -C).
  - **R-20261223-223923-3f9fa8** (smoke, T0.8, `make test-harness`, commit 5b5e139). Rerun at 5b5e139: exit 0, "Ran 1 test ... OK". stdout is identical apart from the elapsed time (171 s against 144 s).
  - **R-20261224-005816-7062e7** (smoke, T2.2's fail-first run, status failed, 154 failed). Its recorded commit 70a75b7 has no tests/sim, so a rerun there finds no tests (exit 4). The recorded stdout names worktree agent-a7777a3bd03b92c24, and commit 2c92834 ("154 tests", 5 s before the run) is the code that ran.
    - Rerun at 2c92834: exit 1 and the same 154 FAILED lines.
    - After normalising the root path, uv's temp-directory name, pytest's tmp counter and timing, one line differs: `encoding = 'utf-8'` against `'locale'`. My shell runs Python in UTF-8 mode (`sys.flags.utf8_mode` 1), which explains it.
  - **R-20261224-042350-cad0c4** was drawn again. As in r10, I did not rerun it: the guard blocks its `--ignore=tests/harness` command. I did not reword the command and did not draw a replacement.
- **D-0151, 05:15:09Z to filing.** I scanned every tool call in the main transcript and all subagent transcripts (my own excluded) for data/raw, sales_train, sell_prices, calendar.csv, m5-forecasting and m5_. There were two hits: my r10 submit, and protocol-author's Write of G1-round10-protocol.md, whose no-read statement names the folder. Neither is a read.
- **Signatures.** Every `./h ... --actor` in the window matches the agent that typed it: lead 10, protocol-author 9, sim-engineer 5, prof-or 4, test-engineer 2, and one each for the other reviewers and me.
- **Hari.** There are still 27 hari events, the last seq 701 (03:10:05Z). T0.7 is todo, T0.8 in review, T0.9 todo, T1.9 todo. No tag exists, and C6 shows no freeze in force.
- **History.**
  - Over 2ba498c..HEAD, `git log --numstat` on the ledger shows 0 deleted lines in every commit, and 0 across its whole history.
  - The reflog holds only commit, commit (merge) and commit (initial) entries.
  - origin/main (f2ea685) is an ancestor of HEAD.

## Findings
- [blocking] **B1 (r1), still open, Hari only.** There has been no hari event since seq 701. T0.7 and T0.9 are todo. T0.8 is in review, without the D-0106 acceptance note. `./h gate status` lists all three against G1.
- [major] **M2 (r1), open.** The acceptances of D-0079 and D-0072 exist only in chat. They are not signed events.
- [closed] r10's process major is closed: be73a69 has now had a full round from me under the seq-860 control. Questions 2 to 4 are answered. Q2: D-0176, and 4.3 now reports 10.6's full rerun. Q3: "in-distribution by construction" is withdrawn, and the calendar inputs are read by field. Q4: seq 905, kept. r10's minors on the S8 sentence, the in-distribution claim and the range note are closed.
- [minor] **4.3 paraphrases 10.6 more loosely than 10.6 reads.** 4.3 says "tuning made under the faulty version is stale unless 10.6's reviewed decision says otherwise". 10.6 says the attempts are stale, and puts its "unless a decision reviewed by prof-rl" on the loop restart. The practical effect is the same, and 10.6 governs. Make the wording match at the next edit; no round is needed for it alone.
- [minor] **T2.3d's acceptance text is stale.** It cites "protocol v1.6.4, the S8 check routed to 10.6, D-0172". D-0172 contains no S8 route, and D-0176 now governs. The test-engineer brief (05:22:35Z) quoted that text verbatim. The test duty is unchanged, but T2.3d's review package should cite v1.6.5 and D-0176.
- [minor] **Q-026, again.** R-20261224-005816-7062e7 records 70a75b7, a commit without the tests that ran (2c92834, in a worktree). Over rounds 10 and 11, three of six sampled runs record a commit that does not hold their code.
  - The cause is as Q-026 states: `commit` and `dirty` are read at ROOT (tools/harness.py lines 655 and 708), but the command runs in the caller's working directory (`cwd=os.getcwd()`).
  - These are uncitable smoke runs, and Q-026 blocks T0.10 (G2). From G2, any cited run like this is blocking.
- [minor] Carried items:
  - Q-012 (blocking at G3 if still open);
  - D-0128's refsim in the shared scratchpad;
  - the r4 wording items;
  - the 42d65f/f56186 citation in T2.4's brief;
  - the four train-labelled T2.8 scratch runs;
  - cad0c4 is not reproducible by me under the guard;
  - G1.md's stale evidence table: line 19 still cites v1.3.1, and line 40 still says "15/15 PASS";
  - 8.6's unwrapped line ("At the demand-level levels, a unit").

## Questions
1. Hari (B1, M2): will you sign the D-0106 acceptance note, finish T0.7 and T0.9, and record signed acceptances of D-0079 and D-0072, all before `gate pass G1`? When you sign, name be73a69 (or a successor commit that has had its own round), so that D-0094's three records can be checked against it.

## Verdict
revise. I found no fabrication, falsification or substitution.
- On the document side, nothing blocks.
  - The round-11 diff traces hunk by hunk to four decisions and to named round-10 items.
  - Every new fact in it is already in the protocol or in a reviewer's report. The one new value, the clip ceiling of 10, is a design bound and not a result.
  - The S8 sentence now reports what 10.6 makes happen, and the in-distribution claim is withdrawn.
- The process held. Nothing touched the pair while a report was open, no merge or run landed, and every latest verdict postdates the round-11 request.
- Two of three sampled runs reproduce. The third is guard-blocked, as in r10, and reported as not reproduced.
- D-0151 held in every transcript. The ledger is append-only.

The gate still cannot pass, because B1 and M2 are Hari's alone. I will pass when Hari's signed events for T0.7, T0.8 (with the D-0106 note), T0.9, D-0079 and D-0072 verify under C15, and the pair is still byte-identical to be73a69 at that time. If the pair changes, the new commit needs its own round under the same control.
