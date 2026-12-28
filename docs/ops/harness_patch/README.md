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

(filled in by the patch's author)

## Left out

(filled in by the patch's author)
