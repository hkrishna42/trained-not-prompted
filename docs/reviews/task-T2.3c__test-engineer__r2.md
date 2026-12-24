<!-- task:T2.3c | reviewer: test-engineer | verdict: pass | 2026-12-24T06:10:23Z | S-0001 -->
## Evidence checked

Round 2, the cited-runs check I asked for in r1. Everything below is read-only: `./h` read commands, git, hashes of run files and the uv cache. I made no new runs in this round and edited nothing outside my scratchpad. The one script, scratchpad/r2/cachecmp.py, compares cached storegym builds with git trees.

- **The run commits are main after the merge.**
  - 3d2c44f is the merge of d19d7a7 into 080b300 (`git log --format='%H %P'`), committed at 05:49:34Z. Run A started at 05:49:53Z.
  - c4ea725, main at r1, is an ancestor of 080b300.
  - 248bffb is on main's first-parent line after the merge. `git log --first-parent 3d2c44f~1..248bffb` gives 3d2c44f, c9b4213, 3e82a34 and 248bffb.
- **Trees** (`git rev-parse <c>:<path>`, under bash).
  - src is 35fb7b19 at d19d7a7, 3d2c44f and 248bffb. That is the tree r1 passed.
  - pyproject.toml a840d172, uv.lock 27a29b46 and Makefile 004e55c8 are the same at c621450, d19d7a7, 3d2c44f and 248bffb.
  - tests is 51dac318 at 3d2c44f and 248bffb. `git diff --name-status 925b78b 3d2c44f:tests` lists only `A sim/breaks_t23d.py` and `A sim/test_s8_regime.py`. `--numstat` gives 99/0 and 75/0: 174 insertions, 0 deletions. So every T2.2 and T2.3b test file, conftest.py and simkit.py keep their 925b78b blobs.
  - `git diff --stat 53422582 3d2c44f^{tree}`, excluding docs, harness and results, is empty. The merge therefore equals the tree I predicted in r1, on which R-20261224-054249-637e18 gave 305 passed.
  - Between 3d2c44f and 248bffb, nothing outside docs/, harness/ and results/ changes.
- **Run records** (`./h run show`). All four are by run-operator, task T2.3c, kind smoke, dirty false. Each command is `uv run --locked --no-editable pytest -q -p no:cacheprovider` plus:
  - A, R-20261224-054953-a90a55: at 3d2c44f, the three T2.3b files. Exit 0.
  - B, R-20261224-055015-f67f2d: at 3d2c44f, `tests/sim --ignore=tests/sim/test_text_wrapper.py`. Exit 1.
  - C, R-20261224-055131-252b80: at 3d2c44f, under `env HYPOTHESIS_PROFILE=deep`, the same suite. Exit 0.
  - D, R-20261224-055755-d98cb7: at 248bffb, B's command. Exit 0.
  - The stdout.log sha256 values match their records: b1709605, bc4d1c2a, 7e9e11c1 and 24cb5589. `./h check` is PASS on C0 to C15.
- **The counts were fixed before the runs.** Ledger seq 970 (lead, 05:46:55Z) fixes A at 56, B at 305 and C at 305, each with 0 failed. That is three minutes before run A.
- **The counts in the logs.** I counted the progress characters and read the summary lines.
  - A: 56 '.'; "56 passed".
  - C: 305 '.'; "305 passed in 148.34s".
  - D: 305 '.'; "305 passed in 81.08s".
  - None of the three logs has an s, x, X, E or F character, or any skipped, xfailed, xpassed, error or warnings count.
  - The deep profile shows in the run time: 148 s against 81 s. In r1 it was 154 s against 86 s.
  - 305 = 302 + 3, because test_s8_regime.py has three unparametrized test functions (grep).
