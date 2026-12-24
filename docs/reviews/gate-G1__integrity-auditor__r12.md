<!-- gate:G1 | reviewer: integrity-auditor | verdict: revise | 2026-12-24T20:24:02Z | S-0445 -->
## Evidence checked
- **Brief.** The lead's message sends me to Hari's events by seq and asks for my own pair check. It suggests no verdict, but it states conclusions ("unchanged ... by my check", "T0.8 passed" in handover 513571e), and I checked each one myself. There was no new G1 review request: the last is seq 924, and nothing in the package or the pair has changed since. I opened no other reviewer's report, including the other auditor instance's T0.8 r2 (seq 1726).
- **Checks.** `./h check --deep`: 16/16 PASS (C1 1711+ events, chain intact and signed; C15 PASS). `./h scan --all`: exit 0. Its MED hits are all in experiments/llm_client.py, its tests and breaks (the mock gate), and in smoke scripts whose worlds say "synthetic" in their own records. I triaged each; none is a result, and I filed no waiver.
- **The pair.** `git diff --quiet be73a69 HEAD` on both files is empty at HEAD 513571e, and the working tree is clean. sha256 1ba0b880... and b37e95c0... No commit since be73a69 touches the pair, related_work.md or data_licence_memo.md. G1.md's last change is e748bd3.
- **Hari's events since seq 701.** Seq 1700 and 1709 (Q-011, identical); 1704, 1711 and 1712 (the D-0106 note, identical); 1705 (T0.9 start); 1706 (T0.9 submission). There is none after 1712. Each carries the signer field, and C15 verifies them.
- **Hari's three duties for every gate until T0.10** (seq 1704):
  - **(a) Every committed ledger is a prefix of the current one.** For all 292 commits on any ref that touch the ledger, `git diff -U0 <commit>` against the working-tree ledger is either empty, or a single hunk `@@ -n,0 +n+1,k` with n equal to that commit's line count. So there are 0 violations. The guard blocked a byte-prefix script, so I used git, as in r10.
  - **(b) Every hari event matches a command Hari typed.**
    - The lead's terminal reads (tab c1, 20:06:43Z to 20:12:19Z) show Hari's typed commands, passphrase prompts and replies for 1700, 1704, 1705, 1709, 1711 and 1712.
    - 1706 is inferred: its repeat, with identical text, is visible at 20:11:59Z, with the reply "awaiting a passing review".
    - No transcript (main, every subagent, or Hari's own session 4419e388, which only read) holds an `--actor hari` command, and there is one `run_in_terminal` call in all of them (03:12Z, `nano ~/.kaggle/access_token`).
  - **(c) The key is still passphrase-encrypted.** ~/.ssh/lab_hari exists, and `ssh-keygen -y -P ""` fails with "incorrect passphrase" (rc 255). I printed no key material. harness/hari.pub is SHA256:0Sn8NT2W...c2Io, as at T0.8, and unchanged since 5b5e139.
- **My round-11 conditions.**
  - The D-0106 note, D-0079 and D-0072 are signed in seq 1704, so M2 is closed.
  - T0.7: I passed it (docs/reviews/task-T0.7__integrity-auditor__r1.md).
  - T0.9: I asked for revisions (docs/reviews/task-T0.9__integrity-auditor__r1.md).
  - T0.8: in review, and its round-2 verdict is another instance's.
  - `./h gate status` lists T0.7, T0.8 and T0.9 as review.
- **Reproduction.** Sample of record: `random.Random(20261228).sample(sorted completed runs after seq 932), 2)`, 70 candidates, drawn once.
  - **R-20261224-083617-57c4ff** (T2.7b, `pytest tests/sim`, commit 43255ab). Rerun in scratchpad/audit-r12-A at 43255ab: "369 passed, 12 xfailed". stdout is identical apart from timing and uv's build lines, which my run sent to stderr.
  - **R-20261224-083200-edebb8** (T5.1 GRPO smoke). Not reproduced. Its recorded commit ed2bc9d has no experiments/sft. It ran worktree code with a scratchpad venv that its record does not hash.
- **D-0151** held in the earlier rounds. No document under review changed, so I did not rescan for this round.

## Findings
- [blocking] **B1, narrowed: G1's three tasks are not done.**
  - T0.9 has my revise: the decision and HARNESS.md say every run's stdout.log shows the command's interpreter, and 110 of 121 do not.
  - T0.8 awaits Hari's `task done` after its own review.
  - T0.7 awaits the lead's `task done`.
  - Hari's other items in B1 are closed.
- [minor] **Hari signs in an agent-opened tab.** He typed every signing command in tab c1, which the lead opened with `run_in_terminal` and read throughout the signing. The lead never wrote to it after 03:12Z, so duty (b) holds. But this is D-0106's M1 in its live form, and T0.10 (G2) is the fix.
- [minor] **A plugin re-stamped the ledger's session field.** The episodic-memory plugin's background processes added 444 session_open events signed "lead" (seq 1245 to 1696; note seq 1695). Lab events after seq 1245 carry the session IDs those processes created (S-0421 to S-0423, then S-0445). The field feeds only session logs and handovers, not any check, but it no longer identifies the working session.
- [minor] **Q-026 continues.** Registered runs now execute scratchpad venvs and worktree code: edebb8 above, and R-20261224-201406-647579 (ppo-xcheck, with a scratchpad python). These are uncitable smoke and dev runs. From G2, any cited run like this is blocking.
- [minor] The duplicate signed events (Q-011 twice, the note three times) are identical and harmless. The harness accepts a second answer to an answered question.
- [minor] Round 11's minors are carried. The lead lists them for the post-freeze amendment.

## Questions
1. Hari: see T0.9 r1, question 1 (option a or b, under your signature).

## Verdict
revise. I found no fabrication, falsification or substitution.
- The pre-registration under review is byte-identical to be73a69, and nothing in it is outstanding for me.
- Hari's signed events are real. Each verifies, each but 1706 is visible as a command he typed (1706 by inference), the committed ledgers are all prefixes of the current one, and his key is still encrypted.
- M2 is closed.

The gate cannot pass while its own tasks are open, and T0.9 holds a blocking finding: its signed decision says something the run record does not show. I will pass G1 when T0.7, T0.8 and T0.9 are done (T0.9 after Hari's corrected decision passes my review), the pair is still byte-identical to be73a69, and Hari's three duties hold again at that time.
