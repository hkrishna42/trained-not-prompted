# The harness patch of 28 December 2026

One patch with every change to protected files that Hari has said yes to (his words of 28 December, ledger note of that day; the list of
the 22 answers is `docs/review_responses/hari-22-2026-12-28.md`). Agents may not change these files. So the patch is prepared on a copy
outside any checkout, tested there, reviewed, and then **Hari applies it himself and approves the kit with one signature**.

- `harness.patch`: applies to main with `git apply`.
- `signed_words.txt`: the words that Hari signs. The lead writes them.
- This page: what each part does, the question behind it, its test, and what was left out.
- `docs/review_responses/T0.10-round1.md` and `T0.10-round2.md`: the answers to the two rounds of reviews. The patch and this page are the
  third version, made after the second round.

**Five changes rest on no answer of Hari's.** They are N1 to N5, under ["Five changes that no answer of Hari's
names"](#five-changes-that-no-answer-of-haris-names). He signs them with the rest.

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
| B1 | Q-023 (a) | C14 and `run exec` treat worlds of the families `shift` and `variant` as test worlds. A further campaign of an arm needs a decision that exists and that names the arm |
| B2 | Q-024 (a) | `./h task amend <ID> --actor lead --decision D-xxxx` with any of `--accept`, `--deps`, `--review`. It needs a decision that exists and that names the task. Only Hari takes a reviewer off a task. The old text stays in the ledger, and `task show` and the tracker say by which decision the task was amended. A task that is done cannot be amended |
| B3 | Q-025, Q-026 | A run records the commit and the state of the git checkout that it runs in, which one that is, and the folder in which the command starts. An official run is refused unless that is the main checkout's top folder, also when it comes in by `run import`. If one is on record all the same, C4 fails. Any other run may start anywhere, but it backs a number only if it started there too, with committed code |
| B4 | Q-029 | `api_calls` and `cost_usd` of a finished run reach the run's record, so that C4's check on language-model runs can pass. The harness also counts the calls in the run's own log, and C4 wants the two numbers to agree |
| B5 | Q-032 (1) | Decision, question and review numbers are given while the ledger is locked |
| B6 | Q-032 (2) | A stopped `./h run exec` (Ctrl-C, SIGTERM, SIGHUP) still writes the run's end, with what it spent. `./h run close <ID> --actor <who> --reason "..."` ends a run whose process is gone. The first end of a run stands. `brief` names runs that have been "running" for more than a day |
| B7 | Q-032 (3) | If git cannot say whether the code is clean, it counts as changed |
| B8 | Q-032 (8) | `./h task done` on a task in review records the new evidence. After a pass it stands beside what was passed and replaces nothing |
| B9 | Q-032 (9) | C4 reports files that were added to the folder of a finished run |
| B10 | Q-032 (10) | A recorded command runs the checks once and writes only files whose content has changed |
| B11 | Q-032 (5) | A fetched remote run that was never imported shows in `./h check` as a warning |
| B12 | Q-035 | `run exec` refuses a command with a word that sets or clears a `HARNESS_` variable, except in the tests' throwaway labs |
| B13 | Q-038 (b) | An official run is stale only if a freeze that its own arm uses has changed: every freeze that is not an arm's, and `arm:<its own arm>`. Three freezes are read by no arm: `analysis`, `realism` and `fit`. With one of them the analyses go stale that were made under it, the official runs that play no episode, such as the calibration, and every analysis of a stale run |
| B14 | Q-039 (2) | A file of a finished run that is missing gives a warning in C4, not a failure, if the run was made elsewhere and the file is of a kind that stays out of git. The kinds stand in the policy file |
| B15 | Q-041 (a) | A second kind of claim, the design figure: `./h claim add ... --design D-xxxx`, with the decision that defined the figure and that names the claim's ID. Its run and every input down the chain are finished runs of any kind but `smoke`, none a mock, and none names a test, shift or variant world. All of them started in the main checkout's top folder with committed code, and ended before the first official run on such a world. C7 checks that each time. In the paper it can only be printed with its label, "design figure, from dev runs". The third version widened this row, which spoke of dev and analysis runs alone: Hari's yes is to three figures, and the one for H1 rests on prompt tuning and on PPO's official runs on dev worlds (protocol 7.8) |
| B16 | "all in one go" | `./h question answer <ID> "..." --actor lead --signed <seq>`: the lead closes a question on the strength of a kit approval or a note that Hari signed. The event must be his, carry a valid signature, and name the question's ID in its text. So one signature can answer many questions |

## C. The guard

| Part | From | Change |
|---|---|---|
| C1 | Q-027 (d) | In the main checkout `uv run` and `uv sync` are refused without `--no-editable`, and so is every other `uv` command that can change the environment |
| C2 | Q-030 (b) | Board members may copy tracked files into a folder of their own under the scratch directory and run Python, pytest and uv there, never in a checkout of the lab, and with no path into one. The rest of their read-only rule stays |

## D. The script for rented machines, `tools/vast.sh`

