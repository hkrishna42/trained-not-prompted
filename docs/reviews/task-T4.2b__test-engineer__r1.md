<!-- task:T4.2b | reviewer: test-engineer | verdict: revise | 2026-12-25T06:01:40Z | S-0445 -->
## Evidence checked

First round. I wrote none of this change or its tests; one point of the task comes from my T4.2a r2. Everything marked *scratch* ran on `git archive 735eb50` in my scratch folder, has no run ID and must not be cited. All worlds in my probes are the test kit's small ones under a family name; none describes a store. No model was called, no `--remote` run was made, and nothing in the repository was edited. integrity-auditor's report on this task was filed before mine. I saw its file name and did not open it.

**The four cited runs** (`./h run show`, stdout.log, episodes.jsonl, jq)
- All at 320a248, dirty false, by run-operator. `git diff --stat 735eb50 HEAD` over experiments, src, prompts, configs, tests and tools is empty.
- R-20261225-053920-15c9b3: 320 passed. My own run of the same four targets (*scratch*): 320 passed in 200 s.
- R-20261225-053838-5ce8ac: call log and episode record have the same digests as R-20261225-015449-d1e6f8's without times and run ID (f5c1c3d762b3516d...).
- R-20261225-053855-37b81e: one record; arm naive, campaign t42b-check, declared_worlds dev, static_profit null, 180 days.
- R-20261225-053909-eecb3d: failed, exit 2, "the ledger has kind dev, not official; the ledger has worlds dev, not test"; the folder holds stdout.log only.
- `./h check`: every line PASS. API spend 0.00 USD. No freeze is in force, `data/simulated` is empty and T2.6 is todo, so the order in (4) holds so far.

**Fail-first** (*scratch*). The selected tests at 0bf8249: 18 failed, 38 passed, as the expected-outcome file says.

**Breakages** (*scratch*; 17, one at a time): 16 caught. Caught: each of the six compared values dropped, the comparison limited to model arms, each clause of the rule for runs without a record dropped, shift worlds let through, `storegym` checked in only one of the two processes, a left-over file not seen, one difference let through, and a campaign compared only when the ledger has one. One survived (minor 1).

