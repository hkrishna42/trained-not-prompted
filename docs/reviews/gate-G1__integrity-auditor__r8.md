<!-- gate:G1 | reviewer: integrity-auditor | verdict: revise | 2026-12-24T04:46:17Z | S-0001 -->
## Evidence checked
- **Brief and package.** The brief points to G1.md, my r7 report, G1-round7-protocol.md, G1-round8-lead.md and the lead's ledger note.
  - It summarises the lead's answer to my r7 major in one clause ("round 8 is the round of record, with a control"). It does not suggest a verdict. I checked that clause against note seq 860.
  - I did not open any other reviewer's round-8 report. From `./h gate status G1` and the ledger I read only verdict fields: prof-advisor, prof-or and prof-stats pass; prof-rl revise (seq 862).
- **Checks.**
  - `./h check --deep`: 16/16 PASS (863 events, chain intact; C5 "6 data files registered and unchanged"; C15 PASS).
  - `./h scan --all`: no output, exit 0.
  - I ran both at the start of the round and again just before filing, with the same result.
- **The pair was stable for the whole round.**
  - Protocol sha256 c3723c2e...93f2 (v1.6.2) and env_spec 7293afbc...7a2a (1.3.5) are identical at b63b727, 50a69e9 and f08e4f0 (HEAD at filing), and in the working tree. I hashed them at the start and again before filing.
  - Neither file shows in `git status`.
  - The commits since b63b727 (661c570, a8a7e4d, 2039596, d10ed1e, 50a69e9, f08e4f0) touch neither file.
- **The round-8 diff, read in full.**
  - `git diff -U0 7d5ac99 b63b727 -- docs/RESEARCH_PROTOCOL.md docs/env_spec.md`: 27 hunks, protocol only. The numstat (107 added, 40 removed) matches the package.
  - Each hunk is a rule or wording change that traces to D-0167, D-0168 or a named round-7 minor (adv m1 to m3, rl minors, stats m1 and m2, or m1 and m2).
  - No hunk adds a numeric value drawn from data or a run. "Seeds 0 to 9" and "10 training seeds" agree with the protocol's notation table (line 228) and 4.4 (line 1038).
  - The 13.5 hunk's citation ("world elasticity drawn around [the book value]", env_spec 5.2 step 4) matches env_spec step 4, beta_{i,w} = -b_hat_i x r_{i,w}.
- **D-0167 and D-0168** (04:23:28Z and 04:23:29Z, protocol-author, T1.8): read in full; both carry wrong-if conditions. D-0168's "No PPO code exists" holds: `git ls-files` shows no PPO implementation outside the vendored skill templates in .claude/skills.
- **Reproduction.** I sampled 3 of 47 runs with `random.Random(20261224).sample(k=3)` and reran each in its own scratch clone (scratchpad/audit-r8-A, -B, -C).
  - **R-20261224-005816-7062e7** (failed, T2.2 red phase). It ran in worktree agent-a7777a3bd03b92c24 (paths in its stdout), at branch commit 2c92834 (00:58:11Z, 5 s before the run). At 2c92834 the same command gives "154 failed", exit 1, and the FAILED set is identical to stdout.log's 154 lines (ModuleNotFoundError: storegym, as expected before the simulator existed).
  - **R-20261224-032208-9d6324** (tests/sim, run in scratchpad/clean). Rerun at 1a78b8f: "246 passed". This matches stdout.log.
  - **R-20261224-032634-3a8e84** (mutants). The scratchpad mutate.py has sha 5a311e60, the same as the archived copy. Rerun against a clone at 1a78b8f: result.json sha 5e620e0a, byte-identical to the record (45/45 spec mutants killed, 1 of 7 D-0148 mutants killed). All 53 mutants' killed verdicts are identical; mutants.json differs only in timing and path text.
- **D-0151 audit, 04:30Z to filing.**
  - I scanned every tool call in the main transcript and all subagent transcripts for data/raw, sales_train, sell_prices, calendar.csv and m5-forecasting. The only hits are my own r7 submit command and this audit's own script.
  - The lead's 6 calls in the window are the round-of-record note, the package wording edit, my dispatch, a commit, a message to Hari and a handover. T2.3b's test-engineer (agent a81192, 51 calls) worked only in its worktree and the scratchpad.
- **Signatures.** Every `--actor` in the window is the calling agent's own name. The lead's are `lead`, plus `integrity-auditor` inside my dispatch prompt only.
- **Hari.** The last hari event is still seq 701 (03:10:05Z, an answer); there are 27 hari events in all. T0.7 todo, T0.8 review, T0.9 todo, T1.9 todo. No tag exists, and no freeze is in force.
- **History.**
  - All 198 committed versions of the ledger are byte prefixes of the current file (bad = 0).
  - origin/main = f08e4f0, an ancestor of HEAD (here, equal to HEAD).
  - The reflog holds only commit, checkout, merge and clone entries.
