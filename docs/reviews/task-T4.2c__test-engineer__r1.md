<!-- task:T4.2c | reviewer: test-engineer | verdict: pass | 2026-12-27T23:01:30Z | S-0445 -->
Round 1, code at eda322f. main's code today is the same, file for file. I wrote none of this code and none of its tests, and no other report on T4.2c was filed when I wrote this. My tests, probes and breakages ran in a scratch clone and have no run ID: they are scratch and not to be cited. All worlds are the test kit's small ones. No model was called.

## Evidence checked

**The acceptance, item by item**

| Item | What I found |
|---|---|
| (1) the results folder of the lab whose ledger is read | The case "in a results folder that is not the lab's", for `llm-A` and `naive`: red on the runner before the change, green now. integrity-auditor's case, found by reading, is now also played (table below). |
| (2) X18, X21, X22, X23 | I made the four breakages again on this code. Each turns at least one test red. |
| (3) the list | D-0303 point (i) and the runner's docstring both name `--episode` started by hand on train and dev worlds. |
| (4) a registered run, before the freeze | R-20261227-220930-a6f038: exit 0, 348 passed. T4.4 is todo, and the only freeze is the protocol's. |

**The two runs.** The files on disk match the ledger's hashes, and neither run is dirty. eda322f and 3739f39 hold the same code, and the prediction (22d43a1) is an ancestor of eda322f. The record of R-20261227-221708-5de828 without `run_id` has the digest of R-20261225-065335-f2d560's, cd864695fe44b267...

**Tests.** `pytest -q -p no:cacheprovider` on the four files, as three processes: `test_llm_arm.py` 132 passed, `test_llm_client.py` with `tests/runner` 191 passed, `test_evaluate.py` 25 passed: 348. `test_llm_arm.py` also gives 132 passed on a file system where letter case counts (a disk image, with every throwaway lab on it). That settles part of the package's weakness 6 for this file; Linux itself I did not try.

**Fail-first.** Tests and runner of c582f7f: 5 failed, 124 passed. Of 302ea19: 1 failed, 131 passed. The final tests on b509166's runner: 7 failed, 125 passed. These are the author's numbers.

**Breakages.** 42 of my own, one at a time: the four of item (2), 18 on the changed lines (Y1 to Y18; most are in the lines that weakness 1 of the package asks to look at first) and 20 on the rest of the comparison. 41 are caught. Y17 survives all 348 tests (minor 1).

**Probes through the real `./h`,** in throwaway labs, on the runner before the change (b509166) and on this one:

| Case | Before | Now |
|---|---|---|
| A live official run calls the runner a second time, in `<elsewhere>/results/<its run ID>`, on a dev world and on a test world | the second call played, both times | the second call is refused, the first stands |
| The run's own folder is replaced by a link to a place outside (note 2837); filed `heuristic`, plays `naive` | played, claim accepted | refused |
| The lab's results folder is a link; filed `heuristic`, plays `naive` | played, claim accepted | refused: arm |
| The same lab, in a folder inside the run's | played, claim accepted | refused |
| The same lab, a correct run | ok, claim accepted | ok, claim accepted |

With HARNESS_HOME unset, so that the harness and the runner both find the lab through git, which the new tests do not do (their fixture sets HARNESS_HOME):
- From a real git worktree a correct dev run plays. A wrong arm and a folder inside the run's are refused. An official `llm-A` run, with the scripted double in the live sender's place, is refused there ("main checkout") and plays from the main checkout. An official `naive` run from the worktree plays, which T3.7 is to settle.
- In a lab that lies below a folder called results, a correct run plays, and a wrong arm and a folder inside the run's are refused.
- Through a link to the lab, as the old Desktop path is now, a correct run plays.
- A clone's runner, called in a run of the lab, is refused. So is run B when it points its folder at run A's by a link named after B.
- A mock run of `llm_smoke`, 180 days, ends ok.

