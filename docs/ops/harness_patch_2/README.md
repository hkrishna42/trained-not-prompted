# The second harness patch: a finished official run can stand after a change that Hari has signed (T0.11)

Prepared by sim-engineer on 29 December 2026 under D-0593 and D-0603, on a copy outside any checkout, against main at
f00a42f36d300072c8cd948dd77af4c76cd8b57d. No protected file in a checkout was changed. **Hari alone decides on it**, and it has a date: before
the first official run on any test or shift world (protocol 4.5). If he declines, D-0593 (c) holds.

- `harness.patch` changes five files: `tools/harness.py`, `harness/policy.json`, `tests/harness/test_harness.py`, and a sentence each in
  `docs/INTEGRITY.md` and `CLAUDE.md`. No new dependency. Its sha256 is in the lead's message, the signed words and the reviewers' reports.
- `signed_words_draft.txt` is a **draft** of what Hari would sign.

## What it does

Today an official run is stale once a freeze that its arm uses has changed. For an arm that calls a model, or plays a file that a model wrote,
"make it again" is a second draw. With the patch such a run can stand, by one new command:

```
./h run stand                                            # which runs wait, what changed, what is missing. Records nothing
./h run stand --decision D-xxxx                          # what is still against it. Records nothing
./h run stand --decision D-xxxx --actor hari             # the same checks, then Hari's passphrase
              [--stale R-..,R-..]                        # those that the change alters: they are made again and never stand later
              [--own FILE,FILE]                          # the arm's own files, only if a changed file is on no list (point 3)
```

The order: the decision that lifts the freeze; the change; the commit; the new freeze; the decision that names the runs and the trees; the three
reviews; Hari; only then a new run of the arm.

The tests are in `tests/harness/test_harness.py`. Each was red on the harness of today.

| Point of event 5288 | What the harness does | Test `test_...` |
|---|---|---|
| 1. An event of its own, signed by Hari, for one pair of trees | The event `run_stand` holds the decision, each freeze with its old and its new tree, the files that differ, and the runs. Only a line with Hari's valid signature over its own content counts. After the next change of the freeze the run is stale again. If several freezes have changed, one event holds a pair for each | `s1_a_run_stands_only_by_haris_event_and_only_for_its_pair_of_trees`, `s1_every_freeze_that_has_changed_needs_its_pair` |
| 2. The harness works out the runs | All stale official runs of the arms `llm-`, `sft-` and `pac-`, broken-off ones included, on every family of worlds. The decision has to name each of them and no other official run. A run without an end has to be closed first | `s2_the_harness_works_out_the_runs_and_refuses_another_list`, `s2_a_run_without_an_end_is_closed_first` |
| 3. The files come from git | It looks for the commit whose files give the old tree, and the one for the new tree, compares them and shows what differs. What may differ stands in the policy file, below | `s3_the_files_come_from_git_...`, `s3_the_labs_code_around_a_model_may_differ`, `s3_a_file_on_no_list_...`, `s3_what_git_does_not_hold_cannot_be_compared` |
| 4. Reviews first, new runs after | The last verdict of prof-stats, prof-rl and the integrity-auditor on the decision's task is a pass, filed after the decision, and names it. No official run of the same arm has started under another version. If a run made elsewhere turns up that started before the event, the arm's runs are stale again | `s4_three_reviews_...`, `s4_no_new_run_...`, `s4_a_new_run_that_was_made_elsewhere_...` |
| 5. Hashes; a broken-off run backs nothing | Every file of every such run is hashed again before the signature; one that is missing, changed or added stops it. Afterwards C4 watches them as before. A run that did not end ok is not stale, so it can go on, and no claim can rest on it | `s5_every_file_has_its_hash_and_a_broken_run_backs_no_claim` |
| 6. One function | `stale_runs(S)` answers for C4 and C7. The runner and the counting code can ask it, see below | `s6_one_function_says_what_is_stale` |
| 7. `./h check` names them | A warning in C4 for each decision and freeze, with every run by its ID and "(failed)" where it did not end ok, for as long as they stand | `s7_the_check_names_every_run_that_stands` |

### A waiver holds for the hash that the file had (events 5357 and 5358)

A waiver keeps the words of a finding. The words "changed after the run" had no hash, so a later change of the same file was covered too. Now the
finding ends in ", sha256 now <hash>", and a further change is a new finding, which fails C4. Test: `w_a_waiver_of_a_changed_file_holds_for_the_hash_that_it_had`.

**The waiver of event 5357 has no hash among those words.** Old events keep their meaning, so the patched check still takes it, whatever the file holds, and
shows it as a warning as today. Until it is renewed the integrity-auditor goes on comparing `stdout.log` of R-20261229-164936-2c9e2d by hand with sha256
13f3987af386725e0711d86fdda0682c3a15c25c120ee380b79b89689a4fbb17. He renews it after the signature: he compares once more and gives the same `./h waive --finding
R-20261229-164936-2c9e2d --reason "..."` again. The command prints the hash that it covers. The last waiver of a run counts, so from then on it holds for that hash alone.

### Which files may differ (policy file, `stand`)

This follows the final wording of A7 and A11 (page at 7b9b3f598cfe3a13900bad15ccd710da2c1d8f3f; D-0594), which Hari has **not signed yet**.

- **May differ, the lab's own:** the protocol, `docs/env_spec.md`, `experiments/__init__.py`, `experiments/evaluate.py`, `experiments/llm_client.py`,
  `experiments/arms/llm.py`, `src/storegym/text.py`. The last two are the lab's by the new wording alone. If Hari does not take it, these two
  entries go, and with them their half of one test.
