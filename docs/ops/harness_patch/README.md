# The harness patch of 28 December 2026

One patch with every change to protected files that Hari has said yes to (his words of 28 December, ledger note of that day; the list of
the 22 answers is `docs/review_responses/hari-22-2026-12-28.md`). Agents may not change these files. So the patch is prepared on a copy
outside any checkout, tested there, reviewed, and then **Hari applies it himself and approves the kit with one signature**.

- `harness.patch`: applies to main with `git apply`.
- This page: what each part does, the question behind it, its test, and what was left out.

The rules for all of it: the smallest change that completely does the job; no new dependency; old ledger events keep their meaning, and
`./h check` on the real ledger says after the patch what it said before, apart from what a part below means to change. Every part has a test
in `tests/harness/test_harness.py` that is red without it.

## A. The policy file

| Part | From | Change |
|---|---|---|
| A1 | Q-012 | `code_paths` also holds `tests`, `Makefile` and `.python-version` |

## B. The command `./h`

| Part | From | Change |
|---|---|---|
| B1 | Q-023 (a) | C14 and `run exec` treat worlds of the families `shift` and `variant` as test worlds |
| B2 | Q-024 (a) | `./h task amend <ID> --actor lead --decision D-xxxx` with any of `--accept`, `--deps`, `--review`, `--gate`. It needs a decision that exists. The old text stays in the ledger, and `task show` and the tracker say by which decision the task was amended. A task that is done cannot be amended |
| B3 | Q-025, Q-026 | A run records the commit and the state of the git checkout that it runs in, and which one that is. An official run is refused outside the main checkout |
| B4 | Q-029 | `api_calls` and `cost_usd` of a finished run reach the run's record, so that C4's check on language-model runs can pass |
| B5 | Q-032 (1) | Decision, question and review numbers are given while the ledger is locked |
| B6 | Q-032 (2) | A stopped `./h run exec` (Ctrl-C, SIGTERM, SIGHUP) still writes the run's end, with what it spent. `./h run close <ID> --actor <who> --reason "..."` ends a run whose process is gone. `brief` names runs that have been "running" for more than a day |
| B7 | Q-032 (3) | If git cannot say whether the code is clean, it counts as changed |
| B8 | Q-032 (8) | `./h task done` on a task in review records the new evidence |
| B9 | Q-032 (9) | C4 reports files that were added to the folder of a finished run |
| B10 | Q-032 (10) | A recorded command runs the checks once and writes only files whose content has changed |
| B11 | Q-032 (5) | A fetched remote run that was never imported shows in `./h check` as a warning |
| B12 | Q-035 | `run exec` refuses a command with a word that sets a `HARNESS_` variable, except in the tests' throwaway labs |
| B13 | Q-038 (b) | An official run is stale only if a freeze that its own arm uses has changed: every freeze that is not an arm's, and `arm:<its own arm>` |
| B14 | Q-039 (2) | A file of a finished run that is missing and that git ignores gives a warning in C4, not a failure |
| B15 | Q-041 (a) | A second kind of claim, the design figure: `./h claim add ... --design`. Its run is finished and no mock, and so is every input down the chain. All of them ended before the first official run on a test, shift or variant world. C7 checks that each time. In the paper it can only be printed with its label, "design figure, from dev runs" |
| B16 | "all in one go" | `./h question answer <ID> "..." --actor lead --signed <seq>`: the lead closes a question on the strength of an event that Hari signed. The event must be his, carry a valid signature, and name the question's ID in its text. So one signature can answer many questions |

## C. The guard

| Part | From | Change |
|---|---|---|
| C1 | Q-027 (d) | In the main checkout `uv run` and `uv sync` are refused without `--no-editable` |
| C2 | Q-030 (b) | Board members may copy tracked files into a folder of their own under the scratch directory and run Python, pytest and uv there, never in a checkout of the lab. The rest of their read-only rule stays |

## D. The script for rented machines, `tools/vast.sh`

| Part | From | Change |
|---|---|---|
| D1 | Q-032 (4) | A machine is on our list from the moment it exists, also if the price lookup after it fails |
| D2 | Q-032 (6) | The budget check before `up` takes off what live machines may still cost |
| D3 | Q-032 (7) | The time limit is enforced: the machine is told at the start to stop itself after `max_hours`, or the script says why that cannot be done and what does it instead |

