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
  filters, budget, the sixteen checks, runs (failures included), claims, decisions, sessions.
- `docs/sessions/S-000N.md` and `LATEST.md`: per-session log with handover notes and a timeline.
- `docs/TASKS.md`: the task table.

Agents maintain these by recording work. They never edit them, and the guard blocks attempts. That
is deliberate: a tracker that is typed can say anything; a tracker that is generated can only say
what the ledger says.

## Commands

```
./h brief | render | check [--deep] [--strict] [--json] | scan [--all]
./h task list|ready|show|start|done|block|reopen|add
./h task amend T2.3e --decision D-00xx ...     (lead or Hari; --deps and --review give the whole new list)
./h decision add|list
./h note "..."            ./h handover --summary ... --next ... [--risks ...]
./h question add "..."    ./h question answer Q-001 "..." --actor hari
./h question answer Q-001 "..." --actor lead --signed <event number>   (an event Hari signed that names the question)
./h review request|submit    ./h gate status|pass
./h run exec|import|list|show|close            (close: a run that lost its end)
./h data add|verify       ./h freeze add|lift|verify
./h claim add|export|list ./h paper assets --run R-...
./h claim add ... --design D-00xx              (a figure on the design, from runs on open worlds that ended before the first sealed run)
./h ref add|verify        ./h budget show|set|spend
./h waive --finding <id> --reason "..."        (integrity-auditor or Hari; an official run needs --decision D-00xx, which names it)
./h kit approve --actor hari --reason "..."    (after Hari changes a harness file)
```

Every command that changes state needs `--actor`. `./h <command> --help` lists arguments.

## Hooks (`.claude/settings.json`)

| Event | What runs | Effect |
|---|---|---|
| SessionStart | `harness.py hook sessionstart` | opens or continues a session number, prints the brief into context |
| PreToolUse (Write, Edit, Bash, Read, Grep, Glob) | `hguard.py` | blocks protected writes, frozen files, out-of-scope writes, wrong signatures, history rewriting, raw GPU rentals, whatever changes the main checkout's environment (`uv run` and `uv sync` need `--no-editable` there); confines board members and external reviewers |
| PreCompact | `harness.py hook precompact` | tells the compactor what to keep |
| Stop | `harness.py hook stop` | refreshes the tracker; asks for a handover note after progress; asks about any vast.ai machine still up |
| SessionEnd | `harness.py hook sessionend` | final refresh |

The stop hook blocks at most once per stop attempt and then lets the session end.

The hooks run the guard of the main checkout, so a change of it holds for every session at once. `./h` in a
worktree is the worktree's own copy and changes when main is merged into that branch.

**A reviewer who wants to run the work** makes a copy in a scratch folder of their own, then works in it, as two commands:
`mkdir -p <scratchpad>/<own name>-<task> && git archive HEAD <paths> | tar -x -C <that folder>`, and then
`cd <that folder> && uv run --locked --no-editable pytest ...`. Other writes by board members stay blocked.

## Sessions and resuming

A session number (`S-0007`) is assigned when Claude Code starts a new conversation and kept across
resume and compaction. To resume work cold:

1. `claude --agent lead` in the repository. The brief appears: phase, tasks in flight, ready tasks,
   the last handover with its "next" line, reviews not yet passed, questions for Hari, budget,
   integrity status.
2. Or read `docs/sessions/LATEST.md` and open `harness/status.html`.

## Runs, results and large files

`./h run exec` creates `results/<run id>/`, runs the command with `HARNESS_*` variables set, writes
`stdout.log`, and hashes every file. The record names the folder that the command starts in and its
checkout, with that checkout's commit and whether the code was as committed. An official run starts in the top
folder of the main checkout, and only an analysis that did so with committed code backs a number. A command may
not set a `HARNESS_` variable itself. Ctrl-C and SIGTERM reach everything that the command started: it gets 10
seconds, and the run ends as failed with `stopped: ...`. A run whose end was lost is ended with `./h run close`. Small outputs are committed. Files over about 20 MB should be
written under `results/<run>/blobs/` (ignored by git); their hashes are in the ledger, and
`./h check --deep` verifies them when present. Where they are stored is Hari's decision H10.
Raw data under `data/raw/` is never committed; a missing registered file is a warning, a changed one
is a failure. A missing run file that git ignores is a warning too, if the run was made elsewhere. A file added to a
finished run is a failure that no waiver covers: Hari takes the file away.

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

`make test-harness-pinned` runs the self-tests in throwaway repositories, then walks all tasks and gates to
the end to prove the plan has no dead ends. It takes some minutes. The tests cover: ledger edit, deletion and unsigned-line
detection; harness-file tampering; evidence, dependency and independent-review rules; thin and
contradictory reviews; gate signatures; result edits and unregistered results; official-run
preconditions; the test-world seal; failed runs staying on record; remote import; mock and
language-model rules; claims tracing and staleness after a freeze is lifted; hand-typed paper
numbers; unverified citations; tripwire waivers; data registration and kind mixing; budget; the
stop hook; the guard cases; and one test for each part of the patch of 28 December 2026
(`docs/ops/harness_patch/README.md` lists the parts, their lines and their tests).

Not covered by self-tests, and therefore tasks: the hook wiring in a live Claude Code session (T0.2)
and `tools/vast.sh` against the real service (T5.2; it was exercised against a stand-in CLI only).

## Troubleshooting

- *"REFUSED: ..."* from `./h`: the message says what is missing. It is not an error to work around.
- *"BLOCKED by the lab harness: ..."*: the guard. Same.
- *C0 fails after you edited a harness file*: `./h kit approve --actor hari --reason ...`.
- *C1 fails*: the ledger was edited or lost lines. Restore it from git; do not repair it by hand.
- *C16 fails*: the ledger does not begin with every version of it that git holds on some branch. Find that branch first.
  In a clone or an old checkout this only means that another branch there holds a longer ledger. There is no waiver.
- *The tracker looks stale*: `./h render`.
- *An agent cannot sign*: the main session signs as `lead`; subagents sign with their own name.