| Part | From | Change |
|---|---|---|
| D1 | Q-032 (4) | A machine is on our list from the moment it exists, also if the price lookup after it fails |
| D2 | Q-032 (6) | The budget check before `up` takes off what live machines may still cost. The script runs only in the main checkout, which has the one list of machines |
| D3 | Q-032 (7) | The time limit is enforced: the machine is told at the start to stop itself after `max_hours`, or the script says why that cannot be done and what does it instead |

## E. Texts

| Part | From | Change |
|---|---|---|
| E1 | Q-037 | `docs/INTEGRITY.md`, the row on reproduction: "every table and figure rebuilt from the filed records in a clean clone before release (T7.7)" |
| E2 | Q-041 (a) | `docs/INTEGRITY.md`, the row on the claims ledger: what a design figure is and what it rests on. The rows on registered runs and on call logs say what C4 now checks (B4, N1) |
| E3 | Q-038 (b) | `CLAUDE.md` and `docs/INTEGRITY.md`: an official run is rerun if a freeze that its arm uses has changed |
| E4 | Q-039 (1) | Top-level `.gitignore`: `results/**/blobs/`, `results/**/trajectories/`, `results/**/llm_calls.jsonl`, `results/**/by_sku.jsonl`. The file itself is now protected like the rest of the harness |
| E5 | the second round of reviews | The skills `lab-harness`, `lab-runs`, `lab-review` and `lab-vastai`: the sentences that the patch makes false, and one for each new command. C0 covers them, so a later change would cost Hari a second signature |

## F. T0.10, which waits for the same signature

Not one of the 22, but its acceptance ends in "Hari re-approves the kit", so it goes in here. Its text: `./h task show T0.10`.

| Part | Change |
|---|---|
| F1 | `./h check` fails if a version of the ledger that git holds is not a beginning of the present one, also if only git's own log of its branches still holds it. The guard refuses the commands that would clear that log, shorten it, switch it off or move a branch behind it, and protects its files |
| F2 | `./h` refuses an event of Hari's if `harness/hari.pub` is missing, or if the key signs without a passphrase |
| F3 | `.claude/settings.json` denies agent sessions the two tools that type into Hari's terminal: `mcp__terminal__run_in_terminal` and `mcp__terminal__open_terminal_tab` |
| F4 | A test for a line of Hari's without a signer after his first signed event |

## What was built, part by part

Every part in the tables above was built, and so were N1 to N5 below. The patch changes sixteen files: `h`, `tools/harness.py`,
`tools/hguard.py`, `tools/vast.sh`, `tools/status_template.html`, `harness/policy.json`, `.claude/settings.json`, the four skills of E5,
`docs/INTEGRITY.md`, `CLAUDE.md`, `.gitignore` and the two files in `tests/harness/`. It adds no dependency. It runs on Python 3.12.13
(`./h`) and on the system's 3.9 (the hooks).

**The patch's sha256 is `d839b00c343379d3a17a174ce75a0f4b838728dba579b59fa448d8e2a48f57e1`.** It also stands in the lead's
message to Hari, in the words that he signs and in the reports of the two reviewers. Whoever could change the patch could change this page as
well. So if they do not all agree, the patch is not to be applied.

### How Hari applies it

When no registered run is going. One line, one passphrase:

```
cd ~/code/retail-sim && printf '%s\n' "d839b00c343379d3a17a174ce75a0f4b838728dba579b59fa448d8e2a48f57e1  docs/ops/harness_patch/harness.patch" "<sha256 of the words>  docs/ops/harness_patch/signed_words.txt" | shasum -a 256 --strict -c - && git diff --quiet HEAD -- .gitignore && ./h check > /dev/null && git apply docs/ops/harness_patch/harness.patch && ./h kit approve --actor hari --reason "$(cat docs/ops/harness_patch/signed_words.txt)"
```

The second hash stands in the lead's message to Hari, where the line is complete. It cannot stand here: the words name this page by its
commit, so they are written after it.

The line first checks that the patch and the words are the ones that were reviewed. Then it checks that nobody has changed a protected file
in the meantime. `.gitignore` has a check of its own, because the patch puts it under C0 and today's C0 does not see it. It is the only
such file: today's C0 covers the other fifteen. Only then does the line apply the patch and ask for the passphrase.

- **What Hari signs** is the text of `signed_words.txt`, which he reads before. It names the patch by its hash, and it spells out the ID of
  every question that the lead closes on it. "Q-023 to Q-030" names only two, and "Q-023-Q-030" names none.
- **If `shasum` says FAILED,** that file is not the one that was reviewed. Nothing was changed and nothing was signed.
- **If `shasum` says "improperly formatted" or "no properly formatted SHA checksum lines found",** the line was damaged on its way: a hash
  is cut short, or the two blanks between a hash and its file name have become one. Nothing was changed and nothing was signed. Copy the line
  again. Without `--strict` one damaged half would be a mere warning, and its file would go unchecked.