## E. Texts

| Part | From | Change |
|---|---|---|
| E1 | Q-037 | `docs/INTEGRITY.md`, the row on reproduction: "every table and figure rebuilt from the filed records in a clean clone before release (T7.7)" |
| E2 | Q-041 (a) | `docs/INTEGRITY.md`, the row on the claims ledger: one sentence on design figures |
| E3 | Q-038 (b) | `CLAUDE.md` and `docs/INTEGRITY.md`: an official run is rerun if a freeze that its arm uses has changed |
| E4 | Q-039 (1) | Top-level `.gitignore`: `results/**/blobs/`, `results/**/trajectories/`, `results/**/llm_calls.jsonl`, `results/**/by_sku.jsonl` |

## F. T0.10, which waits for the same signature

Not one of the 22, but its acceptance ends in "Hari re-approves the kit", so it goes in here. Its text: `./h task show T0.10`.

| Part | Change |
|---|---|
| F1 | `./h check` fails if a version of the ledger that git holds is not a beginning of the present one |
| F2 | `./h` refuses an event of Hari's if `harness/hari.pub` is missing, or if the key signs without a passphrase |
| F3 | `.claude/settings.json` denies agent sessions the two tools that type into Hari's terminal: `mcp__terminal__run_in_terminal` and `mcp__terminal__open_terminal_tab` |
| F4 | A test for a line of Hari's without a signer after his first signed event |

## What was built, part by part

Every part in the tables above was built. The patch changes eleven files: `tools/harness.py`, `tools/hguard.py`, `tools/vast.sh`,
`tools/status_template.html`, `harness/policy.json`, `.claude/settings.json`, `docs/INTEGRITY.md`, `CLAUDE.md`, `.gitignore` and the two
files in `tests/harness/`. It adds no dependency. It runs on Python 3.12.13 (`./h`) and on the system's 3.9 (the hooks).

This page describes the patch of 123,759 bytes with this sha256 (`shasum -a 256 docs/ops/harness_patch/harness.patch`):
`f7c7e3e056354ce2597b9a9e3e80f34fe3f49278b1870e16c4047b7b4545e419`

### How Hari applies it

In `/Users/hari/code/retail-sim`, when no registered run is going. One line, one passphrase:

```
git apply docs/ops/harness_patch/harness.patch && ./h kit approve --actor hari --reason "I applied docs/ops/harness_patch/harness.patch and approve docs/review_responses/hari-22-2026-12-28.md. My yes is to Q-012, Q-021, Q-022, Q-023, Q-024, Q-025, Q-026, Q-027, Q-028, Q-029, Q-030, Q-032, Q-033, Q-034, Q-035, Q-036, Q-037, Q-038, Q-039, Q-040, Q-041, Q-042."
```

- **The reason** may say more than this; the lead gives Hari the final text. It has to spell out the ID of every question that the lead
  closes on it. "Q-023 to Q-030" names only two.
- **If the passphrase was mistyped:** the patch is in the files, and nothing is signed. `./h check` fails at C0 until it is. Type only the
  second half again, from `./h kit approve` to the end.
- **If the whole line is typed a second time:** `git apply` says "patch does not apply" and changes nothing, and the second half does not
  start. Again, type only the second half.
- **If `git apply` fails the first time:** one of the eleven files has changed since the patch was made. Nothing was changed and nothing
  was signed. The patch has to be made again.
- **Changes that are not committed** in the ledger, the session files and `results/` do no harm. The line was tried with them.
- **The way back** is `git apply -R docs/ops/harness_patch/harness.patch`, and then `./h kit approve` once more. The old harness reads a
  ledger that holds the new kinds of events. It only fails C7 if a design figure was filed.

After it the lead closes each of the 22 questions with `./h question answer <ID> "..." --actor lead --signed <seq>`. `<seq>` is the number
of Hari's approval: `jq 'select(.type=="kit_update")|.seq' harness/ledger/events.jsonl | tail -1`.

T0.10 is started first, then reviewed, then closed. A pass that is filed before a task's start does not count. That rule is not new.

`make test-harness-pinned` now runs 59 self-tests and the plan walk. That took between three and a half and six and a half minutes on
this machine, so an agent runs it in the background or with a longer time limit than the usual two minutes.

