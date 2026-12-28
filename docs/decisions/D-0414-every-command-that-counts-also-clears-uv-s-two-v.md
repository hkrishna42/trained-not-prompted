# D-0414: Every command that counts also clears uv's two variables that choose the folder: env -u UV_WORKING_DIR -u UV_PROJECT

- Date: 2026-12-28T12:22:02Z
- Actor: lead
- Session: S-0445
- Task: T3.7
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

Red-team, third round on the harness patch (event 4004, finding 2): with UV_WORKING_DIR set in the shell, an official run typed in main's top folder counts as clean, and uv plays the runner of another folder; no record shows it. The lead tried thirteen settings with the command form of D-0407 in two scratch copies (28 December, script /private/tmp/claude-501/s/266707906230/scratchpad/uvtry/try.sh, no run ID). UV_WORKING_DIR: experiments and storegym both came from the other folder. UV_PROJECT: storegym came from the other folder, experiments from ours. UV_ENV_FILE with PYTHONPATH and PYTHONSAFEPATH in it changed nothing, because the command sets both itself. UV_NO_PROJECT, PYTHONHOME and PYTHONPLATLIBDIR end the command with an error. UV_NO_SYNC, UV_ISOLATED, PYTHONUSERBASE and PYTHONOPTIMIZE played our code. Neither of the two is set in the lead's shell.

## Options considered

(a) Clear the two in the command itself, where the ledger shows it. (b) Give --directory and --project to uv. (c) Have the harness record or refuse variables that begin with UV_ or PYTHON: a protected file, so another signature of Hari's. (d) A program that starts every run with a clean set of variables.

## Decision

(a). Every command that D-0382 and D-0407 cover begins with env -u UV_WORKING_DIR -u UV_PROJECT PYTHONPYCACHEPREFIX=/var/empty PYTHONPATH= PYTHONSAFEPATH= and then the rest. It starts with the secret draw, T2.4 and T2.6, and it goes into the lines of the lists of T3.3a, T3.5, T3.6, T3.7 and T4.7 and of the campaigns of T3.12 to T3.15. Who looks: 7.1 compares every official command with its line on the committed list, and the integrity-auditor reads the lines before the first run of a campaign. Runs that go now, T2.10a's count and T2.4a's and T3.7e's runs at 35b515b, stand as they are: run-operator says whether the two variables were set in its shell. (c) goes on the list of points for the next change of the harness; it is no reason for a signature of its own.

## Why

The command is on record word for word, so a reader sees that the two were cleared; (b) would do the same for uv and leave the variables for whatever the program starts. (c) is the better guard and needs Hari, who has asked for one signature. (d) would be one more program that every run rests on. The other settings that were tried either change nothing or stop the run, so they need no word in the command.

## How we would know it was wrong

A run that counts turns out to have played code from another folder with a command of this form, or another variable is found that sends it there without a trace.
