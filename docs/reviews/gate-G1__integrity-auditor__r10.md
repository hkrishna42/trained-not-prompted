<!-- gate:G1 | reviewer: integrity-auditor | verdict: revise | 2026-12-24T05:15:09Z | S-0001 -->
## Evidence checked
- **Brief and package.** The brief names G1.md (commit 2ba498c in its last section), my r9 report, G1-round9-protocol.md and G1-round10-lead.md. It suggests no verdict and does not summarise the work. The cover note's two "Known weaknesses" are protocol-author's own risks, restated.
  - I opened no other reviewer's round-10 report. Four were on disk before I filed.
  - One disclosure: my transcript scan showed a truncated line of the lead's 05:13:24Z handover command. It gave the four professors' verdicts (revise) and the phrase "converging on the clip-count wording". I read nothing further, and this verdict does not rest on it.
- **Checks.** `./h check --deep`: 16/16 PASS at the start and again before filing (C1 chain intact and signed; C2 172 decision files, C3 89 review files, C4 50 runs, C5 6 data files, C15 PASS). `./h scan --all`: no output, exit 0, both times.
- **The pair.**
  - Protocol sha256 5c9084db7988b88b... (v1.6.4) and env_spec 7293afbc68dafafa... (1.3.5) are the same at 2ba498c, 13aceef, 58b98ad, 9a50d79 and a0644f3 (HEAD at filing), and in the working tree.
  - `git diff --quiet 2ba498c HEAD` on both files is empty, and env_spec is byte-identical to 0584c85.
  - The merge commit c621450, made while protocol-author was editing, still holds protocol 7cb59764 (v1.6.3). So no partial edit was committed.
