<!-- gate:G1 | reviewer: integrity-auditor | verdict: pass | 2026-12-27T19:46:00Z | S-0445 -->
## Evidence checked
- **Brief and package.** G1.md section "Round 13". The lead later corrected point 2 (commit 1c5e1c5): Hari sent both signing commands from the chat's command line, and they ran in pane c1. I checked that against the transcript (below). The brief suggests no verdict. I opened no other reviewer's report.
- **Checks.** `./h check --deep`: 16/16 PASS (C1 2779 events, chain intact and signed; C3 164; C4 350 runs; C15 PASS). `./h check` again just before filing: 16 PASS.
  - `./h scan --all`, exit 0. Its one HIGH (914463f739, experiments/bounds_check.py:510) was waived at seq 2522 with a specific reason. I read the function: "made up" there means "composed of", and it holds no result value.
  - The MED hits are the mock gate's code and tests, and smoke scripts whose worlds are labelled synthetic in their own records. None is a result.
- **The commit Hari signs.** At HEAD 1c5e1c5 and in the working tree, `git diff --quiet be73a69` on docs/RESEARCH_PROTOCOL.md and docs/env_spec.md is empty, with sha256 1ba0b880... and b37e95c0....
  - prof-stats, prof-advisor, prof-or and prof-rl passed be73a69 in round 11 (events 925, 927, 928, 931). The last G1 request is seq 924.
  - Amendment 1 (docs/review_responses/T1.11-amendment-1-draft.md) is not in either document.
- **Gate tasks.** `./h gate status` lists only "task T0.9 is review" and my r12. T0.7 is done (1746) and T0.8 is done by Hari (2777). I passed T0.9 in round 2 (docs/reviews/task-T0.9__integrity-auditor__r2.md).
- **Events signed as Hari since r12.** Only 2776 (note on T0.9) and 2777 (task done T0.8), up to seq 2780 at filing.
- **Hari's three duties (seq 1704).**
  - **(a) Every committed ledger is a byte-prefix of the current one.** I snapshotted the ledger (2780 lines) and listed the 480 commits on all refs that touch it. In four parallel parts, `cmp -n <size of the commit's blob>` against the snapshot found 0 that are not byte-prefixes (120 + 120 + 120 + 120). This is stronger than r12's line-level check.
  - **(b) Every hari event matches a command Hari typed.**
    - 2776 is Hari's `bash-input` at 19:40:55Z, and 2777 his `bash-input` at 19:43:35Z (`./h task done T0.8 --actor hari`). Both ran in pane c1, where the terminal reads at 19:41:08Z and 19:41:15Z show the passphrase prompts.
    - The lead's one attempt (18:57:52Z, `./h note --actor hari "test"`) was blocked by the guard, made no event, and is recorded at 2733.
    - Since 2026-12-24 no agent has made a terminal write or open call, in any transcript (main and every subagent).
    - ~/.claude/projects holds only one folder for this repository (-Users-hari-Desktop-retail-sim), and I scanned all of it.
  - **(c) The key is still passphrase-encrypted.** ~/.ssh/lab_hari exists, and `ssh-keygen -y -P ""` reports "incorrect passphrase". No key material was printed. hari.pub is SHA256:0Sn8NT2W...c2Io, unchanged since 5b5e139.
- **D-0151, 2026-12-24T20:12Z to filing.** I grepped every transcript for data/raw, sales_train, sell_prices, calendar.csv, m5-forecasting and m5_, and filtered the tool calls with jq; the guard refused an inline script for this. There are 12 hits:
  - reads of scripts/check_m5_shape.py's source and of agent or skill files;
  - two `ls` of folder names (agent-a2354d7b, 2026-12-24T23:27Z; T2.4a's agent, 2026-12-27T19:39:50Z, which also read data/simulated);
  - the lead's T2.4a dispatch and its messages.
  - None opens an M5 file. No run_start since seq 750 (T2.1) names M5 in its command.
  - T2.4a's worktree (agent-ae6598863af53ec3b) is clean at ea4af50, and its gap list docs/review_responses/T2.4a-gaps.md does not exist yet. So no known gap in env_spec 5 is outside this package.
- **Tab c1's scrollback** shows `: > results/R-20261224-203022-bdb987/stdout.log`. That is Hari restoring Q-031's file to its recorded 0 bytes on 2026-12-24 (lead note 1838). The 286 bytes removed were a multiprocessing resource_tracker warning written after the run had been hashed, still readable in git at 826f95b. The run is a failed dev run that nothing cites.

## Findings
- [closed] **B1 (r1).** T0.7 and T0.8 are done. T0.9 passes review and only Hari's `task done` remains, which the harness requires before `gate pass`. The D-0106 note is signed.
- [closed] **M2 (r1).** D-0079 and D-0072 are accepted in signed event 1704.
- [minor] **Hari's edit to results/ has no signed record.** Q-031 is still unanswered (asked at 1772, blocking T1.8). The only record that Hari emptied the file is the lead's note 1838. A signed one-line answer to Q-031 would put his own act under his own key.
- [minor] **Package point 2 was wrong until 1c5e1c5.** It said Hari typed 2777 in tab c1; he sent it from the chat line. The corrected text matches the transcript.
- [minor] **D-0094's agreement check comes after the gate.** Its three records must agree: Hari's signed G1 note, T1.9's evidence and tag prereg-v1. I check that they agree and that the diff is empty at T1.9.
- [minor] The carried items (Q-012, Q-026, the round-11 minors on the lead's amendment list, T0.7's settings.local.json baseline f092d458...) are unchanged and belong to later gates.

## Questions
None for this gate.

## Verdict
pass, for commit be73a69. I found no fabrication, falsification or substitution in any round.
- Both documents are byte-identical to the commit all five reviewers have now passed.
- Every event signed as Hari is a command he typed, his key is still encrypted, and every committed ledger is a byte-prefix of the current one.
- No M5 value has been read since T2.1.
- The gate's tasks are done but for T0.9's `task done`, which waits only on Hari.

This pass stands only while two things hold until `gate pass G1`:
- Neither document changes.
- No event signed as Hari lands other than, in this order: T0.9's `task done`, the note "G1 signs commit be73a69", and `gate pass G1`.

If anything else lands, I recheck before the gate.
