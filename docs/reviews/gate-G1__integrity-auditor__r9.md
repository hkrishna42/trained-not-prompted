<!-- gate:G1 | reviewer: integrity-auditor | verdict: revise | 2026-12-24T05:01:39Z | S-0001 -->
## Evidence checked
- **Brief and package.** The brief names G1.md (commit 0584c85 in its last section), my r8 report, G1-round8-protocol.md and G1-round9-lead.md. It does not suggest a verdict and does not summarise the work. The cover note's "Known weaknesses" are the protocol-author's own risks, restated. I read no other reviewer's round-9 report. From the ledger I took verdict fields only: prof-stats pass (seq 875), prof-or pass (876), prof-advisor revise (877), prof-rl revise (879).
- **Checks.** `./h check --deep`: 16/16 PASS at the start and again before filing (C1 chain intact, C2 170 decision files, C3 83 review files, C4 47 runs, C5 6 data files, C15 PASS). `./h scan --all`: no output, exit 0, both times.
- **The pair.** Protocol sha256 7cb597641402d5ef... (v1.6.3) and env_spec 7293afbc68dafafa... (1.3.5) are the same at 0584c85, 2916031 and a2b8db0 (HEAD at filing), and in the working tree. `git diff --quiet 0584c85 HEAD` on both files is empty. Neither file shows in `git status`.
- **The seq-860 control, round 8 to round 9.** I checked this in protocol-author's transcript (agent-a25c7d38bcb5ef49c).
  - My r8 was filed at 04:46:17Z (seq 865).
  - The lead's round-8 batch reached protocol-author at 04:46:49Z.
  - Its first protocol Edit is at 04:48:40Z. Its last round-7 action was at 04:27:08Z, and it was idle in between.
  - So no edit landed while any round-8 report was open.
  - Within round 9 up to my filing, protocol-author has made no tool call after 04:52:17Z, and the lead has sent it nothing. The lead's handover (seq 881) holds the round-9 batch "when integrity-auditor r9 files".
- **The diff, read in full.** `git diff b63b727 0584c85 -- docs/RESEARCH_PROTOCOL.md`: 110 added, 47 removed, matching the package. Every hunk maps to a row of the new v1.6.3 change register and to a named round-8 item (rl majors and minors; adv m1 to m4; or n1 to n4; stats m1, m2, m4) or to D-0170.
  - The only new numbers are the listed scales. Each traces to env_spec, not to data or a run:
    - `day_of_year` 366 (env_spec line 1014, "1 to 366");
    - `shelf_life` 30 (line 316, "the longest book shelf life in P36's range is 30 days"; P36 row line 1681);
    - price-range index 7 (line 787, index set {0, ..., 7});
    - capacity and list price are observed fields (env_spec 8, line 1037; line 1133).
  - P47 is the pricing regime (lines 803, 1692), as T2.6's and 16.1's new citations say.
  - The package's "no hypothesis, test, alpha, seed, arm or metric changed" holds. `clip_input_days` is a validity count in 5.1, not a tested metric.
- **D-0170** (04:48:22Z, protocol-author, T1.8, supersedes D-0168): read in full. It has options, a choice, reasons and a wrong-if. "No PPO code exists" still holds (T3.4 todo).
- **Answers to my r8 questions.**
  - Q2: answered by what was done. 0584c85 went to all five reviewers, and the package's last section names it and no other.
  - Q3: answered.
    - Lead note seq 866 lists the world-loading runs before D-0167 correctly: 042059, 042125, 042152 and 042314, plus the bench timing worlds, and not 042229.
    - protocol-author's seq 868 scopes the claim: "no PPO run, no official run and no run on a generated train, dev or sealed world existed".
    - From the ledger, all four T2.8 runs are labelled worlds=train: 042059, 042125 and 042152 are kind smoke, and 042314 is kind dev. 042229 is an analysis run with worlds null.
  - The heading minor is fixed ("Rounds 5 to 9: the commit under review"). The 04:32:20Z message is acknowledged in seq 866.
- **The package edit during the round** (55c4204, 3 lines in G1.md). It adds that 2039596's lint fix lies in the range. `cmp` of R-20261224-042902-dce9f2/result.json against R-20261224-034930-1bd26a/result.json: identical. 2039596 touches only analysis/margin_band_estimate.py (2 added, 1 removed). The note is accurate, and it does not touch the pair.
- **Reproduction.** 47 run folders. Sample of record: `random.Random(20261225).sample(sorted(R-* folders), 3)`. My first draw listed `results/` with `.gitkeep` in it and gave a different three. I discarded that draw before running anything; only `./h run show` had been called on it. Each run was redone in its own clone (scratchpad/audit-r9-A, -B, -C):
  - **R-20261223-224705-879367** (smoke, `make test-harness-pinned`, commit 5b5e139). Rerun at 5b5e139: exit 0, "Ran 27 tests ... OK" then "Ran 1 test ... OK". This matches stdout.log (27 and 1, OK). Only the timings differ.
  - **R-20261224-023949-f6529d** (failed, T2.2 red phase, commit b792821, run in the main checkout). Rerun at b792821: exit 1, "267 failed, 1 passed". The sorted FAILED list is byte-identical to stdout.log's 267 lines (ModuleNotFoundError: storegym; b792821 has no src/storegym).
  - **R-20261224-032208-9d6324** (tests/sim). Rerun at 1a78b8f, the code that ran in scratchpad/clean: "246 passed", matching stdout.log. It records f5d8578 (Q-026, carried).