- **May differ only if the decision names protocol 4.5:** the code of `naive`, `oracle`, `oracle-list` and `hindsight` (eight files).
- **Never:** what lies under `prompts/`, `configs/`, `agents/` and `checkpoints/` (the arm's own), `src/` (the simulator, `text.py` apart), `worlds/` and
  `results/` (a world and its parameters).
- **On no list:** refused, unless the file is in an arm's freeze, the decision names it, and Hari names the arm's own files with `--own`. The
  harness then checks that these are in the freeze and the same in both trees.

A change of a reference arm's own freeze alone (`arm:oracle`) makes no run of a model stale, today as after the patch. Then 4.5 needs no event.

## How it was tested

- 16 new self-tests, 97 in all. 43 planted faults (one condition broken at a time, in code or policy file): each turned a test red that names the
  point. The first 41 were run before a helper in the tests was renamed and the lines on waivers came in; they were not run again after that.
- `./h check` in a clone of the lab with the ledger up to event 5358: before and after the patch the same lines, apart from C0, which fails until Hari
  approves the kit. In that clone C4 and C6 fail both times, because it lacks files that git does not hold. C4 prints its first five findings alone, so all of
  them were listed with the patched code: twelve files missing, and the file of event 5357, which its waiver still covers and whose hash is the auditor's.
  **The real ledger has no official run, so there it shows only that nothing else moved.** What happens to official runs was seen in the tests' own labs alone.
- In an earlier clone (ledger up to event 5292) git gave back all four versions of the protocol's freeze, and those of `fit` and `realism`, each in under 2 seconds.

## How it could be misused, and what stands against it

| Misuse | What stands against it | What is left |
|---|---|---|
| choosing by the score which runs stand | every waiting run of every model arm has to be in the one decision; those named with `--stale` are in the signed event and never come back | the harness does not know why a run is on `--stale`. The decision says so, and three reviewers and Hari read it |
| signing for one arm and forgetting a rival | the list goes over all arms and all freezes at once | |
| **starting a new run of a rival before Hari signs: its old runs can then never stand** | the run is in the ledger with its time and actor | nothing refuses such a run. A refusal in `run exec` would close it; it is not one of the seven points |
| a listed file changes what an arm is given | the reviews; the proof that event 5288 asks for beside the harness (episodes on dev worlds played again from file) | the harness shows the files and cannot judge the change |
| "4.5" is named as a pretext | the reviews | the harness looks for the section's number, not for its meaning |
| `--own` leaves out a file that has changed | that file is then on no list, and the decision has to name it; the usual places of own files are always refused | a wrong classification of a file in an unusual place |
| a line written into the ledger by hand, or with a borrowed signature | the signature covers the line's own content (tested); C1 and C15 fail | |
| a run made elsewhere whose ID tells a wrong time | none here | the clock of a rented machine is believed, as in protocol 7.1 |

## What was left out

- **The runner and the counting code do not ask the function yet.** Until they do, a run that stands is still stale for the runner, and stop 10 of
  7.1 still refuses it. Line numbers are those of main at f00a42f3; T4.2e and T3.7f are changing both files.
  - `experiments/evaluate.py` 854-861: the inner function `stale` goes. In its place `stale = harness["stale_runs"](harness["build_state"](self.before))`, and in
    line 872 `r.id not in stale`.
  - `experiments/evaluate.py` 869-872: on open worlds `work()` compares the tree of the arm's freeze. A run that stands under an older tree has to pass there
    too: `harness["stands"](S, S["runs"][r.id], f"arm:{a.arm}")` gives the event or None.
  - `analysis/records.py` 643-648 (stop 10): another tree of `arm:<arm>` is no stop if `stands(...)` gives an event for that run and freeze.
  - `analysis/records.py` 334-357: the configuration's `stale` should be compared with `stale_runs`; a run that only one of the two calls stale is refused.
- **The skill `lab-runs` has no sentence on the command.** The guard refused a command of mine that named the skills folder, and I did not try
  another way. The text is in my report; the lead decides whether it goes in before the signature.
- **`docs/HARNESS.md`** is not protected. The lead adds the command there after the signature.
- **Trained weights that git does not hold.** If the freeze of an arm names such files (`sft-small`), git cannot give back its trees, so a change in that
  arm's own freeze can never be signed for. A change of the protocol or of another freeze that git holds can.
- **Files that do not exist yet.** The code around policy-as-code (T4.6) is on no list. Either the list is completed before Hari signs, or `--own`
  is needed for it.
- `./h claim add` still takes a claim on a stale run, and C7 fails it right after, as before.

## How Hari would apply it

When no registered run is going. One line, one passphrase; the lead fills in the two hashes:

```
cd ~/code/retail-sim && printf '%s\n' "<sha256 of the patch>  docs/ops/harness_patch_2/harness.patch" "<sha256 of the words>  docs/ops/harness_patch_2/signed_words.txt" | shasum -a 256 --strict -c - && ./h check > /dev/null && git apply docs/ops/harness_patch_2/harness.patch && ./h kit approve --actor hari --reason "$(cat docs/ops/harness_patch_2/signed_words.txt)"
```

It stops before it changes anything if a hash differs, if `./h check` has a FAIL, or if one of the five files has changed since. If the passphrase
was mistyped, the patch is in the files and unsigned: type the last part again at once, or take it out with `git apply -R`. More on each case
stands in `docs/ops/harness_patch/README.md`. After it: commit the five files, `make test-harness-pinned`, `./h check`, and merge main into every
worktree in use. An old copy of `./h` calls a run that stands stale, which is the cautious side.

The way back is `git apply -R` and a new approval. The old harness reads the new events and ignores them, so the runs are stale again.
