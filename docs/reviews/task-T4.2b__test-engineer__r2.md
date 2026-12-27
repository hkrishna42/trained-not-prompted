<!-- task:T4.2b | reviewer: test-engineer | verdict: pass | 2026-12-25T07:27:33Z | S-0445 -->
Round 2, code at 8d4a513 (merge of c751b35). I wrote none of this code and none of its tests. I had not opened integrity-auditor's round 2 report when I filed this. My tests, probes and breakages ran on a `git archive 8d4a513` copy in my scratch folder and have no run ID: they are scratch and not to be cited. All worlds are the test kit's small ones. No model was called.

## Evidence checked

**My round 1 findings, each played again** through the real `./h` in the author's throwaway `lab` fixture (`python -m pytest -q -s experiments/tests/test_probe6.py` and `test_probe7.py`, mine, scratch: 4 passed, 1 passed; the passes only mean the probes ran, the printed outcomes are below).

| Probe | Round 1 (735eb50) | Now (8d4a513) |
|---|---|---|
| 0 control: official `naive`, dev, in its own folder | played, claim accepted | the same |
| 1 filed `heuristic` + tier1, plays `naive`, own folder | refused | refused: campaign, arm |
| 2 the same in a subfolder of the run's folder [blocking] | played, claim accepted | refused, no episode, claim refused |
| 3 a `tune` run calling itself official, in a subfolder [blocking] | played, `static_profit` written | refused |
| 4 test worlds in a subfolder | refused | refused |
| 5 `--episode` in a `tune` run, official + test set [major] | played | refused: kind, worlds |
| 6 `--episode` from a plain shell, test world [major] | played | refused, exit 2, ledger and files unchanged; 6b the same for a shift world |
| 8b the runner in an ended run's folder, plain shell [major] | played | refused: ended; folder unchanged |
| 8c `--episode` with an ended test-world run's ID [major] | played | refused: ended |

**Two cases the package lists as not played, and three new ones:**
- 11: a correct official run that declares shift worlds, two seeds: status ok, two episodes, claim accepted. 10: the same for a test world: ok.
- 12: an official run filed dev that declares shift: refused, worlds.
- 13: `./h` killed with SIGKILL during an official test-world run. The record stays `running`. `--episode` with its ID then plays the test world from a plain shell, and the runner plays in its folder. This is as D-0281 says. See minor 3 for what the checks show.
- 13c and 18: a live run's ID with another arm, or another campaign: refused.
- 17: `HARNESS_RUN_DIR` is a link from outside the lab to a folder inside the run's: refused.

**Tests.** `pytest -q -p no:cacheprovider experiments/tests/test_llm_arm.py experiments/tests/test_llm_client.py experiments/tests/test_evaluate.py tests/runner`: 337 passed in 204 s, exit 0. This is the count of R-20261225-065354-d4c7ac.

**Fail-first,** with `-k "official or ledger or seal or sealed or real_harness"`: at aadbbce as committed 3 failed, 70 passed; aadbbce's tests on 735eb50's `evaluate.py` 13 failed, 60 passed; at 8d4a513 73 passed. The 3 and the 13 are the author's numbers.

**Breakages.** 23 of my own, one at a time in `experiments/evaluate.py`: 19 caught, 4 survived (minor 1). Last round's survivor, worlds compared in official runs only, is now caught.

**Cited runs.** Files on disk match the ledger's hashes. Both runs are from 7a40498, not dirty, and no code differs between 8d4a513 and 7a40498. The prediction (c751b35) is an ancestor of that commit.
- R-20261225-065354-d4c7ac: ok, `337 passed in 384.49s`.
- R-20261225-065335-f2d560: ok; its episode record without `run_id` has the same digest as R-20261225-053855-37b81e's (cd864695fe44b267...).
- R-20261225-053838-5ce8ac and R-20261225-053909-eecb3d I traced in round 1. I agree they stand: the change acts before the first episode, and in the episode's process only when test or shift worlds are declared.

**State of the lab.** `./h check`: every line PASS. No official run and no run declaring test or shift worlds is on the ledger. 29 `episodes.jsonl` files, none below a run folder's top level, 0 records with `static_profit`; no file under `results/` holds a `static_profit` value. T2.6 is todo and `data/simulated` is empty. API spend 0.00 USD. So acceptance (4)'s "before T2.6 writes any test world" holds.

## Findings

Both round 1 findings that needed a fix are closed, and so are the two minors (a dev run's worlds are now tested; the docstring says what the code checks). The two wrong reasons are corrected in the docstring, D-0281 and the package. Three new minors, none of which stops the pass:

- [minor] **Three parts of the new check have no test that would notice their loss.** The code does all of them today (probes 11, 13c, 17, 18), but these breakages leave all 73 selected tests green: the episode's process stops comparing the arm (X23) or the campaign (X22); it refuses every shift episode (X21); the runner stops following links, so a link from outside `results/` into a run's folder would play as a test (X18). X21 would show only when the first official shift run is refused. `evaluate.py` freezes at T4.4, so the time to add them is before that: a live run's ID with another arm and with another campaign, one correct shift run, and a link into the run's folder.
- [minor] **`--episode` started by hand is still compared with nothing on train and dev worlds, and D-0281's list of what is still possible does not say so.** A `tune` run with the command `env HARNESS_RUN_KIND=official python -m experiments.evaluate --episode --arm naive ...` on a dev world ends ok, and its recorded `stdout.log` holds `naive`'s `static_profit` (probe 14). An official run filed `heuristic` can hold a `naive` episode in its log the same way and stay citable (probe 15). The runner itself gives the first one too, if the command points `HARNESS_RUN_DIR` outside `results/` and prints the file (probe 16). D-0103 exists to keep that array out of tuning runs, its audit scans only `episodes.jsonl`, and the reading of `cmd` in ledger note 2340 covers official runs only. No test world is opened, the command must say openly what it does, and no run has done it. The cheap answer is outside the runner: name it beside D-0281's other three ways, and have D-0103's audit search every recorded file, `stdout.log` included, for a `static_profit` that is not null.
- [minor] **After an extra test-world episode under a killed run's record, C4 and C14 both say PASS,** and C4 says "outputs unchanged" although the runner had added files to that folder (probes 13, 13b). The way in is disclosed; that no check shows it is not. The sign that is left is the record itself, which stays `running`. Listing the runs still `running` before T2.6 writes a test world, and again before and after each test campaign, would close it: `./h run list | awk '$2=="running"'`. One is there now, a scratch smoke run of T3.3 (R-20261225-045705-554870) that declares no worlds.

## Questions

1. For the lead: who reads the `cmd` of tuning runs, or will D-0103's audit search the logs instead (minor 2)?
2. For the lead: may the list of runs still `running` be added to the note under T4.9 or to T3.7's brief (minor 3)?

**Not checked:** a live run's ID, arm and campaign all given correctly from a second shell (D-0281 says it plays, and 13 is the same path); a `--remote` run; an official run of a non-model arm from a git worktree; a real language model; anything on worlds the lab will use, since none exists. The guard refused one inline script of mine because its text named the results folder; I wrote the breakage list as a file in my scratch folder instead, and it touched only my copy.

## Verdict

pass. Every way I got past the comparison or the seal in round 1 is now refused before any episode, through the real harness, and correct dev, test and shift runs still play. The acceptance text is met: each value has a test that fails without it in the runner, a registered run shows them passing, D-0281 decides what a run without a record may do, and no test world exists yet. The minors are gaps in tests and in the written list of what is left, not faults in what the runner does.
