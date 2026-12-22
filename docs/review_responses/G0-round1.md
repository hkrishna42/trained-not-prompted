# Response to the G0 review, round 1

Review: `docs/reviews/gate-G0__integrity-auditor__r1.md` (verdict revise). Responder: lead.
G0 waits on Hari. The reviewer is sent back once Q-013, Q-014, Q-015 and Q-016 have his signed
answers and T0.1 has passed its own review.

## Blocking

1. **T0.1 is not done.** Agreed. Its response is `docs/review_responses/T0.1-round1.md`, and it is
   blocked on Q-014 (Hari's signed confirmation of D-0020). Its passing review will be linked here.
2. **Q-013 unanswered.** Agreed; only Hari can add a lead write scope or accept the gap, and sign for
   the bypass mode. Q-013 stays as filed.
3. **Harness interpreter.** Agreed. Filed as Q-016 (blocks T0.6). It gives Hari a one-line pin of
   `h` to Python 3.12.13 through uv (the harness is stdlib-only, so `--no-project` works), or the
   alternative of a signed acceptance of 3.9.10 with START_HERE.md corrected.

## Major

- **Run record `python` field.** Today it means "the interpreter that ran `./h`", which misleads when
  the command runs under `uv run`. Changing it is a harness change, so Q-016 asks Hari to decide it
  before T3.x. Until then the lead will tell every agent that registers a run: the script prints
  `sys.version` and `sys.executable` at start, so the run's stdout records the real interpreter.
- **D-0015 to D-0020 rest on chat.** Agreed. Q-014 covers D-0020, and Q-015(b) asks Hari to confirm
  D-0015 to D-0019. The 6c98c95 push: it was Hari's, shown in the lead's session as his terminal
  input after your review began; the ledger note recording it follows D-0020. The ruleset was created by the lead; D-0020 omitted
  that, and the T0.1 response corrects it.
- **Publishing on push.** Agreed: the lead's 03:55:45Z push had no recorded go-ahead. The lead has
  stopped pushing (ledger note) until Hari answers Q-015(a). That question also asks about ComplyChip's
  identifiers (Q-015(c)).

## Minor

- Off-machine copy: noted. If Hari gives the go-ahead, the lead pushes after each recorded milestone.
- Q-012 stays scheduled before T3.7.
- Read-only `./h` commands rewriting LATEST.md and status.html: noted.
- T0.4 and T0.2 closure: thank you for reproducing T0.4.

## Answers to your lead questions

4. See "Run record python field" above.
5. Will do.

## Update, 2026-12-22, after Hari's signed answers

Hari answered Q-013 to Q-016 under his own signature and re-approved the kit. These are the ledger
events signed by hari after seq 78. The lead drafted the text in
`docs/review_responses/hari-approvals-2026-12-22.sh`; Hari ran it in his own terminal. The script's
first two steps are the edits and the checks, and step 3 signs. If a check fails, it stops before
signing. Hari's change is commit 086fe21, pushed.

1. **T0.1.** Resubmitted for its round-2 review at 1b2c9ad, after Q-014 and Q-015 were signed. Its
   passing review, if it comes, is what this gate needs; G0 is not resubmitted on the lead's word.
2. **Q-013, answered.**
   - `harness/policy.json` gives the lead a write scope: `docs/`, `PLAN.md`, `README.md`,
     `Makefile`, `.python-version`.
   - The lead found a gap in its own proposal. The guard matches scopes against `agent_type`, which
     the main session does not send, so the scope alone would not have bound it. Hari's change adds
     one line to `tools/hguard.py`: outside maintenance mode, a session without an agent name is
     treated as the lead.
   - Checks:
     - Hari's run: guard probes ("main session refused src/, allowed docs/"), then `make
       test-harness` (26 and 1 OK) before he signed.
     - A live probe from this session: a Write to `src/` was refused with the scope message. It is
       in a lead note.
   - Bypass mode: Hari's signed note says he runs the main session with permissions bypassed on
     purpose.
   - Still open: Bash writes are not scope-checked, for any agent. The guard was built that way, and
     it is the same for every scope.
3. **Q-016, answered: (a), for `./h` only.**
   - `h` now runs `uv run --no-project --python 3.12.13 python tools/harness.py`. Kit re-approved.
   - The hooks in `.claude/settings.json` (guard and harness hooks) stay on the system `python3`, on
     purpose. `uv` is only in `/opt/homebrew/bin` here. A hook started with a short PATH would not
     find it, and the guard would then fail open. `python3` also resolves from `/usr/bin`.
   - `START_HERE.md` now says what each part needs.
   - The harness tests passed on 3.9.10 (`make test-harness`) and on 3.12.13 (same files run with
     uv) in Hari's terminal before he signed.
   - Still open:
     - `make test-harness` (harness.mk) and the hooks still run on whatever `python3` is first on
       PATH.
     - On another machine, nothing records or refuses a different version there.
     - The harness is stdlib-only and tested on both versions, but the hooks' interpreter is not
       pinned.
   - run-operator's registered smoke run R-20261222-225055-3e4886 cloned from the GitHub URL at
     1b2c9ad, a descendant of 086fe21. The clone's `h` is pinned, `make check` exits 0, and the run
     record says python 3.12.13, not dirty.
   - That run also found a side effect of the pin, now Q-017. `uv run` activates the main
     checkout's `.venv` for the harness, and `./h run exec` passes `VIRTUAL_ENV` and the `.venv/bin`
     PATH entry on to every run. So that run is not a clean-environment test either: the clone's
     `./h` ran on the main `.venv`'s 3.12.13.
   - Fixed. Hari answered Q-017 and re-approved the kit: `h` now execs the interpreter that
     `uv python find --system 3.12.13` returns. Commit b4e1df6.
   - run-operator's second run, R-20261222-234634-ab3ed6, is a fresh clone of b4e1df6 from the
     GitHub URL. Inside the run there is no `VIRTUAL_ENV` and PATH is unchanged. The clone's `h`
     resolves to uv's managed CPython 3.12.13, not a venv, and `make check` exits 0. Run record:
     python 3.12.13, not dirty.
4. **Run-record `python` field.** Under the pin it records the `./h` interpreter, 3.12.13, which is
   also the project's interpreter. Hari's Q-016 answer leaves open, until before T3.x, whether it
   should record the command's own interpreter. The lead's commitment stands until then: run
   scripts print `sys.version` and `sys.executable`.
5. **D-0015 to D-0020.** Confirmed by Hari: Q-014 confirms D-0020, and Q-015(b) confirms D-0015 to
   D-0019.
6. **Publishing.** Q-015(a): the lead may push without asking each time.
   - The lead pushed 885e02b and 2dd2f45 on Hari's chat approval, before his signature. Q-015(a)
     names 885e02b. 086fe21 and 1b2c9ad were pushed after the signature.
   - gitleaks ran on each pushed range first: no leaks.
   - Q-015(c): Hari has the authority to leave the ComplyChip identifiers public.
7. **T0.1 passed round 2** (`docs/reviews/task-T0.1__integrity-auditor__r2.md`) and is closed.
8. **The auditor's T0.1 r2 major finding for this gate: who can sign as hari.**
   - The guard catches `--actor hari` only in command text, and the key can be read by every
     process of Hari's user. A script can therefore sign as hari, and C1 cannot tell who did.
   - Answered so far:
     - D-0022: the lead no longer writes files that run hari-signed commands. The Q-017 script edits
       and checks only, and prints the two commands for Hari to paste.
     - Q-018 (blocks T0.6) asks Hari to choose. (a) Accept the gap with controls: he types or
       pastes every hari command, and the auditor checks hari events against the transcripts at each
       gate. (b) A harness change, such as hari events signed with a passphrase-protected SSH key
       and verified against a public key in the repository. (c) Both, with (b) before G1.
   - D-0020's "reversible" is corrected in a lead note.
9. **Q-018 answered: (c).** Hari accepts the signature gap for now, with these controls:
   - He types or pastes every `--actor hari` command.
   - No agent writes a file that runs one (D-0022).
   - At each gate the auditor checks hari events against the transcripts.
   - Before G1 the harness changes so a hari signature needs a passphrase-protected SSH key. That is
     task T0.8, owned by Hari, gate G1, reviewed by you.
   - *Corrected after G0 round 2.* Since then Hari has signed four events, seq 136 to 139
     (23:44:42Z to 23:44:51Z):
     - seq 136: answer to Q-018
     - seq 137: kit approval for Q-017
     - seq 138: answer to Q-017
     - seq 139: answer to Q-018, the same text again
   - They match, one for one and in order, the four `!` commands that reached the lead's session
     later.
   - The lead's earlier wording here, and its notes seq 145, 150 and 151, counted those late
     deliveries as more signings. They were not. Its note seq 141 named where each came from
     without checking. The lead's correction note withdraws all of that.
10. **Guard limit seen in the second run.** The credential-dump rule (a bare `env`) does not look
    inside a quoted `bash -c` argument, so `env | grep -c '^VIRTUAL_ENV='` ran inside a registered
    run. Only a count was printed. Disclosed here because "guardrails proven" is this gate's claim.
    The guard is a speed bump by design, and the ledger and audits are the detection layer.