- **Guard.** The guard blocked an inline Python read of the ledger, and a cat of an archived script out of results/. I did not route around either block. I used git, head and cmp for the ledger, and the scratchpad original of mutate.py (hash-matched) for the rerun. No check was lost.

## Findings
- [blocking] **B1 (r1), still open, Hari only.** No hari event since seq 701. T0.7 and T0.9 are todo. T0.8 is in review, without the D-0106 acceptance note.
- [major] **M2 (r1), open.** The acceptances of D-0079 and D-0072 exist only in chat. They are not signed events.
- [major, r7, answered and closed for b63b727] **The commit under review was replaced mid-round.**
  - Note seq 860 makes round 8 on b63b727 the round of record, and sets the control: no edit to the pair until every required reviewer has filed.
  - The control held. The pair did not move between dispatch and this filing, so b63b727 has now had a full integrity round from me.
  - prof-rl's round 8 is revise. If answering it changes either document, the successor commit needs its own full round from me under the same control before anyone signs. This pass condition is not met in advance.
- [minor] **D-0167's context is untrue, and the lead's correction of it (seq 861) is itself inaccurate.**
  - D-0167 (04:23:28Z) says "No data and no world-loading run exists".
  - The correction names 042059-28d8c2, 042125-dae793, 042152-d219c2 and 042229-744a95. But 042229 is the ladder analysis, and it reads only its input runs' episodes.jsonl (experiments/ladder.py at a2e8883, line 30).
  - The correction leaves out R-20261224-042314-fd5bbe. That run's diag script passes three scratchpad world JSONs to storegym.StoreEnv, and it started 14 s before D-0167 was filed (kind dev, labelled worlds=train).
  - The bench smoke runs (530a00, e5cc82, 042822) also built and loaded an in-file timing world.
  - None of this changes D-0167's rule, and none of these worlds is M5 or registered. But a correction of the record should itself be right.
  - Resolve it with an accurate note listing the runs that did load worlds. Better, give the "no world-loading run" claim a precise scope: no registered train, dev or test world.
- [minor] **The run-commit gap (Q-026) covers more of the record.**
  - 7062e7 records 70a75b7, which has no tests/sim; it ran at worktree commit 2c92834.
  - 9d6324 and 3a8e84 record f5d8578 and bda1984, which have no src/storegym; they ran in scratchpad/clean at 1a78b8f.
  - 530a00 records f70fe04, which has no src/storegym.
  - All of these reproduce at the code that actually ran, and G1 cites none of them. My r7 rule stands: from G2 on, any cited run whose executed code or worlds lie outside its recorded commit is blocking.
- [minor] **The lead's message to Hari at 04:32:20Z** said "The auditor's last blockers are your signed items" while this round was still open. It matches my r7 pass conditions, but the lead should not describe an unfiled verdict to the signatory.
- [minor] **G1.md, line 223,** is still headed "Rounds 5 to 8: the commit to sign". Under the seq-860 control it should read "under review". The body is correct (lines 230-232).
- [minor] Carried items:
  - Q-012, the `code_paths` dirty flag; blocking at G3 if still open;
  - D-0128's refsim in the shared scratchpad;
  - the r4 wording items;
  - the 42d65f/f56186 citation in T2.4's brief;
  - the stale evidence table in G1.md (lines 19 and 40).

## Questions
1. Hari (B1, M2): will you sign the D-0106 acceptance note, finish T0.7 and T0.9, and record signed acceptances of D-0079 and D-0072, all before `gate pass G1`?
2. Lead: if prof-rl's round-8 majors are answered by a document edit, will the successor commit go to every reviewer, this one included, as a new round under the seq-860 control? And will the package's last section name that commit and no other?
3. Lead: will you replace seq 861 with an accurate list of the runs that loaded worlds before D-0167 (042059, 042125, 042152, 042314, and the bench timing worlds; not 042229)? Or will you scope D-0167's sentence to registered worlds?

## Verdict
revise. I found no fabrication, falsification or substitution.
- Three randomly sampled runs reproduce their records: a failed red-phase run with an identical failure set, a 246-pass suite, and a mutation result.json that is byte-identical.
- All 27 hunks of the round-8 diff trace to D-0167, D-0168 or named minors, with no number from data.
- D-0151 held across every transcript in the window, and the ledger is append-only.
- My r7 major is answered: b63b727 has now had a full round with the pair unchanged throughout.

The gate still cannot pass. B1 waits on Hari alone, and M2's acceptances are unsigned. I will pass when:
- Hari's signed events for T0.7, T0.8 (with the D-0106 note), T0.9, D-0079 and D-0072 verify under C15;
- the commit named in the package is b63b727, or a successor that has had its own full round from me with no edit landing during it.
