<!-- gate:G0 | reviewer: integrity-auditor | verdict: pass | 2026-12-23T00:58:18Z | S-0001 -->
## Evidence checked
- docs/review_responses/G0-round2.md. I read the ledger events seq 156-167 in full, which include the lead's notes 157 (correction), 158 (answer to my question 1) and 163 (addendum), D-0023 (seq 159), Q-019 (seq 160), T0.9 (seq 161), run R-20261222-235951-ac5a83 (seq 162/164/166) and Hari's chat words (seq 167). `git diff 6d33dd4 292d11a --stat` and the Makefile diff.
- `./h check --deep`: 15/15 PASS, C1 167 events, chain intact, signed. `./h scan --all`: no output, exit 0, so there is nothing to triage or waive.
- Blocking finding (signature record):
  - Note 157 lists seq 136-139 with ids and times, which match events.jsonl. It withdraws the "second time" claims (145, 150), the "third time" claim (151) and the sources named in 141, and it states the cause.
  - Note 163 ties the correction to the transcript enqueue records.
  - docs/review_responses/G0-round1.md item 9 is marked corrected and now matches the ledger.
  - Note 158 answers my question 1. The lead mistook the git-status change to events.jsonl (seq 142-144, run-operator) for a new approval, and it commits to quoting seq numbers.
  - The record is corrected, and the original notes stay as they were filed, as an append-only ledger should.
- Hari-signature control (Q-018(c)): no hari event since seq 139, the last of those I traced in round 2, and no user `!` signing in the transcript since then. There is nothing new to trace.
- Dispatch audit (D-0023's control until Q-019 is answered):
  - Since my r2 report the lead made two SendMessage resumes: a77ecfacd4cd07920 (run-operator, the pinned-test run) at 23:59:36 and ab1b0f5d05bd7cca1 (integrity-auditor, this review) at 00:56:33. There were no new Agent dispatches.
  - All 15 subagent meta files in the session are named lab types: integrity-auditor, run-operator, sim-engineer, test-engineer.
  - D-0023's file says what the response says, and its wrong-if can be tested from transcripts.
- Pinned harness tests:
  - The Makefile adds only `test-harness-pinned` (uv python find --system 3.12.13, then both test files).
  - Run R-20261222-235951-ac5a83: commit 67004da, dirty false, exit 0, python 3.12.13. Its stdout.log shows the interpreter line, "Ran 26 tests … OK" and "Ran 1 test … OK".
  - I reproduced it myself. In my scratch clone of the GitHub remote (/private/tmp/claude-501/s/266707906230/scratchpad/audit-20261222/repo), checked out at origin/main 292d11a (equal to ls-remote), make test-harness-pinned exits 0 (26 OK, 1 OK) and make check exits 0 (C1 167, all PASS). This closes my r2 gap: I have now seen the harness tests pass on 3.12.13.
- Script removal: docs/review_responses/hari-approvals-2026-12-22.sh is gone from the tree, and the diff shows its 55 lines deleted. It is kept in history at 2dd2f45. hari-q017-2026-12-22.sh remains; its two signing lines sit inside text it prints (checked in r2), so it signs nothing.
- T0.9 (owner hari, gate G1, review integrity-auditor) carries the run-record python field decision. This answers my question 4.
- The brief I was given is neutral and says the decision is mine. Seq 167 records Hari's chat message: "we are delaying too much … get to the main work". I note it as schedule pressure. It does not answer Q-019 or my question 2, and I did not weigh it.

## Findings
- [major] Q-019 is unanswered (my r2 major and question 3). My r2 finding asked for Hari's written answer: either a guard change or acceptance of a per-gate audit. Neither exists yet. What exists:
  - D-0023, the lead's own restriction, in force and auditable;
  - my dispatch audit, clean through two gates' worth of transcripts;
  - Q-019, filed as blocking T0.8, which is gated at G1, and Hari signs G1 himself.
  This answers the finding in writing with evidence for G0's purpose. The gap has never been used, it is detectable from transcripts, and its permanent fix is scheduled before the first gate whose outputs matter. Nothing in Phase 1 can be cited before G1. I will not pass G1 or T0.8 without Hari's signed answer to Q-019 and, if he chooses (a), the guard test in make test-harness.
- [minor] My question 2 to Hari (where he typed the four commands) is unanswered. It was never a condition. My trace already shows one execution per event, all from his input. Record his answer when he gives it.
- [minor] The Q-018 control still rests on ~/.claude transcripts that any process running as Hari's user can write. This is unchanged and is carried by T0.8.
- [minor] The quoted `bash -c` gap in the credential-dump rule and the scope gap for Bash writes are both acknowledged and unchanged. The guard is a speed bump by design. The ledger, `./h check` and the per-gate audits are the detection layer.

All round-2 findings are closed except the major above, which carries to G1 as stated:
- the blocking finding is corrected on the record (157, 158, 163; G0-round1.md item 9);
- the pinned-test minor is closed with a registered run that I reproduced;
- the python-field minor is closed by T0.9;
- the signing-script minor is closed by its removal and the clarification about hari-q017-2026-12-22.sh;
- the stale package table is updated.

## Questions
1. Hari (before G1, via Q-019): (a) a guard refusal of in-repository writes from agent types not in write_scopes, with a test, or (b) a signed acceptance of D-0023 plus a per-gate dispatch audit?
2. Hari (unsigned is fine): where did you enter seq 136-139 (the desktop app's `!` prompt, Terminal tab 0, or both being the same thing)?

## Verdict
pass. G0 asks for guardrails proven on this machine, a pinned toolchain and a reachable vast.ai. I checked each myself:
- the guard refusals and the lead scope (probe verified in round 2);
- `./h check --deep` clean, with the ledger chain intact;
- ./h and the harness self-tests running on uv's CPython 3.12.13 from a fresh clone of the public remote;
- vast.ai reachable under the price cap (round 1);
- history linear and protected against force pushes.
Every hari event on the ledger traces to Hari's own input. The one blocking finding from round 2, a false record of his signatures, is now corrected on the ledger and in the response, citing the right events. The remaining weaknesses are known and recorded, each with an owner and a deadline: the signature mechanism (T0.8), the scope for unlisted agent types (Q-019, blocking T0.8) and the python field (T0.9). All fall due before G1, which Hari signs himself. I am content to put my name to G0 on that basis. I will hold G1 to those deadlines.