- **Which code the runs imported.**
  - pytest has no `pythonpath` option. In tests/sim, only the uncollected breaks drivers set PYTHONPATH (`git grep` at 3d2c44f). So storegym came from the non-editable build.
  - I compared every cached storegym build in ~/.cache/uv/archive-v0 with the git trees. The builds made at 05:49:53Z (A's start), 05:50:15Z (B's start) and 05:57:55Z (D's start) hold the 7 files of 3d2c44f:src/storegym, byte for byte.
  - Run C's log has no "Building" line. Its cache keys (pyproject.toml, uv.lock, `src/**/*.py` and the git commit) let it reuse the 3d2c44f build.
  - No storegym build of any tree was made between 05:50:15Z and 05:57:55Z. So C installed A's or B's build, and both are 35fb7b19.
- **Run B and D-0182.**
  - B's log gives 42 failed, 263 passed. I split the FAILURES section into its 42 blocks, and each matched a FAILED line. Each block contains `No module named 'storegym'` or `'storegym.world'` together with a subprocess, returncode or stderr trace. 40 failures are in test_seal.py, 1 in test_loader.py and 1 in test_shock_tail.py.
  - D-0182's falsifier ("fails on any case that is not an import of storegym in a child process") does not fire.
  - The uv cache holds an editable build for /Users/hari/Desktop/retail-sim/src made at 05:50:30Z (entry RLl0JrGsJ7-LeJTw). That is during run B, at the second D-0182 gives for the flip. So the flip came from a uv command in the main checkout without --no-editable. That is exactly what D-0182's control targets, and the code did not change.
  - D-0182 was filed at 05:55:26Z, before D started at 05:57:55Z. There was one rerun, and B stays on record as failed.
- **No unreported attempts.** These are every registered run with task T2.3c:
  - my six r1 scratch runs, all disclosed in r1;
  - run-operator's four, A to D.
  - The three runs at 05:49, just before A (dbda3d, ebd6e7 and 7cb16d), are mine, for T2.7. They ran in a scratch clone with its own .venv.
- **The submission's other statements check out**, except the second minor below. These are: src 35fb7b19 at all three commits; the counts; B's 42/263 split with 41 plus 1 import errors; equal src, tests/sim, uv.lock and pyproject.toml at 248bffb and 3d2c44f; 174 insertions and 0 deletions; and seq 970 written before 05:49:53Z.

## Findings

- [minor] D-0182 says the rerun is "same command and commit". D ran at 248bffb, not 3d2c44f. The submission says so, and the code trees are identical (above), so the evidence stands. A ledger note against D-0182 would make the decision's record match the run.
- [minor] The submission says that between 3d2c44f and 248bffb "only docs and the ledger differ". harness/status.html and six results/ folders also differ: runs A, B and C, and my three T2.7 runs. No code, test or lock file differs, so nothing else changes.
- r1 major 1 (cited runs from main) is resolved by runs A, C and D, and r1 major 2 (the stale 302) by seq 970. My r1 minor on the breaks driver is still my follow-up, under T2.3a.

## Questions

1. Who ran the editable uv build in the main checkout at 05:50:30Z? D-0182's control lives only in agent briefs. If the flip recurs, the uv cache entry gives the exact second. Should the lead ask Hari whether the guard should refuse `uv run` and `uv sync` in the main checkout without --no-editable? That would be a harness change.
2. ~/Desktop carries the xattr com.apple.file-provider-domain-id (iCloud Desktop sync). The hidden `trained_not_prompted 2.pth` in the main .venv has mtime 05:09:31Z, the same second as an editable build in the cache (2tfnf8GBs-YYP2q1). Is it known and intended that the repository lives in a synced folder? It is a candidate cause for D-0147's hidden flags and for the " 2" copy. This is not for T2.3c.

## Verdict

pass. The cited runs are from main after the merge: A and C at 3d2c44f and D at 248bffb. All three carry src 35fb7b19, the tree r1 passed, with pyproject.toml, uv.lock and the T2.2 and T2.3b test files unchanged. The cached builds show that every run imported exactly that src. They give the counts fixed in advance: 56, 305 and 305, with no failure, skip or xfail. Failed run B stays on record. Its 42 failures are all child-process storegym import errors, caused by an editable uv build at 05:50:30Z, and it was rerun once under D-0182. Every clause of the acceptance text is met. T2.3c may be marked done.
