<!-- task:T2.9b | reviewer: prof-rl | verdict: pass | 2026-12-28T01:18:43Z | S-0445 -->
## Evidence checked
- Read: the round 2 section of `docs/review_packages/T2.9b.md`; `docs/review_responses/T2.9b-round1.md` to the end of "What was checked"; in the draft (last changed in 44ddd34, `git diff --stat 44ddd34 HEAD` on it is empty) the item table, the reasons under X1 and X4, "Open points for round 2", "What is mine", "If an item is refused"; D-0318, D-0321; events 3052 and 3054.
- Compared: the whole diff of `t29b-amended-1/` against `t29b-amended-2/`, both documents. In place in the new pair: protocol 9.4 from "Other arms" on, and 7.1 from the uniqueness key to the declared world family; env_spec 14.5 (diff) and 16 item 24.
- My 13 findings of round 1, each against the block that answers it: X1.2, X1.4, X1.9, X1.11, X1.12, X2.2, X2.3, X2.4, X3.6, X3.14, X3.21, X4.2, X4.4, X4.7 and the lean of X4 in the item table and under "Effect".
- Names for the static check: `grep -w` for `os`, `posix`, `_posixsubprocess`, `pty`, `asyncio`, `concurrent`, `ProcessPoolExecutor`, `psutil`, `importlib`, `__import__` over `experiments/arms/` and `experiments/ppo/train.py` on this checkout: no hit. For most of the same names in the ten arm files and `train.py` at c065f84 (T3.1's branch): no hit. For `experiments/refdp.py` and `refmip.py`, which the reference arms load: no hit. I did not search `experiments/refmodel.py`.
- `./h check | grep -v PASS`: empty. `./h run list --kind official`: empty. `git diff --stat prereg-v1 HEAD` on both frozen documents: empty.
- I have worked out no world key, no hash and no draw of a real store, and read no M5 value and no score of any arm on a study world. I have not opened the other reviewers' reports on T2.9b. The author's answer file summarises their round 1 findings, and I read that.
- Not checked: the block script and the sha256 values (the lead's checks). J3 to J5, J8, N4 and N5 are for the reviewers named there; I read them for contradictions with my own points only.
- The package asks that no pass be held for "a small slip that hangs on nothing". That is a wish about the verdict. It did not decide mine: the three points marked major below do hang on something, and I say under Verdict why they do not stop a pass.

## Findings
**Round 1.** All 13 are settled as I meant them. The author's additions to my words are right: the pointer to 4.3 and 4.6, "after the 60 seconds", "however long it took", and "The runner sets these arms no time limit". J6, J7 and J9 are right. D-0318's eight readings are the ones I would have given.

- [major] **X1.13: refuse `os` whole, and the other doors with it.** The list as it stands is the weakest of the three choices. `f = os`, `getattr(os, "fork")` and `import os, sys` followed by an alias get round it. `os.exec*` also needs a match on the beginning of a name, while 14.5 and the test in 16 item 24 say that a longer identifier is not a match. `os` as a whole word follows today's rule, needs no special case, and catches `np.os` and `pathlib.os` too. No arm of ours is touched (above). Words, in place of the bullet:
  "**Other processes** (D-0321). Beside `ctypes`, the list also holds the modules and names through which Python code can start or read one: `os`, `posix`, `pty`, `subprocess`, `_posixsubprocess`, `multiprocessing`, `ProcessPoolExecutor`, `asyncio`, `psutil`, `importlib` and `__import__`, each matched as a whole word like every other name. No arm needs them: the runner makes a language-model arm's calls and hands every arm its files. The list does not claim to be complete."
  - X1.6 and the changelog rows need no change. D-0321 needs a successor, since it chose (c).
  - Test arms that use a refused name are played with the check off, so that X1's own tests still show what the process keeps back.
  - Direction: none.

- [major] **X1.9: how the runner knows that it plays a retry. Yes, from the ledger; that is meant, and the text should say it.** The command must not differ (7.1, stop 9), and the note must be on file before the start, so the ledger is the right source. The words "in the retry as well" also leave open what holds if the first attempt was lost for another reason, say a lost machine. I want one reading: in a retry, whatever the first cause was, the episode is scored and not lost. Words, in place of "If the system ends it in the retry as well, that is the policy's own doing: the retry goes on under the rule above and its episode is scored.":
  "If the system ends it in a retry, whatever ended the first attempt, that counts as the policy's own doing: the retry goes on under the rule above and its episode is scored. The runner learns from the ledger that it plays a retry: a RETRY 10.4 note (7.1), filed before the run began, names this arm and this episode. It writes the note's sequence number into `result.json`, or null."
  - A rerun in 10.8's clone finds the same note in the clone's ledger, so it plays by the same rule.
  - Left over, and accepted: after a restart under 10.6 an old note could be taken for a new one. The episode is then scored where it could have been retried.
  - Direction: against `pac` only where the system ends its process twice, or once after another failure.

- [major] **X3.7, "Size", J1: one way out is not covered.** If the repeated probe also finds more than 0.025, Hari decides "whether the store keeps the end value it has today", and S15 binds the results "if it does, or if he declines the change". If he takes the changed end value although its own probe failed, nothing binds them, and yet the end-game is as large as in the case that is covered. Words: "If it does, or if he declines the change," becomes "If it does, if he declines the change, or if the store takes the changed end value although the repeated probe found more than 0.025 with it,". And "The decision that keeps the store gives the words for this" becomes "That decision gives the words for this".
  - prof-stats and the integrity-auditor check J1, and Hari approves it. If they have other words for the same gap, theirs hold.
  - Direction: it can only qualify claims on H1 and H2, ours included.

- [minor] X1.2: the text now promises that the parent's command line shows none of the forbidden things, and the record of the process does not hold it, so no audit of a real run can show it. "the arm process's command line" becomes "the command lines of the arm's process and of its parent".

**Answers to the questions**
- Are my findings settled: yes, all 13.
- `os` whole, the list as it is, or more names: `os` whole and more names, in the words above.
- Is it meant that the runner learns only from the ledger that it plays a retry: yes, in the words above.
- The open points for round 2 with my name: D-0318's readings, yes. The limit in X1.2, yes; it is honest, and I would not say more. The two additions on causes, yes. X1.12, yes. The pointer for the checkpoint, yes.

## Questions
1. Do the changes named as major go in as worded? A ledger note by the lead with the new sha256 of both documents, saying for each of the three "as given" or what was changed and why, is enough for me. I need no third round unless the sense of one of them changes.

## Verdict
pass. The blocking finding of round 1 is gone: a trained arm has its checkpoint, chosen and recorded by the runner. A stall costs `pac` two days and not an episode, a policy cannot drop out of the analysis by using up the memory twice, and the model in the loop is told the rules it is judged by. X4's lean names C3.2, and the paper prints both figures of every refused attempt. I would put my name to this text as it stands, for these reasons. The list in X1.13 is a second line, the text says so, and the integrity-auditor reads each arm's source. The retry rule can be followed from the ledger even without my sentence. The gap in J1 opens only after two failed probes, in a decision that Hari takes with the board. I ask for all three changes all the same, because each closes a second reading before any code or figure depends on it.