**Probes through the real `./h`** (*scratch*; the author's throwaway lab)

| Probe | Outcome |
|---|---|
| 0. Control: official `naive`, filed as it plays | ok, claim accepted |
| 1. Filed as official `heuristic`, campaign tier1; the command plays `naive` with no campaign | refused, 0 episodes |
| 2. The same command, with `HARNESS_RUN_DIR` set to a subfolder of the run's own folder | **played; run ok; C4 and C14 PASS; claim accepted** |
| 3. A `tune` run whose command sets `HARNESS_RUN_KIND=official`, in such a subfolder | **played; `static_profit` written in the tuning run's folder** |
| 4. `HARNESS_WORLDS=test` in such a subfolder | refused |
| 5. `evaluate.py --episode` inside a `tune` run, with kind official and worlds test set | **test-family world played; C14 PASS**; the ledger's `cmd` shows it |
| 6. The same from a plain shell, with no run at all | **test-family world played, summary printed; the ledger is unchanged** |
| 7. HARNESS_ variables that the runner leaves in the episode's process | `HARNESS_RUN_ID`, `_RUN_KIND` and `_WORLDS` are there; only `_RUN_DIR` is removed |
| 8. From a plain shell, the record of an official test-world run that had already failed | **test-family world played into that run's folder; no new ledger event** |

In the version of probe 8 with dev worlds I also ran `./h check`: C4 still said "outputs unchanged", although three outputs had been added to the ended run's folder.

**Read:** the diff of `evaluate.py` and `test_llm_arm.py` since 81b2bfe, D-0277, D-0110, the expected-outcome file, integrity-auditor's T4.2a r3 findings, protocol 4.1's seal controls, `_seal` in `src/storegym/world.py`, the run bookkeeping and C4 in `tools/harness.py`, `tools/hguard.py`'s HARNESS_ rule, and the ledger notes and question on this task.

**Acceptance, point by point**
1. Met for a run that writes to its own folder: every listed value is compared for every arm, with one refusal per value for `llm-A` and for `naive`, the auditor's case through the real `./h`, and a registered run. A subfolder of that folder escapes all of it (blocking finding).
2. **Not met.** The rule is recorded in D-0277 and `tests/runner` passes, but `evaluate.py` can still give a citable result without a record (probe 2) and open the test-world seal without one (probe 6).
3. Met. Probe R of my T4.2a r2 is a test, both processes are checked, and the left-over file is tested. Removing any of the three turns a test red.
4. Holds so far, as above.

**Not checked:** a real test world (none exists); arms other than `naive` and `llm-A` in the refusals, which share the same lines; a run started through `uv run`; the full test suite; the `--remote` case beyond the author's own test.

## Findings

- [blocking] **A run that writes to a subfolder of its own folder skips every comparison, and its result can be cited.** The runner looks up the record by the name of the folder, and takes a folder without a record for a test unless its direct parent is called `results`. `results/R-.../part` has no record and its parent is `R-...`, so it plays as a test.
  - In probe 2 the ledger says official, `heuristic`, campaign tier1. The folder holds an episode of `naive` without a campaign. The run is ok, the harness hashed the file as that run's output, and a claim on an analysis of it was accepted. In the run's own folder the same command is refused (probe 1).
  - D-0277 says that nothing played without a record "can be cited, since no ledger run has that folder". Weakness 5 says it "leaves nothing to cite". Both are wrong for this case, and acceptance (2) asks for exactly this.
  - It does not need intent. The runner takes one arm and refuses an existing `episodes.jsonl`, so a brief that plays two arms in one registered run would naturally give each a subfolder. Other programs here already write subfolders in their runs (for example R-20261224-225749-a261a8).
  - Probe 3 breaks D-0103 inside a tuning run's folder. A scan of `results/*/episodes.jsonl`, which is how I have run D-0103's check, does not look there.
  - What would resolve it: no folder anywhere below `results/` plays as a test, or it is compared with the record of the run it lies in, with probe 2 as a test through the real `./h`.

- [major] **Outside a live run, `evaluate.py` still opens the test-world seal, and nothing records it.** Weakness 1 discloses `--episode`, but gives two reasons that do not hold.
  - "Only the ledger's `cmd` shows it": from a plain shell there is no `cmd`. Probe 6 played a test-family world and printed its result, and the ledger did not change. Protocol 4.1, control 1, requires that a scratch run outside `./h run exec` cannot load a test world. Q-035's proposed check in `./h run exec` would not see this either.
  - "It has no run folder to look up, so it cannot make this check": it has `HARNESS_RUN_ID` (probe 7), which is what `./h run show` takes. One such call took 0.09 s here.
  - The full runner has a second route. It does not look at whether the run is still running, so the record of an ended run lets it play again from a plain shell (probe 8). Every official test-world run that fails before its first episode, a refused one included, leaves such a record.
  - I rank this major and not blocking because both routes take variables set by hand, and because a one-line script that imports `storegym` can do the same whatever `evaluate.py` does. But (2) names `evaluate.py`, and here the check is available.
  - What would resolve it: before a test or shift world is loaded, the episode's process confirms that the ledger has a run of that ID that is still running, is official and declares those worlds, with probes 6 and 8 as tests. Or a recorded decision that this part of (2) is given up, with the two reasons corrected, and a control that would notice a look from a plain shell.

- [minor] The worlds comparison is tested only in runs that call themselves official. A breakage that drops it for every other kind passes the tests. The code is right; a dev run filed `--worlds train` that declares dev would be one more case.
- [minor] The runner's docstring says a run without a record plays only "in a folder that is not in results/". The code checks the direct parent only. The text should follow whatever settles the blocking finding.

## Questions

1. Is there a planned run that plays several arms, or several parts, through `evaluate.py` in one registered run? If so, how are its outputs meant to be laid out?
2. If the seal check in the episode's process is not wanted, what would notice a test world opened from a plain shell?

## Verdict

revise. Inside a run's own folder the change does what the task asks. The comparisons are complete, the tests failed first, 16 of my 17 breakages are caught, and (3) is closed.

Acceptance (2) is not met. I would pass when a subfolder of a run can no longer play uncompared, shown by a test, and when the major is either closed with tests or settled by a recorded decision whose reasons hold. Both should come before T2.6 writes a test world, as (4) requires.