The guard changes for every session at once, because the hooks run the file in the main checkout. `./h` in a worktree is the worktree's
own copy. It stays the old one until main is merged into that branch. Old and new copies can write to the same ledger. Until the merge the
old one lacks the new commands, still gives numbers without the lock (B5), and calls a design figure a failure in C7.

### Part by part

Line numbers are those of the files after the patch. "harness" is `tools/harness.py`, "guard" is `tools/hguard.py`, "tracker" is
`tools/status_template.html`. The tests are in `tests/harness/test_harness.py`. Each was red on the harness of today and is green with the
patch. F4 is the exception: it is a test for a check that works already, and it was seen red with that check broken.

| Part | Lines | Test | What is different for a user |
|---|---|---|---|
| A1 | policy.json 30 | `test_a1_tests_makefile_and_python_version_count_as_code` | A run counts as changed if `tests`, `Makefile` or `.python-version` has changes that are not committed. An official run is then refused |
| B1 | harness 66, 872-873, 890-900, 1384-1393 | `test_b1_shift_and_variant_worlds_are_sealed_like_test_worlds` | `--worlds shift` is refused for smoke, dev and tune runs. An official run on it needs what a run on test worlds needs: gate G2, a frozen arm and a campaign. An arm has one campaign per world family (protocol 4.1), so `tier1-v1` and `shift-v1` do not use each other up. C14 names all three families |
| B2 | harness 299, 362-366, 541-562, 593-594, 1624; tracker 120 | `test_b2_a_task_is_amended_only_under_a_decision` | The new command `./h task amend`, for the lead or Hari. `--deps` and `--review` give the whole new list, not an addition to it; `""` empties it. The tracker says "Amended by D-xxxx" and what changed, and `task show` has it under `amended`. If the acceptance text changes, a pass that was filed before no longer counts, because its reviewer read the old text |
| B3 | harness 721-724, 865-870, 876-877, 916 | `test_b3_a_run_records_the_checkout_that_it_runs_in` | `./h run show` has a new field, `checkout`. Commit, configuration and "dirty" are those of the checkout that the command was typed in. Outside git a run is recorded as "nogit" and changed. An official run that starts in a worktree is refused |
| B4 | harness 385-386 | `test_b4_api_calls_and_cost_reach_the_runs_record` | `./h run show` prints `api_calls` and `cost_usd`, also for old runs: the ledger always had them. C4 can pass for an official language-model run |
| B5 | harness 189-191, 200-201, 490, 614, 620-633, 666-674 | `test_b5_numbers_are_given_while_the_ledger_is_locked` | Two agents that file at the same moment get two numbers |
| B6 | harness 22, 68, 307-308, 741-812, 845-857, 919-935, 1443-1446, 1639 | five tests, `test_b6_...` | Ctrl-C, SIGTERM and SIGHUP go to the command and to all that it started. It has 10 seconds to end, then it is killed. The run ends as failed, with `stopped: SIGTERM`, and its cost is booked. `./h run close` ends a run that lost its end, and refuses while a process of the run still holds its log. `brief` lists runs without an end for more than a day. A command that cannot start ends its run as well |
| B7 | harness 721-724 | `test_b7_code_counts_as_changed_when_git_cannot_say` | An official run is refused if `git status` fails, or if a whole code folder is gone |
| B8 | harness 581 | `test_b8_new_evidence_on_a_task_in_review_is_recorded` | `./h task done` with `--evidence` on a task in review replaces the old evidence. A text that is too thin, or `--commit` alone, is refused and no longer dropped without a word |
| B9 | harness 727-737, 832, 1285 | `test_b9_a_file_added_to_a_finished_run_is_reported` | C4 fails with "was added after the run". The Finder's `.DS_Store` does not count. `./h run import` refuses a folder with a file that its manifest does not name |
| B10 | harness 106-107, 1433-1435, 1462, 1505 | `test_b10_a_command_checks_once_and_writes_only_what_changed` | A recorded command is about twice as fast, and it writes a handful of files where it wrote about 450. `gate pass` still checks before and after its event. `./h brief` always checks afresh |
| B11 | harness 1303-1305 | `test_b11_a_fetched_run_that_was_not_imported_is_a_warning` | C4 warns: "1 fetched run not imported (./h run import)", with its folder |
| B12 | harness 862-864 | `test_b12_a_registered_command_may_not_set_harness_variables` | `./h run exec ... -- env HARNESS_RUN_KIND=dev ...` is refused. Use `--kind`, `--worlds`, `--seed` or `--config`. Four runs of 25 December had such a command, two of them to see the evaluator refuse it (T4.2b). Their records do not change |
| B13 | harness 994, 1306-1308; guard 87 | `test_b13_an_official_run_goes_stale_only_with_a_freeze_that_its_arm_uses` | A changed freeze of one arm makes only that arm's official runs stale |
| B14 | harness 1275, 1282, 1294-1302 | `test_b14_a_missing_file_that_git_ignores_is_a_warning` | In a clone C4 warns "n files that git ignores are not on this machine" and does not fail |
| B15 | harness 67, 313, 1017-1040, 1045-1076, 1330-1338, 1646; tracker 143, 146 | `test_b15_a_design_figure_rests_on_dev_runs_from_before_the_first_sealed_run` | The new option `./h claim add ... --design`. `\claim{...}` prints the label with the number: "0.73 (design figure, from dev runs)". `claim list` and the tracker show it too |
| B16 | harness 31, 303, 475-485, 492-501, 1254, 1614 | `test_b16_the_lead_closes_questions_on_one_signed_event` | `./h question answer ... --actor lead --signed <seq>`. It takes a kit approval or a note of Hari's. The ID must be there as a whole word, in the text or in the reason: Q-02 does not match Q-021. The timeline says "closed Q-012 on Hari's signed event N" |
| C1 | guard 106-126, 142, 170-174, 234 | `test_c1_uv_in_the_main_checkout_needs_no_editable` | `uv run` and `uv sync` typed in the main checkout, also inside `./h run exec -- ...`, are refused without `--no-editable`. In a worktree nothing changes. The `make` targets already set it |
| C2 | guard 18-22, 106-139, 203-208 | `test_c2_board_members_may_run_a_copy_in_their_own_scratch_folder` | A reviewer makes a copy: `mkdir -p <scratchpad>/<own name>-<task> && git archive HEAD <paths> \| tar -x -C <that folder>`. Then, in a second command: `cd <that folder> && uv run --locked --no-editable pytest ...`. The refusal of other commands says so |
| D1 | vast.sh 23-24, 50, 60-68 | `test_d1_a_machine_is_on_the_list_from_the_moment_it_exists` | A machine goes on the list at once, at the price cap, and gets its real price after the lookup. If the lookup fails, it stays on the list, and the script says how to look and how to tear it down. If vast.ai's first answer cannot be read, the script prints it, with the label to look for |
| D2 | vast.sh 9-10, 25-26, 52-53 | `test_d2_the_budget_check_counts_what_live_machines_may_still_cost` | `up` is refused if the budget does not also cover the live machines up to their time limits |
| D3 | vast.sh 54-60, 70 | `test_d3_a_machine_is_told_at_the_start_to_stop_itself` | At its time limit the machine asks vast.ai to stop it, each minute until it is heard. `up` prints that time. What it has written stays on its disk, which costs a little until `down`. By vast.ai's documentation `sync` can fetch it from the stopped machine. If somebody starts the machine again after the limit, it stays for one hour |
| E1, E2, E3 | INTEGRITY.md 54, 42, 44; CLAUDE.md 60-61 | `test_e1_to_e3_the_rules_say_what_the_harness_does` | The rules say what the harness now does. The example in CLAUDE.md, line 35, has `--no-editable`, because of C1 |
| E4 | .gitignore 11-15 | `test_e4_files_that_show_single_items_stay_out_of_git` | New files of these kinds are not offered to git. Those that git holds already stay there |
| F1 | harness 35-37, 63, 1202-1237, 1402; .gitignore 5 | `test_f1_a_ledger_that_was_cut_and_written_again_does_not_match_git` | A new line in `./h check`, C16-git-ledger. It fails if the present ledger does not begin with every version that git holds, on any branch. What was found good is kept in `harness/.ledger-versions.json`, so that only new versions are hashed. `--deep` hashes them all |
| F2 | harness 198-199, 220, 244-248 | `test_f2_hari_signs_only_with_a_known_key_that_has_a_passphrase` | An event of Hari's is refused if `harness/hari.pub` is missing, or if his key opens without a passphrase |
| F3 | settings.json 41-43 | `test_f3_agent_sessions_cannot_type_into_haris_terminal` | The two tools are denied in the lab's sessions, at the latest from the next session on |
| F4 | a test only | `test_f4_a_line_of_haris_without_a_signer_is_found` | Nothing |