- **If the line ends after two times "OK" without another word,** `.gitignore` is not as committed, or `./h check` has failed. Nothing was
  changed and nothing was signed. `git diff HEAD -- .gitignore` shows the one, and `./h check` the other. A change of `.gitignore` that
  somebody has committed since the review does not stop the line. The lead looks before he sends it: `git log 31b5775..HEAD -- .gitignore`
  prints nothing.
- **If `git apply` says "patch does not apply":** one of the sixteen files has changed since the patch was made. Nothing was changed and
  nothing was signed. The patch has to be made again.
- **If the passphrase was mistyped:** the patch is in the files, and nothing is signed. `./h check` fails at C0 until it is. Type only the
  last part again, from `./h kit approve` to the end. Do it at once: until the signature C0 cannot show another change. If time has passed,
  take the patch out with `git apply -R docs/ops/harness_patch/harness.patch`, and type the whole line again. If that command says "patch
  does not apply", somebody has changed one of the sixteen files in the meantime. Stop there; `git diff` shows the change.
- **If the whole line is typed a second time,** it stops before the last part and changes nothing. If the kit is not approved yet, type only
  the last part.
- **Changes that are not committed** in the ledger, the session files and `results/` do no harm. The line was tried with them. Such a change
  in a protected file stops the line at `./h check`.
- **The way back** is `git apply -R docs/ops/harness_patch/harness.patch`, and then `./h kit approve` once more. The old harness reads a
  ledger that holds the new kinds of events. It fails C7 if a design figure was filed, and C4 if a file is missing that a waiver covers.
  `harness/.ledger-versions.json` then shows up in `git status`. It may stay or go.

After it the lead closes each of the 22 questions with `./h question answer <ID> "..." --actor lead --signed <seq>`. `<seq>` is the number
of Hari's approval: `jq 'select(.type=="kit_update")|.seq' harness/ledger/events.jsonl | tail -1`.

T0.10 was started at event 3701, so a pass that is filed after that counts for it. A pass from before a task's start does not. That rule is
not new.

`make test-harness-pinned` now runs 81 self-tests, where it ran 27, and the plan walk. On the lab's busy Mac that took 3 minutes and 40
seconds.

The guard changes for every session at once, because the hooks run the file in the main checkout. `./h` in a worktree is the worktree's
own copy. It stays the old one until main is merged into that branch. Old and new copies can write to the same ledger. Until the merge the
old one lacks the new commands and still gives numbers without the lock (B5). It fails C7 on a design figure, and C4 on a missing file that a
waiver covers. A run that it starts does not say in which folder. So C4 in the main checkout fails on an official one, and any other backs no
number (B3).

### Part by part

Line numbers are those of the files after the patch. "harness" is `tools/harness.py`, "guard" is `tools/hguard.py`, "tracker" is
`tools/status_template.html`. The tests are in `tests/harness/test_harness.py`. Each was red on the harness of today and is green with the
patch. What a round of reviews changed was also red on the version before it. F4 is the exception: it is a test for a check that works
already, and it was seen red with that check broken.