**D-0303's list, as far as I played it.** (i) A tuning run that calls itself official gets `static_profit` in its `stdout.log`. (ii) An extra test-world episode plays from a live official run's own command and from a shell beside it, and C4 and C14 say PASS; with another arm or campaign it is refused. I had left this unchecked in T4.2b r2. (iii) Files played outside and copied in: run ok, claim accepted. (iv) `GIT_DIR` moves `./h` and the runner to another ledger together. **`GIT_COMMON_DIR` does so too**, which ledger note 2909 says nobody had tried; `GIT_WORK_TREE` does not.

**Cost.** `lab_root()` takes 0.04 s.

**State of the lab.** `./h check`: 16 lines, all PASS. No run is official or declares test or shift worlds. Of 31 `episodes.jsonl` files none lies below a run folder's top level and none holds a `static_profit`. API spend 0.00 USD. In the probe of a correct official `llm-A` run C4 said FAIL, "no logged API calls"; that is the harness fault that is with Hari as Q-029, not this change.

## Findings

Both of my T4.2b findings that this task names are closed, and so is integrity-auditor's. Two new minors. Neither stops the pass.

- [minor] **No test would notice if the record were looked up under the name of a link instead of the folder it leads to (Y17).** With `ledger_record(run_dir.name)` in place of `ledger_record(place.name)`, all 348 tests stay green, and a run could write into another run's own folder through a link that carries its own name. The code does this right today (the probe of runs A and B). One more case in `DIFFER` closes it. I tried it on scratch copies: green on this runner, red on Y17 for both arms.

  `"in another run's own folder, by a link of this run's name": ({"rd": "links/R-t", "after": lambda lab: moved(lab.parent / "links/R-t", lab / "results/R-a")}, "run_id None, not R-t"),`

- [minor] **A folder can have a second name that is no link, and the runner then takes a folder inside a run's own for a test's.** On this Mac three such names work: the results folder spelled with a long s (U+017F), which the disk treats as an s and `.lower()` does not; `/.vol/<device>/<inode>`; and, only where results is a link to a folder of another name, that folder's name in other letters. An official run filed `heuristic` that made a folder inside its own and pointed HARNESS_RUN_DIR at it by such a name played `naive` there, ended ok, and a claim on it was accepted. In a tuning run it left `static_profit` in a recorded file. D-0303's second point and the docstring say that such a folder is refused.

  Why only minor: the runner before this change did the same, and I missed it in T4.2b. Nobody writes such a path by accident. Test and shift worlds stay refused. It gives nothing that copying files in afterwards does not give already (D-0303 iii). The same two readings would find it: the `cmd` of official runs (note 2340), since the command must set HARNESS_RUN_DIR, and the search of every recorded file for `static_profit` (note 2369). No recorded command does it. Either a ledger note adds it to point (iii), or the runner asks the system for the folder's path: `os.getcwd()` from inside the folder gave the plain path for each of these names that I tried it on (the first two, RESULTS, and `/System/Volumes/Data/...`).

## Questions

1. For the author: can both go in with the next change to `evaluate.py` or its tests? Note 2374 lists changes that still come before T4.4 freezes the file, so neither needs a merge of its own.
2. For the lead: may `GIT_COMMON_DIR` now stand in Q-035 as tried, beside `GIT_DIR`?

**Not checked:** Linux; a `--remote` run on another machine; a real language model; the lead's run of all 1,124 tests; the merge with T3.1's branch; anything on worlds the lab will use, since none exists.

## Verdict

pass. The four parts of the acceptance are met. A run's own folder is now the one in the lab whose ledger is read, with links followed on both sides, and every way in that T4.2b's second round named is refused or on the list. Correct runs still play from the main checkout, from a worktree, through a link to the lab and with the results folder itself a link. The two minors are a missing test for code that is right, and one odd way in that opens nothing the list does not already concede.