### What the author chose where the tables left it open

The lead may file these as decisions. The author could not, because he does not write to the ledger.

1. **B1.** Campaigns are counted per arm and world family, as protocol 4.1 has it. There is no new `--worlds variant`, because variant worlds
   are declared as `shift` (D-0082). C14 covers the word all the same.
2. **B2.** An amendment of the dependencies, the reviewers or the gate leaves earlier passes valid. Only a new acceptance text does not.
3. **B6.** The command runs in a session of its own, so that a stop reaches everything that it started. The price: if `./h` itself is killed
   with SIGKILL, the command lives on. `./h run close` then refuses and says how to find it. A run that was started before the patch holds no
   lock, so look with `ps` before you close one.
4. **B15.** "Before the first official run" means the first one on a test, shift or variant world, as the table says. Q-041 itself says "the
   first official run". A remote official run counts by the time in its ID, not by the day of its import.
5. **B15.** A design figure does not go stale when a freeze changes. It could not be made again, because its time is over.
6. **B16.** The check sees that Hari's signed words name the question. It cannot see what they say about it. The pointer to the event lets
   everybody read them.
7. **C1.** The guard reads the command as it is typed. It does not look into quoted text (`sh -c '...'`).
8. **C2.** The copy must exist before the `cd`, so making it and using it are two commands. The rule keeps an honest reviewer in the copy. It
   is no sandbox: a Python program that is started there can write elsewhere.