| Part | Lines | Test | What is different for a user |
|---|---|---|---|
| A1 | policy.json 30 | `test_a1_tests_makefile_and_python_version_count_as_code` | A run counts as changed if `tests`, `Makefile` or `.python-version` has changes that are not committed. An official run is then refused |
| B1 | harness 67, 948-949, 957-971, 1572-1581 | `test_b1_shift_and_variant_worlds_are_sealed_like_test_worlds`, `test_b1_a_further_campaign_needs_a_decision_that_names_the_arm` | `--worlds shift` is refused for smoke, dev and tune runs. An official run on it needs what a run on test worlds needs: gate G2, a frozen arm and a campaign. An arm has one campaign per world family (protocol 4.1), so `tier1-v1` and `shift-v1` do not use each other up. A further one is refused unless `--decision` gives a decision that exists and that names the arm. C14 asks the same, and names all three families |
| B2 | harness 144-146, 321, 393-397, 463-467, 472-478, 599-622, 653, 1812; tracker 120 | `test_b2_a_task_is_amended_only_under_a_decision_that_names_it` | The new command `./h task amend`, for the lead or Hari. The decision has to name the task's ID as a word of its own, in its task field or in its text. One decision may name several tasks. `--deps` and `--review` give the whole new list, not an addition to it. If a reviewer who is on the list is missing in the new one, only Hari may file it. The tracker says "Amended by D-xxxx" and what changed, and `task show` has it under `amended`. If the acceptance text changes, a pass that was filed before no longer counts, because its reviewer read the old text |
| B3 | harness 35-36, 38, 900-910, 918-919, 945-956, 997-999, 1003, 1034-1035, 1037-1040, 1047-1056, 1155-1156; INTEGRITY.md 39 | five tests, `test_b3_...` | `./h run show` has three new fields: `cwd`, the folder in which the command starts, `checkout`, which git calls the top of that folder, and `root`, the lab's own folder. Commit, configuration and "dirty" are those of the checkout. Outside git a run is recorded as "nogit" and changed. An official run is refused unless the three are the same folder: in a worktree or in a subfolder, `python -m` loads the code that lies there. Any other run that starts elsewhere, or with code that is not committed, is made and recorded as before. But it is a trial: no claim, design figure or table can rest on it. The record of a run from before the patch does not say where it started, so it counts as a trial too. `./h run import` refuses an official run for the same reasons as `run exec`. `./h` no longer listens to git's own variables, so `GIT_DIR` and its like point it neither to another checkout nor to another ledger |
| B4 | harness 428-429, 872-889, 920-924, 1004; policy.json 34; INTEGRITY.md 43 | `test_b4_the_calls_of_a_model_arm_are_counted_in_its_log` | `./h run show` prints `api_calls` and `cost_usd`, also for old runs: the ledger always had them. New is `logged_calls`, the calls in `llm_calls.jsonl` without those that were refused before they were sent. For an official run of an arm `llm-...` or `sft-...` C4 fails if the two numbers differ, or if a run that ended well has none. A run that failed may have one call more than its log, the one that was under way |
| B5 | harness 211-213, 222-223, 548, 673, 679-692, 725-733 | `test_b5_numbers_are_given_while_the_ledger_is_locked` | Two agents that file at the same moment get two numbers |
| B6 | harness 22, 70, 329-330, 425-430, 817-869, 886-897, 915, 1010-1025, 1057-1075, 1631-1634, 1827 | five tests, `test_b6_...` | Ctrl-C, SIGTERM and SIGHUP go to the command and to all that it started. It has 10 seconds to end, then it is killed. The run ends as failed, with `stopped: SIGTERM`, and its cost is booked. `./h run close` ends a run that lost its end, and refuses while a process of the run still holds its log. If no lock can tell, because an older `./h` started the run, it wants `--process-gone`: with that you say that you looked for the process. A second end does not change a run, and C4 fails on it. `brief` lists runs without an end for more than a day. A command that cannot start ends its run as well |
| B7 | harness 780-787 | `test_b7_code_counts_as_changed_when_git_cannot_say` | An official run is refused if git cannot say what the commit holds, or if a whole code folder is gone |
| B8 | harness 69, 377-384, 391, 410-419, 641, 1552; tracker 120 | `test_b8_later_evidence_stands_beside_what_was_passed` | `./h task done` with `--evidence` on a task in review replaces the old evidence as long as nobody has passed it. After a pass, `task show` and the tracker keep the passed text and show the new one beside it as "added after the pass of" that reviewer. It stays there until he passes again, also if another reviewer has passed both. If nothing was on file at the pass, they say so. A text that is too thin, or `--commit` alone, is refused and no longer dropped without a word |
| B9 | harness 797-814, 942, 993-994, 1002 | `test_b9_a_file_added_to_a_finished_run_is_reported` | C4 fails with "was added after the run", for links as well. Two names are left out: the manifest at the top of a remote run's folder, and the Finder's `.DS_Store` by its exact name. `./h run import` refuses a folder with a file that its manifest does not name |
| B10 | harness 115-116, 1621-1623, 1650, 1693 | `test_b10_a_command_checks_once_and_writes_only_what_changed` | A recorded command takes about two thirds of the time (about 2 s against 3 s in a clone of today's lab, on a busy machine), and it writes 7 files where it wrote 453. `gate pass` still checks before and after its event. `./h brief` always checks afresh |
| B11 | harness 1471-1473 | `test_b11_a_fetched_run_that_was_not_imported_is_a_warning` | C4 warns: "1 fetched run not imported (./h run import)", with its folder |
| B12 | harness 1030-1033 | `test_b12_a_registered_command_may_not_set_harness_variables` | `./h run exec ... -- env HARNESS_RUN_KIND=dev ...` is refused, and so are `env -u HARNESS_...`, `unset HARNESS_...` and `env -i`. Use `--kind`, `--worlds`, `--seed` or `--config`. The tests' throwaway labs may do it, because they lie in the system's temporary folder. Four runs of 25 December had such a command, two of them to see the evaluator refuse it (T4.2b). Their records do not change |
| B13 | harness 1134-1136, 1474-1487; guard 92; policy.json 35 | `test_b13_a_run_goes_stale_only_with_a_freeze_that_it_rests_on`, `test_b13_an_official_run_that_plays_no_episode_goes_stale_with_the_analysis_code` | A changed freeze of one arm makes only that arm's official runs stale. A changed freeze `analysis`, `realism` or `fit` makes stale every analysis that was made under the older version, and every official run that plays no episode. That is a run that names no worlds, or one of a campaign whose name begins with `calibration-`. The official run of an arm stays. An analysis of a stale run is stale too, however long the chain. No ordinary claim can rest on a stale run |
| B14 | harness 928-941, 1466-1469; policy.json 37 | `test_b14_a_missing_file_is_forgiven_only_by_the_policys_list_and_only_elsewhere` | In a clone C4 warns "n files kept out of git are not on this machine" and does not fail. The list in the policy file holds the four patterns of E4 and the weight files. In the lab that made or imported the run a missing file is a failure, whatever its kind or size, and wherever the command was typed. A run from before the patch does not say which lab made it, so there the list alone decides |
| B15 | harness 68, 335, 1165-1195, 1200, 1204, 1212, 1222, 1231, 1834; INTEGRITY.md 42; tracker 143, 146 | `test_b15_a_design_figure_rests_on_dev_runs_from_before_the_first_sealed_run`, `test_b15_a_design_figure_may_rest_on_tuning_and_on_official_runs_on_dev_worlds`, `test_b15_the_decision_behind_a_design_figure_names_it` | The new option `./h claim add ... --design D-xxxx`. The decision has to exist and to name the claim's ID. A smoke run is refused anywhere in the chain, and so is a trial (B3). `\claim{...}` prints the label behind the number. `claim list` and the tracker show it with its decision |
| B16 | harness 31, 144-146, 325, 366-368, 533-543, 550, 553-559, 1431, 1802 | `test_b16_the_lead_closes_questions_on_one_signed_event` | `./h question answer ... --actor lead --signed <seq>`. It takes a kit approval or a note of Hari's and nothing else. The ID must be there as a whole word, in the text or in the reason: Q-02 does not match Q-021. The timeline says "closed Q-012 on Hari's signed event N" and shows his signed words beside the lead's |
| C1 | guard 23-26, 111-131, 155, 184, 188-195, 259; CLAUDE.md 35 | `test_c1_uv_in_the_main_checkout_needs_no_editable`, `test_c1_no_long_command_keeps_the_guard_busy_beyond_its_time` | In the main checkout, also inside `./h run exec -- ...`, these pass: `uv run` and `uv sync` with `--no-editable` directly behind them, or with `UV_NO_EDITABLE=1`, and `uv lock`, `tree`, `export`, `build`, `cache`, `help` and `python find`, `list` or `dir`. All else that `uv` can do is refused there. In a worktree nothing changes. The `make` targets already set it |
| C2 | guard 18-22, 37, 111-152, 224-233, 248, 259, 264-266 | `test_c2_board_members_may_run_a_copy_in_their_own_scratch_folder`, `test_c2_the_guard_blocks_a_command_that_it_cannot_judge` | A reviewer makes a copy: `mkdir -p <scratchpad>/<own name>-<task> && git archive HEAD <paths> \| tar -x -C <that folder>`. Then, in a second command: `cd <that folder> && uv run --locked --no-editable pytest ...`. If the command that runs there names a path in a checkout, also in quotes, it is refused. A lab file that a program needs is copied first. Both refusals say what to do. If the guard itself fails on a command, for every agent, it now blocks the command and says what went wrong |
| D1 | vast.sh 24-25, 51, 61-69 | `test_d1_a_machine_is_on_the_list_from_the_moment_it_exists` | A machine goes on the list at once, at the price cap, and gets its real price after the lookup. If the lookup fails, it stays on the list, and the script says how to look and how to tear it down. If vast.ai's first answer cannot be read, the script prints it, with the label to look for |
| D2 | vast.sh 9-10, 13, 26-27, 53-54 | `test_d2_the_budget_check_counts_what_live_machines_may_still_cost` | `up` is refused if the budget does not also cover the live machines up to their time limits. In a worktree the script refuses to run |
| D3 | vast.sh 55-60, 71 | `test_d3_a_machine_is_told_at_the_start_to_stop_itself` | At its time limit the machine asks vast.ai to stop it, each minute until it is heard. `up` prints that time, and that the image needs curl for it. What the machine has written stays on its disk, which costs a little until `down`. By vast.ai's documentation `sync` can fetch it from the stopped machine. If somebody starts the machine again after the limit, it stays for one hour |
| E1, E2, E3 | INTEGRITY.md 54, 42-45, 70; CLAUDE.md 60-63 | `test_e1_to_e3_the_rules_say_what_the_harness_does` | The rules say what the harness now does. The example in CLAUDE.md, line 35, has `--no-editable`, because of C1 |
| E4 | .gitignore 11-15; policy.json 48; CLAUDE.md 58 | `test_e4_files_that_show_single_items_stay_out_of_git` | New files of these kinds are not offered to git. Those that git holds already stay there. The guard refuses an agent's change to `.gitignore`, and C0 fails if it changes without Hari's approval |
| E5 | lab-harness 52-55; lab-runs 23-24, 26-31, 51-56, 61-65, 72; lab-review 34-36; lab-vastai 9-11, 36-37, 49, 52-53 | `test_e5_the_lab_skills_say_what_the_harness_does` | An agent that loads one of the four skills reads the rules as they are after the patch. The test also asks `./h` whether it has each command that the four name |
| F1 | harness 38, 64, 93-95, 770, 1372-1414, 1590; guard 27, 166-167, 185-187; policy.json 45; .gitignore 5 | four tests, `test_f1_...` | A new line in `./h check`, C16-git-ledger. It fails if the present ledger does not begin with every version that git holds. What was found good is kept in `harness/.ledger-versions.json`, so that only new versions are hashed. `--deep` hashes them all, and `gate pass` does that too. In a shallow clone C16 fails and says how to fetch the rest. It also fails if `.git/info/grafts` exists, because that file can hide history. The guard refuses `git update-ref`, `git reflog expire`, `delete` and `drop`, any change of the settings `core.logAllRefUpdates` and `gc.reflogExpire...`, and a command that can write under `.git/logs/`. Reading them goes through. Whoever made a branch with `update-ref` types `git branch <name> <commit>` |
| F2 | harness 220-223, 242, 266-270 | `test_f2_hari_signs_only_with_a_known_key_that_has_a_passphrase` | An event of Hari's is refused if `harness/hari.pub` is missing, or if his key opens without a passphrase |
| F3 | settings.json 41-43 | `test_f3_agent_sessions_cannot_type_into_haris_terminal` | The two tools are denied in the lab's sessions, at the latest from the next session on |
| F4 | a test only | `test_f4_a_line_of_haris_without_a_signer_is_found` | Nothing |
| N1 | harness 136-141, 341, 913-925, 1148-1151, 1178, 1294-1311, 1452-1465, 1470, 1798; INTEGRITY.md 39 | `test_b4_a_waiver_covers_what_stood_against_a_run_and_the_run_backs_nothing`, `test_b4_a_waiver_covers_a_record_that_somebody_removed_or_changed`, `test_b4_an_official_run_is_waived_only_under_a_decision_that_names_it` | `./h waive --finding` also takes the ID of a run, and prints all that it waives. For an official run it wants `--decision` too, with a decision that names the run. As long as a file lies in the folder that was added after the run, it refuses and says that the file has to go. C4 then shows the finding, the reason, the decision and who gave it as a warning. A claim, a design figure or a table that rests on the run is refused |
| N2, N3 | harness 1505-1517, 1521-1535 | `test_c7_of_a_table_in_the_paper_the_last_copy_counts` | `./h paper assets` can copy a table or a figure again from a newer run. C7 names a file whose run is stale or cannot be cited |
| N4 | harness 71-72, 93-95, 780-794 | `test_a_file_that_python_would_load_in_place_of_ours_counts_as_code`, `test_code_is_compared_with_the_commit_whatever_git_was_told_to_overlook`, `test_of_a_tools_cache_only_what_the_tool_writes_is_passed_over` | The refusal names the file: "torch.py is not in the commit as it lies here" |
| N5 | h 4-5; settings.json 53, 65, 76, 87, 98 | `test_what_lies_beside_the_tools_does_not_play_in_place_of_pythons_library` | Nothing, unless somebody plants such a file. The hooks have it at the latest from the next session on, and a worktree has it once main is merged there |

### What the author chose where the tables left it open

The lead may file these as decisions. The author could not, because he does not write to the ledger.

#### Five changes that no answer of Hari's names

- **N1, a waiver for a run.** C4 now fails on faults that stand in the ledger itself, such as a second end or a call log that does not fit.
  As before, it fails on a file that is missing or changed. Where no repair is possible, one such run would shut every gate for good. That
  holds also for a finished run whose record somebody removed or changed, and which a new run replaces after a decision that Hari approves
  (T2.9b). With the patch the integrity-auditor or Hari may waive what stands against a run that day, with a reason. For an official run
  he also gives a decision that names the run, so that nobody puts a result away on his own. A file that was added after the run is never
  waived. It has to go, and Hari takes it away, because `results/` is closed to agents. C4 then warns. The whole run is out, also if a missing
  file comes back: a claim or a table that rests on it fails C7 until it is made again from another run. Anything new against the run fails
  C4 again.
- **N2, the last copy of a table counts.** Today C7 compares a file in `paper/generated/` with every copy that was ever made of it, so it
  fails for good once a table is copied again from a newer run. With the patch the last copy counts, and the earlier ones stay in the ledger.
- **N3, a table goes stale like a claim.** Today a table in the paper passes C7 although its run has gone stale, while a claim on the same
  run fails. With the patch both are judged by the same function. A copied file that is no longer there is a warning only, so that a table
  that the paper has dropped shuts no gate.
- **N4, the code is compared with the commit itself.** Today the harness asks `git status`. That is silent about a compiled file that
  `.gitignore` hides, such as `experiments/evaluate/__init__.pyc`, about a stray `torch.py` at the first level of the checkout, and about a
  changed configuration that git was told to overlook. Each of them can take the place of ours, and the ledger calls the run clean. With the
  patch every file of the code paths, and at the first level `uv.toml` and every file that Python would load, has to be byte for byte what the
  commit holds. Otherwise the run counts as changed, and an official one is refused.
- **N5, nothing in `tools/` plays in place of Python's own library.** Today Python searches `tools/` before its library when `./h` or a hook
  starts one of our scripts. So a planted `tools/argparse.pyc` runs inside the harness, and `git status` shows nothing (found by the
  integrity-auditor in the review of T3.5a). With the patch `h` and the five hook commands start Python with `-I`. Then it leaves out the
  script's folder, the user's own packages and every `PYTHON*` variable. Our scripts need none of them, and the command of a registered run
  still gets all variables.

#### Within the parts

1. **B1.** Campaigns are counted per arm and world family, as protocol 4.1 has it. There is no new `--worlds variant`, because variant worlds
   are declared as `shift` (D-0082). C14 covers the word all the same.
2. **B2.** An amendment of the dependencies or the reviewers leaves earlier passes valid. Only a new acceptance text does not.
3. **B3.** An imported run records where it was imported to (`imported_to`), beside the checkout and the root of the machine that made it.
4. **B6.** The command runs in a session of its own, so that a stop reaches everything that it started, and it inherits the lock on the run's
   log. The price: if `./h` itself is killed with SIGKILL, the command lives on. `./h run close` then refuses and says how to find it.
5. **B6.** After a second end the record keeps the status of the first one and the file list of the second one, which is what lies on the
   disk.
6. **B8.** "No evidence was on file at the pass" will stand at many tasks, because an owner often gives the evidence only when he closes the
   task. It is no failure.
7. **B9.** A link is recorded by where it leads. A link that leads elsewhere later counts as changed.
8. **B14.** The weights of a run stay in the lab that made or imported it, too. Size excuses no missing file there, because a call log can
   also grow above the 20 MB from which a file counts as large.
9. **B15.** "Before the first official run" means the first one on a test, shift or variant world, as the table says. Q-041 itself says "the
   first official run". A remote official run counts by the time in its ID, not by the day of its import.
10. **B15.** A design figure does not go stale when a freeze changes. It could not be made again, because its time is over.
11. **B16.** The check sees that Hari's signed words name the question. It cannot see what they say about it. So the timeline shows them, up
    to 300 characters, beside the lead's.
12. **C1.** The guard reads the command as it is typed, so `--no-editable` has to stand directly behind `run` or `sync`. `uv run --no-project`
    needs it as well.
13. **C2.** The copy must exist before the `cd`, so making it and using it are two commands. The check for paths looks at the whole typed
    text, so a reviewer reads lab files in a command of their own.
14. **D3.** The machine stops, it is not destroyed, so that no result is lost. The hour after a restart is there for the same reason.
15. **F1.** There is no waiver for C16. If git ever holds a version of the ledger that is not a beginning of the present one, C16 fails and no
    gate passes. If that version is only on a side branch, deleting the branch is not enough: C16 passes again when git has forgotten the
    commit, which it does by itself some time after 30 days. If it is in main's history, only Hari can end it, by changing the harness.
    Recording goes on all the while. In a clone or an old checkout C16 fails if another branch there holds a longer ledger.
16. **N1.** A waiver takes all that stands against the run at that moment, and keeps its words. If a later version of the harness words a
    finding differently, the waiver has to be given again. An arm like `ppo` plays several episodes in a run. If such a run is replaced, the
    whole run is played again, not one episode.
17. **N4.** A link counts as changed wherever it leads, because Python follows it. What Python, ruff, pytest and the Finder write beside the
    code is left out of the comparison, by the names that they give it: `.pyc` files in `__pycache__`, the files that ruff and pytest keep in
    `.ruff_cache` and `.pytest_cache`, and `.DS_Store`. Anything else in such a folder counts. On 28 December this said the same as
    `git status` for the main checkout and for all 36 worktrees, two of which had changes.

The rest came with the third version. The lead's rulings behind it answer the second round of reviews. They are no answers of Hari's
either. Where they are stricter than his answers, the words that he signs say that this page holds. One of them widens what the second version
allowed. B15's row says why.

18. **B1, B2, B15, B16 and N1: what counts as named.** The ID or the arm has to stand in the text as a word of its own. A hyphen or a dot
    joins words: `ppo-tuned` does not name `ppo`, and `C-mde-h2` does not name `C-mde`.
19. **B3 and B15.** No run from before the patch can stand behind a number. If the paper wants a figure from one, the run is made again.
20. **B3 and B15.** A tuning attempt that starts in a worktree is a trial. The loop behind H1's figure (T4.4) therefore has to run in the main
    checkout, with a commit for each attempt.
21. **B12.** A lab of the tests is known by two signs: `HARNESS_HOME` is set, and the lab lies in the system's temporary folder. Two of the
    project's own tests need this.
22. **B13.** An official run plays no episode if it names no worlds, or if its campaign's name begins with `calibration-`. The name decides,
    because a calibration run may name worlds.
23. **N1.** As long as an added file lies in the folder, nothing of that run is waived. If a decision is given for a run that is not official,
    it has to name that run as well.
24. **C1 and F1.** The guard looks past at most 99 words in front of `uv` and between `git` and its command. Nobody types more. Without an end
    a long made-up command would take longer than the 20 seconds that the hook has.
25. **F1.** Of the two settings the guard lets only the plain reading through, such as `git config core.logAllRefUpdates`. It protects
    `.git/logs/` in a clone in the scratch folder as well, as it does with the ledger.

## What stays open

- **A command that changes its own folder,** such as `sh -c "cd <worktree> && ..."`. The harness records where the command was typed. The
  runner will refuse this for every arm (T3.5b).
- **Programs that a reviewer runs in a copy.** The rule of C2 keeps an honest reviewer in the copy. It is no sandbox: a program can write
  wherever the user may.
- **Who can still silence C16.** The guard refuses the typed commands that clear, shorten or switch off git's own log, and a typed change of
  its files under `.git/logs/`. It does not see a command in quoted text (`sh -c '...'`), what a script does, a setting for several branches
  at once, whose name has a `*`, a setting that git reads from another file, or a hand that changes `.git/config` or takes `.git` away as a
  whole. After that C16 cannot see a version that was taken back. The copy on GitHub still has what was pushed. So the lead pushes after each
  commit that carries the ledger. That is his rule, and no check asks for it.
- **What B12 does not see:** a `HARNESS_` variable that a file, a script, `read` or a name in pieces sets. The runner compares what it is told
  with the ledger. Other programs do not. A script can also set `HARNESS_HOME` to a lab in the temporary folder. What it records then stands in
  that lab's ledger and not in ours.
- **What C1 does not see:** `uv` in quoted text (`sh -c '...'`), in a subshell or after `pushd`, and `uv` that is typed elsewhere and sent to
  the main checkout with `--directory`, `--project` or `env -C`.
- **A long command whose quotes never close.** 48,000 characters of that kind keep the guard busy for about 10 seconds, today's guard as well
  as the new one. The hook waits for 20.
- **The environment.** Its folder is not git's, so the harness cannot see a planted file in it. The integrity-auditor looks there at each
  freeze and before each closing note (D-0395). Python also prefers a package in the environment to a folder of ours with the same name, if
  ours has no `__init__` file. `analysis` and `scripts` have one now, and `experiments` gets one with T3.5b (D-0406).
- **Compiled files in `__pycache__`.** A variable in the command of every run that counts keeps Python from reading them (D-0382).
- **A planted package without an `__init__` file** at the first level of the checkout. Python prefers an installed package that has one, and
  every package in the lab's environment has one.
- **Python that is started without `-I`** (N5). `tools/vast.sh` calls `python3 -c`, which searches the first level of the checkout before the
  library. Somebody who types `python3 tools/harness.py` in place of `./h` starts it as before, and the guard lets him.
- **An official run whose commit is not in this repository.** C4 fails on it, as before, and a waiver does not cover that. So a commit that
  was made on a rented machine has to be fetched before the machine is torn down.
- **A design figure whose run is damaged late.** After the first official run on a sealed world it cannot be made again, and no command
  withdraws a claim. With a waiver C4 passes, but C7 then fails, until the figure rests on another run of that time or Hari changes the
  harness.
- **The label of a design figure** says "from dev runs". The harness checks that no run under the figure names a test, shift or variant
  world. It does not check that all of them played dev worlds: a run on train worlds passes too, and so does one that names none.
- **A move of the lab's folder.** Runs from before the move then count as made elsewhere, and a missing file on B14's list is only a warning.
  The lead compares all files before and after a move.
- **B13 is unchanged for open worlds, on purpose.** There an arm may play before its freeze (training runs, the pilot), so such a run cannot
  go stale with it. Protocol 7.1 asks for every file of such a campaign by its hash, in a decision, before the first run.

## Left out

Nothing from the tables. These points were seen on the way. They are not on the list, so they were not built:

- **D3 was not seen on a real machine.** It is written from vast.ai's documentation. The dry run, T5.2, has to see two things before a long
  rental relies on it: a machine that stops itself, and a `sync` from that stopped machine. In an image without curl the machine never stops
  itself, and nothing but the message of `up` says so.
- **`down` books too much for a machine that has stopped itself.** It counts every hour since the start, as before. The invoice settles it.
- **Texts that now lag behind.** `docs/HARNESS.md` does not know the new commands. The lead changes it after the signature. Protocol 4.1 and
  16.4 still say that the harness does not seal shift worlds.
- **A fetched run whose result and manifest were edited together** passes every check (the second half of Q-032 (5)). It would take a
  signature that is made on the rented machine.
- **C14 reads the world family that a run declares, not the one that it loads** (protocol 4.1). Q-023 (a) asks for no more. The loader
  refuses a sealed world to a run that declares another family, and the auditor compares the two.
- **`prompts/`** is not in `code_paths` (events 1913, 1916, 1972), and a run does not check at its end that the code is still the same
  (event 1916).
- **A configuration from outside the code paths.** `--config` takes any path, also for an official run. The record holds the path and the
  file's hash, so it shows. The harness does not ask whether the commit holds the file. 15 smoke and dev runs had such a configuration.
- **`./h scan`** reads the main checkout only, also when it is started in a worktree (event 3295).
- **An arm that uses another arm's frozen files** does not go stale with them. That is the rule of B13 as approved. A file that two arms
  share stands in the paths of both freezes, so that C6 fails until both are lifted.
- **`./h claim add` takes a claim on a stale run.** C7 fails it right after.
- **A decision's file stays behind** if Hari's signature fails on `./h decision add`. It was so before.
- **C16 gets slower** as the history grows, because it asks git for the list of versions at every recorded command. Today that takes less
  than half a second, and about two seconds the first time and at a gate.
