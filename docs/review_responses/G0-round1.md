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