9. **D3.** The machine stops, it is not destroyed, so that no result is lost. The hour after a restart is there for the same reason.
10. **F1.** There is no waiver for C16. If a commit ever holds a ledger that is not a beginning of the present one, C16 fails and no gate
    passes. If that commit is only on a side branch, this ends when the branch is deleted. If it is in main's history, only Hari can end
    it, by changing the harness. Recording goes on all the while. In a clone or an old checkout C16 fails if another branch there holds a
    longer ledger.

## Left out

Nothing from the tables. These points were seen on the way. They are not on the list, so they were not built:

- **D3 was not seen on a real machine.** It is written from vast.ai's documentation. The dry run, T5.2, has to see two things before a long
  rental relies on it: a machine that stops itself, and a `sync` from that stopped machine.
- **`down` books too much for a machine that has stopped itself.** It counts every hour since the start, as before. The invoice settles it.
- **Texts that now lag behind.** `docs/HARNESS.md` and the skills `lab-harness`, `lab-runs`, `lab-review` and `lab-vastai` do not know the
  new commands. Protocol 4.1 still says that the harness does not seal shift worlds. In `docs/INTEGRITY.md` the row on sealed test worlds
  says "one campaign per arm", and "26 self-tests" is out of date.
- **A fetched run whose result and manifest were edited together** passes every check (the second half of Q-032 (5)). It would take a
  signature that is made on the rented machine.
- **C14 reads the world family that a run declares, not the one that it loads** (protocol 4.1). Q-023 (a) asks for no more. The loader
  refuses a sealed world to a run that declares another family, and the auditor compares the two.
- **A program that sets a `HARNESS_` variable itself**, with `os.environ`, is not seen by B12. The auditor reads those (T4.9).
- **`GIT_DIR` and `GIT_COMMON_DIR`** can still point `./h` to another ledger (event 2909).
- **`prompts/`** is not in `code_paths` (events 1913, 1916, 1972), and a run does not check at its end that the code is still the same
  (event 1916).
- **`./h scan`** reads the main checkout only, also when it is started in a worktree (event 3295).
- **An arm that uses another arm's frozen files** does not go stale with them. That is the rule of B13 as approved.
- **A decision's file stays behind** if Hari's signature fails on `./h decision add`. It was so before.
- **C16 gets slower** as the history grows, because it asks git for the list of versions at every recorded command. Today that takes less
  than half a second.
