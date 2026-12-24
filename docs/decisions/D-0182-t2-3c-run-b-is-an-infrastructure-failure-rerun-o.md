# D-0182: T2.3c run B is an infrastructure failure, rerun once with the same command, and every uv run in the main checkout uses --no-editable

- Date: 2026-12-24T05:55:26Z
- Actor: lead
- Session: S-0001
- Task: T2.3c
- Reversible: yes
- Needs Hari: no
- Supersedes: n/a

## Context

run-operator's run B (R-20261224-055015-f67f2d, the gating suite at the lab profile) failed 42 cases. Every failure is a child process that could not import storegym. During the run, at 05:50:30 UTC, something replaced the main checkout's non-editable storegym install with an editable one (trained_not_prompted.pth, no storegym folder). On this machine an editable install never imports, because macOS hides the .pth file (D-0147). Runs A and C on the same commit passed: 56 and 305. Whatever flipped the install, it was outside the run, and the run's code did not change. Protocol 10.4 allows rerunning a smoke run after an infrastructure failure, with the failure recorded.

## Options considered

(a) record run B as an infrastructure failure and rerun it once, same command and commit, when no other agent is running uv in the main checkout. (b) cite run C alone. (c) treat the 42 failures as real.

## Decision

(a), with the control that every uv run or uv sync in the main checkout passes --no-editable (or runs under UV_NO_EDITABLE=1, as the Makefile exports), and each agent brief says so

## Why

The failure has a known cause outside the code under test: the shared .venv flipped to an editable install mid-run. The same code passed every gating test in runs A and C. A rerun under the stated control gives the record the lab-profile run the acceptance needs without hiding run B, which stays on record as failed.

## How we would know it was wrong

The rerun fails on any case that is not an import of storegym in a child process, or the venv flips again under the control.
