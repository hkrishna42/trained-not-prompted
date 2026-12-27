# How the harness works

The harness is three files and some configuration: `tools/harness.py` (the `./h` command),
`tools/hguard.py` (the guard hook) and `tools/status_template.html` (the tracker page), plus
`harness/policy.json`, `harness/gates.json`, `harness/tasks.json` and `.claude/settings.json`.
Python standard library only.

## The ledger

`harness/ledger/events.jsonl` is append-only. Each line is one event:

```
{"seq": 41, "ts": "...Z", "actor": "sim-engineer", "session": "S-0003", "type": "task_submit",
 "data": {...}, "prev": "<hash of event 40>", "hash": "<sha256 of prev + this event>", "mac": "<optional signature>"}
```

Everything else is derived by replaying it: task status, gate status, the run registry, the data
manifest, freezes, claims, citations, budget, sessions. Nothing else is a source of truth except
`harness/tasks.json` (task definitions, changed only through `./h task add`) and the static
`gates.json` and `policy.json`.

In a git worktree, `./h` writes to the main checkout's ledger, so parallel agents share one record.
A file lock serialises writers.

## What is rebuilt on every recorded event

- `harness/status.html`: the tracker. One self-contained file; open it in any browser. Hero count,
  integrity banner, what is waiting on Hari, phases, gates with each reviewer's verdict, tasks with
  filters, budget, the fifteen checks, runs (failures included), claims, decisions, sessions.
- `docs/sessions/S-000N.md` and `LATEST.md`: per-session log with handover notes and a timeline.
- `docs/TASKS.md`: the task table.

Agents maintain these by recording work. They never edit them, and the guard blocks attempts. That
is deliberate: a tracker that is typed can say anything; a tracker that is generated can only say
what the ledger says.

## Commands

```
./h brief | render | check [--deep] [--strict] [--json] | scan [--all]
./h task list|ready|show|start|done|block|reopen|add
./h decision add|list
./h note "..."            ./h handover --summary ... --next ... [--risks ...]
./h question add "..."    ./h question answer Q-001 "..." --actor hari
./h review request|submit    ./h gate status|pass
./h run exec|import|list|show
./h data add|verify       ./h freeze add|lift|verify
./h claim add|export|list ./h paper assets --run R-...
./h ref add|verify        ./h budget show|set|spend
./h waive --finding <id> --reason "..."        (integrity-auditor or Hari)
./h kit approve --actor hari --reason "..."    (after Hari changes a harness file)
```

Every command that changes state needs `--actor`. `./h <command> --help` lists arguments.

## Hooks (`.claude/settings.json`)

| Event | What runs | Effect |
|---|---|---|
| SessionStart | `harness.py hook sessionstart` | opens or continues a session number, prints the brief into context |
| PreToolUse (Write, Edit, Bash, Read, Grep, Glob) | `hguard.py` | blocks protected writes, frozen files, out-of-scope writes, wrong signatures, history rewriting, raw GPU rentals; confines board members and external reviewers |
| PreCompact | `harness.py hook precompact` | tells the compactor what to keep |
| Stop | `harness.py hook stop` | refreshes the tracker; asks for a handover note after progress; asks about any vast.ai machine still up |
| SessionEnd | `harness.py hook sessionend` | final refresh |

The stop hook blocks at most once per stop attempt and then lets the session end.

## Sessions and resuming

A session number (`S-0007`) is assigned when Claude Code starts a new conversation and kept across
resume and compaction. To resume work cold:

1. `claude --agent lead` in the repository. The brief appears: phase, tasks in flight, ready tasks,
   the last handover with its "next" line, reviews not yet passed, questions for Hari, budget,
   integrity status.
2. Or read `docs/sessions/LATEST.md` and open `harness/status.html`.

## Runs, results and large files

`./h run exec` creates `results/<run id>/`, runs the command with `HARNESS_*` variables set, writes
`stdout.log`, and hashes every file. Small outputs are committed. Files over about 20 MB should be
written under `results/<run>/blobs/` (ignored by git); their hashes are in the ledger, and
`./h check --deep` verifies them when present. Where they are stored is Hari's decision H10.
Raw data under `data/raw/` is never committed; a missing registered file is a warning, a changed one
is a failure.

A run record's `python` field is the interpreter that ran `./h` (`platform.python_version()` inside
`tools/harness.py`, Python 3.12.13 per Q-017), not the interpreter the command ran. A command may run
another Python, as `make test-harness` runs the system `python3`, or no Python at all. The record
keeps the command line (`cmd`), not the command's interpreter: `stdout.log` shows it only when the
script prints it, most scripts do not, and no check asks for it (T0.9).

## The protected set

`harness_paths` in `policy.json`: the CLI, the guard, the template, `vast.sh`, `policy.json`,
`gates.json`, `.claude/settings.json`, `.claude/agents/`, `.claude/skills/`, `tests/harness/`,
`CLAUDE.md`, `docs/INTEGRITY.md`, `docs/REVIEW_BOARD.md`, `harness.mk`, `h`.

Their combined hash is recorded at `./h init`. If any of them changes, check C0 fails until Hari runs
`./h kit approve --actor hari --reason "..."` from his own terminal. To edit them inside Claude Code,
Hari starts it with `HARNESS_MAINTENANCE=1` in his shell; agents cannot set that variable for the hook.

## Changing the plan

- New task: `./h task add --actor lead --id T2.13 --title ... --phase 2 --owner ... --accept ... --reason ...`.
- Dropping scope: record a decision, then `./h task block <id> --reason "descoped by D-00xx"`.
- Gate membership and reviewers live in `gates.json`, a protected file; Hari changes it.

## Self-tests

`make test-harness` runs 26 tests in a throwaway repository, then walks all 69 tasks and 9 gates to
the end to prove the plan has no dead ends. The 26 tests cover: ledger edit, deletion and unsigned-line
detection; harness-file tampering; evidence, dependency and independent-review rules; thin and
contradictory reviews; gate signatures; result edits and unregistered results; official-run
preconditions; the test-world seal; failed runs staying on record; remote import; mock and
language-model rules; claims tracing and staleness after a freeze is lifted; hand-typed paper
numbers; unverified citations; tripwire waivers; data registration and kind mixing; budget; the
stop hook; and 40 guard cases (25 that must be blocked, 15 that must pass).

Not covered by self-tests, and therefore tasks: the hook wiring in a live Claude Code session (T0.2)
and `tools/vast.sh` against the real service (T5.2; it was exercised against a stand-in CLI only).

## Troubleshooting

- *"REFUSED: ..."* from `./h`: the message says what is missing. It is not an error to work around.
- *"BLOCKED by the lab harness: ..."*: the guard. Same.
- *C0 fails after you edited a harness file*: `./h kit approve --actor hari --reason ...`.
- *C1 fails*: the ledger was edited or lost lines. Restore it from git; do not repair it by hand.
- *The tracker looks stale*: `./h render`.
- *An agent cannot sign*: the main session signs as `lead`; subagents sign with their own name.