- **D-0151, 04:46:17Z to filing.** I scanned every tool call in the main transcript and all subagent transcripts for `raw/`, sales_train, sell_prices, calendar.csv, m5-forecasting and m5_.
  - There were three hits: my two audit scripts, and protocol-author's Write of G1-round8-protocol.md, whose no-read statement names the folder.
  - protocol-author's 49 calls in the window are Reads, Edits and greps of RESEARCH_PROTOCOL.md and env_spec.md, the reports, one decision, one note and one handover. It made no run.
  - The guard blocked my first scan because the script named the raw-data folder literally. I did not split the string to get past the guard. I scanned for `raw/` and the M5 file names, which any M5 read must name.
- **Signatures.** Every `--actor` in the window is the calling agent's own: lead, protocol-author, test-engineer, and the reviewers each in their own submit. In the main transcript, reviewer names appear only inside dispatch prompts.
- **Hari.** The last hari event is still seq 701 (03:10:05Z); there are 27 in all. T0.7 is todo, T0.8 in review, T0.9 todo, T1.9 todo. No tag exists, and C6 shows no freeze in force.
- **History.**
  - All 202 committed versions of the ledger are byte prefixes of the current file (bad = 0).
  - origin/main = 2916031, an ancestor of HEAD.
  - The reflog holds only commit (228), commit (merge) (2) and commit (initial) (1) entries.

## Findings
- [blocking] **B1 (r1), still open, Hari only.** No hari event since seq 701. T0.7 and T0.9 are todo. T0.8 is in review, without the D-0106 acceptance note.
- [major] **M2 (r1), open.** The acceptances of D-0079 and D-0072 exist only in chat. They are not signed events.
- [major, for the next round] **0584c85 has had a full integrity round from me, but two reviewers have asked for revisions on it** (prof-advisor seq 877, prof-rl seq 879). If those are answered by a document edit, the successor commit needs its own full round from me under the seq-860 control before anyone signs. So far the control has held both times, round 8 to 9 and within round 9.
- [minor] **The harness does not tie a verdict to a commit.** At the start of this round, `./h gate status G1` showed only prof-rl and me as revise. prof-advisor's, prof-or's and prof-stats' r8 passes on the superseded b63b727 counted as their latest verdicts. Nothing in the harness stops a `gate pass` resting on passes of an older commit. The cover note's "a pass on b63b727 does not carry over" and D-0094's three records (Hari's note, T1.9's evidence, the tag) are the only guards. At signing, I will check that every latest verdict was filed after the named commit's review request.
- [minor] **The lead's handover at seq 863 says "Two T2.8 scratch runs are labelled train".** Four are: 042059, 042125 and 042152 (smoke) and 042314 (dev). Seq 866 and seq 868 have the right set. Correct it at T2.8's review.
- [minor] Carried items:
  - Q-012, the `code_paths` dirty flag; blocking at G3 if still open;
  - Q-026, the gap between the recorded commit and the code that ran (9d6324 again this round). From G2, any cited run whose executed code or worlds lie outside its recorded commit is blocking;
  - D-0128's refsim in the shared scratchpad;
  - the r4 wording items;
  - the 42d65f/f56186 citation in T2.4's brief;
  - G1.md's stale evidence table. Line 19 cites v1.3.1. Line 40 says "15/15 PASS" and "only smoke runs", but there are now 16 checks and dev and analysis runs.
- [minor] Cosmetic: one line in 4.3's "Beside C2.1" bullet was not rewrapped (diff line 145).

## Questions
1. Hari (B1, M2): will you sign the D-0106 acceptance note, finish T0.7 and T0.9, and record signed acceptances of D-0079 and D-0072, all before `gate pass G1`?
2. Lead: when round 9's revisions are answered, will the new commit again go to all five reviewers, this one included, with no edit to the pair until all five have filed? And will `gate pass G1` be requested only when every latest verdict postdates that commit's review request?
3. Lead: will the T2.8 review package carry the correct count of train-labelled scratch runs (four), and say how they will be relabelled or excluded from citation?

## Verdict
revise. I found no fabrication, falsification or substitution.
- Three randomly sampled runs reproduce their records exactly: a pinned harness suite (27 and 1 tests, OK), a failed red-phase suite with a byte-identical set of 267 failures, and a 246-pass simulator suite.
- Every hunk of the round-9 diff traces to D-0170 or a named round-8 item. Its only new numbers are scales taken from env_spec, none from data.
- D-0151 held in every transcript in the window. The ledger is append-only. The seq-860 control held: no edit to the pair landed while a report was open.
- My r8 questions 2 and 3 are answered with evidence.

The gate still cannot pass. B1 waits on Hari alone, and M2's acceptances are unsigned. Two reviewers want 0584c85 revised. I will pass when:
- Hari's signed events for T0.7, T0.8 (with the D-0106 note), T0.9, D-0079 and D-0072 verify under C15;
- the commit named in the package's last section has had its own full round from me, with no edit landing during it, and every latest verdict postdates its review request.
