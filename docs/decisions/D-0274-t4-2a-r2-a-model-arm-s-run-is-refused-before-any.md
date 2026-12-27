# D-0274: T4.2a r2: a model arm's run is refused before any call unless the harness's own record of it matches what it is about to play, and an official run of any arm is refused while the installed storegym is not src/storegym; adds to D-0264 and D-0265

- Date: 2026-12-25T03:32:00Z
- Actor: llm-engineer
- Session: S-0445
- Task: T4.2a
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

test-engineer T4.2a r1, majors 1 and 2, and integrity-auditor r2, minors 2 and 4. The runner took the kind, the configuration and the mock flag from HARNESS_ variables, which a command can set for itself, and ./h run exec does not pass its --arm on. A run filed as llm-A played llm-B and backed a claim; so did one whose command set HARNESS_RUN_KIND=dev and another HARNESS_CONFIG. The freeze covers src/storegym, and the installed copy is what plays. evaluate.py freezes with the first model arm, so this is settled before T4.4. No official run exists.

## Options considered

(a) the runner asks ./h run show before any call and refuses a difference; (b) leave it to T3.7a's comparisons after the run (D-0265, D-0272); (c) a harness change that passes the arm on and forbids HARNESS_ variables in a command. For storegym: (d) compare the files; (e) rely on uv run's sync and a reader of the ledger's cmd

## Decision

(a) and (d). THE RECORD, for llm-A, llm-B and llm-C, in runs of every kind. The runner reads the ledger's record of the run whose folder it writes to and refuses if the run ID, the kind, the mock flag, the configuration's hash or the arm is not what it is about to play. The ledger's kind decides whether D-0264's and D-0265's rules apply; the harness never files a mock run as official. The arm is not compared in a mock run, which may be filed as smoke. NO RECORD: the run is refused. The one exception is a process with HARNESS_MOCK=1 whose folder is no run's, which is a unit test: the client then takes only a double, so nothing is spent, and there is no run to cite. A --remote run has no record while it runs, so a live model arm cannot be --remote. STOREGYM: an official run of any arm is refused if any .py file of the imported package differs from src/storegym in the checkout it starts from, or is missing on either side. RULE 7 OF D-0264 ALSO NAMES THIS CASE: the last write of result.json fails after the episode's record is on file, as on a full disk. The runner then ends with an error, the run is failed, episodes.jsonl holds the record and playing still names the same episode. It is one attempt, not two, and rule 2 applies.

## Why

(b) finds a swap after the money is spent and after a test-world evaluation is used up under the wrong label. (c) is Hari's to make and not needed. The folder and not HARNESS_RUN_ID picks the record, because what lands in the folder is what the harness files, so a changed ID cannot hide it. The hash and not the path of the configuration is compared, because the content is what plays; D-0265 already fixes the path. For (e), --no-sync or the environment's own python skips the sync, and result.json would not show it. (d) covers every arm at no more code. T3.7a's checks in D-0272 stay: they read what was played, this reads what is about to be. NOT COVERED: a command that is not the runner, or that points HARNESS_HOME or HARNESS_RUN_DIR elsewhere, which the ledger's cmd shows and T4.7's brief forbids (D-0272). For the other arms the kind still comes from the environment, their record is not compared, and a worktree is not refused; that is T3.7's to settle.

## How we would know it was wrong

a run of a model arm exists whose ledger record differs from its result.json or its episode in arm, kind, configuration or mock flag; or a correct run is refused, for instance because ./h run show changes its output (it fails closed); or an official run's prompts cannot be rebuilt from src/storegym as frozen
