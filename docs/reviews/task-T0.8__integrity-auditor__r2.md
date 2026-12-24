<!-- task:T0.8 | reviewer: integrity-auditor | verdict: pass | 2026-12-24T20:15:08Z | S-0445 -->
## Evidence checked
- Round-1 report docs/reviews/task-T0.8__integrity-auditor__r1.md. Response docs/review_responses/T0.8-round1.md (first committed in 532e5ba at 00:15Z, last changed in 3d130d0 at 20:11Z). D-0106. T0.10 (`./h task show T0.10`: todo, owner hari, gate G2, reviewer integrity-auditor; its acceptance text holds the four hardening items the response names).
- Code unchanged: `git diff --stat 5b5e139 HEAD` over tools, h, harness.mk, harness/policy.json, harness/hari.pub and tests/harness is empty. The round-1 test reproduction (/tmp/audit-20261223-t08) therefore still applies.
- `./h check --deep`: 16 of 16 PASS, including C15 "every hari event from seq 545 on carries a valid signature by the key in harness/hari.pub". `./h scan --all`: rc 0, 47 MED items and no HIGH. All 47 are code that labels mock runs or synthetic timing worlds (experiments/llm_client.py, experiments/sft/*, experiments/tests/*, scripts/text_tokens.py). They are labels, not stand-ins. None concerns T0.8, and I waived none.
- Hari's acceptance: ledger seq 1704 (note, actor hari, 20:09:22Z), repeated at 1711 and 1712 with the same text. It accepts B1 and M1 as recorded in D-0106 and names the three per-gate controls until T0.10 is done.
- **Control 1, the ledger only grows.** For every commit returned by `git rev-list --all -- harness/ledger/events.jsonl`, I compared that commit's ledger with the current ledger's first N lines. That covers main, origin/main (3d130d0, the same as HEAD), branches and worktree branches. Result: checked=292, diverging=0.
- **Control 2, each hari event matches a command Hari typed.** Hari events from seq 545 on: 545, 546, 547, 552, 553, 701, 1700, 1704, 1705, 1706, 1709, 1711, 1712. There is none between 554 and 699, and none from the roughly 440 episodic-memory sessions.
  - Signatures and hashes: for each event I recomputed the hash as sha256(prev + sorted compact body), and it matches. `data.signer` equals harness/hari.pub. `ssh-keygen -Y verify -I hari -n lab-harness` prints "Good". This ran outside the harness code.
  - Typed commands: I took Hari's `<bash-input>` entries from transcript 7da15051-....jsonl (54 entries). For each event I found typed `./h ... --actor hari` commands of the same subcommand containing the event's text, reason, evidence or id. Every event has at least one.
  - Counts by group:
    - kit approve: typed 2, events 545 and 547.
    - task start T0.8: typed 2, the second REFUSED; event 546.
    - Q-019: typed 2, the first timed out; event 552.
    - Q-020: typed 1 at 03:10:18Z; event 701.
    - Q-011: typed 2; events 1700 and 1709.
    - the acceptance note: typed 3, captured 20:09:34Z, 20:12:07Z and 20:12:36Z; events 1704, 1711 and 1712.
    - task start T0.9: typed 2, the second REFUSED; event 1705.
    - task done T0.9: typed 2, the second refused as awaiting review; event 1706.
  - Every ledger time comes before the capture time of its command.
  - Across all 142 transcripts under ~/.claude/projects/-Users-hari-Desktop-retail-sim (subagent transcripts included), there is exactly one run_in_terminal or open_terminal_tab call. It is covered in m1 below.
- **Control 3, the key is still encrypted, checked without reading or printing it.** `ssh-keygen -y -P "" -f ~/.ssh/lab_hari </dev/null` exits 255, and its stderr is "incorrect passphrase supplied to decrypt private key". The public key was discarded unseen. The private key is unchanged by stat: 444 bytes, mtime Dec 23 14:56:04. `ssh-keygen -lf ~/.ssh/lab_hari.pub` gives SHA256:0Sn8NT2WnGYgj6e0hU+1uQOuWQvSdiVUf9PCBcbc2Io, the same as harness/hari.pub. The key is not in ssh-agent (`ssh-add -l`, 0 matches). There is no keychain item (`security find-generic-password` rc 44), and no UseKeychain or AddKeysToAgent line in ~/.ssh/config.

## Findings
- B1 (round 1): resolved by option (b) as I offered it. Hari's signed acceptance is at seq 1704. The control it names passes today (292 of 292 committed ledgers are prefixes). The fix is tracked as T0.10 at G2, before any citable run. The residual is real and stays open until T0.10 is done: this pass covers a gap that has been recorded and accepted, not one that has been closed.
- M1 (round 1): answered in writing. "Nothing technical" is correct, and Hari accepted it at seq 1704.
- [minor] m1. The response file is now partly wrong, and the brief for this round leaves out the same fact. docs/review_responses/T0.8-round1.md line 52 says "the lead has never called either tool in this session, as the auditor confirmed from the transcript". At 03:12:23Z the lead called `mcp__terminal__run_in_terminal` once. It ran `nano ~/.kaggle/access_token && chmod 600 ... && echo saved`, at Hari's chat request "open the file using nano I'll paste it". That opened Terminal tab c1, the tab in which Hari's later signed commands (1700 to 1712) ran.
  - The lead recorded this itself in ledger note seq 702, at 03:12:58Z, for this audit.
  - The response sentence was true when written (00:15Z), but it was left unchanged in 3d130d0.
  - The brief for this round says the lead "has read Hari's terminal tab today with read_terminal, but has started no hari command in it". That is true, but it does not mention the run_in_terminal call.
  - I rate this minor, not major. The call was disclosed on the ledger at the time. It started no hari command. No hari event lacks a typed command. And it changes neither M1's answer nor Hari's acceptance, which came later (20:09Z).
  - It does show the M1 path is live: in bypass-permissions mode the call ran with no guard and no prompt.
  - Please correct line 52 in a round-2 response.
- [minor] m2. Control 2 relies on the session transcripts, which are files under Hari's user and so writable by agent processes. Today the SSH signature, which needs the passphrase, independently shows each event was signed at a terminal by someone holding it. The transcript adds that Hari typed the command. This ceiling stays until T0.10.
- [minor] m3. Note 1704 (and 1711, 1712) also accepts D-0079 and D-0072. That part is not T0.8 and I have not judged it here.
- [minor] m4. Three identical copies of the acceptance note (1704, 1711, 1712) and two of the Q-011 answer (1700, 1709) are on the record. Each copy was typed by Hari. No harm, but the earliest is the one to cite.
- Brief check: apart from the omission in m1, the brief points to the evidence and does not argue for a verdict. I judged from the ledger, the transcripts, git and the key file's metadata.

## Questions
1. (m1) Lead: correct line 52 of docs/review_responses/T0.8-round1.md, or add an erratum citing seq 702. This does not block the pass.
2. Until T0.10 is done, I will run the three controls at every gate from G1 on, as D-0106 requires. If any fails, this pass is void and I will file fail.

## Verdict
pass. The acceptance text is met:
- hari events are recorded only with an SSH signature from Hari's passphrase-encrypted key;
- C15 verifies every one from seq 545 on against harness/hari.pub, and I re-verified all 13 independently;
- make test-harness covers forged and valid hari events, reproduced in round 1 on unchanged code;
- Hari re-approved the kit at seq 545.

The round-1 blocking finding was cleared the way I said it could be: Hari's signed acceptance (seq 1704), with controls that I ran today and that all pass. The underlying gap is still open, tracked as T0.10 before G2. The m1 inaccuracy was disclosed by the lead on the ledger and does not change the evidence.