- **The seq-860 control, round 9 to round 10** (protocol-author's transcript, agent-a25c7d38bcb5ef49c):
  - my r9 was filed at 05:01:39Z (seq 882);
  - protocol-author was idle from 04:52:17Z to 05:02:18Z, when the lead's message arrived ("All five reports are filed, so you may edit now");
  - its first protocol Edit was at 05:03:33Z, and its last action was the handover at 05:06:17Z;
  - the round-10 request (seq 894, 05:07:14Z) postdates 2ba498c (05:06:19Z);
  - up to my filing, the lead has sent protocol-author nothing since 05:02:18Z, and protocol-author has made no tool call since 05:06:20Z. The control held.
- **The diff, read in full.** `git diff 0584c85 2ba498c -- docs/RESEARCH_PROTOCOL.md` gives 93 lines added and 40 removed, matching the package.
  - Every hunk maps to a row of the new v1.6.4 register and to a named round-9 item or to D-0172.
  - There is no new number except `pricing_regime` = 1, which is env_spec line 1021 ("0 free, 1 constrained (P47)").
  - "`order_fee` and `lead_time` ... are in `C` by rule" traces to 4.3's list at the G1 values (lines 973-975).
  - The S8 route goes to 10.6 (line 2871, a simulator bug found after G2).
  - No hypothesis, test, alpha, seed, arm or metric changed. The new field is a validity count in 5.1.
- **D-0172** (05:03:17Z, protocol-author, T1.8, supersedes D-0170): read in full. It has options, a choice, reasons and a wrong-if. Its "No PPO code exists" holds: T3.4 is todo.
- **T2.3d** (seq 892): owner test-engineer, gate G2, dep T2.3, reviewer prof-or. Its acceptance matches 4.3's new pre-G2 duty.
- **Range outside the pair.** 0584c85..2ba498c also contains the T2.3b test merge (c621450: tests/sim/*, about 1,080 lines, under D-0171). There is no src/ change.
- **Reproduction.** There are 50 run folders. Sample of record: `random.Random(20261226).sample(sorted(R-* folders), 3)`, drawn once. Each run was redone in its own clone (scratchpad/audit-r10-A, -B, -C).
  - **R-20261224-011840-417595** (dev, T2.5 parameter-file check, commit d8aac2b). Rerun at d8aac2b: exit 0. result.json is byte-identical (sha 985ec262). stdout differs only by uv's three venv-creation lines on stderr, which I merged in; its last 1,274 bytes are identical.
  - **R-20261224-042125-dae793** (smoke, T2.8, naive on three scratch worlds, worlds=train). Its recorded commit d150c4d has no `experiments/` directory. The code that ran is the T2.8 worktree at a2e8883 (committed 23:20:44 local, 41 s before the run). Rerun at a2e8883 with the current scratch world files: exit 0, and episodes.jsonl, result.json and stdout.log are all byte-identical.
  - **R-20261224-042350-cad0c4** (smoke, T2.8 tests, 310 passed). Not reproduced. Its recorded commit 45c1f57 also has no `experiments/`. The guard blocked my rerun at a2e8883 because the original command contains `--ignore=tests/harness`. I did not rephrase the command to get past the guard, and I did not draw a replacement.
- **D-0151, 05:01:39Z to filing.** I scanned every tool call in the main and all subagent transcripts for `raw/`, sales_train, sell_prices, calendar.csv, m5-forecasting and m5_. There were three hits: my r9 submit, my own scan script, and protocol-author's Write of G1-round9-protocol.md, whose no-read statement names the folder. protocol-author's 41 calls are reads, greps and edits of RESEARCH_PROTOCOL.md, the r9 reports, one decision, the response file and one handover. It made no run.
- **Signatures.** Every `--actor` in the window is the calling agent's own: lead, protocol-author 2, run-operator 3 (the T2.3b runs), test-engineer. Reviewer names appear only inside the lead's dispatch prompts.
- **Hari.** There are still 27 hari events, the last seq 701 (03:10:05Z). T0.7 is todo, T0.8 in review, T0.9 todo, T1.9 todo. No tag exists, and C6 shows no freeze in force.
- **History.**
  - `git log --numstat` over the ledger: 209 commits, none deleting a line. The working-tree diff is 5 added, 0 deleted.
  - origin/main = 58b98ad, an ancestor of HEAD.
  - The reflog holds only commit (237), commit (merge) (3) and commit (initial) (1) entries.
  - (The guard blocked my byte-prefix script because it named the ledger path. I used git's numstat in its place.)

## Findings
- [blocking] **B1 (r1), still open, Hari only.** There has been no hari event since seq 701. T0.7 and T0.9 are todo. T0.8 is in review, without the D-0106 acceptance note.
- [major] **M2 (r1), open.** The acceptances of D-0079 and D-0072 exist only in chat. They are not signed events.
- [major, for the next round] **2ba498c has now had a full integrity round from me, but `./h gate status` shows revise on it from the other reviewers.** If that is answered by a document edit, the successor commit needs its own full round from me under the seq-860 control. That means no edit while any round-10 report is open, and every latest verdict filed after the new commit's review request. The control has now held three times (rounds 8 to 9, within 9, and 9 to 10).
- [minor] **The S8 fixed sentence is narrower than the rule it invokes.** 4.3 says that if the fault is found in S8, "S8 is redone under 10.6", and the paper says "S8 was rerun after the fix". But 10.6 requires that "every official run is redone", marks tuning attempts made under the faulty version stale, and restarts every affected loop. Either the sentence must report what 10.6 actually made happen, or the protocol must say, with a decision, why a fault that "affects every arm that reads it" is redone in S8 only.
- [minor] **"In-distribution by construction" is an assertion, not a construction.** 3.3 and the split test (item 2) make the dev window disjoint from every train window. So a calendar input such as `day_of_year` can take values on dev that a seed's training never saw. The dev share can then carry the same rarely-varied-input artefact that it is used to rule out. The wording should be scoped (same stores and the same parameter source as train, a disjoint window), or the claim dropped from D-0172's reasoning and from 4.3.
- [minor] **The package does not note the T2.3b test merge in the 0584c85..2ba498c range** (c621450, tests/sim only, D-0171). Round 9's package noted its one-file lint fix. This merge touches neither the pair nor src/, but the "only diff" line should say what else the range holds.
- [minor] **Two agents wrote to the main checkout at once.** The lead's `git merge --no-commit` and commit (05:03:27Z to 05:03:34Z) ran while protocol-author was starting its protocol edits there (first Edit 05:03:33Z). The merge did not capture them (c621450 holds v1.6.3), but that was luck of staging, not a control. The three T2.3b runs (05:04:18Z to 05:07:57Z) also ran from main, recorded dirty=false, while the protocol was modified in the tree and two commits landed during run 3. Their tested code did not change, and this is Q-012's scope, but merges and registered runs from main should wait while another agent is editing there.
- [minor] **Q-026, again.** Two of my three sampled runs record commits that do not contain the code they ran (d150c4d and 45c1f57 have no `experiments/`; the code was a2e8883). Run 042125 also reads world files from the shared scratchpad, which its record does not hash. It reproduces exactly at a2e8883 today, but nothing in its record would let a stranger find a2e8883. These are uncitable smoke runs and T2.8 is blocked. From G2, any cited run like this is blocking, as stated in r9.
- [minor] Carried items:
  - Q-012 (blocking at G3 if still open);
  - D-0128's refsim in the shared scratchpad;
  - the r4 wording items;
  - the 42d65f/f56186 citation in T2.4's brief;
  - the four train-labelled T2.8 scratch runs (r9 Q3, due at T2.8's review);
  - G1.md's stale evidence table: line 19 still cites v1.3.1, and line 40 still says "15/15 PASS" and "only smoke runs".
- [minor] Cosmetic: 8.6's new bullet (diff line 228) was not rewrapped.

## Questions
1. Hari (B1, M2): will you sign the D-0106 acceptance note, finish T0.7 and T0.9, and record signed acceptances of D-0079 and D-0072, all before `gate pass G1`?
2. protocol-author: under 10.6, which official runs are redone if the S8 regime fault is found in S8, and does the fixed sentence report all of them? If only S8 is redone, which decision says so?
3. protocol-author: what makes the dev worlds "in-distribution by construction" for every input, given the disjoint dev window? If it is not true for the calendar inputs, how is the dev share read for them?
4. Lead: will the round-10 revisions again go to all five reviewers as one named commit, with no edit to the pair and no merge into main while any report is open, and will the package note every non-pair change in the range?

## Verdict
revise. I found no fabrication, falsification or substitution.
- Two randomly sampled runs reproduce their records byte for byte: a parameter-file check at its recorded commit, and a naive-arm smoke run at the code that ran. The third could not be rerun without rewording its command past the guard, so it is reported as not reproduced.
- Every hunk of the round-10 diff traces to D-0172 or a named round-9 item. Its one new value comes from env_spec.
- D-0151 held in every transcript in the window. The ledger is append-only. The seq-860 control held again.

The gate still cannot pass. B1 waits on Hari alone, M2's acceptances are unsigned, and 2ba498c carries revise verdicts from other reviewers. I will pass when:
- Hari's signed events for T0.7, T0.8 (with the D-0106 note), T0.9, D-0079 and D-0072 verify under C15;
- the commit named in the package's last section has had its own full round from me, with no edit landing during it, and every latest verdict postdates its review request;
- questions 2 to 4 are answered in writing.
